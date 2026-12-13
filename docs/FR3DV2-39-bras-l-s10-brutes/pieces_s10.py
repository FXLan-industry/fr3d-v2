"""FR3DV2-39 — which PIECES of the bras.L skeleton cross the sector-10 pocket band during flexion, and by how much.

    blender -b --factory-startup --python-exit-code 1 --python docs/FR3DV2-39-bras-l-s10-brutes/pieces_s10.py -- \
        --cache <out>/cache --sortie <out> --refs <refs> --bundle <.blend>

Builds the published skeleton (enveloppes.site_scene, unchanged), takes the pocket band Z of mesure_s10.py (same
definition), sweeps it over flexion -1..145 deg (0.25 deg) into the arm frame, keeps the (angle, point) pairs where the
bras.L site field is < 2 m (0.35 cm), and attributes each to the nearest bras.L piece (exact BVH distance, sign from the
site field). -> <out>/pieces_s10.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

from fr3d.blender import enveloppes as env  # noqa: E402
import mesure_s10 as ms  # noqa: E402


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    for k in ("--cache", "--sortie", "--refs", "--bundle"):
        p.add_argument(k, required=True)
    a = p.parse_args(argv)
    ctx = env.charger_cache(a.cache)
    sc = env.site_scene(a)
    arm = sc["sites"][ms.ARM]
    els = [(e.nom, BVHTree.FromPolygons(e.monde(np.eye(4)).tolist(), e.tri, epsilon=0.0)) for e in arm.els]
    fa = sc["sites"][ms.FA]
    S = env.segment(ctx, ms.FA)
    fr = ms.frame(ms.FA)
    sil = ctx["sil"]
    arm_field = ctx["sites"][ms.ARM].champ[ms.R["h_cm"]]
    thetas = ms.flex_grid()
    Ts = [ms.T_fa_to_arm(ctx["cin"], ctx["ref"]["q"], th) for th in thetas]
    out = {"pieces_bras_L": [n for n, _ in els], "pieces_avant_bras_L": [e.nom for e in fa.els], "scenarios": {}}
    for nom, depth in (("carbone", 0.44), ("impression+dr", 1.0989)):
        carve = ms.Carve(S, sil, fr, depth)
        Zp, Zm = ms.sample_Z(carve, S, sil, fr)
        per = {}
        worst_by_angle = {}
        for th, T in zip(thetas, Ts):
            Pa = env.appliquer(T, Zp)
            f = arm_field.lire(Pa)
            idx = np.nonzero(f < ms.CLEAR)[0]
            worst_by_angle[float(th)] = round(float(f.min()), 3)
            for i in idx.tolist():
                best = None
                for n, bvh in els:
                    r = bvh.find_nearest(Pa[i].tolist(), 2.0)
                    if r[0] is not None and (best is None or r[3] < best[1]):
                        best = (n, r[3])
                if best is None:
                    continue
                n = best[0]
                d = -best[1] if f[i] < 0 else best[1]
                la, ph, dep = Zm[i]
                q = per.setdefault(n, {"paires": 0, "d_min_cm": 9.0, "angles": [999.0, -999.0], "lambda": [99.0, -99.0],
                                       "phi": [999.0, -999.0], "profondeur_dans_Z": [99.0, -99.0], "pire": None})
                q["paires"] += 1
                if d < q["d_min_cm"]:
                    q["d_min_cm"] = round(d, 3)
                    q["pire"] = {"angle_deg": float(th), "lambda": la, "phi": ph, "profondeur_dans_Z_cm": round(dep, 3),
                                 "point_repere_bras": [round(float(x), 3) for x in Pa[i]]}
                q["angles"] = [min(q["angles"][0], float(th)), max(q["angles"][1], float(th))]
                q["lambda"] = [round(min(q["lambda"][0], la), 3), round(max(q["lambda"][1], la), 3)]
                q["phi"] = [round(min(q["phi"][0], ph), 3), round(max(q["phi"][1], ph), 3)]
                q["profondeur_dans_Z"] = [round(min(q["profondeur_dans_Z"][0], dep), 3),
                                          round(max(q["profondeur_dans_Z"][1], dep), 3)]
        for q in per.values():
            q["a_retirer_de_la_piece_cm"] = round(max(0.0, ms.CLEAR - q["d_min_cm"]), 3)
        hi = {k: v for k, v in worst_by_angle.items() if k >= 135.0}
        out["scenarios"][nom] = {"points_Z": int(len(Zp)), "pieces_sous_2m": per,
                                 "champ_os_bras_min_par_angle_5deg": {k: v for k, v in worst_by_angle.items()
                                                                     if abs(k / 5 - round(k / 5)) < 1e-9 or k in (-1.0, 145.0)},
                                 "min_135_145": min(hi.values()), "angles_sous_2m": sorted(k for k, v in worst_by_angle.items()
                                                                                          if v < ms.CLEAR)}
        ang = out["scenarios"][nom]["angles_sous_2m"]
        ms.journal(f"{nom}: {len(Zp)} Z points ; pieces under 2 m: "
                   + "; ".join(f"{n} d_min {v['d_min_cm']} at {v['pire']['angle_deg']} deg, angles {v['angles']}"
                               for n, v in per.items()) + f" ; angles under 2 m: {ang[:1]}..{ang[-1:]} ({len(ang)})")
    Path(a.sortie, "pieces_s10.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), "utf-8")


main()
