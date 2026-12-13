"""FR3DV2-39 — pilote coude de la chair déformable : passe Blender (mesure seule, rien n'est modifié). Définitions et
méthode : fr3d/checks/chair_deformable.py ; note validée : docs/FR3DV2-39-chair-deformable.md (partie 2).

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/chair_deformable_coude.py -- --mode prep \
        --sortie <dossier où la prep de § 9.5 (chair_coude.py --mode prep) a déjà tourné>
    blender ... -- --mode travail --sortie <dossier> --taches <lot.json>

`prep` (un processus, après la prep de § 9.5 dans le même dossier) : la bande et les poids au repos ; la grille δ_U de
la chair du coude (crible) ; la peau de U (remaillage 0,25 cm, sommets et triangles) ; la peau dense (chaque triangle
coupé en 16) ; l'interface w_B = ½ ; les faces de U avec les autres sites ; le maillage fermé du volume (peau entre deux
bouchons plans + bouchons).
`travail` (jusqu'à 8 processus) : par pose, chair/chair (antécédent exact + fourchette de profondeur), par secteur ;
chair/os pièce par pièce ; pièces dans la chair ; peau contre peau (triangles qui se coupent) ; volume aux poses
marquées.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import bpy  # noqa: E402,F401
import numpy as np  # noqa: E402
from mathutils import Vector, kdtree  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

from fr3d.blender import chair_coude as ch  # noqa: E402
from fr3d.checks import chair_coude as cc  # noqa: E402
from fr3d.checks import chair_deformable as cd  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402
from fr3d.checks import sous_couche_passe as sp  # noqa: E402

DEBUT = time.time()
SITES = ("bras.L", "avant_bras.L", "radius.L")
SITES_B = ("avant_bras.L", "radius.L")
ch.GROUPES_EVAL["coude"] = SITES          # U : la chair du coude, les deux segments réunis
PAS_PHI = 1440                            # interface : 1 440 angles
PAS_RHO = 0.05                            # interface : pas radial (cm)
RHO_MAX = 10.0
SUBDIV = 4                                # peau dense : chaque arête du remaillage coupée en 4 (16 triangles)
R_FACES = 0.25 * math.sqrt(3) / 2         # faces avec les autres sites : racines sur les arêtes d'une grille 0,25 cm
PIECES_A_PART = ("FR2_sq_coude_pont.L", "FR2_sq_coude_fut_avant_bras.L")


def journal(msg):
    print(f"[chair_deformable {time.time() - DEBUT:7.1f} s pid {os.getpid()}] {msg}", flush=True)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--mode", required=True, choices=("prep", "travail"))
    p.add_argument("--sortie", required=True)
    p.add_argument("--taches")
    return p.parse_args(argv)


def npm(M):
    return np.array(M, dtype=float)


class Bande:
    def __init__(self, T_ref_d):
        self.anneau = cd.anneau_publie()
        self.b = cd.bornes_bande(self.anneau, cd.axe_proximal())
        self.lo_pilote, self.hi_pilote = self.b["lo"], self.b["hi"]
        # passe 2 : FR3D_PENTE_LISSAGE absent ou "aucune" -> la bande du pilote (inchangé) ; sinon la pente (cm par
        # secteur), posée par le lanceur de la passe 2 (chair_deformable_coude_p2_lancer.py)
        pente = os.environ.get("FR3D_PENTE_LISSAGE", "aucune")
        self.pente = None if pente == "aucune" else float(pente)
        if self.pente is None:
            self.lo, self.hi = self.lo_pilote, self.hi_pilote
        else:
            self.lo, self.hi = cd.lisser_bornes(self.lo_pilote, self.hi_pilote, self.pente)
        self.axe = self.anneau["axe"]
        self.Td_inv = cc.inv(T_ref_d)
        self.T_d = T_ref_d

    def distal(self, X):
        return cc.appliquer(self.Td_inv, X)

    def w(self, X):
        return cd.poids_B(self.distal(X), self.axe, self.lo, self.hi)

    def coord(self, X):
        return cd.coordonnees(self.distal(X), self.axe)


def dans_U(ev, X, peau=False):
    """(dans U, dans un os du coude, site B le plus proche) — exact. `peau` : points posés sur la silhouette (s ≈ 0),
    seule la règle de l'os le plus proche est testée (comme la peau de § 9.5)."""
    if not len(X):
        return np.zeros(0, bool), np.zeros(0, bool), np.zeros(0, int)
    s, di, dh, _ = ev.evaluer(X)
    u = (dh["coude"] - di["coude"] > 0) & (True if peau else (s > 0))
    os_ = di["coude"] < 0
    kb = (di["radius_seul"] < di["avant_bras_seul"]).astype(int)
    return u, os_, kb


def aire_triangles(V, T):
    return 0.5 * np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1)


