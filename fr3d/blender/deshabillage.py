"""Déshabillage de Dummy 13 : importer les fichiers, retirer les coques, ne garder que l'ossature.

Fonction réutilisable, appelée par fr3d/blender/exploration_dummy13.py :

    objets = importer_stl(dossier_refs, cles)      # chaque objet porte sa clé de catalogue
    ossature, retirees = deshabiller(objets)       # coques supprimées de bpy.data, pas cachées

Le classement se fait par la clé exacte du fichier source (propriété `fr3d_source`), contre le
catalogue de fr3d/exploration/dummy13.py. Un objet sans clé, ou dont la clé n'est ni coque ni
ossature au catalogue, fait échouer l'appel (ObjetInclassable) : aucun nom approché, aucun
objet passé sous silence.
"""
from __future__ import annotations

from pathlib import Path

import bpy
from mathutils import Matrix

from fr3d.exploration.dummy13 import COQUE, OSSATURE, ObjetInclassable, chemin_source, classer, trier

PROPRIETE_SOURCE = "fr3d_source"
MM_VERS_CM = 0.1  # les STL de la figurine sont en mm ; le projet est en cm (CONVENTIONS §1)


def importer_stl(dossier_refs: Path, cles: list[str]) -> list:
    """Importe chaque STL du catalogue, en cm, et marque l'objet de sa clé source."""
    objets = []
    for cle in sorted(cles):
        chemin = Path(dossier_refs) / chemin_source(cle)
        if not chemin.is_file():
            raise FileNotFoundError(f"{cle} : fichier introuvable {chemin}")
        avant = set(bpy.data.objects)
        bpy.ops.wm.stl_import(filepath=str(chemin))
        nouveaux = sorted(set(bpy.data.objects) - avant, key=lambda o: o.name)
        if len(nouveaux) != 1:
            raise RuntimeError(f"{cle} : {len(nouveaux)} objets importés, 1 attendu")
        o = nouveaux.pop()
        o.data.transform(Matrix.Scale(MM_VERS_CM, 4))
        o.data.update()
        o[PROPRIETE_SOURCE] = cle
        objets.append(o)
    return objets


def deshabiller(objets) -> tuple[list, list[str]]:
    """Supprime les coques, garde l'ossature. Échoue bruyamment sur tout objet inclassable.

    Renvoie (objets d'ossature gardés, noms des coques supprimées).
    """
    sans_cle = sorted(o.name for o in objets if PROPRIETE_SOURCE not in o.keys())
    if sans_cle:
        raise ObjetInclassable(f"objets sans clé source {PROPRIETE_SOURCE!r} : {sans_cle}")
    trier(sorted({o[PROPRIETE_SOURCE] for o in objets}))  # lève sur la première clé inconnue
    garde, retirees = [], []
    for o in sorted(objets, key=lambda o: o.name):
        if classer(o[PROPRIETE_SOURCE]) == COQUE:
            retirees.append(o.name)
            bpy.data.objects.remove(o, do_unlink=True)
        else:
            garde.append(o)
    restantes = [o.name for o in bpy.data.objects
                 if PROPRIETE_SOURCE in o.keys() and classer(o[PROPRIETE_SOURCE]) != OSSATURE]
    if restantes:
        raise RuntimeError(f"coques encore présentes après déshabillage : {restantes}")
    return garde, retirees
