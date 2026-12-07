"""Registre des modules d'articulation et ordre de construction.

Recopie structurée de docs/FR3DV2-4-articulations.md (§2 et §3). Le document
reste la référence ; un test vérifie que les deux disent la même chose.
"""
from __future__ import annotations

import importlib
from dataclasses import dataclass


@dataclass(frozen=True)
class Entree:
    code: str
    slug: str
    titre: str
    famille: str  # axiale, scapulaire, pelvienne, interface

    @property
    def module(self) -> str:
        return f"fr3d.articulations.{self.code.lower()}_{self.slug}"


MODULES = (
    Entree("A1", "lombaire", "Rachis lombaire", "axiale"),
    Entree("A2", "thoracique", "Rachis thoracique", "axiale"),
    Entree("A3", "torsion", "Torsion du tronc", "axiale"),
    Entree("A4", "cou", "Cou", "axiale"),
    Entree("A5", "base_tete", "Base de tête", "axiale"),
    Entree("B1", "clavicule", "Clavicule / omoplate", "scapulaire"),
    Entree("B2", "epaule", "Épaule", "scapulaire"),
    Entree("B3", "coude", "Coude", "scapulaire"),
    Entree("B4", "poignet", "Poignet", "scapulaire"),
    Entree("B5", "main", "Main", "scapulaire"),
    Entree("C1", "hanche", "Hanche", "pelvienne"),
    Entree("C2", "genou", "Genou", "pelvienne"),
    Entree("C3", "cheville", "Cheville", "pelvienne"),
    Entree("C4", "orteils", "Orteils", "pelvienne"),
    Entree("D1", "bassin", "Bassin", "interface"),
    Entree("D2", "cage", "Cage thoracique", "interface"),
)

# La marche d'abord (FR3DV2-4 §3) : C4 (orteils) avant B5 (mains) — la marche a besoin des orteils (étape 6).
ORDRE_CONSTRUCTION = (
    "D1", "C1", "C2", "C3", "A1", "A2", "A3", "D2",
    "B2", "B1", "B3", "B4", "A4", "A5", "C4", "B5",
)


def par_code(code: str) -> Entree:
    for e in MODULES:
        if e.code == code:
            return e
    raise KeyError(code)


def toutes_les_pieces() -> list:
    """Toutes les pièces de tous les modules implémentés, triées par nom (jamais par ordre de création)."""
    from fr3d.conventions import COTES

    pieces = []
    for mod in implementes():
        for c in (COTES if mod.FICHE.bilateral else (None,)):
            pieces.extend(mod.pieces(c))
    noms = [p.nom for p in pieces]
    if len(set(noms)) != len(noms):
        raise ValueError("deux pièces portent le même nom")
    return sorted(pieces, key=lambda p: p.nom)


def implementes() -> list:
    """Les modules dont le fichier existe, dans l'ordre de construction."""
    out = []
    for code in ORDRE_CONSTRUCTION:
        try:
            out.append(importlib.import_module(par_code(code).module))
        except ModuleNotFoundError as e:
            if e.name != par_code(code).module:
                raise  # une vraie erreur d'import dans un module existant
    return out