# ------------------------------------------------------------------------------------------------ prep
def mode_prep(a):
    sortie = Path(a.sortie)
    t0 = time.perf_counter()
    prep = json.loads((sortie / "prep.json").read_text(encoding="utf-8"))
    ev = ch.charger_scene_ref(sortie)
    cin = ce.Cinematique(ce.ddl_depuis_artefacts(RACINE))
    q_ref = prep["q_ref"]
    T_ref = {s: npm(cin.monde(s, q_ref)) for s in SITES}
    bd = Bande(T_ref["avant_bras.L"])
    rap = {"bande": {"lo_cm": bd.lo.round(4).tolist(), "hi_cm": bd.hi.round(4).tolist(),
                     "largeur_cm": (bd.hi - bd.lo).round(4).tolist(), "bande_du_pli_cm": bd.b["bande_du_pli_cm"],
                     "pente_lissage_cm_par_secteur": bd.pente, "lo_pilote_cm": bd.lo_pilote.round(4).tolist(),
                     "hi_pilote_cm": bd.hi_pilote.round(4).tolist(),
                     "plafond_proximal_cm": round(bd.b["plafond_proximal_cm"], 4),
                     "plafond_distal_cm": round(bd.b["plafond_distal_cm"], 4), "axe": bd.axe,
                     "secteur_0": bd.anneau["secteur_0"], "secteur_4": bd.anneau["secteur_4"]}}
    out = {}
    # ---- grille δ_U (crible), sur la grille grossière de § 9.5
    g = np.load(sortie / "grille.npz", allow_pickle=False)
    lo, h, shape = g["lo"], float(g["h"]), tuple(int(x) for x in g["shape"])
    X = lo + np.indices(shape).reshape(3, -1).T * h
    t1 = time.perf_counter()
    s, di, dh, _ = ev.evaluer(X, dedans_seulement=True)
    out["delta_U"] = cc.delta(s, di["coude"], dh["coude"]).reshape(shape)
    out["grille_lo"], out["grille_h"], out["grille_shape"] = lo, np.array(h), np.array(shape)
    journal(f"grille δ_U : {len(X)} nœuds en {time.perf_counter() - t1:.1f} s")
    # ---- peau de U : remaillage 0,25 cm (le même que § 9.5), reposé, triangles gardés
    t2 = time.perf_counter()
    m = np.load(sortie / "scene_ref.npz", allow_pickle=False)
    co, tri = ch.remaillage(m["co_sil"], m["tri_sil"], ev.sil, prep["pas_peau_cm"])
    hi_b = lo + (np.array(shape) - 1) * h
    dans_boite = np.all((co >= lo) & (co <= hi_b), axis=1)
    idx = np.nonzero(dans_boite)[0]
    co_b = np.array([tuple(ev.sil.find_nearest(tuple(v))[0]) for v in co[idx].tolist()])
    u, _os, kb = dans_U(ev, co_b, peau=True)
    glob = np.full(len(co), -1)
    keep = idx[u]
    glob[keep] = np.arange(len(keep))
    T = glob[tri]
    T = T[np.all(T >= 0, axis=1)]
    P = co_b[u]
    out["peau_X"], out["peau_T"], out["peau_kb"] = P, T, kb[u]
    out["peau_w"] = bd.w(P)
    lam, phi, sect, rho = bd.coord(P)
    out["peau_secteur"] = sect
    attendu = prep["peau_bras"]["sommets"] + prep["peau_avant_bras"]["sommets"]
    rap["peau"] = {"sommets": int(len(P)), "triangles": int(len(T)), "attendu_par_9_5": attendu,
                   "duree_s": round(time.perf_counter() - t2, 1)}
    journal(f"peau : {rap['peau']}")
    # orientation : volume signé du maillage de peau fermé par l'extérieur ? (on vérifie sur le volume plus bas)
    # ---- peau dense : chaque triangle coupé en SUBDIV² triangles, sommets reposés sur la silhouette
    t3 = time.perf_counter()
    n = SUBDIV
    bary = np.array([(i / n, j / n, 1 - (i + j) / n) for i in range(n + 1) for j in range(n + 1 - i)])
    D = np.einsum("bk,tkj->tbj", bary, P[T]).reshape(-1, 3)
    D = np.unique(np.round(D, 6), axis=0)
    D = np.array([tuple(ev.sil.find_nearest(tuple(v))[0]) for v in D.tolist()])
    # site B et w : w calculé, site B du sommet du remaillage le plus proche
    kd = kdtree.KDTree(len(P))
    for i, x in enumerate(P.tolist()):
        kd.insert(x, i)
    kd.balance()
    near = np.array([kd.find(x)[1] for x in D.tolist()])
    out["dense_X"], out["dense_kb"], out["dense_w"] = D, out["peau_kb"][near], bd.w(D)
    # rayon de recouvrement : arête max d'un sous-triangle / √3, + flèche (distance des centres des sous-triangles
    # à la silhouette, sur un échantillon)
    e_max = float(max(np.linalg.norm(P[T[:, i]] - P[T[:, (i + 1) % 3]], axis=1).max() for i in range(3))) / n
    rng = np.random.default_rng(0)
    ech = T[rng.choice(len(T), min(20000, len(T)), replace=False)]
    cen = P[ech].mean(1)
    fleche = float(max(ev.sil.find_nearest(tuple(c))[3] for c in cen.tolist())) / n ** 2
    r_peau = e_max / math.sqrt(3) + fleche
    rap["peau_dense"] = {"points": int(len(D)), "arete_max_sous_triangle_cm": round(e_max, 5),
                         "fleche_estimee_cm": round(fleche, 6), "rayon_recouvrement_cm": round(r_peau, 5),
                         "duree_s": round(time.perf_counter() - t3, 1)}
    journal(f"peau dense : {rap['peau_dense']}")
    # ---- interface w_B = ½ : grille (φ, ρ) au repère distal, λ = λ_m(φ)
    t4 = time.perf_counter()
    P0, uax, _L, e1, e2 = cd.repere(bd.axe)
    phis = np.arange(PAS_PHI) * 2 * math.pi / PAS_PHI
    rhos = np.arange(0.0, RHO_MAX + 1e-9, PAS_RHO)
    F, Rr = np.meshgrid(phis, rhos, indexing="ij")
    lam_m = cd.lambda_milieu(F.ravel(), bd.lo, bd.hi)
    Xd = P0 + np.outer(lam_m, uax) + Rr.ravel()[:, None] * (np.outer(np.cos(F.ravel()), e1) +
                                                            np.outer(np.sin(F.ravel()), e2))
    Xi = cc.appliquer(bd.T_d, Xd)
    ui, osi, kbi = dans_U(ev, Xi)
    ui2 = ui.reshape(F.shape)
    Xi2 = Xi.reshape(F.shape + (3,))
    # rayon de recouvrement : la moitié de la plus grande diagonale d'une cellule dont les 4 coins sont dans U
    U10 = np.roll(ui2, -1, 0)
    c4 = ui2[:, :-1] & U10[:, :-1] & ui2[:, 1:] & U10[:, 1:]
    A_, B_ = Xi2, np.roll(Xi2, -1, 0)
    d1 = np.linalg.norm(A_[:, :-1] - B_[:, 1:], axis=2)
    d2 = np.linalg.norm(B_[:, :-1] - A_[:, 1:], axis=2)
    diag = np.maximum(d1, d2)[c4]
    r_int = float(diag.max()) / 2 if len(diag) else 0.0
    out["interface_X"], out["interface_kb"] = Xi[ui], kbi[ui]
    out["interface_dans_os"] = osi[ui]
    ii, jj = np.nonzero(ui2)
    out["interface_test"] = ((ii % 4 == 0) & (jj % 2 == 0))     # sous-échantillon de test (≈ 0,1 cm)
    out["interface_secteur"] = cd.coordonnees(bd.distal(Xi[ui]), bd.axe)[2]
    rap["interface"] = {"points": int(ui.sum()), "dans_un_os_du_coude": int((osi & ui).sum()),
                        "points_de_test": int((out["interface_test"] & ~out["interface_dans_os"]).sum()),
                        "rayon_recouvrement_cm": round(r_int, 5), "duree_s": round(time.perf_counter() - t4, 1)}
    journal(f"interface : {rap['interface']}")
    # ---- faces de U avec les autres sites (de la prep de § 9.5)
    b = np.load(sortie / "bord.npz", allow_pickle=False)
    Fx = []
    for grp in ch.GROUPES:
        m_ = ~np.isin(b[f"face_{grp}_voisin"], SITES)
        Fx.append(b[f"face_{grp}"][m_])
    Fx = np.concatenate(Fx)
    _, osf, kbf = dans_U(ev, Fx)
    out["faces_X"], out["faces_kb"], out["faces_w"] = Fx, kbf, bd.w(Fx)
    out["faces_secteur"] = cd.coordonnees(bd.distal(Fx), bd.axe)[2]
    lamf = cd.coordonnees(bd.distal(Fx), bd.axe)[0]
    # ---- volume : peau de U entre deux bouchons plans λ = min λ⁻ et λ = max λ⁺, + les deux bouchons
    t5 = time.perf_counter()
    lam_a, lam_b = float(bd.lo.min()), float(bd.hi.max())
    lam_t = cd.coordonnees(bd.distal(P[T].mean(1)), bd.axe)[0]
    Tv = T[(lam_t >= lam_a) & (lam_t <= lam_b)]
    rap["volume_prep"] = {"bouchon_A_lambda_cm": lam_a, "bouchon_B_lambda_cm": lam_b,
                          "faces_autres_sites_entre_les_bouchons": int(((lamf >= lam_a) & (lamf <= lam_b)).sum())}
    caps_X, caps_T, caps_side = [], [], []
    base = len(P)
    pas_c = 0.1
    gr = np.arange(-RHO_MAX, RHO_MAX + 1e-9, pas_c)
    G1, G2 = np.meshgrid(gr, gr, indexing="ij")
    for side, lam_c in (("A", lam_a), ("B", lam_b)):
        Xd = P0 + lam_c * uax + G1.ravel()[:, None] * e1 + G2.ravel()[:, None] * e2
        Xc = cc.appliquer(bd.T_d, Xd)
        uc, _, _ = dans_U(ev, Xc)
        uc2 = uc.reshape(G1.shape)
        ids = -np.ones(G1.shape, int)
        ids[uc2] = base + np.arange(int(uc.sum()))
        base += int(uc.sum())
        caps_X.append(Xc[uc])
        caps_side.append(np.full(int(uc.sum()), 0 if side == "A" else 1))
        a00, a10, a01, a11 = ids[:-1, :-1], ids[1:, :-1], ids[:-1, 1:], ids[1:, 1:]
        ok = (a00 >= 0) & (a10 >= 0) & (a01 >= 0) & (a11 >= 0)
        t_ = np.concatenate([np.stack([a00[ok], a10[ok], a11[ok]], 1), np.stack([a00[ok], a11[ok], a01[ok]], 1)])
        # normale (e1 × e2 = u) : bouchon B dehors = +u (garder), bouchon A dehors = −u (retourner)
        if side == "A":
            t_ = t_[:, ::-1]
        caps_T.append(t_)
    Vv = np.concatenate([P] + caps_X)

    def vol_signe(V, TT):
        return float(np.einsum("ij,ij->i", V[TT[:, 0]], np.cross(V[TT[:, 1]], V[TT[:, 2]])).sum() / 6)
    # orientation : le nombre d'enroulement généralisé doit valoir ≈ +1 en trois points entre les centres des deux
    # bouchons (le volume signé n'y suffit pas : le maillage a de petits trous au bord des bouchons, et le volume
    # signé d'un maillage ouvert dépend de l'origine). Les bouchons sont orientés par construction ; la peau du
    # remaillage est gardée ou retournée selon ce test.
    ca, cb = caps_X[0].mean(0), caps_X[1].mean(0)
    temoins = [ca + f * (cb - ca) for f in (0.25, 0.5, 0.75)]
    choix = {}
    for retournee in (False, True):
        TT = np.concatenate([Tv[:, ::-1] if retournee else Tv] + caps_T)
        choix[retournee] = [cd.enroulement_generalise(Vv, TT, p) for p in temoins]
    retournee = min(choix[True]) > min(choix[False])
    if retournee:
        Tv = Tv[:, ::-1]
        out["peau_T"] = out["peau_T"][:, ::-1]
    rap["volume_prep"]["peau_retournee"] = bool(retournee)
    rap["volume_prep"]["enroulement_aux_temoins"] = [round(x, 4) for x in choix[retournee]]
    Tv_all = np.concatenate([Tv] + caps_T)
    out["vol_X"], out["vol_T"] = Vv, Tv_all
    out["vol_w"] = np.concatenate([out["peau_w"]] + [np.where(c == 0, 0.0, 1.0) for c in caps_side])
    out["vol_kb"] = np.concatenate([out["peau_kb"]] + [np.zeros(len(c), int) for c in caps_side])
    bande_t = (out["peau_w"][Tv] > 0).any(1) & (out["peau_w"][Tv] < 1).any(1)
    rap["volume_prep"].update({"triangles_peau": int(len(Tv)), "triangles_bouchons": int(sum(len(x) for x in caps_T)),
                               "volume_signe_repos_cm3": round(vol_signe(Vv, Tv_all), 3),
                               "aire_peau_bande_repos_cm2": round(float(aire_triangles(P, Tv[bande_t]).sum()), 3),
                               "aire_peau_totale_repos_cm2": round(float(aire_triangles(Vv, Tv_all).sum()), 3),
                               "duree_s": round(time.perf_counter() - t5, 1)})
    out["vol_bande_t"] = bande_t
    journal(f"volume : {rap['volume_prep']}")
    np.savez(sortie / "deformable.npz", **out)
    rap["r_peau"], rap["r_interface"], rap["r_faces"] = r_peau, r_int, R_FACES
    rap["duree_prep_s"] = round(time.perf_counter() - t0, 1)
    rap["pid"] = os.getpid()
    (sortie / "deformable.json").write_text(json.dumps(rap, ensure_ascii=False, indent=1, default=float),
                                            encoding="utf-8")
    journal(f"prep fini en {rap['duree_prep_s']} s")


