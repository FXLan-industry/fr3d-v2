"""A1 — Colonne (rachis lombaire, et la torsion du tronc A3) : quatre rotules à butées empilées (FR3DV2-4, étape 4).

STATUT PROVISOIRE : le mécanisme est complet et mesuré, Tony le valide sur images.

Principe. Une colonne n'est pas une charnière : le mouvement du tronc se RÉPARTIT sur quatre liaisons
identiques (`rotule_butees.Rotule`), une par étage, entre le bassin et le thorax. Chacune porte un quart de
chaque mouvement — flexion, extension, inclinaison de chaque côté, torsion de chaque côté — et a ses propres
butées : aucune ne force, aucune ne porte seule le mouvement. A2 (rachis thoracique) n'est pas construit à
part : le thorax est rigide (cage, D2), ses 30° de flexion humaine sont portés ici ; A3 (torsion) est la
rotation axiale des mêmes quatre rotules.

Os, de bas en haut : `bassin` (fixe) — `lombaire_1` — `lombaire_2` — `lombaire_3` — `thorax`. Liaison k
(k = 1..4) : os du bas = mâle (bille, plateau, plots), os du haut = femelle (coque, couronne, doigts, ergot).

Raccord à l'ossature de Dummy 13 : la taille et l'abdomen de Dummy 13 (frame-waist, frame-abdomen) ne sont
plus montés, cette colonne les remplace. Une équerre (`equerre_bassin`) part du bassin de Dummy 13 vers la
première rotule ; une équerre (`equerre_thorax`) part de la dernière rotule vers la cuvette basse de la
poitrine de Dummy 13 — elle fait partie du thorax, rigide.

Deux mesures de la silhouette décident de la géométrie (artefact fr3d/articulations/mesures_a1_a4.json,
`silhouette`, et docs/FR3DV2-4-colonne-cou.md §1) :
- BASE DU THORAX : 104,05 cm (cassure du périmètre du tronc au-dessus de la taille). La dernière rotule est
  posée là : le segment hanche -> thorax vaut 22,91 cm au lieu de 27,81 ; le thorax s'allonge vers le bas
  d'autant (équerre) : épaules, cou et tête ne bougent pas, la hauteur reste 160,00 cm ;
- PROFONDEUR DU CENTRE DE HANCHE : y = −9,70 cm (axe mécanique cheville -> genou prolongé, vue de profil).
  L'axe de la colonne est posé à l'aplomb de ce point, 3,08 cm devant le plan de l'ossature de Dummy 13
  (y = −6,62) : à y = −6,62, les plateaux sortiraient de la peau du dos au creux des reins (y = −5,88).
  Étape 5 (PR A) : le bassin de Dummy 13 et les centres de hanche sont avancés à ce y (meilleure estimation,
  ± 1,59 cm) : l'équerre de bassin est verticale, le segment hanche -> base du thorax vaut 22,91 cm en 3D.
"""
from __future__ import annotations

import functools
import sys

from fr3d.articulations import rotule_butees as rb
from fr3d.articulations.base import Fiche, Mouvement, Piece
from fr3d.conventions import nom_os, nom_piece
from fr3d.exploration import dummy13 as d13
from fr3d.mesh.maillage import Vec

FICHE = Fiche(
    code="A1",
    slug="lombaire",
    titre="Colonne (rachis lombaire et torsion)",
    statut="provisoire",
    os_fixe="bassin",
    os_mobile="thorax",
    bilateral=False,
)

# --- Mesures de la silhouette (artefact mesures_a1_a4.json, `silhouette`), cm à 1,60 m. Le build vérifie que
#     ces valeurs sont celles de l'artefact à TOLERANCE_REPERE_CM près.
HAUTEUR_BASE_THORAX_CM = 104.05      # 0,6503 H
PROFONDEUR_HANCHE_Y_CM = d13.PROFONDEUR_HANCHE_Y_CM_160   # −9,70 : y du centre de hanche (regard −Y) ; depuis
#     l'étape 5 (PR A) l'ossature y est posée aussi : le bassin de Dummy 13 a avancé, l'équerre de bassin est droite
# --- Réglages de la colonne (choix de conception, nommés)
NOMBRE_ROTULES = 4
PREMIERE_ROTULE_SUR_HANCHE_CM = 6.9  # première rotule au-dessus du centre de hanche (bassin rigide en dessous)
RAYON_MEMBRURE = 0.7                 # membrures entre étages, équerres
ENTREE_DUMMY13 = 1.0                 # longueur d'équerre qui entre dans la pièce de Dummy 13 (même os)

