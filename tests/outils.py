"""Outils de test partagés."""
from __future__ import annotations

import random

from fr3d.mesh.maillage import Maillage


def melange(m: Maillage, graine: int) -> Maillage:
    """Même solide, sommets et faces dans un ordre aléatoire, faces tournées."""
    rng = random.Random(graine)
    n = len(m.sommets)
    perm = list(range(n))
    rng.shuffle(perm)  # perm[ancien] = nouveau
    sommets = [None] * n
    for ancien, nouveau in enumerate(perm):
        sommets[nouveau] = m.sommets[ancien]
    faces = []
    for f in m.faces:
        g = [perm[i] for i in f]
        k = rng.randrange(len(g))
        faces.append(tuple(g[k:] + g[:k]))
    rng.shuffle(faces)
    return Maillage(tuple(sommets), tuple(faces))
