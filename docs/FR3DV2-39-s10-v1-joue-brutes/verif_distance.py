"""FR3DV2-39 V1: check of Recess.d3 (distance to the thinned cheek) against brute force on a dense point cloud of the
thinned cheek surface, and against the analytic tube when T = 0.

    python docs/FR3DV2-39-s10-v1-joue-brutes/verif_distance.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))

import numpy as np  # noqa: E402

import v1_joue as v  # noqa: E402

ARC = (-319.102, -41.644)          # full-depth arc of v1_joue_T031.json


def surface_cloud(rec, step=0.004, astep=0.1):
    """Outer surface of the thinned cheek near its rim: lateral face (s = j1 - depth) for rho in [1.0, 1.8], and outer
    cylinder rho = 1.8 for s in [1.6, j1 - depth], plus the inner part of the face for rho < RHO_A."""
    g = rec.g
    kxe = np.cross(g.k, g.e1h)
    pts = []
    rr = np.arange(1.0, 1.8 + 1e-9, step)
    for a in np.arange(-180.0, 180.0, astep):
        t = math.radians(a)
        d = math.cos(t) * g.e1h + math.sin(t) * kxe
        dep = rec.depth(rr, np.full(len(rr), a))
        pts.append(g.O + (g.j1 - dep)[:, None] * g.k + rr[:, None] * d)
        top = g.j1 - float(rec.depth(np.array([1.8]), np.array([a]))[0])
        ss = np.arange(1.6, top + 1e-9, step)
        pts.append(g.O + ss[:, None] * g.k + 1.8 * d)
    return np.concatenate(pts)


def main():
    rng = np.random.default_rng(39)
    g = v.GeoV1(v.RACINE)
    out = {}
    # T = 0: identical to the analytic tube
    g.rec = v.Recess(g, 0.0, ARC)
    Y = g.O + rng.normal(size=(4000, 3)) * 1.5
    d0 = g._seg_dist(Y, g.O, g.k, g.j0, g.j1, g.p.rayon_axe, g.p.rayon_tenon)
    m = d0 > 0
    out["T0_ecart_max_cm"] = float(np.abs(g.rec.d3(Y)[m] - d0[m]).max())
    # T = 0.31 vs brute force, points 0.2 - 0.6 cm from the rim, all around (plateau, ramps, outside)
    g.rec = v.Recess(g, 0.31, ARC)
    C = surface_cloud(g.rec)
    kxe = np.cross(g.k, g.e1h)
    a = rng.uniform(-180, 180, 1500)
    s = rng.uniform(1.6, 2.6, 1500)
    rho = rng.uniform(1.6, 2.4, 1500)
    t = np.radians(a)
    Y = g.O + s[:, None] * g.k + rho[:, None] * (np.cos(t)[:, None] * g.e1h + np.sin(t)[:, None] * kxe)
    d = g.rec.d3(Y)
    keep = (d > 0.05) & (d < 0.7)
    Y, d = Y[keep], d[keep]
    bf = np.empty(len(Y))
    for i in range(len(Y)):
        bf[i] = np.sqrt(((C - Y[i]) ** 2).sum(1).min())
    diff = d - bf
    s_, rho_, a_ = g.rec.hinge3(Y)
    for i in np.argsort(diff)[-5:]:
        print("pire", round(float(diff[i]), 5), "s", round(float(s_[i]), 3), "rho", round(float(rho_[i]), 3),
              "alpha", round(float(a_[i]), 2), "c_ang", round(float(g.rec.c_ang(a_[i])), 3), "d", round(float(d[i]), 4))
    out.update({"points": int(len(Y)), "nuage_points": int(len(C)),
                "ecart_d3_moins_force_brute_min_cm": round(float(diff.min()), 5),
                "ecart_d3_moins_force_brute_max_cm": round(float(diff.max()), 5),
                "note": "nuage au pas 0,004 cm / 0,1 deg : la force brute surestime de <= ~0,003 cm"})
    print(out)
    (ICI / "verif_distance.json").write_text(json.dumps(out, indent=1), "utf-8")


if __name__ == "__main__":
    main()
