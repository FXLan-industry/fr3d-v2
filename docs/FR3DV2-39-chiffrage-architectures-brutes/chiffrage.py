"""FR3DV2-39 paper costing of three elbow covering architectures (no Blender, read-only).

Reads (never writes): the A1 session cache (rest skin of U at the 17 deg reference, pilot weights, sectors,
prep.json) and the published kinematics through the repo's own numpy modules (ce.Cinematique).
Rigid skin only is posed (w == 0 with bras.L, w == 1 with its forearm site): it is the skin under the published
envelopes, i.e. the shell edges. Output: JSON of per-sector edge distances d(theta) and derived numbers.
"""
import json, sys
from pathlib import Path
import numpy as np

REPO = Path("C:/Sessions/_workdirs/fr3dv2-39-chiffrage-architectures-20261213_235324_7491bd/repo")
sys.path.insert(0, str(REPO))
from fr3d.checks import chair_coude as cc  # noqa: E402
from fr3d.checks import chair_deformable as cd  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402

SORTIE = Path("C:/Sessions/_workdirs/fr3dv2-39-a1-arep-20261213_223744_cecce8/sortie")
OUT = sys.argv[1]
DDL = "B3.L.flexion"
SITES = ("bras.L", "avant_bras.L", "radius.L")

prep = json.loads((SORTIE / "prep.json").read_text(encoding="utf-8"))
rap = json.loads((SORTIE / "deformable.json").read_text(encoding="utf-8"))
D = np.load(SORTIE / "deformable.npz")
X0 = D["peau_X"]; w = D["peau_w"]; sec = D["peau_secteur"]; kb = D["peau_kb"]
b = rap["bande"]
axe, lo, hi = b["axe"], np.array(b["lo_cm"]), np.array(b["hi_cm"])
W = hi - lo
cin = ce.Cinematique(ce.ddl_depuis_artefacts(REPO))
q_ref = prep["q_ref"]
REF = float(q_ref[DDL])
T_ref = {s: np.array(cin.monde(s, q_ref), float) for s in SITES}
Td_inv = cc.inv(T_ref["avant_bras.L"])
lam, phi, sect, rho = cd.coordonnees(cc.appliquer(Td_inv, X0), axe)
phi = np.degrees(phi)
res = {"REF": REF, "accord_secteurs": float((sect == sec).mean())}

# site of each rigid vertex
site = np.full(len(X0), -1)
site[w <= 0.0] = 0
site[w >= 1.0] = 1 + kb[w >= 1.0]


def M(angle):
    q = dict(q_ref); q[DDL] = float(angle)
    return [np.array(cin.monde(s, q), float) @ cc.inv(T_ref[s]) for s in SITES]


THETAS = np.arange(-1.0, 145.01, 1.0)
MS = {float(t): M(t) for t in THETAS}


def pose(idx, theta):
    out = np.empty((len(idx), 3))
    Ms = MS[float(theta)]
    for s in range(3):
        m = site[idx] == s
        if m.any():
            out[m] = cc.appliquer(Ms[s], X0[idx[m]])
    return out


# hinge axis from the kinematics (forearm motion between ref and 145), for levers
Rf = MS[145.0][1][:3, :3]; tf = MS[145.0][1][:3, 3]
ang = np.degrees(np.arccos(np.clip((np.trace(Rf) - 1) / 2, -1, 1)))
om = np.array([Rf[2, 1] - Rf[1, 2], Rf[0, 2] - Rf[2, 0], Rf[1, 0] - Rf[0, 1]]); om /= np.linalg.norm(om)
P, *_ = np.linalg.lstsq(np.eye(3) - Rf, tf, rcond=None)
P0, u, _L, e1, e2 = cd.repere(axe)
P0w = cc.appliquer(T_ref["avant_bras.L"], np.array([P0]))[0]
uw = T_ref["avant_bras.L"][:3, :3] @ u
P = P + om * np.dot(P0w - P, om)
res["charniere"] = dict(angle_145=float(ang), omega=om.tolist(), point=P.tolist(),
                        angle_axe_avant_bras_deg=float(np.degrees(np.arccos(abs(om @ uw)))),
                        distance_axe_P0_cm=float(np.linalg.norm(np.cross(P0w - P, om))))
# arm site rigid check
res["bras_immobile"] = float(np.abs(MS[145.0][0] - np.eye(4)).max())


def hinge_coords(x):
    v = x - P
    z = v @ om
    r = v - np.outer(z, om)
    return np.linalg.norm(r, axis=1), z, r


def arc_len(xa, xb):
    ra, za, va = hinge_coords(xa); rb, zb, vb = hinge_coords(xb)
    a_ = np.arccos(np.clip(np.sum(va * vb, 1) / (ra * rb), -1, 1))
    return np.sqrt(((ra + rb) / 2 * a_) ** 2 + (za - zb) ** 2 + (ra - rb) ** 2)


def dphi_of(k):
    return (phi - k * 22.5 + 180) % 360 - 180


def outer(idx, dp):
    bins = np.round(dp[idx] / 1.5).astype(int)
    keep = []
    for bb in np.unique(bins):
        ii = idx[bins == bb]
        keep.append(ii[np.argmax(rho[ii])])
    return np.array(keep)


