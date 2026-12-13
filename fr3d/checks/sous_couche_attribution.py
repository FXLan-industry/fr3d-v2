"""FR3DV2-24, phase 2, passe 2 du coude — attribution de M2 PIÈCE PAR PIÈCE (numpy seul, sans Blender).

M2 de la passe (fr3d/blender/sous_couche.py) est la distance au plus proche point de l'UNION des surfaces des pièces
d'un site, signée négative si le point est dans au moins une pièce. Quand deux pièces d'un même site se recouvrent, un
point enfoui dans l'une peut être proche de la surface de l'autre (surface intérieure à l'union) : la profondeur
publiée est alors SOUS-ESTIMÉE. Ce module recalcule, pour les sommets sous e_min, la distance signée à CHAQUE pièce :
la profondeur dans une pièce est une borne inférieure exacte de la profondeur dans l'union.

Il sert à trois choses (docs/FR3DV2-24-sous-couche.md § 9.4) : dire quelle pièce porte chaque pénétration ; ce que
devient M2 quand on retire une pièce de l'équation (« sans l'humérus ») ; et contrôler le recalcul contre la passe
(même M2 au plafond e_min près, là où les pièces ne se recouvrent pas).
"""
from __future__ import annotations

import numpy as np


def dist_point_triangles(P: np.ndarray, A: np.ndarray, B: np.ndarray, C: np.ndarray) -> np.ndarray:
    """Distances exactes de chaque point de P (n, 3) à chaque triangle (A, B, C) (m, 3) -> (n, m).
    Plus proche point d'un triangle par régions de Voronoï (Ericson, Real-Time Collision Detection § 5.1.5)."""
    P = P[:, None, :]
    ab, ac = (B - A)[None], (C - A)[None]
    ap, bp, cp = P - A[None], P - B[None], P - C[None]
    d1, d2 = (ab * ap).sum(-1), (ac * ap).sum(-1)
    d3, d4 = (ab * bp).sum(-1), (ac * bp).sum(-1)
    d5, d6 = (ab * cp).sum(-1), (ac * cp).sum(-1)
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2

    def sur(x):
        return np.where(np.abs(x) < 1e-30, 1e-30, x)
    den = sur(va + vb + vc)
    v, w = vb / den, vc / den
    Q = A[None] + ab * v[..., None] + ac * w[..., None]            # intérieur de la face
    regions = (   # (masque, point) — appliqués dans l'ordre, les sommets en dernier (ils priment)
        ((vc <= 0) & (d1 >= 0) & (d3 <= 0), A[None] + (d1 / sur(d1 - d3))[..., None] * ab),
        ((vb <= 0) & (d2 >= 0) & (d6 <= 0), A[None] + (d2 / sur(d2 - d6))[..., None] * ac),
        ((va <= 0) & (d4 - d3 >= 0) & (d5 - d6 >= 0),
         B[None] + ((d4 - d3) / sur((d4 - d3) + (d5 - d6)))[..., None] * (C - B)[None]),
        ((d1 <= 0) & (d2 <= 0), np.broadcast_to(A[None], Q.shape)),
        ((d3 >= 0) & (d4 <= d3), np.broadcast_to(B[None], Q.shape)),
        ((d6 >= 0) & (d5 <= d6), np.broadcast_to(C[None], Q.shape)),
    )
    for masque, X in regions:
        Q = np.where(masque[..., None], X, Q)
    return np.linalg.norm(P - Q, axis=-1)


def distance_maillage(P: np.ndarray, co: np.ndarray, tri: np.ndarray, bloc: int = 64) -> np.ndarray:
    """Distance non signée de chaque point au maillage (co, tri)."""
    A, B, C = co[tri[:, 0]], co[tri[:, 1]], co[tri[:, 2]]
    out = np.empty(len(P))
    for i in range(0, len(P), bloc):
        out[i:i + bloc] = dist_point_triangles(P[i:i + bloc], A, B, C).min(1)
    return out


RAYONS = (np.array([1.0, 1e-4, 2e-4]), np.array([2e-4, 1.0, 1e-4]), np.array([1e-4, 2e-4, 1.0]))


