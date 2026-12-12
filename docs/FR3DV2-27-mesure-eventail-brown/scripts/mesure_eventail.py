"""FR3DV2-27 - measure the metacarpal fan on the Brown "Wrist Bone Anatomy and Carpal Kinematics"
data sets (Moore, Crisco et al.), neutral-position surface models (.iv, CT space, mm).

IMPORTANT LIMIT (dataset README p.4-5): only the proximal 1-2 cm of the metacarpals were imaged.
Every axis below is the axis of the IMAGED PROXIMAL SEGMENT (base + proximal shaft), not of the
whole bone. Two independent axis estimators are computed so the method sensitivity is visible.

Usage: python -I mesure_eventail.py <out_json> <subject_dir> [<subject_dir> ...]
  <subject_dir> = .../x/<id>  (contains RightIV/ LeftIV/)
Left wrists are already mirrored to right-wrist geometry by the dataset (README p.4).
"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ivlib import (read_iv, sha256, pca, extent, sub, add, mul, dot, cross, norm, unit,
                   tri_area_centroid, mean)

BONES = ["mc1", "mc2", "mc3", "mc4", "mc5", "cap", "ham", "tpm", "tpd", "pis", "trq", "lun", "sca"]


def fit_line_3d(points):
    c, vals, vecs = pca(points)
    return c, vecs[0]


def axis_pca(pts, tri, toward):
    """Estimator A: first principal axis of the surface (area-weighted centroid, vertex PCA),
    oriented distally (away from the capitate centroid)."""
    c, vals, vecs = pca(pts)
    a = vecs[0]
    if dot(a, sub(c, toward)) < 0: a = mul(a, -1)
    lo, hi = extent(pts, c, a)
    return {"centre": c, "axis": a, "length_mm": hi - lo, "s_min": lo, "s_max": hi,
            "eig_ratio_2_1": vals[1] / vals[0]}


def axis_shaft(pts, a0, c0, s_min, s_max, cap_mm=2.0, n_bands=6):
    """Estimator B: line through the centroids of cross-section rings taken on the DISTAL HALF of the
    imaged segment (the shaft part, base excluded), the last cap_mm (flat cap at the CT cut) excluded.
    Iterated twice (bands re-cut perpendicular to the new axis)."""
    a, c = a0, c0
    for _ in range(2):
        s = [dot(sub(p, c), a) for p in pts]
        lo, hi = min(s), max(s)
        start = lo + 0.5 * (hi - lo); stop = hi - cap_mm
        if stop - start < 3.0:
            return None
        cents = []
        w = (stop - start) / n_bands
        for k in range(n_bands):
            b0, b1 = start + k * w, start + (k + 1) * w
            ring = [p for p, si in zip(pts, s) if b0 <= si < b1]
            if len(ring) >= 30: cents.append(mean(ring))
        if len(cents) < 3: return None
        c2, a2 = fit_line_3d(cents)
        if dot(a2, a) < 0: a2 = mul(a2, -1)
        a, c = a2, c2
    return {"centre": c, "axis": a, "span_mm": stop - start, "n_rings": len(cents)}


def proj_plane(v, n):
    return sub(v, mul(n, dot(v, n)))


def signed_angle(a, b, n):
    """angle from a to b around n, degrees."""
    return math.degrees(math.atan2(dot(cross(a, b), n), dot(a, b)))


def closest_point_lines_2d(lines):
    """Least-squares point closest to 2-D lines (point, unit dir)."""
    A = [[0.0, 0.0], [0.0, 0.0]]; B = [0.0, 0.0]
    for p, d in lines:
        P = [[1 - d[0] * d[0], -d[0] * d[1]], [-d[1] * d[0], 1 - d[1] * d[1]]]
        for i in range(2):
            for j in range(2): A[i][j] += P[i][j]
            B[i] += P[i][0] * p[0] + P[i][1] * p[1]
    det = A[0][0] * A[1][1] - A[0][1] * A[1][0]
    x = ((B[0] * A[1][1] - A[0][1] * B[1]) / det, (A[0][0] * B[1] - A[1][0] * B[0]) / det)
    res = [abs((x[0] - p[0]) * d[1] - (x[1] - p[1]) * d[0]) for p, d in lines]
    return x, res, det


def measure_hand(ivdir, tag, estimator):
    side = "R" if ivdir.rstrip("/\\").endswith("RightIV") else "L"
    meshes, hashes, cents = {}, {}, {}
    for b in BONES:
        f = os.path.join(ivdir, f"{tag}_{b}_{side}.iv")
        pts, tri = read_iv(f)
        meshes[b] = (pts, tri); hashes[os.path.basename(f)] = sha256(f)
        cents[b] = tri_area_centroid(pts, tri)[0]
    cap = cents["cap"]
    ax = {}
    for b in ["mc1", "mc2", "mc3", "mc4", "mc5"]:
        pts, tri = meshes[b]
        A = axis_pca(pts, tri, cap)
        B = axis_shaft(pts, A["axis"], A["centre"], A["s_min"], A["s_max"])
        ax[b] = {"A": A, "B": B}

    def get(b):
        e = ax[b][estimator] if ax[b][estimator] is not None else ax[b]["A"]
        return e["centre"], e["axis"]

    # hand frame: x = MC3 axis (distal); y = radial (MC5 -> MC2 base centroids, orthogonalised);
    # n = palm normal. Palm plane = plane spanned by x and y, through the MC3 segment centre.
    c3, x = get("mc3")
    t = sub(cents["mc2"], cents["mc5"])
    y = unit(sub(t, mul(x, dot(t, x))))
    z_xy = cross(x, y)
    # palmar sign checked on anatomy: pisiform lies palmar to triquetrum.
    palmar = z_xy if dot(sub(cents["pis"], cents["trq"]), z_xy) > 0 else mul(z_xy, -1)
    frame_ok = dot(sub(cents["pis"], cents["trq"]), palmar)

    def to_hand(p):
        d = sub(p, c3)
        return (dot(d, x), dot(d, y), dot(d, palmar))

    out = {"side": side, "estimator": estimator, "hashes": hashes,
           "frame_check_pis_minus_trq_palmar_mm": frame_ok}
    # 1) fan angles MC2..MC5 vs MC3 in palm plane; + = radial (toward thumb)
    fan, elev = {}, {}
    lines2d = []
    for b in ["mc2", "mc3", "mc4", "mc5"]:
        c, a = get(b)
        ap = unit(proj_plane(a, palmar))
        ang = math.degrees(math.atan2(dot(ap, y), dot(ap, x)))
        fan[b] = ang
        elev[b] = math.degrees(math.asin(max(-1, min(1, dot(a, palmar)))))
        ch = to_hand(c)
        lines2d.append(((ch[0], ch[1]), (dot(ap, x), dot(ap, y))))
    out["fan_deg_radial_positive"] = fan
    out["elevation_out_of_palm_deg_palmar_positive"] = elev
    # 2) convergence point of the four projected axes (palm plane), hand frame mm
    P, res, det = closest_point_lines_2d(lines2d)
    capH = to_hand(cap)
    out["convergence_hand_mm"] = {"x_distal": P[0], "y_radial": P[1]}
    out["convergence_residuals_mm"] = dict(zip(["mc2", "mc3", "mc4", "mc5"], res))
    out["convergence_conditioning"] = det
    out["capitate_centroid_hand_mm"] = {"x_distal": capH[0], "y_radial": capH[1], "z_palmar": capH[2]}
    out["convergence_minus_capitate_mm"] = {"dx_distal": P[0] - capH[0], "dy_radial": P[1] - capH[1],
                                            "dist_in_plane": math.hypot(P[0] - capH[0], P[1] - capH[1])}
    for lm in ["lun", "sca", "ham", "tpd"]:
        h = to_hand(cents[lm])
        out[f"{lm}_centroid_hand_mm"] = {"x_distal": h[0], "y_radial": h[1], "z_palmar": h[2]}
    # 3) MC1 vs MC2: in hand frame
    _, a1 = get("mc1"); _, a2 = get("mc2")
    out["mc1_vs_mc2"] = {
        "angle_3d_deg": math.degrees(math.acos(max(-1, min(1, dot(a1, a2))))),
        "radial_abduction_in_palm_plane_deg": signed_angle(unit(proj_plane(a2, palmar)), unit(proj_plane(a1, palmar)), palmar)
        * (1 if dot(cross(x, y), palmar) > 0 else -1),
        "mc1_elevation_palmar_deg": math.degrees(math.asin(max(-1, min(1, dot(a1, palmar))))),
        "mc2_elevation_palmar_deg": math.degrees(math.asin(max(-1, min(1, dot(a2, palmar))))),
    }
    out["mc1_axis_hand"] = {"x_distal": dot(a1, x), "y_radial": dot(a1, y), "z_palmar": dot(a1, palmar)}
    # per-bone diagnostics
    out["bones"] = {}
    for b in ["mc1", "mc2", "mc3", "mc4", "mc5"]:
        A, B = ax[b]["A"], ax[b]["B"]
        out["bones"][b] = {
            "imaged_length_mm": A["length_mm"], "pca_eig_ratio_2_1": A["eig_ratio_2_1"],
            "angle_between_estimators_deg": (math.degrees(math.acos(max(-1, min(1, dot(A["axis"], B["axis"])))))
                                             if B else None),
            "shaft_span_mm": B["span_mm"] if B else None,
            "base_centroid_hand_mm": to_hand(tri_area_centroid(*meshes[b])[0]),
        }
    return out


if __name__ == "__main__":
    res = {"dataset": "Brown Wrist Bone Anatomy and Carpal Kinematics, Combined Motion collection",
           "limit": "metacarpals imaged on proximal 1-2 cm only (README p.4); axes = proximal segment axes",
           "hands": {}}
    for sd in sys.argv[2:]:
        tag = os.path.basename(sd.rstrip("/\\"))
        for side in ("RightIV", "LeftIV"):
            for est in ("A", "B"):
                key = f"{tag}_{side[0]}_{est}"
                res["hands"][key] = measure_hand(os.path.join(sd, side), tag, est)
                h = res["hands"][key]
                f = h["fan_deg_radial_positive"]; m = h["mc1_vs_mc2"]; cv = h["convergence_minus_capitate_mm"]
                print(f"{key:12s} fan MC2 {f['mc2']:6.1f} MC4 {f['mc4']:6.1f} MC5 {f['mc5']:6.1f} | "
                      f"conv-cap dx {cv['dx_distal']:6.1f} dy {cv['dy_radial']:6.1f} | "
                      f"MC1/MC2 3d {m['angle_3d_deg']:5.1f} abd {m['radial_abduction_in_palm_plane_deg']:6.1f} "
                      f"elevMC1 {m['mc1_elevation_palmar_deg']:6.1f} | lens "
                      + " ".join(f"{b}:{h['bones'][b]['imaged_length_mm']:.0f}/{(h['bones'][b]['angle_between_estimators_deg'] or -1):.0f}"
                                 for b in ['mc1','mc2','mc3','mc4','mc5'])
                      + f" | chk {h['frame_check_pis_minus_trq_palmar_mm']:.1f}")
    json.dump(res, open(sys.argv[1], "w"), indent=1)
