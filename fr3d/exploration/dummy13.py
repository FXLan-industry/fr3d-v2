"""Dummy 13 / Lady 13 : l'ossature nue de la figurine, relevée sur ses fichiers, en Python pur.

Ce module ne contient AUCUNE géométrie de la figurine : seulement des repères relevés sur les
STL (centres de rotule, axes de charnière) et la chaîne qui les relie, en **centimètres de
figurine** (CONVENTIONS §1 : le code ne parle qu'en cm ; 0.30 = 3,0 mm sur la figurine).

D'où viennent les chiffres : chaque repère porte sa provenance (fichier + entité détectée).
Les centres ont été mesurés par ajustement de sphères et de cylindres (RANSAC puis moindres
carrés) sur les sommets des STL d'origine ; la méthode et les sorties brutes sont dans
docs/EXPLORATION-DUMMY13.md §6.

La figurine est debout, jambes et bras tendus vers le bas, repère du projet : Z en haut,
regard -Y, +X = gauche, origine au sol à mi-distance des talons.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

# --------------------------------------------------------------------------------------------
# Sources et licences (l'attribution reste dans le dépôt public)
# --------------------------------------------------------------------------------------------
SOURCES = {
    "dummy13": {
        "titre": "Dummy 13 - version 1.0",
        "auteur": "Gabriel Rosiak (soozafone, Lucky 13 Toys)",
        "licence": "CC BY 4.0",
        "url": "https://www.printables.com/model/981111",
        "dossier": "dummy-13-version-10",
    },
    "torse_feminin": {
        "titre": "Dummy 13 - feminine torso",
        "auteur": "Gabriel Rosiak (soozafone, Lucky 13 Toys)",
        "licence": "CC BY 4.0",
        "url": "https://www.printables.com/model/981895",
        "dossier": "dummy-13-feminine-torso",
    },
    "lady13": {
        "titre": "Lady 13 v1.0",
        "auteur": "Jac (remix de Dummy 13 v1.0 de soozafone)",
        "licence": "CC BY-SA 4.0",
        "url": "https://www.printables.com/model/1397754",
        "dossier": "lady-13-v10",
    },
}

# --------------------------------------------------------------------------------------------
# Catalogue exact des fichiers : ossature ou coque. Aucun classement approximatif par nom :
# une clé absente de ce catalogue est une erreur (voir classer()).
# --------------------------------------------------------------------------------------------
OSSATURE = "ossature"
COQUE = "coque"

CATALOGUE: dict[str, tuple[str, str]] = {
    # Dummy 13 v1.0, "Individual parts - frame"
    "dummy13/frame-abdomen": (OSSATURE, "dummy13"),
    "dummy13/frame-ankle-2x": (OSSATURE, "dummy13"),
    "dummy13/frame-chest": (OSSATURE, "dummy13"),
    "dummy13/frame-clavicle-2x": (OSSATURE, "dummy13"),
    "dummy13/frame-forearm-2x": (OSSATURE, "dummy13"),
    "dummy13/frame-head": (OSSATURE, "dummy13"),
    "dummy13/frame-hip-and-shoulder-4x": (OSSATURE, "dummy13"),
    "dummy13/frame-hips": (OSSATURE, "dummy13"),
    "dummy13/frame-knee-and-elbow-4x": (OSSATURE, "dummy13"),
    "dummy13/frame-neck": (OSSATURE, "dummy13"),
    "dummy13/frame-shin-2x": (OSSATURE, "dummy13"),
    "dummy13/frame-thigh-2x": (OSSATURE, "dummy13"),
    "dummy13/frame-upper-arm-2x": (OSSATURE, "dummy13"),
    "dummy13/frame-waist": (OSSATURE, "dummy13"),
    "dummy13/hand-fist-left": (OSSATURE, "dummy13"),
    "dummy13/hand-fist-right": (OSSATURE, "dummy13"),
    "dummy13/hand-grip-left": (OSSATURE, "dummy13"),
    "dummy13/hand-grip-right": (OSSATURE, "dummy13"),
    "dummy13/hand-open-left": (OSSATURE, "dummy13"),
    "dummy13/hand-open-right": (OSSATURE, "dummy13"),
    # Dummy 13 v1.0, "Individual parts - armor"
    "dummy13/armor-abdomen": (COQUE, "dummy13"),
    "dummy13/armor-crotch": (COQUE, "dummy13"),
    "dummy13/armor-foot-2x": (COQUE, "dummy13"),
    "dummy13/armor-forearm-2x": (COQUE, "dummy13"),
    "dummy13/armor-head": (COQUE, "dummy13"),
    "dummy13/armor-hip-2x": (COQUE, "dummy13"),
    "dummy13/armor-inner-chest": (COQUE, "dummy13"),
    "dummy13/armor-knee-2x": (COQUE, "dummy13"),
    "dummy13/armor-neck": (COQUE, "dummy13"),
    "dummy13/armor-outer-chest": (COQUE, "dummy13"),
    "dummy13/armor-shin-2x": (COQUE, "dummy13"),
    "dummy13/armor-shoulder-2x": (COQUE, "dummy13"),
    "dummy13/armor-thigh-2x": (COQUE, "dummy13"),
    "dummy13/armor-toe-2x": (COQUE, "dummy13"),
    "dummy13/armor-upper-arm-2x": (COQUE, "dummy13"),
    "dummy13/armor-waist": (COQUE, "dummy13"),
    # Torse féminin officiel
    "torse_feminin/frame-abdomen": (OSSATURE, "torse_feminin"),
    "torse_feminin/frame-chest-female": (OSSATURE, "torse_feminin"),
    "torse_feminin/armor-abdomen-female": (COQUE, "torse_feminin"),
    "torse_feminin/armor-inner-chest-female": (COQUE, "torse_feminin"),
    "torse_feminin/armor-outer-chest-female": (COQUE, "torse_feminin"),
    # Lady 13 : objets du female-frame.blend (le reste du fichier est une grappe d'impression)
    "lady13/F_Chest": (OSSATURE, "lady13"),
}

# Fichiers source des clés du catalogue (relatifs au dossier des références).
SOUS_DOSSIER = {
    ("dummy13", OSSATURE): "dummy-13-version-10/Individual parts - frame",
    ("dummy13", COQUE): "dummy-13-version-10/Individual parts - armor",
    ("torse_feminin", OSSATURE): "dummy-13-feminine-torso",
    ("torse_feminin", COQUE): "dummy-13-feminine-torso",
}


class ObjetInclassable(ValueError):
    """Un objet importé n'est ni une coque ni une pièce d'ossature connue."""


def classer(cle: str) -> str:
    """'ossature' ou 'coque' pour une clé exacte du catalogue ; lève ObjetInclassable sinon."""
    try:
        return CATALOGUE[cle][0]
    except KeyError:
        raise ObjetInclassable(
            f"objet {cle!r} : ni coque ni ossature au catalogue de fr3d/exploration/dummy13.py ; "
            "ajoutez-le explicitement, aucun classement par nom approché") from None


def trier(cles: list[str]) -> tuple[list[str], list[str]]:
    """Sépare des clés en (ossature, coques). Échoue sur la première clé inconnue, en les listant toutes."""
    inconnues = sorted(c for c in cles if c not in CATALOGUE)
    if inconnues:
        raise ObjetInclassable(f"{len(inconnues)} objet(s) ni coque ni ossature : {inconnues}")
    oss = sorted(c for c in cles if CATALOGUE[c][0] == OSSATURE)
    coq = sorted(c for c in cles if CATALOGUE[c][0] == COQUE)
    return oss, coq


def chemin_source(cle: str) -> str:
    """Chemin relatif (au dossier des références) du STL d'une clé du catalogue."""
    paquet, nom = cle.split("/", 1)
    if paquet == "lady13":
        raise ValueError("les objets Lady 13 viennent de female-frame.blend, pas d'un STL")
    return f"{SOUS_DOSSIER[(paquet, classer(cle))]}/{nom}.stl"


