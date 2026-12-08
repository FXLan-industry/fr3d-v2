# FR3DV2-4 — passe du pied : talon 4-5 cm, forme calée sur les références, caméras sorties de Dummy 13

Branche `fr3dv2-4-passe-pied`, partie de `origin/main = 3fd1784` (#22). H = 160,00 cm. Commandes : `python build.py`
(contrôles nouveaux `passe du pied — 1.` à `— 6.`, fonction `controles_passe_pied`) et `python build.py --sans-blender`
(CI). Code : `fr3d/articulations/c4_orteils.py` (pose talonnée), `fr3d/checks/orteils.py` (contrôles 1-2),
`fr3d/render/cadrage.py` + `fr3d/blender/cadre_scene.py` (cadre des scènes sur l'ossature), `fr3d/checks/cadres.py`
(contrôles 3-4), `fr3d/render/vues.py` (caméras publiées gelées, contrôle 5), `fr3d/blender/planche_pied.py` (passe 11).
Tests : `tests/test_passe_pied.py` (chaque contrôle a son rouge, § 9).

**Aucun statut ne change** : C3 et C4 restent `provisoire` (§ 8 : proposition, non appliquée). **Aucune pièce ne bouge**,
haut du corps compris : aucun paramètre de module n'est modifié (empreintes des pièces inchangées, § 7).

## 1. La décision de Tony, appliquée

- **1,60 m pour l'ossature pieds nus**, mesurés depuis la semelle (z = 0) : `étape 8 — 10.` et `passe du pied — 6.`
  rejouent 160,00 cm. Les talons s'ajoutent par-dessus, l'ossature ne change pas.
- **Talon de 4 à 5 cm** (`c4_orteils.HAUTEURS_TALON_CM = (4.0, 5.0)`) ; **7 cm écarté** : aucune pose n'est produite
  pour lui, et le contrôle `passe du pied — 1.` refuse qu'il revienne dans la liste.
- **Aucune cote relevée sur une image.** Le seul chiffre de forme du pied utilisé ici est l'**arrière du talon de la
  silhouette**, relevé sur son MAILLAGE dans la scène des jambes : y = +0,036430589… cm (`mesures_c1_c3.json`,
  `reperes/L/pied_silhouette/talon_y`), écrit `TALON_ARRIERE_Y = 0.0364` et relu par le build.
- **Les mesures de Friday sur les références (≈ 8,9 cm sur ref-05, ≈ 11,9 cm sur ref-01, ± 1,5 cm) ne fixent pas la
  hauteur** et n'entrent dans aucun calcul. Elles devaient caler la **forme** du pied (cou-de-pied, cambrure, ligne du
  dessus, galbe du talon) : cette forme est celle de la COQUE, qui n'existe pas avant FR3DV2-24. Sur l'ossature, il n'y a
  rien à caler : un os ne porte pas de cou-de-pied. Écrit comme **dette** (§ 10) : à reprendre avec la coque du pied,
  sur maillage. Hauteur du cou-de-pied, cambrure, galbe du talon : **à mesurer**.

## 2. Ce que « pose talonnée » veut dire

Le **repos reste pied à plat**, semelle sur le sol (`INCLINAISON_PIED_REPOS_DEG = 0`, contrôlé). La pose talonnée est
une **pose mesurée**, produite par `c4_orteils.pose_talon(hauteur)`, sans aucune pièce de chaussure :

- **appui de l'avant-pied** B = le sol (z = 0) à l'aplomb de l'axe de la MTP, (9,45 ; −16,71 ; 0) ;
- **assise du talon** = le sol sous l'arrière du talon (y = +0,0364) ; **levier** B -> assise = **16,7464 cm** ;
- le pied tourne de `alpha = asin(h / levier)` autour de B, **seul appui** : l'assise monte à h ;
- la chaîne qui le permet, jambe verticale, genou et hanche au repos : **cheville en flexion plantaire de alpha**,
  **MTP en extension de alpha** (les orteils restent parallèles au sol), et le **corps entier translaté** de ce dont
  monte la cheville quand le pied tourne autour de B (le bassin avec lui).

Recalculé (les valeurs du brief, 13,9° et 17,4°, n'ont pas été recopiées) :

| | talon 4 cm | talon 5 cm |
|---|---:|---:|
| inclinaison du pied alpha | **13,8191°** | **17,3718°** |
| corps : avance (−y) / montée (z) | 2,2965 / **2,4072 cm** | 2,9751 / **2,9309 cm** |
| centre de hanche gauche | (9,45 ; −11,9965 ; 83,5440) | (9,45 ; −12,6751 ; 84,0678) |
| repos : (9,45 ; −9,70 ; 81,1368) | | |

**Le corps ne monte pas de la hauteur du talon** : la cheville est aux deux tiers du levier depuis l'appui, elle monte
de 2,41 cm pour 4 cm de talon (2,93 pour 5). Au sol, le personnage en talons de 4 cm mesure donc **162,41 cm**, pas
164 : l'épaisseur de la semelle sous l'avant-pied s'ajoutera avec la chaussure (FR3DV2-24, à mesurer).

Écart au brief, déclaré : le brief cite 16,7 cm « du talon à la MTP » ; le levier construit vaut 16,7464 cm (le talon de
la silhouette est 0,0364 cm derrière l'origine). D'où 13,82° au lieu de ≈ 13,9° et 17,37° au lieu de ≈ 17,4°.

## 3. Ce que la pose talonnée prouve (scène `scene_orteils`, `mesures_c4.json`, poses `talon_4cm`, `talon_5cm`)

### 3.1 La course consommée — la question mécanique

Hypothèse de lecture (écrite dans `course_talon`) : la chaussure garde l'avant-pied et les orteils à plat ; à l'appui
terminal et à la pointe, le pied tourne **en plus** de l'inclinaison du talon, autour de l'avant-pied. La MTP doit donc
fournir alpha + le roulement : **ce qui reste pour le roulement = butée − alpha**.

| | talon 4 cm | talon 5 cm |
|---|---:|---:|
| MTP : pris sur la cible 60° | 13,82° (**23,0 %**) | 17,37° (**29,0 %**) |
| MTP : reste avant la butée 61° | **47,18°** | **43,63°** |
| minimum fonctionnel de la marche, 45° (C4, décision 5) | **tenu** (+2,18°) | **NON TENU** (−1,37°) |
| appui terminal 50–60° (Umnov 2024 citant Perry 1992) | manque 2,82 à 12,82° | manque 6,37 à 16,37° |
| cheville : pris sur la cible 50° | 13,82° (27,6 %) | 17,37° (34,7 %) |
| cheville : reste avant la butée 51° | 37,18° | 33,63° |
| cheville : besoin du pré-envol | à mesurer (aucune source lue dans le dépôt) | à mesurer |

**Lecture.** La cheville a de la réserve aux deux hauteurs. La **MTP décide** : à 4 cm, il reste 47,2° pour le
roulement, au-dessus du minimum de la marche (45°) mais sous l'extension de l'appui terminal pieds nus (50–60°) — le
personnage marche, avec un roulement d'avant-pied plus court que pieds nus. À **5 cm, le minimum de la marche n'est
plus tenu** (43,6° < 45°) : la butée de la MTP arrêterait le roulement avant le minimum fonctionnel. Mécaniquement,
**4 cm est la hauteur qui garde la marche** avec C4 tel qu'il est ; 5 cm demanderait soit une chaussure à bout relevé
(qui reprend une partie du roulement : FR3DV2-24), soit une butée de MTP plus loin (ce qui n'est pas demandé : la butée
reste à 61°). C'est à Tony de trancher sur les planches (§ 5).

### 3.2 Sol, butées, contacts (mesuré dans la scène, côté gauche = côté droit)

| | repos | talon 4 cm | talon 5 cm |
|---|---:|---:|---:|
| assise du talon (point du sol lié au pied) | 0,00 | **4,00 cm** | **5,00 cm** |
| appui de l'avant-pied | 0,00 | **0,00** | **0,00** |
| dessous de la tête des métatarsiens (joues de C4) | 0,70 | 0,6479 | 0,6179 |
| dessous du bout des orteils (point le plus bas) | 0,55 | **0,4979** | **0,4679** |
| dessous du talon osseux (barre de C3) | 1,60 | 5,1789 | 6,0528 |
| contacts os contre os | aucun | aucun | aucun |

- **Rien sous z = 0**, dans aucune pose de la scène : point le plus bas global **0,4679 cm** (`sol/point_bas_global`,
  le bout des orteils à 5 cm de talon ; il était 0,47 cm à la butée d'extension, pied à plat).
- **L'avant-pied seul en bas** : le point le plus bas de chaque pied est une pièce de l'avant-pied (bout des orteils),
  le talon osseux est 4,7 à 5,6 cm plus haut, et l'appui (sol sous l'axe de la MTP) reste à z = 0,00.
- **Aucune butée franchie** : 13,82° et 17,37° sont sous la butée de flexion plantaire (51°) et sous celle d'extension
  de la MTP (61°) (`C4 5.`, `controle_poses`, qui contrôle aussi les poses talonnées).
- **Axe transverse des 1re et 2e têtes inchangé** : parallèle à X en (y −16,71 ; z 1,80) au repos ; dans la pose, il
  tourne avec le pied autour de l'appui (il descend de 5,2 et 8,2 mm, la tête avance de 4,3 et 5,4 mm), c'est le même
  axe du même pied.
- **La butée de la MTP reste à 61° (cible 60°)**, l'axe ne bouge pas : contrôlé (`passe du pied — 1.`).
- Distance de chaque jambe posée au reste du corps : 1,277 cm (coque de hanche / bassin de Dummy 13), comme debout :
  la jambe entière est translatée avec le corps.

## 4. Les caméras des cinq scènes : la dette de la PR C, soldée

**Avant** : `scene_colonne_cou.camera`, `scene_epaule_poignet.camera`, `scene_jambes.camera` (utilisée aussi par
`scene_orteils` et `scene_mains`) encadraient les sommets des pièces montées, Dummy 13 compris (pour la colonne et
l'épaule : les pièces de Dummy 13 SEULES, `fr3d_source_ossature`).

**Après** : une seule caméra, `fr3d.blender.cadre_scene.camera`, cadre par `fr3d.render.cadrage.cadre_scene` :

1. **points** = sommets posés des pièces `FR2_*` (l'enveloppe des os construits) + **points nommés** : le sommet du
   crâne posé (`crane:corps_<i>`, queue de l'os `tete`, 160,00 cm au repos) et, pour le gros plan de comparaison des
   mains, `repere:emplacement_main_dummy13` (la main B5 reportée à l'emplacement de l'autre main). Une source `D13_*`
   lève `ValueError` ;
2. **composition** inchangée : part de hauteur 0,70, marge de largeur 1,06 (1,10 pour l'épaule), centre relevé de 1 % ;
3. **débord** : les pièces de Dummy 13 n'entrent que dans le contrôle — si l'une sort de l'image, la scène échoue
   (`cadre.debord`, contrôlé par `passe du pied — 4.`). C'est ce contrôle qui a refusé le premier cadre du gros plan des
   mains (la main de Dummy 13 sortait de 76,1 px) : sa composition est passée à 0,50 de hauteur
   (`scene_mains.PART_COMPARAISON`), jamais recalée sur la main de Dummy 13.

**Contrôle du code** (`passe du pied — 3.`, `fr3d.checks.cadres.analyser_code`, par l'arbre syntaxique) : pour chaque
appel de caméra des cinq scènes, chaque instruction qui donne ou modifie la variable des points est relue ; aucune ne
cite `D13`, `fr3d_source_ossature`, `sommets_monde`, `_sq_`, `camera_historique`. Sortie : § 9.

**Les vues publiées ne sont pas re-rendues** (`étape 8 — 13.`, 142 images identiques). Les caméras qui les ont rendues
sont **gelées** dans `fr3d/ligne_de_base/cameras_publiees.json` (38 caméras, relevées à `3fd1784`, sha256 fixé,
`passe du pied — 5.`) ; le contrôle de vue (`étape 8 — 2.`) lit ces caméras pour les passes 3, 4, 6, 7, 8, 9 — sans
cela, la caméra « relevée » d'une planche publiée serait le cadre migré, qui ne l'a pas rendue.

### 4.1 Vue par vue : ce que la migration change

**Aucun cadre ne reproduit à l'identique la caméra publiée** : c'est attendu, et chaque écart a une cause écrite. La
cause commune : l'ancien cadre s'arrêtait en haut au **sommet de la tête de Dummy 13 (z = 150,34 cm)**, une pièce
provisoire plus petite que le personnage ; le nouveau s'arrête au **sommet du crâne de l'ossature (160,00 cm)**, le
repère de la hauteur du projet. Une caméra qui reproduirait l'ancienne image devrait viser 150,34 cm : un chiffre de
Dummy 13, exactement ce que la migration interdit. Aucune planche publiée n'est re-rendue (les images ne changent pas) ;
ce sont les **prochaines** planches de ces scènes qui suivront le nouveau cadre.

Sortie de `passe du pied — 4.` (échelle orthographique, cm ; centre visé, cm) :

| scène, vues | échelle publiée -> migrée | rapport | centre (horizontal / vertical) | pourquoi |
|---|---|---:|---|---|
| jambes `hanche_*` (5 corps) | 465,277 / 477,98 / 455,279 -> **identiques** | × 1,0000 | 0 / **+4,93** | cadre fixé par la LARGEUR (5 corps à 95 cm), qui ne change pas ; la hauteur passe de 150,34 à 160 cm : le centre monte de la moitié de l'écart |
| jambes `jambe_*` | 400,927 -> 425,161 | × 1,0604 | 0 / +4,93 | cadre fixé par la hauteur : 160 cm au lieu de 150,34 |
| jambes `assise_*`, `genoux_*`, `fente_*` | 177,323 -> 192,47 ; 175,309 -> 190,455 ; 225,789 -> 240,936 | × 1,085 / 1,086 / 1,067 | 0 / +4,93 | idem, tête posée : crâne de l'ossature au lieu de la tête de Dummy 13 |
| orteils `orteils_*`, `demipointe_profil` | 375,976 -> 400,211 ; 391,273 -> 415,508 | × 1,0645 / 1,0619 | 0 / +4,93 | idem |
| mains `ouverte_*`, `poing_*`, `pince_*` | 375,779 -> 400,014 | × 1,0645 | 0 / +4,93 | idem |
| mains `comparaison_face` (gros plan) | 49,332 -> 54,014 | × 1,0949 | +1,28 / +0,42 | l'ancien cadre contenait la main de Dummy 13 ; le nouveau, la main B5 et son report à l'emplacement de l'autre main, composition 0,50 (débord contrôlé : 131 px de marge) |
| colonne / cou (5 corps) | 479,488 -> 493,584 (face) ; 471,746 -> 481,474 ; 480,015 -> 493,831 ; 486,656 -> 496,866 ; 460,885 -> 467,544 ; 478,087 -> 490,373 | × 1,014 à 1,029 | −2,6 à +1,8 / −2,22 | l'ancien cadre ne prenait QUE les pièces de Dummy 13 (`fr3d_source_ossature`) : ni la main B5, ni les pieds C3 / C4 ; les mains B5 élargissent les corps extrêmes |
| épaule `epaule_*` | 377,152 -> **481,818** | × 1,2775 | −3,7 à −2,6 / +6,69 | le cas de la PR C : la main de Dummy 13 partie, l'ancien cadre (pièces de Dummy 13 seules) coupait la main B5 du bras levé — la passe 9 avait dû être rendue à la main avec `--marge-cadrage 1.25` (471,4 cm). Le nouveau cadre contient la main levée (192,06 cm de haut) sans réglage |
| épaule `poignet_*` | 339,177 -> 400,014 | × 1,1794 | −10,8 à −6,1 / −2,22 | l'ancien cadre (Dummy 13 seul) s'arrêtait au bas du tibia de Dummy 13, sans les pieds C3 / C4 ni la main B5 ; le nouveau va du bout des orteils au crâne |

Ce que ça change pour la suite : retirer ou remplacer une pièce de Dummy 13 (FR3DV2-16) **ne change plus aucun cadre**
de scène ; si la pièce nouvelle sortait de l'image, la scène échoue (débord), elle ne recadre pas.

## 5. Les planches pour Tony — passe 11

`content/rendus/FR3DV2-4-passe-11/` (script `fr3d/blender/planche_pied.py`, 128 échantillons, Cycles CPU) :

| planche | ce qu'elle montre |
|---|---|
| `face-repos-pied`, `trois-quarts-repos-pied`, `profil-repos-pied` | l'ossature nue entière, repos, pied à plat |
| `face-14-pied`, `trois-quarts-14-pied`, `profil-14-pied` | talon 4 cm (pied incliné de 13,8°) |
| `face-17-pied`, `trois-quarts-17-pied`, `profil-17-pied` | talon 5 cm (pied incliné de 17,4°) |
| `planche-ensemble-pied` | les trois profils côte à côte, tels quels |

- **Même cadre pour les trois poses d'une vue** (calculé sur l'ossature des trois poses réunies, règle de la PR C,
  `cadrage.cadre`) : on passe d'une image à l'autre sans que l'échelle bouge, l'écart 4 / 5 cm se voit.
- **Encart** du pied gauche ×2 dans la marge grise (le même facteur sur toute la passe) : les phalanges y font
  **15,27 px** dans l'image -web, contre 7,6 px sans encart (seuil 12 px) ; trait gris = le sol.
- Mise en page : cercle vide sur le pied gauche, valeurs dans la marge grise, trait court, rayon ≤ 1,6 × R_CERCLE,
  légende sous le titre (le corps est cadré bas, le cercle du pied descend au bord inférieur) ; **contrôle automatique
  à 12 px : 0 erreur sur les 9 planches** (sortie § 9). Aucune coque, aucune chaussure, aucune silhouette dans la scène
  (`coques_dans_la_scene: []`).
- Chiffres affichés **lus** dans `mesures_c4.json` (rien n'est mesuré au rendu) ; attributions sur chaque planche et
  dans `rendus.yaml`.

## 6. Statuts

À la livraison de cette passe, C3 et C4 restaient **`provisoire`**. **Mise à jour (2026-12-08, PR « statuts C3 et
C4 »)** : la proposition du § 8 a été tranchée par **Pepper** et appliquée — C3 et C4 passent **`livre`** (`FICHE.statut`),
voir § 8. Aucune mesure, butée, cible ni pièce ne change.

## 7. Non-régression

Sortie de `passe du pied — 6.` et `étape 8 — 10.` (§ 9) :

| chiffre | avant (`3fd1784`) | après | cause |
|---|---:|---:|---|
| hauteur | 160,00 cm | 160,00 cm | aucune |
| hanche -> base du thorax | 22,91 cm | 22,91 cm (22,9132) | aucune |
| rotation interne d'épaule (membre / tronc et membre / torse) | 0,4236 cm | 0,4236 cm / 0,4236 cm | aucune |
| axe du genou | 2,50 mm | 2,50 mm (2,4961) | aucune |
| angle de port B3 | 15,0° | 15,0° | aucune |
| main–cuisse (ancre B5 8) | 3,4416 cm | 3,4416 cm | aucune |
| butées C1 à C4 (module = scène) | — | identiques | aucune |
| point le plus bas | 0,47 cm (butée d'extension, pied à plat) | **0,4679 cm** (talon 5 cm) | mesure nouvelle : la pose talonnée |
| `degagements.json` | 326 entrées | 326 entrées, régénérée : identique | aucune |

Les cinq scènes ont été **rejouées** (nouvelles caméras). Le contrôle de ligne de base (`étape 8 — 6.`) compare chaque
feuille des artefacts à `5c91e7a` : les seules différences sont des **ajouts déclarés** (bloc `cadre` des caméras,
poses talonnées, hauteur de l'assise et de l'appui à chaque état du sol : `ossature.AJOUTS`,
`AJOUTS_PAR_ARTEFACT`) et des **cadrages** (`cameras/*/ortho_scale_cm`, cause écrite `CAUSE_CADRAGE`). Aucun chiffre
mesuré ne bouge. **Aucune pièce ne bouge** : aucun module n'est modifié (les empreintes des pièces sont celles de
`3fd1784`, `maillages fermés et orientés`), haut du corps compris.

## 8. Proposition de statuts — tranchée par Pepper le 2026-12-08, appliquée

| module | proposition | ce qui reste |
|---|---|---|
| C3 cheville | **à juger sur la passe 11** | la cheville tient le talon de 4 et de 5 cm avec de la réserve (37,2° / 33,6°) ; le besoin du pré-envol est à mesurer |
| C4 orteils | **à juger sur la passe 11, avec une décision** | à 5 cm, la MTP n'a plus que 43,6° pour le roulement (< 45°) ; trancher 4 cm, ou 5 cm avec une chaussure à bout relevé (FR3DV2-24) ; l'axe oblique des têtes 2 à 5 reste une dette |

**Décision de Pepper (2026-12-08), appliquée.** Tant qu'on est sur l'ossature, il n'y a pas d'esthétique à juger,
seulement la cohérence et la capacité de mouvement ; Pepper valide l'ossature, Tony sera sollicité au moment des coques
(aucune planche à produire).

| module | statut | sur quoi | reste ouvert |
|---|---|---|---|
| C3 cheville | **`livre`** | la cheville tient 4 et 5 cm avec de la réserve (37,2° / 33,6° avant la butée de 51°) ; toutes les amplitudes atteignent leur cible | besoin du pré-envol, à mesurer |
| C4 orteils | **`livre`** | **talon de référence 4 cm** (47,18° restent à la MTP, ≥ 45°) ; 5 cm non retenu en l'état, renvoyé à FR3DV2-24 (chaussure à bout relevé) ; **butée de la MTP inchangée** (60° / 61°) ; toutes les amplitudes atteignent leur cible | tête des métatarsiens à 73 % (hypothèse) ; axe oblique des têtes 2 à 5 (dette) |

## 9. Preuves

### 9.1 Preuves du rouge

Chaque contrôle **neutralisé**, ses tests rouges échouent (script hors dépôt, sortie copiée telle quelle) :

    pose talonnée, Python (controle_talon_python)                  : en place -> 3 test(s), 0 échec(s) ; NEUTRALISÉ -> 3 test(s), 3 échec(s)
    pose talonnée, scène (controle_talon_scene)                    : en place -> 7 test(s), 0 échec(s) ; NEUTRALISÉ -> 7 test(s), 7 échec(s)
    cadres, code (analyser_code)                                   : en place -> 4 test(s), 0 échec(s) ; NEUTRALISÉ -> 4 test(s), 4 échec(s)
    cadres, artefact (controler_artefact)                          : en place -> 5 test(s), 0 échec(s) ; NEUTRALISÉ -> 5 test(s), 5 échec(s)
    refus d'une source D13 dans le cadre (cadre_scene)             : en place -> 1 test(s), 0 échec(s) ; NEUTRALISÉ -> 1 test(s), 1 échec(s)
    débord mesuré (debord)                                         : en place -> 1 test(s), 0 échec(s) ; NEUTRALISÉ -> 1 test(s), 1 échec(s)
    caméras gelées lues pour les passes publiées (camera_de)       : en place -> 1 test(s), 0 échec(s) ; NEUTRALISÉ -> 1 test(s), 1 échec(s)
    mesure nouvelle sans déclaration (controle_avant_apres)        : en place -> 1 test(s), 0 échec(s) ; NEUTRALISÉ -> 1 test(s), 1 échec(s)

### 9.2 Sorties du build

`python build.py` (Blender compris) :

    == tests (sans Blender) ==
    Ran 461 tests in 373.104s
    OK (skipped=1)
    == géométrie et contrôles ==
    [OK ] étape 8 — 6. ligne de base 5c91e7a : aucun chiffre ne bouge hors des écarts déclarés
    [OK ] étape 8 — 2. vue de chaque planche publiée mesurée sur sa caméra (87 planches, 14 passes ; caméras relevées 71, reconstruites 14) : vue déclarée et légende concordent
    [OK ] étape 8 — 10. non-régression chiffre par chiffre, côté gauche, avec sa scène et sa cause
    [OK ] étape 8 — 12. cadre de chaque planche nouvelle calculé sur l'ossature, marge minimale mesurée ; aucun cadre ne dépend d'une pièce provisoire
    [OK ] étape 8 — 13. planches publiées des passes 1 à 9 intactes (aucun re-rendu en place)
    [OK ] passe du pied — 1. pose talonnée 4 et 5 cm (Python) : inclinaison, translation du corps, course consommée ; repos à plat, MTP inchangée (60° / 61°, axe transverse)
    [OK ] passe du pied — 2. pose talonnée mesurée dans la scène (scene_orteils) : assise du talon à h, avant-pied seul en bas, rien sous z = 0, aucun contact
    [OK ] passe du pied — 3. cadres des cinq scènes vivantes : aucune pièce D13_* dans les points d'une caméra (code)
    [OK ] passe du pied — 4. cadres des scènes vivantes sur l'ossature (artefacts) ; chaque cadre comparé à la caméra de la vue publiée
    [OK ] passe du pied — 5. caméras des vues publiées gelées (provenance des passes 3 à 9)
    [OK ] passe du pied — 6. non-régression : hauteur, hanche–thorax, axe du genou, rotation interne d'épaule, angle de port, main–cuisse, butées C1 à C4, sol
    == Blender ==
    [OK ] Blender : .blend construit et contrôlé (out/fr3d.blend)
    == SUCCÈS en 935.8 s : 0 erreur(s) ==
    code 0

`python build.py --sans-blender` :

    == tests (sans Blender) ==
    Ran 461 tests in 380.588s
    OK (skipped=1)
    == géométrie et contrôles ==
    [OK ] passe du pied — 1. pose talonnée 4 et 5 cm (Python) : inclinaison, translation du corps, course consommée ; repos à plat, MTP inchangée (60° / 61°, axe transverse)
    [OK ] passe du pied — 2. pose talonnée mesurée dans la scène (scene_orteils) : assise du talon à h, avant-pied seul en bas, rien sous z = 0, aucun contact
    [OK ] passe du pied — 3. cadres des cinq scènes vivantes : aucune pièce D13_* dans les points d'une caméra (code)
    [OK ] passe du pied — 4. cadres des scènes vivantes sur l'ossature (artefacts) ; chaque cadre comparé à la caméra de la vue publiée
    [OK ] passe du pied — 5. caméras des vues publiées gelées (provenance des passes 3 à 9)
    [OK ] passe du pied — 6. non-régression : hauteur, hanche–thorax, axe du genou, rotation interne d'épaule, angle de port, main–cuisse, butées C1 à C4, sol
    == Blender ==
    == SUCCÈS en 1160.2 s : 0 erreur(s) ==
    code 0

Mise en page de la passe 11 (`planche_pied.py`, contrôle automatique à 12 px) :

    [mise en page] face-14-pied.png : marge figure {'gauche': 536.0, 'droite': 536.0, 'haut': 316.0, 'bas': 160.0, 'min': 160.0} ; encart 15.27 px ; 0 erreur(s)
    [mise en page] face-17-pied.png : marge figure {'gauche': 536.0, 'droite': 536.0, 'haut': 312.0, 'bas': 160.0, 'min': 160.0} ; encart 15.27 px ; 0 erreur(s)
    [mise en page] face-repos-pied.png : marge figure {'gauche': 532.0, 'droite': 532.0, 'haut': 336.0, 'bas': 160.0, 'min': 160.0} ; encart 15.27 px ; 0 erreur(s)
    [mise en page] profil-14-pied.png : marge figure {'gauche': 632.0, 'droite': 648.0, 'haut': 316.0, 'bas': 160.0, 'min': 160.0} ; encart 15.27 px ; 0 erreur(s)
    [mise en page] profil-17-pied.png : marge figure {'gauche': 632.0, 'droite': 652.0, 'haut': 312.0, 'bas': 160.0, 'min': 160.0} ; encart 15.27 px ; 0 erreur(s)
    [mise en page] profil-repos-pied.png : marge figure {'gauche': 636.0, 'droite': 644.0, 'haut': 336.0, 'bas': 160.0, 'min': 160.0} ; encart 15.27 px ; 0 erreur(s)
    [mise en page] trois-quarts-14-pied.png : marge figure {'gauche': 552.0, 'droite': 560.0, 'haut': 316.0, 'bas': 160.0, 'min': 160.0} ; encart 15.27 px ; 0 erreur(s)
    [mise en page] trois-quarts-17-pied.png : marge figure {'gauche': 548.0, 'droite': 564.0, 'haut': 312.0, 'bas': 160.0, 'min': 160.0} ; encart 15.27 px ; 0 erreur(s)
    [mise en page] trois-quarts-repos-pied.png : marge figure {'gauche': 564.0, 'droite': 548.0, 'haut': 336.0, 'bas': 160.0, 'min': 160.0} ; encart 15.27 px ; 0 erreur(s)

## 10. Dettes

- **Forme du pied sur les références** (cou-de-pied, cambrure, ligne du dessus, galbe du talon) : la forme est celle de
  la coque, absente avant FR3DV2-24 ; à reprendre sur maillage avec elle. Les mesures ≈ 8,9 / ≈ 11,9 cm de Friday ne
  sont utilisées nulle part.
- **Semelle sous l'avant-pied** : la hauteur au sol en chaussures (162,41 cm à 4 cm, 162,93 à 5 cm, ossature seule)
  ne compte pas son épaisseur : à mesurer avec la chaussure.
- **Besoin du pré-envol** (flexion plantaire) : aucune source lue dans le dépôt, « à mesurer ».
- **Scripts historiques** non migrés, par construction (leur sortie est gelée) : `scene_coude`, `scene_longueurs`,
  `planche_hanche`, `planche_repos_bras` (`scc.camera_historique`), `exploration_dummy13` (l'objet de l'étude est
  Dummy 13). Aucune scène vivante ne les appelle (contrôlé).
- Héritées, inchangées : axe oblique des têtes 2 à 5 (C4) ; tête des métatarsiens non mesurable (hypothèse 73 %).
