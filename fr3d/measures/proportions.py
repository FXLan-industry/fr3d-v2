"""Mesures et proportions du squelette féminin de 1,60 m — en centimètres.

Les hauteurs de repères sont des fractions de la taille H, d'après les rapports
segmentaires de Drillis & Contini (1966), repris par D. A. Winter, *Biomechanics
and Motor Control of Human Movement*, fig. 4.1. Ce sont des moyennes humaines,
pas une morphologie féminine mesurée : **valeurs provisoires**, à remplacer par
les mesures du module bassin (FR3DV2, ordre de construction n° 1).

Aucune cote n'est relevée sur les planches de référence (docs/PUBLIER.md).
"""
from __future__ import annotations

TAILLE = 160.0  # cm

# fraction de H -> repère. Hauteurs au-dessus du sol, largeurs totales.
RAPPORTS = {
    "hauteur_yeux": 0.936,
    "hauteur_menton": 0.870,
    "hauteur_epaule": 0.818,
    "hauteur_coude": 0.630,
    "hauteur_poignet": 0.485,
    "hauteur_hanche": 0.530,   # grand trochanter
    "hauteur_genou": 0.285,
    "hauteur_cheville": 0.039,
    "largeur_epaules": 0.259,
    "largeur_hanches": 0.191,
    "longueur_pied": 0.152,
}

# Hypothèses Friday, NON sourcées, à trancher avec le module bassin.
HYPOTHESES = {
    "ecart_centres_hanches": 0.110,  # distance entre les deux centres de hanche, fraction de H
}

# Ordre vertical attendu, du bas vers le haut : contrôle de cohérence.
CHAINE_VERTICALE = (
    "hauteur_cheville",
    "hauteur_genou",
    "hauteur_poignet",
    "hauteur_hanche",
    "hauteur_coude",
    "hauteur_epaule",
    "hauteur_menton",
    "hauteur_yeux",
)


def cote(nom: str, taille: float = TAILLE) -> float:
    """Valeur en cm d'un repère, pour une taille donnée (un squelette masculin change `taille`)."""
    if nom in RAPPORTS:
        return round(RAPPORTS[nom] * taille, 4)
    if nom in HYPOTHESES:
        return round(HYPOTHESES[nom] * taille, 4)
    raise KeyError(f"repère inconnu : {nom}")


def controler(taille: float = TAILLE) -> list[str]:
    erreurs = []
    hauteurs = [cote(n, taille) for n in CHAINE_VERTICALE]
    for (n1, h1), (n2, h2) in zip(zip(CHAINE_VERTICALE, hauteurs), zip(CHAINE_VERTICALE[1:], hauteurs[1:])):
        if not h1 < h2:
            erreurs.append(f"{n1} ({h1}) devrait être sous {n2} ({h2})")
    if not cote("hauteur_yeux", taille) < taille:
        erreurs.append("les yeux dépassent la taille")
    if not cote("ecart_centres_hanches", taille) < cote("largeur_hanches", taille):
        erreurs.append("les centres de hanche sont plus écartés que les hanches")
    return erreurs
