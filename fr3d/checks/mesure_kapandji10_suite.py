"""FR3DV2-27 § 26 : la deuxième pose cible (pouce / annulaire), la cible corrigée du pouce couché, le cône de la pulpe
du pouce (circumduction de la CMC) et l'arche transversale (creusement MC4 / MC5) avec l'hypothèse de départ de MC1
(docs/FR3DV2-27-arche-palmaire-methode.md § 26). LECTURE SEULE : rien n'est modifié dans B5 ; l'arche
(`arche_flexion.installer`) et les variantes de MC1 (paramètres remplacés en mémoire) ne vivent que dans le processus.
C'est un CALCUL DE CIBLE, pas une modification du modèle.

- § 26.1 pose 1, cible corrigée (Tony, relecture de sa photo) : la face palmaire au niveau des têtes du majeur et de
  l'annulaire (milieu des deux centres de MCP, w = face palmaire de la plaque) ; balayage des quatre angles du pouce.
- § 26.2 pose A (photo de profil 8d11304e…) : annulaire MCP 90° (dans sa butée 90,5°), IPP et IPD tendues ; le pouce
  dans ses butées ; distance pulpe du pouce -> pulpe de l'annulaire (sommets les plus proches des pièces distales).
- § 26.3 cône : MCP et IP du pouce à 0 (pouce tendu), la CMC balayée sur tout son domaine (bord et intérieur) ; vecteur
  C -> pulpe ; demi-angles, diamètre, forme ; comparé à l'estimation de Tony (cercle de ~5 cm de diamètre).
- § 26.4 arche : flexion f5 / rotation r5 de la CMC 5, flexion f4 de la CMC 4 (`arche_flexion.rigide_rayon`) ; pour
  chaque arche, la meilleure pose du pouce vers la base palmaire de l'auriculaire ; le creusement MINIMAL qui donne le
  contact ; décomposition MC5 / MC4 / reste aux amplitudes de Buffi 2013 ; variantes MC1 (écarté 48 / 39°, tourné
  +15° d'orientation axiale, les deux). À l'arche minimale : recouvrement de l'auriculaire (§ 22.4, grille 11 × 8 =
  88 poses) et contact de la pose A.

    python -m fr3d.checks.mesure_kapandji10_suite [--processus N]
"""
from __future__ import annotations

import itertools
import json
import math
import subprocess
import sys
import time
from dataclasses import replace
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from fr3d.articulations import b5_main as B5
from fr3d.checks import arche_flexion as A
from fr3d.checks import main as cm
from fr3d.checks import mesure_kapandji10 as MK
from fr3d.checks import pivot_mobile as PM

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "fr3d/articulations/mesures_kapandji10_suite.json"
CLES = MK.CLES
CONTACT_CM = 0.05
MCP_ANNULAIRE_POSE_A = 90.0
SEUIL = 0.05

# Photo de profil de la pose A (8d11304e…, 946 × 2048 px, un seul panneau). Repères lus à l'œil sur grilles de 100 / 50
# px (±10 px). Plan palmaire : vu par la tranche (profil) ; sa trace = le bord palmaire du majeur tendu (dans le
# prolongement de la paume). Axe du pouce : du centre de la MCP du pouce (où il quitte le contour de la paume) à la
# pulpe ; variante : du pli de la première commissure (base du pouce sur la paume) à la pulpe.
PHOTO_A = {
    "fichier": "C:/ProgramData/Friday/images/8d/8d11304e26d9d9efb8fbf055b902cc5e05bdd88769b5aa00eefaac36270ab5b3.jpg",
    "trace_plan_palmaire_px": [[415, 300], [400, 850]],
    "axe_p1_annulaire_px": [[400, 945], [850, 915]],
    "pulpe_pouce_px": [880, 985],
    "mcp_pouce_px": [560, 1200],
    "base_pouce_sur_paume_px": [420, 1380],
    "contour_dorsal_pouce_px": [[650, 1010], [830, 955]],
    "contour_palmaire_pouce_px": [[700, 1150], [850, 1020]],
}


def _angle(a, b) -> float:
    return math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0]))


