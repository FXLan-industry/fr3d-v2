"""FR3DV2-24, phase 2, passe 3 du coude — le coût du RECUL d'une pièce rigide (numpy seul, sans Blender).

Une pièce de l'ossature qui pénètre la sous-couche se rétrécit (elle ne se déplace pas). Pour dire ce que ce recul
coûte, deux chiffres, tous deux dans le repère de l'os de la pièce au repos (là où la pièce est fixe) :

1. `borne_inferieure` : l'aire de la surface de la pièce à moins de `e_min` de la nappe posée (triangles), à l'une des
   poses. Aucun point de cette surface ne peut rester sur la pièce rétrécie (il serait à moins de `e_min` de la nappe à
   cette pose) : c'est une borne inférieure de la surface perdue par TOUT rétrécissement, quelle qu'en soit la forme.
   Elle est atteinte seulement si la pièce peut se creuser localement autour de chaque point (une poche à la forme de la
   nappe) ; elle ne garantit pas que la pièce reste d'un seul tenant.
2. `coupe_plane` : le recul le plus simple qui tienne, un plan. Pour une direction `u`, la pièce garde
   `x·u ≤ c` avec `c = min(X·u) − e_min` (X : les sommets de nappe sous e_min, posés dans le repère de la pièce) ; tout X
   est alors à `e_min` au moins de la pièce coupée. Surface perdue = aire exacte des triangles (découpés) au-delà du plan ;
   profondeur = recul maximal de la surface le long de `u` ; sommets qui bougent = sommets de la pièce au-delà du plan.
   Calculée le long du pli antérieur, et pour la direction qui perd le moins (sphère de directions).

Ce qui reste vrai des deux : la surface perdue par le meilleur rétrécissement est entre la borne et la coupe plane.
"""
from __future__ import annotations

import numpy as np

from fr3d.checks import sous_couche_attribution as sa


def aire_au_dela(co: np.ndarray, tri: np.ndarray, u: np.ndarray, c: float) -> tuple[float, float]:
    """(aire de la part de la surface où x·u > c, aire totale), exacte : chaque triangle est découpé par le plan."""
    f = co @ u - c
    F = f[tri]
    A, B, C = co[tri[:, 0]], co[tri[:, 1]], co[tri[:, 2]]
    ar = 0.5 * np.linalg.norm(np.cross(B - A, C - A), axis=1)
    pos = F > 0
    k = pos.sum(1)
    out = np.where(k == 3, ar, 0.0)
    for kk in (1, 2):
        m = k == kk
        if not m.any():
            continue
        Fm = F[m]
        # le sommet seul de son côté : la part découpée est un triangle semblable, de rapport fi² / ((fi−fj)(fi−fl))
        seul = np.argmax(pos[m] if kk == 1 else ~pos[m], axis=1)
        r_ = np.arange(len(Fm))
        fi, fj, fl = Fm[r_, seul], Fm[r_, (seul + 1) % 3], Fm[r_, (seul + 2) % 3]
        r = fi * fi / ((fi - fj) * (fi - fl))
        out[m] = ar[m] * (r if kk == 1 else 1.0 - r)
    return float(out.sum()), float(ar.sum())


def coupe_plane(co: np.ndarray, tri: np.ndarray, X: np.ndarray, u: np.ndarray, e_min: float) -> dict:
    """La coupe plane de normale `u` (repère de la pièce) qui met chaque point de X à e_min au moins de la pièce."""
    u = u / np.linalg.norm(u)
    c = float((X @ u).min()) - e_min
    perdu, tot = aire_au_dela(co, tri, u, c)
    s = co @ u
    return {"u": u, "c": c, "perdue_cm2": perdu, "aire_cm2": tot, "pct": 100.0 * perdu / tot,
            "profondeur_cm": max(0.0, float(s.max() - c)), "sommets_qui_bougent": int((s > c).sum()),
            "sommets_piece": int(len(co))}


def fibonacci(n: int) -> np.ndarray:
    i = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * i / n)
    th = np.pi * (1 + 5 ** 0.5) * i
    return np.stack([np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)], 1)


def meilleure_coupe(co, tri, X, e_min, n_dir: int = 4000) -> dict:
    """La coupe plane qui perd le moins de surface, sur `n_dir` directions (sphère de Fibonacci)."""
    return min((coupe_plane(co, tri, X, u, e_min) for u in fibonacci(n_dir)), key=lambda r: r["perdue_cm2"])


