# FR3DV2-4 — étape 4 : la colonne (A1) et le cou (A4)

Branche `fr3dv2-4-colonne-cou`, partie de `main = 2e1b0db` (coude B3, longueurs, épaule B2 et poignet B4 livrés,
non refaits ; rotation interne d'épaule 62°, lever devant 182° sans clavicule et chape de coude étroite laissés
tels quels). Tous les chiffres sortent de deux sources, produites par des scripts du dépôt :

- **`python build.py`** — butées mesurées rotule par rotule sur les maillages des modules (`fr3d.checks.colonne`,
  dichotomie 0,1°), contrôles `A1 …`, `A1_lombaire …`, `A4_cou …` ;
- **`fr3d/articulations/mesures_a1_a4.json`** — la silhouette 1,60 m mesurée sur ses sommets, et l'ossature
  entière de Dummy 13 avec A1, A4, B2, B3, B4, posée à chaque fond de course et mesurée os contre os
  (`fr3d/blender/scene_colonne_cou.py`, arbres BVH).

Une valeur qui n'en sort pas est écrite « à mesurer ». H = 160,00 cm. Fiches : `docs/modules/A1-lombaire.md`,
`docs/modules/A4-cou.md`.

## 1. D'abord, les deux mesures sur la silhouette

Silhouette : Human Base Meshes v1.4.1 `GEO-body_female_realistic`, multirésolution 2, 169 362 sommets, 160,00 cm,
talons à y = 0 (le repère de l'ossature). Code : `fr3d/exploration/silhouette.py`. Aucune valeur lue sur une image,
aucune valeur de table. Mesurée côté gauche (retenu) et côté droit (miroir du nuage).

### 1.1 (a) Profondeur (y) du centre de hanche

**Méthode** (`profondeur_hanche`). La construction de l'abscisse (étape 2), dans l'autre plan : l'axe mécanique du
membre inférieur passe par les centres de cheville, de genou et de hanche ; en **vue de profil**, on prolonge la
droite cheville → genou (centres des tranches de jambe, y = milieu de l'étendue avant-arrière : cheville
y = −5,63 cm à 8,25 cm, genou y = −7,51 cm à 42,00 cm, déjà mesurés) jusqu'à la hauteur du pli de l'aine (81,14 cm).

Ce qui situe ce point : la bande sagittale de la silhouette qui passe par l'abscisse du centre (|x − 9,26| ≤ 1,5 cm),
tranche ± 0,4 cm à 81,14 cm : avant = **pli de l'aine** (repère de surface), arrière = fesse.

| | gauche | droite | × H |
|---|---:|---:|---:|
| **centre de hanche, y** | **−9,70 cm** | −9,82 cm | 0,0606 |
| pli de l'aine (avant de la bande), y | −18,08 cm | −18,02 cm | |
| arrière de la bande (fesse), y | +2,07 cm | +2,04 cm | |
| épaisseur du bassin à cette hauteur | 20,15 cm | 20,06 cm | 0,1259 |
| centre **derrière le pli** | **8,38 cm** | 8,20 cm | 0,0524 |
| position dans l'épaisseur (0 = pli, 1 = fesse) | **41,6 %** | 40,9 % | |
| *contrôle, non utilisé : milieu de l'épaisseur* | −8,01 cm | −7,99 cm | |
| *contrôle, non utilisé : axe des tranches de cuisse prolongé* | −11,19 cm | −11,19 cm | |
| **ossature (Dummy 13), y du centre de hanche** | −6,62 cm | −6,62 cm | |

Les trois constructions donnent −11,19 / −9,70 / −8,01 cm : **la profondeur est connue à ± 1,6 cm environ**, bien moins
finement que la hauteur (± 0,3 cm). Dans tous les cas **le centre de hanche de l'ossature est trop en arrière**
(de 1,4 à 4,6 cm ; 3,08 cm avec la méthode retenue).

### 1.2 (b) Hauteur de la base du thorax

**Méthode** (`base_thorax`). Périmètre du tronc tranche par tranche (enveloppe convexe de la grappe qui traverse le
plan médian : un tour de mètre ruban). Il est minimal à la taille ; entre la taille et les côtes le tronc n'a pas
d'os, il se creuse en courbe ; au-dessus, la cage le porte, et le périmètre croît en droite (le cône des côtes,
1,1 cm par cm). La base du thorax est la **cassure** de ce périmètre (deux droites aux moindres carrés, somme des
résidus minimale — la méthode du genou), entre la taille (périmètre minimal entre 58 et 70 % de H, définition de
`tour_taille`) et le début du sein (première hauteur où le périmètre croît de plus de 2 cm par cm, sur 1 cm).

