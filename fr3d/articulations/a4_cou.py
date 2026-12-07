"""A4 — Cou : deux rotules à butées, aux deux pivots du cou de Dummy 13 (FR3DV2-4, étape 4).

STATUT PROVISOIRE : le mécanisme est complet et mesuré, Tony le valide sur images.

Principe. Le même mécanisme que la colonne (`rotule_butees.Rotule` : bille retenue dans une coque, quatre doigts
sur un plateau pour la flexion, l'extension et les inclinaisons, un ergot entre deux plots pour la rotation), à
deux étages qui se partagent chaque mouvement à parts égales :

- rotule basse (`r1`) à la hauteur du pivot bas du cou de Dummy 13 (cuvette haute de la poitrine, 133,18 cm), os
  `thorax` -> `cervicales` ;
- rotule haute (`r2`) à la hauteur du PIVOT DE COU étiqueté à la passe 1 (cuvette de la tête, 144,99 cm), os
  `cervicales` -> `tete`.

Les deux pivots sont AVANCÉS (décision de Tony, retour sur l'étape 4) : ceux de Dummy 13 (y = −6,62) étaient sur la
peau de la nuque. Ils sont posés sur l'axe du cou MESURÉ sur la silhouette (`AXE_COU_Y_CM`, milieu gorge / nuque à
la tranche la plus étroite du cou : fr3d.exploration.silhouette.axe_cou ; artefact mesures_a1_a4.json). La tête de
Dummy 13 est translatée d'autant (`deplacement_tete`) : même orientation, même hauteur (regard au repos inchangé,
contrôlé) ; une équerre (`membrure_thorax`) relie la rotule basse à la poitrine, qui ne bouge pas.

Le cou de Dummy 13 (frame-neck : deux billes Ø 6 mm sur une tige) n'est plus monté, ce module le remplace. Les
pièces de l'os du bas de la rotule haute restent DANS la sphère de la cuvette de la tête qui les coiffe (rayon
0,29 cm de figurine = 3,43 cm à 1,60 m, concentrique au pivot) : une rotation autour du pivot ne les en approche
pas. C'est ce qui dimensionne le plateau (contrôle `controles_propres`) ; une première version (plateau 1,9 cm
sous le centre, doigts à 1,6 cm) touchait la cuvette de la tête en flexion (scène).
"""
from __future__ import annotations

import functools
import math
import sys

from fr3d.articulations import a1_lombaire as A1
from fr3d.articulations import rotule_butees as rb
from fr3d.articulations.base import Fiche, Mouvement, Piece
from fr3d.conventions import nom_os, nom_piece
from fr3d.exploration import dummy13 as d13
from fr3d.mesh.maillage import Vec

FICHE = Fiche(
    code="A4",
    slug="cou",
    titre="Cou",
    statut="provisoire",
    os_fixe="thorax",
    os_mobile="tete",
    bilateral=False,
)

RAYON_CUVETTE_DUMMY13_CM = d13.RAYON_CUVETTE * A1.echelle()   # cuvettes de Dummy 13, cm à 1,60 m
GARDE_CUVETTE_CM = 0.1
NOMBRE_ROTULES = 2
CIBLES = {"flexion": 50.0, "extension": 60.0, "inclinaison_gauche": 45.0, "inclinaison_droite": 45.0,
          "rotation_gauche": 80.0, "rotation_droite": 80.0}
MARGE_BUTEE_DEG = 0.5
RAYON_MEMBRURE = 0.55
ENTREE_DUMMY13 = 2.0       # longueur des membrures qui entrent dans la poitrine et dans la tête (même os)
# Axe du cou mesuré sur la silhouette (artefact mesures_a1_a4.json, `silhouette.retenu.axe_cou_y_cm`) ; le build
# vérifie l'égalité à 0,01 cm près.
AXE_COU_Y_CM = -11.37

ROTULE = rb.Rotule(
    rayon_bille=0.7, jeu_radial=0.03, epaisseur_coque=0.3, couverture_deg=115.0, rayon_col=0.35,
    profondeur_plateau=1.7, epaisseur_plateau=0.35, rayon_doigts=1.5, rayon_doigt=0.2, rayon_bout=0.28,
    rayon_plots=2.15, rayon_ergot=0.22, rayon_plot=0.22,
    butee_flexion_deg=CIBLES["flexion"] / NOMBRE_ROTULES + MARGE_BUTEE_DEG,
    butee_extension_deg=CIBLES["extension"] / NOMBRE_ROTULES + MARGE_BUTEE_DEG,
    butee_inclinaison_deg=CIBLES["inclinaison_gauche"] / NOMBRE_ROTULES + MARGE_BUTEE_DEG,
    butee_torsion_deg=CIBLES["rotation_gauche"] / NOMBRE_ROTULES + MARGE_BUTEE_DEG,
)


def mouvements() -> list[Mouvement]:
    return [
        Mouvement("flexion", (1.0, 0.0, 0.0), CIBLES["flexion"]),                  # menton vers la poitrine
        Mouvement("extension", (-1.0, 0.0, 0.0), CIBLES["extension"]),
        Mouvement("inclinaison_gauche", (0.0, 1.0, 0.0), CIBLES["inclinaison_gauche"]),   # oreille vers l'épaule gauche
        Mouvement("inclinaison_droite", (0.0, -1.0, 0.0), CIBLES["inclinaison_droite"]),
        Mouvement("rotation_gauche", (0.0, 0.0, 1.0), CIBLES["rotation_gauche"]),         # regard vers +X
        Mouvement("rotation_droite", (0.0, 0.0, -1.0), CIBLES["rotation_droite"]),
    ]