# ------------------------------------------------------------------------------------------------ travail
class Contexte:
    def __init__(self, a):
        self.sortie = Path(a.sortie)
        self.meta = json.loads((self.sortie / "prep.json").read_text(encoding="utf-8"))
        self.rap = json.loads((self.sortie / "deformable.json").read_text(encoding="utf-8"))
        self.ev = ch.charger_scene_ref(self.sortie)
        self.cin = ce.Cinematique(ce.ddl_depuis_artefacts(RACINE))
        self.q_ref = self.meta["q_ref"]
        self.T_ref = {s: npm(self.cin.monde(s, self.q_ref)) for s in SITES}
        self.bd = Bande(self.T_ref["avant_bras.L"])
        d = np.load(self.sortie / "deformable.npz", allow_pickle=False)
        self.d = {k: d[k] for k in d.files}
        self.lo, self.h = self.d["grille_lo"], float(self.d["grille_h"])
        self.pieces_site = self.meta["pieces"]
        self.pieces = [n for n, s in self.pieces_site.items() if s in SITES]
        it = self.d["interface_test"] & ~self.d["interface_dans_os"]
        Xi = self.d["interface_X"][it]
        # sommets de test : peau (remaillage 0,25), interface (≈ 0,1 cm, hors des os), faces avec les autres sites
        self.test = {"X": np.concatenate([self.d["peau_X"], Xi, self.d["faces_X"]]),
                     "kb": np.concatenate([self.d["peau_kb"], self.d["interface_kb"][it], self.d["faces_kb"]]),
                     "type": np.concatenate([np.zeros(len(self.d["peau_X"]), int), np.ones(len(Xi), int),
                                             np.full(len(self.d["faces_X"]), 2)]),
                     "secteur": np.concatenate([self.d["peau_secteur"], self.d["interface_secteur"][it],
                                                self.d["faces_secteur"]])}
        self.test["w"] = self.bd.w(self.test["X"])
        self.n_peau = len(self.d["peau_X"])
        # bord dense de chaque moitié : (type, X, kb, w, rayon) ; l'interface dans un os n'est pas de la chair
        hors_os = ~self.d["interface_dans_os"]
        wi = np.full(int(hors_os.sum()), 0.5)
        self.dense = [("peau", self.d["dense_X"], self.d["dense_kb"], self.d["dense_w"], self.rap["r_peau"]),
                      ("interface", self.d["interface_X"][hors_os], self.d["interface_kb"][hors_os], wi,
                       self.rap["r_interface"]),
                      ("faces", self.d["faces_X"], self.d["faces_kb"], self.d["faces_w"], self.rap["r_faces"])]
        # au repos : sommets de test déjà dans une pièce (ce n'est pas de la chair : exclus pour cette pièce),
        # sommets de pièce déjà dans une moitié (exclus des « pièces dans la chair »)
        self.dans_piece_repos = {}
        self.piece_dans_moitie_repos = {}
        for nom in self.pieces:
            self.dans_piece_repos[nom] = self.ev.profondeur_piece(nom, self.test["X"]) > cc.TOL_CM
            V = self.ev.pieces[nom]["co"]
            u, _, _ = dans_U(self.ev, V)
            wv = self.bd.w(V)
            self.piece_dans_moitie_repos[nom] = {g: u & moitie_de(wv, g) for g in "AB"}


