"""FR3DV2-39 A1 — peau continue du coude par relaxation ARAP de surface, secteurs 10, 11, 12 en recouvrement : passe
Blender (définitions : fr3d/checks/chair_a1.py ; note : docs/FR3DV2-39-chair-deformable-a1.md).

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/chair_deformable_coude_a1.py -- \
        --mode resolution --sortie <dossier des preps du pilote> --sens flexion|extension
    blender ... -- --mode rendu --sortie <dossier> --angle 145

`resolution` : continuation de la référence (17°) vers 145° (flexion) ou vers −1° (extension), pas de 1° ; à chaque
angle : ARAP local / global, projections (os, peau / peau, volet B sous le volet A), puis les mesures de la porte 2 (det J
de chaque triangle) et ce qui sort de la résolution sans autre calcul (contacts résiduels, os résiduel, glissement des
volets). Écrit <sortie>/a1/<sens>_<angle>.npz (positions) et .json (mesures).
`rendu` : une vue latérale large de la peau posée à l'angle donné.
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

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

from fr3d.blender import chair_coude as ch  # noqa: E402
from fr3d.blender import enveloppes as env  # noqa: E402
from fr3d.checks import chair_a1 as a1  # noqa: E402
from fr3d.checks import chair_coude as cc  # noqa: E402
from fr3d.checks import chair_deformable as cd  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402

DEBUT = time.time()
DDL = "B3.L.flexion"
SITES = ("bras.L", "avant_bras.L", "radius.L")
SITES_B = ("avant_bras.L", "radius.L")
PIECES_A_PART = ("FR2_sq_coude_pont.L", "FR2_sq_coude_fut_avant_bras.L")
D_PROCHE_CM = 1.0          # deux triangles dont les centres au repos sont à moins de 1 cm : même nappe (repli), pas
#                            un contact entre deux surfaces -> non projetés, comptés à part
CONTACT_TOUS_LES = 3       # projection peau / peau toutes les 3 itérations (et à la dernière)
R_VOLET_CM = 0.5


JOURNAL_FICHIER = None


def journal(msg):
    ligne = f"[chair_a1 {time.strftime('%H:%M:%S')} {time.time() - DEBUT:7.1f} s pid {os.getpid()}] {msg}"
    print(ligne, flush=True)
    if JOURNAL_FICHIER is not None:          # la sortie standard de Blender n'arrive pas dans le journal du lanceur
        with open(JOURNAL_FICHIER, "a", encoding="utf-8") as f:
            f.write(ligne + "\n")


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--mode", required=True, choices=("resolution", "rendu", "carte_det"))
    p.add_argument("--sortie", required=True)
    p.add_argument("--sens", choices=("flexion", "extension"))
    p.add_argument("--angle", type=float, default=145.0)
    # bord rigide lissé (14/12/2026) : largeur h de la rampe (cm) ; 0 = A1 à l'identique (frontière franche)
    p.add_argument("--rampe-cm", dest="rampe_cm", type=float, default=0.0)
    p.add_argument("--dossier", default=None, help="sous-dossier des résultats (défaut : a1.DOSSIER_RESULTATS)")
    return p.parse_args(argv)


def npm(M):
    return np.array(M, dtype=float)


class Peau:
    def __init__(self, sortie: Path):
        self.sortie = sortie
        self.prep = json.loads((sortie / "prep.json").read_text(encoding="utf-8"))
        self.rap = json.loads((sortie / "deformable.json").read_text(encoding="utf-8"))
        d = np.load(sortie / "deformable.npz", allow_pickle=False)
        X0, T0 = d["peau_X"], d["peau_T"].astype(np.int64)
        w0, kb0, s0 = d["peau_w"], d["peau_kb"], d["peau_secteur"]
        self.c = a1.decouper_volets(T0, w0, s0)
        o = self.c["orig"]
        self.V0, self.T = X0[o], self.c["T"]
        self.w, self.kb, self.sect = w0[o], kb0[o], s0[o]
        self.n = len(self.V0)
        self.libre, self.exclus = a1.libres_ancres(self.n, self.T, a1.libres_de_base(self.w, self.c["volet"]))
        self.cin = ce.Cinematique(ce.ddl_depuis_artefacts(RACINE))
        self.q_ref = self.prep["q_ref"]
        self.T_ref = {s: npm(self.cin.monde(s, self.q_ref)) for s in SITES}
        self.ev = ch.charger_scene_ref(sortie)
        self.pieces = [n for n, s in self.prep["pieces"].items() if s in SITES and n in self.ev.pieces]
        # par triangle : w moyen, site B majoritaire, secteur, centre au repos
        self.tw = self.w[self.T].mean(1)
        self.tkb = (self.kb[self.T].mean(1) > 0.5).astype(int)
        self.tsect = self.sect[self.T[:, 0]]
        self.tc0 = self.V0[self.T].mean(1)
        self.tri_bande = self.libre[self.T].any(1)
        # direction axiale (de A vers B) au repos, tangente à la peau, aux sommets A de la ligne de coupe
        P0, u, _L, _e1, _e2 = cd.repere(self.rap["bande"]["axe"])
        u_monde = self.T_ref["avant_bras.L"][:3, :3] @ u
        a = self.c["paires"][:, 0]
        N0 = a1.normales_sommets(self.V0, self.T[self.c["tri_volet"] == 0], self.n)[a]
        m0 = u_monde[None, :] - (N0 @ u_monde)[:, None] * N0
        self.m0 = m0 / np.linalg.norm(m0, axis=1, keepdims=True)
        self.paire_sect = self.sect[a]

    def M(self, angle):
        q = dict(self.q_ref)
        q[DDL] = float(angle)
        T = {s: npm(self.cin.monde(s, q)) for s in SITES}
        return {s: T[s] @ cc.inv(self.T_ref[s]) for s in SITES}

    def poser_dqs(self, M, idx=None):
        idx = np.arange(self.n) if idx is None else idx
        Y = np.empty((len(idx), 3))
        for k, s in enumerate(SITES_B):
            m = self.kb[idx] == k
            if m.any():
                Y[m] = cd.deformer(self.V0[idx][m], self.w[idx][m], M["bras.L"], M[s])
        return Y

    def coord_repos(self):
        """(λ, φ, secteur, ρ) des sommets au repos, au repère de l'avant-bras (celui de la bande du pilote)."""
        Td_inv = cc.inv(self.T_ref["avant_bras.L"])
        return cd.coordonnees(cc.appliquer(Td_inv, self.V0), self.rap["bande"]["axe"])

    def poser_rigide(self, M, cote):
        """Pose RIGIDE de chaque sommet avec l'os du côté `cote` (0 : bras.L ; 1 : son site de l'avant-bras) : la cible
        de la rampe du bord progressif."""
        Y = cc.appliquer(M["bras.L"], self.V0)
        for k, s in enumerate(SITES_B):
            m = (cote == 1) & (self.kb == k)
            if m.any():
                Y[m] = cc.appliquer(M[s], self.V0[m])
        return Y


