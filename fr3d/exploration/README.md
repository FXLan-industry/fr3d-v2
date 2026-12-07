# fr3d/exploration — études de références (Python pur)

Aucune géométrie du personnage ici : des repères relevés sur des références, et les outils qui les
comparent. Rien n'est appelé par `build.py` en dehors des tests.

| fichier | rôle |
|---|---|
| `dummy13.py` | FR3DV2-15 : catalogue ossature / coques de Dummy 13 et Lady 13, repères relevés sur les STL, chaîne de la figurine debout, placements et liaisons, grille d'analyse et tables |
| `silhouette.py` | mesure de la silhouette de référence sur ses sommets (tranches horizontales, aucune désignation par indice) |
| `table.py` | `python -m fr3d.exploration.table <mesures.json> [--versionner]` : imprime les tables de docs/EXPLORATION-DUMMY13.md |
| `mesures_silhouette.json` | l'artefact de mesure cité par le document (produit par `fr3d/blender/exploration_dummy13.py`) |

Côté Blender : `fr3d/blender/deshabillage.py`, `fr3d/blender/exploration_dummy13.py`,
`fr3d/blender/rendu_exploration.py`. Méthode et commandes : docs/EXPLORATION-DUMMY13.md §5.
