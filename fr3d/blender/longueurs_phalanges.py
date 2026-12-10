"""FR3DV2-29 — longueurs des phalanges : référence de peau par doigt et décomposition placement / longueur / section
(docs/FR3DV2-29-longueurs-phalanges.md §§ 2.3, 3, 4). Mesure seulement : rien n'est modifié dans le dépôt.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/longueurs_phalanges.py -- \
        --bundle <dossier>/human_base_meshes_bundle.blend --cache <out/enveloppes de FR3DV2-24> \
        --peau <sortie de la passe 2 de FR3DV2-26 : out/surface/r1_doigts_L> \
        --sortie fr3d/articulations/longueurs_phalanges.json

Les longueurs de B5 (§ 1, § 2.1) sont celles de `fr3d.checks.longueurs_phalanges` (Python pur), recopiées dans
l'artefact. Le placement de S1 est relu dans `recalage_main_b5_arc_27_18.json` (modèle courant), pas recalculé.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import numpy as np  # noqa: E402

from fr3d.articulations import b5_main as B5  # noqa: E402
from fr3d.blender import recalage_main as RM  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402
from fr3d.checks import longueurs_phalanges as LP  # noqa: E402

DEBUT = time.time()
RECALAGE = "fr3d/articulations/recalage_main_b5_arc_27_18.json"
A_TENON, B_CHAPE = B5.PARAMS.charniere.rayon_tenon, B5.PARAMS.charniere.distance_pont   # § 4, S2 : 0,30 / 0,63 cm
N_RAYONS_INSCRIT = 16
TYPES_CHARNIERE = ("_axe", "_joue_", "_pont", "_tenon", "_bec_", "_manchon")


def journal(msg):
    print(f"[longueurs {time.time() - DEBUT:7.1f} s] {msg}", flush=True)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--bundle", required=True)
    p.add_argument("--cache", required=True)
    p.add_argument("--peau", required=True)
    p.add_argument("--sortie", required=True)
    p.add_argument("--recalages", nargs="*", default=[],
                   help="§ 6, pour lecture : nom=chemin de sorties de longueurs_phalanges_recalage.py, résumées ici")
    p.add_argument("--effets", help="§ 5 : sortie de fr3d.checks.longueurs_phalanges_effets, recopiée ici")
    return p.parse_args(argv)


def complements(a):
    """§ 6, pour lecture : résumés des recalages rejoués aux longueurs modifiées, et effets sur la pince."""
    out = {"recalages_rejoues": {}, "effets": None}
    for e in a.recalages:
        nom, chemin = e.split("=", 1)
        r = json.loads(Path(chemin).read_text(encoding="utf-8"))
        t = r["distances_cm"]["apres_angles"]
        out["recalages_rejoues"][nom] = {
            "tous": t["tous"], "par_doigt": {f: t[f]["tout"] for f in LP.DOIGTS5},
            "par_phalange": {f: {p: t[f][p] for p in t[f] if p != "tout"} for f in LP.DOIGTS5},
            "bouts_cm": r["bout_des_doigts_apres_angles_cm"],
            "angles_deg": {k: v["retenu_deg"] for k, v in r["etape2_angles"]["articulations"].items()},
            "hors_des_butees": r["etape2_angles"]["angles_hors_des_butees_de_B5"]}
    if a.effets:
        out["effets"] = json.loads(Path(a.effets).read_text(encoding="utf-8"))
    return out


def r4(x):
    return None if x is None else round(float(x), 4)


# ------------------------------------------------------------------------------------------------ peau : doigts
def doigts_silhouette(co, tri, W_s, axe, v_monde):
    """Branches de la main (FR3DV2-26 § 8.2, `lignes_mediane` inchangée), nommées comme dans `recalage_main`."""
    branches, info = RM.lignes_mediane(co, tri, W_s, axe)
    if len(branches) != 5:
        raise SystemExit(f"{len(branches)} branches de doigts au lieu de 5 : {info}")
    pouce = min(branches, key=lambda b: b["separation_cm"])
    autres = sorted([b for b in branches if b is not pouce], key=lambda b: float(b["centroides"][0] @ v_monde))
    return {"pouce": pouce, **dict(zip(B5.DOIGTS, autres))}, info


def bout_et_incertitude(co, W_s, bout):
    """§ 2.4 : écart du sommet `bout` au point le plus distal du maillage dans la direction W_s → bout (sommets à moins
    de 1 cm du bout)."""
    d = (bout - W_s) / np.linalg.norm(bout - W_s)
    proches = co[np.linalg.norm(co - bout, axis=1) < 1.0]
    return float((proches @ d).max() - bout @ d)


def rayon_inscrit(bvh, cen):
    """§ 4 révision 1 : à chaque centroïde, plus petite distance au maillage sur 16 rayons du plan normal."""
    from mathutils import Vector
    out = np.full(len(cen), np.nan)
    for i in range(len(cen)):
        t = cen[min(i + 1, len(cen) - 1)] - cen[max(i - 1, 0)]
        t /= np.linalg.norm(t)
        e1 = np.cross(t, [0.0, 0.0, 1.0] if abs(t[2]) < 0.9 else [1.0, 0.0, 0.0])
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(t, e1)
        best = np.inf
        for k in range(N_RAYONS_INSCRIT):
            a = 2 * math.pi * k / N_RAYONS_INSCRIT
            d = math.cos(a) * e1 + math.sin(a) * e2
            hit = bvh.ray_cast(Vector(cen[i].tolist()), Vector(d.tolist()), 5.0)
            if hit[0] is not None:
                best = min(best, float(hit[3]))
        out[i] = best if np.isfinite(best) else np.nan
    return out


def projeter(cen, X):
    """Projection de chaque point sur la polyligne : (abscisse curviligne, avant le premier centroïde ?)."""
    seg = np.diff(cen, axis=0)
    L = np.linalg.norm(seg, axis=1)
    arc0 = np.concatenate([[0.0], np.cumsum(L)])
    s_out = np.empty(len(X))
    avant = np.zeros(len(X), bool)
    for n, x in enumerate(X):
        t = np.clip(((x - cen[:-1]) * seg).sum(1) / (L * L), 0.0, 1.0)
        q = cen[:-1] + t[:, None] * seg
        k = int(np.argmin(np.linalg.norm(q - x, axis=1)))
        s_out[n] = arc0[k] + t[k] * L[k]
        avant[n] = k == 0 and ((x - cen[0]) @ seg[0]) < 0
    return s_out, avant, arc0


# ------------------------------------------------------------------------------------------------ B5 : longueurs modifiées
def axe_doigt(d):
    """(origine, direction, cumul des centres depuis l'origine) dans le repère de construction."""
    p = B5.PARAMS
    if d == "pouce":
        rp = B5.repere_pouce(p)
        L = p.longueurs("pouce")
        return np.array(rp["C"]), np.array(rp["t"]), np.cumsum([0.0, *L]), ("pouce_mc", "pouce_p1", "pouce_p2")
    c = B5.centres_doigt(d, p)
    L = p.longueurs(d)[1:]
    return (np.array(c["mcp"]), np.array(B5.repere()["u"]), np.cumsum([0.0, *L]),
            tuple(f"{d}_{ph}" for ph in B5.PHALANGES))


def deformer(P, os_p, facteurs):
    """§ 4, S2 : phalanges du doigt f multipliées par facteurs[f] (pouce : p1 et p2, pas le métacarpien) ; dans un os,
    la charnière proximale (s ≤ 0,30) suit le centre proximal, le fût est étiré, la charnière distale / le bout
    (s ≥ L − 0,63) sont translatés. Repère de construction."""
    Q = P.copy()
    for d, lam in facteurs.items():
        o, u, J, os_ = axe_doigt(d)
        Lp = np.diff(J)
        Ln = Lp.copy()
        premier = 1 if d == "pouce" else 0
        Ln[premier:] *= lam
        Jn = np.concatenate([[0.0], np.cumsum(Ln)])
        for i, ob in enumerate(os_):
            m = os_p == ob
            if not m.any():
                continue
            s = (P[m] - o) @ u
            r = s - J[i]
            a, b = A_TENON, Lp[i] - B_CHAPE
            rn = np.where(r <= a, r, np.where(r >= b, r + (Ln[i] - Lp[i]),
                                               a + (r - a) * (Ln[i] - B_CHAPE - a) / (b - a)))
            Q[m] += np.outer(Jn[i] + rn - s, u)
    return Q


class CentresModifies:
    """Le temps d'un calcul, `centres_doigt` / `centres_pouce` de B5 rendent les centres des longueurs modifiées
    (mêmes MCP, même CMC) : `transformations` tourne alors autour des centres déplacés. Rien n'est écrit dans B5."""

    def __init__(self, facteurs):
        self.f = facteurs
        self.cd, self.cp = B5.centres_doigt, B5.centres_pouce

    def __enter__(self):
        cd, cp, f = self.cd, self.cp, self.f

        def centres_doigt(d, p=B5.PARAMS):
            c = cd(d, p)
            if d not in f:
                return c
            L = [x * f[d] for x in p.longueurs(d)[1:]]
            u, m = np.array(B5.repere()["u"]), np.array(c["mcp"])
            return {"mcp": c["mcp"], "ipp": tuple(m + L[0] * u), "ipd": tuple(m + (L[0] + L[1]) * u),
                    "bout": tuple(m + sum(L) * u)}

        def centres_pouce(p=B5.PARAMS):
            c = cp(p)
            if "pouce" not in f:
                return c
            L = p.longueurs("pouce")
            t, C = np.array(B5.repere_pouce(p)["t"]), np.array(c["cmc"])
            l1, l2 = L[1] * f["pouce"], L[2] * f["pouce"]
            return {"cmc": c["cmc"], "pouce_mcp": c["pouce_mcp"], "pouce_ip": tuple(C + (L[0] + l1) * t),
                    "bout": tuple(C + (L[0] + l1 + l2) * t)}
        B5.centres_doigt, B5.centres_pouce = centres_doigt, centres_pouce
        return self

    def __exit__(self, *a):
        B5.centres_doigt, B5.centres_pouce = self.cd, self.cp


# ------------------------------------------------------------------------------------------------ comptes
def compte(dist, doigt):
    out = {}
    for f in LP.DOIGTS5 + ("tous",):
        m = np.ones(len(dist), bool) if f == "tous" else doigt == f
        dd = dist[m]
        h = dd[dd > 0]
        out[f] = {"n": int(m.sum()), "hors": int(len(h)), "somme_profondeur_cm": r4(h.sum()),
                  "profondeur_moyenne_cm": r4(h.mean()) if len(h) else 0.0, "p95_cm": r4(np.percentile(dd, 95))}
    return out


def type_piece(nom):
    court = nom.replace("FR2_sq_main_", "").rsplit(".", 1)[0]
    if any(t in court for t in TYPES_CHARNIERE):
        return "charniere"
    if court.endswith("_bout"):
        return "bout"
    return "fut"


def main():
    from fr3d.blender import exploration_dummy13 as ex
    a = arguments()
    sc = ex.scene_vide()
    s_obj, _, s_info = ex.silhouette(sc, Path(a.bundle), 2)
    me = s_obj.data
    me.calc_loop_triangles()
    tri = [tuple(t.vertices) for t in me.loop_triangles]
    co = np.array([tuple(v.co) for v in me.vertices])
    sil = RM.Silhouette(co, tri)
    journal(f"silhouette : {len(co)} sommets")

    meta = json.loads((Path(a.cache) / "cache.json").read_text(encoding="utf-8"))
    q_ref = meta["ref"]["q"]
    cin = ce.Cinematique(ce.ddl_depuis_artefacts(RACINE))
    T_ref = np.array(cin.monde("doigts.L", q_ref), float)
    rec = json.loads((RACINE / RECALAGE).read_text(encoding="utf-8"))
    if rec["pose_de_reference"]["q"] != q_ref:
        raise SystemExit("la pose de référence du cache n'est pas celle du recalage relu")
    G = np.eye(4)
    G[:3, :3], G[:3, 3] = np.array(rec["etape1_rigide"]["R"]), np.array(rec["etape1_rigide"]["t_cm"])
    angles = {k: v["retenu_deg"] for k, v in rec["etape2_angles"]["articulations"].items()}
    M_ref = G @ T_ref
    ms = json.loads((RACINE / "fr3d/exploration/mesures_silhouette.json").read_text(encoding="utf-8"))
    rep = B5.repere()
    v_monde = T_ref[:3, :3] @ np.array(rep["v"], float)

    # ---------------- § 2.3 : la peau, par doigt, des deux côtés
    peau = {}
    branches_G = None
    for cote, cle in (("G", "details_silhouette"), ("D", "details_silhouette_cote_droit")):
        ds = ms[cle]
        W_s = np.array(ds["poignet_apose_xyz"], float)
        C_s = np.array(ds["coude_apose_xyz"], float)
        axe = (W_s - C_s) / np.linalg.norm(W_s - C_s)
        c_ = co if cote == "G" else co * np.array([-1.0, 1.0, 1.0])   # côté droit ramené à gauche par le miroir X
        br, info = doigts_silhouette(c_, tri, W_s, axe, v_monde)
        if cote == "G":
            branches_G = br
        peau[cote] = {"W_s": W_s.round(4).tolist(), "longueur_main_source_cm": r4(ds["longueur_main_le_long_de_l_axe"]),
                      "poignet_z_source_cm": ds["poignet_z_apose"], "bout_doigts_z_source_cm": ds["bout_doigts_z_apose"],
                      "main": info, "doigts": {}}
        for f in LP.DOIGTS5:
            b = br[f]
            peau[cote]["doigts"][f] = {"bout_s": b["bout"].round(4).tolist(),
                                       "corde_W_bout_cm": r4(np.linalg.norm(b["bout"] - W_s)),
                                       "incertitude_bout_cm": r4(bout_et_incertitude(c_, W_s, b["bout"])),
                                       "separation_geodesique_cm": b["separation_cm"],
                                       "longueur_branche_cm": r4(b["longueur_cm"])}
        z_bout = float(min(br[f]["bout"][2] for f in B5.DOIGTS))
        peau[cote]["bout_le_plus_bas_z_cm"] = r4(z_bout)
        journal(f"peau {cote} : { {f: peau[cote]['doigts'][f]['corde_W_bout_cm'] for f in LP.DOIGTS5} }")

    # ---------------- § 1 / 2.1 : B5 (Python pur), portée, corde recalée
    b5 = LP.mesurer()
    if not b5["invariance_tenue"]:
        raise SystemExit(f"§ 1 : longueurs dépendantes de la pose ({b5['invariance_max_cm']} cm) : arrêt")
    W_sq = np.array(rep["W"], float)
    Tb = RM.pose_b5(angles)
    W1 = RM.appliquer(M_ref, W_sq[None])[0]
    W0 = RM.appliquer(T_ref, W_sq[None])[0]
    Trep = {o: RM.m4(r) for o, r in B5.transformations_repos().items()}
    par_doigt = {}
    for f in LP.DOIGTS5:
        o = "pouce_p2" if f == "pouce" else f"{f}_p3"
        c = B5.centres_pouce() if f == "pouce" else B5.centres_doigt(f)
        tip = np.array([c["bout"]], float)
        b_rec = RM.appliquer(M_ref @ Tb[o], tip)[0]
        b_rep = RM.appliquer(T_ref @ Trep[o], tip)[0]
        D_rec = float(np.linalg.norm(b_rec - W1))
        D_rep = float(np.linalg.norm(b_rep - W0))
        e = {"portee_B5_cm": r4(b5["portee_B5_cm"]["G"][f]), "corde_B5_repos_cm": r4(D_rep),
             "corde_B5_recalee_cm": r4(D_rec), "bout_B5_recale": b_rec.round(4).tolist(),
             "distance_bout_recale_au_bout_peau_cm": r4(np.linalg.norm(b_rec - branches_G[f]["bout"]))}
        for cote in ("G", "D"):
            Ds = peau[cote]["doigts"][f]["corde_W_bout_cm"]
            e[f"delta_min_{cote}_cm"] = r4(Ds - b5["portee_B5_cm"]["G"][f])
        e["delta_pose_appariee_G_cm"] = r4(peau["G"]["doigts"][f]["corde_W_bout_cm"] - D_rec)
        e["corde_peau_G_moins_D_cm"] = r4(peau["G"]["doigts"][f]["corde_W_bout_cm"]
                                          - peau["D"]["doigts"][f]["corde_W_bout_cm"])
        par_doigt[f] = e
    journal(f"par doigt : { {f: (par_doigt[f]['delta_min_G_cm'], par_doigt[f]['delta_pose_appariee_G_cm']) for f in LP.DOIGTS5} }")

    # ---------------- § 4 : points de peau, états S0 → S3
    z = np.load(a.peau + ".npz", allow_pickle=True)
    jp = json.loads(Path(a.peau + ".json").read_text(encoding="utf-8"))
    P, piece = z["P"].astype(float), z["piece"]
    noms = np.array(jp["noms_pieces"])[piece]
    os_p = np.array(RM.os_des_pieces(jp["noms_pieces"]))[piece]
    doigt = np.array([RM.doigt_phalange(o)[0] for o in os_p])
    types = np.array([type_piece(n) for n in noms])

    def poser(Q, M, T):
        X = np.empty_like(Q)
        for o in set(os_p.tolist()):
            m = os_p == o
            X[m] = RM.appliquer(M @ T[o], Q[m])
        return X

    d0 = sil.distance(RM.appliquer(T_ref, P))
    journal(f"S0 : {int((d0 > 0).sum())} hors du corps (14 910 attendus)")
    d0r = sil.distance(poser(P, T_ref, Trep))
    X1 = poser(P, M_ref, Tb)
    d1 = sil.distance(X1)
    journal(f"S1 : {int((d1 > 0).sum())} hors du corps (2 288 attendus)")

    facteurs = {}
    L_G = LP.longueurs()
    for f in LP.DOIGTS5:
        Lph = sum(L_G[f][ph] for ph in LP.PIECES_DOIGT[f] if not (f == "pouce" and ph == "mc"))
        facteurs[f] = 1.0 + par_doigt[f]["delta_pose_appariee_G_cm"] / Lph
        par_doigt[f]["facteur_S2"] = round(facteurs[f], 6)
        par_doigt[f]["somme_phalanges_cm"] = r4(Lph)
    P2 = deformer(P, os_p, facteurs)
    with CentresModifies(facteurs):
        Tb2 = RM.pose_b5(angles)
        X2 = poser(P2, M_ref, Tb2)
        tips2 = {}
        for f in LP.DOIGTS5:
            o = "pouce_p2" if f == "pouce" else f"{f}_p3"
            c = B5.centres_pouce() if f == "pouce" else B5.centres_doigt(f)
            tips2[f] = RM.appliquer(M_ref @ Tb2[o], np.array([c["bout"]], float))[0]
    for f in LP.DOIGTS5:
        par_doigt[f]["corde_B5_S2_cm"] = r4(np.linalg.norm(tips2[f] - W1))
        par_doigt[f]["corde_S2_moins_peau_G_cm"] = r4(np.linalg.norm(tips2[f] - W1)
                                                      - peau["G"]["doigts"][f]["corde_W_bout_cm"])
    d2 = sil.distance(X2)
    journal(f"S2 : {int((d2 > 0).sum())} hors du corps")
    d2p = sil.distance(RM.appliquer(T_ref, P2))   # ordre inverse : longueur d'abord, sur S0
    journal(f"S2' (longueur sur S0) : {int((d2p > 0).sum())} hors du corps")

    # S3 (révision 1 du § 4) : section / placement résiduel / avant la commissure, sur les points dehors
    section, r_ins = {}, {}
    for f in LP.DOIGTS5:
        cen = branches_G[f]["centroides"]
        r_ins[f] = rayon_inscrit(sil.bvh, cen)
        _, _, arc0 = projeter(cen, cen[:1])
        r_in = r_ins[f]
        section[f] = {"rayon_inscrit_peau_cm": {"min": r4(np.nanmin(r_in)), "mediane": r4(np.nanmedian(r_in)),
                                                "max": r4(np.nanmax(r_in))},
                      "part_de_la_ligne_mediane_sous_rayon_joue_0_63": r4(np.mean(r_in < 0.63)),
                      "part_de_la_ligne_mediane_sous_rayon_fut_0_28": r4(np.mean(r_in < 0.28)),
                      "profil_rayon_inscrit": [[r4(x), r4(y)] for x, y in zip(arc0, r_in)]}

    def classer(X, dist):
        classe = np.full(len(P), "", dtype=object)
        for f in LP.DOIGTS5:
            cen, r_in = branches_G[f]["centroides"], r_ins[f]
            o, u, _, _ = axe_doigt(f)
            idx = np.nonzero((doigt == f) & (dist > 0))[0]
            s, avant, arc0 = projeter(cen, X[idx])
            ok = np.isfinite(r_in)
            r_loc = np.interp(s, arc0[ok], r_in[ok])
            rel = P[idx] - o
            rho = np.linalg.norm(rel - np.outer(rel @ u, u), axis=1)
            classe[idx] = np.where(avant, "avant_commissure", np.where(rho > r_loc, "section", "placement_residuel"))
        return classe

    def parts(classe, dist):
        out = {}
        dehors = dist > 0
        for f in LP.DOIGTS5 + ("tous",):
            mf = np.ones(len(P), bool) if f == "tous" else doigt == f
            out[f] = {}
            for c_ in ("section", "placement_residuel", "avant_commissure"):
                k = mf & dehors & (classe == c_)
                out[f][c_] = {"n": int(k.sum()), "somme_profondeur_cm": r4(dist[k].sum())}
            out[f]["par_type"] = {}
            for t in ("fut", "charniere", "bout"):
                k = mf & dehors & (types == t)
                out[f]["par_type"][t] = {"n": int(k.sum()), "somme_profondeur_cm": r4(dist[k].sum())}
        return out

    art = {"ticket": "FR3DV2-29", "sha_reference": "1db6678",
           "section": "docs/FR3DV2-29-longueurs-phalanges.md §§ 1 à 5 (méthode), § 6 (chiffres)",
           "nature": "mesure : rien n'est modifié dans B5, la pose, la silhouette ni les contrôles",
           "silhouette": s_info, "b5": b5, "peau": peau, "par_doigt": par_doigt,
           "points": {"source": "doigts.L, passe 2 de FR3DV2-26 (δ_s 0,1 cm, graine 26)", "n": int(len(P)),
                      "placement_S1": RECALAGE},
           "etats": {"S0_pose_de_reference_construction": compte(d0, doigt),
                     "S0_pose_de_reference_repos_courant": compte(d0r, doigt),
                     "S1_placement": compte(d1, doigt), "S2_placement_longueur": compte(d2, doigt),
                     "S2p_longueur_seule_sur_S0": compte(d2p, doigt)},
           "S3": parts(classer(X2, d2), d2),
           "S3_sur_S1_pour_lecture": parts(classer(X1, d1), d1),
           "section_peau": section, "complements": complements(a), "duree_s": round(time.time() - DEBUT, 1)}
    Path(a.sortie).write_text(json.dumps(art, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    journal(f"écrit {a.sortie}")


if __name__ == "__main__":
    main()
