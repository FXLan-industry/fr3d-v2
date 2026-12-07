"""Imprime les tables du document à partir d'un rapport de mesure, et le versionne.

    python -m fr3d.exploration.table out/exploration-dummy13/mesures.json --versionner

`--versionner` recopie le rapport dans fr3d/exploration/mesures_silhouette.json : c'est l'artefact
que cite docs/EXPLORATION-DUMMY13.md, et dont tests/test_exploration_dummy13.py vérifie la table.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from fr3d.exploration import dummy13

ARTEFACT = Path(__file__).resolve().parent / "mesures_silhouette.json"


def main() -> int:
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("rapport", nargs="?", default=str(ARTEFACT))
    ap.add_argument("--versionner", action="store_true")
    a = ap.parse_args()
    r = json.loads(Path(a.rapport).read_text(encoding="utf-8"))
    if a.versionner:
        ARTEFACT.write_text(json.dumps(r, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(dummy13.table_markdown(dummy13.mesures_figurine(r["ossature"]["torse"]), r["mesures_silhouette_cm"]))
    print()
    print(dummy13.table_encombrements(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