def transfos_pose(ctx, q):
    T = {s: npm(ctx.cin.monde(s, q)) for s in SITES}
    M = {s: T[s] @ cc.inv(ctx.T_ref[s]) for s in SITES}
    return T, M


def poser(ctx, M, X, kb, w):
    """Φ_q(X) : DQS entre bras.L et le site B de chaque point."""
    Y = np.empty_like(X)
    for k, s in enumerate(SITES_B):
        m = kb == k
        if m.any():
            Y[m] = cd.deformer(X[m], w[m], M["bras.L"], M[s])
    return Y


def moitie_de(w, moitie):
    return w <= 0.5 if moitie == "A" else w > 0.5


def dans_l_image(ctx, M, P, moitie, rigide):
    """Pour chaque point posé P[i] : un antécédent dans U ∩ moitié ? -> (masque, antécédent)."""
    ok = np.zeros(len(P), bool)
    Xr = np.full((len(P), 3), np.nan)
    for k, s in enumerate(SITES_B):
        if rigide and k == 1:
            break
        I, W, X = cd.antecedents(P, M["bras.L"], M[s], ctx.bd.w, moitie)
        if not len(I):
            continue
        # crible sûr (δ_U 1-lipschitzien) puis appartenance exacte à U
        c = cc.crible(ctx.d["delta_U"], ctx.lo, ctx.h, X, tol=0.0)
        I, X = I[c], X[c]
        if not len(I):
            continue
        u, _os, kb = dans_U(ctx.ev, X)
        if not rigide:
            u &= kb == k
        I, X = I[u], X[u]
        ok[I] = True
        Xr[I] = X
    return ok, Xr


