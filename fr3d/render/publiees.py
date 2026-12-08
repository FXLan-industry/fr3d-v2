"""Planches publiées des passes 1 à 9 (et FR3DV2-15) : gelées par empreinte (FR3DV2-4 étape 8, PR C) — Python pur.

Une planche publiée cite son commit (docs/PUBLIER.md § 1, règle 3) : la re-rendre en place la rendrait invérifiable. La
PR C ajoute une passe (10) sans toucher aux passes 1 à 9 ; ce contrôle le prouve, fichier par fichier : chaque PNG
maître et chaque `-web.jpg` des passes gelées a son empreinte sha256 dans `EMPREINTES` (relevée à `origin/main =
f3c5883`, avant la PR C). Un fichier modifié, retiré ou ajouté dans une passe gelée est une erreur.

    python -m fr3d.render.publiees --ecrire   # ne sert qu'à geler une passe : jamais pour absoudre un re-rendu
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

from fr3d.render.cadrage import PASSES_HISTORIQUES

RACINE = Path(__file__).resolve().parents[2]
EMPREINTES = "fr3d/ligne_de_base/planches_publiees.sha256"
SHA_GEL = "f3c5883"


def images(racine: Path) -> list[Path]:
    out = []
    for passe in PASSES_HISTORIQUES:
        d = racine / "content/rendus" / passe
        out += sorted(p for p in d.iterdir() if p.suffix in (".png", ".jpg"))
    return out


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def lire(racine: Path) -> dict:
    out = {}
    for ligne in (racine / EMPREINTES).read_text(encoding="utf-8").splitlines():
        if ligne and not ligne.startswith("#"):
            h, chemin = ligne.split(maxsplit=1)
            out[chemin] = h
    return out


def controler(racine: Path) -> tuple[list[str], list[str]]:
    gele = lire(racine)
    vus = {p.relative_to(racine).as_posix(): sha256(p) for p in images(racine)}
    err = [f"{c} : re-rendu ou modifié (sha256 {h[:12]}… ≠ gelé {gele[c][:12]}…)"
           for c, h in sorted(vus.items()) if c in gele and gele[c] != h]
    err += [f"{c} : retiré d'une passe gelée" for c in sorted(set(gele) - set(vus))]
    err += [f"{c} : ajouté à une passe gelée (une planche nouvelle va dans une nouvelle passe)"
            for c in sorted(set(vus) - set(gele))]
    lignes = [f"{len(vus)} images (PNG maîtres et -web.jpg) de {len(PASSES_HISTORIQUES)} passes gelées, comparées à "
              f"leur empreinte relevée à {SHA_GEL} ({EMPREINTES}) : {len(vus) - len(err)} identiques"]
    return lignes, err


def ecrire(racine: Path = RACINE):
    lignes = [f"# planches publiées des passes gelées, empreintes sha256 relevées à {SHA_GEL} (FR3DV2-4 étape 8, PR C)"]
    lignes += [f"{sha256(p)}  {p.relative_to(racine).as_posix()}" for p in images(racine)]
    (racine / EMPREINTES).write_text("\n".join(lignes) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    if "--ecrire" in sys.argv:
        ecrire()
