"""FR3DV2-39 sector 10 — common geometry for the three tracks (numpy only, no Blender).

The B3 elbow is a pure hinge: every arm piece and every forearm piece is rebuilt here from fr3d/articulations/b3_coude.py
(unchanged parameters) as an ANALYTIC solid, in the rest frame (forearm and arm local frames = rest world, flexion 0).
The lateral cheek (joue_laterale) is a tube around the hinge axis omega: in hinge coordinates (s along k from the centre
O, rho = distance to omega) it is the rectangle s in [j0, j1] = [1.25, 2.05], rho in [0.5, 1.8], whatever the flexion.

Pocket band Z (same definition as PR #51, mesure_s10.Carve 'conforme'): on the rays of the forearm frame (origin on the
forearm axis, lambda along it, phi around it; ray grid 0.05 cm x 0.5625 deg, sector 10 = phi 213.75 -> 236.25), the
radial band (r_os ; r_os + depth] above the last bone sample of the ray, depth rounded UP to the 0.05 grid.

Membership rule (PR #51, unchanged): a point may belong to the forearm pocket if it stays >= 2 m = 0.35 cm from the ARM
BONE at every flexion -1 -> 145 deg.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

CLEAR = 0.35                                 # 2 m, fr3d.checks.enveloppes.seuil_fixe() (unchanged)
STEP = 0.05                                  # radial step of the map (pas_rayon_cm)
PHI10 = (213.75, 236.25)
DPHI = 22.5 / 40
THETAS = np.round(np.concatenate([np.arange(-1.0, 145.0, 0.25), [145.0]]), 4)   # PR #51 flexion grid
# required depths, sector 10 forearm side (deficit.json): stack n.t + (n+1).g at n = 4, with / without delta r 0.37
DEPTHS = {"carbone": 0.44, "carbone+dr": 0.81, "impression": 0.73, "impression+dr": 1.0989}
SCEN = {"impression": {"t": 0.12, "g": 0.05}, "carbone": {"t": 0.06, "g": 0.04}}   # FR3DV2-24 / hybride sect. 2.3
for _s in SCEN.values():
    _s["o"] = _s["g"] / math.tan(math.radians(5.0))
DR10 = 0.37                                  # delta r at sector 10 (deficit note)
LAM_EDGE = 0.90                              # forearm shell edge lambda+ at sector 10 (deficit note sect. 1.1)


def ceil_step(x):
    return math.ceil(round(x / STEP, 6)) * STEP


class Geo:
    def __init__(self, repo):
        sys.path.insert(0, str(Path(repo).resolve()))
        from fr3d.articulations import b3_coude as B3
        from fr3d.articulations import b4_poignet as B4
        self.B3 = B3
        p = self.p = B3.PARAMS
        self.O = np.array(B3.centre("L"), float)
        ax = {k: np.array(v, float) for k, v in B3.axes_gauche().items()}
        self.k, self.a, self.f, self.e1h = ax["k"], ax["a"], ax["f"], ax["e1"]
        P1 = np.array(B4.centre("L"), float)
        u = P1 - self.O
        self.L = float(np.linalg.norm(u))
        self.u = u / self.L
        av = np.array((0.0, -1.0, 0.0))
        e1 = av - self.u * (av @ self.u)
        self.e1 = e1 / np.linalg.norm(e1)
        self.e2 = np.cross(self.u, self.e1)
        self.j0 = p.largeur_tenon / 2 + p.jeu_axial
        self.j1 = self.j0 + p.epaisseur_joue
        self.dp = p.distance_pont
        self.L_b = B3.longueur_fut("bras") + B3.RECOUVREMENT["bras"]
        self.L_ab = B3.longueur_fut("avant_bras") + B3.RECOUVREMENT["avant_bras"]
        self.ral = p.rayon_axe + p.jeu_radial
        self.bec_dir = np.array(B3._polaire(p, B3.angle_bec_deg(p)), float)

    # ---------------------------------------------------------------- coordinates
    def ray_points(self, lam, phi, r):
        th = np.radians(phi)
        d = np.cos(th)[..., None] * self.e1 + np.sin(th)[..., None] * self.e2
        return self.O + np.asarray(lam, float)[..., None] * self.u + np.asarray(r, float)[..., None] * d

    def cyl_coords(self, X):
        V = X - self.O
        lam = V @ self.u
        a, b = V @ self.e1, V @ self.e2
        return lam, np.degrees(np.arctan2(b, a)) % 360.0, np.hypot(a, b)

    def hinge(self, X):
        V = X - self.O
        s = V @ self.k
        rho = np.linalg.norm(V - s[..., None] * self.k, axis=-1)
        return s, rho

    def rot_k(self, X, ang_deg):
        """Rotation by ang_deg about the hinge axis (through O, direction +k)."""
        t = math.radians(ang_deg)
        k = self.k
        V = X - self.O
        c, s_ = math.cos(t), math.sin(t)
        return self.O + V * c + np.cross(k, V) * s_ + np.outer(V @ k, k) * (1 - c)

    def fa_to_arm(self, X, theta):
        """Forearm local -> arm local at flexion theta: rotation about kf = -k by theta (Mouvement 'flexion')."""
        return self.rot_k(X, -theta)

    # ---------------------------------------------------------------- analytic solids
    @staticmethod
    def _seg_dist(X, c, w, t0, t1, r0, r1):
        V = X - c
        t = V @ w
        q = np.linalg.norm(V - t[..., None] * w, axis=-1)
        dt = np.maximum(t0 - t, t - t1)
        dr = np.maximum(r0 - q, q - r1)
        return np.hypot(np.maximum(dt, 0), np.maximum(dr, 0)) + np.minimum(np.maximum(dt, dr), 0)

    def d_joue_lat(self, X, ds=0.0, r_out=None):
        p = self.p
        return self._seg_dist(X, self.O, self.k, self.j0 + ds, self.j1 + ds, p.rayon_axe,
                              p.rayon_tenon if r_out is None else r_out)

    def arm_pieces(self, ds_lat=0.0):
        """(name, c, w, t0, t1, r0, r1) of the B3 arm pieces (humerus side), rest frame. ds_lat moves the lateral
        cheek and its chape arm along k (track c)."""
        p, O, k, e1 = self.p, self.O, self.k, self.e1h
        j0, j1, dp = self.j0, self.j1, self.dp
        pont_c = O + e1 * dp
        r_bc = p.epaisseur_joue / 2
        return [
            ("axe", O, k, -(j1 + p.depassement_axe), j1 + p.depassement_axe + max(ds_lat, 0), 0.0, p.rayon_axe),
            ("joue_laterale", O, k, j0 + ds_lat, j1 + ds_lat, p.rayon_axe, p.rayon_tenon),
            ("joue_mediale", O, k, -j1, -j0, p.rayon_axe, p.rayon_tenon),
            ("pont", pont_c, k, -j1, j1 + min(ds_lat, 0) * 0 + max(ds_lat, 0), 0.0, p.rayon_pont),
            ("fut_bras", pont_c, self.a, 0.0, self.L_b - dp, 0.0, p.rayon_fut_bras),
            ("bras_chape_lateral", O + k * (j0 + r_bc + ds_lat), e1, 0.0, dp, 0.0, r_bc),
            ("bras_chape_medial", O - k * (j0 + r_bc), e1, 0.0, dp, 0.0, r_bc),
        ]

    def d_arm(self, Y, ds_lat=0.0, detail=False):
        """Signed distance of ARM-frame points to the analytic B3 arm bone (union of pieces)."""
        ds = {n: self._seg_dist(Y, c, w, t0, t1, r0, r1) for n, c, w, t0, t1, r0, r1 in self.arm_pieces(ds_lat)}
        m = np.min(np.stack(list(ds.values())), axis=0)
        return (m, ds) if detail else m

    def fa_bone(self, X, tenon_s_max=None, tol=0.0):
        """Inside the forearm B3 bone (tenon, fut_avant_bras, bec), forearm frame (deeper than tol)."""
        p = self.p
        smax = p.largeur_tenon / 2 if tenon_s_max is None else tenon_s_max
        ten = self._seg_dist(X, self.O, self.k, -p.largeur_tenon / 2, smax, self.ral, p.rayon_tenon) <= -tol
        fut = self._seg_dist(X, self.O, self.f, self.ral + 0.25, self.L_ab, 0.0, p.rayon_fut_avant_bras) <= -tol
        bec = self._seg_dist(X, self.O, self.bec_dir, self.ral + 0.25, self.dp, 0.0, p.rayon_bec) <= -tol
        return ten | fut | bec


class Grille:
    """Blender export (grille_s10.npz): fields on the sector-10 ray grid and on a wide grid."""

    def __init__(self, path):
        z = np.load(path)
        self.z = {k: z[k] for k in z.files}
        for k in ("lams", "phis", "rs", "w_lams", "w_phis", "w_rs", "thetas", "Ts"):
            setattr(self, k, self.z[k])
        self.voisins = sorted(k.split("|", 1)[1] for k in self.z if k.startswith("marge|"))

    def idx(self, lam, phi):
        i = int(round((lam - self.lams[0]) / 0.05))
        j = int(round((phi - self.phis[0]) / DPHI))
        return i, j

    def r_os(self, i, j):
        fa = self.z["fa"][i, j]
        b = np.nonzero(fa <= 0)[0]
        return int(b.max()) if len(b) else None

    def r_os_table(self):
        """r_os (cm) per fine-grid ray, NaN where the ray meets no bone."""
        if not hasattr(self, "_rb"):
            fa = self.z["fa"] <= 0
            last = np.where(fa, np.arange(fa.shape[2])[None, None, :], -1).max(2)
            self._rb = np.where(last >= 0, self.rs[np.maximum(last, 0)], np.nan)
        return self._rb

    def in_band(self, g, X, lam0, lam1, depth):
        """Vectorised PR #51 band test (nearest ray of the fine grid, radial band (r_os ; r_os + depth])."""
        lam, phi, r = g.cyl_coords(X)
        i = np.rint((lam - self.lams[0]) / 0.05).astype(int)
        j = np.rint((phi - self.phis[0]) / DPHI).astype(int)
        ok = (lam >= lam0 - 0.025) & (lam <= lam1 + 0.025) & (j >= 0) & (j < len(self.phis)) & (i >= 0) & (i < len(self.lams))
        out = np.zeros(len(X), bool)
        rb = self.r_os_table()[i[ok], j[ok]]
        out[ok] = np.isfinite(rb) & (r[ok] > rb + 1e-9) & (r[ok] <= rb + depth + 1e-9)
        return out

    def in_sil(self, g, X):
        lam, phi, r = g.cyl_coords(X)
        v = self.wide_lookup(lam, phi, r, "w_sil")
        return np.nan_to_num(v, nan=-1.0) >= 0

    def wide_lookup(self, lam, phi, r, key):
        """Trilinear lookup on the wide grid (lambda 0.1 cm, phi 1.125 deg, r 0.05 cm); NaN outside it."""
        wl, wp, wr = self.w_lams, self.w_phis, self.w_rs
        fi = (np.asarray(lam, float) - wl[0]) / 0.1
        fj = (((np.asarray(phi, float) - wp[0]) + 360.0) % 360.0) / 1.125
        fm = (np.asarray(r, float) - wr[0]) / 0.05
        i, j, m = np.floor(fi).astype(int), np.floor(fj).astype(int), np.floor(fm).astype(int)
        ok = (i >= 0) & (i < len(wl) - 1) & (j >= 0) & (j < len(wp) - 1) & (m >= 0) & (m < len(wr) - 1)
        out = np.full(np.shape(fi), np.nan)
        if ok.any():
            a, b, c = fi[ok] - i[ok], fj[ok] - j[ok], fm[ok] - m[ok]
            V = self.z[key]
            I, J, M = i[ok], j[ok], m[ok]
            acc = 0.0
            for di, wa in ((0, 1 - a), (1, a)):
                for dj, wb in ((0, 1 - b), (1, b)):
                    for dm, wc in ((0, 1 - c), (1, c)):
                        acc = acc + wa * wb * wc * V[I + di, J + dj, M + dm]
            out[ok] = acc
        return out