def kd_de(Y):
    kd = kdtree.KDTree(len(Y))
    for i, y in enumerate(Y.tolist()):
        kd.insert(y, i)
    kd.balance()
    return kd


K_LOCAL = 8


def sigma_local(ctx, M, X, kb):
    """σ_max de DΦ en chaque point (différences centrées) ; 1 hors de la bande (rigide)."""
    w = ctx.bd.w(X)
    sig = np.ones(len(X))
    m = (w > 0) & (w < 1)
    for k, s in enumerate(SITES_B):
        mk = m & (kb == k)
        if mk.any():
            _, sig[mk] = cd.jacobien(X[mk], ctx.bd.w, M["bras.L"], M[s])
    return sig


def profondeurs(ctx, M, Pts, moitie, L=None):
    """(minorant, majorant) de la distance de chaque point Pts au bord de Φ(moitié), bord dense posé.

    Majorant = distance à l'échantillon posé le plus proche. Minorant = min sur les K_LOCAL échantillons posés les plus
    proches de (d_i − σ_loc·r_t), σ_loc = 1,1 × le plus grand σ_max de DΦ parmi ces échantillons (lipschitzien LOCAL :
    le lipschitzien global est dominé par les points près de l'axe, dans l'os, où l'angle φ n'est pas défini)."""
    lo_ = np.full(len(Pts), np.inf)
    up = np.full(len(Pts), np.inf)
    if not len(Pts):
        return lo_, up
    bb_lo, bb_hi = Pts.min(0) - cc.PLAFOND_CM - 1, Pts.max(0) + cc.PLAFOND_CM + 1
    for nom, X, kb, w, r in ctx.dense:
        m = moitie_de(w, moitie) | (np.abs(w - 0.5) < 1e-12)
        Xm, kbm, wm = X[m], kb[m], w[m]
        Y = poser(ctx, M, Xm, kbm, wm)
        sel = np.all((Y >= bb_lo) & (Y <= bb_hi), axis=1)
        Y, Xm, kbm = Y[sel], Xm[sel], kbm[sel]
        if not len(Y):
            continue
        kd = kd_de(Y)
        voisins = [kd.find_n(p, K_LOCAL) for p in Pts.tolist()]
        idx = sorted({i for v in voisins for _, i, _ in v})
        sig = np.ones(len(Y))
        if idx:
            sig[idx] = sigma_local(ctx, M, Xm[idx], kbm[idx])
        for n_, v in enumerate(voisins):
            if not v:
                continue
            ds = np.array([d for _, _, d in v])
            s_loc = 1.1 * max(float(sig[i]) for _, i, _ in v)
            up[n_] = min(up[n_], float(ds.min()))
            lo_[n_] = min(lo_[n_], float(ds.min()) - s_loc * r)
    up = np.minimum(up, cc.PLAFOND_CM)
    lo_ = np.clip(np.minimum(lo_, up), 0.0, None)
    return lo_, up