| | valeur | × H |
|---|---:|---:|
| taille (périmètre minimal, 63,1 cm) | 101,80 cm | 0,6363 |
| début du sein (bond du périmètre) | 109,55 cm | 0,6847 |
| **base du thorax** | **104,05 cm** | **0,6503** |
| côté droit (miroir du nuage) | 104,05 cm | |
| sensibilité : pas 0,1 / 0,5 cm, tranche ± 0,3 / 0,5 / 0,6 cm | 103,60 – 105,05 cm | |
| *contrôle : cassure du contour latéral, même fenêtre, G / D* | 103,05 / 103,05 cm | |

Pourquoi pas le contour latéral seul : la silhouette n'est pas symétrique ; sur toute la hauteur de l'aisselle,
le contour gauche casse à 103,8 cm et le droit à 109,8 cm (sa pente change sous le sein). Le périmètre, qui somme les
deux côtés et la profondeur, donne 104,05 cm des deux côtés. **La mesure est à ± 0,7 cm environ.**

### 1.3 Comparaison et verdict

| segment hanche → base du thorax | cm | × H |
|---|---:|---:|
| ossature d'avant (hanche 81,14 → cuvette basse de la poitrine de Dummy 13, 108,95) | **27,81** | 0,1738 |
| silhouette (hanche 81,14 → base du thorax 104,05) | **22,91** | 0,1432 |
| **écart** | **+4,90** | +0,0306 |

**Verdict : corrigé.** L'ossature était 4,90 cm trop longue entre la hanche et le thorax, 24 fois la tolérance
(2 mm) et 7 fois l'incertitude de la mesure. La profondeur (a) ne change pas le verdict : à y −9,70 au lieu de
−6,62, la longueur du segment ne varie que de 0,21 cm (√(22,91² + 3,08²) = 23,12).

**Correction.** La taille et l'abdomen de Dummy 13 ne sont plus montés ; la colonne A1 les remplace, et sa
dernière rotule — la base du thorax — est posée à **104,05 cm**. **Le segment qui absorbe est le thorax** : une
équerre rigide (`equerre_thorax`, os `thorax`) le prolonge vers le bas de **+4,90 cm**, de la cuvette basse de la
poitrine (108,95) à la base du thorax (104,05). Épaules, cou, tête ne bougent pas ; sol → hanche non plus.

| | avant | après | variation |
|---|---:|---:|---:|
| sol → centre de hanche | 81,14 | 81,14 | 0 |
| hanche → base du thorax (colonne) | 27,81 | 22,91 | **−4,90** |
| base du thorax → cuvette basse de la poitrine (thorax) | 0 | 4,90 | **+4,90** |
| poitrine → sommet | 51,05 | 51,05 | 0 |
| **hauteur totale** | **160,00** | **160,00** | 0 |

La profondeur (a) est utilisée aussi : **l'axe de la colonne est posé à l'aplomb du centre de hanche mesuré**
(y = −9,70), 3,08 cm devant le plan de l'ossature. Raison mesurée (scène, distance signée à la peau) : la taille et
l'abdomen de Dummy 13 sortaient de la peau du dos de **6,58 cm** et **1,89 cm** ; les pièces de A1 sont toutes sous
la peau, **à 0,66 cm au moins** (plateau de r4 ; 1,07 cm avant que l'ergot de torsion passe derrière l'axe, §8).

## 2. La colonne A1 — quatre rotules, jamais une seule charnière