# ------------------------------------------------------------------------------------------------ projections
class Contraintes:
    def __init__(self, pz: Peau):
        self.pz = pz
        F = np.nonzero(pz.libre)[0]
        self.F = F
        # os : profondeur au repos de chaque sommet libre dans chaque pièce -> tolérée (pont et fût : mesurés seulement) ;
        # distance au repos à la pièce : un sommet qui était dehors ne peut y entrer que s'il s'est déplacé (au repère
        # de la pièce) d'au moins cette distance -> crible exact avant le test de rayon
        self.rest_prof, self.rest_dist = {}, {}
        for nom in pz.pieces:
            self.rest_prof[nom] = pz.ev.profondeur_piece(nom, pz.V0[F])
            bvh = pz.ev.pieces[nom]["bvh"]
            self.rest_dist[nom] = np.array([bvh.find_nearest(p)[3] for p in pz.V0[F].tolist()])
        self.rest_os = {n: v for n, v in self.rest_prof.items() if n not in PIECES_A_PART}
        # peau / peau : paires de triangles qui se coupent déjà au repos (exclues)
        self.paires_repos = set(map(tuple, self.paires_coupees(pz.V0).tolist()))
        self.h_volet_repos = {v: s for v, (s, _q, _n) in self.hauteurs_volet(pz.V0).items()}
        self.h_volet_repos_max = max([0.0] + list(self.h_volet_repos.values()))
        journal(f"contraintes : {len(F)} libres ; paires coupées au repos {len(self.paires_repos)} ; sommets libres "
                f"dans une pièce au repos {sum(int((v > cc.TOL_CM).sum()) for v in self.rest_os.values())} ; volet B : "
                f"{len(self.h_volet_repos)} sommets au-dessus d'un triangle de A au repos, hauteur max "
                f"{self.h_volet_repos_max:.2e} cm")

    def paires_coupees(self, X):
        pz = self.pz
        tb = np.nonzero(pz.tri_bande)[0]
        bvh_b = BVHTree.FromPolygons(X.tolist(), pz.T[tb].tolist(), epsilon=0.0)
        bvh_a = BVHTree.FromPolygons(X.tolist(), pz.T.tolist(), epsilon=0.0)
        p = np.array(bvh_b.overlap(bvh_a), np.int64).reshape(-1, 2)
        if not len(p):
            return p
        p[:, 0] = tb[p[:, 0]]
        Ti, Tj = pz.T[p[:, 0]], pz.T[p[:, 1]]
        commun = (Ti[:, :, None] == Tj[:, None, :]).any((1, 2))
        # copies de la ligne de coupe : même sommet d'origine = sommet commun
        o = pz.c["orig"]
        commun |= (o[Ti][:, :, None] == o[Tj][:, None, :]).any((1, 2))
        p = p[~commun]
        p = np.sort(p, axis=1)
        return np.unique(p, axis=0)

    def candidats(self, nom, Y):
        """Indices (dans F) des sommets qui PEUVENT être dans la pièce (Y : au repère de repos de la pièce)."""
        pc = self.pz.ev.pieces[nom]
        bouge = np.linalg.norm(Y - self.pz.V0[self.F], axis=1)
        ok = np.all((Y >= pc["lo"]) & (Y <= pc["hi"]), axis=1)
        ok &= (bouge >= self.rest_dist[nom] - 1e-9) | (self.rest_prof[nom] > 0)
        return np.nonzero(ok)[0]

    def profondeur(self, nom, M):
        """Profondeur exacte de chaque sommet libre dans la pièce posée (0 dehors)."""
        pz = self.pz
        pc = pz.ev.pieces[nom]
        Y = cc.appliquer(cc.inv(M[pc["site"]]), self._X[self.F])
        out = np.zeros(len(self.F))
        for i in self.candidats(nom, Y).tolist():
            p = Y[i]
            if env.point_dedans(pc["bvh"], [float(x) for x in p]):
                out[i] = pc["bvh"].find_nearest(p.tolist())[3]
        return out

    def os(self, X, M):
        """Sommets libres ramenés hors des pièces (pas plus profond qu'au repos). -> nombre de sommets déplacés."""
        pz = self.pz
        F = self.F
        bouge = 0
        for nom, rest in self.rest_os.items():
            s = pz.ev.pieces[nom]["site"]
            pc = pz.ev.pieces[nom]
            Minv = cc.inv(M[s])
            Y = cc.appliquer(Minv, X[F])
            sel = self.candidats(nom, Y)
            for i in sel.tolist():
                p = Y[i]
                if not env.point_dedans(pc["bvh"], [float(x) for x in p]):
                    continue
                q, _n, _f, dist = pc["bvh"].find_nearest(p.tolist())
                if dist <= rest[i] + a1.TOL_PAS_CM:
                    continue
                q = np.array(q)
                dvec = (q - p) / max(dist, 1e-12)
                cible = q - dvec * rest[i] + dvec * a1.EPS_CONTACT_CM if rest[i] > 0 else q + dvec * a1.EPS_CONTACT_CM
                X[F[i]] = cc.appliquer(M[s], cible[None, :])[0]
                bouge += 1
        return bouge

    def peau(self, X, tours=3):
        """Paires de triangles (centres au repos à plus de D_PROCHE_CM) qui se coupent : les sommets libres passés
        derrière le plan du triangle d'en face y sont ramenés. Volet B : poussé sous le volet A. -> (projetés, paires)."""
        pz = self.pz
        tot = 0
        p = np.zeros((0, 2), np.int64)
        for _ in range(tours):
            p = self.paires_coupees(X)
            if len(p):
                garde = np.array([tuple(x) not in self.paires_repos for x in p.tolist()], bool)
                p = p[garde]
            loin = np.linalg.norm(pz.tc0[p[:, 0]] - pz.tc0[p[:, 1]], axis=1) > D_PROCHE_CM if len(p) else \
                np.zeros(0, bool)
            p = p[loin]
            if not len(p):
                break
            dep = np.zeros((pz.n, 3))
            cnt = np.zeros(pz.n)
            for ti, tj in p.tolist():
                for a_, b_ in ((ti, tj), (tj, ti)):
                    # le volet A n'est jamais poussé par le volet B : B passe dessous
                    if pz.c["tri_volet"][a_] == 0 and pz.c["tri_volet"][b_] == 1:
                        continue
                    Tb = X[pz.T[b_]]
                    nb = np.cross(Tb[1] - Tb[0], Tb[2] - Tb[0])
                    nb /= max(np.linalg.norm(nb), 1e-15)
                    if pz.c["tri_volet"][a_] == 1 and pz.c["tri_volet"][b_] == 0:
                        nb = -nb       # B sous A : « derrière » = au-dessus de A
                    for v in pz.T[a_].tolist():
                        if not pz.libre[v]:
                            continue
                        s = float((X[v] - Tb[0]) @ nb)
                        if s < 0:
                            dep[v] += (-s + a1.EPS_CONTACT_CM) * nb
                            cnt[v] += 1
            m = cnt > 0
            X[m] += dep[m] / cnt[m, None]
            tot += int(m.sum())
        return tot, p

    def hauteurs_volet(self, X):
        """Pour chaque sommet libre du volet B : (pied orthogonal dans un triangle du volet A à moins de R_VOLET_CM ?)
        -> {sommet: (hauteur s au-dessus de A, point q, normale n)}."""
        pz = self.pz
        tA = np.nonzero(pz.c["tri_volet"] == 0)[0]
        out = {}
        if not len(tA):
            return out
        bvh = BVHTree.FromPolygons(X.tolist(), pz.T[tA].tolist(), epsilon=0.0)
        for v in np.nonzero((pz.c["volet"] == 1) & pz.libre)[0].tolist():
            q, nrm, _f, _dist = bvh.find_nearest(X[v].tolist(), R_VOLET_CM)
            if q is None:
                continue
            q, nrm = np.array(q), np.array(nrm)
            d = X[v] - q
            s = float(d @ nrm)
            if np.linalg.norm(d - s * nrm) > 1e-6:
                continue
            out[v] = (s, q, nrm)
        return out

    def volet(self, X):
        """Volet B sous le volet A : un sommet libre du volet B dont le pied orthogonal tombe dans un triangle posé du
        volet A, à moins de R_VOLET_CM, ne doit pas être plus haut au-dessus de A qu'au repos (au repos, la surface
        courbe met déjà quelques sommets de B très légèrement « au-dessus » du plan d'un triangle de A : cette hauteur
        est tolérée, sinon la référence serait déformée) ; sinon il est ramené à cette hauteur (ou sous A, - 1 µm)."""
        bouge = 0
        for v, (s, q, nrm) in self.hauteurs_volet(X).items():
            permis = max(self.h_volet_repos.get(v, 0.0), 0.0)
            if s <= permis + 1e-9:
                continue
            X[v] = q + (permis if permis > 0 else -a1.EPS_CONTACT_CM) * nrm
            bouge += 1
        return bouge