def lipschitz(ctx, M, rigide):
    """σ_max et det min de DΦ sur la bande (échantillon de la peau dense et de l'interface, 0 < w < 1)."""
    X = np.concatenate([ctx.dense[0][1], ctx.dense[1][1]])
    kb = np.concatenate([ctx.dense[0][2], ctx.dense[1][2]])
    w = ctx.bd.w(X)
    m = (w > 0) & (w < 1)
    X, kb, w = X[m], kb[m], w[m]
    rng = np.random.default_rng(0)
    sel = rng.choice(len(X), min(30000, len(X)), replace=False)
    X, kb, w = X[sel], kb[sel], w[sel]
    det = np.empty(len(X))
    smax = np.empty(len(X))
    for k, s in enumerate(SITES_B):
        mk = kb == k if not rigide else np.ones(len(X), bool) if k == 0 else np.zeros(len(X), bool)
        if mk.any():
            det[mk], smax[mk] = cd.jacobien(X[mk], ctx.bd.w, M["bras.L"], M[s])
    moit = {"A": w <= 0.5, "B": w > 0.5}
    return {"L": max(1.0, float(smax.max())) * 1.02, "sigma_max": float(smax.max()),
            "det_min": {k: float(det[v].min()) if v.any() else None for k, v in moit.items()},
            "points_det_negatif": {k: int((det[v] <= 0).sum()) for k, v in moit.items()}}


def peau_contre_peau(ctx, M):
    """Triangles de peau posés qui se coupent (test exact Blender, sans sommet commun) ; paires A / B."""
    X, T = ctx.d["peau_X"], ctx.d["peau_T"]
    Y = poser(ctx, M, X, ctx.d["peau_kb"], ctx.d["peau_w"])
    bvh = BVHTree.FromPolygons(Y.tolist(), T.tolist(), epsilon=0.0)
    paires = np.array([(i, j) for i, j in bvh.overlap(bvh) if i < j], np.int64).reshape(-1, 2)
    if len(paires):
        Ti, Tj = T[paires[:, 0]], T[paires[:, 1]]
        commun = (Ti[:, :, None] == Tj[:, None, :]).any((1, 2))
        paires = paires[~commun]
    wt = ctx.d["peau_w"][T].mean(1)
    sect = ctx.d["peau_secteur"][T[:, 0]]
    if not len(paires):
        return {"paires": 0, "paires_A_B": 0, "paires_A_B_par_secteur": {}}, np.zeros(len(X), bool)
    a = wt[paires[:, 0]] <= 0.5
    b = wt[paires[:, 1]] <= 0.5
    ab = paires[a != b]
    par_sect = {}
    for i, j in ab.tolist():
        for t in (i, j):
            k = int(sect[t])
            par_sect[k] = par_sect.get(k, 0) + 1
    flag = np.zeros(len(X), bool)
    flag[T[ab.ravel()].ravel()] = True
    return {"paires": int(len(paires)), "paires_A_B": int(len(ab)),
            "paires_A_B_par_secteur": {str(k): v for k, v in sorted(par_sect.items())},
            "paires_A_B_dans_le_pli": int(sum(1 for i, j in ab.tolist()
                                              if sect[i] in cd.SECTEURS_PLI or sect[j] in cd.SECTEURS_PLI)),
            "paires_A_B_hors_du_pli": int(sum(1 for i, j in ab.tolist()
                                              if sect[i] not in cd.SECTEURS_PLI and sect[j] not in cd.SECTEURS_PLI))}, flag


