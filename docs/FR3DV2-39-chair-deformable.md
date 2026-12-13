# FR3DV2-39 — chair déformable autour des articulations : audit de la chair rigide, puis note de méthode

Base `main = 35b98ed`. **Lecture de code et d'artefacts seulement** : aucun Blender, aucun balayage, aucune pose, aucun
artefact de mesure modifié. Ce document attend la validation de Pepper ; rien n'est implémenté.

## Partie 1 — audit : les zones publiées utilisent-elles la même chair rigide que le coude ?

### Rappel : ce qu'est la chair rigide mesurée au coude

`fr3d/checks/chair_coude.py` (l. 8-10, § 9.5 de `FR3DV2-24-sous-couche.md`) : la chair d'un segment = les points de la
silhouette dont l'os le plus proche, **parmi tous les sites**, est un site du segment ; la chair est **rigide avec son
os**. La frontière entre deux chairs est la surface équidistante des deux os, figée dans chaque os. Au coude
(`chair_coude.json`, référence `flexion_reference_deg` = 17°), elle tient `e_min` = 0,21 cm entre **13,8–14,5°** et
**20,1–21,4°** ; 2,38–2,97 cm de croisement à 145°.

### Trois usages de la règle « l'os le plus proche » dans le dépôt — un seul est la chair rigide

| usage | code | ce que c'est | atteint par le défaut ? |
|---|---|---|---|
| **enveloppes** (phase 1), toutes zones | `fr3d/blender/enveloppes.py` l. 445, 607, 663 (`s >= seuil`) ; § 1.2 de `FR3DV2-24-enveloppes.md` | un nœud est dans `E_A` si `d_B(T_AB(q) x) − d_A(x) ≥ 2 m` à **toute** pose échantillonnée : l'attribution est **balayée**, pas figée | **non** : un point de `E_A` est plus proche de A que de B, avec 0,35 cm de marge, à chaque pose, donc jamais dans la chair de B. Le croisement du coude vit **hors** des enveloppes, dans leur complément |
| **zones de la sous-couche** (lecture attribuée) | `fr3d/checks/zones_sous_couche.py` l. 408-414 : `peau = candidat & corps < h` ; `dans &= repos >= 0` avec `repos = d_B(T x) − d_A` **à `q_ref`** | une **variante** de la chair rigide : plus proche de A ou de B (**deux** sites seulement, pas tous ; § 9.1 bis incertain 2), figée à la pose de référence, **peau seule** (profondeur < h) | **oui, pour le partage côté A / côté B** ; l'étendue de la zone (union des deux côtés, minimum sur les poses) reste juste |
| **chair du coude** (§ 9.5) | `fr3d/checks/chair_coude.py` | la chair rigide **complète** (tous les sites, peau + faces intérieures, volume) | c'est la mesure du défaut |

Le test M4 des passes de sous-couche (`fr3d/blender/sous_couche.py` l. 445-452 : sommet ramené par la pose de son **os
dominant**, lu dans le corps de référence) suppose aussi la chair rigide de l'os dominant. Il n'a tourné qu'au coude.

### Par zone

Pose de référence : `enveloppes.json`, `pose_reference.q` (un DDL absent vaut 0). Plages : `enveloppes.json`, `ddl.<id>.lo/hi`.

