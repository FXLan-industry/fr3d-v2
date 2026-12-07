"""Contrôle : deux solides fermés s'interpénètrent-ils ?

Deux solides fermés A et B sont en collision si et seulement si
  (1) une arête de l'un traverse une face de l'autre, ou
  (2) l'un est entièrement contenu dans l'autre.
(1) est testé exactement (Möller-Trumbore) avec une grille spatiale pour ne tester
que les paires voisines ; (2) par le nombre d'enroulement généralisé d'un point
quelconque — qui est le même pour tous les points d'un solide contenu, donc le
résultat ne dépend pas du point choisi ni de l'ordre des sommets.

Limite connue : la détection porte sur le maillage, pas sur la surface idéale.
Un jeu plus petit que la flèche de corde (primitives.fleche_corde) n'est pas
significatif ; les modules le vérifient eux-mêmes.
"""
from __future__ import annotations

import math
from collections import defaultdict

from fr3d.mesh.maillage import Maillage, Vec, cross, dot, norm, sub

EPS = 1e-12


def _segment_triangle(p: Vec, q: Vec, a: Vec, b: Vec, c: Vec) -> bool:
    d = sub(q, p)
    e1, e2 = sub(b, a), sub(c, a)
    h = cross(d, e2)
    det = dot(e1, h)
    if abs(det) < EPS:
        return False  # parallèle : un contact rasant n'est pas une interpénétration
    inv = 1.0 / det
    s = sub(p, a)
    u = inv * dot(s, h)
    if u < 0.0 or u > 1.0:
        return False
    qv = cross(s, e1)
    v = inv * dot(d, qv)
    if v < 0.0 or u + v > 1.0:
        return False
    t = inv * dot(e2, qv)
    return 0.0 <= t <= 1.0


def _boite(points) -> tuple[Vec, Vec]:
    xs, ys, zs = zip(*points)
    return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))


def _chevauche(b1, b2) -> bool:
    return all(b1[0][k] <= b2[1][k] and b2[0][k] <= b1[1][k] for k in range(3))


class _Grille:
    def __init__(self, tris, cellule: float):
        self.c = cellule
        self.cases: dict[tuple[int, int, int], list[int]] = defaultdict(list)
        self.tris = tris
        for i, t in enumerate(tris):
            for cle in self._cles(_boite(t)):
                self.cases[cle].append(i)

    def _cles(self, boite):
        lo = [math.floor(boite[0][k] / self.c) for k in range(3)]
        hi = [math.floor(boite[1][k] / self.c) for k in range(3)]
        for i in range(lo[0], hi[0] + 1):
            for j in range(lo[1], hi[1] + 1):
                for k in range(lo[2], hi[2] + 1):
                    yield (i, j, k)

    def candidats(self, boite) -> set[int]:
        out: set[int] = set()
        for cle in self._cles(boite):
            out.update(self.cases.get(cle, ()))
        return out


def _aretes_traversent(a: Maillage, b: Maillage, zone) -> bool:
    tris = [t for t in b.triangles() if _chevauche(_boite(t), zone)]
    if not tris:
        return False
    taille = max(norm(sub(_boite(t)[1], _boite(t)[0])) for t in tris)
    grille = _Grille(tris, max(taille, 1e-6))
    S = a.sommets
    for i, j in a.aretes():
        p, q = S[i], S[j]
        bb = _boite((p, q))
        if not _chevauche(bb, zone):
            continue
        for k in grille.candidats(bb):
            if _segment_triangle(p, q, *tris[k]):
                return True
    return False


def enroulement(point: Vec, m: Maillage) -> float:
    """Nombre d'enroulement généralisé (≈1 dedans, ≈0 dehors) — Jacobson et al. 2013."""
    total = 0.0
    for a, b, c in m.triangles():
        ra, rb, rc = sub(a, point), sub(b, point), sub(c, point)
        la, lb, lc = norm(ra), norm(rb), norm(rc)
        num = dot(ra, cross(rb, rc))
        den = la * lb * lc + dot(ra, rb) * lc + dot(rb, rc) * la + dot(rc, ra) * lb
        total += 2.0 * math.atan2(num, den)
    return total / (4.0 * math.pi)


def _point_representatif(m: Maillage) -> Vec:
    # le plus petit sommet dans l'ordre lexicographique : indépendant de l'ordre de stockage
    return min(m.sommets)


def collision(a: Maillage, b: Maillage) -> bool:
    ba, bb = a.boite(), b.boite()
    if not _chevauche(ba, bb):
        return False
    zone = (
        tuple(max(ba[0][k], bb[0][k]) for k in range(3)),
        tuple(min(ba[1][k], bb[1][k]) for k in range(3)),
    )
    if _aretes_traversent(a, b, zone) or _aretes_traversent(b, a, zone):
        return True
    if enroulement(_point_representatif(a), b) > 0.5:
        return True
    return enroulement(_point_representatif(b), a) > 0.5