def volume(ctx, M):
    """Volume (cm³) du maillage fermé posé : nombre d'enroulement par colonnes dans les 3 directions (rayons
    multi-traversées), nœuds au pas PAS_VOLUME_CM d'un réseau fixe ; un nœud compte s'il a un enroulement ≥ 1 dans au
    moins 2 directions sur 3. -> (volume, aire de peau de la bande posée)."""
    X, T = ctx.d["vol_X"], ctx.d["vol_T"]
    Y = poser(ctx, M, X, ctx.d["vol_kb"], ctx.d["vol_w"])
    bvh = BVHTree.FromPolygons(Y.tolist(), T.tolist(), epsilon=0.0)
    h = cd.PAS_VOLUME_CM
    lo = np.floor(Y.min(0) / h) * h - h
    hi = np.ceil(Y.max(0) / h) * h + h
    n = np.round((hi - lo) / h).astype(int) + 1
    votes = np.zeros(tuple(n), np.int8)
    normales = np.cross(Y[T[:, 1]] - Y[T[:, 0]], Y[T[:, 2]] - Y[T[:, 0]])
    for ax in range(3):
        a1, a2 = [x for x in range(3) if x != ax]
        e = np.zeros(3)
        e[ax] = 1.0
        z = lo[ax] + np.arange(n[ax]) * h
        # léger décalage des colonnes (évite les rayons qui passent exactement sur une arête)
        dec = np.array([0.0, 0.0, 0.0])
        dec[a1], dec[a2] = 1.3e-4, 0.7e-4
        for i in range(n[a1]):
            for j in range(n[a2]):
                o = lo.copy() + dec
                o[a1] += i * h
                o[a2] += j * h
                o[ax] = lo[ax] - 1.0
                ts, sg = [], []
                org = Vector(o.tolist())
                t_acc = 0.0
                dernier = -1
                for _ in range(400):
                    loc, _nrm, fi, dist = bvh.ray_cast(org, Vector(e.tolist()))
                    if loc is None:
                        break
                    t_acc += dist
                    if fi != dernier:
                        ts.append(t_acc + o[ax])
                        sg.append(1 if normales[fi] @ e < 0 else -1)
                    dernier = fi
                    # pas de reprise > ulp float32 des BVH à 100 cm (7,6·10⁻⁶ cm)
                    t_acc += 1e-4
                    org = Vector((o + e * t_acc).tolist())
                if not ts:
                    continue
                wn = cd.nombre_d_enroulement_colonnes(ts, sg, z)
                idx = [None, None, None]
                idx[a1], idx[a2], idx[ax] = i, j, slice(None)
                votes[tuple(idx)] += (wn >= 1).astype(np.int8)
    vol = float((votes >= 2).sum()) * h ** 3
    bt = ctx.d["vol_bande_t"]
    nb = len(bt)
    aire = float(aire_triangles(Y, T[:nb][bt]).sum())
    return vol, aire