# --------------------------------------------------------------------------------------------
# Repères relevés sur les STL (cm de figurine, repère propre de chaque pièce telle qu'exportée :
# axe long = Y, épaisseur = Z). Provenance : sortie de la détection, docs §6.
# --------------------------------------------------------------------------------------------
RAYON_BILLE = 0.300        # billes Ø6,0 mm : sphères r = 3,000 mm, hips/waist/abdomen/chest/neck/clavicle/forearm/shin
RAYON_CUVETTE = 0.290      # cuvettes r = 2,90 mm (épaule, cou, tête, cheville, mains) ; 2,85 mm au bas du torse
RAYON_ŒIL = 0.250          # bossage des charnières de genou/coude r = 2,50 mm ; clip en C r = 2,40 mm (serrage 0,1 mm)
ENTRAXE_CHARNIERE = 0.600  # frame-knee-and-elbow-4x : deux C à 6,0 mm d'entraxe

REPERES = {
    # pièce : {repère : (x, y, z) local, cm}
    "frame-hips": {"bille_centre": (0.0, 0.0, 0.0), "bille_L": (0.8, 0.0, 0.0), "bille_R": (-0.8, 0.0, 0.0)},
    "frame-waist": {"cuvette": (0.0, 0.0, 0.0), "bille": (0.0, 1.1, 0.0)},
    "frame-abdomen": {"cuvette": (0.0, 0.0, 0.0), "bille": (0.0, 1.3, 0.0)},
    "frame-chest": {"cuvette": (0.0, 0.0, 0.0), "bille_L": (0.6, 1.4, 0.0), "bille_R": (-0.6, 1.4, 0.0),
                    "cuvette_cou": (0.0, 2.0, 0.0)},
    "frame-chest-female": {"cuvette": (0.0, 0.0, 0.0), "bille_L": (0.5, 1.4, 0.0), "bille_R": (-0.5, 1.4, 0.0),
                           "cuvette_cou": (0.0, 2.05, 0.0)},
    # Lady 13 F_Chest : mesuré dans female-frame.blend, ramené à sa cuvette basse
    "F_Chest": {"cuvette": (0.0, 0.0, 0.0), "bille_L": (0.498, 1.4, 0.0), "bille_R": (-0.498, 1.4, 0.0),
                "cuvette_cou": (0.0, 2.0, 0.0)},
    "frame-clavicle-2x": {"cuvette": (0.0, 0.0, 0.0), "bille": (0.0, 0.7, 0.0)},
    "frame-neck": {"bille_bas": (0.0, 0.0, 0.0), "bille_haut": (0.0, 1.0, 0.0)},
    # cuvette + tige à collerette ; la face haute de la collerette (y = -0,76) bute sous la paroi de la
    # fenêtre du membre (bras y = 1,16 ; cuisse y = 1,96) -> pivot axial (« swivel »)
    "frame-hip-and-shoulder-4x": {"cuvette": (0.0, 0.0, 0.25), "collerette_haut": (0.0, -0.76, 0.25)},
    "frame-thigh-2x": {"œil": (0.0, 0.0, 0.25), "siege_cuvette": (0.0, 2.72, 0.25)},
    "frame-upper-arm-2x": {"œil": (0.0, 0.0, 0.25), "siege_cuvette": (0.0, 1.92, 0.25)},
    "frame-knee-and-elbow-4x": {"c_haut": (0.0, 0.0, 0.14), "c_bas": (0.6, 0.0, 0.14)},
    "frame-shin-2x": {"œil": (0.0, 0.0, 0.25), "bille": (0.0, -2.8, 0.25)},
    "frame-forearm-2x": {"œil": (0.0, 0.0, 0.25), "bille": (0.0, -1.5, 0.25)},
    "frame-ankle-2x": {"cuvette": (0.0, 0.0, 0.25), "patte_pied": (0.0, -0.55, 0.25)},
    "frame-head": {"cuvette": (0.0, 0.0, 0.25), "patte_tete": (0.0, 0.78, 0.25)},
    # centroïde = centre de masse du solide (tétraèdres signés), relevé sur le STL (FR3DV2-4, coude)
    "hand-open-left": {"cuvette": (0.0, 0.0, 0.0), "bout_doigts": (0.0, 1.528, 0.0),
                       "centroide": (-0.03695, 0.52895, 0.00532)},
    "hand-open-right": {"cuvette": (0.0, 0.0, 0.0), "bout_doigts": (0.0, 1.528, 0.0),
                        "centroide": (0.03695, 0.52895, 0.00532)},
}

# Ce que seules les coques donnent (lu pour la hauteur et les enveloppes, jamais monté) :
COQUES_LUES = {
    "sol_a_patte_pied": 0.15,   # armor-foot-2x : la patte de cheville s'enclipse à 1,5 mm au-dessus de la semelle
    "talon_a_cheville": 0.56,   # armor-foot-2x : axe du puits de cheville à 5,6 mm devant le talon
    "cuvette_tete_a_sommet": 1.27,  # armor-head : origine = centre de la cuvette de tête, sommet à +12,7 mm
    "cuvette_tete_a_menton": 0.48,  # armor-head : bas de la coque à -4,8 mm
    "coque_cuisse": (1.20, 0.90),       # armor-thigh-2x, section hors-tout (mm 12,0 x 9,0)
    "coque_bras": (0.80, 0.70),         # armor-upper-arm-2x (8,0 x 7,0)
    "coque_epaule_largeur": 0.80,       # armor-shoulder-2x
    "coque_hanche_largeur": 0.80,       # armor-hip-2x
    "coque_abdomen_feminin": (1.40, 1.134),  # armor-abdomen-female (14,0 x 11,34)
}

# Sections de membrure à mi-longueur (largeur, épaisseur), relevées sur les sommets.
SECTIONS = {
    "cuisse": (0.50, 0.31),      # frame-thigh-2x
    "tibia": (0.50, 0.50),       # frame-shin-2x
    "bras": (0.50, 0.31),        # frame-upper-arm-2x
    "avant_bras": (0.50, 0.31),  # frame-forearm-2x
    "taille": (0.73, 0.50),      # frame-waist
    "abdomen": (0.656, 0.50),    # frame-abdomen
    "cou": (0.49, 0.49),         # frame-neck (col Ø4,9 entre les billes)
    "clavicule": (0.74, 0.50),   # frame-clavicle-2x
}

TORSES = {"dummy13": "frame-chest", "torse_feminin": "frame-chest-female", "lady13": "F_Chest"}

# Encombrement hors-tout des articulations nues, dans le plan où elles croisent le membre
# (cm de figurine, boîtes englobantes des STL), comparé à la section de la silhouette au même endroit.
# Toutes ces pièces sont larges dans le plan de flexion (sagittal) : on compare donc à la
# PROFONDEUR (avant-arrière) de la silhouette ; la bille, sphérique, au diamètre équivalent du poignet.
ENCOMBREMENTS = (
    # clé, libellé, cote figurine, provenance, clé de section silhouette (details de la mesure)
    ("poignet", "poignet : bille d'avant-bras dans la cuvette de main", 0.60, "bille Ø6,0 mm (frame-forearm-2x)",
     "section_poignet_diametre_equivalent"),
    ("coude", "coude : clip en C double", 0.96, "frame-knee-and-elbow-4x, 9,6 mm hors-tout",
     "section_coude_profondeur"),
    ("bras", "bras : membrure", 0.50, "frame-upper-arm-2x, 5,0 mm", "section_bras_profondeur"),
    ("genou", "genou : clip en C double", 0.96, "frame-knee-and-elbow-4x, 9,6 mm hors-tout",
     "section_genou_profondeur"),
    ("cheville", "cheville : cuvette de cheville", 0.90, "frame-ankle-2x, 9,0 mm hors-tout",
     "section_cheville_profondeur"),
    ("cuisse", "cuisse : membrure", 0.50, "frame-thigh-2x, 5,0 mm", "section_cuisse_profondeur"),
)