def lecture_photo_a() -> dict:
    f = PHOTO_A
    palme = _angle(*f["trace_plan_palmaire_px"])
    def vs_paume(a, b):
        x = abs(_angle(a, b) - palme) % 180.0
        return round(min(x, 180.0 - x), 1)
    return {"trace_plan_palmaire_deg_image": round(palme, 1),
            "annulaire_p1_vs_plan_palmaire_deg": vs_paume(*f["axe_p1_annulaire_px"]),
            "pouce_mcp_pulpe_vs_plan_palmaire_deg": vs_paume(f["mcp_pouce_px"], f["pulpe_pouce_px"]),
            "pouce_base_pulpe_vs_plan_palmaire_deg": vs_paume(f["base_pouce_sur_paume_px"], f["pulpe_pouce_px"]),
            "contour_dorsal_vs_plan_palmaire_deg": vs_paume(*f["contour_dorsal_pouce_px"]),
            "contour_palmaire_vs_plan_palmaire_deg": vs_paume(*f["contour_palmaire_pouce_px"]),
            "estimation_tony_deg": 45.0,
            "note": "angles PROJETÉS dans le plan de la photo (profil) ; incertitude de pointage ±10 px -> ~±3° sur "
                    "MCP -> pulpe (370 px), le choix des points domine : 49° (base sur la paume) à 56° (MCP)"}


# ----------------------------------------------------------------------------------------------- modèle paramétré
class Main(MK.Modele):
    """`mesure_kapandji10.Modele` (commité) avec : paramètres remplacés (variantes MC1), arche installée, et des cibles
    au choix. Tout en mémoire."""

    def __init__(self, mc1: str = "commite", arche: dict | None = None, cible: str = "auriculaire",
                 pose_doigts: dict | None = None):
        super().__init__("commite")
        p = B5.PARAMS
        if mc1 in ("ecarte", "les_deux"):
            p = replace(p, pouce_neutre_radial_deg=48.0, pouce_neutre_palmaire_deg=39.0)
        if mc1 in ("tourne", "les_deux"):
            p = replace(p, pouce_orientation_axiale_deg=p.pouce_orientation_axiale_deg + 15.0)
        self.p = p
        self.arche = arche or {}
        A.installer(self.arche)
        self.pose_doigts = pose_doigts or {}
        self.cp = B5.centres_pouce(p)
        T = B5.transformations({"doigts": self.pose_doigts}, p, "L")
        self.T_doigts = T
        if cible == "auriculaire":
            c = B5.centres_doigt("auriculaire", p)["mcp"]
            self.cible = np.array(T["auriculaire_p1"].point(self._decale(c)))
        elif cible == "majeur_annulaire":
            u = (B5.u_mcp("majeur", p) + B5.u_mcp("annulaire", p)) / 2
            self.cible = np.array(B5.local((u, 0.0, self.w_palmaire)))
        elif cible == "pulpe_annulaire":
            self.cible = None
            self.pulpe_ann = np.array([T["annulaire_p3"].point(q) for x in self.pieces
                                       if B5.os_de_piece(x) == "annulaire_p3" for q in x.maillage.sommets])
        self.cible_uvw = None if self.cible is None else self.uvw(self.cible)

    def _decale(self, c):
        q = PM.uvw(c)
        return B5.local((q[0], q[1], q[2] + self.w_palmaire))

    def pose(self, a) -> dict:
        return {"pouce": dict(zip(CLES, (float(x) for x in a))), "doigts": self.pose_doigts}

    def mesures(self, a) -> dict:
        T = B5.transformations(self.pose(a), self.p, "L")
        t = T["pouce_p2"]
        pts = self.pulpe @ np.array(t.R).T + np.array(t.t)
        if self.cible is None:
            d2 = np.linalg.norm(pts[:, None, :] - self.pulpe_ann[None, :, :], axis=2)
            i, j = np.unravel_index(int(np.argmin(d2)), d2.shape)
            dist = float(d2[i, j])
        else:
            d = np.linalg.norm(pts - self.cible, axis=1)
            i = int(np.argmin(d))
            dist = float(d[i])
        a1, b1 = np.array(T["pouce_p1"].point(self.cp["pouce_mcp"])), np.array(T["pouce_p1"].point(self.cp["pouce_ip"]))
        bout = np.array(T["pouce_p2"].point(self.cp["bout"]))
        e = (b1 - a1) / np.linalg.norm(b1 - a1)
        c = (bout - a1) / np.linalg.norm(bout - a1)
        return {"distance_cm": dist, "angle_p1_deg": math.degrees(math.asin(float(e @ self.Wv))),
                "angle_mcp_bout_deg": math.degrees(math.asin(float(c @ self.Wv))),
                "pulpe_uvw": [round(x, 3) for x in self.uvw(pts[i])]}

    def f(self, a) -> list:
        m = self.mesures(a)
        return [float(x) for x in a] + [m["distance_cm"], m["angle_p1_deg"]]

    def meilleure(self, n_grille: int = 6) -> list:
        """Grille de `n_grille` valeurs par angle dans les butées (6⁴ = 1 296 poses), puis recherche par motifs depuis
        les 3 meilleures et 3 départs fixes (§ 25 : la recherche locale seule tombe dans des minimums locaux)."""
        grille = itertools.product(*[np.linspace(*self.dom[c], n_grille) for c in CLES])
        res = sorted((self.f(a) for a in grille), key=lambda r: r[4])[:3]
        departs = [r[:4] for r in res] + [[26.5, 25.0, 60.5, 71.75], [26.5, 25.0, 15.0, 55.0], [26.5, -17.0, 60.5, 80.5]]
        pas = [(self.dom[c][1] - self.dom[c][0]) / (n_grille - 1) / 2 for c in CLES]
        return min((self.raffiner(d, pas, it=7) for d in departs), key=lambda r: r[4])

    def posees(self, a, sans=()):
        out = A.pieces_posees(self.pose(a), self.arche, self.p)
        A.installer(self.arche)          # `arche_flexion.pieces_posees` désinstalle l'arche en sortant
        return [x for x in out if cm.nom_brut(x[0]) not in sans]

    def penetrations_tout(self, a) -> list:
        """Toutes les paires pénétrantes (pouce ET rayons de l'arche contre la plaque), profondeur en cm."""
        from fr3d.checks.collisions import profondeur
        posees = self.posees(a)
        ex = A.exclusions("L")
        out = []
        boites = [(n, o, m, m.boite()) for n, o, m in posees]
        for i, (na, oa, ma, ba) in enumerate(boites):
            for nb, ob, mb, bb in boites[i + 1:]:
                if oa == ob:
                    continue
                par_piece = cm._par_piece(oa, ob, "L")
                if tuple(sorted((oa, ob))) in ex and not par_piece:
                    continue
                if par_piece and cm._piece_cmc(na, oa, nb, ob, "L"):
                    continue
                if any(ba[1][k] < bb[0][k] or bb[1][k] < ba[0][k] for k in range(3)):
                    continue
                if cm.collision(ma, mb):
                    y, z = sorted((cm.nom_brut(na), cm.nom_brut(nb)))
                    out.append({"paire": f"{y} / {z}", "penetration_cm": round(profondeur(ma, mb), 4)})
        return sorted(out, key=lambda z: -z["penetration_cm"])


