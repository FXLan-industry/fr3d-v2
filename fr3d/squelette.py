"""Os de l'armature : nom, parent, tête et queue au repos (cm, repère squelette).

Seuls les os des modules déjà implémentés sont déclarés ; chaque nouveau module
ajoute les siens ici. Un os n'est jamais désigné autrement que par son nom.
"""
from __future__ import annotations

from dataclasses import dataclass

from fr3d.articulations import c1_hanche
from fr3d.conventions import COTES, nom_os
from fr3d.measures.proportions import cote as mesure
from fr3d.mesh.maillage import Vec


@dataclass(frozen=True)
class Os:
    nom: str
    parent: str | None
    tete: Vec
    queue: Vec


def os_du_squelette() -> list[Os]:
    h = mesure("hauteur_hanche")
    out = [Os(nom_os("bassin"), None, (0.0, 0.0, h), (0.0, 0.0, h + 10.0))]
    for c in COTES:
        x, y, z = c1_hanche.centre(c)
        out.append(Os(nom_os("femur", c), nom_os("bassin"), (x, y, z), (x, y, mesure("hauteur_genou"))))
    return sorted(out, key=lambda o: o.nom)


def controler() -> list[str]:
    erreurs = []
    tous = os_du_squelette()
    noms = {o.nom for o in tous}
    if len(noms) != len(tous):
        erreurs.append("noms d'os en double")
    for o in tous:
        if o.parent is not None and o.parent not in noms:
            erreurs.append(f"{o.nom} : parent inconnu {o.parent}")
        if o.tete == o.queue:
            erreurs.append(f"{o.nom} : os de longueur nulle")
    return erreurs
