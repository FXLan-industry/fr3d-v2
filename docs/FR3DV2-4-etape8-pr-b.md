# FR3DV2-4 — étape 8, PR B : B5 remontée dans les scènes, dégagement étendu, passe 9

Branche `fr3dv2-4-etape8-prb`, partie de `origin/main = 0561ecc` (PR A, #19). H = 160,00 cm.

L'étape 8 est découpée en trois PR. **Cette PR est la PR B** : la main B5 remontée dans les constructeurs vivants, avant /
après mesurés dans le même passage, le format `degagement` étendu à A1, A4, B2, B3, B4, et la passe 9. La synthèse pour
FR3DV2-24, la planche d'ensemble et la proposition de statuts sont la PR C. **Aucun statut ne passe à `validé` ici** :
c'est Tony qui juge, sur les planches de la passe 9 (§ 5).

Commandes : `python build.py` (Blender compris) et `python build.py --sans-blender` (CI). Contrôles nouveaux :
`étape 8 — 7.` à `étape 8 — 10.` (`controles_etape8_prb` de `build.py`) ; code : `fr3d/checks/ossature.py` (avant /
après, asymétrie), `fr3d/checks/degagement.py` (table), `fr3d/blender/degagement.py` (mesure en scène) ; tests :
`tests/test_etape8_prb.py`, `tests/test_planches_etiquettes.py::PlanchesPasse9` (chaque contrôle y a son rouge, § 7).

**Côté de référence : le GAUCHE.** Tous les chiffres de ce document sont ceux du côté gauche (ou du tronc, central). Le
côté droit est mesuré et publié dans les artefacts — il n'est pas caché, il n'est pas la référence.

## 1. B5 dans les trois constructeurs vivants

| constructeur | scènes qui en dépendent | ce qui change |
|---|---|---|
| `scene_colonne_cou.elements(…, main=, droite=)` | colonne-cou, jambes, orteils, mains, `planche_hanche` | `main="b5"` : les pièces de B5 (`elements_b5`, constructeur commun, aussi utilisé par `scene_mains`) sur l'os `main` de B4, la main de Dummy 13 n'est pas montée |
| `scene_epaule_poignet.elements(…, main=, droite=)` | épaule-poignet | idem, et `droite="miroir"` (comme `scene_colonne_cou` depuis la PR A) |
| `scene_coude.monter` | `scene_coude`, `scene_longueurs` | **rien** : scènes historiques gelées (PR A § 5), avant-bras et main de Dummy 13 en bloc rigide, sans B4 |

`main` n'a **pas de valeur par défaut** : chaque appelant dit ce qu'il monte (`planche_hanche`, passe 5, historique :
`main="dummy13"`, explicitement). La table `fr3d.checks.ossature.SCENES` passe les quatre scènes vivantes à
`main: b5`, `droite: miroir` ; le contrôle `étape 8 — 1.` est vert sur les sept artefacts.

La hanche était déjà dans les scènes (C1–C3, PR B de l'étape 5) : rien à faire dans les scènes. La dette « ancienne
hanche » ne concerne que les **planches** des passes 1 à 4 : la passe 9 (§ 4).

Ancre `B5 8` conservée : la mesure « avant » de la scène des mains reproduit `jeu_main_hanche` de
`mesures_b3_coude.json` (gelé) : 3,4416 cm. Le contrôle `B5 9` compare désormais son « avant » à la **copie de ligne de
base** de `mesures_b2_b4.json` (l'artefact courant publie la scène avec B5) et son « après » à la scène de l'étape 3
**rejouée avec B5** : égaux au 1e-3 cm près, deux scènes, deux codes de pose, même mesure.

## 2. Avant / après dans le même passage, chaque écart avec sa cause

Chaque scène remontée mesure, **dans le même passage**, trois ossatures qui ne diffèrent que d'une chose à la fois
(`fr3d.checks.ossature.CONFIGURATIONS`) :

| configuration | main | côté droit de Dummy 13 |
|---|---|---|
| `avant` | Dummy 13 | copie (l'état de la ligne de base `5c91e7a`) |
| `main_b5` | **B5** | copie |
| `apres` (publié) | B5 | **miroir** |

Un chiffre qui bouge porte donc sa cause **mesurée**, pas déduite : **main** (il bouge entre `avant` et `main_b5`),
**miroir** (entre `main_b5` et `apres`), **indéterminée** s'il bouge aux deux pas (les deux parts dépendraient de l'ordre
des pas : on ne tranche pas, les trois valeurs et les deux parts sont écrites). Section `avant_apres` de chaque
artefact, contrôle `étape 8 — 7.` : l'« avant » de chaque feuille qui bouge **reproduit la ligne de base** (copie
`5c91e7a`, octet pour octet), l'« après » est l'artefact publié, la cause suit la règle, les parts se somment.

La cause **modèle** (le torse central de Dummy 13) ne peut pas venir d'un pas de configuration : aucune configuration ne
remplace le torse. Elle est attribuée à l'**asymétrie résiduelle** (contrôle `étape 8 — 8.`) : après le miroir, toutes les
pièces latérales sont des miroirs exacts ; un écart gauche / droit qui reste ne peut venir que d'une pièce **centrale**
de Dummy 13 (`D13_chest`, `D13_hips`, `D13_head`). Règle : cause « modèle » si la paire d'un des deux côtés cite une
pièce centrale ; sinon « indéterminée », valeur écrite.

### Bilan (sortie de `étape 8 — 7.` et `— 8.`)

| artefact (scène) | feuilles mesurées | qui bougent | main | miroir | indéterminée | asymétrie G / D résiduelle |
|---|---:|---:|---:|---:|---:|---|
| `mesures_a1_a4.json` (`scene_colonne_cou`) | 172 | 18 | 18 | 0 | 0 | aucune |
| `mesures_b2_b4.json` (`scene_epaule_poignet`) | 284 | 18 | 16 | 2 | 0 | 3 modèle, 1 indéterminée |
| `mesures_c1_c3.json` (`scene_jambes`) | 785 | 102 | 99 | 0 | 3 | aucune |
| `mesures_c4.json` (`scene_orteils`) | 428 | 8 | 8 | 0 | 0 | aucune |

Ce qui ne mesure rien et change aussi, **déclaré à part** (`CADRAGE`) : l'échelle orthographique des caméras de planche
(13 caméras : colonne-cou 6, épaule-poignet 5, jambes 2), qui encadre les pièces de Dummy 13 montées — sans la main de Dummy 13, le cadre se resserre (épaule :
447,4 -> 377,2 cm). Cause : main.

### Les chiffres qui bougent, côté gauche (et tronc)

| mesure | scène | avant | après | cause | paire avant -> après |
|---|---|---:|---:|---|---|
| C1 abduction, distance à la butée | jambes | 0,3441 | **0,7158** | main | `D13_thigh.L / D13_hand.L` -> `D13_thigh.L / FR2_sq_main_majeur_bout.L` |
| C1 abduction, bras écarté nécessaire / posé | jambes | 9,94° / 10,5° | **6,31° / 7,0°** | main | |
| C1 abduction disponible bras pendant | jambes | 19,0° | 31,25° | main | |
| C1 abduction, première collision au-delà | jambes | 47,25° | 47,41° | main | |
| C1 extension, segment | jambes | 2,9279 | 8,197 | main | main de Dummy 13 -> `FR2_sq_main_paume.L` |
| C1 rotation interne / externe, segment | jambes | 3,3893 / 4,9989 | 6,7248 / 6,7715 | main | |
| C2 flexion, distance au tronc et aux bras | jambes | 9,5897 | 14,2158 | main | |
| poses assise / fente / à genoux, segment | jambes | 4,031 / 4,031 / 3,4416 | 8,3796 / 8,3796 / 7,9311 | main | |
| C3 (4 butées) et C4 (2 butées), distance au tronc et aux bras | jambes, orteils | 52,6 à 60,5 | +1,37 à +1,48 | main | `D13_hand` -> `FR2_sq_main_majeur_bout` |
| A1 inclinaison, bras écarté nécessaire / posé | colonne-cou | 17,38° / 18,0° | **12,25° / 13,0°** | main | |
| A1 inclinaison disponible bras pendant | colonne-cou | 9,71° | 17,57° | main | |
| A1 inclinaison, haut / bas du corps | colonne-cou | 0,6977 | 0,8116 | main | |
| haut / bas du corps : repos, extension, rotation | colonne-cou | 3,44 / 3,36 / 3,64 | 5,45 / 5,60 / 5,84 | main | |
| B4, main / corps (flexion, extension, inclinaisons) | épaule-poignet | 13,97 / 20,70 / 19,89 / 19,66 | 19,05 / 21,32 / 21,32 / 20,76 | main | |

Le détail complet (gauche, tronc et droite, toutes les feuilles, paires comprises) est dans la section `avant_apres` de
chaque artefact. **Côté droit** : 2 écarts « miroir » (`mesures_b2_b4.json` : épaule D extension, clavicule 0,5728 ->
0,5727 ; épaule D abduction, la paire de la clavicule renommée à distance égale), 3 « indéterminée »
(`mesures_c1_c3.json`, C1 D extension segment et fente D : part main +5,2692 / +5,2783, part miroir −0,0001 / −0,0004).

### Asymétrie résiduelle (après le miroir) — `mesures_b2_b4.json`

| mesure | G | D | cause |
|---|---:|---:|---|
| épaule abduction, membre / torse | 2,5632 | 2,5615 | **modèle** (`…cuvette_bande_avant / D13_chest`) |
| épaule extension, membre / torse | 2,1515 | 2,1505 | **modèle** (`…cuvette_calotte / D13_chest`) |
| épaule flexion, membre / torse | 2,5390 | 2,5387 | **modèle** (`…cuvette_haut_avant / D13_chest`) |
| repos, membre / torse | 2,1047 | 2,1029 | **indéterminée** : la mesure de repos n'écrit pas sa paire |

C'est l'écart que la PR A attribuait « en partie au bras de Dummy 13, en partie au torse » : le miroir posé, **il reste
entier** — c'est le torse. Ce que la PR A ne pouvait pas trancher l'est ici, sauf la mesure de repos, faute de paire
écrite (dette ci-dessous).

## 3. Format `degagement` étendu, table pour FR3DV2-24

Table unique **`fr3d/articulations/degagements.json`**, indexée **module / côté / mouvement / paire** (A1 et A4 : côté
`centre`), construite depuis les sections `degagement` des artefacts (`python -m fr3d.checks.degagement --ecrire` ; le
build vérifie qu'elle est à jour). La vue triée du plus serré au plus large est imprimée par le build : une vue, pas la
donnée. **326 entrées**, dont **190 au format étendu** (A1 32, A4 16, B2 70, B3 24, B4 48).

Mesure (en scène, `fr3d/blender/degagement.py`, ossature publiée) : pour chaque mouvement, ce que l'articulation porte
contre chaque cible (A1 : tronc / bassin, tronc / jambes, bras / bassin, bras / jambes ; A4 : tête / thorax, tête /
épaules et bras ; B2 : torse, tête, clavicule, bas du corps, autre bras ; B3 : bras, torse, tête, bas du corps ; B4 :
avant-bras, torse, bas du corps). Les pièces du module mesuré sont exclues des deux côtés : leur contact est la butée,
mesurée par le build ; ce qui reste est la marge que les coques des deux segments se partagent.

Chaque entrée porte :

1. **les deux points témoins et la normale de contact, dans le repère de chaque os** (`temoins[].point_local`,
   `temoins[].normale_local`, os nommé) : le repère de l'os **au repos** (la pose de l'os est défaite, repère squelette) —
   un vecteur par témoin, pas un nombre nu. La normale du témoin mobile pointe vers le fixe, celle du fixe vers le mobile
   : c'est le côté où la coque de chaque os peut pousser ;
2. **la nature** : `radiale` si la normale est perpendiculaire à l'axe du mouvement (|n · axe| <= sin 30°) **et** que la
   pièce extérieure (le témoin le plus loin de l'axe) couvre au moins 270° autour de l'axe (un anneau : la marge vaut
   tout autour) ; sinon `locale`. Règle écrite dans la table. **Résultat : 190 locales, 0 radiale** — les manchons et
   coques qui feraient des marges radiales sont des pièces des modules, exclues ; ce qui reste, d'un segment à l'autre,
   est une face contre une face ;
3. **la course entière** (0 -> butée, 10 intervalles) et **52 poses combinées** (A1 et A4 : flexion + rotation, extension
   + rotation ; B2 : flexion + rotation interne, abduction + rotation externe, coude à 90° ; B3 : flexion + pronation de
   B4 ; B4 : flexion + inclinaison cubitale, extension + inclinaison radiale ; même fraction de leur butée, 0 -> 1). Le
   minimum tombe **avant la butée dans 95 entrées** (`minimum.au_milieu_de_course`). Aucune pose combinée n'est en
   contact ;
4. **la classe** : `intrinsèque` si le chemin d'os entre les deux pièces ne traverse que l'articulation mesurée,
   `conditionnelle` sinon, avec les articulations du chemin et leur pose (`conditions`) — ex. C1 abduction, `D13_thigh.L /
   FR2_sq_main_majeur_bout.L` : conditionnelle à A1, B2.L (abduction 7,0°), B3.L, B4.L, B5.L. **140 conditionnelles** ;
5. **provisoire** : toute paire qui cite une pièce `D13_*` (168 entrées) ; celles que FR3DV2-16 remplacera (bassin,
   cuisse, tibia) sont listées à part. Sur les 84 entrées d'avant (la paire de butée de C1–C3, C4, B5), **26** citent une
   pièce `D13_*` : marquées ;
6. **partage** : `moitié chacune` — deux coques face à face se partagent la marge à parts égales (`par_coque_cm`) ;
   FR3DV2-24 ne compte jamais la même marge deux fois ;
7. **incertitude du centre de hanche** (± 1,59 cm, lue sur `pivot_photos.decider`, pas recopiée) : une paire dont le chemin
   d'os traverse C1 en dépend ; sous 1,59 cm elle est **signalée** (`sous_incertitude`) : **20 entrées** — les 12 butées de
   C1 (1,10 à 1,28 cm contre le bassin ; 0,7158 en abduction contre la main), trois butées de B5 contre la cuisse (0,2467
   à 0,9882), A1 en inclinaison contre la cuisse (0,8116).

Les entrées de C1–C3, C4 et B5 (format d'avant, butée seule) portent les champs 4 à 7 ; témoins, nature et course y
sont écrits **« à mesurer »** : leurs scènes n'écrivent que la butée.

Les plus serrées, côté gauche et tronc, au format étendu : B3 flexion `D13_forearm.L / D13_upper_arm.L` **0,4095 cm** à
145° (locale, intrinsèque, provisoire) ; B2 rotation externe / interne `D13_upper_arm.L / D13_chest` **0,4228** (à 64,4°,
avant la butée) / **0,4236** (à la butée) — la marge FR3DV2-6, retrouvée par un autre chemin.

## 4. Passe 9, jamais un re-rendu en place

`content/rendus/FR3DV2-4-passe-9/` : les planches des passes 3 (épaule, poignet) et 4 (colonne, cou) **rendues de nouveau,
dans une nouvelle passe**, avec l'ossature actuelle (main B5, hanche à −9,70 cm, côté droit en miroir) — 12 planches,
vues larges, aucun gros plan, aucune coque. Les passes 1 à 8 sont intactes (le test `test_passes_3_et_4_intactes` fige le
jeton de rendu des passes 3 et 4).

Mise en page en vigueur, contrôlée avant chaque rendu (`fr3d/render/mise_en_page.py`, sortie dans `mise_en_page.json`) :
cercles vides, valeurs dans la marge grise, traits courts qui ne traversent rien, rayon <= 1,6 × R_CERCLE, **garde de
12 px** (ajoutée à `rendu_epaule_poignet.py`, qui ne l'avait pas). Premier passage rouge : sur les planches d'épaule,
titres et légende à moins de 12 px des bras levés (le cadre s'était resserré sans la main de Dummy 13, § 2) ; corrigé
en élargissant le cadre (`--marge-cadrage 1.25`, comme `rendu_colonne_cou` à 1,10). Les deux scripts écrivent la même passe
sous un jeton commun (`--jeton`, `--fusionner`). PNG maître + `-web.jpg` 1 600 px, 128 échantillons, `rendus.yaml`
renseigné, attributions.

**Passes 1 et 2 non reprises.** Elles viennent des scènes historiques gelées (`scene_coude`, `scene_longueurs`) : y monter
B5 serait refaire `scene_epaule_poignet` (PR A § 5). Le coude B3 est visible sur les planches du poignet de la passe 9
(coudes à 90°) ; l'angle de port et le jeu main–hanche sont mesurés dans la scène pivot (`scene_mains`). Une planche
coude dédiée à la passe 9 serait une scène à écrire : proposée à la PR C.

### 4bis. Planche de repos du bras, avant / après

Les douze planches de la passe 9 montrent les bras en fin de course ; aucune ne montre le **repos**, que Tony doit juger
(« ça va » ou « trop collé au corps »). Planche ajoutée à la passe 9 **sans re-rendre les douze autres** :
`face-repos-bras.png` et `trois-quarts-repos-bras.png` (+ `-web.jpg`), script `fr3d/blender/planche_repos_bras.py`,
son propre passage (`mise_en_page-repos-bras.json`, `rendu-repos-bras.json`, même jeton que l'artefact
`fr3d/articulations/mesures_repos_bras.json`). Nom : `<vue>-repos-bras.png` — `nom_planche` exige un sujet d'un mot
(`[a-z]+`, PUBLIER § 3), `bras-avant-apres` est refusé ; l'avant / après est dans les titres et la légende.

Deux squelettes entiers, jambes droites, aucune coque, aucune silhouette : **avant** = configuration `avant` (main de
Dummy 13, côté droit en copie), abduction d'épaule **10,5°** ; **après** = configuration `apres` (B5, miroir), **7,0°**.
Les deux angles sont **lus** dans `mesures_c1_c3.json` (`avant_apres`, `butees/C1_hanche/<côté>/abduction/bras/
abduction_epaule_posee_deg`), pas choisis. Le bras de repos de l'ossature est vertical (0,0°, épaule -> coude) :
l'abduction est l'angle du bras à la verticale ; l'avant-bras s'écarte en plus de l'angle de port de B3.

Espace bras–corps (mesuré par le script de la planche, côté gauche ; le droit dans l'artefact) : distance minimale entre
le membre sous l'épaule (bras de Dummy 13, coude, avant-bras, poignet, main) et le corps fixe (tronc, bassin, cuisses).
Les pièces de B2 sont exclues du côté du bras : avec elles, le minimum tombe sur la cuvette contre le thorax (2,20 /
2,16 cm), le jeu de l'articulation déjà mesuré par B2, pas l'espace que l'œil juge.

| côté gauche | avant (D13, 10,5°) | après (B5, 7,0°) | paire après |
|---|---:|---:|---|
| **bras / corps (minimum, cerclé)** | **4,64 cm** | **3,99 cm** | `D13_upper_arm.L / D13_chest` |
| avant-bras / corps | 11,92 | 10,03 | `D13_forearm.L / FR2_sq_hanche_coque_haut.L` |
| main / corps | 13,41 | 11,98 | `FR2_sq_poignet_joue_palmaire.L / FR2_sq_hanche_coque_bande.L` |

Contrôles avant rendu : `mise_en_page.controler` (cercle vide, rayon <= 1,6 × R_CERCLE, trait court hors tronc et
cuisses, garde de 12 px) et un contrôle nouveau, `mise_en_page.controler_temoins` : les deux points témoins de la distance,
projetés, sont dans le cercle (le cercle entoure l'espace dont l'étiquette donne la valeur) ; rouge prouvé
(`tests/test_planche_repos_bras.py::ControleTemoins`). `fr3d.render.vues` lit aussi `mise_en_page-*.json` et relève les
deux caméras dans l'artefact. Rendu : 128 échantillons, ~73 s pour les deux vues (Cycles CPU).

## 5. Ce qui ne se décide pas ici

Le passage `provisoire -> validé` n'est pas tranché. Tous les modules restent `provisoire`. Proposition pour la PR C,
sans l'appliquer : juger A1, A4, B2, B4 sur les planches de la passe 9 et la table des dégagements ; C1 reste bloqué par
l'incertitude du centre de hanche (± 1,59 cm, 12 butées signalées) et par FR3DV2-16 (bassin, cuisse, tibia
provisoires).

## 6. Non-régression, chiffre par chiffre (contrôle `étape 8 — 10.`)

| chiffre | scène | avant | après | cause |
|---|---|---:|---:|---|
| hauteur | Python (chaîne verticale) | 160,00 cm | 160,00 cm | aucune (la main n'y entre pas) |
| hanche -> base du thorax | Python | 22,91 cm | 22,91 cm | aucune |
| axe du genou derrière la ligne hanche–cheville | Python | 2,5 mm | 2,5 mm | aucune |
| rotation interne d'épaule, membre / tronc | colonne-cou | 0,4236 cm | 0,4236 cm | inchangé (paire bras / poitrine, la main n'y est pas) |
| rotation interne d'épaule, membre / torse | épaule-poignet | 0,4236 cm | 0,4236 cm | inchangé |
| angle de port de B3, extension | épaule-poignet | 15,0° | 15,0° | inchangé |
| butées de C1 à C4 | Python (modules) | — | identiques | aucune (mesurées sur les modules) |
| point le plus bas | orteils | 0,4714 cm | 0,4714 cm | inchangé (rien sous z = 0) |

Les chiffres qui bougent sont au § 2, chacun avec sa cause.

## 7. Preuves du rouge (tests)

| contrôle | rouge | test |
|---|---|---|
| 1. ossature montée | un artefact de la PR A (main de Dummy 13, copie), non rejoué : 2 erreurs | `test_rouge_table_changee_scene_non_rejouee` |
| 6. ligne de base | un chiffre déplacé hors de la table avant / après | `test_rouge_ecart_non_declare` |
| 7. avant / après | « avant » qui ne reproduit pas la ligne de base ; cause fausse ; « après » ≠ publié ; scène non rejouée | `test_rouge_avant_qui_ne_reproduit_pas`, `test_rouge_cause_fausse`, `test_rouge_apres_different_du_publie`, `test_rouge_scene_non_rejouee` |
| 7. causes | un chiffre qui bouge aux deux pas n'est jamais attribué | `test_indeterminee_jamais_au_hasard` |
| 8. asymétrie | sans pièce centrale : « indéterminée » | `test_rouge_indeterminee_sans_piece_centrale` |
| 9. table | témoin réduit à un nombre ; normale non unitaire ; provisoire / incertitude mal marqués ; marge comptée deux fois ; course réduite à la butée ; aucune pose combinée ; mouvement sans entrée ; table périmée | `TestDegagement.test_rouge_*`, `test_table_a_jour` |
| passe 9 | garde de 12 px, mise en page, jeton commun, 128 échantillons, `-web.jpg` | `PlanchesPasse9` |
| poignet | la main B5 est reconnue comme la main ; la clavicule reste refusée | `test_b5_est_la_main` |

## 8. Durées

Rejeu des cinq scènes vivantes, en parallèle (quatre, puis `scene_mains` après `scene_epaule_poignet`), trois ossatures
par scène : `scene_orteils` 65 s, `scene_mains` 95 s, `scene_jambes` 735 s, `scene_colonne_cou` 1 010 s (dégagement étendu
compris), `scene_epaule_poignet` 1 135 s (idem) — au mur 1 135 + 95 s ≈ 20,5 min. La projection de la PR A (632 s au mur,
une ossature) est dépassée parce que chaque scène mesure désormais **trois** ossatures et la course entière.

## 9. Dettes (notées au ticket)

- Témoins, nature et course de C1–C3, C4 et B5 : **à mesurer** (leurs scènes n'écrivent que la butée).
- La mesure de repos de `scene_epaule_poignet` n'écrit pas sa paire : son asymétrie résiduelle (2,1047 / 2,1029) reste
  « indéterminée ».
- 3 écarts « indéterminée » côté droit (C1 D extension, fente D) : une 4e configuration (Dummy 13 en miroir) les
  départagerait, au prix d'un quart de temps de scène en plus.
- Ex aequo de paires à distance égale (PR A § 3) : départagés par l'ordre de parcours ; toujours à rendre indépendant du
  côté.
- Passes 1 et 2 : pas de planche coude / longueurs avec l'ossature actuelle (§ 4).
- Les caméras des passes 3 et 4 sont contrôlées sur les matrices des artefacts rejoués : la rotation (la seule chose que
  le contrôle de vue lit) ne dépend que de la vue ; le cadre, lui, a changé (§ 2).
