"""FR3DV2-39 sector 10, (a2)+(b) — Blender export of the silhouette field on a WIDER ray grid of the forearm frame
(measure only). Same frame, lambda and r steps as the wide grid of grille_s10.py (track (a)); phi 168.75 -> 348.75 deg
(1.125) instead of 168.75 -> 303.75, so that every bras.L node ceded by the combination is read on the fine field.

    blender -b --factory-startup --python-exit-code 1 --python sil_large.py -- --cache <out>/cache --sortie <out> --repo <repo>

Writes <out>/sil_large.npz (w_lams, w_phis, w_rs, w_sil). Nothing published is read for writing; nothing outside <out>.
"""
from __future__ import annotations

import argparse
import json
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

FA = "avant_bras.L"
T0 = time.time()


def frame(nom):
    # identical to grille_s10.frame (track (a))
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
P0, u, e1, e2, L = frame(FA)
wl = np.round(np.arange(-3.0, 8.0 + 1e-9, 0.1), 4)
wp = np.round(np.arange(168.75, 348.75 + 1e-9, 1.125), 4)
wr = np.round(np.arange(0.0, 6.0 + 1e-9, 0.05), 4)
wth = np.radians(wp)
wd = np.cos(wth)[:, None] * e1 + np.sin(wth)[:, None] * e2
WX = (P0 + wl[:, None, None, None] * u + wr[None, None, :, None] * wd[None, :, None, :])
wf = WX.shape[:3]
w_sil = ctx["sil"].lire(env.appliquer(S.T_ref, WX.reshape(-1, 3))).reshape(wf).astype(np.float32)
np.savez_compressed(Path(a.sortie) / "sil_large.npz", w_lams=wl, w_phis=wp, w_rs=wr, w_sil=w_sil,
                    frame_P0=P0, frame_u=u, frame_e1=e1, frame_e2=e2)
(Path(a.sortie) / "sil_large.json").write_text(json.dumps({"forme": list(wf), "duree_s": round(time.time() - T0, 1)}),
                                               "utf-8")
print(f"[sil_large {time.time() - T0:.1f} s] written {wf}", flush=True)
