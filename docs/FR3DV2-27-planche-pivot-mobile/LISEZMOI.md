# FR3DV2-27 § 20.5 — planche pivot fixe / pivot mobile (pour Tony)

Rendu seul : aucune pièce, aucun paramètre, aucune butée de B5 n'est modifié ; aucun build.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/planche_pivot_mobile.py -- \
        --dossier docs/FR3DV2-27-planche-pivot-mobile/brutes --echantillons 32
    python fr3d/blender/legendes_pivot_mobile.py docs/FR3DV2-27-planche-pivot-mobile/brutes \
        docs/FR3DV2-27-planche-pivot-mobile/planche_pivot_fixe_mobile.png

- `planche_pivot_fixe_mobile.png` : deux colonnes, **pivot fixe** (= `306772b`) et **pivot mobile** (translation du
  repère complet de la CMC, hypothèse) ; trois lignes, pouce -> index, annulaire, auriculaire ; deux vues par case, de
  face (vue de la paume) et de trois-quarts (45° autour de u, côté pouce) ; main entière avec poignet B4 et début
  d'avant-bras ; barre de 2 cm sous chaque vue ; base du pouce entourée (même rayon, même trait) sur les douze images.
- Une caméra par direction pour les six images de cette direction (même cadre, 40 px/cm).
- Étiquettes dans la marge grise seulement ; légende : résidus de l'annulaire dans les deux colonnes (× 0,9 / 1,0 /
  1,1) et sensibilité ± 5 mm, lus dans `fr3d/articulations/mesures_pivot_mobile.json`.
- Poses lues dans l'artefact (× 1,0), base du pouce relue : écart à l'artefact ≤ 2·10⁻⁴ cm, sinon vue refusée
  (`brutes/planche_pivot_mobile.json`).
- Paume rigide (bloc unique de B5, couleur sable) ; arche des rayons 4-5 engagée (§ 18.2).
