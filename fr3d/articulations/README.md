# fr3d/articulations — un fichier par module d'articulation

- `registre.py` : les 16 modules de docs/FR3DV2-4-articulations.md et l'ordre de construction
  (la marche d'abord). Un test vérifie que le registre et le document disent la même chose.
- `base.py` : le contrat d'un module — `FICHE`, `MOUVEMENTS`, `pieces(cote)`, `centre(cote)`,
  `controles_propres(cote)`.
- `c1_hanche.py` : **provisoire** (mécanisme complet, mesuré) — rotule à coque ajourée (le mécanisme de B2 réglé
  pour une hanche : bille fixe sur le bassin, coque percée de lumières sur le fémur), axe polaire = axe mécanique ;
  fiche docs/modules/C1-hanche.md.
- `c2_genou.py` : **provisoire** (mécanisme complet, mesuré) — charnière (un DDL), axe 2,5 mm derrière la ligne
  hanche–cheville, vis de serrage ; fiche docs/modules/C2-genou.md.
- `c3_cheville.py` : **provisoire** (mécanisme complet, mesuré) — deux charnières en série, talo-crurale puis
  sous-talienne oblique (42° / 23°) ; fiche docs/modules/C3-cheville.md.
- `c4_orteils.py` : **provisoire** (mécanisme complet, mesuré) — charnière métatarso-phalangienne sur l'axe
  transverse des 1re et 2e têtes, extension 60° (butée 61°), butée de flexion explicite à 0° ; fiche
  docs/modules/C4-orteils.md. `mesures_c4.json` est l'artefact de sa scène Blender (`fr3d/blender/scene_orteils.py`) :
  butées, plan du sol, deux poses d'acceptation, `degagement`, `axe` et `sol` pour FR3DV2-24.
- `b5_main.py` : **provisoire** (main MÉCANIQUE, mesurée ; la forme fine viendra avec FR3DV2-16) — paume, métacarpiens
  et phalanges en primitives, une pièce et un os par phalange, charnières à butées dédiées (MCP 90°, IPP 100°, IPD 70°,
  +1° au plus, extension à 0°), un DDL par doigt (IPD = 0,70 IPP, MCP = 0,90 IPP), deux pour le pouce (opposition,
  flexion) ; remplace la main de Dummy 13 ; fiche docs/modules/B5-main.md. `mesures_b5.json` est l'artefact de sa
  scène Blender (`fr3d/blender/scene_mains.py`) : butées, poing, pince, jeux avant / après, `degagement`, `exclusions`.
- `jambe.py` : les repères communs à C1, C2, C3 (centres, recul du genou, coupes des membrures de Dummy 13) — pas un
  module, sans FICHE. `mesures_c1_c3.json` est l'artefact de leur scène Blender (`fr3d/blender/scene_jambes.py`) :
  distances à chaque butée, poses fonctionnelles, section `degagement` pour FR3DV2-24.
- `b3_coude.py` : **provisoire** (mécanisme complet, mesuré) — charnière unique à axe incliné, 15° d'angle
  de port ; fiche docs/modules/B3-coude.md. `mesures_b3_coude.json` est l'artefact de sa scène Blender
  (`fr3d/blender/scene_coude.py`) : jeu main–hanche et flexion maximale sur l'ossature entière.
- `b2_epaule.py` : **provisoire** (mécanisme complet, mesuré) — rotule à cuvette ajourée (trois DDL, bille fixe
  sur la clavicule, coque percée de lumières sur l'humérus) ; fiche docs/modules/B2-epaule.md.
- `b4_poignet.py` : **provisoire** (mécanisme complet, mesuré) — croisillon (deux DDL) et manchon de
  prono-supination dans l'avant-bras ; fiche docs/modules/B4-poignet.md. `mesures_b2_b4.json` est l'artefact de
  leur scène Blender (`fr3d/blender/scene_epaule_poignet.py`) : distances à chaque butée sur l'ossature entière.
- `a1_lombaire.py` : **provisoire** (mécanisme complet, mesuré) — la colonne : quatre rotules à butées empilées
  entre le bassin et la base du thorax (mesurée sur la silhouette), le mouvement réparti à parts égales (porte
  aussi la torsion A3) ; fiche docs/modules/A1-lombaire.md.
- `a4_cou.py` : **provisoire** (mécanisme complet, mesuré) — deux rotules à butées aux pivots du cou de Dummy 13
  (pivot de tête inchangé) ; fiche docs/modules/A4-cou.md.
- `rotule_butees.py` : la liaison commune à A1 et A4 (bille retenue dans une coque, quatre doigts sur un plateau,
  un ergot entre deux plots) — pas un module, sans FICHE. `mesures_a1_a4.json` est l'artefact de leur scène
  Blender (`fr3d/blender/scene_colonne_cou.py`) : mesures de la silhouette, distances à chaque fond de course.

- `degagements.json` : la table des dégagements pour FR3DV2-24 (module / côté / mouvement / paire), construite depuis
  les sections `degagement` des artefacts (`python -m fr3d.checks.degagement --ecrire`) ; c'est la donnée.
  `degagements_vue.md` en est la **vue** triée du plus serré au plus large, régénérée par la même commande et
  contrôlée par le build : on ne l'édite pas, on ne la cite pas comme source (docs/FR3DV2-4-etape8-pr-c.md § 1).
- `planches_passe10.json` : artefact de la passe 10 (`fr3d/blender/planche_ossature.py`) — ossature montée, valeurs
  lues pour la planche du coude, caméras et leur cadre calculé sur l'ossature.
- `enveloppes.json` : artefact de FR3DV2-24, phase 1 (`fr3d/blender/enveloppes.py`) — gabarit d'enveloppe maximale
  de chaque segment de coque (nœuds en plages, repère de l'os au repos), carte des épaisseurs disponibles, DDL et
  butées relues, échantillonnage par paire, convergence, marges, poses témoins, recoupement avec `degagements.json`.
  `epaisseurs_vue.md` en est la **vue** (`python -m fr3d.checks.enveloppes --vue`), contrôlée par le build
  (docs/FR3DV2-24-enveloppes.md).

Ajouter un module = créer `<code>_<slug>.py` selon `base.py`, déclarer ses os dans
`fr3d/squelette.py`, écrire sa fiche `docs/modules/<code>-<slug>.md`. Le build le prend
automatiquement (`registre.implementes()`).
