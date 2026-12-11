"""FR3DV2-27 § 27.1 : ce que déplace la butée d'abduction de CMC du pouce. Balayage du domaine du pouce (B5 seul, sans
arche ni éventail) : CMC flexion {−26,5 ; 0 ; 26,5} × abduction {−17 ; 0 ; 25 ; 34 ; 43} × MCP {0 ; max} × IP {0 ; max} ;
pour chaque pose, toutes les paires pénétrantes qui touchent un os du pouce (`mesure_kapandji10.Modele.penetrations`,
sans tolérance manchon / plaque), profondeur en cm. Les poses à abduction > butée de `B5.PARAMS` sont marquées
« hors butée » (elles n'existent qu'à 43°).

    python -m fr3d.checks.balayage_abduction_cmc [sortie.json]
"""
from __future__ import annotations

import itertools
import json
import sys
from multiprocessing import Pool

from fr3d.articulations import b5_main as B5
from fr3d.checks import mesure_kapandji10 as MK

PHI = (-26.5, 0.0, 26.5)
ALPHA = (-17.0, 0.0, 25.0, 34.0, 43.0)


def _une(a):
    m = MK.Modele("commite")
    return list(a), m.penetrations(a)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = B5.PARAMS
    mcp, ip = dict(p.butee_pouce)["pouce_mcp"], dict(p.butee_pouce)["pouce_ip"]
    poses = list(itertools.product(PHI, ALPHA, (0.0, mcp), (0.0, ip)))
    with Pool(8) as pool:
        res = pool.map(_une, poses)
    out = {"butee_abduction_deg": p.butee_cmc("abduction"), "poses": []}
    pire = {}
    for a, pen in res:
        dans = a[1] <= p.butee_cmc("abduction") + 1e-9
        out["poses"].append({"angles": a, "dans_les_butees": dans, "penetrations": pen})
        if dans:
            for x in pen:
                pire[x["paire"]] = max(pire.get(x["paire"], 0.0), x["penetration_cm"])
    out["max_par_paire_dans_les_butees_cm"] = dict(sorted(pire.items(), key=lambda kv: -kv[1]))
    txt = json.dumps(out, ensure_ascii=False, indent=1)
    if len(sys.argv) > 1:
        open(sys.argv[1], "w", encoding="utf-8").write(txt + "\n")
    print(json.dumps(out["max_par_paire_dans_les_butees_cm"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