def _arr(r):
    return {"angles_deg": dict(zip(CLES, (round(x, 2) for x in r[:4]))), "distance_cm": round(r[4], 3),
            "angle_p1_deg": round(r[5], 2)}


def distance_bases(arche: dict, p=None) -> float:
    """Base du pouce (C, centre de CMC) -> base des phalanges de l'auriculaire (centre de la MCP 5, arche comprise)."""
    p = p or B5.PARAMS
    A.installer(arche)
    T = B5.transformations(None, p, "L")
    return float(np.linalg.norm(np.array(T["auriculaire_p1"].point(B5.centres_doigt("auriculaire", p)["mcp"]))
                                - np.array(B5.local(p.cmc))))


def arche_de(f5, r5, f4, d5=0.0) -> dict:
    return {"annulaire": {"flexion": float(f4), "rotation": 0.0},
            "auriculaire": {"flexion": float(f5), "rotation": float(r5), "deviation": float(d5)}}


# EN MÉMOIRE SEULEMENT : `arche_flexion` n'a pas l'abduction-adduction de la CMC 5 (Buffi 2013, tableau 1 : 11,37°).
# Pour la mesurer, `rigides` est remplacé DANS CE PROCESSUS par une version qui ajoute, après flexion et rotation, une
# rotation de `deviation` degrés autour de +w par le centre de CMC du rayon (> 0 : la tête part vers −v, le pouce —
# même convention que `B5.axe_ecartement` d'un doigt radial). `deviation` absent ou 0 : `arche_flexion` à l'identique.
_RIGIDES = A.rigides


