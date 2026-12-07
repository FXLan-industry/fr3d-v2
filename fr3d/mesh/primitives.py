"""Primitives fermées et orientées, toutes construites par révolution d'un profil.

Une seule fonction de construction (`revolution`) : un profil (r, z) qui part de
l'axe et revient sur l'axe donne un solide fermé de genre 0. Le sens du profil
est corrigé automatiquement, les normales sont toujours sortantes.
"""
from __future__ import annotations

import math

from fr3d.mesh.maillage import Maillage, Vec, rotation_vers

Profil = list[tuple[float, float]]  # (r, z), r >= 0


def _aire_profil(profil: Profil) -> float:
    s = 0.0
    n = len(profil)
    for k in range(n):
        r1, z1 = profil[k]
        r2, z2 = profil[(k + 1) % n]
        s += r1 * z2 - r2 * z1
    return s / 2.0


def revolution(profil: Profil, segments: int) -> Maillage:
    """Révolution de `profil` autour de +Z.

    Contraintes : le premier et le dernier point sont sur l'axe (r = 0), tous les
    autres ont r > 0. Le profil fermé par l'axe ne doit pas se recouper.
    """
    if segments < 3:
        raise ValueError("au moins 3 segments")
    if len(profil) < 3:
        raise ValueError("profil trop court")
    debut, fin = profil[0], profil[-1]
    if debut[0] != 0.0 or fin[0] != 0.0:
        raise ValueError("le profil doit commencer et finir sur l'axe (r = 0)")
    if any(r <= 0.0 for r, _ in profil[1:-1]):
        raise ValueError("seuls les extrémités du profil peuvent être sur l'axe")
    if _aire_profil(profil) < 0:  # on veut le sens trigonométrique dans le plan (r, z)
        profil = list(reversed(profil))
        debut, fin = profil[0], profil[-1]

    anneaux = profil[1:-1]
    m = len(anneaux)
    sommets: list[Vec] = [(0.0, 0.0, debut[1])]
    for r, z in anneaux:
        for j in range(segments):
            t = 2.0 * math.pi * j / segments
            sommets.append((r * math.cos(t), r * math.sin(t), z))
    sommets.append((0.0, 0.0, fin[1]))
    bas, haut = 0, len(sommets) - 1

    def idx(i: int, j: int) -> int:
        return 1 + i * segments + (j % segments)

    faces: list[tuple[int, ...]] = []
    for j in range(segments):
        faces.append((bas, idx(0, j + 1), idx(0, j)))
    for i in range(m - 1):
        for j in range(segments):
            faces.append((idx(i, j), idx(i, j + 1), idx(i + 1, j + 1), idx(i + 1, j)))
    for j in range(segments):
        faces.append((idx(m - 1, j), idx(m - 1, j + 1), haut))
    return Maillage(tuple(sommets), tuple(faces))


def arc(rayon: float, de_deg: float, a_deg: float, pas: int) -> Profil:
    """Arc de cercle dans le plan (r, z), angle mesuré depuis le pôle bas (-Z)."""
    out = []
    for k in range(pas + 1):
        phi = math.radians(de_deg + (a_deg - de_deg) * k / pas)
        out.append((rayon * math.sin(phi) + 0.0, -rayon * math.cos(phi)))
    return out


def sphere(rayon: float, segments: int = 32, anneaux: int = 16) -> Maillage:
    p = arc(rayon, 0.0, 180.0, anneaux)
    p[0] = (0.0, -rayon)
    p[-1] = (0.0, rayon)
    return revolution(p, segments)


def cylindre(rayon: float, z0: float, z1: float, segments: int = 32) -> Maillage:
    return revolution([(0.0, z0), (rayon, z0), (rayon, z1), (0.0, z1)], segments)


def calotte(r_int: float, r_ext: float, couverture_deg: float, segments: int = 32, pas: int = 12) -> Maillage:
    """Coque sphérique creuse, fond au pôle -Z, ouverte vers +Z.

    `couverture_deg` : angle couvert depuis le fond (90 = demi-sphère ; au-delà,
    la lèvre retient la pièce mâle).
    """
    if not 0.0 < r_int < r_ext:
        raise ValueError("il faut 0 < r_int < r_ext")
    if not 0.0 < couverture_deg < 180.0:
        raise ValueError("couverture entre 0 et 180 degrés exclus")
    ext = arc(r_ext, 0.0, couverture_deg, pas)
    inter = list(reversed(arc(r_int, 0.0, couverture_deg, pas)))
    ext[0] = (0.0, -r_ext)
    inter[-1] = (0.0, -r_int)
    return revolution(ext + inter, segments)


def tube(r_int: float, r_ext: float, z0: float, z1: float, segments: int = 32) -> Maillage:
    """Tube (cylindre percé) d'axe +Z entre z0 et z1 : solide fermé de genre 1, normales sortantes.

    C'est la seule primitive qui ne touche pas l'axe : le profil (r, z) est un rectangle fermé
    révolutionné, l'alésage est la face intérieure. Sert aux alésages des charnières.
    """
    if not 0.0 < r_int < r_ext:
        raise ValueError("il faut 0 < r_int < r_ext")
    if not z0 < z1:
        raise ValueError("il faut z0 < z1")
    if segments < 3:
        raise ValueError("au moins 3 segments")
    # profil parcouru dans le sens trigonométrique du plan (r, z) : normales sortantes
    profil = [(r_int, z0), (r_ext, z0), (r_ext, z1), (r_int, z1)]
    n = len(profil)
    sommets: list[Vec] = []
    for r, z in profil:
        for j in range(segments):
            t = 2.0 * math.pi * j / segments
            sommets.append((r * math.cos(t), r * math.sin(t), z))

    def idx(i: int, j: int) -> int:
        return (i % n) * segments + (j % segments)

    faces = [(idx(i, j), idx(i, j + 1), idx(i + 1, j + 1), idx(i + 1, j)) for i in range(n) for j in range(segments)]
    return Maillage(tuple(sommets), tuple(faces))


def oriente(m: Maillage, axe: Vec, origine: Vec) -> Maillage:
    """Amène l'axe local +Z de `m` sur `axe`, puis place l'origine locale en `origine`."""
    return m.transforme(rotation_vers((0.0, 0.0, 1.0), axe)).translate(origine)


def fleche_corde(rayon: float, segments: int) -> float:
    """Écart maximal entre un cercle et son polygone inscrit (sagitta)."""
    return rayon * (1.0 - math.cos(math.pi / segments))