# ------------------------------------------------------------------------------------------------ résolution
def mesures_angle(pz, ctr, X, M, angle, info):
    Rexp = a1.rotations_dqs(pz.tw, pz.tkb, M, SITES_B)
    det = a1.det_triangles(X, pz.V0, pz.T, Rexp)
    k = int(np.argmin(det))
    neg = det <= 0
    par_sect = {}
    for s_ in range(cd.N_SECTEURS):
        m = pz.tsect == s_
        if m.any():
            par_sect[str(s_)] = round(float(det[m].min()), 6)
    # contacts résiduels (toutes paires non adjacentes qui se coupent, hors celles du repos)
    p = ctr.paires_coupees(X)
    if len(p):
        p = p[np.array([tuple(x) not in ctr.paires_repos for x in p.tolist()], bool)]
    loin = np.linalg.norm(pz.tc0[p[:, 0]] - pz.tc0[p[:, 1]], axis=1) > D_PROCHE_CM if len(p) else np.zeros(0, bool)
    vol = pz.c["tri_volet"]
    ab = (vol[p[:, 0]] >= 0) & (vol[p[:, 1]] >= 0) & (vol[p[:, 0]] != vol[p[:, 1]]) if len(p) else np.zeros(0, bool)
    # os résiduel (pièces de tous les sites du coude, pont et fût à part) : profondeur au-delà du repos
    os_max, os_part = 0.0, {}
    ctr._X = X
    for nom in pz.pieces:
        dp = ctr.profondeur(nom, M)
        ex = np.maximum(dp - ctr.rest_prof[nom], 0.0)
        if nom in PIECES_A_PART:
            os_part[nom] = round(float(ex.max()), 6)
        else:
            os_max = max(os_max, float(ex.max()))
    # glissement des volets (secteurs 10, 11, 12)
    R_A = M["bras.L"][:3, :3]
    g = a1.glissement(X, pz.T, pz.c["paires"], pz.c["tri_volet"], pz.m0, R_A)
    gl = {}
    for s_ in a1.SECTEURS_COUPES:
        m = pz.paire_sect == s_
        if m.any():
            gl[str(s_)] = {"s_max_cm": round(float(g["s"][m].max()), 5), "s_min_cm": round(float(g["s"][m].min()), 5),
                           "cisaillement_max_cm": round(float(np.abs(g["cisaillement"][m]).max()), 5),
                           "normale_min_cm": round(float(g["normale"][m].min()), 5),
                           "normale_max_cm": round(float(g["normale"][m].max()), 5),
                           "ecart_max_cm": round(float(g["ecart"][m].max()), 5), "sommets": int(m.sum())}
    dep = np.linalg.norm(X - pz.poser_dqs(M), axis=1)
    return {"flexion_deg": angle, **info,
            "det_J": {"min": round(float(det[k]), 6), "triangle": k, "secteur": int(pz.tsect[k]),
                      "centre_repos_xyz": pz.tc0[k].round(4).tolist(), "w_moyen": round(float(pz.tw[k]), 4),
                      "triangles_negatifs": int(neg.sum()),
                      "secteurs_negatifs": sorted({int(x) for x in pz.tsect[neg]}), "min_par_secteur": par_sect},
            "peau_peau": {"paires_coupees": int(len(p)), "dont_surfaces_opposees": int(loin.sum()),
                          "dont_meme_nappe_moins_1cm": int((~loin).sum()), "dont_volet_A_volet_B": int(ab.sum()),
                          "dont_dans_le_pli": int(sum(1 for i, j in p.tolist() if pz.tsect[i] in cd.SECTEURS_PLI
                                                      or pz.tsect[j] in cd.SECTEURS_PLI))},
            "os_residuel_cm": {"hors_pont_et_fut": round(os_max, 6), "pont_et_fut": os_part},
            "glissement_volets": gl,
            "ecart_au_dqs_cm": {"max": float(dep.max()), "moyen_libres": round(float(dep[pz.libre].mean()), 5)}}


