"""Aggregate mesure_eventail.py output: per wrist, per subject (mean of R and L), and across subjects
(mean, SD, min, max of the SUBJECT means). Writes a markdown table and a JSON summary.
Usage: python -I agrege.py <in_json> <out_json> <out_md>
"""
import sys, json, math, statistics as st

res = json.load(open(sys.argv[1]))
H = res["hands"]
Q = [
    ("fan MC2 (deg, + radial)", lambda h: h["fan_deg_radial_positive"]["mc2"]),
    ("fan MC4 (deg)", lambda h: h["fan_deg_radial_positive"]["mc4"]),
    ("fan MC5 (deg)", lambda h: h["fan_deg_radial_positive"]["mc5"]),
    ("spread MC2-MC5 (deg)", lambda h: h["fan_deg_radial_positive"]["mc2"] - h["fan_deg_radial_positive"]["mc5"]),
    ("conv - capitate, distal (mm)", lambda h: h["convergence_minus_capitate_mm"]["dx_distal"]),
    ("conv - capitate, radial (mm)", lambda h: h["convergence_minus_capitate_mm"]["dy_radial"]),
    ("conv - capitate, dist (mm)", lambda h: h["convergence_minus_capitate_mm"]["dist_in_plane"]),
    ("conv residual max (mm)", lambda h: max(h["convergence_residuals_mm"].values())),
    ("MC1/MC2 3-D angle (deg)", lambda h: h["mc1_vs_mc2"]["angle_3d_deg"]),
    ("MC1/MC2 radial abd. in palm plane (deg)", lambda h: h["mc1_vs_mc2"]["radial_abduction_in_palm_plane_deg"]),
    ("MC1 palmar elevation (deg)", lambda h: h["mc1_vs_mc2"]["mc1_elevation_palmar_deg"]),
    ("MC2 palmar elevation (deg)", lambda h: h["mc1_vs_mc2"]["mc2_elevation_palmar_deg"]),
    ("MC3 imaged length (mm)", lambda h: h["bones"]["mc3"]["imaged_length_mm"]),
    ("MC5 imaged length (mm)", lambda h: h["bones"]["mc5"]["imaged_length_mm"]),
    ("MC2-MC5 base spacing, radial (mm)", lambda h: h["bones"]["mc2"]["base_centroid_hand_mm"][1] - h["bones"]["mc5"]["base_centroid_hand_mm"][1]),
]

subjects = sorted({k.split("_")[0] for k in H})
out = {"per_wrist": {}, "per_subject": {}, "across_subjects": {}}
md = []
for est in ("A", "B"):
    md.append(f"\n### Estimator {est}\n")
    md.append("| quantity | " + " | ".join(f"{s} R | {s} L | {s} mean" for s in subjects)
              + " | **mean** | **SD between subjects** | min | max |")
    md.append("|---" * (2 + 3 * len(subjects) + 3) + "|")
    for name, f in Q:
        row, means = [], []
        for s in subjects:
            r, l = f(H[f"{s}_R_{est}"]), f(H[f"{s}_L_{est}"])
            m = (r + l) / 2; means.append(m)
            out["per_wrist"].setdefault(est, {}).setdefault(name, {}).update({f"{s}_R": r, f"{s}_L": l})
            out["per_subject"].setdefault(est, {}).setdefault(name, {})[s] = m
            row += [f"{r:.1f}", f"{l:.1f}", f"{m:.1f}"]
        mu, sd = st.mean(means), (st.stdev(means) if len(means) > 1 else float("nan"))
        out["across_subjects"].setdefault(est, {})[name] = {"mean": mu, "sd": sd, "min": min(means), "max": max(means), "n": len(means)}
        md.append(f"| {name} | " + " | ".join(row) + f" | **{mu:.1f}** | **{sd:.1f}** | {min(means):.1f} | {max(means):.1f} |")
json.dump(out, open(sys.argv[2], "w"), indent=1)
open(sys.argv[3], "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md))