# Cibles humaines du tronc entier (FR3DV2-4, étape 4) ; chaque rotule en porte 1/NOMBRE_ROTULES, butée posée
# 0,5° au-delà de sa part pour que la cible soit atteinte malgré les facettes.
CIBLES = {"flexion": 80.0, "extension": 25.0, "inclinaison_gauche": 35.0, "inclinaison_droite": 35.0,
          "rotation_gauche": 45.0, "rotation_droite": 45.0}
MARGE_BUTEE_DEG = 0.5

ROTULE = rb.Rotule(
    rayon_bille=0.8, jeu_radial=0.03, epaisseur_coque=0.35, couverture_deg=115.0, rayon_col=0.4,
    profondeur_plateau=1.9, epaisseur_plateau=0.4, rayon_doigts=1.6, rayon_doigt=0.22, rayon_bout=0.3,
    rayon_plots=2.4, rayon_ergot=0.25, rayon_plot=0.25,
    ergot_arriere=True,   # l'avant reste libre pour l'avant-bras en rotation interne d'épaule (FR3DV2-6 : 4,2 mm)
    butee_flexion_deg=CIBLES["flexion"] / NOMBRE_ROTULES + MARGE_BUTEE_DEG,
    butee_extension_deg=CIBLES["extension"] / NOMBRE_ROTULES + MARGE_BUTEE_DEG,
    butee_inclinaison_deg=CIBLES["inclinaison_gauche"] / NOMBRE_ROTULES + MARGE_BUTEE_DEG,
    butee_torsion_deg=CIBLES["rotation_gauche"] / NOMBRE_ROTULES + MARGE_BUTEE_DEG,
)


def mouvements() -> list[Mouvement]:
    """Axes (aucun côté : module axial) ; sens positif = sens du mouvement nommé (CONVENTIONS §2)."""
    return [
        Mouvement("flexion", (1.0, 0.0, 0.0), CIBLES["flexion"]),                     # le haut part vers −Y
        Mouvement("extension", (-1.0, 0.0, 0.0), CIBLES["extension"]),
        Mouvement("inclinaison_gauche", (0.0, 1.0, 0.0), CIBLES["inclinaison_gauche"]),   # le haut part vers +X
        Mouvement("inclinaison_droite", (0.0, -1.0, 0.0), CIBLES["inclinaison_droite"]),
        Mouvement("rotation_gauche", (0.0, 0.0, 1.0), CIBLES["rotation_gauche"]),         # le regard tourne vers +X
        Mouvement("rotation_droite", (0.0, 0.0, -1.0), CIBLES["rotation_droite"]),
    ]


MOUVEMENTS = mouvements()
ANGLE_MAX_DEG = 60.0          # par rotule : au-delà, « libre »
PAS_AMPLITUDE_DEG = 2.0
PRECISION_AMPLITUDE_DEG = 0.1


def echelle() -> float:
    return d13.TAILLE_REFERENCE_CM / d13.figurine().hauteur


def repere_ossature(nom: str, reglages: d13.Reglages = d13.REGLAGES) -> Vec:
    """Un repère de la chaîne de Dummy 13 réglée (cm à 1,60 m) : hanche, torse (cuvette basse de la poitrine)…"""
    return tuple(c * echelle() for c in d13.figurine(reglages=reglages).reperes[nom])


def hauteur_hanche() -> float:
    return repere_ossature("hanche")[2]


def os_des_etages() -> list[str]:
    return ["bassin"] + [f"lombaire_{k}" for k in range(1, NOMBRE_ROTULES)] + ["thorax"]


def centres() -> list[Vec]:
    """Centres des rotules, de bas en haut : la première sur le bassin, la dernière à la base du thorax."""
    z1, zn = hauteur_hanche() + PREMIERE_ROTULE_SUR_HANCHE_CM, HAUTEUR_BASE_THORAX_CM
    n = NOMBRE_ROTULES
    return [(0.0, PROFONDEUR_HANCHE_Y_CM, z1 + (zn - z1) * k / (n - 1)) for k in range(n)]


def centre(cote=None) -> Vec:
    """La base du thorax (dernière rotule) : le point où le thorax s'articule sur la colonne."""
    return centres()[-1]


