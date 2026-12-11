# FR3DV2-27 § 26.6 — planche à trois états (pour Tony)

Rendu seul : aucune pièce, aucune butée, aucune longueur de B5 n'est modifiée ; aucun build.

    C:/dev/blender/blender-4.5.9-windows-x64/blender.exe -b --factory-startup --python-exit-code 1 \
        --python fr3d/blender/planche_kapandji10_suite.py -- --dossier docs/FR3DV2-27-planche-kapandji10-suite/brutes \
        --echantillons 32
    python fr3d/blender/legendes_kapandji10_suite.py docs/FR3DV2-27-planche-kapandji10-suite/brutes \
        docs/FR3DV2-27-planche-kapandji10-suite/planche_kapandji10_suite.png

- **Pose 1 obtenue** (pouce couché, cible corrigée : têtes du majeur et de l'annulaire) et **pose 2 obtenue** (pulpe
  du pouce contre pulpe de l'annulaire, annulaire MCP 90°, IPP / IPD tendues) — B5 commité, butées actuelles ; de face
  et de trois-quarts, main entière, poignet B4, début d'avant-bras ; barre de 2 cm ; cible entourée.
- **Les deux cibles photographiées** en vignettes : des **schémas** tracés depuis les repères mesurés (`PHOTO` de
  `mesure_kapandji10`, `PHOTO_A` de `mesure_kapandji10_suite`). Le dépôt est public : **aucune photo de Tony n'est
  commitée**.
- Marge grise : angle P1 / plan palmaire (B5 et photo), distances résiduelles, volume qui bloque, cône de la pulpe
  (B5 et Tony), gain de l'arche transversale (calcul de cible, en mémoire). Poses lues dans
  `fr3d/articulations/mesures_kapandji10_suite.json` ; distance relue avant rendu (≤ 1·10⁻³ cm).
