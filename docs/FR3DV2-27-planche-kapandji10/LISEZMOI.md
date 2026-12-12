# FR3DV2-27 § 25.4 — planche Kapandji 10 (pour Tony)

Rendu seul : aucune pièce, aucune butée, aucune longueur de B5 n'est modifiée ; aucun build.

    C:/dev/blender/blender-4.5.9-windows-x64/blender.exe -b --factory-startup --python-exit-code 1 \
        --python fr3d/blender/planche_kapandji10.py -- --dossier docs/FR3DV2-27-planche-kapandji10/brutes \
        --echantillons 32
    python fr3d/blender/legendes_kapandji10.py docs/FR3DV2-27-planche-kapandji10/brutes \
        docs/FR3DV2-27-planche-kapandji10/planche_kapandji10.png

- Deux états, B5 commité (MC1 37,6 / 23,8°) : **la pose la plus proche** du pouce couché en travers de la paume dans
  les butées actuelles (il manque 2,52 cm, P1 / plan palmaire +10,9°) et **la cible des photos** portée sur B5 (pulpe
  sous la base de l'auriculaire, butée de flexion de la CMC relâchée EN MÉMOIRE à 66,5° : pas une pose permise).
- De face (vue de la paume) et de trois-quarts ; main entière, poignet B4, début d'avant-bras ; barre de 2 cm ; cible
  entourée ; étiquettes dans la marge grise.
- Poses lues dans `fr3d/articulations/mesures_kapandji10.json` ; distance relue avant rendu (≤ 1·10⁻³ cm), aucune vue
  refusée. Rapport : `brutes/planche_kapandji10.json` (4 rendus, ~8 s).
