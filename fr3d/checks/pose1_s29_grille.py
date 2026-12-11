"""FR3DV2-27 § 29.5, EN MÉMOIRE (domaine de recherche seulement, B5 inchangée) : la pose 1 en fonction de la butée de
flexion F et d'adduction A de la CMC 1 (MCP 60,5, IP 80,5, abduction 43 inchangées). Recherche : `meilleure_bornee`
(§ 28.5) + un départ à la pose sans butée du § 28.5 ramenée dans le domaine, affinée au pas 0,25°. Mode 'arc' :
extension 26,5 gardée ; 'partage' : extension 53 − F (sans effet sur la pose 1, qui n'utilise que la flexion).

    python fr3d/checks/pose1_s29_grille.py <sortie.json> <racine> arc [etendue]"""
import json
import os
import sys
import time
from multiprocessing import Pool

if __name__ == "__main__" and len(sys.argv) > 2:
    os.environ["RACINE_FR3D"] = sys.argv[2]
    if len(sys.argv) > 4:
        os.environ["GRILLE"] = sys.argv[4]
if os.environ.get("RACINE_FR3D"):
    os.chdir(os.environ["RACINE_FR3D"])
sys.path.insert(0, os.getcwd())

FS = (26.5, 35.0, 40.0, 45.0, 50.0, 55.0, 60.0, 65.0)
AS = (17.0, 25.0, 30.0, 35.0, 40.0, 45.0, 50.0)
if os.environ.get("GRILLE") == "etendue":
    FS = (60.0, 65.0, 70.0, 75.0, 80.0, 90.0)
    AS = (30.0, 35.0, 40.0, 45.0, 50.0, 60.0)


def t(arg):
    F, A, mode = arg
    from fr3d.checks import mesure_kapandji10_suite as S
    from fr3d.checks import pose1_lecture_s28 as L
    m = S.Main(cible="majeur_annulaire")
    E = 26.5 if mode == "arc" else max(53.0 - F, 0.0)
    m.dom["cmc_flexion"] = (-E, F)
    m.dom["cmc_abduction"] = (-A, 43.0)
    m.butees = dict(m.dom)
    r = L.meilleure_bornee(m)
    # départ supplémentaire : la pose sans butée du § 28.5, ramenée dans le domaine
    d0 = [min(max(x, m.dom[c][0]), m.dom[c][1]) for x, c in zip((58.6, -48.9, 40.5, 109.0), S.CLES)]
    r2 = m.raffiner(d0, [4.0] * 4, it=10)
    r2 = m.raffiner(r2[:4], [1.0] * 4, it=10)
    if r2[4] < r[4]:
        r = r2
    r = m.raffiner(r[:4], [0.25] * 4, it=10)
    return (F, A, mode), {**S._arr(r), "butees_atteintes": L._atteintes(m, r),
                          "pulpe_uvw": m.mesures(r[:4])["pulpe_uvw"]}


if __name__ == "__main__":
    t0 = time.time()
    mode = sys.argv[3] if len(sys.argv) > 3 else "arc"
    taches = [(F, A, mode) for F in FS for A in AS]
    out = {}
    with Pool(6) as pool:
        for k, r in pool.imap_unordered(t, taches):
            out["|".join(str(x) for x in k)] = r
            print(k, r["distance_cm"], r["angle_p1_deg"], round(time.time() - t0, 1), flush=True)
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, sort_keys=True)
    print("ecrit", round(time.time() - t0, 1))
