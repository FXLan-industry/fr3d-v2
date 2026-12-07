"""Contrôle : maillage fermé, orienté, non dégénéré.

Un maillage passe si :
- chaque arête est partagée par exactement deux faces, parcourues en sens opposés
  (variété fermée, orientation cohérente) ;
- aucune face n'a d'aire nulle ;
- le volume signé est strictement positif (normales sortantes).

Le résultat ne dépend pas de l'ordre des sommets : on compte des arêtes orientées
dans un dictionnaire, on ne lit aucun indice particulier.
"""
from __future__ import annotations

from collections import Counter

from fr3d.conventions import PRECISION
from fr3d.mesh.maillage import Maillage, cross, norm, sub


def controler(m: Maillage) -> list[str]:
    erreurs: list[str] = []
    orientees: Counter = Counter()
    for f in m.faces:
        if len(set(f)) != len(f):
            erreurs.append("face avec sommet répété")
            continue
        for k in range(len(f)):
            orientees[(f[k], f[(k + 1) % len(f)])] += 1

    ouvertes = mal_orientees = non_manifold = 0
    for (a, b), n in orientees.items():
        if n > 1:
            mal_orientees += 1  # même arête parcourue deux fois dans le même sens
        inverse = orientees.get((b, a), 0)
        if inverse == 0:
            ouvertes += 1
        elif n + inverse > 2:
            non_manifold += 1
    if ouvertes:
        erreurs.append(f"{ouvertes} arêtes ouvertes (maillage non fermé)")
    if mal_orientees:
        erreurs.append(f"{mal_orientees} arêtes mal orientées (normales incohérentes)")
    if non_manifold:
        erreurs.append(f"{non_manifold} arêtes partagées par plus de deux faces")

    degenerees = sum(
        1 for a, b, c in m.triangles() if norm(cross(sub(b, a), sub(c, a))) < PRECISION * PRECISION
    )
    if degenerees:
        erreurs.append(f"{degenerees} triangles d'aire nulle")

    if not erreurs and m.volume() <= 0:
        erreurs.append(f"volume signé {m.volume()} <= 0 : normales rentrantes")
    return sorted(erreurs)