def _rigides(arche, p=B5.PARAMS, cote="L"):
    out = _RIGIDES(arche, p, cote)
    for d, x in (arche or {}).items():
        dv = x.get("deviation", 0.0)
        if dv:
            R = B5.rot(A.centre_cmc(d, p), B5.repere()["w"], dv).apres(A.rigide_rayon(d, x.get("flexion", 0.0),
                                                                                      x.get("rotation", 0.0), p))
            out[d] = R.miroir() if cote == "R" else R
    return out


A.rigides = _rigides


# --------------------------------------------------------------------------------------------------------- tâches
def t_pose1(_):
    out = {}
    for cible in ("auriculaire", "majeur_annulaire"):
        m = Main(cible=cible)
        r = m.meilleure()
        pass1 = m.f([26.5, 25.0, 60.5, 71.75])
        out[cible] = {"cible_uvw": [round(x, 3) for x in m.cible_uvw], "meilleure": _arr(r),
                      "pose_passe1": _arr(pass1),
                      "butees_atteintes": [c for i, c in enumerate(CLES) if min(abs(r[i] - x) for x in m.dom[c]) < 1e-6],
                      "penetrations": m.penetrations(r[:4])}
        # butée de flexion de CMC relâchée seule (en mémoire) : où la pulpe touche
        lim = m.dom["cmc_flexion"]
        a, pas = r[:4], []
        for hi in [lim[1] + 4 * i for i in range(11)]:
            m.dom["cmc_flexion"] = (lim[0], hi)
            q = m.raffiner(a, [2.0] * 4)
            a = q[:4]
            pas.append({"butee_flexion_cmc_deg": hi, **_arr(q)})
        m.dom["cmc_flexion"] = lim
        out[cible]["flexion_cmc_relachee"] = pas
    return "pose1", out


def t_poseA(_):
    m = Main(cible="pulpe_annulaire", pose_doigts={"annulaire": {"mcp": MCP_ANNULAIRE_POSE_A, "ipp": 0.0, "ipd": 0.0}})
    grille = list(itertools.product(*[np.linspace(*m.dom[c], 9) for c in CLES]))
    res = sorted((m.f(a) for a in grille), key=lambda r: r[4])
    fins = sorted((m.raffiner(r[:4], [3.0] * 4, it=7) for r in res[:6]), key=lambda r: r[4])
    b = fins[0]
    me = m.mesures(b[:4])
    out = {"meilleure": _arr(b), "angle_mcp_bout_deg": round(me["angle_mcp_bout_deg"], 2),
           "butees_atteintes": [c for i, c in enumerate(CLES) if min(abs(b[i] - x) for x in m.dom[c]) < 1e-6],
           "penetrations": m.penetrations(b[:4]), "grille_n": 9, "n_poses": len(grille)}
    rel = {}
    for c, j in (("cmc_flexion", 1), ("cmc_abduction", 1), ("cmc_abduction", 0), ("cmc_flexion", 0), ("pouce_mcp", 1),
                 ("pouce_ip", 1)):
        for plus in (10.0, 20.0, 40.0):
            lo, hi = m.butees[c]
            m.dom[c] = (lo, hi + plus) if j else (lo - plus, hi)
            q = m.raffiner(b[:4], [2.0] * 4)
            m.dom[c] = m.butees[c]
            rel[f"{c}_{'max' if j else 'min'}+{plus:g}"] = {**_arr(q), "gain_cm": round(b[4] - q[4], 3)}
    out["butee_relachee_seule"] = rel
    for c in CLES:
        m.dom[c] = (m.butees[c][0] - 60, m.butees[c][1] + 60)
    q = m.raffiner(b[:4], [4.0] * 4, it=7)
    out["sans_butees"] = {**_arr(q), "penetrations": m.penetrations(q[:4])}
    return "poseA", out


