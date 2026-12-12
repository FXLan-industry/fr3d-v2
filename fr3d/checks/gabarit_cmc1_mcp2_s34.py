"""FR3DV2-27 § 34.1 — le gabarit de Tony, mesuré sur le modèle : dist(centre CMC 1, centre MCP 2) contre la longueur
de l'index de la MCP 2 à la pointe.

Source : « mesure photo Tony, gabarit index de l'autre main » (2026-12-12, image `img_633e90d3de04` : l'index de
l'autre main posé de la base du pouce, sur l'éminence thénar, jusqu'à la base de l'index ; il couvre la travée).
Critère (Pepper, 2026-12-12) : centres ARTICULAIRES du modèle, sans plis de peau ; rapport ≈ 1,0, tolérance ±10 %.
Le rapport 1,64 du 11:01 (mesuré depuis le pli palmaire) est jeté.

- centre CMC 1 = `Parametres.cmc` (u, v, w), le centre de la CMC du pouce au repos (pivot à la pose de repos) ;
- centre MCP 2 = (`u_mcp("index")`, `v_doigt("index")`, 0) — le centre de la MCP de l'index (`centres_doigt`) ;
- index = P1 + P2 + P3 de l'index (`longueurs("index")[1:]`), de la MCP au bout du doigt.

    python -m fr3d.checks.gabarit_cmc1_mcp2_s34 [<sortie.json>]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from fr3d.articulations import b5_main as B5

TOLERANCE = 0.10


def mesurer(p: B5.Parametres = B5.PARAMS) -> dict:
    c = tuple(p.cmc)
    m = (B5.u_mcp("index", p), B5.v_doigt("index", p), 0.0)
    d = math.dist(c, m)
    li = sum(p.longueurs("index")[1:])
    r = d / li
    return {"centre_cmc1_uvw_cm": [round(x, 4) for x in c], "centre_mcp2_uvw_cm": [round(x, 4) for x in m],
            "composantes_cmc1_vers_mcp2_cm": {"u_axe_main": round(m[0] - c[0], 4), "v_paume": round(m[1] - c[1], 4),
                                              "w_palmaire": round(m[2] - c[2], 4)},
            "dist_cmc1_mcp2_cm": round(d, 4), "index_mcp2_pointe_cm": round(li, 4), "rapport": round(r, 4),
            "ecart_a_1": round(r - 1.0, 4), "dans_tolerance_10pc": abs(r - 1.0) <= TOLERANCE,
            "longueur_main_cm": p.longueur_main}


def recul_vers_1(p: B5.Parametres = B5.PARAMS) -> dict:
    """§ 34.2 — LE recul unique : la CMC 1 glisse en proximal (−u, l'axe de la main), dans le plan de la paume (v, w
    inchangés), jusqu'à dist(CMC 1, MCP 2) = index MCP 2 -> pointe (rapport 1,0). Un seul déplacement, calculé, pas
    cherché."""
    c = tuple(p.cmc)
    m = (B5.u_mcp("index", p), B5.v_doigt("index", p), 0.0)
    li = sum(p.longueurs("index")[1:])
    du = math.sqrt(li ** 2 - (m[1] - c[1]) ** 2 - (m[2] - c[2]) ** 2)
    nouveau = (m[0] - du, c[1], c[2])
    return {"cmc_avant_uvw_cm": list(c), "cmc_apres_uvw_cm": [round(x, 4) for x in nouveau],
            "deplacement_u_axe_main_cm": round(nouveau[0] - c[0], 4), "deplacement_v_paume_cm": 0.0,
            "deplacement_w_cm": 0.0, "dist_apres_cm": round(math.dist(nouveau, m), 4),
            "rapport_apres": round(math.dist(nouveau, m) / li, 4),
            "u_apres_hl": round(nouveau[0] / p.longueur_main, 4),
            "cao_2021_cmc_u_hl_ic95": [0.104, 0.116]}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    out = {"mesure": mesurer(), "recul_vers_1": recul_vers_1()}
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))