def dedans(P: np.ndarray, co: np.ndarray, tri: np.ndarray) -> np.ndarray:
    """Dans le maillage fermé (co, tri) : parité de trois rayons presque axiaux (Möller–Trumbore), vote 2 sur 3 —
    même principe que `enveloppes.point_dedans` (parité par pièce)."""
    A, B, C = co[tri[:, 0]], co[tri[:, 1]], co[tri[:, 2]]
    e1, e2 = B - A, C - A
    votes = np.zeros(len(P), int)
    for r in RAYONS:
        r = r / np.linalg.norm(r)
        h = np.cross(r, e2)
        a = (e1 * h).sum(1)
        ok_a = np.abs(a) > 1e-12
        f = np.where(ok_a, 1.0 / np.where(ok_a, a, 1.0), 0.0)
        for k, p in enumerate(P):
            s = p - A
            u = f * (s * h).sum(1)
            q = np.cross(s, e1)
            v = f * (q @ r)
            t = f * (q * e2).sum(1)
            touche = ok_a & (u >= 0) & (u <= 1) & (v >= 0) & (u + v <= 1) & (t > 0)
            votes[k] += int(touche.sum()) % 2
    return votes >= 2


def distance_signee(P: np.ndarray, co: np.ndarray, tri: np.ndarray) -> np.ndarray:
    """Distance signée à UNE pièce : négative dedans (la profondeur dans la pièce)."""
    d = distance_maillage(P, co, tri)
    return np.where(dedans(P, co, tri), -d, d)


def pieces_de_npz(z) -> dict:
    """Les pièces écrites par la passe (`pieces.npz`, repère de l'os au repos) : {nom: {site, co, tri}}."""
    out, oc, ot = {}, 0, 0
    for nom, site, n1, n2 in zip(z["noms"].tolist(), z["sites"].tolist(), z["n_co"].tolist(), z["n_tri"].tolist()):
        out[nom] = {"site": site, "co": z["co"][oc:oc + n1], "tri": z["tri"][ot:ot + n2]}
        oc, ot = oc + n1, ot + n2
    return out


def appliquer(T: np.ndarray, P: np.ndarray) -> np.ndarray:
    return P @ T[:3, :3].T + T[:3, 3]


def inv(M: np.ndarray) -> np.ndarray:
    R_ = M[:3, :3].T
    out = np.eye(4)
    out[:3, :3] = R_
    out[:3, 3] = -R_ @ M[:3, 3]
    return out


def par_piece(P: np.ndarray, pieces: dict, T: dict, marge_boite: float = 1.0) -> dict:
    """{pièce: distances signées (len(P),), +inf hors de la boîte de la pièce élargie de `marge_boite`}.
    `T` : matrice monde de chaque site à la pose ; les pièces sont dans le repère de leur os au repos."""
    out = {}
    for nom, d in pieces.items():
        Pl = appliquer(inv(T[d["site"]]), P)
        lo, hi = d["co"].min(0) - marge_boite, d["co"].max(0) + marge_boite
        sel = np.nonzero(np.all((Pl >= lo) & (Pl <= hi), axis=1))[0]
        if not len(sel):
            continue
        col = np.full(len(P), np.inf)
        col[sel] = distance_signee(Pl[sel], d["co"], d["tri"])
        out[nom] = col
    return out


def m2_sans(m2_passe: np.ndarray, idx: np.ndarray, colonnes: dict, exclues: set, portee: float) -> np.ndarray:
    """M2 de chaque sommet quand les pièces `exclues` sortent de l'équation. Seuls les sommets `idx` (ceux sous e_min
    à la passe) sont recalculés : retirer une pièce ne peut qu'éloigner, les autres restent ≥ e_min et gardent leur
    valeur de passe. `colonnes` : par_piece(...) de ces sommets."""
    out = m2_passe.astype(float).copy()
    garde = [c for n, c in colonnes.items() if n not in exclues]
    r = np.min(np.stack(garde, 1), 1) if garde else np.full(len(idx), np.inf)
    out[idx] = np.minimum(r, portee)
    return out
