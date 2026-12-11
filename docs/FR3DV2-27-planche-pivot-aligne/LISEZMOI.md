# FR3DV2-27 § 22.6 — planche à trois colonnes : pivot fixe, pivot à 1 cm, pivot aligné sur l'index (pour Tony)

Rendu seul : aucune pièce, aucun paramètre, aucune butée de B5 n'est modifié ; aucun build.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/planche_pivot_mobile.py -- \
        --dossier docs/FR3DV2-27-planche-pivot-aligne/brutes --echantillons 32 \
        --configs pivot_fixe,pivot_1cm,pivot_mobile --rapport planche_pivot_aligne.json
    python fr3d/blender/legendes_pivot_aligne.py docs/FR3DV2-27-planche-pivot-aligne/brutes \
        docs/FR3DV2-27-planche-pivot-aligne/planche_pivot_aligne.png

- `planche_pivot_aligne.png` : trois colonnes, **pivot fixe** (= `306772b`), **pivot à 1 cm** (§ 20) et **pivot aligné
  sur l'index** (§ 22 : amplitude = distance de C à l'axe du 2ᵉ métacarpien, hypothèse (consigne Tony, alignement
  index)) ; trois lignes, pouce -> index, annulaire, auriculaire ; deux vues par case, de face (vue de la paume) et de
  trois-quarts (45° autour de u, côté pouce) ; main entière avec poignet B4 et début d'avant-bras ; barre de 2 cm sous
  chaque vue ; base du pouce entourée (même rayon, même trait) sur les dix-huit images.
- **Axe du 2ᵉ métacarpien en trait fin sur les vues de face** : la droite de `pivot_mobile.axe_mc2` (barre `index_mc`
  de B5 prolongée), projetée par la caméra du rendu (`axe_mc2_px` dans `brutes/planche_pivot_aligne.json`).
- Une caméra par direction pour les neuf images de cette direction (même cadre, 40 px/cm).
- Étiquettes dans la marge grise seulement ; légende : amplitude retenue (× 0,9 / 1,0 / 1,1) et sensibilité ± 5 mm,
  résidus de l'annulaire et de l'auriculaire dans les trois colonnes, distance de C à l'axe, recouvrement de
  l'auriculaire replié en cm ; tout est lu dans `fr3d/articulations/mesures_pivot_mobile.json`.
- Poses lues dans l'artefact (× 1,0), base du pouce relue : écart à l'artefact ≤ 2·10⁻⁴ cm, sinon vue refusée.
- Paume rigide (bloc unique de B5, couleur sable) ; arche des rayons 4-5 engagée (§ 18.2).
