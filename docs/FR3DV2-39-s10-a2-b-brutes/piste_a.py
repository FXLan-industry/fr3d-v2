"""FR3DV2-39 sector 10, track (a): a pocket that goes AROUND the B3 lateral cheek — offset along lambda past the cheek
(decalage), or lifted over it (encoche). Where it can sit, at what cost in useful length, does the blade travel follow
from -1 to 145 deg, margin gained, flexion max, volume touched. Nothing is applied.

    python docs/FR3DV2-39-s10-piste-a-brutes/piste_a.py --grille <out>/grille_s10.npz --sortie docs/FR3DV2-39-s10-piste-a-brutes

Blades: the hybrid's blades turn about the hinge axis omega (hybride sect. 2.2): relative to the forearm, a blade moves by
a rotation about omega, +alpha towards the mouth (the arm side). The outer blade follows the arm: alpha = theta - theta0
(theta0 = 3 deg, angle of the smallest edge-to-edge distance at sector 10, where the stack is fully retracted).
The cheek is a solid of revolution about omega: its distance to a blade point never changes along the travel.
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

import s10_commun as sc  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402

THETA0 = 3.0
TOL_OS = 0.05      # a blade point counts as INSIDE the forearm bone only deeper than one radial step
N = 4


def depth_of(nom):
    return sc.ceil_step(sc.DEPTHS[nom])


def P_of(nom, ch, TH):
    o = sc.SCEN["impression" if nom.startswith("impression") else "carbone"]["o"]
    return float(np.ceil(round(sc.P_required(ch, TH, N, o, 135.0) / 0.05, 6)) * 0.05)


class Env:
    def __init__(self, g, G):
        self.g, self.G = g, G
        self.others = [v for v in G.voisins if v != "bras.L"]

    def forearm_ok(self, X):
        """Inside the silhouette (wide grid), outside the forearm bone (analytic), every other pair margin >= 0.35.
        -> (ok, reason) arrays; NaN lookups (outside the wide grid) count as 'hors grille'."""
        g, G = self.g, self.G
        lam, phi, r = g.cyl_coords(X)
        sil = G.wide_lookup(lam, phi, r, "w_sil")
        bone = g.fa_bone(X, tol=TOL_OS)
        why = np.full(len(X), "", dtype=object)
        why[np.isnan(sil)] = "hors grille"
        why[(sil < 0) & (why == "")] = "hors silhouette"
        why[bone & (why == "")] = "os avant-bras"
        for v in self.others:
            m = G.wide_lookup(lam, phi, r, "w_marge|" + v)
            why[(m < sc.CLEAR) & (why == "")] = "voisin " + v
        return why == "", why


def band_points(g, G, lam0, lam1, depth):
    """PR #51 band on the fine grid rays, lam0 -> lam1, over the bone (r_os from the Blender forearm field)."""
    pts, meta = [], []
    for la in np.round(np.arange(lam0, lam1 + 1e-9, 0.05), 4):
        for ph in G.phis:
            i, j = G.idx(la, ph)
            i0 = G.r_os(i, j)
            if i0 is None:
                continue
            rb = G.rs[i0]
            for rr in np.arange(rb + sc.STEP, rb + depth + 1e-9, sc.STEP):
                pts.append((la, ph, rr))
                meta.append(rb)
    P = np.array(pts)
    return g.ray_points(P[:, 0], P[:, 1], P[:, 2]), P, np.array(meta)


def in_band(g, G, X, lam0, lam1, depth):
    return G.in_band(g, X, lam0, lam1, depth)


