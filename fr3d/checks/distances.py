"""Mesures géométriques sur les maillages : distance minimale entre deux solides, axe principal.

Distance : minimum des distances sommet -> triangle dans les deux sens (exact pour chaque paire,
Ericson, *Real-Time Collision Detection* §5.1.5), avec une grille pour ne tester que les triangles
voisins. Le minimum ne dépend pas de l'ordre des sommets. Limite connue : deux arêtes qui se
croisent au plus près sans qu'aucun sommet soit au plus près ne sont pas vues ; sur des surfaces
de révolution facettées, l'écart est inférieur à la flèche de corde.

Axe principal : vecteur propre de plus grande valeur propre de la covariance des sommets
(itération de la puissance, pas de numpy). Pour un fût cylindrique régulier, c'est son axe.
"""
from __future__ import annotations

import math
from collections import defaultdict

from fr3d.mesh.maillage import Maillage, Vec, add, cross, dot, norm, scale, sub, unit


def point_triangle(p: Vec, a: Vec, b: Vec, c: Vec) -> Vec:
    """Point du triangle abc le plus proche de p."""
    ab, ac, ap = sub(b, a), sub(c, a), sub(p, a)
    d1, d2 = dot(ab, ap), dot(ac, ap)
    if d1 <= 0 and d2 <= 0:
        return a
    bp = sub(p, b)
    d3, d4 = dot(ab, bp), dot(ac, bp)
    if d3 >= 0 and d4 <= d3:
        return b
    vc = d1 * d4 - d3 * d2
    if vc <= 0 and d1 >= 0 and d3 <= 0:
        return add(a, scale(ab, d1 / (d1 - d3)))
    cp = sub(p, c)
    d5, d6 = dot(ab, cp), dot(ac, cp)
    if d6 >= 0 and d5 <= d6:
        return c
    vb = d5 * d2 - d1 * d6
    if vb <= 0 and d2 >= 0 and d6 <= 0:
        return add(a, scale(ac, d2 / (d2 - d6)))
    va = d3 * d6 - d5 * d4
    if va <= 0 and (d4 - d3) >= 0 and (d5 - d6) >= 0:
        return add(b, scale(sub(c, b), (d4 - d3) / ((d4 - d3) + (d5 - d6))))
    den = 1.0 / (va + vb + vc)
    return add(a, add(scale(ab, vb * den), scale(ac, vc * den)))


def _sommets_vers_surface(a: Maillage, b: Maillage, borne: float):
    tris = b.triangles()
    cell = max(borne, 1e-3)
    grille = defaultdict(list)
    for i, t in enumerate(tris):
        lo = [math.floor(min(q[k] for q in t) / cell) for k in range(3)]
        hi = [math.floor(max(q[k] for q in t) / cell) for k in range(3)]
        for x in range(lo[0], hi[0] + 1):
            for y in range(lo[1], hi[1] + 1):
                for z in range(lo[2], hi[2] + 1):
                    grille[(x, y, z)].append(i)
    best = (math.inf, None, None)
    for p in a.sommets:
        c = [math.floor(p[k] / cell) for k in range(3)]
        cand = set()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    cand.update(grille.get((c[0] + dx, c[1] + dy, c[2] + dz), ()))
        for i in cand:
            q = point_triangle(p, *tris[i])
            d = norm(sub(p, q))
            if d < best[0]:
                best = (d, p, q)
    return best


def distance_min(a: Maillage, b: Maillage, borne: float = 0.5) -> tuple[float, Vec | None, Vec | None]:
    """(distance, point de a, point de b) ; distance = inf si rien à moins de `borne` cm."""
    d1, p1, q1 = _sommets_vers_surface(a, b, borne)
    d2, p2, q2 = _sommets_vers_surface(b, a, borne)
    if d1 <= d2:
        return d1, p1, q1
    return d2, q2, p2


def axe_principal(points) -> Vec:
    """Direction de plus grande dispersion (orientée vers +Z, ou +X si horizontale)."""
    pts = list(points)
    n = len(pts)
    c = tuple(math.fsum(p[k] for p in pts) / n for k in range(3))
    C = [[math.fsum((p[i] - c[i]) * (p[j] - c[j]) for p in pts) / n for j in range(3)] for i in range(3)]
    v = (1.0, 1.0, 1.0)
    for _ in range(500):
        w = tuple(sum(C[i][j] * v[j] for j in range(3)) for i in range(3))
        w = unit(w)
        if norm(sub(w, v)) < 1e-15:
            break
        v = w
    if v[2] < -1e-9 or (abs(v[2]) <= 1e-9 and v[0] < 0):
        v = scale(v, -1.0)
    return v


def centroide_volume(m: Maillage) -> Vec:
    """Centre de masse d'un solide fermé homogène (tétraèdres signés depuis l'origine)."""
    V, C = 0.0, [0.0, 0.0, 0.0]
    for a, b, c in m.triangles():
        v = dot(a, cross(b, c)) / 6.0
        V += v
        for k in range(3):
            C[k] += v * (a[k] + b[k] + c[k]) / 4.0
    return (C[0] / V, C[1] / V, C[2] / V)


def angle_deg(u: Vec, v: Vec) -> float:
    c = dot(unit(u), unit(v))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def angle_frontal_deg(u: Vec, v: Vec) -> float:
    """Angle entre deux directions projetées dans le plan frontal (XZ), en degrés."""
    return angle_deg((u[0], 0.0, u[2]), (v[0], 0.0, v[2]))
