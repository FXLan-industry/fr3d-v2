"""FR3DV2-27 § 27.1 : la pose 2 (photo de profil, § 26.2) — pulpe du pouce contre la pulpe de l'annulaire, MCP de
l'annulaire à 90° (dans sa butée 90,5°), IPP et IPD tendues ; le pouce cherché DANS SES BUTÉES (celles de
`B5.PARAMS`, lues à la construction). Distance = sommets les plus proches des pièces distales (pouce_p2 / pouce_bout
contre annulaire_p3), comme `mesure_kapandji10_suite.Main(cible="pulpe_annulaire")`. Contact = ≤ `CONTACT_CM`
(0,05 cm, la constante du § 26).

Recherche : grille de `N_GRILLE` valeurs par angle (4 angles du pouce), puis recherche par motifs
(`mesure_kapandji10.Modele.raffiner`) depuis les `N_DEPARTS` meilleures. Aucune arche, aucun éventail : B5 seul.

    python -m fr3d.checks.pose2_pouce_annulaire
"""
from __future__ import annotations

import itertools
import json
import math
import sys

import numpy as np

from fr3d.articulations import b5_main as B5
from fr3d.checks import mesure_kapandji10 as MK

CLES = MK.CLES
CONTACT_CM = 0.05
MCP_ANNULAIRE_DEG = 90.0
N_GRILLE = 7
N_DEPARTS = 4
POSE_DOIGTS = {"annulaire": {"mcp": MCP_ANNULAIRE_DEG, "ipp": 0.0, "ipd": 0.0}}


class Pose2(MK.Modele):
    def __init__(self, p: B5.Parametres | None = None):
        super().__init__("commite")
        if p is not None:
            self.p = p
            self.dom = {"cmc_flexion": (-p.butee_cmc("extension"), p.butee_cmc("flexion")),
                        "cmc_abduction": (-p.butee_cmc("adduction"), p.butee_cmc("abduction")),
                        "pouce_mcp": (-p.butee_extension_deg, dict(p.butee_pouce)["pouce_mcp"]),
                        "pouce_ip": (-p.butee_extension_deg, dict(p.butee_pouce)["pouce_ip"])}
            self.butees = dict(self.dom)
        T = B5.transformations({"doigts": POSE_DOIGTS}, self.p, "L")
        self.pulpe_ann = np.array([T["annulaire_p3"].point(q) for x in self.pieces
                                   if B5.os_de_piece(x) == "annulaire_p3" for q in x.maillage.sommets])

    def pose(self, a) -> dict:
        return {"pouce": dict(zip(CLES, (float(x) for x in a))), "doigts": POSE_DOIGTS}

    def mesures(self, a) -> dict:
        T = B5.transformations(self.pose(a), self.p, "L")
        t = T["pouce_p2"]
        pts = self.pulpe @ np.array(t.R).T + np.array(t.t)
        d2 = np.linalg.norm(pts[:, None, :] - self.pulpe_ann[None, :, :], axis=2)
        a1 = np.array(T["pouce_p1"].point(self.cp["pouce_mcp"]))
        b1 = np.array(T["pouce_p1"].point(self.cp["pouce_ip"]))
        e = (b1 - a1) / np.linalg.norm(b1 - a1)
        return {"distance_cm": float(d2.min()), "angle_p1_deg": math.degrees(math.asin(float(e @ self.Wv)))}

    def meilleure(self) -> list:
        grille = itertools.product(*[np.linspace(*self.dom[c], N_GRILLE) for c in CLES])
        res = sorted((self.f(a) for a in grille), key=lambda r: r[4])[:N_DEPARTS]
        pas = [(self.dom[c][1] - self.dom[c][0]) / (N_GRILLE - 1) / 2 for c in CLES]
        return min((self.raffiner(r[:4], pas, it=7) for r in res), key=lambda r: r[4])


def mesurer(p: B5.Parametres | None = None) -> dict:
    m = Pose2(p)
    r = m.meilleure()
    return {"angles_deg": dict(zip(CLES, (round(x, 3) for x in r[:4]))), "distance_cm": round(r[4], 4),
            "angle_p1_deg": round(r[5], 2), "contact": r[4] <= CONTACT_CM,
            "butees_cmc_deg": dict(m.p.butees_cmc),
            "butees_atteintes": [c for i, c in enumerate(CLES) if min(abs(r[i] - x) for x in m.dom[c]) < 1e-6],
            "penetrations": m.penetrations(r[:4])}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(mesurer(), ensure_ascii=False, indent=1))
