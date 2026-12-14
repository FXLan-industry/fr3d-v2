"""FR3DV2-39 sector 10 — Blender export of a ray grid on the sector-10 window of the forearm (measure only).

    blender -b --factory-startup --python-exit-code 1 --python grille_s10.py -- --cache <out>/cache --sortie <out> \
        --repo <repo>

On the rays of the forearm frame (as carte(): origin on the forearm axis, lambda along it, phi around it, radial step
0.05 cm) for lambda 0.00 -> 5.00 (0.05), phi 213.75 -> 236.25 (0.5625 deg, 41 rays) and r 0 -> 5.50 (0.05):
  fa    : signed field of the forearm bone (avant_bras.L site)           -> r_os = last sample <= 0
  sil   : silhouette field at the reference pose (>= 0 inside the body)
  arm   : signed field of the ARM BONE (bras.L site, every piece) at each flexion of the grid -1 -> 145 deg (1 deg),
          min over the grid, argmin, min over 135 -> 145
  marges: if <out>/paires exists (pair runs of the PR #51 script), the forearm pair margins (dense fields) per neighbour
Also writes the forearm -> arm transforms of the flexion grid (to check the analytic hinge rotation).
Nothing published is read for writing; nothing is written outside <out>.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

argv = sys.argv[sys.argv.index("--") + 1:]
pa = argparse.ArgumentParser()
pa.add_argument("--cache", required=True)
pa.add_argument("--sortie", required=True)
pa.add_argument("--repo", required=True)
a = pa.parse_args(argv)
sys.path.insert(0, a.repo)

import numpy as np  # noqa: E402

from fr3d.blender import enveloppes as env  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402

R = ce.REGLE
D = R["portee_cm"]
FA, ARM = "avant_bras.L", "bras.L"
T0 = time.time()


def journal(msg):
    print(f"[grille_s10 {time.time() - T0:7.1f} s] {msg}", flush=True)


def frame(nom):
    P0, P1 = (np.asarray(x, float) for x in env.axes_segments()[nom])
    u = P1 - P0
    L = float(np.linalg.norm(u))
    u /= L
    av = np.array((0.0, -1.0, 0.0)) if abs(u[1]) < 0.9 else np.array((0.0, 0.0, 1.0))
    e1 = av - u * (av @ u)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(u, e1)
    return P0, u, e1, e2, L


ctx = env.charger_cache(a.cache)
S = env.segment(ctx, FA)
fr = frame(FA)
P0, u, e1, e2, L = fr
lams = np.round(np.arange(0.0, 5.0 + 1e-9, 0.05), 4)
phis = np.round(np.arange(213.75, 236.25 + 1e-9, 22.5 / 40), 5)
rs = np.round(np.arange(0.0, 5.5 + 1e-9, R["pas_rayon_cm"]), 4)
th = np.radians(phis)
dirs = np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * e2
X = (P0 + lams[:, None, None, None] * u + rs[None, None, :, None] * dirs[None, :, None, :])
forme = X.shape[:3]
Xf = X.reshape(-1, 3)
journal(f"grid {forme} = {len(Xf)} points")
h = R["h_cm"]
fa = S.site.champ[h].lire(Xf)
sil = ctx["sil"].lire(env.appliquer(S.T_ref, Xf))
cin, ref = ctx["cin"], ctx["ref"]["q"]
thetas = np.round(np.concatenate([np.arange(-1.0, 145.0, 1.0), [145.0]]), 4)
arm_field = ctx["sites"][ARM].champ[h]
mn = np.full(len(Xf), np.inf)
arg = np.zeros(len(Xf), np.int16)
mn_hi = np.full(len(Xf), np.inf)
Ts = []
for i, t in enumerate(thetas):
    q = dict(ref)
    q["B3.L.flexion"] = float(t)
    cache = {}
    T = env.inv(env.npm(cin.monde(ARM, q, cache))) @ env.npm(cin.monde(FA, q, cache))
    Ts.append(T)
    v = arm_field.lire(env.appliquer(T, Xf))
    m = v < mn
    mn[m] = v[m]
    arg[m] = i
    if t >= 135.0 - 1e-9:
        mn_hi = np.minimum(mn_hi, v)
journal("arm bone field swept over the flexion grid")
out = {"lams": lams, "phis": phis, "rs": rs, "fa": fa.reshape(forme), "sil": sil.reshape(forme),
       "arm_min": mn.reshape(forme), "arm_arg_deg": thetas[arg].reshape(forme), "arm_min_135_145": mn_hi.reshape(forme),
       "thetas": thetas, "Ts": np.array(Ts), "T_ref": np.asarray(S.T_ref), "frame_P0": P0, "frame_u": u,
       "frame_e1": e1, "frame_e2": e2, "ref_flexion_deg": np.array(float(ref.get("B3.L.flexion", float("nan"))))}
# wide grid (no flexion sweep): sectors 8 -> 13, lambda -3 -> 8, for following the blades around the hinge axis
wl = np.round(np.arange(-3.0, 8.0 + 1e-9, 0.1), 4)
wp = np.round(np.arange(168.75, 303.75 + 1e-9, 1.125), 4)
wr = np.round(np.arange(0.0, 6.0 + 1e-9, 0.05), 4)
wth = np.radians(wp)
wd = np.cos(wth)[:, None] * e1 + np.sin(wth)[:, None] * e2
WX = (P0 + wl[:, None, None, None] * u + wr[None, None, :, None] * wd[None, :, None, :])
wf = WX.shape[:3]
WXf = WX.reshape(-1, 3)
out.update({"w_lams": wl, "w_phis": wp, "w_rs": wr, "w_fa": S.site.champ[h].lire(WXf).reshape(wf),
            "w_sil": ctx["sil"].lire(env.appliquer(S.T_ref, WXf)).reshape(wf)})
journal(f"wide grid {wf}")
# forearm pair margins, if the pair runs exist (PR #51 mesure_s10.py --mode paire, unchanged)
pdir = Path(a.sortie) / "paires"
voisins = []
if pdir.exists():
    for f in sorted(pdir.glob("*.json")):
        meta = json.loads(f.read_text("utf-8"))
        z = np.load(str(f)[:-5] + ".npz")
        vals = np.full(len(S.X), D, np.float32)
        vals[z["sel"]] = np.where(np.isfinite(z["mn"]), z["mn"], D)
        dense = S.dense(vals, D)
        out["marge|" + meta["voisin"]] = dense.lire(Xf).reshape(forme)
        out["w_marge|" + meta["voisin"]] = dense.lire(WXf).reshape(wf)
        voisins.append(meta["voisin"])
journal(f"pair margins read for {voisins}")
out = {k_: (v.astype(np.float32) if isinstance(v, np.ndarray) and v.size > 10000 and v.dtype == np.float64 else v)
       for k_, v in out.items()}
np.savez_compressed(Path(a.sortie) / "grille_s10.npz", **out)
(Path(a.sortie) / "grille_s10.json").write_text(json.dumps({"forme": list(forme), "voisins": voisins,
                                                            "seuil_cm": ce.seuil_fixe(), "h_cm": h,
                                                            "duree_s": round(time.time() - T0, 1)}), "utf-8")
journal("written grille_s10.npz")