def t_cone(_):
    m = Main()
    C = np.array(B5.local(m.p.cmc))
    def pulpe(phi, alpha, mcp=0.0, ip=0.0):
        T = B5.transformations({"pouce": {"cmc_flexion": phi, "cmc_abduction": alpha, "pouce_mcp": mcp, "pouce_ip": ip}},
                               m.p, "L")
        return np.array(T["pouce_p2"].point(m.cp["bout"])), np.array(T["pouce_mc"].point(m.cp["pouce_mcp"]))
    (f0, f1), (a0, a1) = m.dom["cmc_flexion"], m.dom["cmc_abduction"]
    n = 40
    bord = ([(f0 + (f1 - f0) * i / n, a0) for i in range(n)] + [(f1, a0 + (a1 - a0) * i / n) for i in range(n)]
            + [(f1 - (f1 - f0) * i / n, a1) for i in range(n)] + [(f0, a1 - (a1 - a0) * i / n) for i in range(n)])
    out = {}
    for nom, k in (("pulpe", 0), ("tete_mc1", 1)):
        P0 = pulpe(0.0, 0.0)[k]
        c0 = (P0 - C) / np.linalg.norm(P0 - C)
        pts = np.array([pulpe(fv, av)[k] for fv, av in bord])
        bras = np.linalg.norm(pts - C, axis=1)
        dirs = (pts - C) / bras[:, None]
        ang = np.degrees(np.arccos(np.clip(dirs @ c0, -1, 1)))
        # plan perpendiculaire à c0 : composantes, axes principaux
        e1 = np.cross(c0, k10_w := np.array(m.Wv)); e1 /= np.linalg.norm(e1)
        e2 = np.cross(c0, e1)
        q = np.stack([(pts - C) @ e1, (pts - C) @ e2], axis=1)
        diam = float(max(np.linalg.norm(a - b) for a in pts for b in pts))
        cov = np.cov(q.T)
        val, vec = np.linalg.eigh(cov)
        proj = q @ vec
        larg = (proj.max(axis=0) - proj.min(axis=0)).tolist()
        centre_q = q.mean(axis=0)
        r = np.linalg.norm(q - centre_q, axis=1)
        # angles extrêmes par direction (le long des deux axes de la CMC, depuis le neutre)
        extremes = {}
        for cle, (fv, av) in {"flexion_max": (f1, 0.0), "extension_max": (f0, 0.0), "abduction_max": (0.0, a1),
                              "adduction_max": (0.0, a0)}.items():
            P = pulpe(fv, av)[k]
            d = (P - C) / np.linalg.norm(P - C)
            extremes[cle] = round(float(np.degrees(np.arccos(np.clip(d @ c0, -1, 1)))), 2)
        out[nom] = {"bras_de_levier_cm": [round(float(bras.min()), 3), round(float(bras.max()), 3)],
                    "bras_neutre_cm": round(float(np.linalg.norm(P0 - C)), 3),
                    "diametre_max_cm": round(diam, 3), "largeurs_axes_principaux_cm": [round(x, 3) for x in sorted(larg)],
                    "rayon_depuis_centre_cm": [round(float(r.min()), 3), round(float(r.max()), 3)],
                    "ecart_angulaire_au_neutre_deg": {"min": round(float(ang.min()), 2), "max": round(float(ang.max()), 2)},
                    "extremes_le_long_des_axes_deg": extremes,
                    "ouverture_totale_axes_principaux_deg": [round(float(math.degrees(2 * math.atan(x / 2 / bras.mean()))), 2)
                                                            for x in sorted(larg)],
                    "contour_plan_cm": [[round(x, 3) for x in v] for v in q[::4].tolist()]}
    L = out["pulpe"]["bras_neutre_cm"]
    out["tony"] = {"diametre_cm": 5.0, "rayon_cm": 2.5, "bras_cm_b5": L,
                   "demi_angle_deg": round(math.degrees(math.atan(2.5 / L)), 2),
                   "note": "estimation à vue d'œil (Tony) ; bras = MC1 + P1 + P2 de B5 (C -> pulpe, pouce tendu)"}
    larg = out["pulpe"]["largeurs_axes_principaux_cm"]
    out["b5_demi_angles_deg"] = [round(math.degrees(math.atan(x / 2 / L)), 2) for x in larg]
    out["domaine_cmc_deg"] = {"flexion": m.dom["cmc_flexion"], "abduction": m.dom["cmc_abduction"]}
    # le domaine est un rectangle en (φ, α) : toute direction intermédiaire est atteinte (contrôle : centre du bord)
    out["controle_combinaison"] = {"phi_alpha": [f1, a1], "pulpe_uvw": [round(x, 3) for x in m.uvw(pulpe(f1, a1)[0])]}
    return "cone", out


