# FR3DV2-27 § 18.4 — planche des trois oppositions, arche par flexion des CMC 4 et 5 (pour Tony)

Rendu seul : aucune pièce, aucun paramètre, aucune butée de B5 n'est modifié par le rendu ; aucun build.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/planche_arche_flexion.py -- \
        --dossier docs/FR3DV2-27-planche-arche-flexion/brutes --echantillons 64
    python fr3d/blender/legendes_arche_flexion.py docs/FR3DV2-27-planche-arche-flexion/brutes \
        docs/FR3DV2-27-planche-arche-flexion/planche_trois_oppositions_arche_flexion.png

- `planche_trois_oppositions_arche_flexion.png` : pouce -> index, annulaire, auriculaire ; en haut vue de la paume avec
  poignet B4 et début d'avant-bras, en bas vue en bout de doigts (paume vers le haut : c'est là que le creux se voit) ;
  barre de 2 cm sous chaque vue ; étiquettes dans la marge grise, aucune sur la main.
- Même caméra et même échelle que la planche `1b35436` et que celle du § 17.3 (83,11 px/cm), une caméra par direction.
- H2 = 0° (HYPOTHÈSE) ; **arche engagée = flexion des CMC 4 et 5** (`fr3d.checks.arche_flexion`) : CMC 4 2,65°, CMC 5
  9,67°, rotation conjointe du 5ᵉ vers le pouce 22,30° (Buffi 2013 Table 1 − marge de 5°).
- Paume en trois zones : centrale fixe (sable), cubitale — une bande par rayon 4 et 5, qui suit son métacarpien
  (lilas clair), éminence thénar sur le 1ᵉʳ métacarpien (pêche).
- Poses lues dans `fr3d/articulations/mesures_arche_flexion.json` (`oppositions/engagee`, × 1,0), résidus relus
  (`brutes/planche_arche_flexion.json`) ; l'index exact est relu à 1,0·10⁻⁴ cm (angles de l'artefact arrondis au
  1e-3°), accepté sous le seuil « exacte » du solveur (1e-3 cm).
- Légende : écarts pouce / doigt visé à −30° / +30° de vrillage du trapèze, arche engagée (`sensibilite_h2_engagee_x1.0`
  du même artefact). **Écart à l'annulaire : 2,06 cm** à H2 = 0° (2,57 / 2,11 cm à −30 / +30°).
- Vue en bout de doigts : le creux se voit au 5ᵉ rayon (bande inclinée vers la paume, 9,67° + 22,30°) ; il est à peine
  visible au 4ᵉ (2,65° de flexion, l'amplitude sourcée moins la marge).
