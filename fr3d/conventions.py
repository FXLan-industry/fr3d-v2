"""Conventions FR3D-v2 : la source unique des unités, axes, noms et matériaux.

Tout autre module importe d'ici ; aucune de ces valeurs n'est recopiée ailleurs.
La justification de chaque choix est dans docs/CONVENTIONS.md.
"""
from __future__ import annotations

import re

# --- Unité -----------------------------------------------------------------
# Une seule unité dans tout le code : le centimètre. 1 unité Blender = 1 cm.
UNITE = "cm"
BLENDER_SCALE_LENGTH = 0.01  # scene.unit_settings.scale_length : 1 BU = 0,01 m
BLENDER_LENGTH_UNIT = "CENTIMETERS"

# Précision des comparaisons et de la forme canonique : 1 µm = 1e-4 cm.
PRECISION = 1e-4
DECIMALES_CANONIQUES = 4

# --- Repère ----------------------------------------------------------------
# Repère du squelette = repère monde Blender, Z en haut, personnage regardant -Y.
# Origine : au sol, à mi-distance des talons. +X = côté GAUCHE du personnage.
HAUT = (0.0, 0.0, 1.0)
AVANT = (0.0, -1.0, 0.0)
GAUCHE = (1.0, 0.0, 0.0)
COTES = ("L", "R")  # L = gauche du personnage (+X), R = droite (-X)


def signe_cote(cote: str) -> float:
    """+1 pour le côté gauche (L, +X), -1 pour le côté droit (R, -X)."""
    if cote not in COTES:
        raise ValueError(f"côté inconnu {cote!r}, attendu L ou R")
    return 1.0 if cote == "L" else -1.0


# --- Nommage ---------------------------------------------------------------
PREFIXE = "FR2"
COUCHES = {
    "sq": "squelette",  # couche mobile, porte les articulations
    "cq": "coque",      # coques fines et rigides, une par os
}
_SEG = r"[a-z0-9]+(?:_[a-z0-9]+)*"
_COTE = r"(?:\.(?:L|R))?"
RE_PIECE = re.compile(rf"^{PREFIXE}_(?:sq|cq)_(?P<module>[a-z0-9]+)_(?P<piece>{_SEG}){_COTE}$")
RE_OS = re.compile(rf"^{PREFIXE}_os_{_SEG}{_COTE}$")
RE_MATERIAU = re.compile(rf"^{PREFIXE}_mat_(?:squelette|coque)$")
NOM_ARMATURE = f"{PREFIXE}_armature"


def nom_piece(couche: str, module: str, piece: str, cote: str | None = None) -> str:
    if couche not in COUCHES:
        raise ValueError(f"couche inconnue {couche!r}")
    nom = f"{PREFIXE}_{couche}_{module}_{piece}" + (f".{cote}" if cote else "")
    if not RE_PIECE.match(nom):
        raise ValueError(f"nom de pièce non conforme : {nom!r}")
    return nom


def nom_os(os_: str, cote: str | None = None) -> str:
    nom = f"{PREFIXE}_os_{os_}" + (f".{cote}" if cote else "")
    if not RE_OS.match(nom):
        raise ValueError(f"nom d'os non conforme : {nom!r}")
    return nom


# --- Matériaux : un seul par couche ----------------------------------------
# Couleurs en RVB linéaire (Principled BSDF, Base Color).
MATERIAUX = {
    "sq": {
        "nom": f"{PREFIXE}_mat_squelette",
        "couleur": (0.80, 0.22, 0.02),  # orange brûlé mat : contraste fort sur fond clair et coque blanche
        "rugosite": 1.0,
        "metal": 0.0,
    },
    "cq": {
        "nom": f"{PREFIXE}_mat_coque",
        "couleur": (0.86, 0.86, 0.84),  # blanc neutre provisoire ; le nacré viendra avec le design
        "rugosite": 0.35,
        "metal": 0.0,
    },
}


def materiau_de(nom_objet: str) -> str:
    """Le seul matériau autorisé pour une pièce, déduit de sa couche."""
    m = RE_PIECE.match(nom_objet)
    if not m:
        raise ValueError(f"nom de pièce non conforme : {nom_objet!r}")
    couche = nom_objet.split("_")[1]
    return MATERIAUX[couche]["nom"]
