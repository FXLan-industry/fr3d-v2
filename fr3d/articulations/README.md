# fr3d/articulations — un fichier par module d'articulation

- `registre.py` : les 16 modules de docs/FR3DV2-4-articulations.md et l'ordre de construction
  (la marche d'abord). Un test vérifie que le registre et le document disent la même chose.
- `base.py` : le contrat d'un module — `FICHE`, `MOUVEMENTS`, `pieces(cote)`, `centre(cote)`,
  `controles_propres(cote)`.
- `c1_hanche.py` : **provisoire**, exemple qui fait tourner la chaîne ; voir docs/MODULE.md.
- `b3_coude.py` : **provisoire** (mécanisme complet, mesuré) — charnière unique à axe incliné, 15° d'angle
  de port ; fiche docs/modules/B3-coude.md. `mesures_b3_coude.json` est l'artefact de sa scène Blender
  (`fr3d/blender/scene_coude.py`) : jeu main–hanche et flexion maximale sur l'ossature entière.
- `b2_epaule.py` : **provisoire** (mécanisme complet, mesuré) — rotule à cuvette ajourée (trois DDL, bille fixe
  sur la clavicule, coque percée de lumières sur l'humérus) ; fiche docs/modules/B2-epaule.md.
- `b4_poignet.py` : **provisoire** (mécanisme complet, mesuré) — croisillon (deux DDL) et manchon de
  prono-supination dans l'avant-bras ; fiche docs/modules/B4-poignet.md. `mesures_b2_b4.json` est l'artefact de
  leur scène Blender (`fr3d/blender/scene_epaule_poignet.py`) : distances à chaque butée sur l'ossature entière.

Ajouter un module = créer `<code>_<slug>.py` selon `base.py`, déclarer ses os dans
`fr3d/squelette.py`, écrire sa fiche `docs/modules/<code>-<slug>.md`. Le build le prend
automatiquement (`registre.implementes()`).
