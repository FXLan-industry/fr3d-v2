"""FR3DV2-39 V1: independent check of the worst mouth ray at T = 0.31 (phi 223.875, lambda 0.90): brute-force distance
of the corridor bottom (and 0.005 / 0.01 cm below it) to a dense cloud of the thinned cheek surface, min over every
flexion -1 -> 145 deg (1 deg).

    python docs/FR3DV2-39-s10-v1-joue-brutes/verif_pire_rayon.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))

import numpy as np  # noqa: E402

import v1_joue as v  # noqa: E402  (puts the PR #53 scripts on the path)
import a2_b  # noqa: E402
from verif_distance import surface_cloud  # noqa: E402

ARC = (-319.102, -41.644)          # full-depth arc of v1_joue_T031.json


def main():
    g = v.GeoV1(v.RACINE)
    g.rec = v.Recess(g, 0.31, ARC)
    C = surface_cloud(g.rec, step=0.003, astep=0.05)
    out = {"nuage_points": int(len(C)), "rayon_phi": 223.875, "lambda": 0.9, "points": []}
    for r in (2.705, 2.70, 2.695):
        X = g.ray_points(np.array([0.9]), np.array([223.875]), np.array([r]))
        best_bf, best_d3, th_bf = np.inf, np.inf, None
        for th in a2_b.THETAS1:
            Y = g.fa_to_arm(X, th)
            dbf = float(np.sqrt(((C - Y[0]) ** 2).sum(1).min()))
            if dbf < best_bf:
                best_bf, th_bf = dbf, float(th)
            best_d3 = min(best_d3, float(g.rec.d3(Y)[0]))
        out["points"].append({"r": r, "distance_force_brute_cm": round(best_bf, 4), "a_la_flexion_deg": th_bf,
                              "distance_d3_cm": round(best_d3, 4), "au_moins_0_35": best_bf >= 0.35})
        print(out["points"][-1])
    (ICI / "verif_pire_rayon.json").write_text(json.dumps(out, indent=1), "utf-8")


if __name__ == "__main__":
    main()
