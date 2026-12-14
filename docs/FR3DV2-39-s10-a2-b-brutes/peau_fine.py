"""FR3DV2-39 sector 10, (a2)+(b): does the material ceded by bras.L reach the arm's outer skin? Fine-field measure.

The pocket (notch section swept over [0 ; P + extension reach], a2_b.py) is carried into the arm frame at every flexion
-1 -> 145 deg (1 deg): those are the arm points the pocket would cut. Only the points that fall in a CEDED bras.L node
cell (a2_b.json) are arm material taken by the combination. Each is then put back at the reference pose (B3.L flexion of
enveloppes.json pose_reference, 17 deg) and read on the silhouette field of the Blender grid (w_sil, >= 0 inside the body,
trilinear 0.1 cm x 1.125 deg x 0.05 cm). Min of the field = skin thickness left above the cut; < 0 = the cut opens the skin.

    python docs/FR3DV2-39-s10-a2-b-brutes/peau_fine.py --grille <out>/grille_s10.npz --sortie docs/FR3DV2-39-s10-a2-b-brutes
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
import s10_commun as sc  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--grille", required=True)
    ap.add_argument("--sortie", required=True)
    ap.add_argument("--sil", help="sil_large.npz (sil_large.py): wider silhouette field, replaces w_sil of the grid")
    a = ap.parse_args()
    g = sc.Geo(RACINE)
    G = sc.Grille(a.grille)
    E = pa.Env(g, G)          # built on the track (a) grid (mouth section uses the published wide grid, unchanged)
    sil_info = None
    if a.sil:
        z = np.load(a.sil)
        old = sc.Grille(a.grille)
        # same frame as the track (a) grid?
        same_frame = all(np.allclose(z[k], old.z[k], atol=1e-6) for k in ("frame_P0", "frame_u", "frame_e1", "frame_e2"))
        nj = len(old.w_phis)
        assert np.allclose(z["w_phis"][:nj], old.w_phis) and np.allclose(z["w_lams"], old.w_lams)
        diff = np.abs(z["w_sil"][:, :nj, :].astype(float) - old.z["w_sil"].astype(float))
        sil_info = {"fichier": Path(a.sil).name, "sha256": hashlib.sha256(Path(a.sil).read_bytes()).hexdigest(),
                    "phi_deg": [float(z["w_phis"][0]), float(z["w_phis"][-1])], "meme_repere": bool(same_frame),
                    "ecart_max_sur_le_recouvrement_cm": round(float(np.nanmax(diff)), 6)}
        G = sc.Grille(a.grille)
        G.w_lams, G.w_phis, G.w_rs = z["w_lams"], z["w_phis"], z["w_rs"]
        G.z["w_sil"] = z["w_sil"]
        print("sil_large", sil_info)
    e = json.loads((RACINE / "fr3d/articulations/enveloppes.json").read_text("utf-8"))
    th_ref = float(e["pose_reference"]["q"]["B3.L.flexion"])
    h = e["h_cm"]
    prev = json.loads((ICI / "a2_b.json").read_text("utf-8"))
    section = a2_b.mouth_section(g, G, E)
    D = sc.ceil_step(a2_b.stack("carbone"))
    res = {"flexion_pose_reference_deg": th_ref,
           "grille_sha256": hashlib.sha256(Path(a.grille).read_bytes()).hexdigest(), "silhouette_large": sil_info}
    for place in ("contre_la_joue", "contre_la_peau"):
        X0 = a2_b.section_points(g, section, D, place)
        rho_m = float(np.median(g.hinge(X0)[1]))
        bmax = math.degrees(a2_b.P_B / rho_m) + (a2_b.THETA0 - a2_b.THETAS1[0])
        Xp = np.concatenate([g.rot_k(X0, -b) for b in np.arange(0.0, bmax + 1e-9, 0.25)])
        ced = {tuple(n) for n in prev["course"][place]["poche_P_plus_course_extension"]["noeuds"]}
        wmin, n_in, n_neg, n_nan, per_node = np.inf, 0, 0, 0, {}
        all_min = np.inf
        for th in a2_b.THETAS1:
            Y = g.fa_to_arm(Xp, th)                               # arm local (= bone rest frame of the nodes)
            idx = np.rint(Y / h).astype(int)
            keep = np.array([tuple(r) in ced for r in idx.tolist()])
            if not keep.any():
                continue
            Xr = g.rot_k(Y[keep], th_ref)                         # back to the forearm frame at the reference pose
            lam, phi, r = g.cyl_coords(Xr)
            w = G.wide_lookup(lam, phi, r, "w_sil")
            n_in += int(keep.sum())
            n_nan += int(np.isnan(w).sum())
            n_neg += int(np.sum(w < 0))
            if np.isfinite(w).any():
                wmin = min(wmin, float(np.nanmin(w)))
            for nd, wv in zip(map(tuple, idx[keep].tolist()), w):
                if np.isfinite(wv):
                    per_node[nd] = min(per_node.get(nd, np.inf), float(wv))
            all_min = min(all_min, float(np.nanmin(G.wide_lookup(*g.cyl_coords(g.rot_k(Y, th_ref)), "w_sil"))))
        res[place] = {"noeuds_cedes": len(ced), "noeuds_atteints": len(per_node),
                      "points_de_coupe_dans_les_noeuds_cedes": n_in, "hors_grille_large": n_nan,
                      "points_hors_silhouette": n_neg, "peau_restante_min_cm": round(wmin, 3),
                      "peau_restante_par_noeud_cm": sorted((round(v, 3), list(k)) for k, v in per_node.items()),
                      "info_poche_entiere_portee_au_bras_min_champ_cm": round(all_min, 3)}
        print(place, {k: v for k, v in res[place].items() if k != "peau_restante_par_noeud_cm"},
              res[place]["peau_restante_par_noeud_cm"][:5])
    Path(a.sortie, "peau_fine.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), "utf-8")


if __name__ == "__main__":
    main()
