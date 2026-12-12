"""FR3DV2-27 § 31.5 : la pose 1 (pouce couché contre l'index) — la pulpe du pouce au PLI DE LA MCP DE L'INDEX (repère
de la photo « pouce collé », § 29.2 : u = 0,6015 HL du pli du poignet, bord radial de P1 de l'index, w = 0), P1 proche
du parallèle au plan palmaire.

La pose est cherchée dans les butées de B5 (les quatre angles du pouce, `mesure_kapandji10_suite.Main.meilleure`) ;
`flexion` : la butée de flexion de la CMC essayée, l'extension prenant le reste de l'arc de Cooney (53°) — le PARTAGE
flexion / extension (HYP-PARTAGE-FE, 26,5 / 26,5, sans source). L'adduction (17°) ne bouge pas (arc 60° intouché).

    python -m fr3d.checks.pose1_index_s31 <sortie.json> [<flexion> ...]
"""
from __future__ import annotations

import json
import sys
from dataclasses import replace

import numpy as np

from fr3d.articulations import b5_main as B5
from fr3d.checks import cmc1_position_s29 as CP
from fr3d.checks import mesure_kapandji10_suite as S

DISTANCE_POSE1_CM = 0.3
P1_PARALLELE_DEG = 5.0      # ± 5° : choix de session du § 29.5, inchangé
ARC_FE_DEG = 53.0           # Cooney 1981 : arc de flexion-extension


def pli_index_uvw(p: B5.Parametres = B5.PARAMS) -> tuple:
    u = CP.lecture_photo()["pli_index_hl"] * p.longueur_main
    return (u, B5.v_doigt("index", p) - p.rayons[0], 0.0)


def modele(flexion: float | None = None) -> S.Main:
    m = S.Main(cible="majeur_annulaire")
    m.cible = np.array(B5.local(pli_index_uvw(m.p)))
    m.cible_uvw = m.uvw(m.cible)
    if flexion is not None:
        m.dom = dict(m.dom)
        m.dom["cmc_flexion"] = (-(ARC_FE_DEG - flexion), flexion)
    return m


def mesurer(flexion: float | None = None) -> dict:
    m = modele(flexion)
    r = m.meilleure()
    mes = m.mesures(r[:4])
    return {"butee_flexion": m.dom["cmc_flexion"][1], "butee_extension": -m.dom["cmc_flexion"][0],
            "angles_deg": dict(zip(S.CLES, (round(x, 3) for x in r[:4]))), "distance_cm": round(r[4], 4),
            "angle_p1_deg": round(r[5], 2), "pulpe_uvw": mes["pulpe_uvw"],
            "pli_uvw": [round(x, 3) for x in m.cible_uvw],
            "penetrations": m.penetrations_tout(r[:4])}


def parametres_partage(flexion: float, p: B5.Parametres = B5.PARAMS) -> B5.Parametres:
    b = dict(p.butees_cmc)
    b["flexion"], b["extension"] = flexion, ARC_FE_DEG - flexion
    return replace(p, butees_cmc=tuple(b.items()))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    flexions = [float(x) for x in sys.argv[2:]] or [None]
    out = {str(f): mesurer(f) for f in flexions}
    with open(sys.argv[1], "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1, default=str)
    for f, r in out.items():
        print(f, r["distance_cm"], r["angle_p1_deg"], r["angles_deg"], r["penetrations"][:3])
