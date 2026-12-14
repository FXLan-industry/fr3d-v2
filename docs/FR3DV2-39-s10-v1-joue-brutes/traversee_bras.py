"""FR3DV2-39 sector 10, V1 (#53): WHERE does the pile leave the reference body, and through WHICH surface?

For every pocket point (section x beta, 0.25 deg) at every flexion -1 -> 145 (1 deg), posed in the reference-pose space
(arm held fixed: p = rot(X, theta_ref - theta)), the rigid depth w = w_sil(p) (< 0: outside the reference body). A point
outside is classified by the surface it crosses, read at its reference position p:
  - 'coque_bras'      : p in a bras.L gabarit cell (the arm shell, rigid with the arm) -> pile / arm-shell
                        interpenetration (the a2 notch would open the shell);
  - 'entre_les_coques': not in a bras.L cell and lambda(p) < lambda+(phi) of the published band (between the two shells,
                        where the blades are the cover) -> the pile stands proud of the reference silhouette;
  - 'coque_avant_bras': lambda(p) >= lambda+(phi) (forearm shell).
Band: chair_deformable_coude.json bande.lo_cm / hi_cm, interpolated in phi like the pilot.

    python docs/FR3DV2-39-s10-v1-joue-brutes/traversee_bras.py --json docs/FR3DV2-39-s10-v1-joue-brutes/v1_joue_T036.json \
        --grille <out>/grille_s10.npz --sil <out>/sil_large.npz [--sortie <dir>]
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
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(RACINE))

import numpy as np  # noqa: E402

import a2_b  # noqa: E402
import retouche as rt  # noqa: E402
import s10_commun as sc  # noqa: E402
import voxels_peau as vp  # noqa: E402
from fr3d.checks import chair_deformable as cd  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402

CLASSES = ("coque_bras", "entre_les_coques", "coque_avant_bras")


def analyse(g, Gs, gab, h, th_ref, X0, tags, bmax, lo, hi):
    betas = np.arange(0.0, bmax + 1e-9, 0.25)
    Xp = np.concatenate([g.rot_k(X0, -b) for b in betas])
    ip = np.tile(np.arange(len(X0)), len(betas))
    bb = np.repeat(betas, len(X0))
    acc = {c: {"n": 0, "w_min": np.inf, "flexions": set(), "pts": set(), "beta": [np.inf, -np.inf],
               "h": [np.inf, -np.inf], "lam": [np.inf, -np.inf], "phi": [np.inf, -np.inf]} for c in CLASSES}
    worst = {c: np.full(len(X0), np.inf) for c in CLASSES}
    for th in a2_b.THETAS1:
        P = g.rot_k(Xp, th_ref - th)                       # reference-pose space
        w = np.nan_to_num(Gs.wide_lookup(*g.cyl_coords(P), "w_sil"), nan=9.0)
        o = w < 0
        if not o.any():
            continue
        j = np.nonzero(o)[0]
        Pj = P[j]
        in_gab = gab(g.fa_to_arm(Pj, th_ref), h)          # arm frame = rot(p, -theta_ref)
        lam, phi, r = g.cyl_coords(Pj)
        lp = cd.interp_angle(np.radians(phi), hi)
        cls = np.where(in_gab, 0, np.where(lam < lp, 1, 2))
        for c in range(3):
            m = cls == c
            if not m.any():
                continue
            a = acc[CLASSES[c]]
            a["n"] += int(m.sum())
            a["w_min"] = min(a["w_min"], float(w[j][m].min()))
            a["flexions"].add(float(th))
            a["pts"].update(ip[j][m].tolist())
            for key, v in (("beta", bb[j][m]), ("h", tags[ip[j][m], 2]), ("lam", lam[m]), ("phi", phi[m])):
                a[key] = [min(a[key][0], float(v.min())), max(a[key][1], float(v.max()))]
            np.minimum.at(worst[CLASSES[c]], ip[j][m], w[j][m])
    out = {}
    for c in CLASSES:
        a = acc[c]
        if not a["n"]:
            out[c] = {"points_poses_hors": 0}
            continue
        fl = sorted(a["flexions"])
        out[c] = {"points_poses_hors": a["n"], "points_section": len(a["pts"]),
                  "depassement_max_cm": round(-a["w_min"], 4), "flexions_deg": fl,
                  "beta_deg": [round(x, 2) for x in a["beta"]], "hauteur_dans_la_pile_cm": [round(x, 4) for x in a["h"]],
                  "lambda_reference_cm": [round(x, 3) for x in a["lam"]], "phi_reference_deg": [round(x, 2) for x in a["phi"]]}
    return out, worst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", required=True)
    ap.add_argument("--grille", required=True)
    ap.add_argument("--sil", required=True)
    ap.add_argument("--sortie", default=None)
    a = ap.parse_args()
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
    bj = json.loads(cd.ARTEFACT.read_text("utf-8"))["bande"]
    lo, hi = np.array(bj["lo_cm"], float), np.array(bj["hi_cm"], float)
    res = {"source": Path(a.json).name, "T_cm": src["T_cm"], "flexion_reference_deg": th_ref,
           "bande_secteur_10_cm": [float(lo[10]), float(hi[10])],
           "sil_large_sha256": hashlib.sha256(Path(a.sil).read_bytes()).hexdigest()}
    dC = a2_b.stack("carbone")
    for nom, D in (("pile_carbone_dr_0_85", sc.ceil_step(dC + sc.DR10)), ("pile_carbone_0_45", sc.ceil_step(dC))):
        X0, tags = vp.section_fine_tagged(g, section, D)
        rho_m = float(np.median(g.hinge(X0)[1]))
        bmax = math.degrees(a2_b.P_B / rho_m) + (a2_b.THETA0 - a2_b.THETAS1[0])
        r, worst = analyse(g, Gs, gab, h, th_ref, X0, tags, bmax, lo, hi)
        # per ray: height of the pile that stays inside the reference body through the arm shell (class coque_bras)
        rays = []
        for s in [s for s in section if s.get("libre_cm") is not None]:
            m = np.isclose(tags[:, 3], s["phi"])
            bot = s["r_bas"] - sc.STEP / 2
            top_full = min(s["r_haut"], s["r_bas"] + D - sc.STEP) + sc.STEP / 2
            row = {"phi": s["phi"], "hauteur_pleine_cm": round(top_full - bot, 4)}
            for c in ("coque_bras", "tout"):
                ww = worst["coque_bras"][m] if c == "coque_bras" else np.minimum.reduce([worst[k][m] for k in CLASSES])
                bad = tags[m, 1][np.isfinite(ww) & (ww < 0)]
                top = top_full if not len(bad) else float(bad.min()) - vp.pv.SUB
                row[f"hauteur_sans_traversee_{c}_cm"] = round(top - bot, 4)
            rays.append(row)
        r["rayons"] = rays
        for c in ("coque_bras", "tout"):
            r[f"hauteur_min_sans_traversee_{c}_cm"] = min(x[f"hauteur_sans_traversee_{c}_cm"] for x in rays)
        r["points_section"] = int(len(X0))
        res[nom] = r
        print(nom, json.dumps({k: v for k, v in r.items() if k != "rayons"}, ensure_ascii=False), flush=True)
    out = Path(a.sortie or ICI) / f"traversee_bras_T{int(round(src['T_cm'] * 100)):03d}.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), "utf-8")
    print("written", out)


if __name__ == "__main__":
    main()