MOUVEMENTS = mouvements()
ANGLE_MAX_DEG = 60.0
PAS_AMPLITUDE_DEG = 2.0
PRECISION_AMPLITUDE_DEG = 0.1


def os_des_etages() -> list[str]:
    return ["thorax", "cervicales", "tete"]


def pivots_dummy13() -> list[Vec]:
    """Les pivots du cou de Dummy 13 (avant le déplacement) : cuvette haute de la poitrine, cuvette de la tête."""
    return [A1.repere_ossature("cou"), A1.repere_ossature("tete")]


def deplacement_tete() -> Vec:
    """Translation de la chaîne cou-tête : des pivots de Dummy 13 à l'axe du cou mesuré (y seul)."""
    return (0.0, AXE_COU_Y_CM - pivots_dummy13()[0][1], 0.0)


def centres() -> list[Vec]:
    """Pivot bas et pivot de tête : hauteurs de Dummy 13, sur l'axe du cou mesuré."""
    return [(0.0, AXE_COU_Y_CM, p[2]) for p in pivots_dummy13()]


def centre(cote=None) -> Vec:
    """Le pivot de cou étiqueté à la passe 1 (rotule haute)."""
    return centres()[-1]


def _brut() -> list[tuple[str, str, object]]:
    p, C, e = ROTULE, centres(), os_des_etages()
    out = []
    for k, O in enumerate(C, start=1):
        out += [(f"r{k}_{n}", e[k - 1], m) for n, m in rb.pieces_bas(p, O)]
        out += [(f"r{k}_{n}", e[k], m) for n, m in rb.pieces_haut(p, O)]
    z_cour = p.z_couronne[1]
    dessous = p.profondeur_plateau + p.epaisseur_plateau
    b, h = C
    y0 = pivots_dummy13()[0][1]   # l'équerre part de la poitrine de Dummy 13, restée en place
    out.append(("membrure_thorax", "thorax", rb.colonne_entre((0.0, y0, b[2] - dessous - ENTREE_DUMMY13),
                                                              (0.0, b[1], b[2] - dessous + 0.1), RAYON_MEMBRURE)))
    out.append(("membrure_cervicales", "cervicales", rb.colonne_entre((0.0, b[1], b[2] + z_cour - 0.1),
                                                                      (0.0, h[1], h[2] - dessous + 0.1), RAYON_MEMBRURE)))
    out.append(("membrure_tete", "tete", rb.colonne_entre((0.0, h[1], h[2] + z_cour - 0.1),
                                                          (0.0, h[1], h[2] + z_cour + ENTREE_DUMMY13), RAYON_MEMBRURE)))
    return out


@functools.lru_cache(maxsize=1)
def _pieces() -> tuple[Piece, ...]:
    return tuple(sorted((Piece(nom_piece("sq", "cou", n), nom_os(o), m) for n, o, m in _brut()), key=lambda q: q.nom))


def pieces(cote=None) -> list[Piece]:
    return list(_pieces())


def os_du_module(cote=None) -> dict[str, tuple[Vec, Vec]]:
    C = centres()
    s = A1.repere_ossature("sommet")
    sommet = (s[0], s[1] + deplacement_tete()[1], s[2])
    return {"cervicales": (C[0], C[1]), "tete": (C[1], sommet)}


def liaisons() -> list[dict]:
    e = os_des_etages()
    return [{"nom": f"r{k}", "centre": O, "os_bas": e[k - 1], "os_haut": e[k]} for k, O in enumerate(centres(), start=1)]


def mesurer_amplitudes(cote=None, precision_deg: float = PRECISION_AMPLITUDE_DEG):
    """Butée totale de chaque mouvement = somme des butées MESURÉES des deux rotules (fr3d.checks.colonne)."""
    from fr3d.checks import colonne
    return colonne.amplitudes_totales(sys.modules[__name__], precision_deg)


def controles_propres(cote=None, p: rb.Rotule = ROTULE) -> list[str]:
    err = rb.controles(p, "rotule du cou")
    C = centres()
    if abs(C[0][0]) > 1e-9 or abs(C[1][0]) > 1e-9 or abs(C[0][1] - C[1][1]) > 1e-9:
        err.append("les deux pivots du cou ne sont pas sur la verticale du plan médian")
    besoin = p.z_couronne[1] + p.profondeur_plateau + p.epaisseur_plateau + 0.2
    if C[1][2] - C[0][2] < besoin:
        err.append("pivots du cou trop proches")
    off, R = p.disque_plateau()
    coin = math.hypot(off + R, p.profondeur_plateau + p.epaisseur_plateau)
    if coin > RAYON_CUVETTE_DUMMY13_CM - GARDE_CUVETTE_CM:
        err.append(f"plateau hors de la cuvette de Dummy 13 qui le coiffe : coin à {coin:.3f} cm du pivot, "
                   f"cuvette {RAYON_CUVETTE_DUMMY13_CM:.3f} cm")
    return err
