# fr3d/articulations — un fichier par module d'articulation

- `registre.py` : les 16 modules de docs/FR3DV2-4-articulations.md et l'ordre de construction
  (la marche d'abord). Un test vérifie que le registre et le document disent la même chose.
- `base.py` : le contrat d'un module — `FICHE`, `MOUVEMENTS`, `pieces(cote)`, `centre(cote)`,
  `controles_propres(cote)`.
- `c1_hanche.py` : **provisoire**, exemple qui fait tourner la chaîne ; voir docs/MODULE.md.
- `b3_coude.py` : **provisoire** (mécanisme complet, mesuré) — charnière unique à axe incliné, 15° d'angle
  de port ; fiche docs/modules/B3-coude.md. `mesures_b3_coude.json` est l'artefact de sa scène Blender
  (`fr3d/blender/scene_coude.py`) : jeu main–hanche et flexion maximale sur l'ossature entière.

Ajouter un module = créer `<code>_<slug>.py` selon `base.py`, déclarer ses os dans
`fr3d/squelette.py`, écrire sa fiche `docs/modules/<code>-<slug>.md`. Le build le prend
automatiquement (`registre.implementes()`).