def course(g, G, E, X, alphas, sub=3, th_step=5.0):
    """Rotate the retracted stack towards the mouth (+alpha about omega). For each alpha, the stack points still on the
    forearm side (lambda >= 0.90) must be where a forearm pocket may be: inside the silhouette, outside the forearm bone,
    other pair margins >= 0.35, >= 0.35 from the cheek (exact, revolution) and from the other arm pieces at every
    flexion (sampled every th_step deg). First alpha where this fails = the blades leave their possible housing.
    Points are subsampled (1 in sub)."""
    Xs = X[::sub]
    thc = np.round(np.concatenate([np.arange(-1.0, 145.0, th_step), [145.0]]), 4)
    first_bad, out_all, rows = None, None, []
    for al in alphas:
        Y = g.rot_k(Xs, al)
        lam, phi, r = g.cyl_coords(Y)
        side = lam >= sc.LAM_EDGE
        if not side.any():
            out_all = float(al)
            break
        Ys = Y[side]
        okf, why = E.forearm_ok(Ys)
        ca, wa = sc.arm_clearance_analytic(g, Ys, thetas=thc)
        bad = (~okf) | (ca < sc.CLEAR)
        if bad.any() and first_bad is None:
            w_ = set(why[~okf].tolist()) | {"os bras.L : " + x for x in set(wa[ca < sc.CLEAR].tolist())}
            first_bad = {"alpha_deg": float(al), "flexion_deg": round(float(al) + THETA0, 2), "points": int(bad.sum()),
                         "sur": int(len(Ys)), "cause": sorted(w_)}
        if abs(al % 5) < 1e-9:
            rows.append({"alpha_deg": float(al), "flexion_deg": float(al + THETA0), "points_cote_avant_bras": int(side.sum()),
                         "points_interdits": int(bad.sum()), "lambda_moyen": round(float(lam.mean()), 3),
                         "phi_moyen": round(float(phi.mean()), 2), "r_moyen": round(float(r.mean()), 3)})
    return first_bad, out_all, rows


def arm_nodes(e):
    h = e["h_cm"]
    return np.array(sorted(ce.de_rle(e["segments"]["bras.L"]["gabarit"]["plages"])), float) * h, h


def swept_nodes(g, nodes, region, thetas):
    """Arm-frame nodes that some flexion of the grid puts inside the forearm-side region (first angle)."""
    near = np.linalg.norm(nodes - g.O, axis=1) <= 8.0
    idx = np.nonzero(near)[0]
    first = np.full(len(nodes), np.nan)
    for th in thetas:
        X = g.rot_k(nodes[idx], th)          # arm local -> forearm local at flexion th
        hit = region(X) & np.isnan(first[idx])
        first[idx[hit]] = th
    return first


