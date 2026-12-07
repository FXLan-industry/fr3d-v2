"""Planches de rendu : noms, vues et cadrage large — en Python pur.

Le script Blender (fr3d/blender/rendu.py) ne décide rien : il applique ce que
ce module calcule. Les noms suivent docs/PUBLIER.md §3 : `<vue>-<pose>-<sujet>.png`.
"""
from __future__ import annotations

import math
import re

from fr3d.mesh.maillage import Vec, unit

# Direction caméra -> sujet, repère squelette (personnage regardant -Y).
VUES: dict[str, Vec] = {
    "face": (0.0, 1.0, 0.0),                      # caméra devant (-Y), regarde vers +Y
    "trois-quarts": unit((-1.0, 1.0, 0.0)),        # devant, côté gauche du personnage
    "profil": (-1.0, 0.0, 0.0),                    # côté gauche du personnage (+X)
    "dos": (0.0, -1.0, 0.0),
}
RE_POSE = r"(?:repos|max|-?\d+)"
RE_PLANCHE = re.compile(rf"^(?P<vue>{'|'.join(map(re.escape, VUES))})-(?P<pose>{RE_POSE})-(?P<sujet>[a-z]+)\.png$")
ECHANTILLONS_CONTROLE = 16


def nom_planche(vue: str, pose: str | int, sujet: str) -> str:
    nom = f"{vue}-{pose}-{sujet}.png"
    if not RE_PLANCHE.match(nom):
        raise ValueError(f"nom de planche non conforme à PUBLIER.md : {nom!r}")
    return nom


def cadrage(boite: tuple[Vec, Vec], vue: str, focale_mm: float = 50.0, capteur_mm: float = 36.0,
            ratio: float = 16 / 9, marge: float = 1.25) -> tuple[Vec, Vec]:
    """Position de caméra et point visé pour que toute la boîte tienne dans l'image, avec marge.

    Planche large : on cadre la sphère englobante entière, jamais un gros plan.
    Renvoie (position, cible) en cm.
    """
    lo, hi = boite
    cible = tuple((lo[k] + hi[k]) / 2.0 for k in range(3))
    rayon = math.dist(lo, hi) / 2.0
    # demi-angle de champ le plus étroit (vertical si ratio > 1)
    demi_h = math.atan(capteur_mm / 2.0 / focale_mm)
    demi_v = math.atan(math.tan(demi_h) / ratio) if ratio >= 1 else demi_h
    distance = marge * rayon / math.sin(min(demi_h, demi_v))
    d = VUES[vue]
    position = tuple(cible[k] - d[k] * distance for k in range(3))
    return position, cible