def t_arche(arg):
    mc1, f5, r5, d5, f4 = arg
    m = Main(mc1=mc1, arche=arche_de(f5, r5, f4, d5))
    r = m.meilleure()
    return ("arche", mc1, f5, r5, d5, f4), {**_arr(r), "distance_bases_cm": round(distance_bases(m.arche, m.p), 3)}


F5 = [0, 10, 14.67, 20, 25, 30, 35, 45]
R5 = [0.0, 27.3]
D5 = [0.0, 11.37, 20.0, 30.0]     # abduction-adduction de la CMC 5 vers le pouce (Buffi : 11,37°), EN MÉMOIRE
MC1 = ("commite", "ecarte", "tourne", "les_deux")
BUFFI = {"f4": 7.65, "f5": 14.67, "r5": 27.30, "d5": 11.37}
# La flexion de la CMC 4 ne déplace pas la cible (base de l'auriculaire) : elle n'entre que dans la pose A (annulaire).


def taches_arche():
    out = [(mc1, f5, r5, d5, 0.0) for mc1 in MC1 for f5 in F5 for r5 in R5 for d5 in D5]
    out += [("commite", 0.0, 0.0, 0.0, BUFFI["f4"])]                                  # MC4 seul (contrôle : sans effet)
    return sorted(set(out))


def t_minimale(arg):
    """À une arche donnée : pose 1 vers l'auriculaire (recouvrement sur 88 poses, pénétrations, distance des bases) et
    pose A (pouce / annulaire, grille 9⁴ + motifs)."""
    mc1, f5, r5, d5, f4 = arg
    m = Main(mc1=mc1, arche=arche_de(f5, r5, f4, d5))
    r = m.meilleure()
    pose = m.pose(r[:4])
    grille = {f"ipp{a:g}_ipd{b:g}": PM.recouvrement_auriculaire({"pouce": pose["pouce"]}, m.p, 90.0, a, b)["recouvrement_cm"]
              for a in range(0, 101, 10) for b in range(0, 71, 10)}
    pen = m.penetrations_tout(r[:4])
    bases = round(distance_bases(m.arche, m.p), 3)
    mA = Main(mc1=mc1, arche=arche_de(f5, r5, f4, d5), cible="pulpe_annulaire",
              pose_doigts={"annulaire": {"mcp": MCP_ANNULAIRE_POSE_A, "ipp": 0.0, "ipd": 0.0}})
    rA = mA.meilleure(n_grille=9)
    return ("minimale", mc1, f5, r5, d5, f4), {
        "pouce_auriculaire": {**_arr(r), "penetrations": pen}, "distance_bases_cm": bases,
        "recouvrement_88": {"max_cm": max(grille.values()), "min_cm": min(grille.values()),
                            "n_poses_positives": sum(1 for v in grille.values() if v > 0), "grille": grille},
        "pose_A": _arr(rA)}


