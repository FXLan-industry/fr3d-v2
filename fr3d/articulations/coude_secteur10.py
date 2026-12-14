"""FR3DV2-39 — secteur 10 du coude gauche (PR #53) : la couche Δr, comprimée localement sous la coque de bras.L.

Décision de Pepper (14/12/2026). L'interpénétration nulle est un seuil dur. Δr est une COUCHE SOUPLE INTERNE, invisible
sous la coque : là où la coque de bras.L descend sur la pile des lames (bouche de la poche, λ 0,90, près de l'extension
et en flexion profonde), elle se comprime ; partout ailleurs elle garde son épaisseur nominale. C'est une propriété de la
couche, comme la peau qui se comprime : pas un écart.

Ce module lit l'artefact `coude_secteur10.json` (produit par docs/FR3DV2-39-s10-v1-joue-brutes/applique_s10.py) :
- par rayon φ de la section de la bouche (repère de l'avant-bras, 41 rayons de 22,5°/40) et par flexion (−1° → 145°,
  pas 1°) : la hauteur de pile qui reste dans le corps de référence à toute profondeur de la poche, et l'épaisseur de
  Δr qui en découle (`dr_local`), la pile carbone restant entière ;
- l'état appliqué re-mesuré (aucun point hors du corps, aucun voxel de peau de bras.L traversé).

Conventions de cotes : celles de la mesure, au pas de grille 0,05 cm (pile carbone 0,45, pile + Δr 0,85, Δr nominale
0,40 ; cotes exactes 0,44 / 0,81 / 0,37).
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
ARTEFACT = RACINE / "fr3d/articulations/coude_secteur10.json"


@lru_cache(maxsize=1)
def artefact() -> dict:
    return json.loads(ARTEFACT.read_text(encoding="utf-8"))


def _voisins(valeurs: list[float], x: float) -> list[int]:
    """Indices des valeurs qui encadrent x (une seule si x tombe dessus) ; hors plage : l'extrémité."""
    if x <= valeurs[0]:
        return [0]
    if x >= valeurs[-1]:
        return [len(valeurs) - 1]
    for i in range(len(valeurs) - 1):
        if valeurs[i] <= x <= valeurs[i + 1]:
            return [i] if x == valeurs[i] else ([i + 1] if x == valeurs[i + 1] else [i, i + 1])
    raise AssertionError


def dr_local(phi_deg: float, flexion_deg: float) -> float:
    """Épaisseur de Δr (cm, pas de grille) au rayon φ de la bouche et à la flexion donnée. Entre deux rayons ou deux
    flexions mesurés : la plus petite des valeurs qui encadrent (jamais d'interpolation qui inventerait de la place).
    Hors de la section de la bouche : Δr nominale."""
    a = artefact()
    phis = [r["phi"] for r in a["rayons"]]
    nominal = a["pile"]["dr_nominal_cm"]
    if phi_deg < phis[0] - 1e-9 or phi_deg > phis[-1] + 1e-9:
        return nominal
    fl = a["flexions_deg"]
    return min(a["rayons"][i]["dr_local_par_flexion_cm"][j]
               for i in _voisins(phis, phi_deg) for j in _voisins(fl, flexion_deg))


def zone_comprimee() -> dict:
    return artefact()["zone_comprimee"]


def etat_applique() -> dict:
    return artefact()["etat_applique"]
