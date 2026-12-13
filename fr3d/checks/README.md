# fr3d/checks — contrôles automatiques

| fichier | vérifie |
|---|---|
| `maillage.py` | fermé (chaque arête dans deux faces), orienté (sens opposés), non dégénéré, volume > 0 |
| `collisions.py` | interpénétration de deux solides : arêtes × triangles (exact) + inclusion (nombre d'enroulement) |
| `amplitudes.py` | collisions au repos, et butée mesurée de chaque mouvement d'un module |
| `ordre_sommets.py` | aucun indice littéral de sommet/face dans le code (CONVENTIONS §6) |
| `distances.py` | distance minimale entre deux solides (sommet → triangle, deux sens), axe principal, centroïde |
| `coude.py` | les six contrôles du coude à axe incliné (FR3DV2-4) : angle de port, symétrie, un seul DDL, jeu, main devant l'épaule, jeu main–hanche |
| `epaule.py` | épaule B2 : rotule retenue (trois rotations, translations bloquées), butées propres (ou juste avant le corps, mesuré), jeux bille / coque et tige / lumière, distances à fond de course (scène) |
| `poignet.py` | poignet B4 : deux DDL (un par étage du croisillon), jeux, coude B3 intact avec la prono-supination, distances à fond de course (scène) |
| `colonne.py` | colonne A1 et cou A4 : butées mesurées rotule par rotule et sommées, répartition sur plusieurs rotules, cibles et symétrie, butée sur la surface prévue, segment hanche → thorax sur la silhouette, 160 cm tenus (segment qui absorbe), pivots du cou, distances à fond de course (scène) |
| `ossature.py` | étape 8, PR A : main et côté droit montés par chaque scène (`ossature.main`, `ossature.droite`) contre la table `SCENES` ; scènes historiques gelées (empreinte) ; symétrie miroir de B5 mesure par mesure ; ligne de base `5c91e7a` (seuls les écarts déclarés) |
| `empreinte_b5.py` | FR3DV2-31 : chaque scène qui monte B5 enregistre `parametres.B5` (même empreinte que `mesures_b5.json`) ; contrôle de péremption par artefact (scène, champ enregistré → champ du build), échecs attendus nommés et leur ticket de levée |

Contrôle de vue des planches publiées : `fr3d/render/vues.py` (caméra relevée ou reconstruite, vue mesurée, légende).

Tous renvoient une liste d'erreurs (vide = conforme) et ne dépendent pas de l'ordre des sommets.
Limite : la collision porte sur le maillage facetté ; un jeu inférieur à la flèche de corde n'est
pas significatif.
