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


def distance_triangle(p: Vec, a: Vec, b: Vec, c: Vec) -> float:
    """Distance du point p au triangle (a, b, c) (Ericson, Real-Time Collision Detection § 5.1.5)."""
    ab, ac, ap = sub(b, a), sub(c, a), sub(p, a)
    d1, d2 = dot(ab, ap), dot(ac, ap)
    if d1 <= 0.0 and d2 <= 0.0:
        return norm(ap)
    bp = sub(p, b)
    d3, d4 = dot(ab, bp), dot(ac, bp)
    if d3 >= 0.0 and d4 <= d3:
        return norm(bp)
    vc = d1 * d4 - d3 * d2
    if vc <= 0.0 and d1 >= 0.0 and d3 <= 0.0:
        t = d1 / (d1 - d3)
        return norm(sub(ap, tuple(t * x for x in ab)))
    cp = sub(p, c)
    d5, d6 = dot(ab, cp), dot(ac, cp)
    if d6 >= 0.0 and d5 <= d6:
        return norm(cp)
    vb = d5 * d2 - d1 * d6
    if vb <= 0.0 and d2 >= 0.0 and d6 <= 0.0:
        t = d2 / (d2 - d6)
        return norm(sub(ap, tuple(t * x for x in ac)))
    va = d3 * d6 - d5 * d4
    if va <= 0.0 and (d4 - d3) >= 0.0 and (d5 - d6) >= 0.0:
        t = (d4 - d3) / ((d4 - d3) + (d5 - d6))
        bc = sub(c, b)
        return norm(sub(bp, tuple(t * x for x in bc)))
    den = 1.0 / (va + vb + vc)
    v, w = vb * den, vc * den
    q = tuple(a[k] + ab[k] * v + ac[k] * w for k in range(3))
    return norm(sub(p, q))


def _echantillons(m: Maillage, zone, par_arete: int) -> list:
    """Sommets de m dans la zone, et `par_arete` - 1 points intérieurs de chaque arête qui touche la zone."""
    S = m.sommets
    out = [q for q in S if all(zone[0][k] <= q[k] <= zone[1][k] for k in range(3))]
    for i, j in m.aretes():
        bb = _boite((S[i], S[j]))
        if not _chevauche(bb, zone):
            continue
        for s in range(1, par_arete):
            t = s / par_arete
            q = tuple(S[i][k] + t * (S[j][k] - S[i][k]) for k in range(3))
            if all(zone[0][k] <= q[k] <= zone[1][k] for k in range(3)):
                out.append(q)
    return out


def profondeur(a: Maillage, b: Maillage, par_arete: int = 4) -> float:
    """Pénétration (cm) de deux solides fermés : la plus grande distance, à la surface de l'autre, d'un point de l'un
    qui est DANS l'autre (nombre d'enroulement > 0,5). Points lus : les sommets et `par_arete` - 1 points par arête
    (une lecture SUR LE MAILLAGE : un croisement qui ne loge aucun de ces points dans l'autre solide donne 0 — la
    collision, elle, est vue par `collision`). 0 si les boîtes ne se chevauchent pas."""
    ba, bb = a.boite(), b.boite()
    if not _chevauche(ba, bb):
        return 0.0
    zone = (tuple(max(ba[0][k], bb[0][k]) for k in range(3)), tuple(min(ba[1][k], bb[1][k]) for k in range(3)))
    best = 0.0
    for m, autre in ((a, b), (b, a)):
        tris = autre.triangles()
        for q in _echantillons(m, zone, par_arete):
            if enroulement(q, autre) > 0.5:
                best = max(best, min(distance_triangle(q, *t) for t in tris))
    return best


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
