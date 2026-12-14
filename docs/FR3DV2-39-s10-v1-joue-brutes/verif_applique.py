"""FR3DV2-39 sector 10, #53 — INDEPENDENT counter-check of the applied state.

applique_s10.py trims the pile on the same samples it then re-measures. Here the applied pile is rebuilt from what a
consumer reads (fr3d.articulations.coude_secteur10.dr_local, conservative between rays and flexions) and tested on
OTHER samples: beta step 0.125 deg (half), flexions -1 -> 145 every 0.5 deg (the half degrees are not in the artefact),
section points at their own sub-step phi. Reports: points outside the reference body (w_sil < 0), min depth, bras.L
skin voxels traversed (0.025 cm). The reference pose (17 deg) is one of the flexions: there the test is the silhouette
of the forearm itself. --beta-decalage / --flexion-decalage stagger the samples so that none coincides with the trimming
samples of applique_s10.py (beta 0.125 deg, flexions 0.5 deg).

    python docs/FR3DV2-39-s10-v1-joue-brutes/verif_applique.py --json docs/FR3DV2-39-s10-v1-joue-brutes/v1_joue_T036.json \
        --grille <out>/grille_s10.npz --sil <out>/sil_large.npz [--sortie <dir>]
"""
from __future__ import annotations

import argparse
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
from fr3d.articulations import coude_secteur10 as S10  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", required=True)
    ap.add_argument("--grille", required=True)
    ap.add_argument("--sil", required=True)
    ap.add_argument("--sortie", default=None)
    ap.add_argument("--beta-pas", type=float, default=0.125)
    ap.add_argument("--beta-decalage", type=float, default=0.0, help="beta = decalage + k * pas (staggered samples)")
    ap.add_argument("--flexion-decalage", type=float, default=0.0, help="flexions = -1 + decalage + k * 0.5")
    ap.add_argument("--nom", default="verif_applique.json")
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
    art = S10.artefact()
    carbone, pile = art["pile"]["carbone_cm"], art["pile"]["pile_dr_cm"]

    X0, tags = vp.section_fine_tagged(g, section, pile)
    sec = [s for s in section if s.get("libre_cm") is not None]
    bots = {round(s["phi"], 4): s["r_bas"] - sc.STEP / 2 for s in sec}
    hpt = tags[:, 1] - np.array([bots[round(p, 4)] for p in tags[:, 3]])
    rho_m = float(np.median(g.hinge(X0)[1]))
    bmax = math.degrees(a2_b.P_B / rho_m) + (a2_b.THETA0 - a2_b.THETAS1[0])
    betas = np.concatenate([[0.0], np.arange(a.beta_decalage, bmax + 1e-9, a.beta_pas), [bmax]]) \
        if a.beta_decalage else np.arange(0.0, bmax + 1e-9, a.beta_pas)
    nb = len(betas)
    Xp = np.concatenate([g.rot_k(X0, -b) for b in betas])
    sub_phi = tags[:, 0]
    uniq = np.unique(np.round(sub_phi, 6))


    thetas = np.round(np.arange(-1.0 + a.flexion_decalage, 145.0 + 1e-9, 0.5), 4)
    if a.flexion_decalage:
        thetas = np.concatenate([[-1.0], thetas, [145.0]])
    n_out, w_min, keys_tr, rows = 0, np.inf, np.zeros(0, np.int64), []
    n_tested = 0
    for th in thetas:
        drl = {float(p): S10.dr_local(float(p), float(th)) for p in uniq}
        lim = np.array([carbone + drl[float(round(p, 6))] for p in sub_phi])
        keep = np.tile(hpt <= lim + 1e-9, nb)
        P = g.rot_k(Xp[keep], th_ref - th)
        w = np.nan_to_num(Gs.wide_lookup(*g.cyl_coords(P), "w_sil"), nan=9.0)
        n_tested += int(keep.sum())
        o = w < 0
        n_out += int(o.sum())
        w_min = min(w_min, float(w.min()))
        if o.any():
            Y = g.fa_to_arm(Xp[keep][o], th)
            m = gab(Y, h)
            if m.any():
                keys_tr = np.union1d(keys_tr, vp.enc(np.floor(Y[m] / pv.V).astype(np.int64)))
        rows.append({"flexion_deg": float(th), "w_min_cm": round(float(w.min()), 4), "points_hors": int(o.sum())})
    # skin voxels among the traversed voxels (only if any point went out)
    trav_skin = 0
    if len(keys_tr):
        tv = vp.dec(keys_tr)
        cen = (tv + 0.5) * pv.V
        wv = Gs.wide_lookup(*g.cyl_coords(g.rot_k(cen, th_ref)), "w_sil")
        trav_skin = int((np.nan_to_num(wv, nan=-9.0) >= 0).sum())   # traversed voxels whose centre is in the body
    res = {"echantillons": {"beta_pas_deg": a.beta_pas, "beta_decalage_deg": a.beta_decalage, "flexions_pas_deg": 0.5,
                            "flexion_decalage_deg": a.flexion_decalage, "points_section": int(len(X0)),
                            "points_poses_testes": n_tested},
           "points_hors_du_corps_de_reference": n_out, "profondeur_min_sous_la_surface_cm": round(w_min, 4),
           "voxels_bras_L_traverses_dont_centre_dans_le_corps": trav_skin,
           "par_flexion": rows}
    print(json.dumps({k: v for k, v in res.items() if k != "par_flexion"}, ensure_ascii=False), flush=True)
    out = Path(a.sortie or ICI) / a.nom
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print("written", out)


if __name__ == "__main__":
    main()
