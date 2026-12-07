"""Contrôles de la main B5 (FR3DV2-4, étape 7) — commit 3 : la MESURE, avant la main.

Le protocole (docs/FR3DV2-4-etape7-b5.md § 1, commit précédent) devient du code : tolérance de la méthode silhouette,
plafonds sourcés (ou hypothèse), et le rouge prévu sur la main de Dummy 13. La main B5 n'existe pas encore : ce qui
est mesuré ici, c'est la règle et la main qu'elle doit rejeter.
"""
from __future__ import annotations

import math

H = 160.0
PAS_TRANCHE_SILHOUETTE_CM = 0.25          # fr3d.exploration.silhouette.mesurer(pas=0.25)
EPAISSEUR_MAX_HYPOTHESE_CM = 3.0          # § 1.4 : HYPOTHÈSE, source manquante (dette)
ANSUR_II_FEMMES_MM = {"stature": 1628.5, "longueur_main": 181.1, "largeur_main": 78.2}   # § 1.2, § 1.3
DRILLIS_CONTINI_MAIN = 0.108                 # § 1.2 (Winter, fig. 4.1 ; non relu dans cette session)


def tolerance_longueur(inclinaison_bras_deg: float, pas: float = PAS_TRANCHE_SILHOUETTE_CM) -> float:
    """Incertitude de la méthode silhouette sur la longueur de la main : chacun des deux bouts (pli du poignet, bout
    du majeur) est lu sur une tranche horizontale de pas `pas` — au pire un pas chacun, rapporté à l'axe du bras
    incliné (la longueur est (z_poignet − z_bout) / cos(inclinaison))."""
    return 2.0 * pas / math.cos(math.radians(inclinaison_bras_deg))


def reference(sil: dict) -> dict:
    """Les références du protocole, depuis l'artefact de la silhouette (mesures_silhouette.json)."""
    d = sil["details_silhouette"]
    a = ANSUR_II_FEMMES_MM
    return {"longueur_cm": round(d["longueur_main_le_long_de_l_axe"], 4),
            "tolerance_cm": round(tolerance_longueur(d["inclinaison_bras_deg"]), 4),
            "largeur_max_cm": round(a["largeur_main"] / a["stature"] * H, 4),
            "epaisseur_max_cm": EPAISSEUR_MAX_HYPOTHESE_CM,
            "controles_croises_cm": {"drillis_contini_0_108_H": round(DRILLIS_CONTINI_MAIN * H, 2),
                                     "ansur_ii_femmes": round(a["longueur_main"] / a["stature"] * H, 2)}}


def mesures_dummy13(sil: dict) -> dict:
    """La main de Dummy 13 (hand-open) à 1,60 m : longueur depuis le centre du poignet (repère bout_doigts), épaisseur
    (leviers.main, relevée à l'exploration) ; largeur aux têtes métacarpiennes : jamais mesurée (None)."""
    from fr3d.articulations import b4_poignet as B4
    from fr3d.exploration import dummy13 as d13
    return {"longueur_cm": round(d13.REPERES["hand-open-left"]["bout_doigts"][1] * B4.echelle(), 4),
            "largeur_paume_cm": None, "epaisseur_paume_cm": sil["leviers"]["main"]["epaisseur_x_cm"]}


def controle_proportions(m: dict, ref: dict) -> list[str]:
    """m : {longueur_cm, largeur_paume_cm, epaisseur_paume_cm} d'une main ; ref : {longueur_cm, tolerance_cm,
    largeur_max_cm, epaisseur_max_cm}. Liste vide = conforme au protocole."""
    e = []
    if abs(m["longueur_cm"] - ref["longueur_cm"]) > ref["tolerance_cm"]:
        e.append(f"longueur {m['longueur_cm']:.2f} cm : hors de {ref['longueur_cm']:.2f} ± {ref['tolerance_cm']:.2f} cm "
                 "(silhouette, incertitude de la méthode)")
    if m.get("largeur_paume_cm") is not None and m["largeur_paume_cm"] > ref["largeur_max_cm"]:
        e.append(f"largeur de paume {m['largeur_paume_cm']:.2f} cm > plafond {ref['largeur_max_cm']:.2f} cm")
    if m["epaisseur_paume_cm"] > ref["epaisseur_max_cm"]:
        e.append(f"épaisseur de paume {m['epaisseur_paume_cm']:.2f} cm > plafond {ref['epaisseur_max_cm']:.2f} cm")
    return e


def en_h(m: dict) -> dict:
    return {k.replace("_cm", "_H"): round(v / H, 5) for k, v in m.items() if v is not None and k.endswith("_cm")}