def _brut(reglages: d13.Reglages = d13.REGLAGES) -> list[tuple[str, str, object]]:
    """(nom de pièce, os, maillage), repère squelette. `reglages` : l'ossature où s'accroche l'équerre de bassin
    (planche avant / après de l'étape 5) ; seule l'équerre de bassin en dépend."""
    p, C, etages = ROTULE, centres(), os_des_etages()
    out = []
    for k, O in enumerate(C, start=1):
        bas, haut = etages[k - 1], etages[k]
        out += [(f"r{k}_{n}", bas, m) for n, m in rb.pieces_bas(p, O)]
        out += [(f"r{k}_{n}", haut, m) for n, m in rb.pieces_haut(p, O)]
    z_cour = ROTULE.z_couronne[1]
    dessous_plateau = p.profondeur_plateau + p.epaisseur_plateau
    for k in range(1, NOMBRE_ROTULES):   # membrure de chaque vertèbre : de sa couronne à son plateau
        a, b = C[k - 1], C[k]
        out.append((f"membrure_{k}", etages[k], rb.colonne_entre((a[0], a[1], a[2] + z_cour - 0.1),
                                                                 (b[0], b[1], b[2] - dessous_plateau + 0.1), RAYON_MEMBRURE)))
    y0, zh = repere_ossature("bassin", reglages)[1], hauteur_hanche()
    O1, On = C[0], C[-1]
    out.append(("equerre_bassin", "bassin", rb.colonne_entre((0.0, y0, zh + ENTREE_DUMMY13 - 2.0),
                                                            (O1[0], O1[1], O1[2] - dessous_plateau + 0.1), RAYON_MEMBRURE)))
    torse = repere_ossature("torse")
    out.append(("equerre_thorax", "thorax", rb.colonne_entre((On[0], On[1], On[2] + z_cour - 0.1),
                                                            (torse[0], torse[1], torse[2] + ENTREE_DUMMY13), RAYON_MEMBRURE)))
    return out


@functools.lru_cache(maxsize=1)
def _pieces() -> tuple[Piece, ...]:
    return tuple(sorted((Piece(nom_piece("sq", "lombaire", n), nom_os(o), m) for n, o, m in _brut()), key=lambda q: q.nom))


def pieces(cote=None) -> list[Piece]:
    return list(_pieces())


def pieces_pour(reglages: d13.Reglages) -> list[Piece]:
    """Les pièces de la colonne accrochées à une autre ossature (planche avant / après de l'étape 5)."""
    return sorted((Piece(nom_piece("sq", "lombaire", n), nom_os(o), m) for n, o, m in _brut(reglages)),
                  key=lambda q: q.nom)


def os_du_module(cote=None) -> dict[str, tuple[Vec, Vec]]:
    """Tête et queue de chaque os mobile de la colonne (cm, repère squelette)."""
    C = centres()
    etages = os_des_etages()
    out = {etages[k]: (C[k - 1], C[k]) for k in range(1, NOMBRE_ROTULES)}
    out["thorax"] = (C[-1], repere_ossature("cou"))
    return out


def liaisons() -> list[dict]:
    """Une entrée par rotule, de bas en haut : nom, centre, os du bas, os du haut."""
    e = os_des_etages()
    return [{"nom": f"r{k}", "centre": O, "os_bas": e[k - 1], "os_haut": e[k]} for k, O in enumerate(centres(), start=1)]


def mesurer_amplitudes(cote=None, precision_deg: float = PRECISION_AMPLITUDE_DEG):
    """Butée totale de chaque mouvement = somme des butées MESURÉES de chaque rotule (fr3d.checks.colonne)."""
    from fr3d.checks import colonne
    return colonne.amplitudes_totales(sys.modules[__name__], precision_deg)


def controles_propres(cote=None) -> list[str]:
    err = rb.controles(ROTULE, "rotule lombaire")
    C = centres()
    ecart = C[1][2] - C[0][2]
    besoin = ROTULE.z_couronne[1] + ROTULE.profondeur_plateau + ROTULE.epaisseur_plateau + 0.2
    if ecart < besoin:
        err.append(f"étages trop serrés : {ecart:.2f} cm entre rotules, il en faut {besoin:.2f}")
    if not C[0][2] < C[-1][2]:
        err.append("la base du thorax est sous la première rotule")
    return err
