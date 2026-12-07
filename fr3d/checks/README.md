# fr3d/checks — contrôles automatiques

| fichier | vérifie |
|---|---|
| `maillage.py` | fermé (chaque arête dans deux faces), orienté (sens opposés), non dégénéré, volume > 0 |
| `collisions.py` | interpénétration de deux solides : arêtes × triangles (exact) + inclusion (nombre d'enroulement) |
| `amplitudes.py` | collisions au repos, et butée mesurée de chaque mouvement d'un module |
| `ordre_sommets.py` | aucun indice littéral de sommet/face dans le code (CONVENTIONS §6) |

Tous renvoient une liste d'erreurs (vide = conforme) et ne dépendent pas de l'ordre des sommets.
Limite : la collision porte sur le maillage facetté ; un jeu inférieur à la flèche de corde n'est
pas significatif.
