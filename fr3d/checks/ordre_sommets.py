"""Contrôle statique : aucun code ne désigne un sommet, une arête ou une face par son indice.

L'ancien projet sélectionnait des sommets par position dans la liste
(`mesh.vertices[1234]`) : le moindre changement de maillage déplaçait tout.
Ici, un indice littéral sur une collection d'éléments de maillage est refusé.
On désigne un élément par une clé stable : coordonnées arrondies, distance à un
point nommé, appartenance à une pièce nommée (docs/CONVENTIONS.md §6).

Une ligne peut être exemptée en la terminant par `# ordre-sommets: ok <raison>`.
"""
from __future__ import annotations

import re
from pathlib import Path

COLLECTIONS = r"(?:vertices|verts|sommets|edges|aretes|polygons|faces|loops|data\.vertices)"
RE_INDICE = re.compile(rf"\.{COLLECTIONS}\s*\[\s*-?\d+\s*\]")
RE_INDICE_SEUL = re.compile(rf"\b{COLLECTIONS}\s*\[\s*-?\d+\s*\]")
EXEMPTION = "# ordre-sommets: ok"


def analyser_source(texte: str, nom: str = "<source>") -> list[str]:
    out = []
    for n, ligne in enumerate(texte.splitlines(), 1):
        code = ligne.split("#", 1)[0]
        if EXEMPTION in ligne:
            continue
        if RE_INDICE.search(code) or RE_INDICE_SEUL.search(code):
            out.append(f"{nom}:{n}: indice littéral de sommet/face : {ligne.strip()}")
    return out


def analyser_depot(racine: Path) -> list[str]:
    out = []
    for f in sorted(racine.rglob("*.py")):
        rel = f.relative_to(racine).as_posix()
        if rel.startswith((".venv/", "out/", "_scratch/")) or rel == "fr3d/checks/ordre_sommets.py":
            continue
        out.extend(analyser_source(f.read_text(encoding="utf-8"), rel))
    return out
