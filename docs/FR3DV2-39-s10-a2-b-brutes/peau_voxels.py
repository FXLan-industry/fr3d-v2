"""FR3DV2-39 sector 10, (a2)+(b): does the cut move the OUTER SKIN of bras.L? Voxel measure in the arm frame.

Grid: voxels of side 0.05 cm in the arm local frame (= bone rest frame of the bras.L nodes). A voxel centre c is
  arm     : in a bras.L gabarit node cell (rint(c / h), h 0.5) AND inside the body at the reference pose
            (silhouette field w_sil of sil_large.npz at rot(c, +17 deg), trilinear 0.1 cm x 1.125 deg x 0.05 cm, >= 0);
  outside : w_sil < 0.
Outer skin = arm voxels with a 6-neighbour outside. Cut = voxels hit by the pocket carried into the arm at every flexion
-1 -> 145 deg (1 deg), pocket = notch section (pile against the cheek, radial sampling 0.0125 cm) swept over
[0 ; P + extension reach] (0.25 deg), only where it falls in a bras.L node cell. After the cut: arm minus cut.
Ecart = outer-skin voxels before XOR after (count, and voxels of the old skin removed).

Two pockets: 'poche_53' (PR #53 head 576d54a) and 'poche_rognee' (top of each mouth ray lowered to the arm-skin - 0.05
ceiling of retouche.json, i.e. what condition 2 allows).

    python docs/FR3DV2-39-s10-a2-b-brutes/peau_voxels.py --grille <out>/grille_s10.npz --sil <out>/sil_large.npz \
        --sortie docs/FR3DV2-39-s10-a2-b-brutes
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[1]
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(RACINE))

import numpy as np  # noqa: E402

import a2_b  # noqa: E402
import piste_a as pa  # noqa: E402
import retouche as rt  # noqa: E402
import s10_commun as sc  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402

V = 0.05               # voxel side (--voxel)
SUB = 0.0125           # radial sampling of the section
NPHI = 4               # sub-samples per ray step in phi (0.5625 / 4 deg = 0.008 cm at r 3.3)


def section_fine(g, section, D, tops=None):
    """Section of the pile against the cheek, sampled finely in r and phi; between two rays, the lower of the two
    tops and the higher of the two bottoms (no interpolation that would invent room)."""
    pts = []
    sec = [s for s in section if s.get("libre_cm") is not None]

    def bounds(s):
        bot = s["r_bas"] - sc.STEP / 2               # the grid sample r_bas stands for (r_bas - 0.025 ; r_bas + 0.025]
        top = min(s["r_haut"], s["r_bas"] + D - sc.STEP) + sc.STEP / 2
        if tops is not None:
            top = min(top, tops[round(s["phi"], 4)])
        return bot, top
    for n, s in enumerate(sec):
        b0, t0 = bounds(s)
        nxt = sec[n + 1] if n + 1 < len(sec) else None
        subs = [0.0] if nxt is None else [k / NPHI for k in range(NPHI)]
        for f in subs:
            if f == 0.0:
                bot, top = b0, t0
            else:
                b1, t1 = bounds(nxt)
                bot, top = max(b0, b1), min(t0, t1)
            ph = s["phi"] + f * sc.DPHI
            for rr in np.arange(bot, top + 1e-9, SUB):
                pts.append((ph, rr))
    pts = np.array(pts)
    return g.ray_points(np.full(len(pts), sc.LAM_EDGE), pts[:, 0], pts[:, 1])


def measure(g, Gs, gab, h, th_ref, X0, bmax):
    Xp = np.concatenate([g.rot_k(X0, -b) for b in np.arange(0.0, bmax + 1e-9, 0.25)])
    cut = set()
    for th in a2_b.THETAS1:
        Y = g.fa_to_arm(Xp, th)
        Y = Y[gab(Y, h)]
        if len(Y):
            cut.update(map(tuple, np.unique(np.floor(Y / V).astype(np.int64), axis=0).tolist()))
    C = np.array(sorted(cut), np.int64)
    lo, hi = C.min(0) - 4, C.max(0) + 5
    shape = hi - lo
    ii = np.stack(np.meshgrid(*[np.arange(lo[d], hi[d]) for d in range(3)], indexing="ij"), -1).reshape(-1, 3)
    cen = (ii + 0.5) * V
    w = Gs.wide_lookup(*g.cyl_coords(g.rot_k(cen, th_ref)), "w_sil").reshape(shape)
    arm = (gab(cen, h).reshape(shape)) & (np.nan_to_num(w, nan=-9.0) >= 0)
    out = np.nan_to_num(w, nan=9.0) < 0              # unknown (outside the field) is NOT counted as outside
    cutm = np.zeros(shape, bool)
    cutm[tuple((C - lo).T)] = True

    def skin(a):
        o = np.pad(out, 1, constant_values=False)
        nb = np.zeros(shape, bool)
        for d in range(3):
            for sgn in (-1, 1):
                sl = [slice(1, -1)] * 3
                sl[d] = slice(1 + sgn, shape[d] + 1 + sgn)
                nb |= o[tuple(sl)]
        return a & nb
    s0 = skin(arm)
    s1 = skin(arm & ~cutm)
    diff = s0 ^ s1
    wc = np.where(cutm & arm, w, np.inf)
    return {"voxels_coupe_dans_le_bras": int((cutm & arm).sum()), "voxels_peau_avant": int(s0.sum()),
            "voxels_peau_apres": int(s1.sum()), "ecart_voxels": int(diff.sum()),
            "voxels_de_peau_retires": int((s0 & cutm).sum()),
            "ecart_max_cm": 0.0 if not diff.any() else None,
            "peau_min_au_dessus_de_la_coupe_cm": round(float(wc.min()), 4) if np.isfinite(wc).any() else None,
            "voxels_hors_champ": int(np.isnan(w).sum()), "boite_voxels": shape.tolist()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--grille", required=True)
    ap.add_argument("--sil", required=True)
    ap.add_argument("--sortie", required=True)
    ap.add_argument("--voxel", type=float, default=0.025)
    a = ap.parse_args()
    global V
    V = a.voxel
    g = sc.Geo(RACINE)
    G = sc.Grille(a.grille)
    E = pa.Env(g, G)
    z = np.load(a.sil)
    Gs = sc.Grille(a.grille)
    Gs.w_lams, Gs.w_phis, Gs.w_rs = z["w_lams"], z["w_phis"], z["w_rs"]
    Gs.z["w_sil"] = z["w_sil"]
    e = json.loads((RACINE / "fr3d/articulations/enveloppes.json").read_text("utf-8"))
    h = e["h_cm"]
    th_ref = float(e["pose_reference"]["q"]["B3.L.flexion"])
    gab = rt.GabLookup(ce.de_rle(e["segments"]["bras.L"]["gabarit"]["plages"]))
    rj = json.loads((ICI / "retouche.json").read_text("utf-8"))
    tops = {round(b["phi"], 4): (b["r_haut_peau_bras_moins_0_05"] if b["r_haut_peau_bras_moins_0_05"] is not None
                                 else b["r_bas"]) for b in rj["couloir_deux_conditions"]["rayons"]}
    section = a2_b.mouth_section(g, G, E)
    D = sc.ceil_step(a2_b.stack("carbone"))
    X53 = a2_b.section_points(g, section, D, "contre_la_joue")
    rho_m = float(np.median(g.hinge(X53)[1]))
    bmax = math.degrees(a2_b.P_B / rho_m) + (a2_b.THETA0 - a2_b.THETAS1[0])
    res = {"voxel_cm": V, "echantillonnage_radial_cm": SUB, "balayage_deg": 0.25, "flexions": "-1 -> 145, 1 deg",
           "champ": "w_sil de sil_large.npz (Blender 4.5.9, trilineaire 0,1 cm x 1,125 deg x 0,05 cm)",
           "sil_large_sha256": hashlib.sha256(Path(a.sil).read_bytes()).hexdigest(), "beta_max_deg": round(bmax, 3)}
    for nom, X0 in (("poche_53", section_fine(g, section, D)), ("poche_rognee", section_fine(g, section, D, tops))):
        r = measure(g, Gs, gab, h, th_ref, X0, bmax)
        r["points_section"] = int(len(X0))
        res[nom] = r
        print(nom, r)
    Path(a.sortie, f"peau_voxels_{int(round(V * 1000)):03d}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), "utf-8")


if __name__ == "__main__":
    main()