def arm_clearance_analytic(g, X, thetas=None, ds_lat=0.0, rot_invariant_only=False):
    """min over the flexion grid of the signed distance of forearm points X to the analytic B3 arm bone.
    The two cheeks and the pin are solids of revolution about omega: their distance does not depend on the flexion
    (computed once); the bridge, the chape arms and the arm shaft are swept over the grid. -> (min, argmin piece)."""
    thetas = np.round(np.concatenate([np.arange(-1.0, 145.0, 1.0), [145.0]]), 4) if thetas is None else thetas
    pieces = g.arm_pieces(ds_lat)
    inv = {"axe", "joue_laterale", "joue_mediale"}
    best = np.full(len(X), np.inf)
    who = np.full(len(X), "", dtype=object)
    for n, c, w, t0, t1, r0, r1 in pieces:
        if n in inv:
            d = g._seg_dist(X, c, w, t0, t1, r0, r1)
            m = d < best
            best[m], who[m] = d[m], n
    if rot_invariant_only:
        return best, who
    for th in thetas:
        Y = g.fa_to_arm(X, th)
        for n, c, w, t0, t1, r0, r1 in pieces:
            if n in inv:
                continue
            d = g._seg_dist(Y, c, w, t0, t1, r0, r1)
            m = d < best
            best[m], who[m] = d[m], n
    return best, who