def table_encombrements(rapport: dict) -> str:
    """Articulation nue portée à 160 cm contre la section de la silhouette au même endroit."""
    s = 160.0 / mesures_figurine(rapport["ossature"]["torse"])["hauteur"]
    sec = {**rapport["details_silhouette"], **rapport["mesures_silhouette_cm"]}
    lignes = ["| où | pièce de la figurine (provenance) | à 160 cm | section de la silhouette | jeu par côté "
              "| pièce / membre |",
              "|---|---|---:|---:|---:|---:|"]
    for _, libelle, cote, prov, cle in ENCOMBREMENTS:
        a, b = cote * s, sec[cle]
        lignes.append(f"| {libelle} | {prov} | {a:.1f} cm | {b:.1f} cm | **{(b - a) / 2:+.1f} cm** | {a / b:.2f} |")
    return "\n".join(lignes)


# --------------------------------------------------------------------------------------------
# Réglages de l'ossature (FR3DV2-15) : adaptations assumées de la figurine, toutes nommées
# --------------------------------------------------------------------------------------------
# Toutes les longueurs sont en cm à 1,60 m (la fraction de H = valeur / 160). Valeur mesurée à côté.
#
# PASSE 2 — GENOU (décision de Tony, 7 décembre 2026). Le centre de rotation du genou doit tomber sur
#    l'axe du genou de la silhouette, sinon la jambe plie au mauvais endroit : genou abaissé, fémur
#    allongé et tibia raccourci d'autant. Écart d'origine mesuré : 44,904 - 42,000 = 2,9 cm (0,018 H).
DECALAGE_GENOU_CM_160 = 2.9
TOLERANCE_GENOU_CM = 0.2
# PASSE 2 — ÉPAULES : élargissement de l'entraxe (δ, total). Tony a tranché : on n'élargit pas
#    (14,2 cm auraient rendu l'ossature plus large que le corps). Reste réglable.
ELARGISSEMENT_EPAULES_CM_160 = 0.0
JEU_MAIN_HANCHE_MIN_CM = 2.0
#
# PASSE 3 — LEVIER 1 : corrections anatomiques mesurées (table §3, docs/EXPLORATION-DUMMY13.md).
#  - épaule remontée : le centre d'épaule de l'ossature est 2,3 cm sous celui de la silhouette
#    (+0,0144 H mesuré). Obtenu en relevant la clavicule autour de sa rotule de torse (la figurine le
#    permet : c'est une rotule), d'un angle tel que la bille d'épaule monte exactement de cette valeur ;
#    le coude suit (le bras ne change pas de longueur).
REMONTEE_EPAULE_CM_160 = 2.3
#  - avant-bras allongé : l'avant-bras de l'ossature est 1,5 cm plus court (+0,0096 H mesuré).
ALLONGEMENT_AVANT_BRAS_CM_160 = 1.5
#  - hanche remontée : le centre de hanche est 4,0 cm sous la référence Drillis & Contini (0,530 H ;
#    figurine 0,504 H, écart +0,026 H = 4,2 cm mesuré, arrondi à 4,0 par décision). Fémur allongé
#    d'autant ; la hauteur totale restant 1,60 m, c'est la COLONNE LOMBAIRE (taille + abdomen) qui
#    absorbe les 4,0 cm (raccourcie dans ses plages vides, PART_TAILLE pour la taille).
REMONTEE_HANCHE_CM_160 = 4.0
PART_TAILLE = 0.53  # part de l'absorption portée par frame-waist (plages vides : 2,76 et 2,44 mm)
#
# PASSE 3 — LEVIER 2 : angle de port du coude (valgus physiologique), en degrés, appliqué dans la
#    pose de repos bras le long du corps SEULEMENT. C'est une POSE DE COMPARAISON : la double
#    charnière du coude de Dummy 13 ne plie que d'avant en arrière, elle n'atteint pas cet angle.
VALGUS_COUDE_DEG = 15.0
#
# PASSE 3 — LEVIER 3 : amincissement de la barre de bassin (total, cm à 1,60 m), si sa largeur
#    extérieure os contre os dépasse la largeur bitrochantérienne de la silhouette. Mesuré : elle ne
#    dépasse pas (rapport `leviers.barre`) -> 0, rien à amincir.
AMINCISSEMENT_BARRE_CM_160 = 0.0
TAILLE_REFERENCE_CM = 160.0
#
# FR3DV2-4 « LONGUEURS » — FÉMUR. La passe 3 calait la hanche sur la référence Drillis & Contini
#    (84,591 cm) et le genou sur la silhouette (42,004 cm) : deux sources, fémur 42,587 cm (0,2662 H),
#    3,4 cm de plus que la référence. Le centre de hanche est désormais MESURÉ sur la silhouette
#    (fr3d.exploration.silhouette.centre_hanche : pli de l'aine en vue de profil, 81,137 cm = 0,5071 H,
#    artefact fr3d/exploration/mesures_silhouette.json, `hauteur_hanche`). Correction = mesuré − passe 3
#    = 81,137 − 84,591 = −3,454 cm (−0,0216 H) : la hanche descend, le fémur raccourcit d'autant
#    (42,587 -> 39,133 cm = 0,2446 H), le genou et la cheville ne bougent pas ; la hauteur restant
#    160,00 cm, c'est de nouveau la COLONNE LOMBAIRE qui absorbe (elle rallonge de 3,454 cm).
CORRECTION_FEMUR_CM_160 = -3.454
TOLERANCE_REPERE_CM = 0.2  # écart résiduel admis entre un centre de l'ossature et son repère sur la silhouette
#
# FR3DV2-4 ÉTAPE 5, PR A — PROFONDEUR (y) DU CENTRE DE HANCHE. Toute l'ossature de Dummy 13 est dans un seul plan
#    frontal, y = −talon_a_cheville (−6,62 cm à 1,60 m). La profondeur du centre de hanche mesurée sur la
#    silhouette est −9,70 cm (axe cheville -> genou prolongé ; MEILLEURE ESTIMATION, incertitude ± 1,59 cm : trois
#    constructions de −11,19 à −8,01 cm ; recoupement sur les planches de marche non concluant —
#    fr3d/exploration/pivot_photos.py, artefact mesures_pivot_photos.json). Correction 3,08 cm > incertitude :
#    la hanche AVANCE (vers −Y) de AVANCEE_HANCHE_CM_160. Ce qui bouge : le bassin de Dummy 13 (translation), la
#    cuisse et la pièce de hanche (inclinées autour du centre de hanche, allongées pour que le genou ne bouge pas),
#    la taille et l'abdomen de Dummy 13 (inclinés autour du bassin, allongés pour que la poitrine ne bouge pas).
#    Ce qui ne bouge pas : genou, tibia, cheville, pied (PR B), poitrine, épaules, cou, tête ; aucune hauteur.
PROFONDEUR_HANCHE_Y_CM_160 = -9.70
#    = y de l'ossature (−6,6174 cm, y_ossature_cm_160()) − PROFONDEUR_HANCHE_Y_CM_160 ; le build vérifie l'égalité
#    à 1e-4 près et que la règle de décision (pivot_photos.decider) dit bien « déplacer ».
AVANCEE_HANCHE_CM_160 = 3.0826


