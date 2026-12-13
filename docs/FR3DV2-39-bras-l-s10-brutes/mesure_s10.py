"""FR3DV2-39 — free sector 10 of the forearm by carving bras.L: the carve, its measure, its blast radius.

Runs in Blender (imports fr3d/blender/enveloppes.py, whose code is NOT modified) on the cache written by
`enveloppes.py --mode prep` (fields of the 29 sites + silhouette, unchanged code):

    blender -b --factory-startup --python-exit-code 1 --python docs/FR3DV2-39-bras-l-s10-brutes/mesure_s10.py -- \
        --cache <out>/cache --sortie <out> --mode paire --cle "avant_bras.L / bras.L"
    ... --mode analyse

`paire`   : one compression pair of avant_bras.L, its production poses (same levels, same pose lists, same
            admissibility test and projection as the published artefact), margin d_B - d_A min over the poses, on the
            forearm nodes of a window around sector 10 (sectors 7-13, lambda -4..10 cm) -> <out>/paires/<pair>.npz
`analyse` : (1) rebuilds the forearm map cells of the window from those margins and compares them to the published
            map (reproduction check); (2) defines the carve Z (forearm frame, pocket footprint lambda 0.90..2.90,
            phi 213.75..236.25 deg, radial band from the outermost bone point up to the required depth); (3) measures
            the forearm thickness on the pocket footprint before / after; (4) sweeps Z over flexion -1..145 deg into
            the arm frame and removes it from bras.L (published gabarit nodes, published map cells); (5) clearance of
            Z to the arm BONE at every angle (flexion hold at 135..145 deg). -> <out>/mesure_s10.json
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import numpy as np  # noqa: E402

from fr3d.blender import enveloppes as env  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402

R = ce.REGLE
D = R["portee_cm"]
FA, ARM = "avant_bras.L", "bras.L"
K = 10                                     # sector
PHI = (K * 22.5 - 11.25, K * 22.5 + 11.25)  # 213.75 .. 236.25 deg
LAM = (0.90, 2.90)                         # pocket footprint along the forearm axis (deficit note, sect. 1.1)
SEUIL = ce.seuil_fixe()                    # 0.35 cm, membership threshold (unchanged)
CLEAR = SEUIL                              # clearance of the carved pocket to the arm BONE (same 2 m, see doc)
# required depths (deficit.json, sector 10 forearm side, P = 2 cm): pile n.t + (n+1).g, with / without delta r 0.37
DEPTHS = {"carbone": 0.44, "carbone+dr": 0.81, "impression": 0.73, "impression+dr": 1.0989}
DEBUT = time.time()


def journal(msg):
    print(f"[mesure_s10 {time.time() - DEBUT:7.1f} s] {msg}", flush=True)


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--cache", required=True)
    p.add_argument("--sortie", required=True)
    p.add_argument("--mode", required=True, choices=("paire", "analyse"))
    p.add_argument("--cle")
    return p.parse_args(argv)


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


def cyl(X, fr):
    P0, u, e1, e2, _ = fr
    V = X - P0
    lam = V @ u
    a, b = V @ e1, V @ e2
    return lam, np.degrees(np.arctan2(b, a)) % 360.0, np.hypot(a, b)


def window(S, fr):
    lam, phi, r = cyl(S.X, fr)
    return np.nonzero((lam >= -4.0) & (lam <= 10.0) & (phi >= 157.5) & (phi <= 292.5) & (r <= 9.0))[0]


def niveau_paire(e, cle):
    """Production level of a forearm pair in the published artefact (plan: niveau 3 if in plan.niveau3, 2 if retained,
    else 0)."""
    if cle in e["plan"]["niveau3"]:
        return 3
    return 2 if e["paires"][cle]["retenue"] else 0


# ------------------------------------------------------------------------------------------------ mode paire
def mode_paire(a, ctx, e):
    cle = a.cle
    spec = ctx["specs"][cle]
    x, y = spec["a"], spec["b"]
    z, w = (x, y) if x == FA else (y, x)
    if z != FA:
        raise SystemExit(f"{cle}: not a forearm pair")
    S = env.segment(ctx, FA)
    fr = frame(FA)
    sel = window(S, fr)
    kmax = niveau_paire(e, cle)
    cin = ctx["cin"]
    chemin = cin.chemin(x, y)[0]
    adm = env.test_admissibilite(cin, ctx["sites"], chemin, ctx["exclusions"], ctx["pts_adm"], x, y)
    poses, comptes = [], []
    for k in range(kmax + 1):
        ev, na, nn, npj = env.evaluer_poses(env.poses_de_tache(ctx, cle, k), adm)
        poses += ev
        comptes.append({"k": k, "evaluees": len(ev), "admissibles": na, "non_admissibles": nn, "projetees": npj})
        journal(f"{cle} k{k}: {len(ev)} poses evaluated ({na} adm., {nn} non adm., {npj} projected)")
    chB = ctx["sites"][w].champ[R["h_cm"]]
    Xs, dAs = S.X[sel], S.dA[sel]
    mn = np.full(len(sel), np.inf, np.float32)
    arg = np.full(len(sel), -1, np.int32)
    for n, q in enumerate(poses):
        cache = {}
        T = env.inv(env.npm(cin.monde(w, q, cache))) @ env.npm(cin.monde(z, q, cache))
        v = chB.lire(env.appliquer(T, Xs)) - dAs
        m = v < mn
        mn[m], arg[m] = v[m], n
    out = Path(a.sortie) / "paires"
    out.mkdir(parents=True, exist_ok=True)
    f = out / env.nom_fichier(cle)
    np.savez(str(f) + ".npz", sel=sel.astype(np.int64), mn=mn, arg=arg)
    Path(str(f) + ".json").write_text(json.dumps({"cle": cle, "voisin": w, "niveau": kmax, "comptes": comptes,
                                                  "poses": env.poses_json(poses)}, ensure_ascii=False), "utf-8")
    journal(f"{cle}: {len(sel)} nodes, {len(poses)} poses, min margin {float(mn.min()):.3f}")


# ------------------------------------------------------------------------------------------------ mode analyse
def pairs_of_forearm(ctx):
    return sorted(c for c, sp in ctx["specs"].items() if FA in (sp["a"], sp["b"]))


def load_margins(a, ctx, S):
    """par_paire of the forearm segment rebuilt from the pair files: window nodes get their computed margin, the others
    D (they are outside the window and never read by the rays we use)."""
    par, info = {}, {}
    for cle in pairs_of_forearm(ctx):
        f = Path(a.sortie) / "paires" / env.nom_fichier(cle)
        z = np.load(str(f) + ".npz")
        meta = json.loads(Path(str(f) + ".json").read_text("utf-8"))
        mn = np.full(len(S.X), D, np.float32)
        arg = np.full(len(S.X), -1, np.int32)
        mn[z["sel"]] = np.where(np.isfinite(z["mn"]), z["mn"], D)
        arg[z["sel"]] = z["arg"]
        par[meta["voisin"]] = (mn, arg)
        info[cle] = {"niveau": meta["niveau"], "poses": len(meta["poses"]), "comptes": meta["comptes"]}
    return par, info


def published_cells(e, nom):
    c = e["segments"][nom]["carte"]
    return c


def reproduce(S, ctx, e, sil):
    """Map cells of the window (stations -0.1..0.4, sectors 8..12) rebuilt with the unchanged carte() vs published."""
    axes = env.axes_segments()
    c = env.carte(S, FA, *axes[FA], SEUIL, sil, sorted(S.par_paire))
    pub = published_cells(e, FA)
    rows, worst = [], 0.0
    for i, t in enumerate(R["stations"]):
        if not -0.15 < t < 0.45:
            continue
        for j in range(8, 13):
            ep, cp = pub["epaisseur_cm"][i][j], pub["cause"][i][j]
            er, cr = c["epaisseur_cm"][i][j], c["cause"][i][j]
            prud = cp.startswith("zone de compression")
            d = None if ep is None or er is None else round(abs(ep - er), 3)
            if d is not None and not prud:
                worst = max(worst, d)
            rows.append({"t": t, "secteur": j, "publie": [ep, cp], "recalcule": [er, cr], "ecart_cm": d,
                         "case_prudente_publiee": prud})
    return {"cases": rows, "ecart_max_cm_hors_prudence": round(worst, 3)}


def ray_profile(S, sil, fr, lam, phi_deg):
    """Points of the ray (lam, phi) from the forearm axis, as in carte(): rs, points, bone index i0 (None if none)."""
    P0, u, e1, e2, _ = fr
    th = math.radians(phi_deg)
    d = math.cos(th) * e1 + math.sin(th) * e2
    rs = np.arange(0.0, D, R["pas_rayon_cm"])
    P = P0 + lam * u + np.outer(rs, d)
    dA = S.site.champ[S.h].lire(P)
    os_ = np.nonzero(dA <= 0)[0]
    return rs, P, dA, (int(os_.max()) if len(os_) else None)


def run_length(ok, i0, rs):
    hors = np.nonzero(~ok[i0 + 1:])[0]
    i1 = i0 + 1 + (int(hors.min()) if len(hors) else len(rs) - i0 - 1)
    return round(float(rs[i1 - 1] - rs[i0]) if i1 - 1 > i0 else 0.0, 3), i1


class Carve:
    """Z, in the forearm frame: on the pocket footprint, the radial band (r_bone, r_bone + depth] of each ray, r_bone =
    outermost bone point of the ray (as carte(): last sample with d_A <= 0). Looked up on a 0.05 cm x 0.5625 deg ray
    grid (nearest ray)."""

    def __init__(self, S, sil, fr, depth, forme="conforme"):
        """forme: 'conforme' = band (r_os, r_os + depth] on each ray (the least invasive); 'cylindre' = (r_os, R*] with
        R* = max over the footprint of r_os + depth (a constant-radius cut); 'jusqu_a_la_peau' = (r_os, skin] (the whole
        wedge of the footprint inside the silhouette). All three: inside the silhouette at the reference pose."""
        # the map measures thickness on 0.05 cm ray samples: a band reaching r_os + depth only counts if its last sample
        # is included -> the band top is depth rounded UP to the 0.05 grid (1.0989 -> 1.10, 0.44 -> 0.45 ...)
        step = R["pas_rayon_cm"]
        depth = math.ceil(round(depth / step, 6)) * step
        self.fr, self.depth, self.forme = fr, depth, forme
        self.sil, self.T_ref = sil, S.T_ref
        self.lams = np.round(np.arange(LAM[0], LAM[1] + 1e-9, 0.05), 4)
        self.phis = np.round(np.arange(PHI[0], PHI[1] + 1e-9, 22.5 / 40), 5)
        self.rb = np.full((len(self.lams), len(self.phis)), np.nan)
        for i, la in enumerate(self.lams):
            for j, ph in enumerate(self.phis):
                rs, _, _, i0 = ray_profile(S, sil, fr, la, ph)
                if i0 is not None:
                    self.rb[i, j] = rs[i0]
        self.R_star = float(np.nanmax(self.rb) + depth)

    def top(self, rb):
        if self.forme == "conforme":
            return rb + self.depth
        if self.forme == "cylindre":
            return np.full_like(rb, self.R_star)
        return np.full_like(rb, D)

    def inside(self, X):
        lam, phi, r = cyl(X, self.fr)
        ok = (lam >= LAM[0] - 1e-9) & (lam <= LAM[1] + 1e-9) & (phi >= PHI[0] - 1e-9) & (phi <= PHI[1] + 1e-9)
        out = np.zeros(len(X), bool)
        if ok.any():
            i = np.clip(np.rint((lam[ok] - LAM[0]) / 0.05).astype(int), 0, len(self.lams) - 1)
            j = np.clip(np.rint((phi[ok] - PHI[0]) / (22.5 / 40)).astype(int), 0, len(self.phis) - 1)
            rb = self.rb[i, j]
            k = np.nonzero(ok)[0]
            out[k] = np.isfinite(rb) & (r[ok] > rb + 1e-9) & (r[ok] <= self.top(rb) + 1e-9)
            k = k[out[k]]
            if len(k):
                out[k] = self.sil.lire(env.appliquer(self.T_ref, X[k])) >= 0
        return out


def flex_grid():
    return np.round(np.concatenate([np.arange(-1.0, 145.0, 0.25), [145.0]]), 4)


def T_fa_to_arm(cin, ref, th):
    q = dict(ref)
    q["B3.L.flexion"] = float(th)
    cache = {}
    return env.inv(env.npm(cin.monde(ARM, q, cache))) @ env.npm(cin.monde(FA, q, cache))


def sample_Z(carve, S, sil, fr, step=0.05):
    """Points filling Z (each ray of the grid, radial step 0.05 cm) for clearance checks."""
    pts, meta = [], []
    for i, la in enumerate(carve.lams):
        for j, ph in enumerate(carve.phis):
            rb = carve.rb[i, j]
            if not np.isfinite(rb):
                continue
            P0, u, e1, e2, _ = fr
            th = math.radians(ph)
            d = math.cos(th) * e1 + math.sin(th) * e2
            top = min(float(carve.top(np.array([rb]))[0]), rb + 12.0)
            for r in np.arange(rb + step, top + 1e-9, step):
                pts.append(P0 + la * u + r * d)
                meta.append((la, ph, r - rb))
    pts = np.asarray(pts)
    keep = carve.inside(pts)
    return pts[keep], [m for m, k in zip(meta, keep) if k]


def mode_analyse(a, ctx, e):
    sortie = Path(a.sortie)
    cin, ref = ctx["cin"], ctx["ref"]["q"]
    sil = ctx["sil"]
    h = R["h_cm"]
    S = env.segment(ctx, FA)
    fr = frame(FA)
    par, info = load_margins(a, ctx, S)
    S.par_paire = par
    S._ch_s = None
    rep = reproduce(S, ctx, e, sil)
    journal(f"reproduction of the published forearm cells: max gap {rep['ecart_max_cm_hors_prudence']} cm")
    chA = S.site.champ[h]
    dense = {w: S.dense(np.where(np.isfinite(v[0]), v[0], D), D) for w, v in par.items()}
    others = [w for w in par if w != ARM]
    arm_site = ctx["sites"][ARM].champ[h]
    res = {"paires": info, "reproduction": rep, "seuil_cm": SEUIL, "clearance_os_bras_cm": CLEAR,
           "empreinte": {"lambda_cm": LAM, "phi_deg": PHI, "rayons": "0.05 cm x 0.5625 deg"}, "scenarios": {}}
    thetas = flex_grid()
    Ts = [T_fa_to_arm(cin, ref, th) for th in thetas]
    Tis = [env.inv(T) for T in Ts]

    # ---- forearm side, footprint rays: before / after, per scenario
    def footprint(carve, clear_fn, rays=None):
        rows = []
        rays = [(la, ph) for la in carve.lams for ph in carve.phis] if rays is None else rays
        for la, ph in rays:
            if True:
                rs, P, dA, i0 = ray_profile(S, sil, fr, la, ph)
                if i0 is None:
                    rows.append({"lambda": float(la), "phi": float(ph), "hors_ossature": True})
                    continue
                corps = sil.lire(env.appliquer(S.T_ref, P))
                so = np.min([dense[w].lire(P) for w in others], axis=0) if others else np.full(len(P), D)
                sa = dense[ARM].lire(P)
                base = (dA >= 0) & (corps >= 0) & (dA <= D - 0.5) & (so >= SEUIL)
                ok0 = base & (sa >= SEUIL)
                e0, i1 = run_length(ok0, i0, rs)
                k = min(i1, len(rs) - 1)
                cause0 = ("silhouette" if corps[k] < 0 else ARM if sa[k] < SEUIL and so[k] >= SEUIL
                          else "autre voisin" if so[k] < SEUIL else "os/portee")
                row = {"lambda": float(la), "phi": float(ph), "r_os": float(rs[i0]), "avant_cm": e0, "cause_avant": cause0}
                if carve is not None:
                    inZ = carve.inside(P)
                    clr = np.full(len(P), -np.inf)
                    if inZ.any():
                        clr[inZ] = clear_fn(P[inZ])
                    ok1 = base & (ok0 | (inZ & (clr >= CLEAR)))
                    e1_, j1 = run_length(ok1, i0, rs)
                    k = min(j1, len(rs) - 1)
                    row["apres_cm"] = e1_
                    row["cause_apres"] = ("silhouette" if corps[k] < 0 else "autre voisin" if so[k] < SEUIL
                                          else "os de bras.L (degagement)" if inZ[k] else
                                          "fin du retrait" if sa[k] < SEUIL else "os/portee")
                rows.append(row)
        return rows

    def clearance(P):
        """min over the flexion grid of the distance of forearm points P to the arm BONE (signed field of bras.L)."""
        out = np.full(len(P), np.inf)
        for T in Ts:
            out = np.minimum(out, arm_site.lire(env.appliquer(T, P)))
        return out

    # ---- arm side data
    arm_pub = e["segments"][ARM]
    arm_nodes = np.array(sorted(ce.de_rle(arm_pub["gabarit"]["plages"])), dtype=float) * h
    fa_pub_nodes = np.array(sorted(ce.de_rle(e["segments"][FA]["gabarit"]["plages"])), dtype=float) * h
    frA = frame(ARM)
    elbow = np.asarray(env.axes_segments()[FA][0], float)

    def swept(Pa, carve):
        """Arm-frame points that some forearm pose in the flexion grid puts inside Z (first angle, or nan)."""
        near = np.linalg.norm(Pa - elbow, axis=1) <= 8.0
        first = np.full(len(Pa), np.nan)
        idx = np.nonzero(near)[0]
        if not len(idx):
            return first
        for th, Ti in zip(thetas, Tis):
            hit = carve.inside(env.appliquer(Ti, Pa[idx]))
            new = hit & np.isnan(first[idx])
            first[idx[new]] = th
        return first

    def arm_map_after(carve):
        """Published bras.L map, each run cut at the first swept point (the run is what the published thickness is)."""
        P0, u, e1, e2, L = frA
        c = arm_pub["carte"]
        rs = np.arange(0.0, D, R["pas_rayon_cm"])
        changes = []
        for i, t in enumerate(R["stations"]):
            for j in range(R["secteurs"]):
                ep, rin = c["epaisseur_cm"][i][j], c["r_in_cm"][i][j]
                if ep is None or rin is None or ep <= 0:
                    continue
                th = 2 * math.pi * j / R["secteurs"]
                d = math.cos(th) * e1 + math.sin(th) * e2
                i0 = int(round(rin / R["pas_rayon_cm"]))
                i1 = i0 + int(round(ep / R["pas_rayon_cm"]))
                P = P0 + t * L * u + np.outer(rs[i0 + 1:i1 + 1], d)
                sw = swept(P, carve)
                hit = np.nonzero(~np.isnan(sw))[0]
                if len(hit):
                    m = int(hit.min())
                    new = round(float(rs[i0 + m] - rs[i0]) if m > 0 else 0.0, 3)
                    changes.append({"t": t, "secteur": j, "direction": c["noms_secteurs"][j], "avant_cm": ep,
                                    "apres_cm": new, "cause_avant": c["cause"][i][j], "cause_apres": "retrait s10 (avant_bras.L)",
                                    "angle_premier_contact_deg": float(sw[hit.min()])})
        return changes

    runs = [(n, d, "conforme") for n, d in DEPTHS.items()] + [
        ("impression+dr|cylindre", DEPTHS["impression+dr"], "cylindre"),
        ("impression+dr|jusqu_a_la_peau", DEPTHS["impression+dr"], "jusqu_a_la_peau")]
    for nom, depth, forme in runs:
        carve = Carve(S, sil, fr, depth, forme)
        rows = footprint(carve, clearance)
        okr = [r for r in rows if not r.get("hors_ossature")]
        need = depth
        avant = [r["avant_cm"] for r in okr]
        apres = [r["apres_cm"] for r in okr]
        loge = [r for r in okr if r["apres_cm"] + 1e-9 >= need]
        # arm side
        sw = swept(arm_nodes, carve)
        removed = ~np.isnan(sw)
        changes = arm_map_after(carve)
        # published forearm map cells of the window, centre rays (the convention of the published map)
        st_rays = [(t * fr[4], j * 22.5) for t in (-0.1, 0.0, 0.1, 0.2, 0.3) for j in range(8, 13)]
        st_rows = footprint(carve, clearance, st_rays)
        fa_cells = []
        for (la, ph), r in zip(st_rays, st_rows):
            if r.get("hors_ossature"):
                continue
            t, j = round(la / fr[4], 1), int(round(ph / 22.5))
            fa_cells.append({"t": t, "secteur": j, "avant_cm": r["avant_cm"], "apres_cm": r["apres_cm"],
                             "cause_avant": r["cause_avant"], "cause_apres": r["cause_apres"],
                             "bouge": abs(r["apres_cm"] - r["avant_cm"]) > 1e-9})
        # forearm gabarit nodes gained (published forearm gabarit, nodes now in Z and clear of the arm bone)
        S_nodes = S.X
        inZ_nodes = carve.inside(S_nodes)
        cand = S.candidat & inZ_nodes
        already = set(map(tuple, np.rint(fa_pub_nodes / h).astype(int)))
        gained = [i for i in np.nonzero(cand)[0] if tuple(S.idx[i]) not in already]
        clr = clearance(S.X[gained]) if gained else np.array([])
        gained_ok = [i for i, c_ in zip(gained, clr) if c_ >= CLEAR]
        # flexion hold: Z sample vs arm bone at every angle
        Zp, Zm = sample_Z(carve, S, sil, fr)
        per_th = np.array([float(arm_site.lire(env.appliquer(T, Zp)).min()) for T in Ts]) if len(Zp) else np.array([])
        hi = thetas >= 135.0 - 1e-9
        res["scenarios"][nom] = {
            "profondeur_requise_cm": need, "forme": forme, "R_star_cm": round(carve.R_star, 3),
            "empreinte": {"rayons": len(rows), "rayons_hors_ossature": len(rows) - len(okr),
                          "place_avant_cm": {"min": min(avant), "max": max(avant), "moyenne": round(float(np.mean(avant)), 3)},
                          "place_apres_cm": {"min": min(apres), "max": max(apres), "moyenne": round(float(np.mean(apres)), 3)},
                          "deficit_avant_cm": round(max(0.0, need - min(avant)), 3),
                          "deficit_residuel_cm": round(max(0.0, need - min(apres)), 3),
                          "rayons_loges": len(loge), "rayons_non_loges": len(okr) - len(loge),
                          "causes_apres_rayons_non_loges": sorted({r["cause_apres"] for r in okr if r not in loge}),
                          "pire_rayon_apres": min(okr, key=lambda r: r["apres_cm"]),
                          "rayons": rows},
            "bras_L": {"noeuds_gabarit_publie": int(len(arm_nodes)), "noeuds_retires": int(removed.sum()),
                       "volume_retire_cm3": round(float(removed.sum()) * h ** 3, 3),
                       "volume_avant_cm3": arm_pub["volume_cm3"],
                       "volume_apres_cm3": round(arm_pub["volume_cm3"] - float(removed.sum()) * h ** 3, 3),
                       "noeuds_retires_liste": np.rint(arm_nodes[removed] / h).astype(int).tolist(),
                       "angle_premier_contact_deg": sorted(set(np.round(sw[removed], 2).tolist()))[:5],
                       "cases_de_carte_qui_bougent": changes},
            "avant_bras_L": {"cases_de_carte_fenetre": fa_cells,
                             "noeuds_gagnes": len(gained_ok), "noeuds_dans_Z_non_degages": len(gained) - len(gained_ok),
                             "noeuds_gagnes_liste": [S.idx[i].tolist() for i in gained_ok],
                             "volume_gagne_cm3": round(len(gained_ok) * h ** 3, 3)},
            "degagement_os_bras": {"points_Z": int(len(Zp)),
                                   "min_cm": round(float(per_th.min()), 3) if len(per_th) else None,
                                   "angle_du_min_deg": float(thetas[int(per_th.argmin())]) if len(per_th) else None,
                                   "min_135_145_cm": round(float(per_th[hi].min()), 3) if len(per_th) else None,
                                   "angle_du_min_135_145_deg": float(thetas[hi][int(per_th[hi].argmin())]) if len(per_th) else None,
                                   "par_angle_tous_les_5deg": {str(float(t)): round(float(v), 3) for t, v in zip(thetas, per_th)
                                                               if abs(t / 5 - round(t / 5)) < 1e-9 or t in (-1.0, 145.0)}},
        }
        s = res["scenarios"][nom]
        journal(f"{nom} ({need} cm): footprint before min {s['empreinte']['place_avant_cm']['min']} after min "
                f"{s['empreinte']['place_apres_cm']['min']} ; residual {s['empreinte']['deficit_residuel_cm']} ; bras.L "
                f"-{s['bras_L']['noeuds_retires']} nodes ({s['bras_L']['volume_retire_cm3']} cm3), {len(changes)} map cells ; "
                f"bone clearance min {s['degagement_os_bras']['min_cm']} at {s['degagement_os_bras']['angle_du_min_deg']} deg, "
                f"135-145: {s['degagement_os_bras']['min_135_145_cm']}")
    (sortie / "mesure_s10.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), "utf-8")
    journal(f"written {sortie / 'mesure_s10.json'}")


def main():
    a = args()
    ctx = env.charger_cache(a.cache)
    e = json.loads((RACINE / "fr3d/articulations/enveloppes.json").read_text("utf-8"))
    (mode_paire if a.mode == "paire" else mode_analyse)(a, ctx, e)


if __name__ == "__main__":
    main()
