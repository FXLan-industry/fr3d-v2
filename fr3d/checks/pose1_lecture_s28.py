"""FR3DV2-27 § 28.5 : la pose 1 (pouce couché, pulpe au niveau des têtes du majeur et de l'annulaire), EN LECTURE SEULE.
Rien n'est modifié dans B5 : les butées relâchées et les partages de la flexion-extension de la CMC ne vivent que dans
le domaine de recherche de ce processus (`Main.dom`) — la cinématique (axes de Crisco, rigide_pouce) ne lit pas les
butées.

- `base` : la meilleure pose dans les butées (`mesure_kapandji10_suite.Main`, cible `majeur_annulaire`), butées
  atteintes, angle de P1 au plan palmaire, pénétrations (toutes les paires, en cm).
- `relache` : chaque butée atteinte relâchée SEULE (+5, +10, +20, +40°, du côté où elle est atteinte) : distance,
  angles, P1, et les pénétrations à cette pose — ce qui bloque en premier : une butée (distance qui baisse quand on la
  relâche, sans pénétration) ou un volume (pénétration qui apparaît).
- `sans_butees` : les quatre relâchées de 60° : le minimum sans butée et ses pénétrations.
- `partage` : la même mesure avec l'arc de flexion-extension de la CMC (53°, Cooney) partagé autrement que 26,5 / 26,5
  (flexion F, extension 53 − F), le reste inchangé.

    python -m fr3d.checks.pose1_lecture_s28 <sortie.json> [--processus N]
"""
from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

from fr3d.checks import mesure_kapandji10_suite as S

CLES = S.CLES
ARC_FE_DEG = 53.0
PARTAGES_FLEXION_DEG = (16.5, 21.5, 26.5, 30.0, 35.0, 40.0, 45.0, 53.0)
RELACHES_DEG = (5.0, 10.0, 20.0, 40.0)


def _res(m, r):
    return {**S._arr(r), "pulpe_uvw": m.mesures(r[:4])["pulpe_uvw"], "cible_uvw": [round(x, 3) for x in m.cible_uvw],
            "penetrations": m.penetrations_tout(r[:4])}


def _atteintes(m, r):
    out = {}
    for i, c in enumerate(CLES):
        lo, hi = m.butees[c]
        if abs(r[i] - hi) < 1e-6:
            out[c] = "max"
        elif abs(r[i] - lo) < 1e-6:
            out[c] = "min"
    return out


def t_base(_):
    m = S.Main(cible="majeur_annulaire")
    r = m.meilleure()
    return ("base",), {**_res(m, r), "butees_atteintes": _atteintes(m, r), "butees": m.butees}


def t_relache(arg):
    c, cote, x = arg
    m = S.Main(cible="majeur_annulaire")
    r0 = m.meilleure()
    lo, hi = m.butees[c]
    m.dom[c] = (lo, hi + x) if cote == "max" else (lo - x, hi)
    r = m.raffiner(r0[:4], [2.0] * 4, it=10)
    r = m.raffiner(r[:4], [0.5] * 4, it=10)
    return ("relache", c, cote, x), {**_res(m, r), "butees_atteintes": _atteintes(m, r)}


def t_sans(_):
    m = S.Main(cible="majeur_annulaire")
    r0 = m.meilleure()
    for c in CLES:
        m.dom[c] = (m.butees[c][0] - 60.0, m.butees[c][1] + 60.0)
    r = m.raffiner(r0[:4], [4.0] * 4, it=15)
    r = m.raffiner(r[:4], [1.0] * 4, it=15)
    r = m.raffiner(r[:4], [0.25] * 4, it=15)
    return ("sans_butees",), _res(m, r)


def meilleure_bornee(m, n_grille: int = 6) -> list:
    """`Main.meilleure` évalue ses trois départs fixes (flexion de CMC 26,5°) SANS les ramener dans le domaine : avec un
    partage où la flexion maximale est < 26,5°, le résultat sortirait du domaine. Ici : grille dans le domaine, départs
    ramenés dans le domaine, puis la même recherche par motifs."""
    import itertools
    import numpy as np
    grille = itertools.product(*[np.linspace(*m.dom[c], n_grille) for c in CLES])
    res = sorted((m.f(a) for a in grille), key=lambda r: r[4])[:3]
    fixes = [[26.5, 25.0, 60.5, 71.75], [26.5, 25.0, 15.0, 55.0], [26.5, -17.0, 60.5, 80.5]]
    departs = [r[:4] for r in res] + [[min(max(x, m.dom[c][0]), m.dom[c][1]) for x, c in zip(d, CLES)] for d in fixes]
    pas = [(m.dom[c][1] - m.dom[c][0]) / (n_grille - 1) / 2 for c in CLES]
    return min((m.raffiner(d, pas, it=7) for d in departs), key=lambda r: r[4])


def t_partage(arg):
    f = arg
    m = S.Main(cible="majeur_annulaire")
    m.dom["cmc_flexion"] = (-(ARC_FE_DEG - f), f)
    m.butees["cmc_flexion"] = m.dom["cmc_flexion"]
    r = meilleure_bornee(m)
    if any(not m.dom[c][0] - 1e-9 <= x <= m.dom[c][1] + 1e-9 for x, c in zip(r[:4], CLES)):
        raise ValueError(f"partage {f} : pose hors du domaine {r[:4]}")
    return ("partage", f), {**_res(m, r), "butees_atteintes": _atteintes(m, r),
                            "flexion_extension_deg": [f, ARC_FE_DEG - f]}


def lancer(a):
    return {"base": t_base, "relache": t_relache, "sans": t_sans, "partage": t_partage}[a[0]](a[1])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sortie = Path(sys.argv[1])
    n = int(sys.argv[sys.argv.index("--processus") + 1]) if "--processus" in sys.argv else 4
    t0 = time.time()
    base = t_base(None)[1]
    taches = [("relache", (c, cote, x)) for c, cote in base["butees_atteintes"].items() for x in RELACHES_DEG]
    taches += [("sans", None)] + [("partage", f) for f in PARTAGES_FLEXION_DEG]
    out = {"base": base, "resultats": {}}
    with Pool(n) as pool:
        for k, r in pool.imap_unordered(lancer, taches):
            out["resultats"]["|".join(str(x) for x in k)] = r
            print(k, r["distance_cm"], round(time.time() - t0, 1), flush=True)
    out["duree_s"] = round(time.time() - t0, 1)
    sortie.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print("écrit", sortie, out["duree_s"])


if __name__ == "__main__":
    main()
