"""FR3DV2-39 sector 10, variant V1 (Pepper 14/12/2026): LOCAL thinning of the B3 lateral cheek (joue_laterale), at
most T = 0.31 cm out of its 0.8 cm thickness, under the mouth window (forearm lambda 0.85 -> 0.95, phi 220 -> 237 deg),
smooth transition at the edges. Delta r untouched. Nothing applied: b3_coude.py and every published artefact unchanged,
the thinned cheek only exists in this script.

    python docs/FR3DV2-39-s10-v1-joue-brutes/v1_joue.py --grille <out>/grille_s10.npz --sil <out>/sil_large.npz \
        --sortie docs/FR3DV2-39-s10-v1-joue-brutes [--T 0.31]

Geometry of the cut (hinge coordinates of the ARM frame: s along k, rho = distance to omega, alpha = angle about k
from e1h). The cheek is the tube s in [j0, j1] = [1.25, 2.05], rho in [0.5, 1.8]. Material is removed from its
LATERAL face (s = j1, the face that looks at the mouth corridor; the medial face s = j0 faces the tenon and is not
touched):   removed  <=>  s > j1 - T * c_rho(rho) * c_ang(alpha)
  c_rho : 0 for rho <= RHO_A, cosine ramp to 1 at RHO_B, 1 up to the rim (rho 1.8): only the rim band that faces the
          window phi 220 -> 237 (the rim at rho 1.4 is seen at phi ~237, the outer cylinder at phi 220 -> 231);
  c_ang : 1 on the arc of the cheek that the window (mouth section + pocket + blades) sweeps over the flexion travel
          -1 -> 145 deg, cosine ramp to 0 over RAMP deg beyond each end. The cheek is fixed on the arm and the window on
          the forearm: a cheek point faces the window only at some flexions, so the cut must cover the swept arc.

Distance to the thinned cheek (exact up to the discretisation): for an arm-frame point X (s, rho, alpha) and a cheek
meridian at alpha + delta, |X - Q|^2 = (s - s_Q)^2 + (rho_Q - rho cos delta)^2 + (rho sin delta)^2, so the 3-D
distance is a min over delta (0.5 deg, |delta| <= 20 deg) of a 2-D distance to the meridian section, the section being
the box rho <= RHO_A plus the band above it bounded by the thinned face (polyline, nodes every <= 0.0025 cm in rho,
chord sag < 2e-5 cm) and the rim cap. Where c_ang is 1 on the whole +-20 deg neighbourhood the solid is locally of
revolution and delta = 0 is exact.

The Blender field 'champ os bras.L' (arm_min) contains the UNTHINNED cheek: on the mouth row it is superseded where
the analytic unthinned distance is limited by joue_laterale (< 0.45 cm); elsewhere it is kept as a test.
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
BASE = RACINE / "docs/FR3DV2-39-s10-a2-b-brutes"          # PR #53 scripts, byte copies (head cc8a80f)
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(RACINE))

import numpy as np  # noqa: E402

import a2_b  # noqa: E402
import peau_voxels as pv  # noqa: E402
import piste_a as pa  # noqa: E402
import retouche as rt  # noqa: E402
import s10_commun as sc  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402

T_MAX = 0.36            # Pepper 14/12 (#53): 0.33 needed + margin (first pass: 0.31 = 0.26 + 0.05)
RHO_A, RHO_B = 1.40, 1.60
RAMP = 10.0             # deg, angular transition beyond each end of the full-depth arc
MARGE = 15.0            # deg, full depth kept beyond the strictly swept arc (see arc_needed)
DW = 20.0               # deg, half window of meridians searched around a point
DSTEP = 0.2             # deg
COL = 0.0025            # cm, column step of the meridian section in rho
WIN = {"lam": (0.85, 0.95), "phi": (220.0, 237.0)}
_ORIG_ACA = sc.arm_clearance_analytic


def cosramp(u):
    u = np.clip(u, 0.0, 1.0)
    return 0.5 - 0.5 * np.cos(np.pi * u)


class Recess:
    def __init__(self, g, T, arc, rho_a=RHO_A, rho_b=RHO_B, ramp=RAMP):
        self.g, self.T, self.rho_a, self.rho_b, self.ramp = g, T, rho_a, rho_b, ramp
        self.arc = (float(arc[0]), float(arc[1]))
        self.mid = 0.5 * (self.arc[0] + self.arc[1])
        self.half = 0.5 * (self.arc[1] - self.arc[0])
        self.kxe = np.cross(g.k, g.e1h)
        self.cols = np.linspace(rho_a, g.p.rayon_tenon, int(math.ceil((g.p.rayon_tenon - rho_a) / COL)) + 1)
        self.tcol = T * self.c_rho(self.cols)

    def c_rho(self, rho):
        return cosramp((np.asarray(rho, float) - self.rho_a) / (self.rho_b - self.rho_a))

    def c_ang(self, a):
        d = np.abs(((np.asarray(a, float) - self.mid) + 540.0) % 360.0 - 180.0)
        return 1.0 - cosramp((d - self.half) / self.ramp)

    def depth(self, rho, a):
        return self.T * self.c_rho(rho) * self.c_ang(a)

    def hinge3(self, Y):
        V = Y - self.g.O
        s = V @ self.g.k
        a = np.degrees(np.arctan2(V @ self.kxe, V @ self.g.e1h))
        rho = np.linalg.norm(V - s[:, None] * self.g.k, axis=1)
        return s, rho, a

    def _d2d(self, s, rp, a_q):
        """Squared 2-D distance from (s, rp) to the meridian section at angle a_q (arrays of the same length).
        Section = box rho <= RHO_A (analytic) + band above it bounded by the thinned face (polyline through the nodes
        self.cols, chord sag < 2e-5 cm) and the rim cap rho = 1.8. Points inside the section -> 0."""
        g = self.g
        j0, j1, r0, r1 = g.j0, g.j1, g.p.rayon_axe, g.p.rayon_tenon
        dx = np.maximum(np.maximum(j0 - s, s - j1), 0.0)
        dy = np.maximum(np.maximum(r0 - rp, rp - self.rho_a), 0.0)
        best = dx * dx + dy * dy
        ca = self.c_ang(a_q)
        top = j1 - ca[:, None] * self.tcol[None, :]                       # (N, M) face nodes s
        As, Ar = top[:, :-1], self.cols[None, :-1]
        Bs, Br = top[:, 1:], self.cols[None, 1:]
        vs, vr = Bs - As, Br - Ar
        ws, wr = s[:, None] - As, rp[:, None] - Ar
        u = np.clip((ws * vs + wr * vr) / (vs * vs + vr * vr), 0.0, 1.0)
        ds, dr = ws - u * vs, wr - u * vr
        best = np.minimum(best, (ds * ds + dr * dr).min(1))
        # rim cap rho = r1, s in [j0, top_end]
        te = top[:, -1]
        dcs = np.maximum(np.maximum(j0 - s, s - te), 0.0)
        best = np.minimum(best, dcs * dcs + (rp - r1) ** 2)
        # medial face s = j0 of the band (untouched)
        dmr = np.maximum(np.maximum(self.rho_a - rp, rp - r1), 0.0)
        best = np.minimum(best, (s - j0) ** 2 + dmr * dmr)
        inside = (rp >= self.rho_a) & (rp <= r1) & (s >= j0) & (s <= j1 - ca * self.T * self.c_rho(rp))
        return np.where(inside, 0.0, best)

    def d3(self, Y, chunk=4000):
        """Unsigned distance of arm-frame points to the thinned cheek (0 inside)."""
        g = self.g
        p = g.p
        base = g._seg_dist(Y, g.O, g.k, g.j0, g.j1, p.rayon_axe, p.rayon_tenon)
        out = np.maximum(base, 0.0)
        s, rho, a = self.hinge3(Y)
        deltas = np.arange(-DW, DW + 1e-9, DSTEP)
        cmin = np.min(np.stack([self.c_ang(a + d) for d in (-DW, -DW / 2, 0.0, DW / 2, DW)]), 0)
        cmax = np.max(np.stack([self.c_ang(a + d) for d in np.arange(-DW, DW + 1e-9, 2.0)]), 0)
        touched = (cmax > 0) & (rho > self.rho_a - 0.6)
        # locally of revolution (full depth on the whole neighbourhood): delta = 0 exact
        rev = touched & (cmin >= 1.0 - 1e-12)
        mix = touched & ~rev
        for m, dl in ((rev, np.array([0.0])), (mix, deltas)):
            idx = np.nonzero(m)[0]
            for c0 in range(0, len(idx), chunk):
                ii = idx[c0:c0 + chunk]
                best = np.full(len(ii), np.inf)
                for d in dl:
                    t = math.radians(d)
                    v = self._d2d(s[ii], rho[ii] * math.cos(t), a[ii] + d) + (rho[ii] * math.sin(t)) ** 2
                    best = np.minimum(best, v)
                out[ii] = np.sqrt(best)
        return out

    def min_over_flex(self, X, thetas, chunk=20000):
        best = np.full(len(X), np.inf)
        for th in thetas:
            best = np.minimum(best, self.d3(self.g.fa_to_arm(X, th)))
        return best

    def volume_stats(self):
        """Removed volume of the cheek and section losses."""
        g = self.g
        r0, r1 = g.p.rayon_axe, g.p.rayon_tenon
        ep = g.p.epaisseur_joue
        rr = np.linspace(r0, r1, 5201)
        drr = rr[1] - rr[0]
        aa = np.arange(-180.0, 180.0, 0.05)
        ca = self.c_ang(aa)
        A_rem = float(np.sum(self.T * self.c_rho(rr)) * drr)          # removed meridian area at full depth
        V_rem = float(np.sum(ca) * math.radians(0.05) * np.sum(self.T * self.c_rho(rr) * rr) * drr)
        V_tot = math.pi * (r1 ** 2 - r0 ** 2) * ep
        A_tot = ep * (r1 - r0)
        A_band = ep * (r1 - self.rho_a)
        return {"section_meridienne_joue_cm2": round(A_tot, 4),
                "section_meridienne_retiree_pleine_profondeur_cm2": round(A_rem, 4),
                "perte_section_meridienne_joue_entiere_pct": round(100 * A_rem / A_tot, 2),
                "bande_de_la_fenetre_rho": [self.rho_a, r1],
                "section_bande_fenetre_cm2": round(A_band, 4),
                "perte_section_dans_la_fenetre_pct": round(100 * A_rem / A_band, 2),
                "volume_joue_cm3": round(V_tot, 4), "volume_retire_cm3": round(V_rem, 4),
                "perte_volume_joue_entiere_pct": round(100 * V_rem / V_tot, 2),
                "arc_pleine_profondeur_deg": round(self.arc[1] - self.arc[0], 2),
                "arc_avec_transitions_deg": round(self.arc[1] - self.arc[0] + 2 * self.ramp, 2),
                "epaisseur_min_restante_cm": round(ep - self.T, 4)}


class GeoV1(sc.Geo):
    rec: Recess = None

    def arm_pieces(self, ds_lat=0.0):
        return [p for p in super().arm_pieces(ds_lat) if p[0] != "joue_laterale"]

    def d_arm(self, Y, ds_lat=0.0, detail=False):
        ds = {n: self._seg_dist(Y, c, w, t0, t1, r0, r1) for n, c, w, t0, t1, r0, r1 in self.arm_pieces(ds_lat)}
        ds["joue_laterale"] = self.rec.d3(Y)
        m = np.min(np.stack(list(ds.values())), axis=0)
        return (m, ds) if detail else m

    def d_joue_lat(self, X, ds=0.0, r_out=None):
        return self.rec.min_over_flex(X, a2_b.THETAS1)


def aca_v1(g, X, thetas=None, ds_lat=0.0, rot_invariant_only=False):
    """sc.arm_clearance_analytic with the thinned cheek (min over the same flexion grid)."""
    best, who = _ORIG_ACA(g, X, thetas=thetas, ds_lat=ds_lat, rot_invariant_only=rot_invariant_only)
    th = np.round(np.concatenate([np.arange(-1.0, 145.0, 1.0), [145.0]]), 4) if thetas is None else thetas
    dj = g.rec.min_over_flex(X, th)
    m = dj < best
    best = np.where(m, dj, best)
    who = np.where(m, "joue_laterale", who).astype(object)
    return best, who


def supersede_field(g0, G):
    """On the mouth row, drop the Blender bone field where it is limited by the (unthinned) lateral cheek."""
    i_m = G.idx(sc.LAM_EDGE, G.phis[0])[0]
    Xr = g0.ray_points(np.full((len(G.phis), len(G.rs)), sc.LAM_EDGE), np.repeat(G.phis[:, None], len(G.rs), 1),
                       np.repeat(G.rs[None, :], len(G.phis), 0)).reshape(-1, 3)
    ana, who = _ORIG_ACA(g0, Xr, thetas=a2_b.THETAS1)
    ana, who = ana.reshape(len(G.phis), -1), who.reshape(len(G.phis), -1)
    f = G.z["arm_min"][i_m].copy()
    cheek = (who == "joue_laterale") & (ana < sc.CLEAR + 0.10)
    was_bad = f < sc.CLEAR
    G.z["arm_min"] = G.z["arm_min"].copy()
    G.z["arm_min"][i_m] = np.where(cheek, 99.0, f)
    return {"echantillons_rangee_bouche": int(f.size), "champ_sous_2m": int(was_bad.sum()),
            "champ_sous_2m_remplace_car_joue": int((was_bad & cheek).sum()),
            "champ_sous_2m_garde": int((was_bad & ~cheek).sum())}


def arc_needed(g, X0, rho_m, ldeg_len):
    """Arm-frame angles swept by the mouth section points (pocket beta in [0 ; bmax] at flexions -1 -> 145, and blades
    gamma - theta up to 1 + blade length): [min alpha_f + psi_lo ; max alpha_f + psi_hi]."""
    kxe = np.cross(g.k, g.e1h)
    V = X0 - g.O
    af = np.degrees(np.arctan2(V @ kxe, V @ g.e1h))
    Pdeg = math.degrees(a2_b.P_B / rho_m)
    bmax = Pdeg + (a2_b.THETA0 - a2_b.THETAS1[0])
    Ldeg = math.degrees(ldeg_len / rho_m)
    psi_lo = -math.ceil((bmax + 145.0) / a2_b.GSTEP) * a2_b.GSTEP - a2_b.GSTEP
    psi_hi = 1.0 + math.ceil(Ldeg / a2_b.GSTEP) * a2_b.GSTEP + a2_b.GSTEP
    # full depth MARGE deg beyond the last needed angle: a meridian 15 deg away is >= rho sin 15 > 0.45 cm from any
    # section point (rho >= 1.75), so the material coming back in the ramp cannot reach the 2 m zone
    info = {"marge_deg": MARGE, "alpha_f": [round(float(af.min()), 3), round(float(af.max()), 3)],
            "psi": [psi_lo, psi_hi], "rho_m": round(rho_m, 3),
            "arc_strictement_balaye_deg": round(float(af.max() + psi_hi - af.min() - psi_lo), 2)}
    return (float(af.min() + psi_lo - MARGE), float(af.max() + psi_hi + MARGE)), info


def window_alpha(g, G):
    """Arm-frame-at-flexion-0 angle range of the window lambda 0.85 -> 0.95, phi 220 -> 237, r over the section."""
    L, P, R = np.meshgrid(np.linspace(*WIN["lam"], 11), np.linspace(*WIN["phi"], 35), np.linspace(2.3, 3.8, 31),
                          indexing="ij")
    X = g.ray_points(L.ravel(), P.ravel(), R.ravel())
    V = X - g.O
    a = np.degrees(np.arctan2(V @ np.cross(g.k, g.e1h), V @ g.e1h))
    return float(a.min()), float(a.max())


def thickness_location(g, rec):
    """Thinnest point: rim corner (s = j1 - T, rho 1.8) at the middle of the arc; its forearm (lambda, phi) when it
    faces the mouth section (flexion where its forearm angle equals the section's median angle)."""
    kxe = np.cross(g.k, g.e1h)
    out = []
    for a_arm in (rec.arc[0], rec.mid, rec.arc[1]):
        t = math.radians(a_arm)
        Q = g.O + (g.j1 - rec.T) * g.k + g.p.rayon_tenon * (math.cos(t) * g.e1h + math.sin(t) * kxe)
        out.append({"alpha_bras_deg": round(a_arm, 2), "s": round(g.j1 - rec.T, 4), "rho": g.p.rayon_tenon,
                    "epaisseur_cm": round(g.p.epaisseur_joue - float(rec.depth(np.array([1.8]), np.array([a_arm]))[0]), 4),
                    "Q": Q})
    return out


def build(T, arc, repo):
    g = GeoV1(repo)
    g.rec = Recess(g, T, arc)
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--grille", required=True)
    ap.add_argument("--sil", required=True)
    ap.add_argument("--sortie", required=True)
    ap.add_argument("--T", type=float, default=T_MAX)
    ap.add_argument("--rapide", action="store_true", help="corridor only")
    ap.add_argument("--hors-cadre", action="store_true", help="allow T > 0.31 (information only, never retained)")
    a = ap.parse_args()
    assert a.T <= T_MAX + 1e-9 or a.hors_cadre
    sc.arm_clearance_analytic = aca_v1
    g0 = sc.Geo(RACINE)
    G = sc.Grille(a.grille)
    res = {"variante": "V1 amincissement local de la joue laterale", "base": "main 49600eb + scripts PR #53 (cc8a80f)",
           "T_cm": a.T, "rho_rampe": [RHO_A, RHO_B], "rampe_angulaire_deg": RAMP,
           "grille_sha256": hashlib.sha256(Path(a.grille).read_bytes()).hexdigest(),
           "sil_large_sha256": hashlib.sha256(Path(a.sil).read_bytes()).hexdigest()}
    res["champ_os_bras_L"] = supersede_field(g0, G)
    print("champ", res["champ_os_bras_L"])
    ch, TH = sc.flexmax_table(RACINE / "docs/FR3DV2-39-chiffrage-architectures-brutes/chiffrage.json", 10)
    oC = sc.SCEN["carbone"]["o"]
    Lb145 = a2_b.blade_len(ch, TH, oC, 145.0)
    # ---------------------------------------------------------------- arc: pass 1 from the window, pass 2 from section
    wa = window_alpha(g0, G)
    res["fenetre_alpha_bras_flexion0_deg"] = [round(wa[0], 3), round(wa[1], 3)]
    rho_guess = 1.85
    Pdeg = math.degrees(a2_b.P_B / rho_guess)
    arc1 = (wa[0] - (Pdeg + 4.0) - 145.0 - 0.5, wa[1] + 1.0 + math.degrees(Lb145 / rho_guess) + 0.5)
    g = build(a.T, arc1, RACINE)
    E = pa.Env(g, G)
    sec1 = a2_b.mouth_section(g, G, E)
    D45, D85 = sc.ceil_step(a2_b.stack("carbone")), sc.ceil_step(a2_b.stack("carbone") + sc.DR10)
    X85 = a2_b.section_points(g, sec1, D85, "contre_la_joue")
    X45 = a2_b.section_points(g, sec1, D45, "contre_la_joue")
    rho_m = float(np.median(g.hinge(X45)[1]))
    arc2, arcinfo = arc_needed(g, np.concatenate([X45, X85]), min(rho_m, float(np.median(g.hinge(X85)[1]))), Lb145)
    arc2 = (min(arc2[0], arc1[0]), max(arc2[1], arc1[1])) if False else arc2
    g = build(a.T, arc2, RACINE)
    E = pa.Env(g, G)
    section = a2_b.mouth_section(g, G, E)
    same = [(s.get("r_bas"), s.get("r_haut")) for s in section] == [(s.get("r_bas"), s.get("r_haut")) for s in sec1]
    res["arc"] = {"passe1_deg": [round(x, 3) for x in arc1], "pleine_profondeur_deg": [round(x, 3) for x in arc2],
                  "detail": arcinfo, "section_identique_passe1_passe2": same}
    res["geometrie_amincissement"] = g.rec.volume_stats()
    print("arc", res["arc"], res["geometrie_amincissement"])
    res["section_bouche"] = section
    dC = a2_b.stack("carbone")
    depths = {"carbone (pile exacte)": dC, "carbone (pile grille 0,05)": D45,
              "carbone + dr (exacte)": round(dC + sc.DR10, 4), "carbone + dr (grille 0,05)": D85,
              "carbone + dr + marge 0,05 (exacte)": round(dC + sc.DR10 + 0.05, 4)}
    res["deficits_bouche_grille"] = a2_b.deficit_table(section, depths)
    for k, v in res["deficits_bouche_grille"].items():
        print(k, v["rayons_ou_elle_tient"], "deficit", v["deficit_cm"], "marge", v["marge_cm"])
    # ---------------------------------------------------------------- continuous corridor (0.005 cm)
    need = round(dC + sc.DR10, 4)
    rows = []
    for j, ph in enumerate(G.phis):
        c = rt.corridor(g, G, E, j)
        if c is None:
            continue
        rf, dj = c.pop("rf"), c.pop("dj")
        c["deficit_pile_dr_cm"] = round(max(0.0, need - c["hauteur_cm"]), 4)
        c["deficit_pile_dr_marge_cm"] = round(max(0.0, need + 0.05 - c["hauteur_cm"]), 4)
        c["deficit_pile_seule_cm"] = round(max(0.0, dC - c["hauteur_cm"]), 4)
        rows.append(c)
    win = [r for r in rows if WIN["phi"][0] <= r["phi"] <= WIN["phi"][1]]
    worst = min(rows, key=lambda r: r["hauteur_cm"])
    res["couloir_continu"] = {"pile_dr_cm": need, "rayons": rows,
                              "hauteur_min_cm": worst["hauteur_cm"], "pire": worst,
                              "deficit_max_pile_dr_cm": max(r["deficit_pile_dr_cm"] for r in rows),
                              "deficit_max_pile_dr_marge_cm": max(r["deficit_pile_dr_marge_cm"] for r in rows),
                              "rayons_en_deficit_pile_dr": [r["phi"] for r in rows if r["deficit_pile_dr_cm"] > 0],
                              "limites_basses": sorted({x for r in win for x in r["limite_basse"]}),
                              "limites_hautes": sorted({x for r in win for x in r["limite_haute"]})}
    print("couloir", {k: v for k, v in res["couloir_continu"].items() if k not in ("rayons",)})
    if a.rapide:
        Path(a.sortie, f"v1_joue_rapide_T{int(round(a.T * 100)):03d}.json").write_text(
            json.dumps(res, ensure_ascii=False, indent=1, default=float), "utf-8")
        return
    # ---------------------------------------------------------------- flexion, blades / bone, pocket vs B3
    res["course"] = {}
    for nom, D in (("pile_carbone_0_45", D45), ("pile_carbone_dr_0_85", D85)):
        X0 = a2_b.section_points(g, section, D, "contre_la_joue")
        rho_m = float(np.median(g.hinge(X0)[1]))
        tv = a2_b.travel(g, G, E, X0, a2_b.P_B, Lb145, rho_m)
        fm_rule = sc.flexmax(ch, TH, a2_b.P_B, a2_b.N, oC)
        fail = tv["premier_echec"]
        bmax = math.degrees(a2_b.P_B / rho_m) + (a2_b.THETA0 - a2_b.THETAS1[0])
        out = {"pile_cm": D, "points_section": int(len(X0)),
               "flexion_max_regle_deg": fm_rule,
               "flexion_max_deg": min(fm_rule, fail["flexion_deg"] - 1.0) if fail else fm_rule,
               "course": {k: v for k, v in tv.items() if k != "tous_les_5deg"},
               "poche_vs_B3": a2_b.pocket_vs_b3(g, X0, 0.0, bmax, G)}
        res["course"][nom] = out
        print(nom, out["flexion_max_deg"], out["course"]["degagement_min_lame_entiere_cm"],
              out["course"]["degagement_min_par_piece_bras_cm"], out["poche_vs_B3"])
    # ---------------------------------------------------------------- stops, tenon, B3 untouched
    import fr3d.articulations.b3_coude as B3
    p = g.p
    # the cut lives at s >= j1 - T; tenon at s <= largeur_tenon / 2; inner face of the cheek (s = j0) untouched
    res["butees_et_tenon"] = {
        "butees": a2_b.stops(g),
        "butees_pieces": "fut avant-bras / pont (flexion) et bec / pont (extension) : la joue n'y intervient pas",
        "jeu_axial_tenon_joue_cm": round(g.j0 - p.largeur_tenon / 2, 4),
        "face_mediale_joue_s_cm": g.j0, "amincissement_commence_a_s_cm": round(g.j1 - a.T, 4),
        "distance_amincissement_tenon_cm": round(g.j1 - a.T - p.largeur_tenon / 2, 4),
        "controles_propres_L": B3.controles_propres("L"),
        "b3_coude_py": a2_b.git_blob("fr3d/articulations/b3_coude.py")}
    print("butees", res["butees_et_tenon"])
    loc = thickness_location(g, g.rec)
    for L_ in loc:
        Q = L_.pop("Q")
        # forearm coordinates of Q at the flexion where it faces the middle of the mouth section
        kxe = np.cross(g.k, g.e1h)
        V = Q - g.O
        aq = math.degrees(math.atan2(V @ kxe, V @ g.e1h))
        th = ((-110.0 - aq) + 540.0) % 360.0 - 180.0
        lam, phi, r = g.cyl_coords(g.rot_k(Q[None], th))
        L_.update({"flexion_ou_il_fait_face_a_la_bouche_deg": round(th, 2),
                   "lambda": round(float(lam[0]), 3), "phi": round(float(phi[0]), 2), "r": round(float(r[0]), 3)})
    res["epaisseur_min"] = {"cm": round(p.epaisseur_joue - a.T, 4), "ou": loc}
    # ---------------------------------------------------------------- arm skin (voxels), both piles
    z = np.load(a.sil)
    Gs = sc.Grille(a.grille)
    Gs.w_lams, Gs.w_phis, Gs.w_rs = z["w_lams"], z["w_phis"], z["w_rs"]
    Gs.z["w_sil"] = z["w_sil"]
    e = json.loads((RACINE / "fr3d/articulations/enveloppes.json").read_text("utf-8"))
    h = e["h_cm"]
    th_ref = float(e["pose_reference"]["q"]["B3.L.flexion"])
    gab = rt.GabLookup(ce.de_rle(e["segments"]["bras.L"]["gabarit"]["plages"]))
    res["peau_bras_L_voxels"] = {}
    for V in (0.025,):
        pv.V = V
        for nom, D in (("pile_carbone_0_45", D45), ("pile_carbone_dr_0_85", D85)):
            X0 = pv.section_fine(g, section, D)
            rho_m = float(np.median(g.hinge(X0)[1]))
            bmax = math.degrees(a2_b.P_B / rho_m) + (a2_b.THETA0 - a2_b.THETAS1[0])
            r = pv.measure(g, Gs, gab, h, th_ref, X0, bmax)
            r["points_section"] = int(len(X0))
            res["peau_bras_L_voxels"][f"{nom}@{V}"] = r
            print("peau", nom, V, r)
    Path(a.sortie, f"v1_joue_T{int(round(a.T * 100)):03d}.json").write_text(
        json.dumps(res, ensure_ascii=False, indent=1, default=float), "utf-8")


if __name__ == "__main__":
    main()