def echantillons(co: np.ndarray, tri: np.ndarray, pas: float):
    """Bisection de la plus longue arête jusqu'à ce que toutes les arêtes fassent ≤ `pas` : (centroïdes, aires,
    triangle d'origine, aire totale). L'aire est conservée exactement."""
    A, B, C = co[tri[:, 0]], co[tri[:, 1]], co[tri[:, 2]]
    tot = float(0.5 * np.linalg.norm(np.cross(B - A, C - A), axis=1).sum())
    tid = np.arange(len(tri))
    fP, fA, fT = [], [], []
    while len(A):
        lab, lbc, lca = np.linalg.norm(B - A, axis=1), np.linalg.norm(C - B, axis=1), np.linalg.norm(A - C, axis=1)
        ok = np.maximum.reduce([lab, lbc, lca]) <= pas
        fP.append((A[ok] + B[ok] + C[ok]) / 3)
        fA.append(0.5 * np.linalg.norm(np.cross(B[ok] - A[ok], C[ok] - A[ok]), axis=1))
        fT.append(tid[ok])
        A, B, C, tid = A[~ok], B[~ok], C[~ok], tid[~ok]
        k = np.argmax(np.stack([lab[~ok], lbc[~ok], lca[~ok]], 1), 1)[:, None]
        A2 = np.where(k == 0, A, np.where(k == 1, B, C))
        B2 = np.where(k == 0, B, np.where(k == 1, C, A))
        C2 = np.where(k == 0, C, np.where(k == 1, A, B))
        M = (A2 + B2) / 2
        A, B, C = np.concatenate([A2, M]), np.concatenate([M, B2]), np.concatenate([C2, C2])
        tid = np.concatenate([tid, tid])
    return np.concatenate(fP), np.concatenate(fA), np.concatenate(fT), tot


class BorneInferieure:
    """Accumule, pose après pose, la surface de la pièce à moins de e_min de la nappe posée."""

    def __init__(self, co, tri, e_min: float, pas: float = 0.1, fenetre=None):
        """`fenetre` (lo, hi) : seuls les triangles de la pièce dont la boîte la touche sont échantillonnés (une pièce
        grande comme le thorax) ; l'aire totale reste celle de toute la pièce. Hors de la fenêtre, rien n'est à moins de
        e_min de la nappe : la fenêtre doit contenir la nappe posée élargie de e_min, à toutes les poses."""
        self.co, self.tri, self.e_min, self.pas = co, tri, e_min, pas
        A, B, C = co[tri[:, 0]], co[tri[:, 1]], co[tri[:, 2]]
        aire = float(0.5 * np.linalg.norm(np.cross(B - A, C - A), axis=1).sum())
        garde = np.arange(len(tri))
        if fenetre is not None:
            lo, hi = fenetre
            tlo, thi = co[tri].min(1), co[tri].max(1)
            garde = np.nonzero(np.all(thi >= lo, 1) & np.all(tlo <= hi, 1))[0]
        self.S, self.As, tid, _ = echantillons(co, tri[garde], pas)
        self.tid = garde[tid]
        self.aire = aire
        self.perdu = np.zeros(len(self.S), bool)

    def ajouter(self, Pl: np.ndarray, F: np.ndarray) -> None:
        """Pl : la nappe posée dans le repère de la pièce ; F : ses triangles."""
        e = self.e_min
        lo, hi = self.co.min(0) - e, self.co.max(0) + e
        tlo, thi = Pl[F].min(1), Pl[F].max(1)
        ft = F[np.all(thi >= lo, 1) & np.all(tlo <= hi, 1)]
        if not len(ft):
            return
        A, B, C = Pl[ft[:, 0]], Pl[ft[:, 1]], Pl[ft[:, 2]]
        glo, ghi = Pl[ft].reshape(-1, 3).min(0) - e, Pl[ft].reshape(-1, 3).max(0) + e
        cand = np.nonzero(np.all((self.S >= glo) & (self.S <= ghi), 1) & ~self.perdu)[0]
        # préfiltre exact : distance à un triangle ≥ distance à son plus proche sommet − sa plus longue arête
        Vn = Pl[np.unique(ft)]
        lmax = float(max(np.linalg.norm(B - A, axis=1).max(), np.linalg.norm(C - B, axis=1).max(),
                         np.linalg.norm(A - C, axis=1).max()))
        garde = []
        for k in range(0, len(cand), 2048):
            c = cand[k:k + 2048]
            dv = np.sqrt(((self.S[c, None, :] - Vn[None]) ** 2).sum(-1)).min(1)
            garde.append(c[dv <= e + lmax])
        cand = np.concatenate(garde) if garde else cand
        for k in range(0, len(cand), 256):
            c = cand[k:k + 256]
            self.perdu[c] |= sa.dist_point_triangles(self.S[c], A, B, C).min(1) < e

    def resultat(self) -> dict:
        perdue = float(self.As[self.perdu].sum())
        tri_t = np.unique(self.tid[self.perdu])
        return {"perdue_cm2": perdue, "aire_cm2": self.aire, "pct": 100.0 * perdue / self.aire,
                "pas_d_echantillonnage_cm": self.pas, "echantillons": int(len(self.S)),
                "triangles_touches": int(len(tri_t)),
                "sommets_des_triangles_touches": int(len(np.unique(self.tri[tri_t]))) if len(tri_t) else 0}
