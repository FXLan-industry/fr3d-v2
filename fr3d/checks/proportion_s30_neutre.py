"""FR3DV2-27 § 30.4 (lecture seule, EN MÉMOIRE) : la géométrie du § 30 avec le NEUTRE DE LA CMC 1 REMESURÉ (la mesure
`neutre_cmc` dépend de C et de la longueur de MC1 : 31,70 / 22,34° dans la géométrie de la mesure, contre 37,6 / 23,8
dans B5 ; orientation axiale `orientation_axiale_cmc` 18,85° contre 19,1). Rien n'est écrit dans B5 : les champs de
`B5.PARAMS` sont changés en place dans chaque processus de calcul.

Pour la variante : pose 1, pose 2, recouvrement pouce / auriculaire (indicateur, MC5 14,67 / 27,30 / 4,12) et poing
(les fonctions de `mesure_construction_s27`), plus la pose figée du § 30.3 (CMC 26,5 / 43, MCP 50,42, IP 20,12).

    python -m fr3d.checks.proportion_s30_neutre <sortie.json>
"""
import json
import sys
import time
from multiprocessing import Pool

NEUTRE = {"pouce_neutre_radial_deg": 31.7, "pouce_neutre_palmaire_deg": 22.3, "pouce_orientation_axiale_deg": 18.9}


def lancer(arg):
    from fr3d.articulations import b5_main as B5
    for k, v in NEUTRE.items():
        object.__setattr__(B5.PARAMS, k, v)
    if arg[0] == "figee":
        from fr3d.checks import proportion_s30_pose_candidate as PC
        return arg, PC.mesurer([26.5, 43.0, 50.42, 20.12])
    from fr3d.checks import mesure_construction_s27 as M
    return M.lancer(arg)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    out = {"neutre": NEUTRE, "resultats": {}}
    taches = [("pose1",), ("pose2",), ("arche", (14.67, 27.3, 4.12)), ("poing",), ("figee",)]
    with Pool(5, maxtasksperchild=1) as pool:
        for k, r in pool.imap_unordered(lancer, taches):
            out["resultats"]["|".join(str(x) for x in k)] = r
            print(k, round(time.time() - t0, 1), flush=True)
    out["duree_s"] = round(time.time() - t0, 1)
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, sort_keys=True, default=str)
    print("écrit", sys.argv[1], out["duree_s"])
