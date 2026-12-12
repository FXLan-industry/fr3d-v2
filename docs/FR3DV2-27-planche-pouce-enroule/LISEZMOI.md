# FR3DV2-27 § 24.5 — planche avant / après (pour Tony)

Rendu seul : aucune pièce, aucune butée, aucune longueur de B5 n'est modifiée ; aucun build.

    C:/dev/blender/blender-4.5.9-windows-x64/blender.exe -b --factory-startup --python-exit-code 1 \
        --python fr3d/blender/planche_pouce_enroule.py -- --dossier docs/FR3DV2-27-planche-pouce-enroule/brutes \
        --echantillons 32
    python fr3d/blender/legendes_pouce_enroule.py docs/FR3DV2-27-planche-pouce-enroule/brutes \
        docs/FR3DV2-27-planche-pouce-enroule/planche_pouce_enroule.png

- Deux colonnes : **avant** (dd315a6 : éventail k = 10°, auriculaire replié à sa MCP seule) et **après** (k = 31°
  retenu sur la photo, hypothèse HYP-ÉVENTAIL-2 ; auriculaire **enroulé** MCP 90° / IPP 100° / IPD 70°). MC1 48 / 39°
  dans les deux. **Pouce non rallongé** : ses longueurs (Buchholz 1992) sont déjà plus longues que celles de Tony par
  rapport à l'index (§ 24.1) ; P1 + P2 et le rapport à P2 + P3 de l'index sont écrits dans la marge de chaque ligne.
- Lignes : pouce -> index, annulaire, auriculaire, puis la **pose des photos** (pouce de l'opposition vers
  l'auriculaire, auriculaire sous le pouce) ; de face (vue de la paume) et de trois-quarts ; main entière, poignet B4,
  début d'avant-bras ; barre de 2 cm sous chaque vue ; base du pouce entourée ; étiquettes dans la marge grise.
- Poses lues dans `fr3d/articulations/mesures_pouce_enroule.json` (× 1,0) ; résidu relu avant rendu (≤ 2·10⁻⁴ cm),
  aucune vue refusée. Rapport : `brutes/planche_pouce_enroule.json` (16 rendus, ~36 s).
