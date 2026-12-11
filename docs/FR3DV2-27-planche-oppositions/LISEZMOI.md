# FR3DV2-27 § 17.3 — planche des trois oppositions (pour Tony)

Rendu seul : aucune pièce, aucun paramètre, aucune butée de B5 n'est modifié ; aucun build.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/planche_oppositions_arche.py -- \
        --dossier docs/FR3DV2-27-planche-oppositions/brutes --echantillons 64
    python fr3d/blender/legendes_oppositions_arche.py docs/FR3DV2-27-planche-oppositions/brutes \
        docs/FR3DV2-27-planche-oppositions/planche_trois_oppositions.png

- `planche_trois_oppositions.png` : pouce -> index, annulaire, auriculaire ; en haut vue de la paume avec poignet B4 et
  début d'avant-bras, en bas vue en bout de doigts ; barre de 2 cm sous chaque vue ; étiquettes dans la marge grise.
- Caméra et échelle de la planche `1b35436` (vue de la paume, 83,11 px/cm), une caméra par direction pour les trois.
- H2 = 0° (HYPOTHÈSE) ; arche des rayons 4 et 5 engagée : β = 90°, 3,44° / 22,30° (Buffi 2013, marge de 5° comprise).
- Poses lues dans `fr3d/articulations/mesures_axes_publies.json` (+0, × 1,0), résidus relus (écart ≤ 3,3·10⁻⁵ cm,
  `brutes/planche_oppositions_arche.json`).
- Légende : les six écarts à −30° / +30° de vrillage, lus dans le même artefact.
- **Ne suivent pas leur os** (montré, pas modifié) : la paume (bloc rigide unique de B5, couleur sable) ; l'éminence
  thénar (absente de B5).