ITER_VERIF = 600           # premier repli : itérations supplémentaires de vérification


def iterer(arap, ctr, X, M, n_max, cible=None):
    """ARAP local / global + projections, au plus n_max itérations (`cible` : rampe du bord progressif). -> (X, info)."""
    hist = []
    n_os = n_peau = n_vol = 0
    converge = False
    it = 0
    for it in range(1, n_max + 1):
        Xp = X.copy()
        R = arap.rotations(X)
        X = arap.pas_global(X, R, cible)
        n_os = ctr.os(X, M)
        n_vol = ctr.volet(X)
        if it % CONTACT_TOUS_LES == 0 or it == n_max:
            n_peau, _ = ctr.peau(X)
        pas = float(np.linalg.norm(X[arap.F] - Xp[arap.F], axis=1).max())
        hist.append(pas)
        if pas < a1.TOL_PAS_CM and it >= 2:
            n_peau, _ = ctr.peau(X)
            if n_peau == 0:
                converge = True
                break
    R = arap.rotations(X)
    return X, {"iterations": it, "converge": converge, "dernier_pas_cm": hist[-1],
               "energie_arap": arap.energie(X, R),
               "projections_derniere_iteration": {"os": n_os, "peau_peau": n_peau, "volet": n_vol}}


def mode_resolution(a):
    sortie = Path(a.sortie)
    dossier = sortie / (a.dossier or a1.DOSSIER_RESULTATS)
    dossier.mkdir(exist_ok=True)
    global JOURNAL_FICHIER
    JOURNAL_FICHIER = dossier / f"journal_{a.sens}.txt"
    journal("chargement")
    pz = Peau(sortie)
    journal(f"peau chargée : {pz.n} sommets, exclus {pz.exclus}")
    t0 = time.perf_counter()
    rampe = None
    if a.rampe_cm > 0:
        lam, phi, _sct, rho = pz.coord_repos()
        b = pz.rap["bande"]
        rampe = a1.rampe_bord(lam, phi, rho, np.array(b["lo_cm"]), np.array(b["hi_cm"]), pz.c["volet"], pz.libre,
                              a.rampe_cm)
        k = rampe["kappa"]
        journal(f"bord progressif h = {a.rampe_cm} cm : {int((k > 0).sum())} sommets libres dans la rampe, "
                f"{int((k >= 1).sum())} avec κ ≥ 1, κ max {k.max():.0f}")
    arap = a1.ARAP(pz.V0, pz.T, pz.libre, kappa=None if rampe is None else rampe["kappa"])
    journal(f"ARAP : {pz.n} sommets ({len(pz.c['paires'])} dédoublés sur la ligne de coupe), {len(arap.F)} libres, "
            f"{len(arap.E)} arêtes, poids cotangents ramenés {arap.ramenes} ; inverse en {time.perf_counter() - t0:.1f} s")
    ctr = Contraintes(pz)
    ref = float(pz.q_ref[DDL])
    if a.sens == "flexion":
        angles = [ref] + [float(x) for x in range(int(math.floor(ref)) + 1, 146)]
    else:
        angles = [ref] + [float(x) for x in range(int(math.ceil(ref)) - 1, -2, -1)]
    meta = {"sommets": pz.n, "libres": int(len(arap.F)), "aretes": int(len(arap.E)),
            "poids_cotangents_ramenes": arap.ramenes, "sommets_dedoubles": int(len(pz.c["paires"])),
            "aretes_de_coupe": int(len(pz.c["aretes_coupe"])), "triangles": int(len(pz.T)),
            "paires_coupees_au_repos": len(ctr.paires_repos)}
    if rampe is not None:
        k = rampe["kappa"]
        meta["bord_progressif"] = {
            "h_cm": a.rampe_cm, "kappa": "((1 − t)/t)², t = δ/h ≥ " + str(a1.T_MIN_RAMPE) + ", × D_i",
            "sommets_dans_la_rampe": int((k > 0).sum()), "kappa_ge_1": int((k >= 1).sum()),
            "kappa_max": float(k.max()), "cote_bras": int(((k > 0) & (rampe["cote"] == 0)).sum()),
            "cote_avant_bras": int(((k > 0) & (rampe["cote"] == 1)).sum()),
            "par_secteur": {str(s_): int(((k > 0) & (pz.sect == s_)).sum()) for s_ in range(cd.N_SECTEURS)}}
    (dossier / f"meta_{a.sens}.json").write_text(json.dumps(meta), encoding="utf-8")
    X = pz.V0.copy()
    M_prec = pz.M(ref)
    deja_casse = False
    for angle in angles:
        tA = time.perf_counter()
        M = pz.M(angle)
        X = a1.transport(X, pz.w, M_prec, M, pz.kb, SITES_B)
        fixes = ~pz.libre
        X[fixes] = pz.poser_dqs(M, np.nonzero(fixes)[0])
        cible = None if rampe is None else pz.poser_rigide(M, rampe["cote"])
        X, info = iterer(arap, ctr, X, M, a1.ITER_MAX, cible)
        info["duree_s"] = round(time.perf_counter() - tA, 2)
        res = mesures_angle(pz, ctr, X, M, angle, info)
        if res["det_J"]["min"] <= 0 and not deja_casse:
            # premier angle où la porte 2 casse : le repli est-il un défaut de convergence ? on prolonge la résolution
            # (copie : la continuation garde la solution à ITER_MAX itérations, comme les autres angles)
            deja_casse = True
            X2, info2 = iterer(arap, ctr, X.copy(), M, ITER_VERIF, cible)
            r2 = mesures_angle(pz, ctr, X2, M, angle, info2)
            res["verification_premier_repli"] = {
                "iterations_en_plus": info2["iterations"], "converge": info2["converge"],
                "dernier_pas_cm": info2["dernier_pas_cm"], "energie_arap": info2["energie_arap"],
                "det_J": {k: r2["det_J"][k] for k in ("min", "secteur", "triangles_negatifs", "centre_repos_xyz")}}
            journal(f"vérification du premier repli à {angle}° : +{info2['iterations']} itérations, det min "
                    f"{r2['det_J']['min']:.4f} ({r2['det_J']['triangles_negatifs']} neg), pas {info2['dernier_pas_cm']:.2e}")
        tag = f"{a.sens}_{int(round(angle * 10)):+05d}"
        np.savez(dossier / f"{tag}.npz", X=X)
        (dossier / f"{tag}.json").write_text(json.dumps(res, ensure_ascii=False, default=float), encoding="utf-8")
        journal(f"{angle:6.1f}° : it {info['iterations']} conv {info['converge']} pas {info['dernier_pas_cm']:.2e} "
                f"E {info['energie_arap']:.4g} ; det min {res['det_J']['min']:.4f} "
                f"(s{res['det_J']['secteur']}, {res['det_J']['triangles_negatifs']} neg) ; peau/peau "
                f"{res['peau_peau']['paires_coupees']} ; os {res['os_residuel_cm']['hors_pont_et_fut']} ; "
                f"écart au DQS max {res['ecart_au_dqs_cm']['max']} ; {info['duree_s']} s")
        M_prec = M
    journal("résolution finie")
    if a.sens == "flexion" and rampe is None:
        # rendu dans le même processus (budget de 8 Blender) ; un échec du rendu n'efface pas la résolution
        try:
            rendre(pz, X, angles[-1], res)
        except Exception as e:  # noqa: BLE001
            journal(f"RENDU EN ÉCHEC : {type(e).__name__}: {e}")