def rapport_buffi(f5, r5, d5) -> float:
    """Le creusement en multiples des amplitudes de Buffi 2013 (le plus grand des trois rapports)."""
    return max(f5 / BUFFI["f5"], r5 / BUFFI["r5"], d5 / BUFFI["d5"])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv
    n = int(a[a.index("--processus") + 1]) if "--processus" in a else 8
    t0 = time.time()
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RACINE, capture_output=True, text=True).stdout.strip()
    out = {"ticket": "FR3DV2-27", "section": "docs/FR3DV2-27-arche-palmaire-methode.md § 26", "commit": sha,
           "nature": "LECTURE SEULE, CALCUL DE CIBLE : B5 n'est pas modifié ; arche, variantes MC1 et butées relâchées "
                     "en mémoire seulement ; pénétrations rapportées sans correction",
           "photo_A": {**PHOTO_A, "lecture": lecture_photo_a()},
           "hypothese_partage_flexion_cmc": "26,5 / 26,5 (arc de Cooney 1981 réparti également) : HYPOTHÈSE explicite, "
                                            "aucune source de la répartition trouvée (§ 26.5)",
           "contact_cm": CONTACT_CM, "arche": {}, "mc1_variantes": {
               "commite": "MC1 37,6 / 23,8°, orientation axiale 19,1°",
               "ecarte": "MC1 48 / 39° (moyennes osseuses, § 23)", "tourne": "orientation axiale 19,1 + 15 = 34,1°",
               "les_deux": "48 / 39° et 34,1°"}}
    with Pool(n, maxtasksperchild=4) as pool:
        for cle, r in pool.imap_unordered(lambda_tache, [("pose1",), ("poseA",), ("cone",)]):
            out[cle] = r
            print(cle, "fait", round(time.time() - t0, 1), flush=True)
        for k, r in pool.imap_unordered(t_arche, taches_arche(), chunksize=2):
            out["arche"][cle_arche(*k[1:])] = r
        print("arche faite", round(time.time() - t0, 1), flush=True)
        # arche minimale au contact, par variante de MC1 : le plus petit multiple des amplitudes de Buffi
        mini = {}
        for mc1 in MC1:
            cand = [(rapport_buffi(f5, r5, d5), f5 + r5 + d5, f5, r5, d5) for f5 in F5 for r5 in R5 for d5 in D5
                    if out["arche"][cle_arche(mc1, f5, r5, d5, 0.0)]["distance_cm"] <= CONTACT_CM]
            meil = min(((out["arche"][cle_arche(mc1, f5, r5, d5, 0.0)]["distance_cm"], f5, r5, d5)
                        for f5 in F5 for r5 in R5 for d5 in D5))
            mini[mc1] = {"contact": None if not cand else {"f5": min(cand)[2], "r5": min(cand)[3], "d5": min(cand)[4],
                                                          "multiple_buffi": round(min(cand)[0], 3)},
                         "plus_proche": {"distance_cm": meil[0], "f5": meil[1], "r5": meil[2], "d5": meil[3]}}
        out["arche_minimale"] = mini
        sel = {("commite", 0.0, 0.0, 0.0, 0.0), ("commite", 0.0, 0.0, 0.0, BUFFI["f4"]),
               ("commite", BUFFI["f5"], BUFFI["r5"], BUFFI["d5"], BUFFI["f4"])}
        for mc1, x in mini.items():
            c = x["contact"] or x["plus_proche"]
            sel.add((mc1, c["f5"], c["r5"], c["d5"], BUFFI["f4"]))
        out["a_l_arche"] = {}
        for k, r in pool.imap_unordered(t_minimale, sorted(sel)):
            out["a_l_arche"][cle_arche(*k[1:])] = r
            print("à l'arche", k, r["pouce_auriculaire"]["distance_cm"], r["recouvrement_88"]["max_cm"],
                  r["pose_A"]["distance_cm"], flush=True)
    out["duree_s"] = round(time.time() - t0, 1)
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"écrit {SORTIE} ({out['duree_s']} s)")


def cle_arche(mc1, f5, r5, d5, f4) -> str:
    return f"{mc1}|f5={f5:g}|r5={r5:g}|d5={d5:g}|f4={f4:g}"


def resumer():
    """Ajoute `resume_arche` à l'artefact : décomposition aux amplitudes de Buffi (B5 commité), arche minimale, MC1."""
    sys.stdout.reconfigure(encoding="utf-8")
    out = json.loads(SORTIE.read_text(encoding="utf-8"))
    ar, al = out["arche"], out["a_l_arche"]
    B = BUFFI
    sans = al[cle_arche("commite", 0, 0, 0, 0)]
    buffi = al[cle_arche("commite", B["f5"], B["r5"], B["d5"], B["f4"])]
    etapes = {"sans_arche": ar[cle_arche("commite", 0, 0, 0, 0)]["distance_cm"],
              "mc4_seul_7_65": ar[cle_arche("commite", 0, 0, 0, B["f4"])]["distance_cm"],
              "mc5_flexion_14_67": ar[cle_arche("commite", B["f5"], 0, 0, 0)]["distance_cm"],
              "mc5_flexion_rotation_27_3": ar[cle_arche("commite", B["f5"], B["r5"], 0, 0)]["distance_cm"],
              "mc5_flexion_rotation_deviation_11_37": ar[cle_arche("commite", B["f5"], B["r5"], B["d5"], 0)]["distance_cm"]}
    mc1 = {m: {"sans_arche_cm": ar[cle_arche(m, 0, 0, 0, 0)]["distance_cm"],
               "mc5_buffi_cm": ar[cle_arche(m, B["f5"], B["r5"], B["d5"], 0)]["distance_cm"], **out["arche_minimale"][m]}
           for m in MC1}
    mi = out["arche_minimale"]["commite"]
    c = mi["contact"] or mi["plus_proche"]
    a_min = al[cle_arche("commite", c["f5"], c["r5"], c["d5"], B["f4"])]
    res = {"etapes_buffi_cm": etapes, "bases_repos_cm": sans["distance_bases_cm"],
           "bases_buffi_cm": buffi["distance_bases_cm"], "recouvrement_sans_arche_cm": sans["recouvrement_88"]["max_cm"],
           "recouvrement_buffi_cm": buffi["recouvrement_88"]["max_cm"],
           "pose_A_sans_arche_cm": sans["pose_A"]["distance_cm"], "pose_A_buffi_cm": buffi["pose_A"]["distance_cm"],
           "penetrations_buffi": buffi["pouce_auriculaire"]["penetrations"], "par_mc1": mc1,
           "arche_minimale": {**c, "atteint_le_contact": mi["contact"] is not None,
                              "multiple_buffi": round(rapport_buffi(c["f5"], c["r5"], c["d5"]), 3),
                              "distance_cm": a_min["pouce_auriculaire"]["distance_cm"],
                              "bases_cm": a_min["distance_bases_cm"], "recouvrement_cm": a_min["recouvrement_88"]["max_cm"],
                              "pose_A_cm": a_min["pose_A"]["distance_cm"],
                              "penetrations": a_min["pouce_auriculaire"]["penetrations"]}}
    out["resume_arche"] = res
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


