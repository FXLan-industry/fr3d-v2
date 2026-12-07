# fr3d/blender — les seuls scripts qui importent bpy

- `construire.py` : scène vide, unités cm, deux matériaux (un par couche), armature, une pièce par
  objet attachée à son seul os ; puis contrôle **dans Blender** (noms, matériau unique, parent,
  maillage fermé/orienté via bmesh, empreinte relue = empreinte Python) et écrit
  `out/fr3d.blend` + `out/blender_rapport.json`.
- `scene_epaule_poignet.py` / `rendu_epaule_poignet.py` : épaule B2 et poignet B4 montés sur l'ossature de
  Dummy 13 (FR3DV2-4 étape 3), mesures os contre os à chaque butée, planches (lancés à la main, voir
  docs/FR3DV2-4-epaule-poignet.md §3).
- `scene_colonne_cou.py` / `rendu_colonne_cou.py` : colonne A1 et cou A4 sur l'ossature de Dummy 13 (FR3DV2-4
  étape 4) : les deux mesures de la silhouette (profondeur de hanche, base du thorax), distances à chaque fond de
  course, planches (lancés à la main, voir docs/FR3DV2-4-colonne-cou.md).
- `rendu.py` : caméra, éclairage doux, Cycles CPU ; rend face / trois-quarts / profil.

Ils ne contiennent aucune géométrie et aucune décision : tout vient de `fr3d/`. On ne les lance pas
à la main : `python build.py`.
