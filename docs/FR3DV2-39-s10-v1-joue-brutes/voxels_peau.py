"""FR3DV2-39 sector 10, V1 (#53): WHAT are the bras.L skin voxels that peau_voxels.measure reports with the pile + dr?

peau_voxels.measure counts the outer-skin voxels of bras.L (voxels of a bras.L gabarit cell, inside the body at the
reference pose, with a 6-neighbour outside) that the pocket, carried into the arm frame at every flexion, TOUCHES.
Touching a skin voxel (0.025 cm) is not the same as crossing the skin. This script tracks every pocket point that
falls in a bras.L cell and reads, at that point, the signed depth under the bras.L skin
    w_arm = w_sil(rot(Y, +theta_ref))     (> 0 inside the body at the reference pose, < 0 outside)
so that:  w_arm < 0  -> the pile is OUT of the bras.L skin at that flexion (crossing = interpenetration);
          w_arm >= 0 -> the pile is under the skin, and a touched skin voxel only means "closer than a voxel".
It also says where (forearm lambda, phi, r above the bottom of the pile, pocket angle beta, flexion theta; arm-frame
hinge s, rho, alpha) and recounts the voxels exactly like peau_voxels.measure.

    python docs/FR3DV2-39-s10-v1-joue-brutes/voxels_peau.py --json docs/FR3DV2-39-s10-v1-joue-brutes/v1_joue_T036.json \
        --grille <out>/grille_s10.npz --sil <out>/sil_large.npz [--plafond 0.0] [--voxel 0.025]

--plafond c : also evaluates the pocket TRIMMED so that every point of it stays >= c cm under the bras.L skin at every
flexion where it is in a bras.L cell (per ray of the section: highest r that satisfies it, step = section sampling);
reports the trimmed corridor height per ray and the voxel count of the trimmed pocket.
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
BASE = RACINE / "docs/FR3DV2-39-s10-a2-b-brutes"
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(RACINE))

import numpy as np  # noqa: E402

import a2_b  # noqa: E402
import peau_voxels as pv  # noqa: E402
import retouche as rt  # noqa: E402
import s10_commun as sc  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402


def section_fine_tagged(g, section, D, tops=None):
    """pv.section_fine, plus (phi, r, r - r_bottom) of every point."""
    pts = []
    sec = [s for s in section if s.get("libre_cm") is not None]

    def bounds(s):
        bot = s["r_bas"] - sc.STEP / 2
        top = min(s["r_haut"], s["r_bas"] + D - sc.STEP) + sc.STEP / 2
        if tops is not None:
            top = min(top, tops[round(s["phi"], 4)])
        return bot, top
    for n, s in enumerate(sec):
        b0, t0 = bounds(s)
        nxt = sec[n + 1] if n + 1 < len(sec) else None
        subs = [0.0] if nxt is None else [k / pv.NPHI for k in range(pv.NPHI)]
        for f in subs:
            if f == 0.0:
                bot, top = b0, t0
            else:
                b1, t1 = bounds(nxt)
                bot, top = max(b0, b1), min(t0, t1)
            ph = s["phi"] + f * sc.DPHI
            for rr in np.arange(bot, top + 1e-9, pv.SUB):
                pts.append((ph, rr, rr - bot, s["phi"]))
    pts = np.array(pts)
    X = g.ray_points(np.full(len(pts), sc.LAM_EDGE), pts[:, 0], pts[:, 1])
    return X, pts


def sweep(g, Gs, gab, h, th_ref, X0, bmax):
    """For every flexion: pocket points in a bras.L cell -> (voxel, w_arm, point index, beta)."""
    betas = np.arange(0.0, bmax + 1e-9, 0.25)
    Xp = np.concatenate([g.rot_k(X0, -b) for b in betas])
    ip = np.tile(np.arange(len(X0)), len(betas))
    bb = np.repeat(betas, len(X0))
    for th in a2_b.THETAS1:                        # generator: one flexion in memory at a time
        Y = g.fa_to_arm(Xp, th)
        m = gab(Y, h)
        Y = Y[m]
        if not len(Y):
            continue
        w = Gs.wide_lookup(*g.cyl_coords(g.rot_k(Y, th_ref)), "w_sil")
        vox = np.floor(Y / pv.V).astype(np.int64)
        yield (float(th), vox, w, ip[m], bb[m], Y)


OFF = 1 << 20


def enc(v):
    return ((v[:, 0] + OFF) << 42) | ((v[:, 1] + OFF) << 21) | (v[:, 2] + OFF)


def dec(k):
    return np.stack([(k >> 42) - OFF, ((k >> 21) & ((1 << 21) - 1)) - OFF, (k & ((1 << 21) - 1)) - OFF], 1)


def skin_of(per, g, Gs, gab, h, th_ref):
    keys = np.zeros(0, np.int64)
    for p in per:
        keys = np.union1d(keys, enc(p[1]))
    allv = dec(keys)
    lo, hi = allv.min(0) - 4, allv.max(0) + 5
    shape = hi - lo
    ii = np.stack(np.meshgrid(*[np.arange(lo[d], hi[d]) for d in range(3)], indexing="ij"), -1).reshape(-1, 3)
    cen = (ii + 0.5) * pv.V
    w = Gs.wide_lookup(*g.cyl_coords(g.rot_k(cen, th_ref)), "w_sil").reshape(shape)
    arm = (gab(cen, h).reshape(shape)) & (np.nan_to_num(w, nan=-9.0) >= 0)
    out = np.nan_to_num(w, nan=9.0) < 0
    o = np.pad(out, 1, constant_values=False)
    nb = np.zeros(shape, bool)
    for d in range(3):
        for sgn in (-1, 1):
            sl = [slice(1, -1)] * 3
            sl[d] = slice(1 + sgn, shape[d] + 1 + sgn)
            nb |= o[tuple(sl)]
    s0 = arm & nb
    cutm = np.zeros(shape, bool)
    cutm[tuple((allv - lo).T)] = True
    return lo, shape, s0, arm, w, cutm


def hinge_alpha(g, Y):
    V = Y - g.O
    kxe = np.cross(g.k, g.e1h)
    return np.degrees(np.arctan2(V @ kxe, V @ g.e1h))


def rng(a, nd=3):
    a = np.asarray(a, float)
    return [round(float(a.min()), nd), round(float(a.max()), nd)] if a.size else None


def analyse(g, Gs, gab, h, th_ref, X0, tags, bmax, D):
    lo, shape, s0, arm, wvox, cutm = skin_of(sweep(g, Gs, gab, h, th_ref, X0, bmax), g, Gs, gab, h, th_ref)
    per = sweep(g, Gs, gab, h, th_ref, X0, bmax)     # second pass, recomputed
    touched = s0 & cutm
    res = {"voxels_coupe_dans_le_bras": int((cutm & arm).sum()), "voxels_peau_avant": int(s0.sum()),
           "voxels_de_peau_touches": int(touched.sum())}
    # per point: deepest excursion above the bras.L skin (min w_arm) over flexions and beta
    wmin_pt = np.full(len(X0), np.inf)
    th_at = np.full(len(X0), np.nan)
    rows = []
    hit_th, hit_ip, hit_b, hit_w, hit_Y = [], [], [], [], []
    for p in per:
        th, vox, w, ip, bb, Y = p
        wf = np.nan_to_num(w, nan=9.0)
        # keep, per point, the flexion of its minimum (several hits of a point in one flexion: take min)
        order = np.argsort(wf)
        ipo, wo = ip[order], wf[order]
        first = np.unique(ipo, return_index=True)[1]
        upd = wo[first] < wmin_pt[ipo[first]]
        wmin_pt[ipo[first][upd]] = wo[first][upd]
        th_at[ipo[first][upd]] = th
        loc = vox - lo
        t = touched[tuple(loc.T)]
        n_out = int((wf < 0).sum())
        rows.append({"flexion_deg": th, "points_dans_bras_L": int(len(w)), "w_bras_min_cm": round(float(wf.min()), 4),
                     "points_hors_peau_bras": n_out,
                     "voxels_de_peau_touches": int(len(np.unique(loc[t], axis=0))) if t.any() else 0})
        if t.any():
            hit_th.append(np.full(int(t.sum()), th))
            hit_ip.append(ip[t])
            hit_b.append(bb[t])
            hit_w.append(wf[t])
            hit_Y.append(Y[t].astype(np.float32))
    res["par_flexion"] = rows
    res["w_bras_min_cm"] = round(float(np.min(wmin_pt[np.isfinite(wmin_pt)])), 4)
    res["points_section_jamais_dans_bras_L"] = int((~np.isfinite(wmin_pt)).sum())
    out_pts = np.isfinite(wmin_pt) & (wmin_pt < 0)
    res["points_section_hors_peau_bras_a_une_flexion"] = int(out_pts.sum())
    if hit_th:
        th_, ip_, b_, w_, Y_ = (np.concatenate(x) for x in (hit_th, hit_ip, hit_b, hit_w, hit_Y))
        Y_ = Y_.astype(float)
        res["points_qui_touchent"] = int(len(w_))
        s_, rho_ = g.hinge(Y_)
        al_ = hinge_alpha(g, Y_)
        res["touches"] = {
            "flexions_deg": rng(th_, 1), "flexions_distinctes": sorted({float(x) for x in th_}),
            "beta_poche_deg": rng(b_, 2), "phi_avant_bras_deg": rng(tags[ip_, 0], 3),
            "r_avant_bras_cm": rng(tags[ip_, 1], 4), "hauteur_dans_la_pile_cm": rng(tags[ip_, 2], 4),
            "w_bras_aux_points_qui_touchent_cm": rng(w_, 4),
            "repere_bras_s_cm": rng(s_, 3), "repere_bras_rho_cm": rng(rho_, 3), "repere_bras_alpha_deg": rng(al_, 2)}
        # voxel side: where are the touched skin voxels, how deep is their centre
        tv = np.argwhere(touched)
        cen = (tv + lo + 0.5) * pv.V
        s_v, rho_v = g.hinge(cen)
        lam_v, phi_v, r_v = g.cyl_coords(g.rot_k(cen, th_ref))
        res["voxels_touches"] = {
            "w_centre_cm": rng(wvox[tuple(tv.T)], 4), "lambda_avant_bras_a_la_reference": rng(lam_v, 3),
            "phi_avant_bras_a_la_reference_deg": rng(phi_v, 2), "r_avant_bras_a_la_reference_cm": rng(r_v, 3),
            "repere_bras_s_cm": rng(s_v, 3), "repere_bras_rho_cm": rng(rho_v, 3),
            "repere_bras_alpha_deg": rng(hinge_alpha(g, cen), 2)}
        # histogram of the min depth reached in the touched voxels (does the pile go OUT, or stop under the skin?)
        res["histogramme_w_bras_points_qui_touchent"] = {
            f"[{a:.3f};{b:.3f})": int(((w_ >= a) & (w_ < b)).sum())
            for a, b in ((-1, -0.02), (-0.02, -0.01), (-0.01, -0.005), (-0.005, 0.0), (0.0, 0.005), (0.005, 0.01),
                         (0.01, 0.02), (0.02, 0.03), (0.03, 0.05), (0.05, 9.0))}
    # points that go out of the bras.L skin: where
    if out_pts.any():
        res["points_hors_peau_bras"] = {
            "n": int(out_pts.sum()), "w_min_cm": round(float(wmin_pt[out_pts].min()), 4),
            "flexion_du_min_deg": rng(th_at[out_pts], 1), "phi_avant_bras_deg": rng(tags[out_pts, 0], 3),
            "hauteur_dans_la_pile_cm": rng(tags[out_pts, 2], 4), "r_avant_bras_cm": rng(tags[out_pts, 1], 4)}
    return res, wmin_pt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", required=True, help="v1_joue_T0xx.json (mouth section)")
    ap.add_argument("--grille", required=True)
    ap.add_argument("--sil", required=True)
    ap.add_argument("--voxel", type=float, default=0.025)
    ap.add_argument("--plafond", type=float, default=None)
    ap.add_argument("--sortie", default=None)
    ap.add_argument("--seulement-dr", action="store_true", help="pile carbone + dr only")
    a = ap.parse_args()
    pv.V = a.voxel
    src = json.loads(Path(a.json).read_text("utf-8"))
    section = src["section_bouche"]
    g = sc.Geo(RACINE)
    z = np.load(a.sil)
    Gs = sc.Grille(a.grille)
    Gs.w_lams, Gs.w_phis, Gs.w_rs = z["w_lams"], z["w_phis"], z["w_rs"]
    Gs.z["w_sil"] = z["w_sil"]
    e = json.loads((RACINE / "fr3d/articulations/enveloppes.json").read_text("utf-8"))
    h = e["h_cm"]
    th_ref = float(e["pose_reference"]["q"]["B3.L.flexion"])
    gab = rt.GabLookup(ce.de_rle(e["segments"]["bras.L"]["gabarit"]["plages"]))
    res = {"source": Path(a.json).name, "T_cm": src["T_cm"], "voxel_cm": pv.V, "flexion_reference_deg": th_ref,
           "sil_large_sha256": hashlib.sha256(Path(a.sil).read_bytes()).hexdigest()}
    dC = a2_b.stack("carbone")
    piles = [("pile_carbone_0_45", sc.ceil_step(dC)), ("pile_carbone_dr_0_85", sc.ceil_step(dC + sc.DR10))]
    for nom, D in (piles[1:] if a.seulement_dr else piles):
        X0, tags = section_fine_tagged(g, section, D)
        rho_m = float(np.median(g.hinge(X0)[1]))
        bmax = math.degrees(a2_b.P_B / rho_m) + (a2_b.THETA0 - a2_b.THETAS1[0])
        r, wmin_pt = analyse(g, Gs, gab, h, th_ref, X0, tags, bmax, D)
        r["points_section"] = int(len(X0))
        r["beta_max_deg"] = round(bmax, 3)
        print(nom, {k: v for k, v in r.items() if k != "par_flexion"}, flush=True)
        if a.plafond is not None and nom.endswith("0_85"):
            # per ray (section phi): highest r of the section whose points all stay >= plafond under the skin
            tops, rays = {}, []
            for s in [s for s in section if s.get("libre_cm") is not None]:
                m = np.isclose(tags[:, 3], s["phi"])          # the ray and its sub-steps towards the next ray
                rr, ww = tags[m, 1], wmin_pt[m]
                bad = rr[np.isfinite(ww) & (ww < a.plafond)]
                bot = s["r_bas"] - sc.STEP / 2
                top_full = min(s["r_haut"], s["r_bas"] + D - sc.STEP) + sc.STEP / 2
                top = top_full if not len(bad) else float(bad.min()) - pv.SUB
                tops[round(s["phi"], 4)] = top
                rays.append({"phi": s["phi"], "haut_plein": round(top_full, 4), "haut_rogne": round(top, 4),
                             "hauteur_pile_logeable_cm": round(top - bot, 4)})
            X1, tags1 = section_fine_tagged(g, section, D, tops)
            r1, _ = analyse(g, Gs, gab, h, th_ref, X1, tags1, bmax, D)
            r1["rayons"] = rays
            r1["hauteur_min_cm"] = min(x["hauteur_pile_logeable_cm"] for x in rays)
            r["poche_rognee_plafond"] = {"plafond_cm": a.plafond, **r1}
            print("rognee", {k: v for k, v in r1.items() if k not in ("par_flexion", "rayons")}, flush=True)
        res[nom] = r
    out = Path(a.sortie or ICI) / f"voxels_peau_T{int(round(src['T_cm'] * 100)):03d}.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), "utf-8")
    print("written", out)


if __name__ == "__main__":
    main()