Quatre rotules à butées identiques (bille retenue dans une coque ; quatre doigts sur un plateau pour la flexion,
l'extension et les inclinaisons ; un ergot entre deux plots pour la rotation, DERRIÈRE l'axe — l'avant reste libre
pour l'avant-bras, §8), à 88,04 / 93,37 / 98,71 / 104,05 cm.
Chaque mouvement est **réparti à parts égales** sur les quatre : le contrôle refuse une rotule seule ou une rotule
qui porterait plus de la moitié d'un mouvement.

### 2.1 Tableau de correspondance (mesuré : `python build.py`, `A1_lombaire 4.`)

| mouvement | visée | mesurée | répartition (r1 + r2 + r3 + r4) | écart | verdict |
|---|---:|---:|---|---:|---|
| flexion avant | 80° | **82,0°** | 20,5 + 20,5 + 20,5 + 20,5 | +2,0° | atteint |
| extension | 25° | **27,0°** | 6,75 × 4 | +2,0° | atteint |
| inclinaison gauche | 35° | **37,0°** | 9,25 × 4 | +2,0° | atteint |
| inclinaison droite | 35° | **37,0°** | 9,25 × 4 | +2,0° | atteint |
| rotation gauche | 45° | **47,2°** | 11,81 × 4 | +2,2° | atteint |
| rotation droite | 45° | **47,2°** | 11,81 × 4 | +2,2° | atteint |

Chaque butée est faite par la surface prévue (contrôlé) : bout du doigt avant / plateau en flexion, arrière en
extension, latéral en inclinaison, ergot / plot en rotation.

### 2.2 Distances minimales à fond de course (scène, os contre os)

Thorax = poitrine de Dummy 13 + pièces des os `thorax` (A1, A4) ; bassin = bassin de Dummy 13 + pièces de l'os
`bassin`. Toutes les rotules à leur butée mesurée. Aucun contact entre deux pièces d'os différents dans aucune pose
(contrôle `contacts_inattendus`, toutes paires).

| mouvement | thorax – bassin | paire la plus proche | haut du corps – bas du corps (information) |
|---|---:|---|---:|
| repos | 13,58 cm (0,0849 H) | | 2,98 cm (main – cuisse) |
| flexion 82,0° | **12,36 cm (0,0773 H)** | doigt avant r4 / bille r1 | 11,79 cm |
| extension 27,0° | **13,14 cm (0,0821 H)** | doigt arrière r4 / bille r1 | 4,65 cm |
| inclinaison G 37,0° | **13,02 cm (0,0814 H)** | doigt gauche r4 / bille r1 | 0,67 cm, bras écarté de 18° |
| inclinaison D 37,0° | **13,02 cm (0,0814 H)** | idem | 0,67 cm, bras écarté de 18° |
| rotation G 47,2° | **13,58 cm (0,0849 H)** | | 2,27 cm |
| rotation D 47,2° | **13,58 cm (0,0849 H)** | | 2,27 cm |

**Inclinaison et bras.** Le thorax ne touche jamais le bassin. Mais **bras pendant, le bras du côté incliné touche la
hanche (avant-bras et poignet contre la hanche et la cuisse de Dummy 13) dès 6,2° d'inclinaison** : c'est
l'amplitude réellement disponible bras collé au corps. Pour atteindre 37°, l'épaule doit écarter le bras de
**17,4°** au moins (mesuré) ; la scène le pose à **18°** (B2 en offre 182°). Chez l'humain, la main glisse sur la
cuisse ; ici, sans coque, c'est l'épaule qui la décolle. Information de conception — à trancher (§6).

### 2.3 Non-régression de l'étape 3

Le tronc a changé (la colonne remplace l'abdomen) : rotation interne d'épaule à sa butée (61,97°, coude 90°),
**membre – tronc 0,4236 cm** (bras de Dummy 13 contre sa poitrine), G = D, **≥ 0,42 cm exigés par FR3DV2-6** ;
rotation externe 91,97°, 0,83 cm. La première colonne laissait 0,19 cm (§8). Contrôle `B2_epaule 5bis.`.

## 3. Le cou A4 — deux rotules aux pivots de Dummy 13

Le même mécanisme, à deux étages : rotule basse à la hauteur du pivot bas du cou (133,18 cm), rotule haute à la
hauteur du **pivot de tête étiqueté à la passe 1 (144,99 cm)** ; les deux pivots sont **avancés de 4,75 cm, sur
l'axe du cou mesuré** (y = −11,37 cm, §8), la tête de Dummy 13 translatée d'autant : regard au repos inchangé
(contrôlé). Le cou de Dummy 13 (frame-neck) n'est plus monté.

### 3.1 Tableau de correspondance (mesuré : `A4_cou 4.`)

| mouvement | visée | mesurée | répartition (r1 + r2) | écart | verdict |
|---|---:|---:|---|---:|---|
| flexion | 50° | **51,0°** | 25,5 + 25,5 | +1,0° | atteint |
| extension | 60° | **61,0°** | 30,5 + 30,5 | +1,0° | atteint |
| inclinaison gauche | 45° | **46,0°** | 23,0 + 23,0 | +1,0° | atteint |
| inclinaison droite | 45° | **46,0°** | 23,0 + 23,0 | +1,0° | atteint |
| rotation gauche | 80° | **81,1°** | 40,56 + 40,56 | +1,1° | atteint |
| rotation droite | 80° | **81,1°** | 40,56 + 40,56 | +1,1° | atteint |

### 3.2 Distances minimales à fond de course (scène)

Tête = tête de Dummy 13 + pièces de l'os `tete` ; thorax comme au §2.2 ; épaules = pièces de B2, clavicules et bras
de Dummy 13.

| mouvement | tête – thorax | tête – épaules |
|---|---:|---:|
| repos | 6,75 cm (0,0422 H) | 11,94 cm (0,0746 H) |
| flexion 51,0° | **7,26 cm (0,0454 H)** | **12,13 cm (0,0758 H)** |
| extension 61,0° | **2,73 cm (0,0171 H)** | **7,80 cm (0,0487 H)** |
| inclinaison G 46,0° | **4,75 cm (0,0297 H)** | **9,36 cm (0,0585 H)** |
| inclinaison D 46,0° | **4,75 cm (0,0297 H)** | **9,36 cm (0,0585 H)** |
| rotation G 81,1° | **6,57 cm (0,0411 H)** | **11,77 cm (0,0736 H)** |
| rotation D 81,1° | **6,57 cm (0,0411 H)** | **11,77 cm (0,0736 H)** |

Chaîne continue à chaque fond de course (mesuré) : chaque bille dans sa coque à 0,026 cm (le jeu radial, 0,03 cm,
moins les facettes), la membrure de la tête dans la tête de Dummy 13.

Tête de Dummy 13 nue (sa coque, le crâne, viendra avec le design) : ces distances seront consommées par les coques
— à mesurer alors.

## 4. Paramètres nommés créés

| paramètre | valeur | unité | fichier |
|---|---:|---|---|
| `HAUTEUR_BASE_THORAX_CM` (mesurée) | 104,05 | cm | `a1_lombaire.py` |
| `PROFONDEUR_HANCHE_Y_CM` (mesurée) | −9,70 | cm | `a1_lombaire.py` |
| `NOMBRE_ROTULES` (colonne / cou) | 4 / 2 | — | `a1_lombaire.py`, `a4_cou.py` |
| `PREMIERE_ROTULE_SUR_HANCHE_CM` | 6,9 | cm | `a1_lombaire.py` |
| `MARGE_BUTEE_DEG` (butée posée au-delà de la part visée) | 0,5 | ° par rotule | les deux |
| `RAYON_MEMBRURE` (colonne / cou) | 0,7 / 0,55 | cm | les deux |
| `ENTREE_DUMMY13` (colonne / cou) | 1,0 / 2,0 | cm | les deux |
| `ROTULE` (colonne) : bille / jeu / coque / couverture / col | 0,8 / 0,03 / 0,35 / 115° / 0,4 | cm | `a1_lombaire.py` |
| `ROTULE` (colonne) : plateau / épaisseur / doigts / tige / bout | 1,9 / 0,4 / 1,6 / 0,22 / 0,3 | cm | |
| `ROTULE` (colonne) : plots / ergot / plot | 2,4 / 0,25 / 0,25 | cm | |
| `ROTULE` (colonne) : butées flexion / extension / inclinaison / torsion | 20,5 / 6,75 / 9,25 / 11,75 | ° par rotule | |
| `ROTULE` (cou) : bille / jeu / coque / couverture / col | 0,7 / 0,03 / 0,3 / 115° / 0,35 | cm | `a4_cou.py` |
| `ROTULE` (cou) : plateau / épaisseur / doigts / tige / bout | 1,7 / 0,35 / 1,5 / 0,2 / 0,28 | cm | |
| `ROTULE` (cou) : plots / ergot / plot | 2,15 / 0,22 / 0,22 | cm | |
| `ROTULE` (cou) : butées flexion / extension / inclinaison / torsion | 25,5 / 30,5 / 23 / 40,5 | ° par rotule | |
| `RAYON_CUVETTE_DUMMY13_CM` / `GARDE_CUVETTE_CM` | 3,43 / 0,1 | cm | `a4_cou.py` |
| `SAUT_SEIN_CM_PAR_CM` / `FENETRE_SEIN_CM` | 2,0 / 1,0 | cm/cm, cm | `silhouette.py` |
| `PART_MAX_UNE_ROTULE` | 50 | % | `checks/colonne.py` |
| `TOLERANCE_REPERE_CM` / `TOLERANCE_SYMETRIE_DEG` | 0,2 / 0,2 | cm / ° | `checks/colonne.py` |

## 5. Contrôles automatiques — un par exigence, et la preuve du rouge

`python build.py` ; tests `tests/test_colonne_cou.py` (25 tests). Chaque exigence a un test qui **échoue sans le
correctif** :

| # | contrôle | exigence | mesuré | le test rouge |
|---|---|---|---|---|
| 1 | `A1 1.` | les deux mesures sur les sommets ; paramètres = mesure | §1 | `test_la_mesure_suit_le_relief` : un tronc dont les côtes commencent 4 cm plus haut donne une base 3,5 cm plus haute (la mesure n'est pas une constante) |
| 2 | `A1 2.` | segment hanche → thorax sur la silhouette (2 mm) | 22,91 cm, écart 0 | `test_segment_sans_correctif_echoue` : base de Dummy 13 → **écart +4,90 cm** |
| 3 | `A1 2.` | hauteur 160,00 cm, le thorax absorbe | 160,0000 avant et après ; colonne −4,90, thorax +4,90 | `test_hauteur_sans_absorption_echoue` : colonne raccourcie sans équerre → **155,10 cm** |
| 4 | `A1_lombaire 3.`, `A4_cou 3.` | plusieurs segments | 4 × 20,5° ; 2 × 25,5° | `test_une_charniere_echoue` : 82° sur une rotule ; 70 + 4 + 4 + 4 |
| 5 | `A1_lombaire 4.`, `A4_cou 4.` | amplitudes mesurées ≥ visées, symétriques, butée sur la surface prévue | §2.1, §3.1 | `test_butee_trop_courte_echoue` (doigt à 15° : 60° < 80°) ; `test_doigt_sur_le_col_echoue` (première version du cou : le doigt arrière touche le col à 27,9°) |
| 6 | `A1_lombaire 5.` | aucun contact thorax – bassin, toutes poses (scène) | §2.2 | `test_contact_ou_scene_mal_posee_echoue` : contact, ou scène posée ailleurs qu'aux butées |
| 7 | `A4_cou 5.` + contrôles propres | la tête ne touche ni thorax ni épaules (scène) | §3.2 | `test_plateau_dans_la_cuvette` : la première version du cou, dont la scène a **mesuré le contact** tête / plateau en flexion et inclinaison |
| 8 | `A4_cou 6.` | pivots du cou sur l'axe du cou mesuré, hauteurs inchangées, regard au repos inchangé | y −11,37 ; 133,18 / 144,99 cm ; écarts 0 | `test_pivots_de_dummy13_echouent` (+4,75 cm), `test_pivot_abaisse_echoue`, `test_regard_change_echoue` |
| — | `A1/A4 0.` | artefact de scène à jour | paramètres, réglages | `test_parametres_changes_perime` |
| 9 | `B2_epaule 5bis.` | rotation interne : membre – tronc ≥ 0,42 cm (FR3DV2-6) ; rotation externe et membre – tête sans contact | 0,4236 cm ; RE 0,83 cm | `test_marge_de_l_etape_4_echoue` (0,19 cm de la première colonne) |
| 10 | mise en page (`mise_en_page.json`) | cercles vides, rien sur la figure ni dans la garde, traits hors tronc / bassin / cuisse, rayon ≤ 1,6 × R | 0 erreur × 6 | `Enveloppe` (tests/test_planches_etiquettes.py) ; les anciennes planches : 175 erreurs (§8.1) |

**Preuve du rouge sur la scène elle-même.** La première scène (cou : plateau 1,9 cm, doigts 1,6 cm ; bras pendant en
inclinaison) est sortie en **68 erreurs**, dont :

```
cou flexion : contact D13_head / FR2_sq_cou_r2_plateau
cou inclinaison_gauche : contact D13_head / FR2_sq_cou_r2_plateau
colonne inclinaison_gauche : contact D13_forearm.L / D13_hip.L
colonne inclinaison_gauche : contact D13_hip.L / FR2_sq_poignet_pont_main.L
```

C'est ce rouge qui a fait resserrer la rotule du cou dans la cuvette de la tête et mesurer l'abduction du bras.

**Preuve du rouge sur le build.** Avec `HAUTEUR_BASE_THORAX_CM = 108.95` (la base de Dummy 13, seul ce chiffre
changé), `python build.py --sans-blender` sort en **ÉCHEC, 8 erreurs** (5 tests unitaires en échec :
`test_segment_corrige`, `test_segment_sans_correctif_echoue`, `test_hauteur_sans_absorption_echoue`,
`test_parametres_egaux_a_la_mesure`, `test_artefact_a_jour_et_sans_erreur`), dont :

```
[ÉCHEC] A1/A4 0. artefact de scène à jour, scène sans erreur
        - artefact fr3d/articulations/mesures_a1_a4.json périmé : paramètres de A1 ou A4 changés, relancer la scène
[ÉCHEC] A1 1. mesures de la silhouette : profondeur de hanche et base du thorax
        - HAUTEUR_BASE_THORAX_CM 108.95 != mesure 104.05
[ÉCHEC] A1 2. segment hanche -> thorax sur la silhouette ; hauteur 160,00 cm, le thorax absorbe
        - segment hanche -> thorax : ossature 27.8132 cm, silhouette 22.9132 cm, écart +4.9000 cm > 0.2 cm
```

Avec le correctif : `python build.py` → **SUCCÈS en 1 061,8 s, 0 erreur** (191 tests, Blender compris).

## 6. Ce qui reste ouvert (assumé, à mesurer)

- **Centre de hanche trop en arrière** de 3,08 cm (± 1,6) : assumé, étape 5 ; la colonne se pose à l'aplomb du
  point mesuré.
- **Inclinaison bras pendant : 6,2°** ; 37° demandent 18° d'abduction d'épaule (§2.2) : assumé, noté pour les coques.
- **Marge d'épaule** : 0,4236 cm en rotation interne, 0,0036 cm au-dessus du minimum de FR3DV2-6 — la limite est
  désormais le bras contre la poitrine de Dummy 13 (étape 3), plus la colonne.
- **Mouvements combinés** (flexion + rotation, etc.) : à mesurer.
- **Coques** : aucune ; distances os nus. Les scènes des étapes 2 et 3 (coude, longueurs, épaule-poignet) montent
  encore la tête de Dummy 13 à son ancienne place ; leurs distances membre / tête sont remesurées ici avec la tête
  avancée (§8.3), leurs artefacts ne sont pas refaits.

## 7. Planches

`content/rendus/FR3DV2-4-passe-4/` (128 échantillons, `rendus.yaml`) : `face-max-colonne.png`,
`trois-quarts-max-colonne.png`, `profil-max-colonne.png`, `face-max-cou.png`, `trois-quarts-max-cou.png`,
`profil-max-cou.png` — 2 880 × 1 640 px, cinq corps entiers par planche : repos (silhouette en calque à 40 %, base
du thorax mesurée désignée, axe du cou mesuré désigné), puis flexion, extension, inclinaison gauche, rotation gauche
à fond de course. Mise en page de docs/PUBLIER.md §3bis : cercle VIDE autour de la zone posée, valeur dans sa propre
étiquette dans la marge grise, trait fin jusqu'au bord du cercle ; rotules désignées par une flèche ; aucune coque,
aucun gros plan. Le côté droit (inclinaison, rotation) est le miroir, mesuré (tableaux ci-dessus). Le centre de
hanche mesuré n'est plus désigné sur l'image : il est posé sur le bassin, aucun trait n'y va sans le traverser ; sa
valeur est dans la légende.

Tout rejouer :

```
blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/scene_colonne_cou.py -- \
    --refs <références Dummy 13> --bundle <human_base_meshes_bundle.blend> \
    --sortie out/colonne_cou/scene.blend --mesures fr3d/articulations/mesures_a1_a4.json
blender -b out/colonne_cou/scene.blend --python-exit-code 1 --python fr3d/blender/rendu_colonne_cou.py -- \
    --dossier content/rendus/FR3DV2-4-passe-4 --echantillons 128
python build.py
```

Attribution : ossature Dummy 13 © 2024 Gabriel Rosiak (soozafone, Lucky 13 Toys), CC BY 4.0 — déshabillée,
taille, abdomen, cou, pièce d'épaule et clip de coude retirés, membres coupés, réglée et recolorée ; silhouette
Human Base Meshes v1.4.1, Blender Foundation, CC0.

## 8. Correction avant fusion (retour de Tony, 7 décembre 2026)

### 8.1 Étiquettes — la nouvelle mise en page, et la trace du rouge

Le contrôle de `main` (PR #11 puis #14, fusionnée pendant cette correction) vérifie les cercles vides, les
chevauchements, le cadre, le rayon des cercles (≤ 1,6 × `rayon_ref`) et les traits (courts : ≤ moitié de la
distance cercle → bord du cadre ; jamais à travers les enveloppes convexes du tronc et des cuisses). Il ne
vérifiait pas qu'aucune boîte d'annotation ne touche la figure : je l'ai ajouté (`mise_en_page.boites_sur_figure`,
relevé `enveloppe` de la page) — masque de la figure entière, silhouette en calque comprise, garde 12 px de l'image
maître. Le script de l'étape 4 suit désormais exactement le mécanisme de l'étape 3 (`relever_corps`,
`relever_trait`, `placer_autour(polygones=…)`).

**Rouge 1** — les six planches d'origine (valeurs dans les cercles), relevées et passées au contrôle (rendu
d'origine rejoué sur la scène d'origine, script de la session) : **175 erreurs** — 31 / 34 / 31 sur la colonne
(face / trois-quarts / profil), 24 / 24 / 31 sur le cou ; par exemple :

```
[ancien] trois-quarts-max-colonne.png : 34 erreur(s)
[ancien]     - texte « flexion » à moins de 12 px de la figure
[ancien]     - plaque [806, 650, 894, 710] (fond opaque) sur le cercle zone #1 (850, 735) r 102
[ancien]     - « rotule 4 = base du / thorax (104,05 cm) » chevauche « extension »
```

**Rouge 2** — une première version refaite (commit `b97434a`, avant la fusion de #14) passée au contrôle de #14 :
6 planches sur 6 refusées (`rayon nominal des cercles (rayon_ref) non relevé`, `traits de renvoi ou polygones du
corps non relevés`) — test `PlanchesEtape4`.

**Vert** — les six planches refaites (`rendu_colonne_cou.py`, contrôle avant chaque rendu, `mise_en_page.json` lié
aux PNG par un jeton et relu par `tests/test_planches_etiquettes.py::PlanchesEtape4`) :

```
[mise en page] face-max-colonne.png : 0 erreur(s)
[mise en page] trois-quarts-max-colonne.png : 0 erreur(s)
[mise en page] profil-max-colonne.png : 0 erreur(s)
[mise en page] face-max-cou.png : 0 erreur(s)
[mise en page] trois-quarts-max-cou.png : 0 erreur(s)
[mise en page] profil-max-cou.png : 0 erreur(s)
```

Ce que ces règles ont coûté, dit plutôt que contourné : le centre de hanche mesuré et la rotule 1 sont posés sur le
bassin — aucune flèche n'y va sans le traverser : la valeur de hanche est dans la légende, la rotule 1 dans le
sous-titre (« 4 rotules × 20,5° ») ; la base du thorax et le segment hanche → thorax partagent une étiquette (même
cercle). En trois-quarts, l'étiquette du corps au repos n'a de place qu'à sa droite, entre lui et le corps en
flexion (la marge gauche est trop étroite).

### 8.2 Pivot de tête — avancé sur l'axe du cou mesuré

**Mesure** (`silhouette.axe_cou`) : la tranche la plus étroite du cou entre l'acromion (131,37 cm) et le menton
(136,92 cm) est à **136,87 cm** (périmètre 36,43 cm) : gorge y = −17,10, nuque y = −5,65, **axe y = −11,37 cm**
(sensibilité −11,37 / −11,43 cm). Le cou s'amincit jusqu'au menton : la tranche retenue est la plus haute sous le
menton (à 137,5 cm, au-dessus du menton mesuré, l'axe serait à −11,81 cm).

| | avant | après |
|---|---:|---:|
| pivot bas du cou | (0 ; −6,62 ; 133,18) | **(0 ; −11,37 ; 133,18)** |
| pivot de tête (passe 1) | (0 ; −6,62 ; 144,99) | **(0 ; −11,37 ; 144,99)** |
| avancée de la chaîne cou-tête | | **4,75 cm** |
| regard au repos (axe de la tête qui pointe −Y) | (0 ; −1 ; 0) | **(0 ; −1 ; 0)** — écart d'orientation 0 |
| hauteur : cuvette de tête / patte de tête | 144,99 / 154,21 cm | **144,99 / 154,21 cm** — écart 0,0000 cm |
| hauteur totale | 160,00 cm | **160,00 cm** — aucun segment n'absorbe : translation horizontale |
| pièces du cou sous la peau (distance signée max.) | +2,58 cm (dehors) | **−0,71 cm (dedans)** |

La rotule basse est reliée à la poitrine de Dummy 13 (restée en place) par l'équerre `membrure_thorax`. Butées et
distances remesurées après le déplacement : §3.1 et §3.2 — **toutes les butées tenues** (51,0 / 61,0 / 46,0 / 81,1°),
toutes les distances positives ; la plus faible est **tête – thorax 2,73 cm en extension** (4,59 cm avant).

### 8.3 Marge de l'épaule — 4,2 mm retrouvés sans toucher la rotation interne

La rotation interne passait à 0,19 cm du tronc parce que le **plot de torsion** de la rotule r4, à l'avant de la
colonne, était sur le chemin du poignet. Les plots et l'ergot sont passés **derrière l'axe** (`ergot_arriere`) :
même mécanisme, mêmes butées de colonne (82,0 / 27,0 / 37,0 / 47,2°, remesurées).

| rotation d'épaule (coude 90°) | butée | membre – tronc avant | après |
|---|---:|---:|---:|
| interne | 61,97° (inchangée) | 0,19 cm (poignet / plateau r4) | **0,4236 cm** (bras / poitrine de Dummy 13) |
| externe | 91,97° (inchangée) | 0,83 cm | **0,83 cm** — pas de dégradation |

Arbitrage : **aucun degré cédé** — la marge vient de la colonne, pas de l'épaule. Le minimum restant est celui de
l'étape 3 (bras contre poitrine), 0,0036 cm au-dessus de 0,42. Membre – tête à chaque butée d'épaule, tête
avancée (G = D) : flexion 7,95 cm, extension 15,95, abduction 7,40, rotation interne 15,95, externe 15,95 cm.
Prix payé côté colonne : les plateaux de r1–r4 sont à 0,66 cm sous la peau du dos au plus près (1,07 cm avant).

### 8.4 Rotation du cou en profil — angle de vue, pas un trou

**Mesure** : à chaque fond de course du cou, rotation comprise, chaque bille est dans sa coque à **0,026 cm** (le
jeu radial de 0,03 cm moins les facettes) et la membrure de la tête est dans la tête de Dummy 13 (contrôle de scène,
test `test_chaine_du_cou_continue`). La chaîne ne s'ouvre pas.

**Ce qu'on voyait** : la plaque blanche de l'étiquette « rotation 81,1° » était posée sur le cou, et la tête de Dummy
13 tournée de 81° se présente par sa tranche, sur une membrure de Ø 1,1 cm. Avec le cercle vide, la membrure se lit
de la rotule basse jusqu'à la tête (planche `profil-max-cou.png`, corps de droite) ; la pose reste la rotation à fond
(81,1°), aucun gros plan.

### 8.5 Contrôles après correction

`python build.py` → **SUCCÈS en 619,1 s, 0 erreur** (219 tests, Blender compris, `main` à jour avec #14), dont :

```
[OK ] A4_cou 6. pivots du cou sur l'axe du cou mesuré ; regard au repos inchangé (direction, hauteur)
[OK ] B2_epaule 5bis. rotation interne : membre / tronc >= 0.42 cm (FR3DV2-6) ; rotation externe et membre / tête sans contact (scène)
        L : rotation interne 61.969° -> membre / tronc 0.42 cm (0.0026 H) (D13_upper_arm.L / D13_chest) ; rotation externe 91.969° -> 0.83 cm (0.0052 H)
```

Géométrie corrigée : `b97434a` ; planches refaites aux règles de #14 : le commit de fusion qui suit.