def main():
    pa = argparse.ArgumentParser()
    pa.add_argument("--grille", required=True)
    pa.add_argument("--sortie", required=True)
    a = pa.parse_args()
    g = sc.Geo(RACINE)
    G = sc.Grille(a.grille)
    E = Env(g, G)
    e = json.loads((RACINE / "fr3d/articulations/enveloppes.json").read_text("utf-8"))
    ch, TH = sc.flexmax_table(RACINE / "docs/FR3DV2-39-chiffrage-architectures-brutes/chiffrage.json", 10)
    nodes, h = arm_nodes(e)
    thetas1 = np.round(np.concatenate([np.arange(-1.0, 145.0, 1.0), [145.0]]), 4)
    res = {"base": "main 49600eb", "theta0_deg": THETA0, "n": N, "decalage": {}, "encoche": {}}
    lams, pl, cause = sc.places(G, g, 0.0, 5.0)
    keep = lams >= sc.LAM_EDGE - 1e-9
    prof = {f"{l_:.2f}": {"analytique": float(np.nanmin(pl["analytique"][i])), "champ": float(np.nanmin(pl["champ"][i])),
                          "publie": float(np.nanmin(pl["publie"][i])),
                          "causes": sorted(set(cause["analytique"][i].tolist()))}
            for i, l_ in enumerate(lams) if keep[i]}
    res["place_sur_l_os_par_lambda"] = prof
    alphas = np.round(np.arange(0.0, 142.0 + 1e-9, 0.5), 2)
    # ------------------------------------------------------------------ (a1) decalage along lambda, on the bone
    for nom in ("carbone", "impression", "impression+dr"):
        D = depth_of(nom)
        P = P_of(nom, ch, TH)
        ok_l = [float(l_) for l_, v in prof.items() if v["analytique"] + 1e-9 >= D and v["champ"] + 1e-9 >= D]
        lam_a = min(ok_l)
        # continuous run from lam_a
        run_end = lam_a
        while f"{run_end + 0.05:.2f}" in prof and prof[f"{run_end + 0.05:.2f}"]["analytique"] + 1e-9 >= D \
                and prof[f"{run_end + 0.05:.2f}"]["champ"] + 1e-9 >= D:
            run_end = round(run_end + 0.05, 2)
        lam1 = round(lam_a + P, 2)
        Xs, Ps, _ = band_points(g, G, lam_a, lam1, D)
        s_, rho_ = g.hinge(Xs)
        dj = g.d_joue_lat(Xs)
        # housing = the band from the mouth to the end of the pocket (the passage 0.90 -> lam_a included)
        fh, fo, rows = course(g, G, E, Xs, alphas)
        # passage: the stack's own (s, rho) never meets the cheek; the PASSAGE band (0.90 -> lam_a) does
        Xp, _, _ = band_points(g, G, sc.LAM_EDGE, lam_a - 0.05, D)
        reg = lambda X: in_band(g, G, X, lam_a, lam1, D) & G.in_sil(g, X)  # noqa: E731
        first = swept_nodes(g, nodes, reg, thetas1)
        n_rm = int(np.sum(~np.isnan(first)))
        res["decalage"][nom] = {
            "profondeur_cm": D, "P_requis_135_n4_cm": P, "lambda_premier_loge": lam_a,
            "lambda_fin_de_la_place_continue": run_end,
            "poche_cm": [lam_a, lam1], "longueur_morte_depuis_la_bouche_cm": round(lam_a - sc.LAM_EDGE, 2),
            "passage_0_90_vers_poche": {"points": int(len(Xp)), "sous_2m_de_la_joue": int(np.sum(g.d_joue_lat(Xp) < sc.CLEAR)),
                                         "dispo_min_cm": min(v["analytique"] for l_, v in prof.items()
                                                             if sc.LAM_EDGE - 1e-9 <= float(l_) < lam_a - 1e-9)},
            "pile_dans_la_poche": {"points": int(len(Xs)), "s_cm": [round(float(s_.min()), 3), round(float(s_.max()), 3)],
                                   "rho_cm": [round(float(rho_.min()), 3), round(float(rho_.max()), 3)],
                                   "distance_min_a_la_joue_cm": round(float(dj.min()), 3)},
            "course": {"decrochage": fh, "pile_sortie_par_la_bouche_alpha_deg": fo, "tous_les_5deg": rows},
            "bras_L_noeuds_pris": n_rm, "bras_L_volume_pris_cm3": round(n_rm * h ** 3, 3),
            "bras_L_premiers_angles": sorted(set(np.round(first[~np.isnan(first)], 1).tolist()))[:5],
            "volume_poche_cm3": sc.voxel_volume(np.concatenate([g.rot_k(Xs, b_) for b_ in (0.0, 0.5, 1.0)]))}
        print("decalage", nom, {k: v for k, v in res["decalage"][nom].items() if k != "course"},
              res["decalage"][nom]["course"]["decrochage"], res["decalage"][nom]["course"]["pile_sortie_par_la_bouche_alpha_deg"])
    # ------------------------------------------------------------------ (a2) encoche: over the cheek, a pocket of revolution
    # mouth section at lambda = 0.90: per ray, the run of free space ABOVE the cheek's 2 m zone, up to the silhouette
    i_m = G.idx(sc.LAM_EDGE, G.phis[0])[0]
    Xr = g.ray_points(np.full((len(G.phis), len(G.rs)), sc.LAM_EDGE), np.repeat(G.phis[:, None], len(G.rs), 1),
                      np.repeat(G.rs[None, :], len(G.phis), 0))
    clr, who = sc.arm_clearance_analytic(g, Xr.reshape(-1, 3), thetas=thetas1)
    clr = clr.reshape(Xr.shape[:2])
    section = []
    for j, ph in enumerate(G.phis):
        i0 = G.r_os(i_m, j)
        fa, sil = G.z["fa"][i_m, j], G.z["sil"][i_m, j]
        okr = (fa >= 0) & (sil >= 0) & (clr[j] >= sc.CLEAR) & (G.z["arm_min"][i_m, j] >= sc.CLEAR)
        for v in E.others:
            okr &= G.z["marge|" + v][i_m, j] >= sc.CLEAR
        ks = [k_ for k_ in range(i0 + 1, len(G.rs)) if okr[k_]]
        if not ks:
            section.append({"phi": float(ph), "r_os": float(G.rs[i0]), "libre": None})
            continue
        lo = ks[0]
        hi = lo
        while hi + 1 < len(G.rs) and okr[hi + 1]:
            hi += 1
        section.append({"phi": float(ph), "r_os": float(G.rs[i0]), "r_bas": float(G.rs[lo]), "r_haut": float(G.rs[hi]),
                        "libre_cm": round(float(G.rs[hi] - G.rs[lo]) + sc.STEP, 3),
                        "rehausse_cm": round(float(G.rs[lo] - G.rs[i0]), 3),
                        "silhouette_au_dessus": bool(sil[min(hi + 1, len(G.rs) - 1)] < 0)})
    res["encoche"]["section_bouche"] = section
    lib = [s["libre_cm"] for s in section if s.get("libre_cm") is not None]
    res["encoche"]["section_bouche_resume"] = {"libre_min_cm": min(lib), "libre_max_cm": max(lib),
                                               "rehausse_min_max_cm": [min(s["rehausse_cm"] for s in section if "rehausse_cm" in s),
                                                                       max(s["rehausse_cm"] for s in section if "rehausse_cm" in s)],
                                               "rayons_sans_place": sum(1 for s in section if s.get("libre_cm") is None)}
    for nom in ("carbone", "impression", "impression+dr"):
        D = depth_of(nom)
        P = P_of(nom, ch, TH)
        out = {"profondeur_cm": D, "P_requis_135_n4_cm": P}
        fits = [s for s in section if s.get("libre_cm") is not None and s["libre_cm"] + 1e-9 >= D]
        out["rayons_ou_la_pile_tient_a_la_bouche"] = f"{len(fits)}/{len(section)}"
        out["deficit_a_la_bouche_cm"] = round(max(0.0, D - min(lib)), 3)
        for place_ in ("contre_la_peau", "contre_la_joue"):
            pts = []
            for s in section:
                if s.get("libre_cm") is None:
                    continue
                if place_ == "contre_la_peau":
                    top = s["r_haut"]
                    bot = max(s["r_bas"], top - D + sc.STEP)
                else:
                    bot = s["r_bas"]
                    top = min(s["r_haut"], bot + D - sc.STEP)
                for rr in np.arange(bot, top + 1e-9, sc.STEP):
                    pts.append((s["phi"], rr))
            pts = np.array(pts)
            X0 = g.ray_points(np.full(len(pts), sc.LAM_EDGE), pts[:, 0], pts[:, 1])
            s0, rho0 = g.hinge(X0)
            rho_m = float(np.median(rho0))
            # sweep INTO the forearm (retraction): rotation -beta; stop at the first failure
            beta_max = math.degrees(2.5 / rho_m)
            fail, bstep, arc_ok = None, 0.25, 0.0
            for b in np.round(np.arange(0.0, beta_max + 1e-9, bstep), 2):
                Y = g.rot_k(X0, -b)
                okf, why = E.forearm_ok(Y)
                ca, wa = sc.arm_clearance_analytic(g, Y, thetas=thetas1)
                bad = (~okf) | (ca < sc.CLEAR)
                if bad.any():
                    w_ = set(why[~okf].tolist()) | {"os bras.L : " + x for x in set(wa[ca < sc.CLEAR].tolist())}
                    fail = {"beta_deg": float(b), "arc_cm_rho_median": round(math.radians(b) * rho_m, 3),
                            "points": int(bad.sum()), "sur": int(len(Y)), "cause": sorted(w_)}
                    break
                arc_ok = math.radians(b) * rho_m
            lamY = g.cyl_coords(g.rot_k(X0, -math.degrees(min(arc_ok, P) / rho_m)))[0]
            o = sc.SCEN["impression" if nom.startswith("impression") else "carbone"]["o"]
            fm = sc.flexmax(ch, TH, round(arc_ok, 3), N, o)
            # blades over the travel: blade k at flexion th sits at rot(+ (th - th0) k / n) from the retracted state;
            # physical distance to the arm bone (the blade moves relative to the arm too)
            Xret = g.rot_k(X0, -math.degrees(min(arc_ok, P) / rho_m))
            dmin_phys = np.inf
            for th in thetas1:
                for k_ in range(1, N + 1):
                    Yk = g.rot_k(Xret, max(th - THETA0, -4.0) * k_ / N)
                    lamk = g.cyl_coords(Yk)[0]
                    side = lamk >= sc.LAM_EDGE
                    if side.any():
                        dmin_phys = min(dmin_phys, float(g.d_arm(g.fa_to_arm(Yk[side], th)).min()))
            region_pts = np.concatenate([g.rot_k(X0, -b) for b in np.arange(0.0, math.degrees(min(arc_ok, P) / rho_m) + 1e-9, 0.5)])
            sec_s, sec_rho = s0, rho0
            psi0 = np.degrees(np.arctan2((X0 - g.O) @ np.cross(g.k, g.e1h), (X0 - g.O) @ g.e1h))
            bmax = math.degrees(min(arc_ok, P) / rho_m)

            def region(X, sec_s=sec_s, sec_rho=sec_rho, psi0=psi0, bmax=bmax):
                s, rho = g.hinge(X)
                psi = np.degrees(np.arctan2((X - g.O) @ np.cross(g.k, g.e1h), (X - g.O) @ g.e1h))
                d2 = (s[:, None] - sec_s[None, :]) ** 2 + (rho[:, None] - sec_rho[None, :]) ** 2
                jn = d2.argmin(1)
                close = d2[np.arange(len(X)), jn] <= 2 * 0.05 ** 2
                dpsi = (psi0[jn] - psi + 540.0) % 360.0 - 180.0   # rotation -beta = psi decreases? measured below
                return close & (dpsi >= -0.25) & (dpsi <= bmax + 0.25)
            # orientation check of psi under rot_k(-b)
            t_ = g.rot_k(X0[:1], -10.0)
            dpsi_t = float(((psi0[0] - np.degrees(np.arctan2((t_ - g.O) @ np.cross(g.k, g.e1h), (t_ - g.O) @ g.e1h))[0])
                            + 540.0) % 360.0 - 180.0)
            first = swept_nodes(g, nodes, region, thetas1)
            n_rm = int(np.sum(~np.isnan(first)))
            out[place_] = {"points_section": int(len(X0)), "rho_median_cm": round(rho_m, 3),
                           "s_cm": [round(float(s0.min()), 3), round(float(s0.max()), 3)],
                           "rho_cm": [round(float(rho0.min()), 3), round(float(rho0.max()), 3)],
                           "longueur_utile_cm": round(arc_ok, 3), "blocage": fail,
                           "poche_tient_P": bool(arc_ok + 1e-9 >= P),
                           "lambda_atteint_par_la_poche_P": [round(float(lamY.min()), 3), round(float(lamY.max()), 3)],
                           "flexion_max_deg": fm, "dist_min_physique_lames_os_bras_cm": round(dmin_phys, 3),
                           "bras_L_noeuds_pris": n_rm, "bras_L_volume_pris_cm3": round(n_rm * h ** 3, 3),
                           "bras_L_premiers_angles": sorted(set(np.round(first[~np.isnan(first)], 1).tolist()))[:5],
                           "volume_poche_cm3": sc.voxel_volume(region_pts),
                           "controle_sens_psi_deg": round(dpsi_t, 3)}
            print("encoche", nom, place_, {k: v for k, v in out[place_].items()})
        res["encoche"][nom] = out
    # PR #51 node reproduction (method check): full band 0.90 -> 2.90 at 1.10, published nodes taken = 8
    reg51 = lambda X: in_band(g, G, X, 0.90, 2.90, 1.10) & G.in_sil(g, X)  # noqa: E731
    f51 = swept_nodes(g, nodes, reg51, thetas1)
    res["controle_noeuds_pr51"] = {"noeuds": int(np.sum(~np.isnan(f51))), "pr51": 8,
                                   "liste": np.rint(nodes[~np.isnan(f51)] / h).astype(int).tolist()}
    print("controle noeuds PR51", res["controle_noeuds_pr51"])
    res["grille"] = {"fichier": Path(a.grille).name, "sha256": hashlib.sha256(Path(a.grille).read_bytes()).hexdigest()}
    Path(a.sortie, "piste_a.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), "utf-8")


if __name__ == "__main__":
    main()