| zone | chair : code, principe | référence `q_ref` | plage balayée (côté gauche) | publié sur la zone |
|---|---|---|---|---|
| **genou** (C2) | zones : `zones_sous_couche.py` l. 411-414 (plus proche de cuisse.L ou tibia.L à `q_ref`, peau) | **C2 flexion 1,5°** | flexion **−0,5 → 141°** (1 DDL) | `zones_sous_couche.json` `zones.genou` (côtés cuisse 804 ; tibia 896 nœuds, `largeur_min_par_niveau` 0,562 cm s3) ; `temoins_dans_zones.json` `poses_par_zone.genou` (4 poses, jeu 1,1068 cm) ; gabarits `segments.cuisse.L` / `tibia.L` |
| **aine** (C1) | idem, bassin / cuisse.L | **C1 flexion 0,575°, abduction 2,0°, rotation 0** | flexion **−20,6 → 121,4°**, abduction **−9 → 45,9°**, rotation **−45,9 → 35,9°** (3 DDL) | `zones.aine` (bassin 3 815 ; cuisse 2 278) ; `temoins_dans_zones.json` (6 poses ; `majeur_bout` **estimé dedans**, `temoins_a_mesurer`) ; gabarits `bassin`, `cuisse.L` |
| **aisselle** (B2) | idem, thorax / bras.L | **B2 flexion −2,2°, abduction 18,1°, rotation 0** | flexion **−52,0 → 182,0°**, abduction **0 → 182,0°**, rotation **−62,0 → 92,0°** (3 DDL) | `zones.aisselle` (bras 2 811 ; thorax 5 203) ; `temoins_dans_zones.json` (8 poses, jeux 0,4228 / 0,4236 cm) ; gabarits `thorax`, `bras.L` |
| **poignet** (B4) | **aucune chair, aucune zone** : seul le gabarit d'enveloppe (paires avant_bras, radius, carpe, main, doigts ; `FR3DV2-24-sous-couche.md` § 1.1, « hors de cette passe ») | **B4 = 0, 0, 0** (absent de `q_ref`) | pronation **±81,9°**, flexion **−72 → 81,9°**, inclinaison **−32,1 → 22,1°** (3 DDL) | gabarits `avant_bras.L` (`non convergé`, prudence) et `main.L` (`reporté`, 0,12 cm³) |
| **doigts** (B5) | **aucune** : `doigts.L` est **un seul site**, solidaire de la paume ; B5 n'est pas balayé (`FR3DV2-24-enveloppes.md` § 2.1, l. 135 ; `main.L / doigts.L` = 0 DDL, `FR3DV2-26-main-doigts.md` § 2.3) | B5 au repos | MCP jusqu'à 90,5°, IPP 100,5° (non balayés) | `enveloppes_main_doigts_arret.json` (`doigts.L` arrêté, rien publié) ; `sections_charnieres.json` (pièces contre peau **au repos** seulement) |

### Ce qui deviendrait faux

- **Rien de mesuré ne devient faux en chiffres** hors du coude : aucune mesure de chair, de couche ou de croisement n'a
  été publiée au genou, à l'aine, à l'aisselle, au poignet ou aux doigts.
