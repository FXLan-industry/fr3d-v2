"""FR3DV2-27 § 29.5 : les garde-fous d'un jeu de butées de la CMC 1 posé EN MÉMOIRE (`B5.PARAMS` remplacé dans chaque
processus ; abduction 43° inchangée) : pose 1 (+ pénétrations), pose 2, recouvrement pouce / auriculaire (réglage MC5
retenu 14,67 / 27,30 / 4,12), poing. Rien n'est écrit dans B5.

    python fr3d/checks/pose1_s29_garde.py <sortie.json> <racine du dépôt> <flexion> <extension> <adduction>"""
import json
import os
import sys
import time
from dataclasses import replace
from multiprocessing import Pool

if __name__ == "__main__":
    os.environ["RACINE_FR3D"] = sys.argv[2]
    os.environ["BUTEES_CMC"] = ",".join(sys.argv[3:6])
if os.environ.get("RACINE_FR3D"):
    os.chdir(os.environ["RACINE_FR3D"])
    sys.path.insert(0, os.getcwd())


def _patch():
    from fr3d.articulations import b5_main as B5
    F, E, A = (float(x) for x in os.environ["BUTEES_CMC"].split(","))
    p = replace(B5.PARAMS, butees_cmc=(("flexion", F), ("extension", E), ("abduction", 43.0), ("adduction", A)))
    B5.PARAMS = p
    return p


def t(nom):
    p = _patch()
    from fr3d.checks import mesure_construction_s27 as M
    from fr3d.checks import mesure_kapandji10_suite as S
    from fr3d.checks import pose2_pouce_annulaire as P2
    if nom == "pose1":
        m = S.Main(cible="majeur_annulaire")
        r = m.meilleure()
        d0 = [min(max(x, m.dom[c][0]), m.dom[c][1]) for x, c in zip((58.6, -48.9, 40.5, 109.0), S.CLES)]
        r2 = m.raffiner(m.raffiner(d0, [4.0] * 4, it=10)[:4], [1.0] * 4, it=10)
        r = min((r, r2), key=lambda z: z[4])
        r = m.raffiner(r[:4], [0.25] * 4, it=10)
        return nom, {**S._arr(r), "dom": m.dom, "pulpe_uvw": m.mesures(r[:4])["pulpe_uvw"],
                     "penetrations": m.penetrations_tout(r[:4])}
    if nom == "pose2":
        return nom, P2.mesurer(p)
    if nom == "recouvrement":
        return nom, M.t_arche((14.67, 27.3, 4.12))[1]
    if nom == "poing":
        return nom, M.t_poing(None)[1]


if __name__ == "__main__":
    t0 = time.time()
    out = {"butees_cmc": os.environ["BUTEES_CMC"]}
    with Pool(4, maxtasksperchild=1) as pool:
        for k, r in pool.imap_unordered(t, ["pose1", "pose2", "recouvrement", "poing"]):
            out[k] = r
            print(k, round(time.time() - t0, 1), flush=True)
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, sort_keys=True, default=str)
    print("ecrit", round(time.time() - t0, 1))