def mesurer_pose(ctx, tache):
    t0 = time.process_time()
    q = sp.pose_complete(tache, ctx.q_ref) if tache["origine"] in ("grille", "table") else dict(tache["q"])
    T, M = transfos_pose(ctx, q)
    rel_ref = cc.inv(ctx.T_ref["avant_bras.L"]) @ ctx.T_ref["radius.L"]
    rel = cc.inv(T["avant_bras.L"]) @ T["radius.L"]
    ecart = float(np.abs(rel - rel_ref).max())
    rigide = ecart < 1e-6
    res = {"id": tache["id"], "origine": tache["origine"], "niveau": tache.get("niveau"), "q": tache["q"],
           "flexion_deg": float(q.get("B3.L.flexion", 0.0)), "ecart_radius_avant_bras": ecart,
           "avant_bras_d_un_bloc": rigide}
    lip = lipschitz(ctx, M, rigide)
    res["jacobien"] = lip
    L = lip["L"]
    X, kb, w, typ, sect = (ctx.test[k] for k in ("X", "kb", "w", "type", "secteur"))
    W = poser(ctx, M, X, kb, w)
    tab = {}
    vers_ref = {s: ctx.T_ref[s] @ cc.inv(T[s]) for s in SITES}
    for g, h in (("A", "B"), ("B", "A")):
        mg = moitie_de(w, g)
        ig = np.nonzero(mg)[0]
        ok, Xr = dans_l_image(ctx, M, W[ig], h, rigide)
        ic = ig[ok]
        lo_, up = profondeurs(ctx, M, W[ic], h, L)
        prof_lo = np.full(len(X), -1.0)
        prof_up = np.full(len(X), -1.0)
        prof_lo[ic], prof_up[ic] = lo_, up
        cr = prof_lo > cc.TOL_CM
        cle = f"chair_{g}_dans_{h}"
        c = res[cle] = {"sommets_de_test": int(mg.sum()), "avec_antecedent": int(len(ic)),
                        "croises_minorant": int(cr.sum()), "croises_majorant": int((prof_up > cc.TOL_CM).sum()),
                        "minorant_max_cm": round(float(prof_lo.max()), 6),
                        "majorant_max_cm": round(float(prof_up.max()), 6)}
        if len(ic):
            k = int(np.argmax(prof_up))
            c.update({"sommet_majorant": k, "type_sommet_majorant": ["peau", "interface", "faces"][typ[k]],
                      "secteur_sommet_majorant": int(sect[k]), "xyz_ref": X[k].round(4).tolist()})
        ps = {}
        for s_ in range(cd.N_SECTEURS):
            m_ = sect == s_
            if m_.any() and (prof_up[m_] > 0).any():
                ps[str(s_)] = [round(float(prof_lo[m_].max()), 5), round(float(prof_up[m_].max()), 5)]
        c["par_secteur_minorant_majorant_cm"] = ps
        tab[f"lo_{g}_dans_{h}"] = prof_lo.astype(np.float32)
        tab[f"up_{g}_dans_{h}"] = prof_up.astype(np.float32)
        # chair contre os : sommets de test de la moitié g dans une pièce d'un site du coude (pièce par pièce)
        # (un sommet déjà dans la pièce au repos n'est pas de la chair pour cette pièce : exclu) ; « autre segment »
        # = les pièces des sites de l'autre segment, comme § 9.5 (c'est la colonne du critère) ; « même segment » :
        # information (la chair de la bande quitte son propre os)
        sites_autre = SITES_B if g == "A" else ("bras.L",)
        par_piece = {}
        prof_os = np.zeros(len(X))
        prof_os_hors = np.zeros(len(X))
        prof_os_meme = np.zeros(len(X))
        Wg = W[ig]
        for nom in ctx.pieces:
            s_p = ctx.pieces_site[nom]
            Y = cc.appliquer(vers_ref[s_p], Wg)
            p_ = ctx.ev.profondeur_piece(nom, Y)
            p_[ctx.dans_piece_repos[nom][ig]] = 0.0
            if (p_ > cc.TOL_CM).any():
                j = int(np.argmax(p_))
                par_piece[nom] = {"site": s_p, "autre_segment": s_p in sites_autre,
                                  "croises": int((p_ > cc.TOL_CM).sum()),
                                  "profondeur_max_cm": round(float(p_[j]), 6), "secteur": int(sect[ig[j]]),
                                  "type_sommet": ["peau", "interface", "faces"][typ[ig[j]]]}
            if s_p in sites_autre:
                prof_os[ig] = np.maximum(prof_os[ig], p_)
                if nom not in PIECES_A_PART:
                    prof_os_hors[ig] = np.maximum(prof_os_hors[ig], p_)
            else:
                prof_os_meme[ig] = np.maximum(prof_os_meme[ig], p_)
        res[f"chair_{g}_contre_os"] = {
            "croises": int((prof_os > cc.TOL_CM).sum()), "profondeur_max_cm": round(float(prof_os.max()), 6),
            "profondeur_max_hors_pieces_a_part_cm": round(float(prof_os_hors.max()), 6),
            "meme_segment_croises": int((prof_os_meme > cc.TOL_CM).sum()),
            "meme_segment_profondeur_max_cm": round(float(prof_os_meme.max()), 6), "par_piece": par_piece,
            "par_secteur_cm": {str(s_): round(float(prof_os[sect == s_].max()), 5) for s_ in range(cd.N_SECTEURS)
                               if (prof_os[sect == s_] > cc.TOL_CM).any()}}
        tab[f"os_{g}"] = prof_os.astype(np.float32)
        # pièces dans la chair : sommets des pièces des sites de l'autre segment, posés avec leur site, dans Φ(g)
        sites_h = ("bras.L",) if g == "B" else SITES_B
        pp = {}
        for nom in ctx.pieces:
            s_p = ctx.pieces_site[nom]
            if s_p not in sites_h:
                continue
            Vm = cc.appliquer(M[s_p], ctx.ev.pieces[nom]["co"])
            okp, _ = dans_l_image(ctx, M, Vm, g, rigide)
            okp &= ~ctx.piece_dans_moitie_repos[nom][g]      # déjà dans la moitié au repos : pas une entrée
            if not okp.any():
                continue
            lo_p, up_p = profondeurs(ctx, M, Vm[okp], g, L)
            if (lo_p > cc.TOL_CM).any() or (up_p > cc.TOL_CM).any():
                pp[nom] = {"site": s_p, "sommets_dans_la_chair": int(okp.sum()), "sur": int(len(Vm)),
                           "deja_dans_la_moitie_au_repos": int(ctx.piece_dans_moitie_repos[nom][g].sum()),
                           "minorant_max_cm": round(float(lo_p.max()), 6),
                           "majorant_max_cm": round(float(up_p.max()), 6)}
        res[f"pieces_dans_chair_{g}"] = pp
    pc, flag = peau_contre_peau(ctx, M)
    res["peau_contre_peau"] = pc
    tab["peau_traverse"] = flag
    if tache.get("volume"):
        v, aire = volume(ctx, M)
        res["volume"] = {"volume_cm3": round(v, 3), "aire_peau_bande_cm2": round(aire, 3)}
    res["cpu_s"] = round(time.process_time() - t0, 3)
    return res, tab


def mode_travail(a):
    ctx = Contexte(a)
    taches = json.loads(Path(a.taches).read_text(encoding="utf-8"))
    dossier = ctx.sortie / "resultats_deformable"
    dossier.mkdir(exist_ok=True)
    for t in taches:
        f = dossier / f"{t['id']}.json"
        if f.is_file():
            continue
        res, tab = mesurer_pose(ctx, t)
        res["pid"] = os.getpid()
        np.savez(dossier / f"{t['id']}.npz", **tab)
        f.write_text(json.dumps(res, ensure_ascii=False, default=float), encoding="utf-8")
        journal(f"pose {t['id']} flexion {res['flexion_deg']} : A dans B {res['chair_A_dans_B']['majorant_max_cm']}"
                f" ; B dans A {res['chair_B_dans_A']['majorant_max_cm']} ; os {res['chair_A_contre_os']['profondeur_max_cm']}"
                f"/{res['chair_B_contre_os']['profondeur_max_cm']} ; L {res['jacobien']['L']:.3f} ; cpu {res['cpu_s']} s")


def main():
    a = arguments()
    if a.mode == "prep":
        mode_prep(a)
    else:
        mode_travail(a)


if __name__ == "__main__":
    main()
