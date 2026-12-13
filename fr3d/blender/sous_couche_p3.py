"""FR3DV2-24, phase 2 — passe 3 du coude : le recul des pièces qui pénètrent la sous-couche, et l'écrasement du manchon
au pli antérieur (docs/FR3DV2-24-sous-couche.md § 9.5).

    python fr3d/blender/sous_couche_p3.py --passe <sortie de la repasse de la passe 2 (maillage publié)> \
        [--ecrire] [--sortie <json>] [--rendu <dossier>]

Python + numpy, SANS Blender. Relit la repasse des 105 poses (+ la référence) de la passe 2 et écrit
`fr3d/articulations/sous_couche_coude_p3.json` (`sous_couche_coude.json` et `sous_couche_coude_p2.json` ne sont pas
réécrits).

1. Pièce par pièce (les cinq que nomme la décision de Pepper du 13/12) : les sommets de nappe à moins de e_min, à
   chacune des 105 poses + la référence (distance signée exacte à la pièce seule) ; le coût du recul de la pièce
   (`fr3d.checks.sous_couche_recul` : borne inférieure de la surface perdue, coupe plane le long du pli antérieur, coupe
   plane la moins coûteuse) ; la porte des 25 %.
2. Thorax et flanc : à quelles poses le contact apparaît (grille k2/k3, ou table seulement, et quel mouvement).
3. Le pli antérieur du manchon (secteurs nommés, part de la nappe), en flexion forte (≥ 130°) : l'écrasement en % de
   l'épaisseur au repos (carte secteur × niveau, maximum, pose, sommet) ; l'os traversé ou non ; la même chose quand le
   fût de l'avant-bras sort de l'équation (borne de tout recul du fût) ; la porte des 60 %.
4. Ce qui ne change pas : M2 du manchon hors du pli, la contrainte 5 (s12, s11 à 145°).

`--rendu <dossier>` prépare la scène du rendu (fr3d/blender/rendu_coude_p3.py) : la pose de flexion maximale, posée en
coordonnées monde, avec le plan de la coupe la moins coûteuse de chaque pièce du coude.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

from fr3d.blender.sous_couche_p2 import Passe  # noqa: E402
from fr3d.checks import empreinte_b5 as eb  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402
from fr3d.checks import sous_couche_attribution as sa  # noqa: E402
from fr3d.checks import sous_couche_passe as sp  # noqa: E402
from fr3d.checks import sous_couche_recul as rc  # noqa: E402

ARTEFACT = RACINE / "fr3d/articulations/sous_couche_coude_p3.json"
PIRE_POSE = "k3_00049"        # la pose du pire cas du manchon (passe 2) : les 44 / 21 / 10 sommets du brief y sont lus
FUT = "FR2_sq_coude_fut_avant_bras.L"
# les pièces nommées par la décision de Pepper (13/12) : trois au coude, deux sur le tronc
PIECES = {
    FUT: "coude",
    "FR2_sq_coude_joue_mediale.L": "coude",
    "D13_upper_arm.L": "coude",
    "D13_chest": "tronc (plaque du thorax, composante 1)",
    "FR2_sq_lombaire_r3_plateau": "tronc (plaque du flanc, composante 2)",
}
INTERDITES = {"D13_upper_arm.L": "géométrie de l'humérus : dette FR3DV2-38, hors de cette passe (décision de Pepper)"}
PORTE_SURFACE_PCT = 25.0
PORTE_ECRASEMENT = 0.60
FLEXION_FORTE_DEG = 130.0
# le pli antérieur : les secteurs (carte du segment distal, 16 secteurs de 22,5°) dont le centre est à 45° au plus de la
# direction du pli (vitesse de l'avant-bras quand le coude fléchit, normale à l'avant-bras) — définition a priori,
# géométrique, pas lue sur les mesures
DEMI_ANGLE_PLI_DEG = 45.0


def r4(x) -> float:
    return round(float(x), 4)


class Cadre:
    def __init__(self, p: Passe):
        self.p = p
        self.e_min = sp.e_min_cm()
        self.cin = ce.Cinematique(ce.ddl_depuis_artefacts(RACINE))
        self.q_ref = p.meta["q_ref"]
        self.a, self.b = p.meta["a_b"]
        self.T_ref = {s: np.array(self.cin.monde(s, self.q_ref), float) for s in ce.sites()}
        self.w = np.stack([p.wa, 1.0 - p.wa], 1)
        self.pieces = sa.pieces_de_npz(np.load(p.d / "pieces.npz"))
        self.secteur = np.load(p.d / "maillage.npz")["secteur"]
        self._T = {}

    def T(self, i):
        if i not in self._T:
            q = sp.pose_complete(self.p.taches[i], self.q_ref)
            self._T[i] = {s: np.array(self.cin.monde(s, q, {}), float) for s in ce.sites()}
        return self._T[i]

    def posee(self, i):
        T = self.T(i)
        return sp.dqs(self.p.V, self.w, [T[self.a] @ sa.inv(self.T_ref[self.a]), T[self.b] @ sa.inv(self.T_ref[self.b])])

    def flexion(self, i) -> float:
        return float(self.p.taches[i]["q"].get("B3.L.flexion", 0.0))

    def pli_anterieur(self) -> dict:
        """Direction du pli antérieur (monde, référence) et angle de chaque secteur du manchon à cette direction."""
        from fr3d.articulations import b3_coude as B3
        Ta = self.T_ref["avant_bras.L"]
        centre = sa.appliquer(Ta, np.array([B3.centre("L")]))[0]
        fut = self.pieces[FUT]["co"]
        g1 = sa.appliquer(Ta, fut).mean(0)
        q2 = dict(self.q_ref, **{"B3.L.flexion": self.q_ref["B3.L.flexion"] + 2.0})
        g2 = sa.appliquer(np.array(self.cin.monde("avant_bras.L", q2), float), fut).mean(0)
        axe = (g1 - centre) / np.linalg.norm(g1 - centre)
        v = g2 - g1
        v -= axe * (v @ axe)
        u = v / np.linalg.norm(v)
        man = self.p.comp == 0
        angles = {}
        for s in range(ce.REGLE["secteurs"]):
            mm = man & (self.secteur == s)
            if not mm.any():
                continue
            r = self.p.V[mm] - centre
            r -= np.outer(r @ axe, axe)
            d = r.mean(0) / np.linalg.norm(r.mean(0))
            angles[s] = float(np.degrees(np.arccos(np.clip(d @ u, -1, 1))))
        return {"centre": centre, "axe_avant_bras": axe, "u": u, "angles": angles}


# ------------------------------------------------------------------------------------------------ 1. pièces
def sommets_sous_e_min(cd: Cadre) -> dict:
    """{pose: {pièce: (sommets, distances signées, points dans le repère de la pièce)}} pour les cinq pièces, et le
    nombre de sommets sous e_min par pièce à chaque pose (toutes les pièces, pour l'attribution)."""
    out = {}
    noms = {n: cd.pieces[n] for n in PIECES}
    for i in cd.p.taches:
        z = cd.p.z(i)
        P = cd.posee(i)
        idx = np.nonzero(z["m2"] < cd.e_min)[0]
        col = sa.par_piece(P[idx], noms, cd.T(i))
        out[i] = {}
        for n, c in col.items():
            s = c < cd.e_min
            if s.any():
                Pl = sa.appliquer(sa.inv(cd.T(i)[cd.pieces[n]["site"]]), P[idx[s]])
                out[i][n] = (idx[s], c[s], Pl)
    return out


def origine(cd: Cadre, i) -> str:
    t = cd.p.taches[i]
    return {"grille": f"grille_niveau_{t['niveau']}", "table": "table", "reference": "reference"}[t["origine"]]


def bilan_pieces(cd: Cadre, sous: dict, pli: dict) -> dict:
    out = {}
    for n, role in PIECES.items():
        pc = cd.pieces[n]
        R = cd.T_ref[pc["site"]][:3, :3]
        poses = [i for i in sous if n in sous[i]]
        if not poses:
            out[n] = {"role": role, "site": pc["site"], "sommets_sous_e_min": 0, "a_retrecir": False}
            continue
        X = np.concatenate([sous[i][n][2] for i in poses])
        dd = np.concatenate([sous[i][n][1] for i in poses])
        tous = sorted(set(np.concatenate([sous[i][n][0] for i in poses]).tolist()))
        i_min = min(poses, key=lambda i: sous[i][n][1].min())
        k_min = int(sous[i_min][n][0][np.argmin(sous[i_min][n][1])])
        par_org = {}
        for i in poses:
            o = par_org.setdefault(origine(cd, i), {"poses": [], "sommets": set(), "M2_min_cm": 9.0})
            o["poses"].append(i)
            o["sommets"] |= set(sous[i][n][0].tolist())
            o["M2_min_cm"] = min(o["M2_min_cm"], r4(sous[i][n][1].min()))
        for o in par_org.values():
            o["sommets"] = len(o["sommets"])
        # mouvements des poses de table où le contact apparaît
        mvts = sorted({m for i in poses if cd.p.taches[i]["origine"] == "table"
                       for m in cd.p.taches[i].get("mouvements", [])})
        grille = [i for i in poses if cd.p.taches[i]["origine"] == "grille"]
        # coût
        # fenêtre d'échantillonnage : la nappe posée (repère de la pièce) près de la pièce, élargie de e_min + 1 cm
        Pls = {i: sa.appliquer(sa.inv(cd.T(i)[pc["site"]]), cd.posee(i)) for i in poses}
        marge = cd.e_min + 1.0
        plo, phi = pc["co"].min(0) - marge, pc["co"].max(0) + marge
        lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
        for Pl in Pls.values():
            pres = Pl[np.all((Pl >= plo) & (Pl <= phi), 1)]
            if len(pres):
                lo, hi = np.minimum(lo, pres.min(0) - marge), np.maximum(hi, pres.max(0) + marge)
        aire = rc.aire_au_dela(pc["co"], pc["tri"], np.array([1.0, 0, 0]), -np.inf)[1]
        borne = rc.BorneInferieure(pc["co"], pc["tri"], cd.e_min, pas=0.1 if aire < 100 else 0.2, fenetre=(lo, hi))
        for i in poses:
            borne.ajouter(Pls[i], cd.p.F)
        bi = borne.resultat()
        u_pli = R.T @ pli["u"]
        cp = rc.coupe_plane(pc["co"], pc["tri"], X, u_pli, cd.e_min)
        cm = rc.meilleure_coupe(pc["co"], pc["tri"], X, cd.e_min)

        def lire(c):
            u_m = R @ c["u"]
            return {"surface_perdue_cm2": round(c["perdue_cm2"], 3), "surface_perdue_pct": round(c["pct"], 2),
                    "profondeur_du_recul_cm": r4(c["profondeur_cm"]), "sommets_qui_bougent": c["sommets_qui_bougent"],
                    "sommets_de_la_piece": c["sommets_piece"], "direction_monde": [r4(x) for x in u_m],
                    "angle_au_pli_anterieur_deg": round(float(np.degrees(np.arccos(np.clip(u_m @ pli["u"], -1, 1)))), 1),
                    "plan_repere_piece": {"normale": [r4(x) for x in c["u"]], "c": r4(c["c"])}}
        porte = bi["pct"] > PORTE_SURFACE_PCT
        out[n] = {
            "role": role, "site": pc["site"], "aire_de_la_piece_cm2": round(bi["aire_cm2"], 3),
            "sommets_sous_e_min": len(tous), "sommets": tous,
            "a_la_pose_du_pire_cas_du_manchon": {"pose": PIRE_POSE,
                                                 "sommets_sous_e_min": int(len(sous[PIRE_POSE][n][0])) if n in sous[PIRE_POSE] else 0},
            "composantes": sorted({int(cd.p.comp[k]) for k in tous}),
            "M2_min_cm": r4(dd.min()), "pose_du_min": i_min, "sommet_du_min": k_min,
            "poses": len(poses), "par_origine": par_org,
            "contact_aux_poses_de_grille_k2_k3": len(grille), "mouvements_des_poses_de_table": mvts,
            "cout_du_recul": {
                "borne_inferieure": {"surface_perdue_cm2": round(bi["perdue_cm2"], 3),
                                     "surface_perdue_pct": round(bi["pct"], 2),
                                     "triangles_touches": bi["triangles_touches"],
                                     "sommets_des_triangles_touches": bi["sommets_des_triangles_touches"],
                                     "lecture": "surface de la pièce à moins de e_min de la nappe posée à l'une des "
                                                "poses : perdue par TOUT rétrécissement"},
                "coupe_plane_le_long_du_pli_anterieur": lire(cp),
                "coupe_plane_la_moins_couteuse": lire(cm),
                "profondeur_necessaire_cm": r4(cd.e_min - dd.min()),
            },
            "porte_25_pct": {"franchie": porte, "chiffre_retenu": "borne inférieure (le plus favorable au recul)"},
        }
        print(f"[p3] {n} : {len(tous)} sommets, {len(poses)} poses, borne {bi['pct']:.1f} %, "
              f"coupe pli {cp['pct']:.1f} %, coupe min {cm['pct']:.1f} %", flush=True)
    return out


# ------------------------------------------------------------------------------------------------ 3. pli antérieur
def ecrasement(cd: Cadre, pli: dict, secteurs: tuple) -> dict:
    p, e = cd.p, cd.e_min
    man = p.comp == 0
    zone = man & np.isin(cd.secteur, secteurs)
    t0 = p.z("reference")["m2"].astype(float)
    os_au_repos = zone & (t0 < e)
    mesurable = zone & ~os_au_repos
    fortes = [i for i in p.passe() if cd.flexion(i) >= FLEXION_FORTE_DEG]
    fut = cd.pieces[FUT]
    autres = {n: d for n, d in cd.pieces.items() if n != FUT}
    carte, carte_sans = {}, {}
    pire = {"avec": (-np.inf, None, None, None, None), "sans_fut": (-np.inf, None, None, None, None)}
    os_trav = {}
    for i in fortes:
        z = p.z(i)
        t = z["m2"].astype(float)
        # sans le fût : distance signée à toutes les pièces sauf le fût, pour les sommets mesurables dont la pièce la
        # plus proche pourrait être le fût (site avant_bras.L, à portée)
        noms_sites = p.noms_sites
        k_av = noms_sites.index("avant_bras.L")
        cand = np.nonzero(mesurable & (z["m2_site"] == k_av) & (t < sp.PORTEE_M2_CM))[0]
        t_sans = t.copy()
        if len(cand):
            P = cd.posee(i)[cand]
            col = sa.par_piece(P, autres, cd.T(i), marge_boite=sp.PORTEE_M2_CM)
            M = np.stack(list(col.values()), 1).min(1) if col else np.full(len(cand), np.inf)
            t_sans[cand] = np.minimum(M, sp.PORTEE_M2_CM)
        org = origine(cd, i)
        for cle, tt, cart in (("avec", t, carte), ("sans_fut", t_sans, carte_sans)):
            c = np.where(mesurable, 1.0 - tt / np.where(mesurable, t0, 1.0), np.nan)
            for s in secteurs:
                v = c[mesurable & (cd.secteur == s)]
                if len(v):
                    cart[(org, s)] = max(cart.get((org, s), -np.inf), float(np.nanmax(v)))
            k = int(np.nanargmax(c))
            if c[k] > pire[cle][0]:
                pire[cle] = (float(c[k]), i, k, float(t0[k]), float(tt[k]))
            n_os = int((mesurable & (tt < e)).sum())
            kk = int(np.nonzero(mesurable)[0][np.argmin(tt[mesurable])])
            os_trav.setdefault(cle, []).append({"pose": i, "flexion_deg": round(cd.flexion(i), 2), "origine": org,
                                                "sommets_sous_e_min": n_os, "M2_min_cm": r4(tt[kk]), "sommet": kk})

    def carte_json(cart):
        return {org: {f"s{s}": (round(100 * cart[(org, s)], 1) if (org, s) in cart else None) for s in secteurs}
                for org in ("grille_niveau_2", "grille_niveau_3", "table")}

    def pire_json(x):
        return {"ecrasement_pct": round(100 * x[0], 1), "pose": x[1], "flexion_deg": round(cd.flexion(x[1]), 2),
                "sommet": x[2], "secteur": int(cd.secteur[x[2]]), "epaisseur_au_repos_cm": r4(x[3]),
                "epaisseur_a_la_pose_cm": r4(x[4])}
    res = {}
    for cle, cart in (("avec", carte), ("sans_fut", carte_sans)):
        tr = os_trav[cle]
        res[cle] = {"carte_pct_par_secteur_et_niveau": carte_json(cart), "maximum": pire_json(pire[cle]),
                    "os_traverse": any(x["sommets_sous_e_min"] for x in tr), "par_pose": tr,
                    "porte_60_pct_franchie": pire[cle][0] > PORTE_ECRASEMENT}
    return {
        "secteurs": list(secteurs),
        "definition": f"secteurs du manchon dont le centre est à {DEMI_ANGLE_PLI_DEG:.0f}° au plus de la direction du pli "
                      "antérieur (vitesse de l'avant-bras quand B3 fléchit, normale à l'avant-bras, monde, référence)",
        "direction_du_pli_monde": [r4(x) for x in pli["u"]],
        "angle_de_chaque_secteur_deg": {f"s{s}": round(a, 1) for s, a in sorted(pli["angles"].items())},
        "sommets": int(zone.sum()), "part_du_manchon_pct": round(100 * zone.sum() / man.sum(), 1),
        "part_de_la_nappe_pct": round(100 * zone.sum() / len(p.V), 1), "sommets_du_manchon": int(man.sum()),
        "flexion_forte_deg": FLEXION_FORTE_DEG, "poses_de_flexion_forte": fortes,
        "epaisseur": "épaisseur de la couche = son dégagement au rigide (§ 2.1) : t0 = M2 du sommet à la référence, "
                     "t = M2 à la pose ; écrasement = 1 − t / t0 (> 100 % : la peau est dans la pièce)",
        "os_au_repos_exclus": {"sommets": int(os_au_repos.sum()),
                               "lecture": "t0 < e_min à la référence : l'ossature sort déjà de la silhouette (§ 2.4), "
                                          "l'écrasement n'y a pas de sens ; comptés à part"},
        "avec_l_ossature_publiee": res["avec"],
        "sans_le_fut_de_l_avant_bras": dict(res["sans_fut"], lecture="le fût sort de l'équation : borne de TOUT recul "
                                                                       "du fût (le retirer est le recul maximal)"),
    }


def manchon_hors_pli(cd: Cadre, secteurs: tuple) -> dict:
    p = cd.p
    man = p.comp == 0
    hors = man & ~np.isin(cd.secteur, secteurs)
    best = (np.inf, None, None)
    best_faible = (np.inf, None, None)
    for i in p.passe():
        z = p.z(i)
        v = np.where(hors, z["m2"], np.inf)
        k = int(np.argmin(v))
        if v[k] < best[0]:
            best = (float(v[k]), i, k)
    # dans le pli, hors de la flexion forte (le critère M2 y reste)
    dans = man & np.isin(cd.secteur, secteurs)
    for i in p.passe():
        if cd.flexion(i) >= FLEXION_FORTE_DEG:
            continue
        z = p.z(i)
        v = np.where(dans, z["m2"], np.inf)
        k = int(np.argmin(v))
        if v[k] < best_faible[0]:
            best_faible = (float(v[k]), i, k)
    return {"hors_du_pli": {"M2_min_cm": r4(best[0]), "pose": best[1], "sommet": best[2],
                            "secteur": int(cd.secteur[best[2]]), "tenu": best[0] >= cd.e_min,
                            "inchange": "aucune pièce n'est reculée dans cette passe : la valeur est celle de la passe 2"},
            "pli_en_flexion_moderee": {"M2_min_cm": r4(best_faible[0]), "pose": best_faible[1], "sommet": best_faible[2],
                                       "flexion_deg": round(cd.flexion(best_faible[1]), 2),
                                       "tenu": best_faible[0] >= cd.e_min,
                                       "lecture": "dans le pli sous 130°, le critère reste M2 ≥ e_min"}}


# ------------------------------------------------------------------------------------------------ rendu
def preparer_rendu(cd: Cadre, pieces_res: dict, dossier: Path, pli: dict) -> None:
    """La scène du rendu : pose de flexion maximale de la grille, objets posés (monde), plans de coupe."""
    p = cd.p
    i = max((j for j in p.passe() if p.taches[j]["origine"] == "grille"), key=cd.flexion)
    T = cd.T(i)
    P = cd.posee(i)
    objets = []
    gris = (0.55, 0.55, 0.58, 1.0)
    couleurs = {FUT: (0.1, 0.35, 0.55, 1.0), "FR2_sq_coude_joue_mediale.L": (0.95, 0.55, 0.1, 1.0),
                "D13_upper_arm.L": (0.7, 0.62, 0.5, 1.0), "D13_forearm.L": (0.95, 0.82, 0.1, 1.0)}
    for n, d in cd.pieces.items():
        if d["site"] not in ("bras.L", "avant_bras.L", "radius.L", "main.L", "carpe.L"):
            continue
        if n.startswith("FR2_sq_epaule_cuvette"):
            continue
        o = {"nom": n, "rgba": couleurs.get(n, gris), "co": sa.appliquer(T[d["site"]], d["co"]), "tri": d["tri"]}
        r = pieces_res.get(n)
        if r and r.get("cout_du_recul") and n not in INTERDITES:
            c = r["cout_du_recul"]["coupe_plane_la_moins_couteuse"]["plan_repere_piece"]
            u = np.array(c["normale"])
            pt = u * c["c"]
            o["coupe"] = {"point": sa.appliquer(T[d["site"]], pt[None])[0].tolist(),
                          "normale": (T[d["site"]][:3, :3] @ u).tolist()}
        objets.append(o)
    couleurs_nappe = {0: (0.2, 0.55, 0.95, 0.55), 1: (0.3, 0.8, 0.45, 0.55), 2: (0.6, 0.35, 0.85, 0.55)}
    for c in sorted(np.unique(p.comp).tolist()):
        m = p.comp == c
        F = p.F[np.all(m[p.F], 1)]
        u_, inv_ = np.unique(F, return_inverse=True)
        objets.append({"nom": f"nappe_composante_{c}", "rgba": couleurs_nappe.get(c, (0.5, 0.5, 0.5, 0.5)),
                       "co": P[u_], "tri": inv_.reshape(-1, 3)})
    cible = (P[p.comp == 0].mean(0) + pli["centre"]) / 2
    # vue latérale (axe de la charnière, vers le dehors) et vue de trois quarts avant
    axe = np.cross(pli["axe_avant_bras"], pli["u"])
    if axe[0] < 0:
        axe = -axe
    vues = []
    for nom, d in (("laterale", axe), ("trois_quarts_avant", (axe + pli["u"]) / np.linalg.norm(axe + pli["u"]))):
        z_cam = d / np.linalg.norm(d)
        haut = np.array([0.0, 0.0, 1.0])
        x_cam = np.cross(haut, z_cam)
        x_cam /= np.linalg.norm(x_cam)
        y_cam = np.cross(z_cam, x_cam)
        M = np.eye(4)
        M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x_cam, y_cam, z_cam, cible + z_cam * 150.0
        vues.append({"nom": nom, "matrice": M.tolist(), "echelle": 52.0, "lumiere": (z_cam + haut).tolist()})
    dossier.mkdir(parents=True, exist_ok=True)
    arrays = {}
    for k, o in enumerate(objets):
        arrays[f"co_{k}"] = np.asarray(o.pop("co"), float)
        arrays[f"tri_{k}"] = np.asarray(o.pop("tri"), np.int64)
    desc = {"pose": i, "flexion_deg": cd.flexion(i), "objets": objets, "vues": vues}
    np.savez(dossier / "scene_rendu.npz", description=json.dumps(desc, default=float), **arrays)
    print(f"[p3] scène du rendu : {dossier / 'scene_rendu.npz'} (pose {i}, {len(objets)} objets)", flush=True)


# ------------------------------------------------------------------------------------------------ principal
def principal(a) -> dict:
    p = Passe(Path(a.passe))
    cd = Cadre(p)
    pli = cd.pli_anterieur()
    secteurs = tuple(s for s, ang in sorted(pli["angles"].items(), key=lambda x: (x[0] + 8) % 16)
                     if ang <= DEMI_ANGLE_PLI_DEG)
    sous = sommets_sous_e_min(cd)
    pieces_res = bilan_pieces(cd, sous, pli)
    if a.rendu:
        preparer_rendu(cd, pieces_res, Path(a.rendu), pli)
    ecr = ecrasement(cd, pli, secteurs)
    p2 = json.loads((RACINE / "fr3d/articulations/sous_couche_coude_p2.json").read_text(encoding="utf-8"))
    c5 = p2["repasse"]["sans"]["contrainte_5"]
    coude = [n for n, r in PIECES.items() if r == "coude"]
    tronc = [n for n, r in PIECES.items() if r != "coude"]
    portes_surface = [n for n in coude if pieces_res[n].get("porte_25_pct", {}).get("franchie")]
    porte_os = ecr["avec_l_ossature_publiee"]["os_traverse"] or ecr["avec_l_ossature_publiee"]["porte_60_pct_franchie"]
    tronc_grille = {n: pieces_res[n].get("contact_aux_poses_de_grille_k2_k3", 0) for n in tronc}
    decision = {
        "portes": {
            "surface_25_pct": {"pieces_qui_la_franchissent": portes_surface,
                               "lecture": "même la borne inférieure (tout rétrécissement) dépasse 25 %"
                               if portes_surface else None},
            "ecrasement_60_pct_ou_os_traverse": {
                "franchie": bool(porte_os),
                "os_traverse": ecr["avec_l_ossature_publiee"]["os_traverse"],
                "ecrasement_max_pct": ecr["avec_l_ossature_publiee"]["maximum"]["ecrasement_pct"],
                "sans_le_fut": {"os_traverse": ecr["sans_le_fut_de_l_avant_bras"]["os_traverse"],
                                "ecrasement_max_pct": ecr["sans_le_fut_de_l_avant_bras"]["maximum"]["ecrasement_pct"]}},
        },
        "tronc": {n: {"contact_aux_poses_de_grille_k2_k3": tronc_grille[n],
                      "applique": False,
                      "pourquoi": "contact aux seules poses de la table (aucune pose de grille k2/k3) : champ de "
                                  "l'épaule / de l'aisselle (phase 4), arbitrage de Pepper ; le coût est rendu"
                      if tronc_grille[n] == 0 else "contact aussi aux poses de grille : à appliquer"} for n in tronc},
        "humerus": {"applique": False, "pourquoi": INTERDITES["D13_upper_arm.L"]},
        "arret": None,
        "recul_applique": False,
    }
    raisons = []
    if portes_surface:
        raisons.append("porte des 25 % : " + ", ".join(
            f"{n} {pieces_res[n]['cout_du_recul']['borne_inferieure']['surface_perdue_pct']} % au moins"
            for n in portes_surface))
    if porte_os:
        raisons.append("porte de l'écrasement : os traversé au pli en flexion forte (écrasement max "
                       f"{ecr['avec_l_ossature_publiee']['maximum']['ecrasement_pct']} %)")
    decision["arret"] = (" ; ".join(raisons) + " — arrêt, retour à Pepper avant toute autre option, aucune "
                         "publication") if raisons else None
    out = {
        "ticket": "FR3DV2-24", "phase": "2 — passe Blender, passe 3 du coude (recul des pièces, écrasement du pli)",
        "zone": "coude.L", "base": "5e2413e (passe 2 rebasée sur main a498d87)",
        "section": "§ 9.5 de docs/FR3DV2-24-sous-couche.md", "script": "fr3d/blender/sous_couche_p3.py",
        "module": "fr3d/checks/sous_couche_recul.py",
        "parametres": {"B5": eb.empreinte_b5()},
        "regle": {"e_min_cm": cd.e_min, "porte_surface_pct": PORTE_SURFACE_PCT,
                  "porte_ecrasement_pct": 100 * PORTE_ECRASEMENT, "flexion_forte_deg": FLEXION_FORTE_DEG},
        "passe_relue": {"maillage_sommets": p.meta["sommets"], "poses": len(p.passe()),
                        "plus_la_reference": "reference" in p.taches,
                        "note": "la repasse de la passe 2 (maillage publié, ossature publiée) ; aucune pièce n'étant "
                                "reculée, la repasse Blender des 105 poses redonnerait la passe 2 bit pour bit"},
        "decision": decision,
        "pieces": pieces_res,
        "pli_anterieur": ecr,
        "manchon_M2": manchon_hors_pli(cd, secteurs),
        "contrainte_5": {"source": "sous_couche_coude_p2.json, repasse (ossature inchangée dans cette passe)",
                         "M2_tenu": c5["M2_tenu"], "M3_tenu": c5["M3_tenu"],
                         "niveaux": [{"k": n["k"], "pose": n["pose"]["id"], "flexion_max_deg": n["flexion_max_deg"],
                                      "secteurs": [{k: s[k] for k in ("secteur", "M2_min_cm", "M2_tenu",
                                                                      "M3_sommets_libres_dedans")}
                                                   for s in n["secteurs"]]} for n in c5["niveaux"]]},
    }
    for r in out["pieces"].values():
        r.pop("sommets", None) if r.get("sommets_sous_e_min", 0) > 200 else None
    return out


def lancer_rendu(dossier: Path, echantillons: int = 48) -> dict:
    """Un Blender (BelowNormal) pour le rendu, par le lanceur de la passe : registre `lots/rendu_processus.json`, journal,
    vérification qu'aucun PID ne survit."""
    from fr3d.blender import sous_couche_lancer as sl
    ancien = sl.SCRIPT
    sl.SCRIPT = "fr3d/blender/rendu_coude_p3.py"
    try:
        return sl.executer([["--scene", str(dossier / "scene_rendu.npz"), "--sortie", str(dossier),
                             "--echantillons", str(echantillons)]], "rendu", dossier)
    finally:
        sl.SCRIPT = ancien


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--passe", required=True)
    ap.add_argument("--ecrire", action="store_true")
    ap.add_argument("--sortie")
    ap.add_argument("--rendu")
    ap.add_argument("--lancer-rendu", dest="lancer_rendu", action="store_true",
                    help="avec --rendu : lance le rendu (un Blender, registre lots/rendu_processus.json)")
    a = ap.parse_args(argv)
    out = principal(a)
    if a.rendu and a.lancer_rendu:
        out["rendu"] = {"dossier": Path(a.rendu).name, "processus": lancer_rendu(Path(a.rendu).resolve())}
    cible = ARTEFACT if a.ecrire else Path(a.sortie or "sous_couche_coude_p3.json")
    cible.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    print(f"écrit : {cible}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