def t_reste(arg):
    """Ce qui reste à l'arche de Buffi complète (B5 commité) : chaque butée du pouce relâchée seule, par pas de 2°,
    jusqu'au contact — le nombre de degrés au-delà de la butée qu'il faudrait (en mémoire)."""
    cible, c, j = arg
    B = BUFFI
    if cible == "auriculaire":
        m = Main(arche=arche_de(B["f5"], B["r5"], B["f4"], B["d5"]))
    else:
        m = Main(arche=arche_de(B["f5"], B["r5"], B["f4"], B["d5"]), cible="pulpe_annulaire",
                 pose_doigts={"annulaire": {"mcp": MCP_ANNULAIRE_POSE_A, "ipp": 0.0, "ipd": 0.0}})
    r = m.meilleure(n_grille=6 if cible == "auriculaire" else 9)
    a, pas = r[:4], []
    lo, hi = m.butees[c]
    for k in range(1, 31):
        m.dom[c] = (lo, hi + 2 * k) if j else (lo - 2 * k, hi)
        q = m.raffiner(a, [2.0] * 4)
        a = q[:4]
        pas.append({"au_dela_deg": 2 * k, **_arr(q)})
        if q[4] <= CONTACT_CM:
            break
    m.dom[c] = m.butees[c]
    contact = next((x for x in pas if x["distance_cm"] <= CONTACT_CM), None)
    return (cible, f"{c}_{'max' if j else 'min'}"), {"depart": _arr(r), "contact": contact,
                                                     "plus_proche": min(pas, key=lambda x: x["distance_cm"]),
                                                     "penetrations_contact": None if contact is None else
                                                     m.penetrations_tout([contact["angles_deg"][x] for x in CLES])}


def reste(n=8):
    sys.stdout.reconfigure(encoding="utf-8")
    out = json.loads(SORTIE.read_text(encoding="utf-8"))
    taches = [(cib, c, j) for cib in ("auriculaire", "annulaire") for c, j in
              (("cmc_flexion", 1), ("cmc_abduction", 1), ("cmc_abduction", 0), ("pouce_mcp", 1), ("pouce_ip", 1))]
    res = {}
    with Pool(n) as pool:
        for (cib, b), r in pool.imap_unordered(t_reste, taches):
            res.setdefault(cib, {})[b] = r
            print(cib, b, r["contact"] and (r["contact"]["au_dela_deg"], r["contact"]["angles_deg"]),
                  r["plus_proche"]["distance_cm"], flush=True)
    out["reste_a_buffi"] = res
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def lambda_tache(arg):
    return {"pose1": t_pose1, "poseA": t_poseA, "cone": t_cone}[arg[0]](None)


if __name__ == "__main__":
    if "--resumer" in sys.argv:
        resumer()
    elif "--reste" in sys.argv:
        reste()
    else:
        main()
        resumer()
        reste()