- **Restent justes** : les enveloppes (`enveloppes.json`, gabarits et cartes ; preuve ci-dessus), la table des
  dégagements (`degagements.json` : os contre os, la chair n'y entre pas), l'**étendue** des zones et leurs largeurs
  (`largeur_min_par_niveau`), les témoins dedans / dehors (`temoins_dans_zones.json` : un lieu de peau, pas une chair).
- **Perd son sens** dans les quatre zones de `zones_sous_couche.json` : le partage par côté, `zones.<z>.attribuee.cotes.<seg>`
  (`noeuds_zone`, `plages`, `noeuds_zone_attribues_a_l_autre_au_repos` = 0). C'est l'appartenance figée à `q_ref`. Dans
  une bande de mélange, un sommet n'a plus un côté mais deux poids. Le nombre reste juste comme lieu de peau ; il est
  faux comme appartenance à un segment.
- **Coude seulement** : `sous_couche_coude.json` et `sous_couche_coude_p2.json`. Leurs verdicts M2 à M6 sont ceux d'une
  couche de 0,21 cm posée entre deux chairs rigides. Le M4 lit la chair rigide de l'os dominant. `chair_coude.json`
  montre la cause.
- **Plan non lancé, atteint** : la passe Blender par zone (`fr3d/checks/sous_couche_passe.py`, `--zone`, § 9.3 :
  « réutilisable tel quel pour le genou, l'aine et l'aisselle »). Les § 2.1, 2.4 et 5.3 de `FR3DV2-24-sous-couche.md`
  posent une nappe sur la silhouette au repos, au-dessus d'une chair rigide. Lancée telle quelle au genou, à l'aine et à
  l'aisselle, la passe se heurterait au même mur qu'au coude.

### Zones touchées, par coût

Au coude, la fenêtre mesurée fait environ −3° / +4° autour de la référence. Avec une fenêtre de quelques degrés, le défaut
mord sur plus de 95 % de chaque plage. Le classement ne change que l'excursion maximale.

| rang | zone | référence | excursion max depuis la réf. | fenêtre où la chair rigide tient `e_min` |
|---|---|---|---|---|
| 1 — réf. neutre, balaie loin | **aisselle** | flex −2,2°, abd 18,1°, rot 0 | 184° (flexion), 164° (abduction), 92° (rotation) | **non calculable sans Blender** ; ordre de grandeur ±2,5–3,5° par axe de flexion (estimation ci-dessous) |
| 1 | **genou** | 1,5° | 139,5° (d'un seul côté : la référence est à la butée d'extension) | estimation **[−0,5° (butée) ; ≈ 3,5–4°]** |
| 1 | **aine** | flex 0,575°, abd 2°, rot 0 | 121° (flexion), 44° (abduction), 46° (rotation) | estimation **±1,1–1,5°** en flexion et en abduction |
| 2 — réf. au milieu de la plage | **poignet** | 0, 0, 0 | 82° de chaque côté (pronation, flexion), 32° (inclinaison) | **non calculable** : le rayon au poignet ne se lit pas dans la carte (`avant_bras.L` : « hors ossature » de t = 0,7 à 1,2). La pronation tord le membre autour de son axe ; le modèle de charnière ne s'y applique pas |
| hors classement — rien de publié | **doigts** | B5 au repos | 90–100° (non balayés) | estimation **±9–15°** (rayon de peau du doigt supposé 0,8–1 cm, **non lu dans un artefact**) ; aucune chair par phalange n'existe |
| référence | **coude** (mesuré) | 17° | 128° | **[13,8–14,5° ; 20,1–21,4°]** (`chair_coude.json`) |

**Estimation, pas mesure.** § 9.5 : la profondeur croît comme la distance à l'axe fois l'angle. Les fenêtres mesurées
au coude donnent un bras de levier ρ = e_min / Δθ = 0,21 / 0,066 rad ≈ 3,2 cm en flexion et 0,21 / 0,051 ≈ 4,1 cm en
extension. C'est **1,0 à 1,3 fois** le rayon de peau du coude, 3,10 cm : médiane des secteurs « silhouette » de la
carte, `segments.bras.L.carte`, t = 1,0. Les autres zones sont mises à l'échelle avec ce même facteur :
- genou : 4,57 cm (`cuisse.L`, t = 1,0) ;
- aine : 8,1 cm (`epaisseur_cuisse` / 2, `mesures_silhouette.json`) ;
- aisselle : 3,6 cm (`epaisseur_bras` / 2).

Cette mise à l'échelle n'est valable que pour une charnière, près de la référence. À l'aisselle, elle est optimiste : la
face thorax / bras est bien plus large que le rayon du bras (la zone y fait 61,5 cm, secteur 2).

## Partie 2 — note de méthode (à valider par Pepper)

**1. Largeur de la bande de transition.** Repère : le centre `c` de l'articulation et l'axe `a` du segment distal au
repos. Ce sont l'axe et les 16 secteurs de 22,5° de la carte des épaisseurs et du § 9.1 bis. Pour un point `x` de chair
au repos, la cote est `λ(x) = (x − c)·a`. La bande d'un secteur est `λ ∈ [λ⁻ ; λ⁺]`.

Bornes :
- **Borne haute : la bande n'entre jamais dans une enveloppe publiée.** Une coque est rigide avec un seul os ; la bande
  tient donc dans l'étendue de la zone de ce secteur (`zones_sous_couche.json`), prolongée dans le volume. Cela donne
  ≥ 0,56 cm aux flancs de la rotule et ≥ 0,85 cm au côté latéral du coude, mais 10 à 31 cm au creux.
- **Plafond de chaque côté** : la moitié de la distance au site voisin suivant. La bande ne touche jamais l'articulation
  suivante.
- **Borne basse : le rayon du membre.** Au pli, la peau doit absorber un arc `R·θ_max`. En deçà de `R` environ, la
  compression dépasse la tolérance de volume (point 3). C'est à mesurer, pas posé.

**2. Loi de mélange.** On pose `s = (λ − λ⁻)/(λ⁺ − λ⁻)` ramené à [0 ; 1], puis `w_B = 3s² − 2s³` et `w_A = 1 − w_B`.
La déformation se fait en quaternions duaux (DQS), comme au § 3 de la sous-couche.
- **Continuité** : aux deux bords, `w` vaut 0 ou 1 et sa dérivée est nulle. La position et la pente se raccordent à la
  chair rigide (et à la coque) : il n'y a ni saut ni pli au bord. Hors de la bande, `w` vaut exactement 1 : c'est la
  règle des bandes de recouvrement du § 3.
- **Pas de changement de segment brutal** : les poids sont calculés **une fois, au repos**, et jamais recalculés selon
  la pose. Aucun sommet ne change d'os quand l'angle varie. L'« appartenance » ne sert plus qu'aux rapports (le poids le
  plus grand).
- Entre deux secteurs, `λ⁻` et `λ⁺` sont interpolés en angle, pour qu'il n'y ait pas de marche d'un secteur à l'autre.

**3. Conservation du volume.** On mesure le volume de la chair comprise entre deux bouchons plans, posés aux bords de la
bande et rigides avec leur os (`V(q)` contre `V(q_ref)`).
- **Mesure** : nombre d'enroulement généralisé sur une grille de 0,25 cm, le pas de `chair_coude`. On compte les mailles
  où ce nombre vaut au moins ½. Ce n'est pas le volume signé : au pli, la peau se touche et un volume signé compterait le
  recouvrement deux fois.
- **Seuil proposé** : `|V(q) − V(q_ref)| / V(q_ref) ≤ 5 %`. C'est un choix à valider, sans source anatomique.
- **Incertitude** : l'aire de peau de la bande fois h/2. Elle est publiée avec le chiffre ; si elle dépasse 5 %, le
  critère n'est pas mesurable à ce pas, et ce sera dit.

**4. Critère de validation.** Il s'applique à chaque pose de la grille et de la table, jusqu'à 145° au coude (jusqu'à la
butée ailleurs). Les deux moitiés de la chair déformée sont `w_A ≥ ½` et `w_B > ½` ; on les mesure comme au § 9.5
(minorant certifié et majorant).
- **Hors du pli antérieur** : la profondeur de croisement chair / chair est ≤ 0,21 cm, et c'est le **majorant** qui
  doit tenir. Un minorant seul ne prouve rien.
- **Pli antérieur** : les secteurs du côté de la flexion. Pour le coude et le genou, ce sont ceux dont la zone est
  large ; leur liste est figée avant la mesure. Le contact y est permis. « Permis » veut dire :
  - la peau d'un côté peut toucher la peau d'en face (distance nulle) ;
  - aucun sommet n'entre dans la chair d'en face de plus de 0,21 cm (même majorant) ;
  - la peau ne traverse pas la peau d'en face (même test que M5).
- **Partout, sans exception** : chair / os ≥ `e_min`.

**Ce que la note ne prétend pas.** Elle ne dit pas qu'une bande de la largeur de la zone suffit à absorber les 2,4 à
3 cm du coude à 145°. Elle ne traite ni la torsion (rotations de l'aisselle et de l'aine, pronation), ni les os qui
entrent dans la chair (pont et fût du coude, 0,76 cm à 145°) : le mélange de la chair ne les corrige pas. À mesurer
avant de savoir si elle marche : le coude d'abord, avec le lanceur du § 9.5 sur la chair déformée (profondeur par angle,
volume, secteurs étroits 0,56 et 0,85 cm). Les autres zones ne viennent qu'après.
