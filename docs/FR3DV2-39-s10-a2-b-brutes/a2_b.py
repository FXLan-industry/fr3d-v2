"""FR3DV2-39 sector 10 — the retained combination (Pepper 14/12/2026): (a2) notch over the B3 lateral cheek + (b) blades
shortened to the carbon bound P = 1.45 cm (n = 4). Carbon is the reference. Measures, nothing applied:

  1. flexion max of the combination (hybrid rule at P = 1.45, n = 4, AND every blade position checked at every degree);
  2. minimal clearance blades / arm bone over the whole travel (-1 -> 145 deg), whole blades (length explicit);
  3. residual deficit at the mouth in carbon, with and without delta r, exact stack and 0.05-grid stack, where;
  4. same in print (information only);
  5. arm outer skin unchanged: the bras.L nodes ceded to the forearm, mapped to the silhouette, depth under the skin,
     and the bras.L skin-node set before / after;
  6. cheek, stop and hinge intact: b3_coude.py unchanged, pocket and blades vs every B3 piece, stops recomputed.

    python docs/FR3DV2-39-s10-a2-b-brutes/a2_b.py --grille <out>/grille_s10.npz --sortie docs/FR3DV2-39-s10-a2-b-brutes

Grid: grille_s10.npz exported by grille_s10.py of track (a) (Blender 4.5.9), identified by its sha256 (same file as
piste_a.json). s10_commun.py and piste_a.py are byte copies of track (a) (branch fr3dv2-39-s10-piste-a, 9df8054).

Blade model (track (a) kinematics, kept for comparability): the notch section S at the mouth (lambda 0.90) is a solid of
revolution about omega; a blade is S swept over an angle. Fully retracted (theta0 = 3 deg) blade k occupies
[-P ; -P + Lb] (arc at the median rho of S: P = pocket length, Lb = blade length (d_max + o)/n + o); at flexion theta it
is rotated by delta_k = (theta - theta0) k / n (outer blade k = n follows the arm). In the arm frame a forearm point
rotated by gamma sits at rot(gamma - theta): arm clearances only depend on gamma - theta, precomputed on a 0.25 deg grid.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[1]
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(RACINE))

import numpy as np  # noqa: E402

import piste_a as pa  # noqa: E402
import s10_commun as sc  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402

N = 4
THETA0 = pa.THETA0
GSTEP = 0.25                     # angular grid of the sweep (deg)
P_B = 1.45                       # track (b): carbon bound at n = 4 for 135 deg (critical 1.4086)
P_B_IMP = 1.60                   # track (b): print bound (information)
THETAS1 = np.round(np.concatenate([np.arange(-1.0, 145.0, 1.0), [145.0]]), 4)


def stack(scen, n=N):
    s = sc.SCEN[scen]
    return round(n * s["t"] + (n + 1) * s["g"], 4)


def blade_len(ch, TH, o, theta_max, n=N):
    sub = ch[:, : int(np.where(TH == theta_max)[0][0]) + 1]
    return float((sub.max() + o) / n + o)


def mouth_section(g, G, E):
    """Track (a) mouth section, per ray: free run above the cheek's 2 m zone up to the silhouette, plus what limits it
    below (r_bas - one step) and above (r_haut + one step)."""
    i_m = G.idx(sc.LAM_EDGE, G.phis[0])[0]
    Xr = g.ray_points(np.full((len(G.phis), len(G.rs)), sc.LAM_EDGE), np.repeat(G.phis[:, None], len(G.rs), 1),
                      np.repeat(G.rs[None, :], len(G.phis), 0))
    clr, who = sc.arm_clearance_analytic(g, Xr.reshape(-1, 3), thetas=THETAS1)
    clr, who = clr.reshape(Xr.shape[:2]), who.reshape(Xr.shape[:2])
    dj = g.d_joue_lat(Xr.reshape(-1, 3)).reshape(Xr.shape[:2])
    out = []
    for j, ph in enumerate(G.phis):
        i0 = G.r_os(i_m, j)
        fa, sil = G.z["fa"][i_m, j], G.z["sil"][i_m, j]
        tests = {"os avant-bras": fa >= 0, "silhouette": sil >= 0, "champ os bras.L": G.z["arm_min"][i_m, j] >= sc.CLEAR}
        for v in E.others:
            tests["voisin " + v] = G.z["marge|" + v][i_m, j] >= sc.CLEAR
        ana = clr[j] >= sc.CLEAR
        okr = ana.copy()
        for t in tests.values():
            okr &= t
        ks = [k_ for k_ in range(i0 + 1, len(G.rs)) if okr[k_]]
        if not ks:
            out.append({"phi": float(ph), "r_os": float(G.rs[i0]), "libre_cm": None})
            continue
        lo = hi = ks[0]
        while hi + 1 < len(G.rs) and okr[hi + 1]:
            hi += 1

        def why(m):
            w = [k for k, t in tests.items() if not t[m]]
            if not ana[m]:
                w.append("os bras.L : " + str(who[j][m]))
            return w
        out.append({"phi": float(ph), "r_os": float(G.rs[i0]), "r_bas": float(G.rs[lo]), "r_haut": float(G.rs[hi]),
                    "libre_cm": round(float(G.rs[hi] - G.rs[lo]) + sc.STEP, 3),
                    "rehausse_cm": round(float(G.rs[lo] - G.rs[i0]), 3),
                    "limite_basse": why(lo - 1), "distance_joue_sous_r_bas_cm": round(float(dj[j][lo - 1]), 3),
                    "limite_haute": why(hi + 1) if hi + 1 < len(G.rs) else ["fin de grille"]})
    return out


def deficit_table(section, depths):
    lib = [s for s in section if s.get("libre_cm") is not None]
    mn = min(s["libre_cm"] for s in lib)
    res = {}
    for nom, D in depths.items():
        bad = [s for s in lib if s["libre_cm"] + 1e-9 < D]
        worst = min(lib, key=lambda s: s["libre_cm"])
        res[nom] = {"pile_cm": D, "rayons_ou_elle_tient": f"{len(lib) - len(bad)}/{len(section)}",
                    "deficit_cm": round(max(0.0, D - mn), 3), "marge_cm": round(mn - D, 3),
                    "rayons_en_deficit_phi": [s["phi"] for s in bad],
                    "pire_rayon": {"phi": worst["phi"], "libre_cm": worst["libre_cm"], "r_bas": worst["r_bas"],
                                   "r_haut": worst["r_haut"], "limite_basse": worst["limite_basse"],
                                   "limite_haute": worst["limite_haute"]}}
    return res


def section_points(g, section, D, place):
    pts = []
    for s in section:
        if s.get("libre_cm") is None:
            continue
        if place == "contre_la_peau":
            top = s["r_haut"]
            bot = max(s["r_bas"], top - D + sc.STEP)
        else:
            bot = s["r_bas"]
            top = min(s["r_haut"], bot + D - sc.STEP)
        for rr in np.arange(bot, top + 1e-9, sc.STEP):
            pts.append((s["phi"], rr))
    pts = np.array(pts)
    return g.ray_points(np.full(len(pts), sc.LAM_EDGE), pts[:, 0], pts[:, 1])


def gidx(x):
    return int(round(x / GSTEP))


def travel(g, G, E, X0, P, Lb, rho_m):
    """Blades over -1 -> 145 deg. Returns per-theta minima and the first failing theta (forearm-side admissibility)."""
    Pdeg, Ldeg = math.degrees(P / rho_m), math.degrees(Lb / rho_m)
    g_lo = -math.ceil(Pdeg / GSTEP) * GSTEP + min(THETAS1[0] - THETA0, 0.0)     # deepest reach (theta = -1, k = n)
    g_hi = -math.ceil(Pdeg / GSTEP) * GSTEP + math.ceil(Ldeg / GSTEP) * GSTEP + (THETAS1[-1] - THETA0)
    gam = np.round(np.arange(g_lo, g_hi + 1e-9, GSTEP), 4)
    # forearm-frame quantities per (gamma, point)
    lamF = np.stack([g.cyl_coords(g.rot_k(X0, b))[0] for b in gam])                 # (G, Np)
    side = lamF >= sc.LAM_EDGE - 1e-9
    # static admissibility of every forearm-side position (pocket rule of track (a))
    Xs = np.concatenate([g.rot_k(X0, b) for b in gam])
    sflat = side.ravel()
    okf = np.ones(len(Xs), bool)
    why = np.full(len(Xs), "", dtype=object)
    okk, w1 = E.forearm_ok(Xs[sflat])
    ca, wa = sc.arm_clearance_analytic(g, Xs[sflat], thetas=THETAS1)
    okf_s = okk & (ca >= sc.CLEAR)
    w1 = np.where(ca < sc.CLEAR, np.array(["os bras.L : " + x for x in wa], dtype=object), w1)
    okf[sflat], why[sflat] = okf_s, w1
    okf, why = okf.reshape(side.shape), why.reshape(side.shape)
    # physical arm-bone distance: depends on psi = gamma - theta only
    psi = np.round(np.arange(g_lo - THETAS1[-1], g_hi - THETAS1[0] + 1e-9, GSTEP), 4)
    dA = np.empty((len(psi), len(X0)))
    dAp = {}
    for a_, ps in enumerate(psi):
        m, det = g.d_arm(g.rot_k(X0, ps), detail=True)
        dA[a_] = m
        for nme, v in det.items():
            dAp.setdefault(nme, np.empty((len(psi), len(X0))))[a_] = v
    rows, first_bad = [], None
    best = {"cote_avant_bras": (np.inf, None), "lame_entiere": (np.inf, None)}
    best_piece = {}
    i_lo_P = gidx(-math.ceil(Pdeg / GSTEP) * GSTEP)
    nL = math.ceil(Ldeg / GSTEP)
    for th in THETAS1:
        row = {"flexion_deg": float(th), "min_cote_avant_bras_cm": np.inf, "min_lame_entiere_cm": np.inf, "interdits": 0}
        for k in range(1, N + 1):
            dk = (th - THETA0) * k / N
            a0 = i_lo_P + gidx(dk) - gidx(g_lo)
            ia = np.arange(a0, a0 + nL + 1)                         # gamma indices of blade k
            ip = ia + gidx(g_lo) - gidx(th) - gidx(psi[0])          # psi indices (gamma - theta)
            d = dA[ip]
            sd = side[ia]
            row["min_lame_entiere_cm"] = min(row["min_lame_entiere_cm"], float(d.min()))
            if sd.any():
                row["min_cote_avant_bras_cm"] = min(row["min_cote_avant_bras_cm"], float(d[sd].min()))
                for nme, arr in dAp.items():
                    best_piece[nme] = min(best_piece.get(nme, np.inf), float(arr[ip][sd].min()))
            bad = sd & ~okf[ia]
            row["interdits"] += int(bad.sum())
            if bad.any() and first_bad is None:
                first_bad = {"flexion_deg": float(th), "lame": k, "points": int(bad.sum()),
                             "cause": sorted(set(why[ia][bad].tolist()))}
        for key, col in (("cote_avant_bras", "min_cote_avant_bras_cm"), ("lame_entiere", "min_lame_entiere_cm")):
            if row[col] < best[key][0]:
                best[key] = (row[col], float(th))
        rows.append(row)
    pocket_ok = bool(okf[side].all())
    return {"P_cm": P, "longueur_lame_cm": round(Lb, 4), "rho_median_cm": round(rho_m, 3),
            "P_deg": round(Pdeg, 3), "lame_deg": round(Ldeg, 3), "balayage_gamma_deg": [float(gam[0]), float(gam[-1])],
            "positions_cote_avant_bras_toutes_admissibles": pocket_ok,
            "premier_echec": first_bad,
            "degagement_min_cote_avant_bras_cm": round(best["cote_avant_bras"][0], 3),
            "a_la_flexion_deg": best["cote_avant_bras"][1],
            "degagement_min_lame_entiere_cm": round(best["lame_entiere"][0], 3),
            "lame_entiere_a_la_flexion_deg": best["lame_entiere"][1],
            "degagement_min_par_piece_bras_cm": {k: round(v, 3) for k, v in sorted(best_piece.items())},
            "tous_les_5deg": [{k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}
                              for r in rows if abs(r["flexion_deg"] % 5) < 1e-9 or r["flexion_deg"] in (-1.0, 3.0, 145.0)]}


def pocket_region_fn(g, X0, bmax):
    s0, rho0 = g.hinge(X0)
    psi0 = np.degrees(np.arctan2((X0 - g.O) @ np.cross(g.k, g.e1h), (X0 - g.O) @ g.e1h))

    def region(X):
        s, rho = g.hinge(X)
        ps = np.degrees(np.arctan2((X - g.O) @ np.cross(g.k, g.e1h), (X - g.O) @ g.e1h))
        d2 = (s[:, None] - s0[None, :]) ** 2 + (rho[:, None] - rho0[None, :]) ** 2
        jn = d2.argmin(1)
        close = d2[np.arange(len(X)), jn] <= 2 * 0.05 ** 2
        dpsi = (psi0[jn] - ps + 540.0) % 360.0 - 180.0
        return close & (dpsi >= -0.25) & (dpsi <= bmax + 0.25)
    return region


def pocket_vs_b3(g, X0, b_lo, b_hi, G):
    """Pocket = S rotated by -beta, beta in [b_lo, b_hi] (into the forearm). Min distance to every B3 piece: arm pieces
    over every flexion (1 deg), forearm pieces static; min silhouette field over the pocket."""
    Xp = np.concatenate([g.rot_k(X0, -b) for b in np.arange(b_lo, b_hi + 1e-9, 0.25)])
    arm = {}
    for th in THETAS1:
        _, det = g.d_arm(g.fa_to_arm(Xp, th), detail=True)
        for nme, v in det.items():
            arm[nme] = min(arm.get(nme, np.inf), float(v.min()))
    p = g.p
    fa = {"tenon": g._seg_dist(Xp, g.O, g.k, -p.largeur_tenon / 2, p.largeur_tenon / 2, g.ral, p.rayon_tenon),
          "fut_avant_bras": g._seg_dist(Xp, g.O, g.f, g.ral + 0.25, g.L_ab, 0.0, p.rayon_fut_avant_bras),
          "bec": g._seg_dist(Xp, g.O, g.bec_dir, g.ral + 0.25, g.dp, 0.0, p.rayon_bec)}
    lam, phi, r = g.cyl_coords(Xp)
    sil = G.wide_lookup(lam, phi, r, "w_sil")
    return {"points": int(len(Xp)), "volume_cm3": sc.voxel_volume(Xp),
            "dist_min_pieces_bras_toutes_flexions_cm": {k: round(v, 3) for k, v in sorted(arm.items())},
            "dist_min_pieces_avant_bras_cm": {k: round(float(v.min()), 3) for k, v in fa.items()},
            "silhouette_champ_min_cm": round(float(np.nanmin(sil)), 3),
            "points_hors_grille_large": int(np.isnan(sil).sum())}


def stops(g):
    """Analytic stops of the B3 hinge: flexion = forearm shaft on the bridge; extension = beak on the bridge."""
    p = g.p
    pont = (g.O + g.e1h * g.dp, g.k, -g.j1, g.j1, 0.0, p.rayon_pont)
    def gap(th, axis, r_cyl, t1):
        pts = g.O + np.outer(np.linspace(g.ral + 0.25, t1, 4001), axis)
        Y = g.fa_to_arm(pts, th)
        return float(g._seg_dist(Y, *pont).min() - r_cyl)
    th_f = None
    for th in np.round(np.arange(140.0, 150.0 + 1e-9, 0.01), 2):
        if gap(th, g.f, p.rayon_fut_avant_bras, g.L_ab) <= 1e-6:
            th_f = float(th)
            break
    th_e = None
    for th in np.round(np.arange(5.0, -5.0 - 1e-9, -0.01), 2):
        if gap(th, g.bec_dir, p.rayon_bec, g.dp) <= 1e-6:
            th_e = float(th)
            break
    return {"butee_flexion_contact_fut_pont_deg": th_f, "butee_flexion_parametre_deg": p.butee_flexion_deg,
            "butee_extension_contact_bec_pont_deg": th_e, "butee_extension_parametre_deg": -p.butee_extension_deg,
            "jeu_fut_pont_a_145_cm": round(gap(145.0, g.f, p.rayon_fut_avant_bras, g.L_ab), 4),
            "jeu_fut_pont_a_144_cm": round(gap(144.0, g.f, p.rayon_fut_avant_bras, g.L_ab), 4)}


def skin_proof(e, nodes_idx_sets):
    """Ceded bras.L nodes (bone-rest frame, h-grid) -> silhouette frame by the bras.L reference pose (as
    fr3d.checks.enveloppes.controle_silhouette). Depth under the skin = distance to the nearest NON-silhouette node centre.
    Skin nodes of bras.L = gabarit nodes whose image has a non-silhouette node among its 8 surrounding nodes (the cell
    test of controle_silhouette) or within one more mesh. Before / after the cession: set and sha256."""
    h = e["h_cm"]
    sil = ce.de_rle(e["silhouette"]["plages"])
    M = np.array(e["segments"]["bras.L"]["pose_reference"], float)
    gab = ce.de_rle(e["segments"]["bras.L"]["gabarit"]["plages"])

    def img(n):
        return M[:3, :3] @ (np.array(n, float) * h) + M[:3, 3]
    R = 12
    off = np.array([(a, b, c) for a in range(-R, R + 1) for b in range(-R, R + 1) for c in range(-R, R + 1)])
    offd = np.linalg.norm(off, axis=1) * h
    order = np.argsort(offd)
    off, offd = off[order], offd[order]

    def depth(p):
        f = np.floor(p / h).astype(int)
        best = np.inf
        for o_, d_ in zip(off, offd):
            if d_ - h * math.sqrt(3) > best:
                break
            q = tuple(f + o_)
            if q not in sil:
                best = min(best, float(np.linalg.norm(p - np.array(q) * h)))
        return best

    def is_skin(n):
        f = np.floor(img(n) / h).astype(int)
        return any((f[0] + a, f[1] + b, f[2] + c) not in sil for a in (-1, 0, 1, 2) for b in (-1, 0, 1, 2)
                   for c in (-1, 0, 1, 2))
    skin = {n for n in gab if is_skin(n)}

    def sha(sset):
        return hashlib.sha256(json.dumps(sorted(sset)).encode()).hexdigest()
    out = {"gabarit_bras_L_noeuds": len(gab), "noeuds_de_peau_bras_L": len(skin), "sha256_peau_avant": sha(skin),
           "regle_peau": "image (pose de reference bras.L) a moins d'une maille + 1 d'un noeud hors silhouette"}
    for nom, ced in nodes_idx_sets.items():
        ced = {tuple(int(v) for v in n) for n in ced}
        after = gab - ced
        skin_after = {n for n in after if is_skin(n)}
        deps = sorted((round(depth(img(n)), 3), list(n)) for n in ced)
        inter = ced & skin
        out[nom] = {"noeuds_cedes": len(ced), "tous_dans_le_gabarit": ced <= gab,
                    "noeuds_cedes_dans_la_peau": len(inter),
                    "noeuds_de_peau_apres": len(skin_after), "sha256_peau_apres": sha(skin_after),
                    "peau_identique": skin_after == skin,
                    "profondeur_sous_la_peau_min_cm": deps[0][0], "profondeur_sous_la_peau_max_cm": deps[-1][0],
                    "profondeur_par_noeud": deps,
                    # rule of fr3d.checks.enveloppes.controle_silhouette (one of the 8 surrounding nodes in the silhouette)
                    "controle_silhouette_regle_du_depot": all(any(
                        (int(np.floor(img(n)[0] / h)) + a, int(np.floor(img(n)[1] / h)) + b,
                         int(np.floor(img(n)[2] / h)) + c) in sil for a in (0, 1) for b in (0, 1) for c in (0, 1))
                        for n in ced),
                    # stricter: all 8 surrounding nodes in the silhouette (= the node cell is entirely inside the skin)
                    "cellule_entierement_sous_la_peau": sum(all(
                        (int(np.floor(img(n)[0] / h)) + a, int(np.floor(img(n)[1] / h)) + b,
                         int(np.floor(img(n)[2] / h)) + c) in sil for a in (0, 1) for b in (0, 1) for c in (0, 1))
                        for n in ced)}
    return out


def git_blob(path):
    try:
        main_ = subprocess.run(["git", "-C", str(RACINE), "rev-parse", f"49600eb:{path}"], capture_output=True,
                               text=True).stdout.strip()
        here = subprocess.run(["git", "-C", str(RACINE), "hash-object", path], capture_output=True, text=True,
                              cwd=str(RACINE)).stdout.strip()
        return {"main_49600eb": main_, "branche": here, "identique": bool(main_) and main_ == here}
    except OSError as ex:
        return {"erreur": str(ex)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--grille", required=True)
    ap.add_argument("--sortie", required=True)
    a = ap.parse_args()
    g = sc.Geo(RACINE)
    G = sc.Grille(a.grille)
    E = pa.Env(g, G)
    e = json.loads((RACINE / "fr3d/articulations/enveloppes.json").read_text("utf-8"))
    ch, TH = sc.flexmax_table(RACINE / "docs/FR3DV2-39-chiffrage-architectures-brutes/chiffrage.json", 10)
    nodes, h = pa.arm_nodes(e)
    oC, oI = sc.SCEN["carbone"]["o"], sc.SCEN["impression"]["o"]
    res = {"base": "main 49600eb", "combinaison": "(a2) encoche + (b) lames a P = 1,45 cm (carbone), n = 4",
           "grille": {"fichier": Path(a.grille).name, "sha256": hashlib.sha256(Path(a.grille).read_bytes()).hexdigest()}}
    # ---------------------------------------------------------------- (b) rule at P = 1.45 / 1.60
    regle = {}
    for nom, P, o in (("carbone", P_B, oC), ("impression", P_B_IMP, oI)):
        regle[nom] = {"P_cm": P, "o_cm": round(o, 4), "P_critique_135_cm": round(sc.P_required(ch, TH, N, o, 135.0), 4),
                      "P_critique_145_cm": round(sc.P_required(ch, TH, N, o, 145.0), 4),
                      "flexion_max_regle_deg": sc.flexmax(ch, TH, P, N, o),
                      "flexion_max_regle_P_moins_0_05_deg": sc.flexmax(ch, TH, round(P - 0.05, 2), N, o),
                      "longueur_lame_135_cm": round(blade_len(ch, TH, o, 135.0), 4),
                      "longueur_lame_145_cm": round(blade_len(ch, TH, o, 145.0), 4),
                      "pile_cm": stack(nom), "d_min_cm": round(float(ch.min()), 4)}
    res["regle_lames"] = regle
    # ---------------------------------------------------------------- mouth section and deficits (points 3, 4)
    section = mouth_section(g, G, E)
    res["section_bouche"] = section
    dC, dI = stack("carbone"), stack("impression")
    depths = {"carbone (pile exacte)": dC, "carbone (pile grille 0,05)": sc.ceil_step(dC),
              "carbone + dr (exacte)": round(dC + sc.DR10, 4), "carbone + dr (grille 0,05)": sc.ceil_step(dC + sc.DR10),
              "impression (exacte)": dI, "impression (grille 0,05)": sc.ceil_step(dI),
              "impression + dr (exacte)": round(dI + sc.DR10, 4),
              "impression + dr (grille 0,05)": sc.ceil_step(dI + sc.DR10)}
    res["deficits_bouche"] = deficit_table(section, depths)
    # what n would the carbon + dr stack need to fit at the worst ray (information: n is fixed to 4 by P = 1.45)
    mn = min(s["libre_cm"] for s in section if s.get("libre_cm") is not None)
    res["info_n_pour_loger_carbone_dr"] = {str(n): {"pile_dr_cm": round(stack("carbone", n) + sc.DR10, 3),
                                                    "pile_dr_grille_cm": sc.ceil_step(stack("carbone", n) + sc.DR10),
                                                    "tient_grille": bool(sc.ceil_step(stack("carbone", n) + sc.DR10)
                                                                         <= mn + 1e-9),
                                                    "P_critique_135_cm": round(sc.P_required(ch, TH, n, oC, 135.0), 3)}
                                           for n in (1, 2, 3, 4)}
    # ---------------------------------------------------------------- travel, clearance, nodes, B3 (points 1, 2, 5, 6)
    res["course"] = {}
    ceded = {}
    for place in ("contre_la_joue", "contre_la_peau"):
        D = sc.ceil_step(dC)
        X0 = section_points(g, section, D, place)
        s0, rho0 = g.hinge(X0)
        rho_m = float(np.median(rho0))
        out = {"pile_cm": D, "points_section": int(len(X0)), "s_cm": [round(float(s0.min()), 3), round(float(s0.max()), 3)],
               "rho_cm": [round(float(rho0.min()), 3), round(float(rho0.max()), 3)],
               "distance_min_section_joue_laterale_cm": round(float(g.d_joue_lat(X0).min()), 3)}
        for lbl, Lb in (("lame_145", regle["carbone"]["longueur_lame_145_cm"]),
                        ("lame_135", regle["carbone"]["longueur_lame_135_cm"])):
            out[lbl] = travel(g, G, E, X0, P_B, Lb, rho_m)
        tv = out["lame_145"]
        fm_rule = regle["carbone"]["flexion_max_regle_deg"]
        fail = tv["premier_echec"]
        out["flexion_max_deg"] = min(fm_rule, fail["flexion_deg"] - 1.0) if fail else fm_rule
        Pdeg = math.degrees(P_B / rho_m)
        reach = Pdeg + (THETA0 - THETAS1[0])
        for lbl, bmax in (("poche_P", Pdeg), ("poche_P_plus_course_extension", reach)):
            first = pa.swept_nodes(g, nodes, pocket_region_fn(g, X0, bmax), THETAS1)
            sel = ~np.isnan(first)
            ced = np.rint(nodes[sel] / h).astype(int).tolist()
            ceded[f"{place}/{lbl}"] = ced
            out[lbl] = {"beta_max_deg": round(bmax, 3), "bras_L_noeuds_cedes": int(sel.sum()),
                        "bras_L_volume_cede_cm3": round(int(sel.sum()) * h ** 3, 3),
                        "premiers_angles": sorted(set(np.round(first[sel], 1).tolist()))[:6], "noeuds": ced,
                        "poche_vs_B3": pocket_vs_b3(g, X0, 0.0, bmax, G)}
        res["course"][place] = out
        print(place, {k: v for k, v in out.items() if k not in ("lame_145", "lame_135", "poche_P",
                                                                 "poche_P_plus_course_extension")})
        print("  travel145", {k: v for k, v in tv.items() if k != "tous_les_5deg"})
        print("  nodes", out["poche_P"]["bras_L_noeuds_cedes"], out["poche_P_plus_course_extension"]["bras_L_noeuds_cedes"])
    # ---------------------------------------------------------------- point 5: skin
    res["peau_bras_L"] = skin_proof(e, ceded)
    print("peau", {k: (v if not isinstance(v, dict) else {kk: vv for kk, vv in v.items() if kk != "profondeur_par_noeud"})
                   for k, v in res["peau_bras_L"].items()})
    # ---------------------------------------------------------------- point 6: B3
    import fr3d.articulations.b3_coude as B3
    res["b3"] = {"b3_coude_py": git_blob("fr3d/articulations/b3_coude.py"),
                 "enveloppes_json": git_blob("fr3d/articulations/enveloppes.json"),
                 "controles_propres_L": B3.controles_propres("L"), "butees": stops(g),
                 "params": {k: getattr(B3.PARAMS, k) for k in ("largeur_tenon", "jeu_axial", "epaisseur_joue",
                                                               "rayon_axe", "rayon_tenon", "rayon_pont",
                                                               "butee_flexion_deg", "butee_extension_deg")}}
    print("b3", {k: v for k, v in res["b3"].items() if k != "params"})
    Path(a.sortie, "a2_b.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), "utf-8")
    for k, v in res["deficits_bouche"].items():
        print(k, v["rayons_ou_elle_tient"], "deficit", v["deficit_cm"], "marge", v["marge_cm"], v["pire_rayon"])
    print("regle", regle)


if __name__ == "__main__":
    main()
