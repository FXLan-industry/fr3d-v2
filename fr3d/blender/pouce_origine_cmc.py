"""FR3DV2-29 passe 3, point 3 — l'origine de la mesure du pouce : la corde de peau du pouce lue depuis le centre du
poignet (`W_c`, la mesure du § 9.4 qui a donné Δ = −2,9525 cm) et depuis la BASE DE LA CMC. Mesure seulement : rien ne
bouge sur le pouce.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/pouce_origine_cmc.py -- \
        --bundle <…>/human_base_meshes_bundle.blend --sortie <json>

1. Même procédure que `longueur_main_exacte.py` (côté gauche) : axe de l'avant-bras de la peau, `W_c`, branches de
   `lignes_mediane` depuis `W_c`, nommage. Contrôle : la corde du pouce depuis `W_c` redonne 12,6797 cm.
2. La silhouette n'a pas de squelette : sa CMC n'est pas lisible sur la peau. Le seul centre de CMC porté dans le repère
   de la silhouette par le dépôt est celui du neutre de la CMC (`fr3d.checks.neutre_cmc`) : la CMC de B5
   (`Parametres.cmc`, en cm absolus, inchangée par P1) posée par le repère rigide du poignet d'un recalage (Kabsch sur
   W + 4 MCP). Deux recalages existent : `recalage_main_b5.json` (celui du neutre) et `recalage_main_b5_arc_27_18.json`
   (le modèle courant) ; les deux sont lus, leur écart est l'incertitude de ce point.
3. Corde depuis la CMC : `max |v − C_s|` sur les sommets de la branche du pouce (le maximum d'une distance sur un
   maillage triangulé est en un sommet) ; comparée à la portée de B5 depuis la CMC, `mc + p1 + p2` (pièces montées).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import numpy as np  # noqa: E402

from fr3d.blender import longueur_main_exacte as LME  # noqa: E402
from fr3d.blender import recalage_main as RM  # noqa: E402

DEBUT = time.time()
RECALAGES = ("fr3d/articulations/recalage_main_b5.json", "fr3d/articulations/recalage_main_b5_arc_27_18.json")


def r4(x):
    return round(float(x), 4)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--bundle", required=True)
    p.add_argument("--sortie", required=True)
    return p.parse_args(argv)


def cmc_silhouette():
    from fr3d.checks import neutre_cmc as N
    out = {}
    for f in RECALAGES:
        N.ARTEFACT_RECALAGE = f
        m = N.mesurer()
        out[f] = {"C_s": [r4(x) for x in m["cmc_monde"]], "distance_a_l_axe_proximal_du_pouce_cm":
                  r4(m["distance_cmc_axe_cm"]), "neutre_lu_deg": [r4(m["radial_deg"]), r4(m["palmaire_deg"])]}
    return out


def main():
    from fr3d.blender import exploration_dummy13 as ex
    from fr3d.checks import longueurs_phalanges as LP
    a = arguments()
    sc = ex.scene_vide()
    s_obj, _, _ = ex.silhouette(sc, Path(a.bundle), 2)
    me = s_obj.data
    me.calc_loop_triangles()
    tri = [tuple(t.vertices) for t in me.loop_triangles]
    co = np.array([tuple(v.co) for v in me.vertices])
    ms = json.loads((RACINE / "fr3d/exploration/mesures_silhouette.json").read_text(encoding="utf-8"))
    lp = json.loads((RACINE / "fr3d/articulations/longueurs_phalanges.json").read_text(encoding="utf-8"))
    ds = ms["details_silhouette"]
    W0 = np.array(ds["poignet_apose_xyz"], float)
    a0 = (W0 - np.array(ds["coude_apose_xyz"], float))
    a0 /= np.linalg.norm(a0)
    br = LME.Bras(co, tri, W0)
    ax, O0 = LME.axe_avant_bras(br, W0, a0)
    W_c = LME.poignet(br, O0, ax)["W_c"]
    branches, _ = RM.lignes_mediane(co, tri, W_c, ax)
    noms, accord = LME.nommer(branches, {f: lp["peau"]["G"]["doigts"][f]["bout_s"] for f in LME.DOIGTS5})
    sv = noms["pouce"]["sommets"]
    dW = np.linalg.norm(co[sv] - W_c, axis=1)
    from fr3d.articulations import b5_main as B5
    L = LP.longueurs("L", None, B5.PARAMS)
    pouce = {k: float(L["pouce"][k]) for k in LP.PIECES_DOIGT["pouce"]}
    portee_cmc = sum(pouce.values())
    portee_W = float(LP.portee(L)["pouce"])
    out = {"script": "fr3d/blender/pouce_origine_cmc.py", "cote": "G (la CMC n'est portée dans la silhouette que du côté "
           "gauche : les recalages sont faits sur doigts.L)", "nommage_concordant": accord,
           "W_c": [r4(x) for x in W_c], "sommets_branche_pouce": int(len(sv)),
           "B5": {"pieces_cm": {k: r4(v) for k, v in pouce.items()}, "W_vers_CMC_cm": r4(L["pouce"]["rayon_paume"]),
                  "portee_depuis_W_cm": r4(portee_W), "portee_depuis_CMC_cm": r4(portee_cmc)},
           "depuis_le_poignet": {"origine": "W_c (centre du poignet de la peau, § 9.2)", "corde_cm": r4(dW.max()),
                                 "sommet": int(sv[int(np.argmax(dW))]), "delta_cm": r4(dW.max() - portee_W)},
           "depuis_la_cmc": {}}
    variantes = cmc_silhouette()
    # sensibilité : les recalages posent W sur le poignet de la source W_s (Kabsch, résidu de W 0,05 cm) ; la mesure
    # du § 9.2 part de W_c, à 0,58 cm de W_s. Variante : la même CMC translatée de W_c − W_s (main recalée sur W_c).
    W_s = np.array(json.loads((RACINE / RECALAGES[0]).read_text(encoding="utf-8"))["etape1_rigide"]["W_s"], float)
    base = variantes[RECALAGES[0]]
    variantes["translatee_de_W_c_moins_W_s"] = {**base, "C_s": [r4(x) for x in np.array(base["C_s"]) + W_c - W_s],
                                                "translation_cm": [r4(x) for x in W_c - W_s]}
    for f, e in variantes.items():
        C = np.array(e["C_s"])
        d = np.linalg.norm(co[sv] - C, axis=1)
        i = int(np.argmax(d))
        out["depuis_la_cmc"][f] = {**e, "corde_cm": r4(d[i]), "sommet": int(sv[i]), "T": co[sv[i]].round(4).tolist(),
                                   "delta_cm": r4(d[i] - portee_cmc), "distance_W_c_C_s_cm": r4(np.linalg.norm(C - W_c))}
    out["duree_s"] = round(time.time() - DEBUT, 1)
    Path(a.sortie).write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    main()