def edge_pairs(k, lam_a=None, lam_b=None, tol=0.3, core=5.625):
    lam_a = lo[k] if lam_a is None else lam_a
    lam_b = hi[k] if lam_b is None else lam_b
    dp = dphi_of(k)
    in_core = np.abs(dp) <= core
    A = np.where(in_core & (site == 0) & (np.abs(lam - lam_a) <= tol))[0]
    B = np.where(in_core & (site >= 1) & (np.abs(lam - lam_b) <= tol))[0]
    if len(A) == 0 or len(B) == 0:
        return None
    A, B = outer(A, dp), outer(B, dp)
    return np.array([(i, B[np.argmin(np.abs(dp[B] - dp[i]))]) for i in A])


def distances(pairs, thetas=THETAS):
    xa = X0[pairs[:, 0]]
    ch = np.zeros((len(thetas), len(pairs))); ar = np.zeros_like(ch)
    for i, th in enumerate(thetas):
        xb = pose(pairs[:, 1], th)
        ch[i] = np.linalg.norm(xb - xa, axis=1)
        ar[i] = arc_len(xa, xb)
    return ch, ar


def summary(v):
    med = np.median(v, 1)
    return dict(ref=float(med[THETAS == REF][0]), m1=float(med[0]), d135=float(med[THETAS == 135.0][0]),
                d145=float(med[-1]), min=float(med.min()), th_min=float(THETAS[med.argmin()]),
                max=float(med.max()), th_max=float(THETAS[med.argmax()]),
                min_pire=float(v.min()), max_pire=float(v.max()),
                ratio_pire=float((v.max(0) / np.maximum(v.min(0), 1e-6)).max()))


secteurs = {}
for k in range(16):
    pr = edge_pairs(k)
    if pr is None:
        pr = edge_pairs(k, tol=0.6)
    if pr is None:
        secteurs[k] = {"vide": True}; continue
    ch, ar = distances(pr)
    ra, za, _ = hinge_coords(X0[pr[:, 0]]); rb, zb, _ = hinge_coords(pose(pr[:, 1], REF))
    secteurs[k] = dict(paires=int(len(pr)), W=float(W[k]), lo=float(lo[k]), hi=float(hi[k]),
                       r_charniere_bord_bras=float(np.median(ra)), r_charniere_bord_avb=float(np.median(rb)),
                       z_charniere_bord_bras=float(np.median(za)),
                       corde=summary(ch), arc=summary(ar),
                       corde_par_angle=[float(x) for x in np.median(ch, 1)],
                       corde_par_paire=ch.T.tolist())
res["secteurs"] = secteurs
res["lambda_max_peau_rigide_avb"] = float(lam[site >= 1].max())
res["lambda_min_peau_rigide_bras"] = float(lam[site == 0].min())
res["plafonds"] = [b.get("plafond_proximal_cm"), b.get("plafond_distal_cm")]

# (c) move the forearm rigid/soft boundary distally (arm edge fixed at lo_k), theta in [-1, 135]
sel = THETAS <= 135.0
c_res = {}
for k in range(16):
    rows = []
    for lb in np.arange(max(hi[k], lo[k] + 0.25), 23.0, 0.5):
        pr = edge_pairs(k, lam_b=lb, tol=0.25)
        if pr is None or len(pr) < 2:
            continue
        ch, ar = distances(pr, THETAS[sel])
        rch = ch.max(0) / np.maximum(ch.min(0), 1e-6)
        # largest flexion theta_hi such that every pair keeps max/min <= 1 + eps over [-1, theta_hi]
        th_ok = {}
        for eps in (0.3, 0.5, 1.0):
            best = None
            for j in range(len(THETAS[sel])):
                sub = ch[: j + 1]
                if (sub.max(0) / sub.min(0)).max() <= 1 + eps:
                    best = float(THETAS[sel][j])
                else:
                    break
            th_ok[str(eps)] = best
        rb_, _, _ = hinge_coords(pose(pr[:, 1], REF))
        rows.append(dict(lam_b=float(lb), paires=int(len(pr)), ratio_med=float(np.median(rch)), ratio_pire=float(rch.max()),
                         dmin=float(np.median(ch.min(0))), dmax=float(np.median(ch.max(0))),
                         dref=float(np.median(ch[THETAS[sel] == REF])), theta_max_eps=th_ok,
                         r_charniere=float(np.median(rb_))))
    c_res[k] = rows
res["c_deplacement"] = c_res

# (b) crease gap: smallest distance between rigid arm skin and posed rigid forearm skin in the anterior sectors
ANT = (14, 15, 0, 1, 2, 3)
mant = np.isin(sect, ANT)
iA = np.where(mant & (site == 0) & (lam > lo.min() - 1))[0]
iB = np.where(mant & (site >= 1))[0]
gap = {}
for th in (60.0, 90.0, 100.0, 110.0, 113.0, 120.0, 130.0, 135.0, 140.0, 145.0):
    xb = pose(iB, th)
    dmin = np.inf
    for s0 in range(0, len(iA), 2000):
        xa = X0[iA[s0:s0 + 2000]]
        d2 = ((xa[:, None, :] - xb[None, :, :]) ** 2).sum(-1)
        dmin = min(dmin, float(np.sqrt(d2.min())))
    gap[str(th)] = dmin
res["b_pli_ecart_min_peau_rigide_cm"] = gap
res["b_effectifs"] = [int(len(iA)), int(len(iB))]
json.dump(res, open(OUT, "w", encoding="utf-8"), indent=1)
print("ok")