@dataclass(frozen=True)
class Reglages:
    """Les réglages de l'ossature, en cm à 1,60 m. ORIGINE = la figurine telle quelle."""
    genou_cm_160: float = DECALAGE_GENOU_CM_160
    epaules_cm_160: float = ELARGISSEMENT_EPAULES_CM_160
    epaule_haut_cm_160: float = REMONTEE_EPAULE_CM_160
    avant_bras_cm_160: float = ALLONGEMENT_AVANT_BRAS_CM_160
    hanche_cm_160: float = REMONTEE_HANCHE_CM_160
    femur_cm_160: float = CORRECTION_FEMUR_CM_160
    avancee_hanche_cm_160: float = AVANCEE_HANCHE_CM_160   # vers −Y (étape 5, PR A)

    @property
    def montee_hanche_cm_160(self) -> float:
        """Déplacement total du centre de hanche depuis la figurine d'origine (levier 1 + correction du fémur)."""
        return self.hanche_cm_160 + self.femur_cm_160


REGLAGES = Reglages()
ORIGINE = Reglages(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
PASSE_2 = Reglages(DECALAGE_GENOU_CM_160, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
# L'ossature telle que livrée par FR3DV2-15 passe 3 (hanche sur la référence D-C) : l'état « avant » du fémur.
PASSE_3 = Reglages(femur_cm_160=0.0, avancee_hanche_cm_160=0.0)
# L'ossature des étapes 2 à 4 (main e902859) : tout sauf l'avancée de la hanche — l'état « avant » de la PR A.
ETAPE_4 = Reglages(avancee_hanche_cm_160=0.0)


def reglages_dict(reglages: Reglages = REGLAGES) -> dict:
    """Les réglages tels qu'un artefact de scène les consigne (pour savoir s'il est périmé)."""
    return {k: getattr(reglages, k) for k in reglages.__dataclass_fields__}

# Où l'on allonge / raccourcit une pièce : une plage de son axe long (y local, cm de figurine) qui ne
# porte AUCUN sommet. Les sommets sous la plage se déplacent de `bas`, ceux au-dessus de `haut`,
# interpolation linéaire dedans : seules les faces qui traversent la plage s'étirent. Le script
# Blender vérifie que la plage est vide de sommets avant d'étirer (sinon il échoue).
#   cuisse    : œil de genou en bas (y = 0), siège de hanche en haut -> le bas descend (genou + hanche)
#   tibia     : œil de genou en haut (y = 0), bille de cheville en bas -> le haut descend (tibia - d)
#   clavicule : cuvette (y = 0) au torse, bille d'épaule en y = 0,7 -> la bille s'éloigne (+ δ/2)
#   avant-bras: œil de coude en haut (y = 0), bille de poignet en bas -> le bas descend
#   taille, abdomen : cuvette en bas, bille en haut -> le haut descend (absorption de la hanche)
PLAGES_VIDES = {
    "frame-thigh-2x": (0.52, 1.44),         # aucun sommet entre y = 5,0 et 14,5 mm (STL)
    "frame-shin-2x": (-2.34, -0.51),        # aucun sommet entre y = -23,5 et -5,0 mm
    "frame-clavicle-2x": (0.4248, 0.4397),  # aucun sommet entre y = 4,243 et 4,402 mm
    "frame-forearm-2x": (-1.049, -0.501),   # aucun sommet entre y = -10,5 et -5,0 mm
    "frame-waist": (0.3747, 0.6495),        # aucun sommet entre y = 3,742 et 6,5 mm
    "frame-abdomen": (0.6061, 0.8495),      # aucun sommet entre y = 6,056 et 8,5 mm
}


def hauteur_figurine(torse: str = "torse_feminin") -> float:
    """Hauteur semelle -> sommet du crâne (cm de figurine) ; aucun réglage ne la change."""
    R, C = REPERES, COQUES_LUES
    ch = R[TORSES[torse]]
    z = (C["sol_a_patte_pied"] - R["frame-ankle-2x"]["patte_pied"][1] - R["frame-shin-2x"]["bille"][1]
         + ENTRAXE_CHARNIERE + R["frame-thigh-2x"]["siege_cuvette"][1] + R["frame-waist"]["bille"][1]
         + R["frame-abdomen"]["bille"][1] + ch["cuvette_cou"][1] + R["frame-neck"]["bille_haut"][1]
         + C["cuvette_tete_a_sommet"])
    return round(z, 6)


def y_ossature_cm_160(torse: str = "torse_feminin") -> float:
    """Le plan frontal de l'ossature de Dummy 13 (y, cm à 1,60 m) : celui des talons ; aucun réglage ne le change."""
    return -COQUES_LUES["talon_a_cheville"] * TAILLE_REFERENCE_CM / hauteur_figurine(torse)


def vers_figurine(cm_160: float, torse: str = "torse_feminin") -> float:
    """Une longueur donnée en cm à 1,60 m, ramenée en cm de figurine."""
    return cm_160 * hauteur_figurine(torse) / TAILLE_REFERENCE_CM


def absorption_colonne(torse: str = "torse_feminin", reglages: Reglages = REGLAGES) -> tuple[float, float]:
    """(raccourcissement de frame-waist, de frame-abdomen), cm de figurine : la hanche remonte, le torse non."""
    a = vers_figurine(reglages.montee_hanche_cm_160, torse)
    return PART_TAILLE * a, (1 - PART_TAILLE) * a


def etirement(piece: str, torse: str = "torse_feminin", reglages: Reglages = REGLAGES):
    """(plage, déplacement_bas, déplacement_haut) en y local, ou None si la pièce n'est pas étirée."""
    v = lambda x: vers_figurine(x, torse)  # noqa: E731
    if piece == "frame-thigh-2x" and (reglages.genou_cm_160 or reglages.montee_hanche_cm_160
                                      or reglages.avancee_hanche_cm_160):
        e = inclinaison_cuisse(torse, reglages)["allongement"]
        return PLAGES_VIDES[piece], -v(reglages.genou_cm_160 + reglages.montee_hanche_cm_160) - e, 0.0
    if piece == "frame-shin-2x" and reglages.genou_cm_160:
        return PLAGES_VIDES[piece], 0.0, -v(reglages.genou_cm_160)
    if piece == "frame-clavicle-2x" and reglages.epaules_cm_160:
        return PLAGES_VIDES[piece], 0.0, v(reglages.epaules_cm_160) / 2
    if piece == "frame-forearm-2x" and reglages.avant_bras_cm_160:
        return PLAGES_VIDES[piece], -v(reglages.avant_bras_cm_160), 0.0
    if piece in ("frame-waist", "frame-abdomen") and (reglages.montee_hanche_cm_160 or reglages.avancee_hanche_cm_160):
        a_t, a_a = absorption_colonne(torse, reglages)
        e = inclinaison_lombaire(torse, reglages)["allongement"]
        return PLAGES_VIDES[piece], 0.0, (-a_t + PART_TAILLE * e if piece == "frame-waist" else -a_a + (1 - PART_TAILLE) * e)
    return None


def _inclinaison(longueur: float, avancee: float) -> dict:
    """Une pièce verticale de `longueur` dont un bout avance de `avancee` (cm de figurine), l'autre fixe, sans
    changer de hauteur : angle d'inclinaison (degrés, autour de X) et allongement nécessaire."""
    lg = math.hypot(longueur, avancee)
    return {"angle_deg": math.degrees(math.atan2(avancee, longueur)), "allongement": lg - longueur, "longueur": lg}


def inclinaison_cuisse(torse: str = "torse_feminin", reglages: Reglages = REGLAGES) -> dict:
    """La cuisse (et la pièce de hanche) de son centre de hanche, avancé, à l'œil de genou, resté en place."""
    r = _chaine(torse, reglages)
    return _inclinaison(r["z_hanche"] - r["z_genou_haut"], vers_figurine(reglages.avancee_hanche_cm_160, torse))


def inclinaison_lombaire(torse: str = "torse_feminin", reglages: Reglages = REGLAGES) -> dict:
    """La taille + l'abdomen de Dummy 13, du bassin avancé à la cuvette basse de la poitrine, restée en place."""
    r = _chaine(torse, reglages)
    return _inclinaison(r["z_torse"] - r["z_hanche"], vers_figurine(reglages.avancee_hanche_cm_160, torse))


def etirer_y(y: float, etir) -> float:
    """Image d'une ordonnée locale par l'étirement (identité si etir est None)."""
    if etir is None:
        return y
    (a, b), ub, uh = etir
    if y <= a:
        return y + ub
    if y >= b:
        return y + uh
    return y + ub + (uh - ub) * (y - a) / (b - a)


def longueur_clavicule(torse: str = "torse_feminin", reglages: Reglages = REGLAGES) -> float:
    """Entraxe cuvette -> bille de la clavicule (cm de figurine), allongement compris."""
    return REPERES["frame-clavicle-2x"]["bille"][1] + vers_figurine(reglages.epaules_cm_160, torse) / 2


def elevation_clavicule(torse: str = "torse_feminin", reglages: Reglages = REGLAGES) -> float:
    """Angle (degrés) dont la clavicule se relève autour de sa rotule de torse pour remonter l'épaule."""
    h = vers_figurine(reglages.epaule_haut_cm_160, torse)
    L = longueur_clavicule(torse, reglages)
    if h > L:
        raise ValueError(f"remontée d'épaule {reglages.epaule_haut_cm_160} cm plus longue que la clavicule")
    return math.degrees(math.asin(h / L))


# --------------------------------------------------------------------------------------------
# La chaîne : centres d'articulation de la figurine debout (cm de figurine)
# --------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Figurine:
    torse: str
    reperes: dict  # nom -> (x, y, z), côté gauche (+X) pour les repères pairs
    hauteur: float
    reglages: Reglages = ORIGINE


def _chaine(torse: str = "torse_feminin", reglages: Reglages = REGLAGES) -> dict:
    """Les hauteurs de la chaîne debout (cm de figurine), du sol à la poitrine. Aucune ne dépend de l'avancée de
    la hanche : la cuisse et la lombaire s'inclinent en s'allongeant d'autant."""
    if torse not in TORSES:
        raise ValueError(f"torse inconnu {torse!r}, attendu {sorted(TORSES)}")
    R, C = REPERES, COQUES_LUES
    d = vers_figurine(reglages.genou_cm_160, torse)
    dh = vers_figurine(reglages.montee_hanche_cm_160, torse)
    a_t, a_a = absorption_colonne(torse, reglages)
    z = {"z_cheville": C["sol_a_patte_pied"] - R["frame-ankle-2x"]["patte_pied"][1]}
    z["z_genou_bas"] = z["z_cheville"] - R["frame-shin-2x"]["bille"][1] - d
    z["z_genou_haut"] = z["z_genou_bas"] + ENTRAXE_CHARNIERE
    z["z_hanche"] = z["z_genou_haut"] + R["frame-thigh-2x"]["siege_cuvette"][1] + d + dh
    z["z_taille"] = z["z_hanche"] + R["frame-waist"]["bille"][1] - a_t
    z["z_torse"] = z["z_taille"] + R["frame-abdomen"]["bille"][1] - a_a
    return z


def _rot_x(angle_deg: float):
    a = math.radians(angle_deg)
    c, s = math.cos(a), math.sin(a)
    return ((1.0, 0.0, 0.0), (0.0, c, -s), (0.0, s, c))


def _tourne(p, pivot, R):
    q = _mat_vec(R, tuple(p[k] - pivot[k] for k in range(3)))
    return tuple(pivot[k] + q[k] for k in range(3))


def taille_droite(torse: str = "torse_feminin", reglages: Reglages = REGLAGES) -> float:
    """Hauteur de la cuvette d'abdomen AVANT l'inclinaison de la lombaire (taille allongée de sa part)."""
    return (_chaine(torse, reglages)["z_taille"]
            + PART_TAILLE * inclinaison_lombaire(torse, reglages)["allongement"])


def figurine(torse: str = "torse_feminin", reglages: Reglages = REGLAGES) -> Figurine:
    """Assemble la chaîne debout, bras le long du corps, et renvoie les centres (côté gauche, +X)."""
    if torse not in TORSES:
        raise ValueError(f"torse inconnu {torse!r}, attendu {sorted(TORSES)}")
    R, C = REPERES, COQUES_LUES
    ch = R[TORSES[torse]]
    zc = _chaine(torse, reglages)
    L_cl = longueur_clavicule(torse, reglages)
    th = math.radians(elevation_clavicule(torse, reglages))
    y0 = -C["talon_a_cheville"]
    yh = y0 - vers_figurine(reglages.avancee_hanche_cm_160, torse)   # centre de hanche et bassin, avancés
    hx = R["frame-hips"]["bille_L"][0]
    z_cheville, z_genou_bas, z_genou_haut = zc["z_cheville"], zc["z_genou_bas"], zc["z_genou_haut"]
    z_hanche, z_torse = zc["z_hanche"], zc["z_torse"]
    # la cuvette d'abdomen, sur la lombaire inclinée autour du bassin
    taille = _tourne((0.0, yh, taille_droite(torse, reglages)), (0.0, yh, z_hanche),
                     _rot_x(-inclinaison_lombaire(torse, reglages)["angle_deg"]))
    z_clavicule = z_torse + ch["bille_L"][1]
    z_epaule = z_clavicule + L_cl * math.sin(th)
    x_epaule = ch["bille_L"][0] + L_cl * math.cos(th)
    z_coude_haut = z_epaule - R["frame-upper-arm-2x"]["siege_cuvette"][1]
    z_coude_bas = z_coude_haut - ENTRAXE_CHARNIERE
    z_poignet = z_coude_bas + R["frame-forearm-2x"]["bille"][1] - vers_figurine(reglages.avant_bras_cm_160, torse)
    z_cou = z_torse + ch["cuvette_cou"][1]
    z_tete = z_cou + R["frame-neck"]["bille_haut"][1]
    rep = {
        "cheville": (hx, y0, z_cheville),
        "genou_bas": (hx, y0, z_genou_bas),
        "genou_haut": (hx, y0, z_genou_haut),
        "genou": (hx, y0, (z_genou_bas + z_genou_haut) / 2),
        "hanche": (hx, yh, z_hanche),
        "bassin": (0.0, yh, z_hanche),
        "taille": taille,
        "torse": (0.0, y0, z_torse),
        "clavicule": (ch["bille_L"][0], y0, z_clavicule),
        "epaule": (x_epaule, y0, z_epaule),
        "coude_haut": (x_epaule, y0, z_coude_haut),
        "coude_bas": (x_epaule, y0, z_coude_bas),
        "coude": (x_epaule, y0, (z_coude_haut + z_coude_bas) / 2),
        "poignet": (x_epaule, y0, z_poignet),
        "bout_doigts": (x_epaule, y0, z_poignet - R["hand-open-left"]["bout_doigts"][1]),
        "cou": (0.0, y0, z_cou),
        "tete": (0.0, y0, z_tete),
        "menton": (0.0, y0, z_tete - C["cuvette_tete_a_menton"]),
        "sommet": (0.0, y0, z_tete + C["cuvette_tete_a_sommet"]),
    }
    return Figurine(torse, rep, round(rep["sommet"][2], 6), reglages)


# --------------------------------------------------------------------------------------------
# Pose des bras : abduction dans le plan frontal (rotation autour de Y), mesurée depuis la verticale
# --------------------------------------------------------------------------------------------
def _rot_y(angle_deg: float):
    a = math.radians(angle_deg)
    c, s = math.cos(a), math.sin(a)
    return ((c, 0.0, s), (0.0, 1.0, 0.0), (-s, 0.0, c))


def _mat_vec(m, v):
    return tuple(m[i][0] * v[0] + m[i][1] * v[1] + m[i][2] * v[2] for i in range(3))


def _mat_mat(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def angle_rotation_y(cote: str, abduction_deg: float) -> float:
    """Angle autour de +Y qui écarte le bras du côté `cote` de `abduction_deg` (vers l'extérieur)."""
    return -abduction_deg if cote == "L" else abduction_deg


# --------------------------------------------------------------------------------------------
# Placement des pièces d'ossature : orientation (images des axes locaux x, y, z dans le monde)
# et ancre (repère local -> point monde). Rotations propres (déterminant +1), aucun miroir :
# la figurine utilise la même pièce à gauche et à droite.
# --------------------------------------------------------------------------------------------
ORIENTATIONS = {
    # plaques du tronc dans le plan frontal : axe long vers le haut, épaisseur d'avant en arrière
    "frontal": ((1, 0, 0), (0, 0, 1), (0, -1, 0)),
    # membres : axe long vers le haut, épaisseur selon X -> les charnières (axe Z local) sont latérales
    "membre": ((0, 1, 0), (0, 0, 1), (1, 0, 0)),
    # clip de genou/coude : ses deux C empilés verticalement (x local vers le bas), axes latéraux
    "clip": ((0, 0, -1), (0, 1, 0), (1, 0, 0)),
    "clavicule.L": ((0, 0, -1), (1, 0, 0), (0, -1, 0)),
    "clavicule.R": ((0, 0, 1), (-1, 0, 0), (0, -1, 0)),
    # mains pendantes, pouce vers l'avant (-Y) : le pouce est côté -x local à gauche, +x local à droite
    "main.L": ((0, 1, 0), (0, 0, -1), (-1, 0, 0)),
    "main.R": ((0, -1, 0), (0, 0, -1), (1, 0, 0)),
}


def _det(m):
    (a, b, c), (d, e, f), (g, h, i) = m
    return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)


@dataclass(frozen=True)
class Placement:
    instance: str          # nom de l'objet dans la scène
    cle: str               # clé du catalogue (fichier source)
    piece: str             # clé de REPERES
    orientation: str
    ancre: str             # repère local posé sur ...
    monde: tuple           # ... ce point monde (cm de figurine), avant pose
    etir: tuple | None = None   # étirement de la pièce (voir etirement())
    pose: tuple = ()            # rotations successives ((pivot monde), angle en degrés[, axe "y" (défaut) ou "x"])

    def colonnes(self):
        return ORIENTATIONS[self.orientation]

    def local(self, p):
        """Le point local après étirement de la pièce."""
        return (p[0], etirer_y(p[1], self.etir), p[2])

    def affine(self):
        """(A, t) : point monde = A . local_étiré + t (pose comprise)."""
        cx, cy, cz = self.colonnes()
        A = tuple(tuple((cx, cy, cz)[j][i] for j in range(3)) for i in range(3))
        a = self.local(REPERES[self.piece][self.ancre])
        Aa = _mat_vec(A, a)
        t = tuple(self.monde[i] - Aa[i] for i in range(3))
        for pivot, ang, *axe in self.pose:
            R = _rot_x(ang) if axe == ["x"] else _rot_y(ang)
            A = _mat_mat(R, A)
            q = _mat_vec(R, tuple(t[k] - pivot[k] for k in range(3)))
            t = tuple(pivot[i] + q[i] for i in range(3))
        return A, t

    def vers_monde(self, p):
        A, t = self.affine()
        q = _mat_vec(A, self.local(p))
        return tuple(q[i] + t[i] for i in range(3))

    def repere_monde(self, nom):
        return self.vers_monde(REPERES[self.piece][nom])


def placements(torse: str = "torse_feminin", reglages: Reglages = REGLAGES,
               abduction=(0.0, 0.0)) -> list[Placement]:
    """Pièces montées. `abduction` = (bras, avant-bras) en degrés depuis la verticale, plan frontal,
    pour les deux côtés, ou {"L": (bras, avant-bras), "R": (...)} côté par côté.

    Le bras entier tourne autour du centre de la rotule d'épaule ; si l'avant-bras a un autre angle,
    avant-bras et main tournent en plus autour de l'œil bas du coude.
    """
    f = figurine(torse, reglages)
    r = f.reperes
    pq_torse = {"dummy13": "dummy13", "torse_feminin": "torse_feminin", "lady13": "lady13"}[torse]
    # FR3DV2-4 étape 5, PR A : lombaire de Dummy 13 inclinée autour du bassin (avancé), cuisse et pièce de hanche
    # inclinées autour du centre de hanche ; rien si la hanche n'avance pas.
    avance = bool(reglages.avancee_hanche_cm_160)
    pose_lomb = ((r["bassin"], -inclinaison_lombaire(torse, reglages)["angle_deg"], "x"),) if avance else ()
    angle_cuisse = inclinaison_cuisse(torse, reglages)["angle_deg"]
    P = [
        Placement("D13_hips", "dummy13/frame-hips", "frame-hips", "frontal", "bille_centre", r["bassin"]),
        Placement("D13_waist", "dummy13/frame-waist", "frame-waist", "frontal", "cuvette", r["bassin"],
                  etirement("frame-waist", torse, reglages), pose_lomb),
        Placement("D13_abdomen", "dummy13/frame-abdomen", "frame-abdomen", "frontal", "cuvette",
                  (0.0, r["bassin"][1], taille_droite(torse, reglages)), etirement("frame-abdomen", torse, reglages),
                  pose_lomb),
        Placement("D13_chest", f"{pq_torse}/{TORSES[torse]}", TORSES[torse], "frontal", "cuvette", r["torse"]),
        Placement("D13_neck", "dummy13/frame-neck", "frame-neck", "frontal", "bille_bas", r["cou"]),
        Placement("D13_head", "dummy13/frame-head", "frame-head", "membre", "cuvette", r["tete"]),
    ]
    for c, s in (("L", 1.0), ("R", -1.0)):
        def m(k):
            x, y, z = r[k]
            return (s * x, y, z)

        def et(piece):
            return etirement(piece, torse, reglages)
        ab_bras, ab_avant = abduction[c] if isinstance(abduction, dict) else abduction
        elev = elevation_clavicule(torse, reglages)
        pose_clav = ((m("clavicule"), angle_rotation_y(c, elev)),) if elev else ()  # bout latéral relevé
        pose_bras = ((m("epaule"), angle_rotation_y(c, ab_bras)),) if ab_bras else ()
        pose_avant = pose_bras
        if ab_avant != ab_bras:
            pivot = m("coude_bas")
            if ab_bras:
                e0 = m("epaule")
                q = _mat_vec(_rot_y(angle_rotation_y(c, ab_bras)), tuple(pivot[k] - e0[k] for k in range(3)))
                pivot = tuple(e0[k] + q[k] for k in range(3))
            pose_avant = pose_bras + ((pivot, angle_rotation_y(c, ab_avant - ab_bras)),)
        cote = "left" if c == "L" else "right"
        P += [
            Placement(f"D13_clavicle.{c}", "dummy13/frame-clavicle-2x", "frame-clavicle-2x", f"clavicule.{c}",
                      "cuvette", m("clavicule"), et("frame-clavicle-2x"), pose_clav),
            Placement(f"D13_shoulder.{c}", "dummy13/frame-hip-and-shoulder-4x", "frame-hip-and-shoulder-4x", "membre",
                      "cuvette", m("epaule"), None, pose_bras),
            Placement(f"D13_upper_arm.{c}", "dummy13/frame-upper-arm-2x", "frame-upper-arm-2x", "membre",
                      "siege_cuvette", m("epaule"), None, pose_bras),
            Placement(f"D13_elbow.{c}", "dummy13/frame-knee-and-elbow-4x", "frame-knee-and-elbow-4x", "clip",
                      "c_haut", m("coude_haut"), None, pose_bras),
            Placement(f"D13_forearm.{c}", "dummy13/frame-forearm-2x", "frame-forearm-2x", "membre", "œil",
                      m("coude_bas"), et("frame-forearm-2x"), pose_avant),
            Placement(f"D13_hand.{c}", f"dummy13/hand-open-{cote}", f"hand-open-{cote}", f"main.{c}", "cuvette",
                      m("poignet"), None, pose_avant),
            Placement(f"D13_hip.{c}", "dummy13/frame-hip-and-shoulder-4x", "frame-hip-and-shoulder-4x", "membre",
                      "cuvette", m("hanche"), None, ((m("hanche"), angle_cuisse, "x"),) if avance else ()),
            Placement(f"D13_thigh.{c}", "dummy13/frame-thigh-2x", "frame-thigh-2x", "membre", "siege_cuvette",
                      m("hanche"), et("frame-thigh-2x"), ((m("hanche"), angle_cuisse, "x"),) if avance else ()),
            Placement(f"D13_knee.{c}", "dummy13/frame-knee-and-elbow-4x", "frame-knee-and-elbow-4x", "clip", "c_haut",
                      m("genou_haut")),
            Placement(f"D13_shin.{c}", "dummy13/frame-shin-2x", "frame-shin-2x", "membre", "œil", m("genou_bas"),
                      et("frame-shin-2x")),
            Placement(f"D13_ankle.{c}", "dummy13/frame-ankle-2x", "frame-ankle-2x", "membre", "cuvette",
                      m("cheville")),
        ]
    return sorted(P, key=lambda p: p.instance)


# Paires (instance, repère) qui doivent coïncider une fois montées : c'est la preuve que la chaîne
# est fermée, rejouée en Python (tests) et dans Blender (scène).
def liaisons(torse: str = "torse_feminin") -> list[tuple[tuple[str, str], tuple[str, str]]]:
    L = [
        (("D13_hips", "bille_centre"), ("D13_waist", "cuvette")),
        (("D13_waist", "bille"), ("D13_abdomen", "cuvette")),
        (("D13_abdomen", "bille"), ("D13_chest", "cuvette")),
        (("D13_chest", "cuvette_cou"), ("D13_neck", "bille_bas")),
        (("D13_neck", "bille_haut"), ("D13_head", "cuvette")),
    ]
    for c in ("L", "R"):
        L += [
            (("D13_chest", f"bille_{c}"), (f"D13_clavicle.{c}", "cuvette")),
            ((f"D13_clavicle.{c}", "bille"), (f"D13_shoulder.{c}", "cuvette")),
            ((f"D13_shoulder.{c}", "cuvette"), (f"D13_upper_arm.{c}", "siege_cuvette")),
            ((f"D13_upper_arm.{c}", "œil"), (f"D13_elbow.{c}", "c_haut")),
            ((f"D13_elbow.{c}", "c_bas"), (f"D13_forearm.{c}", "œil")),
            ((f"D13_forearm.{c}", "bille"), (f"D13_hand.{c}", "cuvette")),
            (("D13_hips", f"bille_{c}"), (f"D13_hip.{c}", "cuvette")),
            ((f"D13_hip.{c}", "cuvette"), (f"D13_thigh.{c}", "siege_cuvette")),
            ((f"D13_thigh.{c}", "œil"), (f"D13_knee.{c}", "c_haut")),
            ((f"D13_knee.{c}", "c_bas"), (f"D13_shin.{c}", "œil")),
            ((f"D13_shin.{c}", "bille"), (f"D13_ankle.{c}", "cuvette")),
        ]
    return L


def controler_assemblage(torse: str = "torse_feminin", tol: float = 1e-6, reglages: Reglages = REGLAGES,
                         abduction=(0.0, 0.0)) -> list[str]:
    """Chaque liaison coïncide, chaque orientation est une rotation propre."""
    P = {p.instance: p for p in placements(torse, reglages, abduction)}
    err = []
    for nom, m in sorted(ORIENTATIONS.items()):
        if abs(_det(m) - 1.0) > 1e-9:
            err.append(f"orientation {nom} : déterminant {_det(m)} (rotation propre attendue)")
    for (i1, r1), (i2, r2) in liaisons(torse):
        a, b = P[i1].repere_monde(r1), P[i2].repere_monde(r2)
        if math.dist(a, b) > tol:
            err.append(f"{i1}.{r1} {a} != {i2}.{r2} {b}")
    return err


def _ellipse_perimetre(a: float, b: float) -> float:
    """Ramanujan, a et b = demi-axes."""
    return math.pi * (3 * (a + b) - math.sqrt((3 * a + b) * (a + 3 * b)))


def mesures_figurine(torse: str = "torse_feminin", reglages: Reglages = REGLAGES) -> dict[str, float]:
    """Les repères de la grille d'analyse, en cm de figurine (mêmes clés que la silhouette), réglages compris."""
    f = figurine(torse, reglages)
    r, H = f.reperes, f.hauteur
    z = {k: v[2] for k, v in r.items()}
    tete = z["sommet"] - z["menton"]
    ab = COQUES_LUES["coque_abdomen_feminin"]
    return {
        "hauteur": H,
        "hauteur_tete": tete,
        "hauteur_menton": z["menton"],
        "hauteur_epaule": z["epaule"],
        "hauteur_coude": z["coude"],
        "hauteur_poignet": z["poignet"],
        "hauteur_hanche": z["hanche"],
        "hauteur_genou": z["genou"],
        "hauteur_cheville": z["cheville"],
        "longueur_femur": z["hanche"] - z["genou"],
        "longueur_tibia": z["genou"] - z["cheville"],
        "longueur_bras": z["epaule"] - z["coude"],
        "longueur_avant_bras": z["coude"] - z["poignet"],
        "ecart_centres_hanches": 2 * r["hanche"][0],
        "ecart_centres_epaules": 2 * r["epaule"][0],
        "largeur_epaules": 2 * r["epaule"][0] + COQUES_LUES["coque_epaule_largeur"],
        "largeur_bassin": 2 * r["hanche"][0] + COQUES_LUES["coque_hanche_largeur"],
        "tour_taille": _ellipse_perimetre(ab[0] / 2, ab[1] / 2),
        "epaisseur_cuisse": COQUES_LUES["coque_cuisse"][0],
        "epaisseur_bras": COQUES_LUES["coque_bras"][0],
        "membrure_cuisse": SECTIONS["cuisse"][0],
        "membrure_bras": SECTIONS["bras"][0],
    }


# --------------------------------------------------------------------------------------------
# La grille d'analyse : libellés, méthodes, et table des écarts en fraction de hauteur
# --------------------------------------------------------------------------------------------
GRILLE = (
    # clé, libellé, méthode côté figurine (la méthode côté silhouette : fr3d.exploration.silhouette.METHODES)
    ("hauteur_tete", "hauteur de la tête", "coque de tête lue : sommet - menton"),
    ("hauteur_menton", "menton, depuis le sol", "cuvette de tête - 4,8 mm (coque lue)"),
    ("hauteur_epaule", "centre d'épaule", "bille de clavicule = rotule d'épaule"),
    ("hauteur_coude", "centre de coude", "milieu des deux axes du clip en C"),
    ("hauteur_poignet", "centre de poignet", "bille d'avant-bras"),
    ("hauteur_hanche", "centre de hanche", "bille latérale de frame-hips"),
    ("hauteur_genou", "centre de genou", "milieu des deux axes du clip en C"),
    ("hauteur_cheville", "centre de cheville", "bille de tibia"),
    ("longueur_femur", "longueur fémur", "hanche -> genou"),
    ("longueur_tibia", "longueur tibia", "genou -> cheville"),
    ("longueur_bras", "longueur bras", "épaule -> coude"),
    ("longueur_avant_bras", "longueur avant-bras", "coude -> poignet"),
    ("ecart_centres_hanches", "écart des centres de hanche", "entraxe des billes de frame-hips"),
    ("ecart_centres_epaules", "écart des centres d'épaule", "entraxe des billes de clavicule"),
    ("largeur_epaules", "largeur d'épaules (enveloppe)", "entraxe d'épaules + coque d'épaule (estimé)"),
    ("largeur_bassin", "largeur de bassin (enveloppe)", "entraxe de hanches + coque de hanche (estimé)"),
    ("tour_taille", "tour de taille", "ellipse de la coque d'abdomen féminine (estimé)"),
    ("epaisseur_cuisse", "épaisseur de cuisse (enveloppe)", "coque de cuisse, hors-tout"),
    ("epaisseur_bras", "épaisseur de bras (enveloppe)", "coque de bras, hors-tout"),
    ("membrure_cuisse", "section de membrure, cuisse", "frame-thigh-2x, largeur à mi-longueur"),
    ("membrure_bras", "section de membrure, bras", "frame-upper-arm-2x, largeur à mi-longueur"),
)


# Lignes de la grille dont la valeur « figurine » vient d'une COQUE (lue, jamais montée) : elles
# disparaîtront avec les coques et n'ont pas la valeur de décision d'un centre d'articulation.
LIGNES_ENVELOPPE = frozenset({"hauteur_tete", "hauteur_menton", "largeur_epaules", "largeur_bassin", "tour_taille",
                              "epaisseur_cuisse", "epaisseur_bras"})
# Où cercler un écart sur la planche : au repère, ou au milieu des deux repères d'un segment.
LIEUX_ECART = {
    "hauteur_epaule": ("epaule",), "hauteur_coude": ("coude",), "hauteur_poignet": ("poignet",),
    "hauteur_genou": ("genou",), "hauteur_cheville": ("cheville",), "longueur_tibia": ("genou", "cheville"),
    "longueur_bras": ("epaule", "coude"), "longueur_avant_bras": ("coude", "poignet"),
    "ecart_centres_hanches": ("hanche",), "ecart_centres_epaules": ("epaule",),
}


def ecarts(fig: dict, sil: dict) -> list[dict]:
    """Écarts silhouette - figurine mesurés des deux côtés (fraction de H et cm à 160), du plus grand au
    plus petit en valeur absolue, chacun marqué « ossature » ou « enveloppe »."""
    ff, fs = fractions(fig), fractions(sil)
    lib = {c: l for c, l, _ in GRILLE}
    out = []
    for cle, _, _ in GRILLE:
        if fs.get(cle) is None:
            continue
        e = fs[cle] - ff[cle]
        out.append({"cle": cle, "libelle": lib[cle], "ecart_h": e, "ecart_cm_160": e * TAILLE_REFERENCE_CM,
                    "nature": "enveloppe" if cle in LIGNES_ENVELOPPE else "ossature"})
    return sorted(out, key=lambda r: (-abs(r["ecart_h"]), r["cle"]))


def ecarts_retenus(fig: dict, sil: dict, n: int = 3) -> list[dict]:
    """Les n plus grands écarts portés par l'ossature (centres et segments), cerclés sur la planche."""
    return [r for r in ecarts(fig, sil) if r["nature"] == "ossature"][:n]


def reference_anthropometrique() -> dict[str, float]:
    """Fractions de H de Drillis & Contini (fr3d/measures/proportions.py), pour les repères qu'elles définissent.

    Attention : leur « épaule » est l'acromion (peau), pas le centre articulaire.
    """
    from fr3d.measures.proportions import RAPPORTS as R
    return {
        "hauteur_tete": 1.0 - R["hauteur_menton"],
        "hauteur_menton": R["hauteur_menton"],
        "hauteur_epaule": R["hauteur_epaule"],
        "hauteur_coude": R["hauteur_coude"],
        "hauteur_poignet": R["hauteur_poignet"],
        "hauteur_hanche": R["hauteur_hanche"],
        "hauteur_genou": R["hauteur_genou"],
        "hauteur_cheville": R["hauteur_cheville"],
        "longueur_femur": R["hauteur_hanche"] - R["hauteur_genou"],
        "longueur_tibia": R["hauteur_genou"] - R["hauteur_cheville"],
        "longueur_bras": R["hauteur_epaule"] - R["hauteur_coude"],
        "longueur_avant_bras": R["hauteur_coude"] - R["hauteur_poignet"],
        "largeur_epaules": R["largeur_epaules"],
        "largeur_bassin": R["largeur_hanches"],
    }


def fractions(mesures: dict) -> dict:
    H = mesures["hauteur"]
    return {k: (None if v is None else v / H) for k, v in mesures.items() if k != "hauteur"}


def table_markdown(fig: dict, sil: dict | None) -> str:
    """Figurine à gauche, silhouette à droite, écart en fraction de hauteur (silhouette - figurine).

    Quand la silhouette ne donne pas un repère, la case dit « à remplir » et l'écart est pris contre
    la référence anthropométrique, marqué (réf.).
    """
    ff = fractions(fig)
    fs = fractions(sil) if sil else {}
    dc = reference_anthropometrique()
    lignes = [
        "| repère | figurine (× H) | silhouette (× H) | écart sil. - fig. (× H) | réf. D-C (× H) "
        "| silhouette à 160 cm | figurine portée à 160 cm |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for cle, libelle, _ in GRILLE:
        a, b, r = ff[cle], fs.get(cle), dc.get(cle)
        rc = f"{r:.3f}" if r is not None else "—"
        if b is not None:
            lignes.append(f"| {libelle} | {a:.3f} | {b:.3f} | **{b - a:+.3f}** | {rc} | {b * 160:.1f} cm | {a * 160:.1f} cm |")
        elif r is not None:
            lignes.append(f"| {libelle} | {a:.3f} | à remplir | {r - a:+.3f} (réf.) | {rc} | — | {a * 160:.1f} cm |")
        else:
            lignes.append(f"| {libelle} | {a:.3f} | — | — | {rc} | — | {a * 160:.1f} cm |")
    nt_f = fig["hauteur"] / fig["hauteur_tete"]
    nt = f"{sil['hauteur'] / sil['hauteur_tete']:.2f}" if sil else "à remplir"
    lignes.append(f"| **rapport en têtes** (H / tête) | {nt_f:.2f} | {nt} | | {1 / dc['hauteur_tete']:.2f} | | |")
    return "\n".join(lignes)