def places(G, g, lam_min=0.0, lam_max=5.0, ds_lat=0.0, analytique=True):
    """Per ray of the fine grid (lambda x phi): r_os (cm), and the AVAILABLE depth above the bone under the PR #51
    retreat rule (run from the bone while: inside the silhouette, outside the forearm bone, every other forearm pair
    margin >= 0.35, and >= 0.35 from the ARM BONE at every flexion), with two arm-bone measures:
      'champ'      : the bras.L site field of the Blender cache (h 0.5 cm, trilinear; = PR #51 method), 1 deg grid
      'analytique' : the B3 pieces rebuilt analytically (exact cheek), 1 deg grid for the non-revolution pieces
    plus 'publie' = same run with the published rule (bras.L pair margin >= 0.35) = PR #51 'avant'."""
    z = G.z
    li = np.nonzero((G.lams >= lam_min - 1e-9) & (G.lams <= lam_max + 1e-9))[0]
    rs = G.rs
    out = {k: np.full((len(li), len(G.phis)), np.nan) for k in ("r_os", "champ", "analytique", "publie")}
    cause = {k: np.full((len(li), len(G.phis)), "", dtype=object) for k in ("champ", "analytique")}
    others = [v for v in G.voisins if v != "bras.L"]
    for a, i in enumerate(li):
        X = g.ray_points(np.full((len(G.phis), len(rs)), G.lams[i]), np.repeat(G.phis[:, None], len(rs), 1),
                         np.repeat(rs[None, :], len(G.phis), 0))
        if analytique:
            ana, who = arm_clearance_analytic(g, X.reshape(-1, 3), ds_lat=ds_lat)
            ana, who = ana.reshape(X.shape[:2]), who.reshape(X.shape[:2])
        for j in range(len(G.phis)):
            fa = z["fa"][i, j]
            b = np.nonzero(fa <= 0)[0]
            if not len(b):
                continue
            i0 = int(b.max())
            out["r_os"][a, j] = rs[i0]
            base = (fa >= 0) & (z["sil"][i, j] >= 0)
            for v in others:
                base &= z["marge|" + v][i, j] >= CLEAR
            tests = {"champ": z["arm_min"][i, j] >= CLEAR, "publie": z["marge|bras.L"][i, j] >= CLEAR}
            if analytique:
                tests["analytique"] = ana[j] >= CLEAR
            for k_, ok in tests.items():
                okk = base & ok
                bad = np.nonzero(~okk[i0 + 1:])[0]
                i1 = i0 + 1 + (int(bad.min()) if len(bad) else len(rs) - i0 - 1)
                out[k_][a, j] = round(float(rs[i1 - 1] - rs[i0]) if i1 - 1 > i0 else 0.0, 3)
                if k_ in cause:
                    m = min(i1, len(rs) - 1)
                    c_ = ("silhouette" if z["sil"][i, j][m] < 0 else
                          "autre voisin" if any(z["marge|" + v][i, j][m] < CLEAR for v in others) else
                          "os avant-bras" if fa[m] < 0 else
                          ("os bras.L : " + (who[j][m] if analytique and k_ == "analytique" else "champ")) if not ok[m]
                          else "fin de grille")
                    cause[k_][a, j] = c_
    return G.lams[li], out, cause


