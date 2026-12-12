# FR3DV2-27 § 23.5 — planche à deux modèles : actuel / avec éventail (pour Tony)

Rendu seul : aucune pièce, aucun paramètre, aucune butée de B5 n'est modifié ; aucun build.

    C:/dev/blender/blender-4.5.9-windows-x64/blender.exe -b --factory-startup --python-exit-code 1 \
        --python fr3d/blender/planche_eventail.py -- --dossier docs/FR3DV2-27-planche-eventail/brutes \
        --echantillons 32 --k 10
    python fr3d/blender/legendes_eventail.py docs/FR3DV2-27-planche-eventail/brutes \
        docs/FR3DV2-27-planche-eventail/planche_eventail.png

- `planche_eventail.png` : deux colonnes, **modèle actuel** (éventail 0, MC1 au repos 37,6 / 23,8°) et **modèle avec
  éventail** (k = 10° retenu, MC1 48 / 39°) ; cinq lignes : pouce -> index, annulaire, auriculaire, puis la **pose des
  photos** (pouce de l'opposition vers l'auriculaire, auriculaire replié à sa MCP, IPP et IPD droites) à MCP 90° (la
  référence du § 22.4) et à MCP 60° (le seul angle où le recouvrement est > 0) ; deux vues par case, de face (vue de la
  paume) et de trois-quarts (45° autour de u, côté pouce) ; main entière avec poignet B4 et début d'avant-bras ; barre
  de 2 cm sous chaque vue ; base du pouce entourée (même cercle) sur les vingt images.
- Une caméra par direction (même cadre, 40 px/cm) pour toutes les images.
- Étiquettes dans la marge grise seulement ; légende : k retenu et sa raison, l'écart MC1 appliqué (+10,4° / +15,2°),
  les sujets exclus, les écarts pouce / doigt, le recouvrement de l'auriculaire (cm) dans les deux colonnes, la
  sensibilité k (34,4° / 44,7°) et MC1 (± 7° / ± 9°) ; tout est lu dans `fr3d/articulations/mesures_eventail.json`.
- Poses lues dans l'artefact (× 1,0) ; le résidu est relu par le solveur avant le rendu (écart ≤ 2·10⁻⁴ cm, sinon
  vue refusée ; aucune refusée). Rapport de rendu : `brutes/planche_eventail.json`.
- Paume rigide (bloc unique de B5, couleur sable, NON découpée) ; arche des rayons 4-5 engagée ; pivot mobile inchangé.
