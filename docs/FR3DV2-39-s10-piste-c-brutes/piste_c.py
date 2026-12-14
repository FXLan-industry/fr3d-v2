"""FR3DV2-39 sector 10, track (c): the B3 lateral cheek MOVED (thickness 0.8 cm kept) — where it would have to go, what
it frees in the pocket band, what it does to the stops. Nothing is applied (b3_coude.py is read, never written).

    python docs/FR3DV2-39-s10-piste-c-brutes/piste_c.py --grille <out>/grille_s10.npz --sortie docs/FR3DV2-39-s10-piste-c-brutes

Geometry: fr3d/articulations/b3_coude.py rebuilt analytically (s10_commun.Geo). The cheek is a tube about the hinge axis
omega: s in [1.25 ; 2.05] along k, rho in [0.5 ; 1.8]. A move is a translation along k (ds < 0 = towards the inside of the
chape = medially, towards the tenon). Since the tenon (forearm) sits between the cheeks with 0.05 cm axial play, a medial
move of the cheek by d needs the tenon's lateral face moved by the same d (axial play kept).
Pocket band Z: PR #51 definition (s10_commun), r_os from the analytic forearm bone, depth rounded up to 0.05.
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

import numpy as np  # noqa: E402

import s10_commun as sc  # noqa: E402

LAMS = np.round(np.arange(0.90, 2.90 + 1e-9, 0.05), 4)
PHIS = np.round(np.arange(213.75, 236.25 + 1e-9, sc.DPHI), 5)
RS = np.round(np.arange(0.0, 5.5 + 1e-9, sc.STEP), 4)


def grid_points(g):
    LL, PP, RR = np.meshgrid(LAMS, PHIS, RS, indexing="ij")
    return LL, PP, RR, g.ray_points(LL, PP, RR)


def band_and_place(g, G, X, ds, depth, tenon_shift):
    """Z band (fixed by the forearm bone, tenon lateral face moved by tenon_shift <= 0) and, per ray, the available
    depth above the bone under the retreat rule with the cheek moved by ds (analytic arm, 1 deg sweep for non-revolution
    pieces; silhouette and other pair margins from the Blender grid)."""
    shp = X.shape[:3]
    Xf = X.reshape(-1, 3)
    bone = g.fa_bone(Xf, tenon_s_max=g.p.largeur_tenon / 2 + tenon_shift).reshape(shp)
    i0 = np.where(bone, np.arange(len(RS))[None, None, :], -1).max(2)
    clr, who = sc.arm_clearance_analytic(g, Xf, ds_lat=ds)
    clr, who = clr.reshape(shp), who.reshape(shp)
    li = [G.idx(l_, PHIS[0])[0] for l_ in LAMS]
    out = np.zeros(shp[:2])
    causes = np.full(shp[:2], "", dtype=object)
    others = [v for v in G.voisins if v != "bras.L"]
    for a, i in enumerate(li):
        for j in range(shp[1]):
            k0 = i0[a, j]
            if k0 < 0:
                out[a, j] = np.nan
                continue
            base = (~bone[a, j]) & (G.z["sil"][i, j] >= 0)
            for v in others:
                base &= G.z["marge|" + v][i, j] >= sc.CLEAR
            ok = base & (clr[a, j] >= sc.CLEAR)
            bad = np.nonzero(~ok[k0 + 1:])[0]
            k1 = k0 + 1 + (int(bad.min()) if len(bad) else len(RS) - k0 - 1)
            out[a, j] = round(float(RS[k1 - 1] - RS[k0]) if k1 - 1 > k0 else 0.0, 3)
            m = min(k1, len(RS) - 1)
            causes[a, j] = ("silhouette" if G.z["sil"][i, j][m] < 0 else
                            "autre voisin" if any(G.z["marge|" + v][i, j][m] < sc.CLEAR for v in others) else
                            "os bras.L : " + who[a, j][m] if clr[a, j][m] < sc.CLEAR else "os avant-bras")
    return out, causes, i0


def stops(g, ds, tenon_shift):
    """Flexion stop (forearm shaft on the bridge) and extension stop (olecranon beak on the bridge), analytic, 0.01 deg.
    The bridge keeps its length (-j1 ; j1): the moved cheek does not shorten it."""
    p = g.p
    fut_pts = g.O + np.outer(np.linspace(g.ral + 0.25, g.L_ab, 600), g.f)
    bec_pts = g.O + np.outer(np.linspace(g.ral + 0.25, g.dp, 300), g.bec_dir)

    def gap(pts, r, th):
        m, d = g.d_arm(g.fa_to_arm(pts, th), ds_lat=ds, detail=True)
        return float(d["pont"].min()) - r

    th = 140.0
    while gap(fut_pts, p.rayon_fut_avant_bras, th + 0.01) > 0 and th < 180:
        th += 0.01
    flex = round(th, 2)
    th = 0.0
    while gap(bec_pts, p.rayon_bec, th - 0.01) > 0 and th > -30:
        th -= 0.01
    ext = round(th, 2)
    # what bounds a medial move: the forearm shaft and beak inside the tenon (their extent along k where rho <= 1.8)
    X = np.concatenate([g.O + np.outer(np.linspace(0, 3, 3000), g.f), g.O + np.outer(np.linspace(0, 3, 3000), g.bec_dir)])
    lim = {}
    for nom, c, w, r in (("fut_avant_bras", g.O, g.f, p.rayon_fut_avant_bras), ("bec", g.O, g.bec_dir, p.rayon_bec)):
        t = np.linspace(g.ral + 0.25, 3.0, 3000)
        ang = np.linspace(0, 2 * math.pi, 72, endpoint=False)
        n1 = np.cross(w, g.k)
        n1 /= np.linalg.norm(n1)
        n2 = np.cross(w, n1)
        P = (c + t[:, None, None] * w + r * (np.cos(ang)[None, :, None] * n1 + np.sin(ang)[None, :, None] * n2)).reshape(-1, 3)
        s, rho = g.hinge(P)
        lim[nom] = round(float(s[rho <= p.rayon_tenon].max()), 4)
    return {"butee_flexion_deg": flex, "butee_extension_deg": ext, "extension_s_max_dans_tenon_cm": lim}


def main():
    pa = argparse.ArgumentParser()
    pa.add_argument("--grille", required=True)
    pa.add_argument("--sortie", required=True)
    a = pa.parse_args()
    g = sc.Geo(RACINE)
    G = sc.Grille(a.grille)
    p = g.p
    LL, PP, RR, X = grid_points(g)
    s3, rho3 = g.hinge(X)
    res = {"base": "main 49600eb", "joue": {"s_cm": [g.j0, g.j1], "rho_cm": [p.rayon_axe, p.rayon_tenon],
                                            "epaisseur_cm": p.epaisseur_joue,
                                            "volume_cm3": round(math.pi * (p.rayon_tenon ** 2 - p.rayon_axe ** 2) * p.epaisseur_joue, 3)},
           "depths": {}}
    bone0 = g.fa_bone(X.reshape(-1, 3)).reshape(X.shape[:3])
    i00 = np.where(bone0, np.arange(len(RS))[None, None, :], -1).max(2)
    rel = RR - RS[i00][..., None]
    # 1. where the cheek would have to go to clear Z entirely (Z fixed: today's forearm bone)
    for nom, dep in sc.DEPTHS.items():
        depth = sc.ceil_step(dep)
        Z = (rel > 1e-9) & (rel <= depth + 1e-9)
        dj = g.d_joue_lat(X[Z])
        blk = dj < sc.CLEAR
        r = {"profondeur_cm": round(depth, 2), "points_Z": int(Z.sum()), "points_Z_sous_2m_de_la_joue": int(blk.sum()),
             "s_bloques_cm": [round(float(s3[Z][blk].min()), 3), round(float(s3[Z][blk].max()), 3)],
             "rho_bloques_cm": [round(float(rho3[Z][blk].min()), 3), round(float(rho3[Z][blk].max()), 3)],
             "lambda_bloques_cm": [float(LL[Z][blk].min()), float(LL[Z][blk].max())]}
        for sens, sg in (("vers_l_interieur_medial", -1), ("vers_l_exterieur_lateral", 1)):
            for d in np.round(np.arange(0.01, 3.0, 0.01), 2):
                if g.d_joue_lat(X[Z], ds=sg * d).min() >= sc.CLEAR:
                    r[sens] = {"deplacement_cm": float(d), "joue_s_cm": [round(g.j0 + sg * d, 3), round(g.j1 + sg * d, 3)]}
                    break
        res["depths"][nom] = r
    # 2. how far it CAN go medially: the tenon's lateral face must follow (axial play 0.05 kept) and must still
    #    contain the forearm shaft / beak where they are inside the tenon
    st0 = stops(g, 0.0, 0.0)
    smax = max(st0["extension_s_max_dans_tenon_cm"].values())
    d_max = round(p.largeur_tenon / 2 - smax, 3)
    res["course_mediale_possible"] = {"face_laterale_tenon_cm": p.largeur_tenon / 2, "jeu_axial_cm": p.jeu_axial,
                                      "s_max_fut_bec_dans_le_tenon_cm": st0["extension_s_max_dans_tenon_cm"],
                                      "deplacement_max_cm": d_max,
                                      "deplacement_requis_cm": res["depths"]["impression+dr"]["vers_l_interieur_medial"]["deplacement_cm"],
                                      "butees_actuelles": {k: v for k, v in st0.items() if k.startswith("butee")}}
    # 3. what the feasible medial moves free in the band, per depth
    gains = []
    for d in [0.0, 0.1, 0.2, 0.3, d_max]:
        place, causes, i0 = band_and_place(g, G, X, -d, 5.0, -d)
        row = {"deplacement_cm": d, "tenon_largeur_cm": round(p.largeur_tenon - d, 3),
               "dispo_min_sur_phi_par_lambda_cm": {f"{l_:.2f}": float(np.nanmin(place[i])) for i, l_ in enumerate(LAMS)},
               "causes": sorted(set(causes.ravel().tolist()) - {""})}
        for nom, dep in sc.DEPTHS.items():
            depth = sc.ceil_step(dep)
            okl = [bool(np.nanmin(place[i]) + 1e-9 >= depth) for i in range(len(LAMS))]
            first_bad = next((i for i, o in enumerate(okl) if not o), None)
            row[nom] = {"rayons_loges": int(np.sum(place + 1e-9 >= depth)), "rayons": int(np.isfinite(place).sum()),
                        "longueur_logee_depuis_la_bouche_cm": round(float(LAMS[first_bad] - sc.LAM_EDGE), 2)
                        if first_bad is not None else 2.0,
                        "longueur_logee_totale_cm": round(sum(okl) * 0.05, 2),
                        "deficit_cm": round(max(0.0, depth - float(np.nanmin(place))), 3)}
        st = stops(g, -d, -d)
        row["butees"] = {k: v for k, v in st.items() if k.startswith("butee")}
        row["volume_tenon_retire_cm3"] = round(math.pi * (p.rayon_tenon ** 2 - g.ral ** 2) * d, 3)
        gains.append(row)
        print("delta", d, {k: row[k] for k in sc.DEPTHS}, row["butees"])
    res["gains"] = gains
    # 4. 'reoriented': the cheek is a full disc about omega, turning it about omega changes nothing (revolution).
    #    Angular range of the cheek that the band sweeps over flexion (what a sector-shaped cheek would have to leave out)
    Z = (rel > 1e-9) & (rel <= sc.ceil_step(sc.DEPTHS["impression+dr"]) + 1e-9)
    Zp = X[Z]
    blk = g.d_joue_lat(Zp) < sc.CLEAR
    P = Zp[blk]
    # half-width (deg) of the cheek material within 2 m of each blocked point: exact, in hinge coordinates
    sP, rP = g.hinge(P)
    ds_ = np.maximum(0.0, np.maximum(g.j0 - sP, sP - g.j1))
    dpsi = np.radians(np.arange(0.0, 181.0, 1.0))
    rj = np.clip(rP[:, None] * np.cos(dpsi)[None, :], p.rayon_axe, p.rayon_tenon)
    d2 = ds_[:, None] ** 2 + rP[:, None] ** 2 + rj ** 2 - 2 * rP[:, None] * rj * np.cos(dpsi)[None, :]
    w = np.where(d2 < sc.CLEAR ** 2, np.arange(0, 181)[None, :], -1).max(1)
    angs, hist = [], np.zeros(360, bool)
    for th in sc.THETAS[::4]:
        Y = g.fa_to_arm(P, th) - g.O
        psi = np.degrees(np.arctan2(Y @ np.cross(g.k, g.e1h), Y @ g.e1h)) % 360
        angs.append(psi)
        for ww in np.unique(w):
            sel = psi[w == ww]
            for dd in range(-int(ww), int(ww) + 1):
                hist[(np.floor(sel).astype(int) + dd) % 360] = True
    angs = np.concatenate(angs)
    bare = np.histogram(angs % 360, bins=360, range=(0, 360))[0] > 0
    free_idx = np.nonzero(~hist)[0]
    res["reorientation"] = {"angle_balaye_par_la_bande_deg": int(bare.sum()),
                            "angle_a_retirer_avec_2m_deg": int(hist.sum()), "angle_de_joue_restant_deg": 360 - int(hist.sum()),
                            "secteur_restant_deg": [int(free_idx.min()), int(free_idx.max())] if len(free_idx) else None,
                            "bras_de_chape_a_deg": 0.0, "bras_de_chape_dans_la_zone_retiree": bool(hist[0]),
                            "volume_joue_retire_cm3": round(res["joue"]["volume_cm3"] * hist.sum() / 360.0, 3)}
    res["grille"] = {"fichier": Path(a.grille).name, "sha256": hashlib.sha256(Path(a.grille).read_bytes()).hexdigest()}
    Path(a.sortie, "piste_c.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), "utf-8")
    print(json.dumps({k: v for k, v in res.items() if k not in ("gains",)}, ensure_ascii=False, indent=1)[:4000])


if __name__ == "__main__":
    main()