def flexmax_table(chiffrage_path, sector=10):
    """Sector distances edge to edge, lines x angles (-1 -> 145, 1 deg), from the published chiffrage.json."""
    c = json.loads(Path(chiffrage_path).read_text(encoding="utf-8"))
    ch = np.array(c["secteurs"][str(sector)]["corde_par_paire"], float)
    return ch, np.arange(-1.0, 145.01, 1.0)


def flexmax(ch, TH, P, n, o):
    """Largest flexion theta such that n blades with a pocket of length P cover [-1 ; theta] on every line
    (hybride.py rule: n (d_min + P - o) >= d_max + o, d_min + P > o, over the angle range)."""
    best = None
    for j in range(len(TH)):
        sub = ch[:, : j + 1]
        mn, mx = sub.min(1), sub.max(1)
        if np.all(mn + P > o) and np.all(n * (mn + P - o) >= mx + o):
            best = float(TH[j])
        else:
            break
    return best


def voxel_volume(X, h=0.05):
    """Volume of a dense point cloud, counted on a voxel grid of side h (cm3)."""
    return round(len(np.unique(np.floor(X / h).astype(np.int64), axis=0)) * h ** 3, 3)


def P_required(ch, TH, n, o, theta_max):
    sub = ch[:, : int(np.where(TH == theta_max)[0][0]) + 1]
    return float(max(0.0, ((sub.max(1) + o) / n + o - sub.min(1)).max()))
