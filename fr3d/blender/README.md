# fr3d/blender — les seuls scripts qui importent bpy

- `construire.py` : scène vide, unités cm, deux matériaux (un par couche), armature, une pièce par
  objet attachée à son seul os ; puis contrôle **dans Blender** (noms, matériau unique, parent,
  maillage fermé/orienté via bmesh, empreinte relue = empreinte Python) et écrit
  `out/fr3d.blend` + `out/blender_rapport.json`.
- `rendu.py` : caméra, éclairage doux, Cycles CPU ; rend face / trois-quarts / profil.

Ils ne contiennent aucune géométrie et aucune décision : tout vient de `fr3d/`. On ne les lance pas
à la main : `python build.py`.
