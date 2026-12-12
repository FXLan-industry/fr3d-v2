"""FR3DV2-27 § 31.4 (lecture seule) : borne de P1 au contact de la pose 2 — balayage 13⁴ des angles du pouce dans les
butées : P1 maximal parmi les poses à ≤ 0,05 cm, ≤ 0,10, ≤ 0,20 cm, et P1 maximal sans condition (ce que la CMC
permet). Vérifie que la recherche visée (`Pose2.visee_p1`) ne s'arrête pas dans un minimum local.

    python -m fr3d.checks.pose2_p1_borne_s31 <sortie.json>
"""
import itertools
import json
import sys

import numpy as np

from fr3d.checks import pose2_pouce_annulaire as P2

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    m = P2.Pose2()
    best = {0.05: None, 0.10: None, 0.20: None, 99.0: None}
    for a in itertools.product(*[np.linspace(*m.dom[c], 13) for c in P2.CLES]):
        r = m.f(a)
        for s in best:
            if r[4] <= s and (best[s] is None or r[5] > best[s][5]):
                best[s] = r
    out = {f"distance_max_{s}": {"angles": [round(x, 2) for x in r[:4]], "distance_cm": round(r[4], 4),
                                 "angle_p1_deg": round(r[5], 2)} if r else None for s, r in best.items()}
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False))
