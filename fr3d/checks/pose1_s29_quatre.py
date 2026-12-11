"""FR3DV2-27 § 29.4 : les quatre chiffres (pose 1, pose 2, recouvrement pouce / auriculaire au réglage MC5 retenu, poing)
sur l'arbre de `<racine>` (défaut : le répertoire courant). L'abaissement de la CMC 1 se calcule sur un worktree
JETABLE (`git worktree add --detach <dossier> <sha>`) où seule la ligne `cmc: tuple = (2.6, …)` de `b5_main.Parametres`
est changée — jamais commitée.

    python fr3d/checks/pose1_s29_quatre.py <sortie.json> [<racine>]"""
import json
import os
import sys
import time
from multiprocessing import Pool

if __name__ == "__main__" and len(sys.argv) > 2:
    os.environ["RACINE_FR3D"] = sys.argv[2]
if os.environ.get("RACINE_FR3D"):
    os.chdir(os.environ["RACINE_FR3D"])
sys.path.insert(0, os.getcwd())


def lancer(arg):
    from fr3d.checks import mesure_construction_s27 as M
    return M.lancer(arg)


if __name__ == "__main__":
    from fr3d.articulations import b5_main as B5
    t0 = time.time()
    taches = [("pose1",), ("pose2",), ("arche", (14.67, 27.3, 4.12)), ("poing",)]
    out = {"cmc": list(B5.PARAMS.cmc), "butees_cmc": dict(B5.PARAMS.butees_cmc), "resultats": {}}
    with Pool(4, maxtasksperchild=1) as pool:
        for k, r in pool.imap_unordered(lancer, taches):
            out["resultats"]["|".join(str(x) for x in k)] = r
            print(k, round(time.time() - t0, 1), flush=True)
    out["duree_s"] = round(time.time() - t0, 1)
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, sort_keys=True, default=str)
    print("ecrit", sys.argv[1], out["duree_s"])
