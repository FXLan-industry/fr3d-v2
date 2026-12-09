"""FR3DV2-26 § 10.9 : l'orientation axiale du métacarpien du pouce au neutre, ESTIMÉE par la pulpe du pouce de la
silhouette (la pose de construction du maillage).

Python pur, sur deux artefacts commités : `pulpe_pouce_silhouette.json` (la section de la phalange distale du pouce,
lue sur le maillage par `fr3d/blender/pulpe_pouce.py`) et `recalage_main_b5.json` (le repère de la main posée et recalée,
comme `fr3d.checks.neutre_cmc`). La mesure :

1. le PETIT axe de la section de la phalange distale (la direction ongle <-> pulpe ; le grand axe est la largeur) ;
2. son signe : la pulpe est le bout du petit axe tourné vers les doigts (+v) et vers la paume (+w) ; l'estimation n'est
   retenue que si les deux composantes sont de même signe (sinon le signe ne se lit pas : erreur) ;
3. ramenée dans le repère du MÉTACARPIEN : la normale de la pulpe est perpendiculaire à l'axe distal du pouce ; elle est
   transportée sur le métacarpien par la rotation minimale axe distal -> t (la direction CMC -> MCP mesurée au § 10.8),
   puis lue comme un AZIMUT autour de t, compté depuis e1 (la normale à la paume ramenée perpendiculaire à t), dans le
   sens de la pronation (rotation directe autour de t) ;
4. la même lecture pour la pulpe du modèle au neutre (la direction de flexion MCP / IP, `repere_pouce()["n"]`, posée
   par `passage_construction_neutre` avec une orientation axiale nulle) ;
5. l'orientation axiale estimée = azimut de la pulpe du maillage − azimut de la pulpe du modèle, en moyenne sur les
   fenêtres de la section ; incertitude : la dispersion entre fenêtres et l'écart entre deux lectures (transport par
   l'axe distal / projection directe sur t), en valeur absolue maximale.

    python -m fr3d.checks.orientation_axiale_cmc
"""
from __future__ import annotations

import json
import math
from dataclasses import replace
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import neutre_cmc
from fr3d.mesh.maillage import add, cross, dot, norm, rotation, appliquer, scale, sub, unit

RACINE = Path(__file__).resolve().parents[2]
ARTEFACT_PULPE = "fr3d/articulations/pulpe_pouce_silhouette.json"


def _repere_monde(racine: Path):
    from fr3d.checks import enveloppes as ce
    art = json.loads((Path(racine) / neutre_cmc.ARTEFACT_RECALAGE).read_text(encoding="utf-8"))
    T_ref = ce.Cinematique(ce.ddl_depuis_artefacts(racine)).monde("doigts.L", art["pose_de_reference"]["q"])
    r1 = art["etape1_rigide"]
    G = [list(r1["R"][i]) + [r1["t_cm"][i]] for i in range(3)] + [[0.0, 0.0, 0.0, 1.0]]
    return neutre_cmc._mul(G, T_ref)


def _transport(x, a, b):
    """Rotation minimale qui amène la direction a sur b, appliquée à x."""
    k = cross(a, b)
    s = norm(k)
    if s < 1e-12:
        return x
    ang = math.degrees(math.atan2(s, dot(a, b)))
    return appliquer(rotation(unit(k), ang), x)


def estimer(racine: Path = RACINE, p: B5.Parametres = B5.PARAMS) -> dict:
    M = _repere_monde(racine)
    rep = B5.repere()
    ax = {k: unit(neutre_cmc._appliquer(M, rep[k], 0.0)) for k in ("u", "v", "w")}
    mes = neutre_cmc.mesurer(racine, p)
    t = unit(sub(mes["mcp_silhouette_monde"], mes["cmc_monde"]))
    e1 = unit(sub(ax["w"], scale(t, dot(ax["w"], t))))
    e2 = cross(t, e1)

    def azimut(x):
        return math.degrees(math.atan2(dot(x, e2), dot(x, e1)))

    pu = json.loads((Path(racine) / ARTEFACT_PULPE).read_text(encoding="utf-8"))
    d = unit(tuple(pu["pouce"]["axe_distal"]["direction"]))
    lectures = []
    for s in pu["sections"]:
        q = unit(tuple(s["petit_axe"]))
        qv, qw = dot(q, ax["v"]), dot(q, ax["w"])
        if qv * qw <= 0:
            raise ValueError(f"signe de la pulpe illisible (composantes v {qv:.3f}, w {qw:.3f}), fenêtre {s['fenetre_cm']}")
        if qv < 0:
            q = scale(q, -1.0)
        q_perp_d = unit(sub(q, scale(d, dot(q, d))))
        lectures.append({"fenetre_cm": s["fenetre_cm"], "pulpe_uvw": [round(dot(q, ax[k]), 4) for k in ("u", "v", "w")],
                         "aplatissement": round(s["demi_axes_cm"][0] / s["demi_axes_cm"][1], 3),
                         "azimut_transport_deg": azimut(_transport(q_perp_d, d, t)),
                         "azimut_projection_deg": azimut(unit(sub(q, scale(t, dot(q, t)))))})
    # la pulpe du modèle au neutre, orientation axiale nulle (repère squelette -> monde par M)
    p0 = replace(p, pouce_orientation_axiale_deg=0.0)
    T = B5.passage_construction_neutre(p0)
    n_mod = unit(neutre_cmc._appliquer(M, T.vecteur(B5.repere_pouce(p0)["n"]), 0.0))
    t_mod = unit(neutre_cmc._appliquer(M, T.vecteur(B5.repere_pouce(p0)["t"]), 0.0))
    az_mod = azimut(unit(sub(n_mod, scale(t, dot(n_mod, t)))))
    az = [x["azimut_transport_deg"] for x in lectures]
    az_p = [x["azimut_projection_deg"] for x in lectures]
    moy = sum(az) / len(az)
    estimation = moy - az_mod
    ecarts = [abs(a - moy) for a in az] + [abs(a - moy) for a in az_p]
    return {"orientation_axiale_deg": estimation, "incertitude_lecture_deg": max(ecarts),
            "azimut_pulpe_maillage_deg": moy, "azimut_pulpe_modele_deg": az_mod,
            "angle_axe_distal_metacarpien_deg": math.degrees(math.acos(max(-1.0, min(1.0, dot(d, t))))),
            "angle_metacarpien_modele_maillage_deg": math.degrees(math.acos(max(-1.0, min(1.0, dot(t_mod, t))))),
            "lectures": lectures,
            "reperes_azimut_deg": {"u": azimut(ax["u"]), "v": azimut(ax["v"]), "w (e1)": 0.0}}


def main():
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(estimer(), ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    main()
