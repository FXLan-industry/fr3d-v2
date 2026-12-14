"""FR3DV2-39 sector 10, (a2)+(b) follow-up of PR #53 (Pepper 14/12/2026): two local conditions, measured.

  1. carbon + delta r: can a LOCAL pocket in the mouth corridor (lambda 0.90, the 24 rays in deficit, between the 2 m
     zone of the lateral cheek and the silhouette) absorb 0.21 cm (+0.05 target margin)? Corridor measured continuously
     (0.005 cm along each ray): exact cheek distance, analytic arm bone over every flexion, Blender fields interpolated.
  2. the cut carried into bras.L must stay >= 0.05 cm under the arm skin. Where it does not (pocket convention of
     track (a) and PR #51: the pocket swept over every flexion), which section points / sweep angles / flexions; and the
     PHYSICAL cut (blades at their own flexion). Then the outer-skin proof on a 0.05 cm voxel grid of the arm frame.

    python docs/FR3DV2-39-s10-a2-b-brutes/retouche.py --grille <out>/grille_s10.npz --sil <out>/sil_large.npz \
        --sortie docs/FR3DV2-39-s10-a2-b-brutes

Kinematics of a2_b.py: a forearm point rotated by gamma about omega, at flexion theta, sits in the arm frame at
rot(gamma - theta), and at the reference pose (B3.L 17 deg) in the forearm frame at rot(gamma - theta + 17). Every arm
test of a section point therefore only depends on psi = gamma - theta: tabulated once on a 0.25 deg grid.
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
from fr3d.checks import enveloppes as ce  # noqa: E402

SKIN = 0.05            # Pepper: the cut at least 0.05 cm under the arm skin
TARGET_MARGIN = 0.05   # Pepper: +0.05 cm margin on the carbon + delta r stack
FINE = 0.005


class GabLookup:
    """Vectorised membership of arm-frame points in a bras.L gabarit node cell (rint(Y / h))."""

    def __init__(self, nodes_idx):
        a = np.array(sorted(nodes_idx), int)
        self.lo = a.min(0) - 1
        hi = a.max(0) + 1
        self.box = np.zeros(hi - self.lo + 1, bool)
        self.box[tuple((a - self.lo).T)] = True

    def __call__(self, Y, h):
        idx = np.rint(Y / h).astype(int) - self.lo
        ok = np.all((idx >= 0) & (idx < np.array(self.box.shape)), axis=1)
        out = np.zeros(len(Y), bool)
        out[ok] = self.box[tuple(idx[ok].T)]
        return out


def interp_ray(vals, rs, r):
    return np.interp(r, rs, vals)


def corridor(g, G, E, j):
    """Continuous corridor on ray j at lambda 0.90: run above the bone where every constraint holds."""
    i_m = G.idx(sc.LAM_EDGE, G.phis[0])[0]
    rs = G.rs
    i0 = G.r_os(i_m, j)
    rf = np.round(np.arange(rs[i0], rs[-1] + 1e-9, FINE), 4)
    X = g.ray_points(np.full(len(rf), sc.LAM_EDGE), np.full(len(rf), G.phis[j]), rf)
    ana, who = sc.arm_clearance_analytic(g, X, thetas=a2_b.THETAS1)
    dj = g.d_joue_lat(X)
    tests = {"os bras.L analytique (" + "/".join(sorted(set(who.tolist()))) + ")": ana >= sc.CLEAR,
             "champ os bras.L": interp_ray(G.z["arm_min"][i_m, j], rs, rf) >= sc.CLEAR,
             "silhouette": interp_ray(G.z["sil"][i_m, j], rs, rf) >= 0,
             "os avant-bras": interp_ray(G.z["fa"][i_m, j], rs, rf) >= 0}
    for v in E.others:
        tests["voisin " + v] = interp_ray(G.z["marge|" + v][i_m, j], rs, rf) >= sc.CLEAR
    ok = np.ones(len(rf), bool)
    for t in tests.values():
        ok &= t
    ok[0] = False                                  # the bone sample itself
    ks = np.nonzero(ok)[0]
    if not len(ks):
        return None
    lo = ks[0]
    hi = lo
    while hi + 1 < len(rf) and ok[hi + 1]:
        hi += 1

    def why(m):
        if m < 0 or m >= len(rf):
            return ["fin"]
        w = [k for k, t in tests.items() if not t[m]]
        if not ana[m]:
            w.append("os bras.L : " + str(who[m]))
        return sorted(set(w))
    return {"phi": float(G.phis[j]), "r_os": float(rs[i0]), "r_bas": float(rf[lo]), "r_haut": float(rf[hi]),
            "hauteur_cm": round(float(rf[hi] - rf[lo]), 4), "limite_basse": why(lo - 1), "limite_haute": why(hi + 1),
            "distance_joue_a_r_bas_cm": round(float(dj[lo]), 4),
            "rf": rf, "dj": dj}


def psi_table(g, X0, Gs, gab, h, th_ref, psi):
    """Per section point and psi: inside a bras.L node cell (arm frame) and silhouette field at the reference pose."""
    ing = np.zeros((len(psi), len(X0)), bool)
    w = np.full((len(psi), len(X0)), np.nan)
    for a_, ps in enumerate(psi):
        Y = g.rot_k(X0, ps)
        ing[a_] = gab(Y, h)
        Xr = g.rot_k(Y, th_ref)
        w[a_] = Gs.wide_lookup(*g.cyl_coords(Xr), "w_sil")
    return ing, w


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--grille", required=True)
    ap.add_argument("--sil", required=True)
    ap.add_argument("--sortie", required=True)
    a = ap.parse_args()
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
    gab = GabLookup(ce.de_rle(e["segments"]["bras.L"]["gabarit"]["plages"]))
    prev = json.loads((ICI / "a2_b.json").read_text("utf-8"))
    res = {"base": "PR #53 head 576d54a", "grille_sha256": hashlib.sha256(Path(a.grille).read_bytes()).hexdigest(),
           "sil_large_sha256": hashlib.sha256(Path(a.sil).read_bytes()).hexdigest()}
    # ------------------------------------------------------------------ 1. the corridor, continuously
    need = round(a2_b.stack("carbone") + sc.DR10, 4)
    rays = prev["deficits_bouche"]["carbone + dr (grille 0,05)"]["rayons_en_deficit_phi"]
    rows = []
    for j, ph in enumerate(G.phis):
        c = corridor(g, G, E, j)
        if c is None:
            continue
        rf, dj = c.pop("rf"), c.pop("dj")
        c["dans_les_24"] = any(abs(ph - p) < 1e-6 for p in rays)
        c["deficit_pile_dr_cm"] = round(max(0.0, need - c["hauteur_cm"]), 4)
        c["deficit_cible_marge_cm"] = round(max(0.0, need + TARGET_MARGIN - c["hauteur_cm"]), 4)
        # if the missing height were taken below r_bas (the only side not closed by the skin): how close to the cheek
        for lbl, H in (("pile_dr", need), ("pile_dr_plus_marge", need + TARGET_MARGIN)):
            r_need = c["r_haut"] - H
            k = int(np.clip(round((r_need - rf[0]) / FINE), 0, len(rf) - 1))
            c[f"distance_a_la_joue_si_{lbl}_cm"] = round(float(dj[k]), 4) if r_need > rf[0] else None
            c[f"r_requis_{lbl}"] = round(r_need, 4)
        rows.append(c)
    sel = [r for r in rows if r["dans_les_24"]]
    worst = max(sel, key=lambda r: r["deficit_pile_dr_cm"])
    res["couloir"] = {"pile_dr_cm": need, "cible_cm": round(need + TARGET_MARGIN, 4), "pas_cm": FINE,
                      "rayons": rows,
                      "hauteur_min_sur_les_24_cm": min(r["hauteur_cm"] for r in sel),
                      "hauteur_max_sur_les_24_cm": max(r["hauteur_cm"] for r in sel),
                      "deficit_max_pile_dr_cm": worst["deficit_pile_dr_cm"],
                      "deficit_max_cible_cm": max(r["deficit_cible_marge_cm"] for r in sel),
                      "rayons_qui_logent_pile_dr": sum(1 for r in sel if r["deficit_pile_dr_cm"] == 0),
                      "pire": {k: v for k, v in worst.items()},
                      "limites_basses": sorted({x for r in sel for x in r["limite_basse"]}),
                      "limites_hautes": sorted({x for r in sel for x in r["limite_haute"]}),
                      "distance_joue_min_requise_pile_dr_cm": min(r["distance_a_la_joue_si_pile_dr_cm"] for r in sel
                                                                 if r["distance_a_la_joue_si_pile_dr_cm"] is not None),
                      "distance_joue_min_requise_cible_cm": min(r["distance_a_la_joue_si_pile_dr_plus_marge_cm"]
                                                               for r in sel
                                                               if r["distance_a_la_joue_si_pile_dr_plus_marge_cm"]
                                                               is not None)}
    print("couloir", {k: v for k, v in res["couloir"].items() if k not in ("rayons", "pire")})
    print("pire", res["couloir"]["pire"])
    # ------------------------------------------------------------------ 2. cut vs arm skin, diagnostics
    section = a2_b.mouth_section(g, G, E)
    D = sc.ceil_step(a2_b.stack("carbone"))
    X0 = a2_b.section_points(g, section, D, "contre_la_joue")
    meta = []
    for s in section:
        if s.get("libre_cm") is None:
            continue
        bot = s["r_bas"]
        top = min(s["r_haut"], bot + D - sc.STEP)
        for rr in np.arange(bot, top + 1e-9, sc.STEP):
            meta.append((s["phi"], round(float(rr), 3), round(float(rr - bot), 3)))
    rho_m = float(np.median(g.hinge(X0)[1]))
    Pdeg = math.degrees(a2_b.P_B / rho_m)
    Ldeg = math.degrees(prev["regle_lames"]["carbone"]["longueur_lame_145_cm"] / rho_m)
    bmax = Pdeg + (a2_b.THETA0 - a2_b.THETAS1[0])
    GS = a2_b.GSTEP
    psi = np.round(np.arange(-math.ceil((bmax + 145.0) / GS) * GS - GS, 1.0 + math.ceil(Ldeg / GS) * GS + GS + 1e-9,
                             GS), 4)
    ing, w = psi_table(g, X0, Gs, gab, h, th_ref, psi)
    bad = ing & (np.nan_to_num(w, nan=-9.0) < SKIN)
    res["table_psi"] = {"psi_deg": [float(psi[0]), float(psi[-1])], "pas_deg": GS,
                        "hors_grille_dans_bras_L": int(np.sum(ing & np.isnan(w)))}

    def pid(ps):
        return np.rint((ps - psi[0]) / GS).astype(int)
    # (i) pocket convention: pocket point (i, beta) at flexion theta -> psi = -beta - theta
    betas = np.round(np.arange(0.0, bmax + 1e-9, GS), 4)
    pocket_bad = np.zeros((len(betas), len(X0)), bool)
    pocket_wmin = np.full((len(betas), len(X0)), np.inf)
    for b_i, b in enumerate(betas):
        idx = pid(-b - a2_b.THETAS1)
        blk = bad[idx]
        pocket_bad[b_i] = blk.any(0)
        ww = np.where(ing[idx], np.nan_to_num(w[idx], nan=np.inf), np.inf)
        pocket_wmin[b_i] = ww.min(0)
    pts = np.nonzero(pocket_bad.any(0))[0]
    res["coupe_poche"] = {
        "points_section_fautifs": int(len(pts)), "sur": int(len(X0)),
        "peau_min_cm": round(float(pocket_wmin.min()), 4),
        "fautifs": [{"phi": meta[i][0], "r": meta[i][1], "rang_dans_la_pile_cm": meta[i][2],
                     "beta_deg": [float(betas[pocket_bad[:, i]].min()), float(betas[pocket_bad[:, i]].max())],
                     "peau_min_cm": round(float(pocket_wmin[:, i].min()), 4)} for i in pts]}
    print("coupe_poche", {k: v for k, v in res["coupe_poche"].items() if k != "fautifs"})
    for f in res["coupe_poche"]["fautifs"]:
        print("  ", f)
    # (ii) physical cut: blade k at flexion theta occupies gamma in [g0 + dk ; g0 + dk + L], forearm side only
    g0 = -math.ceil(Pdeg / GS) * GS
    nL = math.ceil(Ldeg / GS)
    gam_all = np.round(np.arange(g0 - 4.0, g0 + nL * GS + 142.0 + 1e-9, GS), 4)
    side = np.stack([g.cyl_coords(g.rot_k(X0, gm))[0] >= sc.LAM_EDGE - 1e-9 for gm in gam_all])

    def gid(gm):
        return np.rint((gm - gam_all[0]) / GS).astype(int)
    blade_wmin = np.full(len(X0), np.inf)
    blade_bad = []
    for th in a2_b.THETAS1:
        for k in range(1, a2_b.N + 1):
            dk = (th - a2_b.THETA0) * k / a2_b.N
            gg = np.round(g0 + dk + np.arange(nL + 1) * GS, 4)
            sd = side[gid(gg)]
            ip = pid(gg - th)
            inn = ing[ip] & sd
            ww = np.where(inn, np.nan_to_num(w[ip], nan=-9.0), np.inf)
            blade_wmin = np.minimum(blade_wmin, ww.min(0))
            if (ww < SKIN).any():
                blade_bad.append({"flexion_deg": float(th), "lame": k, "points": int((ww < SKIN).sum()),
                                  "peau_min_cm": round(float(ww.min()), 4)})
    res["coupe_lames"] = {"peau_min_cm": round(float(blade_wmin.min()), 4),
                          "positions_fautives": blade_bad[:40], "nb_positions_fautives": len(blade_bad)}
    print("coupe_lames", res["coupe_lames"]["peau_min_cm"], len(blade_bad), blade_bad[:8])
    # ------------------------------------------------------------------ 3. corridor with BOTH conditions, continuously
    # a mouth point (lambda 0.90, phi, r) belongs to the pocket for beta in [0 ; bmax]; at flexion theta it sits in the
    # arm frame at psi = -beta - theta. Arm-skin top = last r (from r_bas) whose every psi in [-bmax - 145 ; 1] is
    # outside bras.L or >= SKIN under the arm skin.
    psi_p = np.round(np.arange(-bmax - 145.0, 1.0 + 1e-9, GS), 4)
    both = []
    for r0 in rows:
        j = int(round((r0["phi"] - G.phis[0]) / sc.DPHI))
        rf = np.round(np.arange(r0["r_bas"], r0["r_haut"] + 1e-9, FINE), 4)
        X = g.ray_points(np.full(len(rf), sc.LAM_EDGE), np.full(len(rf), G.phis[j]), rf)
        badr = np.zeros(len(rf), bool)
        wmin = np.full(len(rf), np.inf)
        for ps in psi_p:
            Y = g.rot_k(X, ps)
            inn = gab(Y, h)
            if not inn.any():
                continue
            ww = Gs.wide_lookup(*g.cyl_coords(g.rot_k(Y, th_ref)), "w_sil")
            ww = np.where(inn, np.nan_to_num(ww, nan=-9.0), np.inf)
            wmin = np.minimum(wmin, ww)
            badr |= ww < SKIN
        kb = np.nonzero(badr)[0]
        top = rf[kb[0] - 1] if len(kb) and kb[0] > 0 else (None if len(kb) else rf[-1])
        H2 = round(float(top - rf[0]), 4) if top is not None else 0.0
        both.append({"phi": r0["phi"], "dans_les_24": r0["dans_les_24"], "r_bas": r0["r_bas"],
                     "r_haut_silhouette": r0["r_haut"], "r_haut_peau_bras_moins_0_05": None if top is None else float(top),
                     "hauteur_silhouette_cm": r0["hauteur_cm"], "hauteur_deux_conditions_cm": H2,
                     "limite_haute": "peau du bras - 0,05" if len(kb) else "silhouette avant-bras",
                     "peau_bras_au_r_haut_silhouette_cm": round(float(wmin[-1]), 4),
                     "deficit_pile_cm": round(max(0.0, a2_b.stack("carbone") - H2), 4),
                     "deficit_pile_dr_cm": round(max(0.0, need - H2), 4),
                     "deficit_cible_cm": round(max(0.0, need + TARGET_MARGIN - H2), 4)})
    s24 = [b for b in both if b["dans_les_24"]]
    res["couloir_deux_conditions"] = {
        "rayons": both,
        "hauteur_min_41_cm": min(b["hauteur_deux_conditions_cm"] for b in both),
        "hauteur_min_24_cm": min(b["hauteur_deux_conditions_cm"] for b in s24),
        "rayons_limites_par_la_peau_du_bras": [b["phi"] for b in both if b["limite_haute"].startswith("peau")],
        "deficit_max_pile_sans_dr_41_cm": max(b["deficit_pile_cm"] for b in both),
        "rayons_ou_la_pile_sans_dr_ne_loge_plus": [b["phi"] for b in both if b["deficit_pile_cm"] > 0],
        "deficit_max_pile_dr_24_cm": max(b["deficit_pile_dr_cm"] for b in s24),
        "deficit_max_cible_24_cm": max(b["deficit_cible_cm"] for b in s24)}
    print("deux conditions", {k: v for k, v in res["couloir_deux_conditions"].items() if k != "rayons"})
    for b in both:
        print("  ", b)
    np.savez_compressed(Path(a.sortie).parent.parent.parent / "retouche_tables.npz", psi=psi, ing=ing, w=w,
                        X0=X0, betas=betas, pocket_bad=pocket_bad)
    Path(a.sortie, "retouche.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), "utf-8")


if __name__ == "__main__":
    main()