# ------------------------------------------------------------------------------------------------ rendu
def mode_rendu(a):
    sortie = Path(a.sortie)
    pz = Peau(sortie)
    tag = f"flexion_{int(round(a.angle * 10)):+05d}"
    X = np.load(sortie / a1.DOSSIER_RESULTATS / f"{tag}.npz")["X"]
    res = json.loads((sortie / a1.DOSSIER_RESULTATS / f"{tag}.json").read_text(encoding="utf-8"))
    rendre(pz, X, a.angle, res)


def rendre(pz, X, angle, res):
    """Vue latérale large de la peau posée (Cycles CPU, 16 échantillons)."""
    M = pz.M(angle)
    Rexp = a1.rotations_dqs(pz.tw, pz.tkb, M, SITES_B)
    det = a1.det_triangles(X, pz.V0, pz.T, Rexp)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    me = bpy.data.meshes.new("peau_a1")
    me.from_pydata(X.tolist(), [], pz.T.tolist())
    me.update()
    ob = bpy.data.objects.new("peau_a1", me)
    sc.collection.objects.link(ob)
    # couleurs : gris = rigide (sous une enveloppe), jaune = bande ARAP, orange = volets 10-12, rouge = det J ≤ 0
    cols = {"rigide": (0.55, 0.55, 0.58, 1), "bande": (0.95, 0.80, 0.25, 1), "volet_A": (0.95, 0.50, 0.15, 1),
            "volet_B": (0.85, 0.35, 0.10, 1), "repli": (0.9, 0.05, 0.05, 1)}
    for nom in cols:
        m = bpy.data.materials.new(nom)
        m.diffuse_color = cols[nom]
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = cols[nom]
        me.materials.append(m)
    idx = np.where(pz.tri_bande, 1, 0)
    idx = np.where((pz.c["tri_volet"] == 0) & pz.tri_bande, 2, idx)
    idx = np.where((pz.c["tri_volet"] == 1) & pz.tri_bande, 3, idx)
    idx = np.where(det <= 0, 4, idx)
    me.polygons.foreach_set("material_index", idx.astype(np.int32).tolist())
    # caméra latérale large : regarde le coude depuis le côté latéral (secteur 12), cadre toute la peau posée
    c = X.mean(0)
    P0, u, _L, e1, e2 = cd.repere(pz.rap["bande"]["axe"])
    Rd = M["avant_bras.L"][:3, :3] @ pz.T_ref["avant_bras.L"][:3, :3]
    phi = 12 * 2 * math.pi / cd.N_SECTEURS
    lat = Rd @ (math.cos(phi) * e1 + math.sin(phi) * e2)
    ext = float(np.linalg.norm(X.max(0) - X.min(0)))
    cam_d = bpy.data.cameras.new("cam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = ext * 1.05
    cam = bpy.data.objects.new("cam", cam_d)
    sc.collection.objects.link(cam)
    cam.location = (c + lat * (ext * 2)).tolist()
    from mathutils import Vector
    cam.rotation_euler = (Vector(c.tolist()) - Vector(cam.location)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    for loc in (c + lat * ext * 2 + np.array([0, 0, ext]), c - lat * ext * 2 + np.array([0, 0, ext])):
        ld = bpy.data.lights.new("sun", "SUN")
        ld.energy = 3.0
        lo = bpy.data.objects.new("sun", ld)
        lo.location = loc.tolist()
        lo.rotation_euler = (Vector(c.tolist()) - Vector(lo.location)).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(lo)
    # Cycles CPU : Workbench plante sans OpenGL sur cette machine (même choix que le rendu du pilote)
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 16
    sc.world = bpy.data.worlds.new("monde")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.35
    sc.render.resolution_x, sc.render.resolution_y = 2400, 1600
    out = RACINE / "docs/FR3DV2-39-chair-deformable-a1-brutes"
    out.mkdir(parents=True, exist_ok=True)
    f = out / f"coude-a1-{int(angle)}_laterale.png"
    if f.exists():
        raise SystemExit(f"{f} existe : rien n'est écrasé")
    sc.render.filepath = str(f)
    bpy.ops.render.render(write_still=True)
    journal(f"rendu : {f} ({f.stat().st_size} octets) ; det min {res['det_J']['min']} ; triangles colorés "
            f"{np.bincount(idx, minlength=5).tolist()} (rigide, bande, volet A, volet B, repli)")


def materiau_plat(nom, couleur, force):
    """Couleur plate (émission) : la carte se lit sans dépendre de l'éclairage, faces retournées comprises."""
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = couleur
    em.inputs["Strength"].default_value = force
    sortie_ = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs["Emission"], sortie_.inputs["Surface"])
    return m


def mode_carte_det(a):
    """Diagnostic du secteur 13 : vue RAPPROCHÉE de la carte det J au premier repli de chaque sens (25° en flexion,
    2° en extension), cadrée sur le pire triangle (≈ 7 cm de champ), regard le long de sa normale posée. Couleurs : rouge
    det ≤ 0, orange 0 – 0,25, jaune 0,25 – 0,75, vert pâle ≥ 0,75 dans la bande, gris = rigide ; arêtes de la ligne de
    coupe en bleu (petits cylindres)."""
    global JOURNAL_FICHIER
    sortie = Path(a.sortie)
    JOURNAL_FICHIER = sortie / a1.DOSSIER_RESULTATS / "journal_carte_det.txt"
    pz = Peau(sortie)
    from mathutils import Vector
    out = RACINE / "docs/FR3DV2-39-chair-deformable-a1-brutes"
    for sens, angle in (("flexion", 25.0), ("extension", 2.0)):
        tag = f"{sens}_{int(round(angle * 10)):+05d}"
        X = np.load(sortie / a1.DOSSIER_RESULTATS / f"{tag}.npz")["X"]
        M = pz.M(angle)
        det = a1.det_triangles(X, pz.V0, pz.T, a1.rotations_dqs(pz.tw, pz.tkb, M, SITES_B))
        k = int(np.argmin(det))
        c = X[pz.T[k]].mean(0)
        n = np.cross(X[pz.T[k][1]] - X[pz.T[k][0]], X[pz.T[k][2]] - X[pz.T[k][0]])
        # normale de visée : moyenne des normales posées des triangles à moins de 1,5 cm (le pire est retourné)
        tc = X[pz.T].mean(1)
        voisins = np.linalg.norm(tc - c, axis=1) < 1.5
        nt = np.cross(X[pz.T[voisins, 1]] - X[pz.T[voisins, 0]], X[pz.T[voisins, 2]] - X[pz.T[voisins, 0]])
        n = nt.sum(0)
        n /= np.linalg.norm(n)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        me = bpy.data.meshes.new("peau")
        me.from_pydata(X.tolist(), [], pz.T.tolist())
        me.update()
        ob = bpy.data.objects.new("peau", me)
        sc.collection.objects.link(ob)
        cols = [(0.6, 0.6, 0.62, 1), (0.80, 0.92, 0.75, 1), (0.98, 0.88, 0.30, 1), (0.98, 0.55, 0.15, 1),
                (0.90, 0.05, 0.05, 1)]
        for i, col in enumerate(cols):
            me.materials.append(materiau_plat(f"m{i}", col, 1.0 if i else 0.85))
        bande = pz.libre[pz.T].any(1)
        idx = np.where(bande, 1, 0)
        idx = np.where(bande & (det < 0.75), 2, idx)
        idx = np.where(det < 0.25, 3, idx)
        idx = np.where(det <= 0, 4, idx)
        me.polygons.foreach_set("material_index", idx.astype(np.int32).tolist())
        # triangles inversés, souvent cachés sous leurs voisins repliés : recopiés en rouge, décalés de 0,05 cm vers la
        # caméra (« vus à travers »)
        neg = np.nonzero(det <= 0)[0]
        if len(neg):
            mr = bpy.data.meshes.new("replis")
            vr = (X[pz.T[neg]].reshape(-1, 3) + 0.05 * n).tolist()
            mr.from_pydata(vr, [], np.arange(len(vr)).reshape(-1, 3).tolist())
            mr.materials.append(materiau_plat("repli", (0.95, 0.0, 0.0, 1), 1.0))
            sc.collection.objects.link(bpy.data.objects.new("replis", mr))
        # ligne de coupe (bleu) : arêtes du volet A
        mb = materiau_plat("coupe", (0.1, 0.3, 0.95, 1), 1.0)
        ac = pz.c["aretes_coupe"]
        cv, cf = [], []
        for u, v, _ub, _vb in ac.tolist():
            p0, p1 = X[u] + 0.02 * n, X[v] + 0.02 * n
            b = len(cv)
            cv += [p0.tolist(), p1.tolist(), (p1 + 0.03 * n).tolist(), (p0 + 0.03 * n).tolist()]
            cf.append([b, b + 1, b + 2, b + 3])
        mc = bpy.data.meshes.new("coupe")
        mc.from_pydata(cv, [], cf)
        mc.materials.append(mb)
        oc = bpy.data.objects.new("coupe", mc)
        sc.collection.objects.link(oc)
        cam_d = bpy.data.cameras.new("cam")
        cam_d.type = "ORTHO"
        cam_d.ortho_scale = 7.0
        cam = bpy.data.objects.new("cam", cam_d)
        sc.collection.objects.link(cam)
        cam.location = (c + n * 30).tolist()
        cam.rotation_euler = (Vector(c.tolist()) - Vector(cam.location)).to_track_quat("-Z", "Y").to_euler()
        cam_d.clip_end = 100
        sc.camera = cam
        ld = bpy.data.lights.new("sun", "SUN")
        ld.energy = 3.0
        lo = bpy.data.objects.new("sun", ld)
        lo.location = (c + n * 30).tolist()
        lo.rotation_euler = cam.rotation_euler
        sc.collection.objects.link(lo)
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.cycles.samples = 16
        sc.world = bpy.data.worlds.new("monde")
        sc.world.use_nodes = True
        sc.world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
        sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.5
        sc.render.resolution_x, sc.render.resolution_y = 1600, 1600
        sc.view_settings.view_transform = "Standard"       # couleurs plates telles quelles (AgX les délave)
        f = out / f"coude-a1-{int(angle)}-{sens}_det_rapprochee.png"
        if f.exists():
            raise SystemExit(f"{f} existe : rien n'est écrasé")
        sc.render.filepath = str(f)
        bpy.ops.render.render(write_still=True)
        dans = np.linalg.norm(tc - c, axis=1) < 3.5
        journal(f"carte det {sens} {angle}° : {f.name} ({f.stat().st_size} o) ; pire triangle {k} det {det[k]:.4f} ; "
                f"centre posé {c.round(3).tolist()} ; dans le champ : {int((det[dans] <= 0).sum())} triangles ≤ 0, "
                f"{int(((det[dans] > 0) & (det[dans] < 0.25)).sum())} entre 0 et 0,25")


def main():
    a = arguments()
    if a.mode == "resolution":
        mode_resolution(a)
    elif a.mode == "carte_det":
        mode_carte_det(a)
    else:
        mode_rendu(a)


if __name__ == "__main__":
    main()
