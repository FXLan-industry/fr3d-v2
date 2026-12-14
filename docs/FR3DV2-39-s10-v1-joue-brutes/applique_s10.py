"""FR3DV2-39 sector 10, #53 — APPLIED state (Pepper 14/12/2026): trimmed pocket under the bras.L shell, local dr.

The carbon pile (rigid, 0.45 cm on the 0.05 grid) is kept whole. The soft dr layer on top of it is compressed, at each
(mouth ray phi, flexion theta), to what fits under the reference body seen from the arm (bras.L shell, and the
reference silhouette between the shells): the pile (carbon + dr) never leaves the reference body, at any beta of the
pocket. Where the full pile fits, dr keeps its nominal thickness.

  H(phi, theta) = height of pile that stays inside the reference body (w_sil >= 0) for every beta in [0 ; beta_max],
                  on the section of the mouth (lambda 0.90) cut by the 0.36 cm cheek thinning (v1_joue_T036.json);
  dr_local      = min(dr_nominal, H - carbon), carbon = 0.45, dr_nominal = 0.40 (0.85 - 0.45 on the 0.05 grid,
                  exact 0.81 - 0.44 = 0.37).

Then it re-measures the applied state: every pocket point kept at its flexion (r <= bottom + H) -> depth under the
reference body (min w_sil), traversal of bras.L skin voxels (0.025 cm), touched skin voxels (proximity < 1 voxel),
and where the compression lives (phi, theta) compared with Pepper's window (phi 220 -> 237, theta -1 -> 17 and
109 -> 145).

    python docs/FR3DV2-39-s10-v1-joue-brutes/applique_s10.py --json docs/FR3DV2-39-s10-v1-joue-brutes/v1_joue_T036.json \
        --grille <out>/grille_s10.npz --sil <out>/sil_large.npz --artefact fr3d/articulations/coude_secteur10.json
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
import peau_voxels as pv  # noqa: E402
import retouche as rt  # noqa: E402
import s10_commun as sc  # noqa: E402
import voxels_peau as vp  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402

FENETRE = {"phi_deg": [220.0, 237.0], "flexions_deg": [[-1.0, 17.0], [109.0, 145.0]]}
CARBONE = 0.45
PILE = 0.85
DR_NOMINAL = round(PILE - CARBONE, 4)
# first pass (beta 0.25, w >= 0, integer flexions) left 42 points out by <= 0.0023 cm in the independent counter-check
# (beta 0.125, half degrees): trim on beta 0.125, flexions every 0.5 deg (each integer flexion keeps the worst of
# theta - 0.5, theta, theta + 0.5), and keep MARGE_W under the surface (> the 0.0023 cm sampling error measured)
BSTEP = 0.125
MARGE_W = 0.003


def in_window(phi, th):
    a = FENETRE["phi_deg"][0] - 1e-9 <= phi <= FENETRE["phi_deg"][1] + 1e-9
    b = any(lo - 1e-9 <= th <= hi + 1e-9 for lo, hi in FENETRE["flexions_deg"])
    return a and b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", required=True)
    ap.add_argument("--grille", required=True)
    ap.add_argument("--sil", required=True)
    ap.add_argument("--artefact", required=True)
    ap.add_argument("--sortie", default=None)
    a = ap.parse_args()
    pv.V = 0.025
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

    X0, tags = vp.section_fine_tagged(g, section, PILE)
    rho_m = float(np.median(g.hinge(X0)[1]))
    bmax = math.degrees(a2_b.P_B / rho_m) + (a2_b.THETA0 - a2_b.THETAS1[0])
    betas = np.arange(0.0, bmax + 1e-9, BSTEP)
    nb, npt = len(betas), len(X0)
    Xp = np.concatenate([g.rot_k(X0, -b) for b in betas])
    thetas = [float(t) for t in a2_b.THETAS1]
    thetas_fins = [float(t) for t in np.round(np.arange(-1.0, 145.0 + 1e-9, 0.5), 4)]
    sec = [s for s in section if s.get("libre_cm") is not None]
    ray_of = tags[:, 3]
    bots = {round(s["phi"], 4): s["r_bas"] - sc.STEP / 2 for s in sec}
    bot_pt = np.array([bots[round(p, 4)] for p in ray_of])
    hpt = tags[:, 1] - bot_pt                                   # height of each section point above the pile bottom

    # ---------------------------------------------------------------- 1. H(phi, theta)
    Hf = {}
    for th in thetas_fins:
        P = g.rot_k(Xp, th_ref - th)
        w = np.nan_to_num(Gs.wide_lookup(*g.cyl_coords(P), "w_sil"), nan=9.0).reshape(nb, npt).min(0)
        for s in sec:
            m = np.isclose(ray_of, s["phi"])
            top_full = min(s["r_haut"], s["r_bas"] + PILE - sc.STEP) + sc.STEP / 2
            bad = tags[m, 1][w[m] < MARGE_W]
            top = top_full if not len(bad) else float(bad.min()) - pv.SUB
            Hf[(round(s["phi"], 4), th)] = round(top - bots[round(s["phi"], 4)], 4)
        print("H", th, min(v for (p, t), v in Hf.items() if t == th), flush=True)
    H = {}
    for s in sec:
        ph = round(s["phi"], 4)
        for th in thetas:
            H[(ph, th)] = min(Hf[(ph, t)] for t in (th - 0.5, th, th + 0.5) if (ph, t) in Hf)

    rows = []
    for s in sec:
        ph = round(s["phi"], 4)
        hs = [H[(ph, th)] for th in thetas]
        rows.append({"phi": s["phi"], "hauteur_pleine_cm": round(min(s["r_haut"], s["r_bas"] + PILE - sc.STEP)
                                                                  + sc.STEP / 2 - bots[ph], 4),
                     "hauteur_par_flexion_cm": hs,
                     "dr_local_par_flexion_cm": [round(min(DR_NOMINAL, x - CARBONE), 4) for x in hs]})
    comp = [(r["phi"], th, H[(round(r["phi"], 4), th)]) for r in rows for th in thetas
            if H[(round(r["phi"], 4), th)] < r["hauteur_pleine_cm"] - 1e-9 and H[(round(r["phi"], 4), th)] < PILE - 1e-9]
    out_win = [c for c in comp if not in_window(c[0], c[1])]
    hmin = min(c[2] for c in comp) if comp else PILE
    zone = {"cellules_comprimees": len(comp),
            "phi_deg": [min(c[0] for c in comp), max(c[0] for c in comp)] if comp else None,
            "flexions_deg": sorted({c[1] for c in comp}),
            "hauteur_min_cm": hmin, "dr_local_min_cm": round(hmin - CARBONE, 4),
            "carbone_toujours_entier": bool(all(c[2] >= CARBONE for c in comp)),
            "hors_fenetre_pepper": {"cellules": len(out_win),
                                    "phi_deg": sorted({c[0] for c in out_win}),
                                    "flexions_deg": sorted({c[1] for c in out_win}),
                                    "hauteur_min_cm": min(c[2] for c in out_win) if out_win else None,
                                    "compression_max_cm": round(PILE - min(c[2] for c in out_win), 4) if out_win else 0.0}}
    print("zone", json.dumps({k: v for k, v in zone.items() if k != "flexions_deg"}, ensure_ascii=False), flush=True)

    # ---------------------------------------------------------------- 2. applied state, re-measured
    Hpt = {th: np.array([H[(round(p, 4), th)] for p in ray_of]) for th in thetas}
    w_min = np.inf
    n_out = 0
    per = []
    keys = np.zeros(0, np.int64)
    trav_keys = np.zeros(0, np.int64)
    for th in thetas:
        keep_pt = hpt <= Hpt[th] + 1e-9
        keep = np.tile(keep_pt, nb)
        P = g.rot_k(Xp[keep], th_ref - th)
        w = np.nan_to_num(Gs.wide_lookup(*g.cyl_coords(P), "w_sil"), nan=9.0)
        w_min = min(w_min, float(w.min()))
        n_out += int((w < 0).sum())
        Y = g.fa_to_arm(Xp[keep], th)                          # arm frame
        m = gab(Y, h)
        vox = np.floor(Y[m] / pv.V).astype(np.int64)
        keys = np.union1d(keys, vp.enc(vox))
        if (w[m] < 0).any():
            trav_keys = np.union1d(trav_keys, vp.enc(vox[w[m] < 0]))
        per.append(th)
    # skin of bras.L (same definition as peau_voxels.measure) and what the applied pocket touches / traverses
    allv = vp.dec(keys)
    lo, hi = allv.min(0) - 4, allv.max(0) + 5
    shape = hi - lo
    ii = np.stack(np.meshgrid(*[np.arange(lo[d], hi[d]) for d in range(3)], indexing="ij"), -1).reshape(-1, 3)
    cen = (ii + 0.5) * pv.V
    wv = Gs.wide_lookup(*g.cyl_coords(g.rot_k(cen, th_ref)), "w_sil").reshape(shape)
    arm = (gab(cen, h).reshape(shape)) & (np.nan_to_num(wv, nan=-9.0) >= 0)
    outm = np.nan_to_num(wv, nan=9.0) < 0
    o = np.pad(outm, 1, constant_values=False)
    nbm = np.zeros(shape, bool)
    for d in range(3):
        for sgn in (-1, 1):
            sl = [slice(1, -1)] * 3
            sl[d] = slice(1 + sgn, shape[d] + 1 + sgn)
            nbm |= o[tuple(sl)]
    skin = arm & nbm
    cut = np.zeros(shape, bool)
    cut[tuple((allv - lo).T)] = True
    trav = np.zeros(shape, bool)
    if len(trav_keys):
        tv = vp.dec(trav_keys)
        trav[tuple((tv - lo).T)] = True
    applique = {"points_poses_hors_du_corps_de_reference": n_out, "profondeur_min_sous_la_surface_cm": round(w_min, 4),
                "voxels_peau_bras_L": int(skin.sum()), "voxels_peau_bras_L_traverses": int((skin & trav).sum()),
                "voxels_peau_bras_L_touches_a_moins_d_un_voxel": int((skin & cut).sum()),
                "voxel_cm": pv.V, "flexions": "-1 -> 145 (1 deg)", "beta_deg": [0.0, round(bmax, 3)], "pas_beta_deg": BSTEP,
                "rognage": {"pas_beta_deg": BSTEP, "pas_flexion_deg": 0.5, "marge_sous_la_surface_cm": MARGE_W,
                            "flexion_entiere": "pire de theta - 0,5, theta, theta + 0,5"}}
    print("applique", applique, flush=True)

    res = {"ticket": "FR3DV2-39", "objet": "secteur 10 du coude gauche, PR #53 : poche rognee sous la coque de bras.L, "
                                          "couche Δr comprimee localement, joue laterale amincie 0,36 cm",
           "decision": "Pepper 14/12/2026 : interpenetration nulle = seuil dur ; Δr couche souple interne, comprimee "
                       "localement ; marge de hauteur +0,02",
           "source_section": Path(a.json).name, "T_joue_cm": src["T_cm"],
           "grille_sha256": hashlib.sha256(Path(a.grille).read_bytes()).hexdigest(),
           "sil_large_sha256": hashlib.sha256(Path(a.sil).read_bytes()).hexdigest(),
           "flexion_reference_deg": th_ref, "lambda_bouche_cm": sc.LAM_EDGE,
           "pile": {"carbone_cm": CARBONE, "carbone_exacte_cm": round(a2_b.stack("carbone"), 4), "pile_dr_cm": PILE,
                    "dr_nominal_cm": DR_NOMINAL, "dr_nominal_exact_cm": sc.DR10, "convention": "pas de grille 0,05"},
           "fenetre_pepper": FENETRE,
           "flexions_deg": thetas,
           "rayons": rows,
           "zone_comprimee": zone,
           "etat_applique": applique}
    Path(a.artefact).write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float) + "\n", "utf-8")
    print("written", a.artefact)


if __name__ == "__main__":
    main()
