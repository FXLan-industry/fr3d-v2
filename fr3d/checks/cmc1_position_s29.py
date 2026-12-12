"""FR3DV2-27 § 29.1-29.3 (lecture seule) : la position de la CMC du pouce dans B5, comparée à la littérature et à la
photo « pouce collé » de Tony ; le jalon « pouce collé » (pulpe au pli de la MCP de l'index) chez Tony et dans B5.

- Littérature : Cao Y, Yang X, Lim Z, Jung H, Park D, You H, « A Linkage Representation of the Human Hand Skeletal
  System Using CT Hand Scan Images », Appl. Sci. 2021 ; 11(13) : 5857, doi:10.3390/app11135857 — p. 4 (§ 2.3) :
  « The wrist joint center was estimated as the intersection of the distal wrist crease and the centerline of the
  third metacarpal » ; p. 7 (§ 3) : « The y-coordinates were modeled as a linear function of hand length: y = C × HL »
  ; tableau 3 (p. 7), pouce, CMC : y = 0,110 ± 0,003 × HL (IC 95 % [0,104 ; 0,116]), R² 0,990 (15 mains d'hommes, CT) ;
  majeur, MCP : 0,458 ± 0,004. Tableau 5 (p. 7, sujet de validation, HL 189 mm) : CMC du pouce y = 21,0 mm mesuré.
  Le repère de Cao (origine au pli distal du poignet, y vers la MCP du majeur) est celui de B5 (W = le pli du poignet,
  hypothèse de FR3DV2-4 étape 7 ; u = l'axe de l'avant-bras, qui est celui de la main au repos).
- Photo (C:/ProgramData/Friday/images/9f/9f2f6a93…, 946 × 2048 px, main gauche paume face à l'objectif, pouce collé au
  bord radial de l'index) : repères LUS à l'œil sur grilles de 25 / 50 px (±10 px). Le dépôt est public : la photo
  n'est pas commitée, seuls ces repères. Aucune échelle métrique : les longueurs sont en longueurs de main (pli du
  poignet -> bout du majeur, la définition de `longueur_main`) et en longueurs d'index (bout -> pli digital proximal).

    python -m fr3d.checks.cmc1_position_s29 <sortie.json>
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np

from fr3d.articulations import b5_main as B5
from fr3d.checks import mesure_kapandji10_suite as S

CAO_2021_CMC_POUCE_Y_HL = (0.110, 0.104, 0.116)     # tableau 3, p. 7 : moyenne, IC 95 %
CAO_2021_MCP_MAJEUR_Y_HL = 0.458
PHOTO = {
    "fichier": "C:/ProgramData/Friday/images/9f/9f2f6a93ef7e741b63b3e8adff849ba3714c0e0493af0f054ac918dd902d1eee.jpg",
    "pli_distal_poignet_y_px": 1505,      # pli le plus distal, à la base des éminences (x 450-700)
    "bout_majeur_y_px": 333,
    "bout_index_px": [520, 393],
    "pli_digital_index_px": [470, 800],   # pli de la base de l'index (« pli de la MCP de l'index »), x 400-525
    "bout_pouce_px": [320, 745],
    "pli_ip_pouce_y_px": 958,
    "note": "pulpe = centre du coussinet distal, à 35 % de la longueur bout -> pli IP depuis le bout (même définition "
            "dans B5 : IP + 0,65 (bout − IP))",
}
FRACTION_PULPE = 0.35


def lecture_photo() -> dict:
    f = PHOTO
    hl = f["pli_distal_poignet_y_px"] - f["bout_majeur_y_px"]
    li = float(np.hypot(*np.subtract(f["bout_index_px"], f["pli_digital_index_px"])))
    y_pulpe = f["bout_pouce_px"][1] + FRACTION_PULPE * (f["pli_ip_pouce_y_px"] - f["bout_pouce_px"][1])
    depuis_pli = lambda y: (f["pli_distal_poignet_y_px"] - y) / hl     # noqa: E731
    return {"longueur_main_px": hl, "longueur_index_px": round(li, 1),
            "pli_index_hl": round(depuis_pli(f["pli_digital_index_px"][1]), 4),
            "pulpe_pouce_hl": round(depuis_pli(y_pulpe), 4), "bout_pouce_hl": round(depuis_pli(f["bout_pouce_px"][1]), 4),
            "ecart_pulpe_pli_hl": round((f["pli_digital_index_px"][1] - y_pulpe) / hl, 4),
            "ecart_pulpe_pli_index": round((f["pli_digital_index_px"][1] - y_pulpe) / li, 4)}


def position_cmc(p: B5.Parametres = B5.PARAMS) -> dict:
    hl = p.longueur_main
    c, lo, hi = (x * hl for x in CAO_2021_CMC_POUCE_Y_HL)
    return {"b5_u_cm": p.cmc[0], "b5_uvw_cm": list(p.cmc), "b5_u_hl": round(p.cmc[0] / hl, 4),
            "cao_2021_u_cm": round(c, 3), "cao_2021_ic95_cm": [round(lo, 3), round(hi, 3)],
            "ecart_b5_moins_cao_cm": round(p.cmc[0] - c, 3),
            "controle_repere_mcp_majeur": {"b5_hl": round(B5.u_mcp("majeur", p) / hl, 4),
                                           "cao_2021_hl": CAO_2021_MCP_MAJEUR_Y_HL},
            "bases_mc2_mc5_u_cm": round(B5.u_mcp("index", p) - p.longueurs("index")[0], 3)}


def longueurs(p: B5.Parametres = B5.PARAMS) -> dict:
    """La longueur des segments, à côté de la position de la base (même dessin)."""
    hl = p.longueur_main
    po = p.longueurs("pouce")
    return {"b5_cmc_bout_cm": round(sum(po), 3), "b5_segments_cm": [round(x, 3) for x in po],
            "cao_2021_cmc_bout_cm": round((0.233 + 0.179 + 0.137) * hl, 3),
            "cao_2021_source": "tableau 2, p. 6 : métacarpien 0,233, phalange proximale 0,179, distale 0,137 × HL",
            "rapport_p1p2_pouce_p2p3_index_b5": round((po[1] + po[2]) / sum(p.longueurs("index")[2:]), 3),
            "rapport_tony_photo_mesure_s24": 1.235}


def jalon_b5(u_pli_cm: float, p: B5.Parametres = B5.PARAMS) -> dict:
    """Pulpe du pouce (MCP = IP = 0) -> pli de la MCP de l'index (bord radial de P1 de l'index au niveau u du pli) ;
    la CMC seule bouge : adduction maximale, flexion libre dans les butées ; puis sans butée."""
    m = S.Main(cible="majeur_annulaire")
    m.cible = np.array(B5.local((u_pli_cm, B5.v_doigt("index", p) - p.rayons[0], 0.0)))
    m.cible_uvw = m.uvw(m.cible)

    def best(df, da, n):
        res = min(((m.mesures([f, a, 0.0, 0.0])["distance_cm"], f, a)
                   for f, a in itertools.product(np.linspace(*df, n), np.linspace(*da, n))))
        d, f, a = res
        pas = [(df[1] - df[0]) / n, (da[1] - da[0]) / n]
        while pas[0] > 0.01:
            amel = False
            for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                f2, a2 = f + x * pas[0], a + y * pas[1]
                if df[0] <= f2 <= df[1] and da[0] <= a2 <= da[1]:
                    d2 = m.mesures([f2, a2, 0.0, 0.0])["distance_cm"]
                    if d2 < d - 1e-6:
                        d, f, a, amel = d2, f2, a2, True
            if not amel:
                pas = [z / 2 for z in pas]
        r = m.mesures([f, a, 0.0, 0.0])
        return {"cmc_flexion": round(f, 2), "cmc_abduction": round(a, 2), "distance_cm": round(d, 3),
                "pulpe_uvw": r["pulpe_uvw"], "angle_p1_deg": round(r["angle_p1_deg"], 2)}

    fl, ad = (-p.butee_cmc("extension"), p.butee_cmc("flexion")), (-p.butee_cmc("adduction"), p.butee_cmc("abduction"))
    return {"pli_uvw_cm": [round(x, 3) for x in m.cible_uvw],
            "dans_les_butees": best(fl, ad, 25),
            "sans_butees": best((-90.0, 90.0), (-90.0, 60.0), 37)}


def mesurer() -> dict:
    p = B5.PARAMS
    ph = lecture_photo()
    u_pli = ph["pli_index_hl"] * p.longueur_main
    return {"photo": ph, "cmc": position_cmc(p), "longueurs": longueurs(p),
            "jalon": {"tony_pulpe_moins_pli_cm": round(ph["ecart_pulpe_pli_hl"] * p.longueur_main, 3),
                      "pli_index_u_cm": round(u_pli, 3), "b5": jalon_b5(u_pli, p)}}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    out = mesurer()
    Path(sys.argv[1]).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))
