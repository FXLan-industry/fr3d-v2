"""C1 — Hanche : rotule (tête sphérique dans un cotyle à lèvre).

STATUT PROVISOIRE. Cette géométrie sert à faire tourner la chaîne
build -> contrôles -> Blender ; ce n'est pas la hanche du projet. Toutes les
cotes ci-dessous sont des hypothèses, aucune n'est validée.

Principe : la tête (mâle, os fémur) est logée dans le cotyle (femelle, os
bassin). Le cotyle couvre plus d'une demi-sphère : sa lèvre retient la tête
(emboîtement). Le col sort du cotyle par l'ouverture ; sa butée contre la lèvre
fixe les amplitudes, qui sont mesurées par fr3d.checks.amplitudes.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from fr3d.articulations.base import Fiche, Mouvement, Piece
from fr3d.conventions import nom_os, nom_piece, signe_cote
from fr3d.measures.proportions import cote as mesure
from fr3d.mesh.maillage import Vec
from fr3d.mesh.primitives import calotte, cylindre, fleche_corde, oriente, sphere

FICHE = Fiche(
    code="C1",
    slug="hanche",
    titre="Hanche",
    statut="provisoire",
    os_fixe="bassin",
    os_mobile="femur",
)

# Axes donnés pour le côté gauche (L, +X) ; le côté droit en est le miroir.
# Sens positif = sens du mouvement nommé (flexion : genou vers l'avant, -Y).
MOUVEMENTS = [
    Mouvement("flexion", (-1.0, 0.0, 0.0), 120.0),
    Mouvement("extension", (1.0, 0.0, 0.0), 20.0),
    Mouvement("abduction", (0.0, -1.0, 0.0), 45.0),
    Mouvement("rotation_interne", (0.0, 0.0, -1.0), 35.0),
    Mouvement("rotation_externe", (0.0, 0.0, 1.0), 45.0),
]


@dataclass(frozen=True)
class Parametres:
    rayon_tete: float = 2.2          # cm, provisoire
    jeu: float = 0.05                # cm (0,5 mm), jeu radial tête / cotyle
    epaisseur_cotyle: float = 0.5    # cm
    couverture_deg: float = 100.0    # > 90 : la lèvre retient la tête
    rayon_col: float = 1.2           # cm
    debut_col: float = 1.5           # cm depuis le centre, à l'intérieur de la tête
    longueur_col: float = 5.0        # cm
    inclinaison_deg: float = 45.0    # axe du cotyle : vers le bas, ouvert latéralement
    segments: int = 32
    pas_arc: int = 12


PARAMS = Parametres()


def centre(cote: str) -> Vec:
    s = signe_cote(cote)
    return (s * mesure("ecart_centres_hanches") / 2.0, 0.0, mesure("hauteur_hanche"))


def axe_cotyle(cote: str, p: Parametres = PARAMS) -> Vec:
    """Direction d'ouverture du cotyle = axe du col au repos."""
    a = math.radians(p.inclinaison_deg)
    return (signe_cote(cote) * math.sin(a), 0.0, -math.cos(a))


def pieces(cote: str, p: Parametres = PARAMS) -> list[Piece]:
    c, axe = centre(cote), axe_cotyle(cote, p)
    r_int = p.rayon_tete + p.jeu
    cotyle = calotte(r_int, r_int + p.epaisseur_cotyle, p.couverture_deg, p.segments, p.pas_arc)
    tete = sphere(p.rayon_tete, p.segments, p.segments // 2)
    col = cylindre(p.rayon_col, p.debut_col, p.debut_col + p.longueur_col, p.segments)
    return [
        Piece(nom_piece("sq", "hanche", "cotyle", cote), nom_os("bassin"), oriente(cotyle, axe, c)),
        Piece(nom_piece("sq", "hanche", "tete", cote), nom_os("femur", cote), oriente(tete, axe, c)),
        Piece(nom_piece("sq", "hanche", "col", cote), nom_os("femur", cote), oriente(col, axe, c)),
    ]


def controles_propres(cote: str, p: Parametres = PARAMS) -> list[str]:
    erreurs = []
    r_int = p.rayon_tete + p.jeu
    # Le jeu doit dominer l'erreur de facettisation des deux surfaces, sinon une
    # collision ou une absence de collision n'est qu'un artefact de maillage.
    fleche = fleche_corde(r_int, p.segments) + fleche_corde(r_int, int(p.pas_arc * 360 / p.couverture_deg))
    if p.jeu <= 2.0 * fleche:
        erreurs.append(f"jeu {p.jeu} cm <= 2 x flèche de corde ({2 * fleche:.4f} cm)")
    if p.couverture_deg <= 90.0:
        erreurs.append(f"couverture {p.couverture_deg}° <= 90° : pas d'emboîtement, la tête peut sortir")
    ouverture = r_int * math.sin(math.radians(180.0 - p.couverture_deg))
    if p.rayon_col >= ouverture:
        erreurs.append(f"col (r={p.rayon_col}) plus large que l'ouverture du cotyle (r={ouverture:.3f})")
    if p.debut_col ** 2 + p.rayon_col ** 2 >= p.rayon_tete ** 2:
        erreurs.append("la base du col dépasse de la tête")
    return erreurs
