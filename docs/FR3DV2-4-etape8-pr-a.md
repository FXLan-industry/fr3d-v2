# FR3DV2-4 — étape 8, PR A : contrôles d'abord, ligne de base figée

Branche `fr3dv2-4-etape8-pra`, partie de `origin/main = 5c91e7a` (PR #18, B5 fusionnée). H = 160,00 cm.

L'étape 8 est découpée en trois PR (critique de l'étape 8, objection de fond acceptée) : **PR A** (cette PR : les
contrôles et la ligne de base, aucun chiffre ne bouge), PR B (remontée de B5 dans les scènes), PR C (synthèse pour
FR3DV2-24, passe 9, planche d'ensemble).

**Règle de la PR : aucun chiffre mesuré ne bouge, sauf un, déclaré** — l'annulaire droit de B5 en flexion MCP
(§ 3). C'est contrôlé, pas affirmé : le build compare chaque artefact à sa copie de `5c91e7a` feuille par feuille
(§ 6), et seuls les champs ajoutés (qui ne mesurent rien) et les quatre feuilles de l'annulaire passent.

Commande : `python build.py` (Blender compris) et `python build.py --sans-blender` (CI). Nouveaux contrôles :
`étape 8 — 1.` à `étape 8 — 6.` (fonction `controles_etape8` de `build.py`) ; code : `fr3d/checks/ossature.py`,
`fr3d/render/vues.py` ; tests : `tests/test_etape8.py` (chaque contrôle y a son rouge).

## 1. `ossature.main` et `ossature.droite` dans chaque artefact

Chaque scène écrit dans son artefact la main qu'elle a **effectivement** montée — relevée sur les noms de ses
éléments (`fr3d.checks.ossature.main_montee` : `FR2_sq_main_*` -> `b5`, `D13_hand.*` -> `dummy13`, les deux -> erreur)
— et la façon dont elle pose le côté droit de Dummy 13 (`copie` ou `miroir`, § 3), et son statut (`vivante` ou
`historique`). Le build compare à la table `fr3d.checks.ossature.SCENES`, qui dit ce que chaque scène DOIT monter
aujourd'hui. Trois cas sont rouges :

- un artefact produit avant le champ (avant `5c91e7a`) : « champ ossature.main absent » ;
- une scène rejouée avec l'ancienne main : la valeur relevée diffère de la table ;
- une scène **pas rejouée** après un changement de la table : la PR B passera les scènes vivantes à `b5` ; leurs
  artefacts resteront rouges tant qu'elles ne seront pas rejouées.

**Preuve du rouge** — le contrôle lancé sur les sept artefacts tels qu'à `5c91e7a` (copies de la ligne de base,
octet pour octet `git show 5c91e7a:<chemin>`) : 14 erreurs, deux par artefact, par exemple
`fr3d/articulations/mesures_b5.json : champ ossature.main absent (artefact produit avant 5c91e7a, ou scène non
rejouée) ; attendu « b5 »` (test `test_rouge_sur_les_artefacts_d_avant_5c91e7a` ; les deux autres rouges :
`test_rouge_scene_rejouee_avec_l_ancienne_main`, `test_rouge_table_changee_scene_non_rejouee`).

## 2. Matrice de caméra dans l'artefact, contrôle de vue sur toutes les planches

Chaque caméra de planche écrit désormais dans l'artefact de sa scène sa **vue demandée** et sa **matrice monde**
(`fr3d.blender.exploration_dummy13.releve_camera`, appelé par toutes les fonctions de caméra des scènes). Le contrôle
`fr3d/render/vues.py` dit, pour **chaque planche publiée de chaque passe** (57 planches, 11 passes) :

- **quelle caméra** : l'objet qui l'a rendue (table `vues.CAMERAS`, tirée du script de rendu de la passe) et sa matrice
  — **relevée** dans l'artefact pour les sept scènes rejouées ici (43 planches), **reconstruite** pour les deux
  scènes qui ne versionnent pas leurs caméras (l'exploration FR3DV2-15 et `planche_hanche.py`, passe 5 : 14 planches)
  par la règle commune de
  toutes les caméras de planche (`d.to_track_quat("-Z", "Y")`, d = `VUES[vue]`), vérifiée égale à chaque matrice
  relevée (écart ≤ 2,2e-7) ;
- **quelle vue elle voit, mesurée** sur la matrice : azimut de la caméra autour du personnage (0° = devant lui, il
  regarde −Y ; +90° = à sa gauche, +X), et de quel côté de l'image tombe sa gauche ;
- **quelle vue est déclarée** (champ `vue` du rendus.yaml, préfixe du fichier) ;
- **si la légende correspond** : vues citées par la légende du rendus.yaml (« de face », « de dos », « de profil »,
  « trois-quarts », « côté gauche / droit » ; « face à face » n'est pas une vue), par la ligne « Vue … » écrite sur
  l'image (`mise_en_page.json`), et la position des étiquettes **G** et **D** relevée au rendu.

### La planche du poing : c'est la légende qui est juste, la caméra aussi

`FR3DV2-4-passe-8/face-max-poing.png` — sortie du contrôle :

    FR3DV2-4-passe-8/face-max-poing.png : caméra REF_camera_poing_face (relevée ; = reconstruction à 0.0e+00 près),
    visée [-0.0, 1.0, 0.0] -> vue mesurée face (azimut 0.0°), gauche du personnage à droite de l'image ; déclarée
    face ; légende : aucune vue citée ; image : « Vue de face » ; image : G à droite de D (x 1700 / 1180 px) -> OK

Ce qui a tranché, par la mesure :

1. la caméra relevée `REF_camera_poing_face` vise **(0, 1, 0)** : elle est en −Y, devant le personnage (qui regarde
   −Y), azimut **0°** ;
2. sa droite d'image est +X, la gauche du personnage : **G doit tomber à droite de l'image** — et sur la planche
   rendue, l'étiquette G désigne un cercle à x = 1 700 px, D à x = 1 180 px (relevé au rendu, `mise_en_page.json`).
   Vue de dos, G serait à gauche.

La légende « Vue de face » est donc juste et la caméra aussi : **rien à corriger** sur cette planche. L'impression de
dos venait du poing lui-même (bras écartés de 20°, paume tournée vers la cuisse, doigts repliés dans le plan de
l'image : on voit le dos des doigts). Le même contrôle passe sur les 56 autres planches ; aucune légende ni caméra
fausse n'a été trouvée.

**Preuve du rouge** : la même planche avec la caméra de dos -> `vue mesurée « dos » (azimut -180.0°) ≠ vue déclarée
« face »` ; avec une légende « vue de dos » -> `la légende cite « dos », la caméra voit « face »` ; étiquettes G / D
inversées -> `étiquette G à gauche de D sur l'image` (tests `test_rouge_camera_de_dos_legende_de_face`,
`test_rouge_legende_qui_cite_une_autre_vue`, `test_rouge_etiquettes_g_d_inversees`).

Premier passage du contrôle, rouge corrigé dans le contrôle : sur la passe 7 (orteils), les étiquettes G et D
désignent **le même cercle** (x = 1 771 px) : la comparaison des x n'y dit rien. Le contrôle l'écrit « non concluant »
au lieu d'échouer.

## 3. Symétrie miroir de B5, et l'annulaire asymétrique — le seul chiffre qui bouge

Contrôle `étape 8 — 3.` : chaque section de `mesures_b5.json` qui a un côté gauche et un droit (butées, dégagement,
jeu main–cuisse, poignet B4 avant / après, poing, pince, exclusions, B3 dans la scène pivot) est comparée feuille par
feuille, noms de pièces `.L` <-> `.R` compris. Tolérance : **2e-4 cm** — un float32 a un pas de 1,5e-5 cm à 160 cm du
sol et l'artefact arrondit à 1e-4 cm : deux calculs miroirs exacts peuvent différer d'un quantum d'arrondi, jamais de
deux. Ni zéro absolu, ni tolérance de complaisance.

**Preuve du rouge** — sur `mesures_b5.json` de `5c91e7a` :

    butees/B5_main/annulaire_mcp_flexion/distance_cm : G 0.3594 / D 0.2858 (écart 0.0736)
    butees/B5_main/annulaire_mcp_flexion/par_cible/corps/cm : G 0.3594 / D 0.2858 (écart 0.0736)
    degagement/B5_main/annulaire_mcp_flexion/H : G 0.00225 / D 0.00179 (écart 0.0005)
    degagement/B5_main/annulaire_mcp_flexion/cm : G 0.3594 / D 0.2858 (écart 0.0736)

Aucune autre des 958 mesures comparées ne diffère : l'écart est seul, et c'est une distance au **corps**
(`FR2_sq_main_annulaire_bout / D13_thigh`), pas une mesure interne à la main.

### Cause : la cuisse droite de Dummy 13 n'est pas le miroir de la gauche

Mesuré dans Blender, dans la scène des mains, annulaire à sa butée de flexion MCP (90,688°) :

| | écart de Hausdorff au miroir (cm) |
|---|---:|
| `FR2_sq_main_annulaire_bout` (B5) | **0,000000** |
| `FR2_sq_main_majeur_bout` (B5) | 0,000000 |
| toutes les pièces de A1 à C4 et de B5 (246 paires) | < 1e-5 |
| **`D13_thigh`** | **0,354505** |
| `D13_upper_arm` | 0,354505 |
| `D13_forearm` | 0,118168 |
| `D13_chest` / `D13_hips` / `D13_clavicle` (pièces centrales ou propres) | 0,0022 / 0,0016 / 0,0009 |

Dummy 13 imprime **deux fois la même pièce** pour la cuisse, le bras, l'avant-bras… et `d13.placements` pose la droite
par une rotation propre (« aucun miroir : la figurine utilise la même pièce à gauche et à droite »). Or la membrure de
cuisse (`frame-thigh-2x`) n'est pas symétrique dans son épaisseur (0,3 mm sur la pièce, 0,35 cm à 1,60 m) : la cuisse
droite n'est pas le miroir de la gauche. Le bout de l'annulaire est la seule pièce de B5 dont le point le plus proche
tombe sur cette zone.

**Preuve de la cause, par échange** : la main gauche mesurée contre le **miroir de la cuisse droite** donne
exactement **0,2858** (le chiffre de droite) ; la main droite contre le miroir de la cuisse gauche, exactement
**0,3594**. La main n'y est pour rien ; le calcul non plus.

### Correctif

La scène des mains pose désormais le côté droit de Dummy 13 **en miroir** du gauche (`scene_colonne_cou.elements(…,
droite="miroir")` : pour toute pièce dont les deux côtés viennent du même fichier, la droite est la gauche
transformée par la symétrie X = 0 — docs/CONVENTIONS.md § 2 : « le côté droit est construit par miroir du gauche,
jamais recopié »). Les mains de Dummy 13 (deux fichiers) ne changent pas. L'artefact l'écrit
(`ossature.droite = "miroir"`) et le build le contrôle (§ 1).

| | avant (5c91e7a) | après |
|---|---:|---:|
| annulaire D, flexion MCP, distance au corps (`FR2_sq_main_annulaire_bout.R / D13_thigh.R`) | **0,2858 cm** | **0,3594 cm** |
| annulaire G, flexion MCP, distance au corps (`… .L / D13_thigh.L`) | 0,3594 cm | 0,3594 cm (inchangé) |
| `degagement` H, D | 0,00179 | 0,00225 |

Quatre feuilles de `mesures_b5.json` bougent, toutes ce même chiffre (`butees/…/distance_cm`,
`butees/…/par_cible/corps/cm`, `degagement/…/cm`, `degagement/…/H`), déclarées dans `DELTAS_DECLARES`. La paire ne
change pas (`annulaire_bout / D13_thigh`, de chaque côté).

Symétrie rétablie — `étape 8 — 3.` sur l'artefact rejoué : 959 mesures comparées, **0 écart** > 2e-4 cm (butées 28,
butées détaillées 392, dégagement 280, jeu main–cuisse 8, poignet B4 avant 84 et après 84, poing 40, pince 12,
exclusions 30, angle de port de B3 dans la scène pivot 1) ; une paire ex aequo écrite (ci-dessous).

Pourquoi un seul chiffre bouge : avec une cuisse miroir, chaque mesure droite devient **exactement** la mesure gauche
correspondante ; une mesure droite qui égalait déjà la gauche ne bouge donc pas, et seules celles qui différaient
bougent — et le contrôle de symétrie n'en a trouvé qu'une. Le contrôle de ligne de base le confirme (§ 6).

**Ce que le correctif ne fait pas** : les autres scènes posent toujours le côté droit en `copie` (table `SCENES`).
Les passer en `miroir` ferait bouger des chiffres hors de B5 — l'artefact de l'étape 3 diffère déjà à gauche et à
droite (membre / torse au repos 2,1047 / 2,1029 cm ; flexion 2,5390 / 2,5387 ; extension 2,1515 / 2,1505 ; abduction
2,5632 / 2,5615), en partie à cause du bras de Dummy 13 (0,35 cm de Hausdorff) et en partie du torse, pièce centrale
non symétrique (0,0022 cm) qu'aucun miroir ne corrige. C'est à la PR B de le faire, en rejouant ces scènes, chaque delta
déclaré avec cette cause.

### Ex aequo

Le contrôle a aussi relevé une paire nommée différemment à gauche et à droite à **distance égale** : poignet B4 en
supination, main / avant-bras, `col_main / collerette_basse` à gauche contre `col_main / tourillon` à droite. Ce sont
deux pièces à la même distance, départagées par l'ordre de parcours de `scene_epaule_poignet.distance` (borne de
boîte, en float32). Le contrôle l'écrit « ex aequo » sans échouer ; la distance, elle, est comparée. Un départage
indépendant du côté est une dette pour la PR B.

## 4. Coût BVH mesuré sur une scène

Mesuré sur `scene_mains` (rejouée ici, Blender 4.5.9, compteurs `scene_epaule_poignet.COMPTEURS`, rapport
`out/scene_mains/cout_bvh.json`, non versionné : des durées ne se versionnent pas). La scène monte l'ossature entière
**avec B5 (605 éléments, 126 pièces de main par côté)** et, à part, **avec la main de Dummy 13 (355 éléments, 1 pièce
par côté)** : la même mesure faite avec les deux mains donne le surcoût de B5 sans extrapoler.

| | main de Dummy 13 | B5 | rapport |
|---|---:|---:|---:|
| **poignet B4 aux 6 butées × 2 côtés** (5 distances chacune), durée | 9,92 s | **14,09 s** | **× 1,42** |
| paires candidates (boîtes) | 58 704 | 365 704 | × 6,2 |
| paires testées au BVH | 580 | 600 | × 1,03 |
| sommets interrogés (`find_nearest`, borne haute) | 2 742 570 | 3 770 150 | × 1,37 |
| arbres BVH construits | 4 260 | 7 260 | × 1,70 |
| une pose : poser (BVH des 605 éléments) | 0,22 s | 0,21 s | |
| une pose : contacts main / corps (87 192 paires de boîtes, 0 au BVH) | — | 0,28 à 0,46 s | |
| un dégagement de butée (56 par scène) | — | 0,17 à 0,37 s | |
| **scène entière** | | **118 s** (120 s au mur) | |

Ce qui l'explique : les paires candidates sont multipliées par 6, mais la borne de boîte (`distance` trie les paires
par distance minimale de boîtes et s'arrête dès qu'une borne dépasse le meilleur) écarte presque tout : **20 paires de
plus au BVH sur 600**. Le coût réel vient des BVH reconstruits à chaque pose (+70 %), pas des paires.

**Projection sur les scènes que la PR B rejouera avec B5** (durées de ce rejeu, quatre scènes en parallèle) — borne
haute, comme si TOUT leur temps était du travail de main, × 1,42 :

| scène | aujourd'hui | borne haute avec B5 |
|---|---:|---:|
| `scene_jambes` | 445 s | 632 s |
| `scene_colonne_cou` | 425 s | 604 s |
| `scene_epaule_poignet` | 320 s | 454 s |
| `scene_orteils` | 40 s | 57 s |
| total en série / au mur en parallèle | 1 230 s / 445 s | 1 747 s / 632 s (10,5 min) |

**Verdict : acceptable.** La réalité sera sous la borne (la plupart des mesures de ces scènes ne touchent pas la
main). Point à surveiller en PR B : les balayages de première collision de `scene_epaule_poignet` reconstruisent le BVH
du membre à chaque pas ; avec 126 pièces de plus, compter ~ 40 ms de plus par pas (605 BVH en 0,21 s).

## 5. `scene_coude` et `scene_longueurs` : scènes historiques, gelées

Elles montent l'avant-bras et la main de Dummy 13 **en un bloc rigide, sans B4**, et prennent le poignet sur le repère
`cuvette` de la main de Dummy 13 (`scene_coude.monter` ; `scene_longueurs` passe par lui) : y monter B5 obligerait à y
ajouter B4, c'est-à-dire refaire `scene_epaule_poignet`. Elles sont donc **gelées comme historiques** :

- statut écrit dans la table (`SCENES`, `statut: historique`), dans leur artefact (`ossature.statut_scene`,
  `ossature.historique`) et en tête des deux scripts, qui **refusent de tourner** sans `--rejouer-historique` ;
- rejouées **une dernière fois** ici, pour y écrire leur déclaration et la matrice de leurs caméras — aucun chiffre n'a
  bougé (ligne de base, § 6) — puis gelées par empreinte (`GELES`, sha256 du texte, fins de ligne normalisées) : le
  contrôle `étape 8 — 5.` échoue si leur artefact change ;
- **ce qu'elles possèdent encore est rapatrié dans la scène pivot** (`scene_mains`, qui monte l'ossature par
  `scene_colonne_cou.elements`) : l'**angle de port de B3** mesuré sur ses fûts, bras pendants
  (`b3_scene_pivot`, contrôle `étape 8 — 5bis.` : 15° ± 0,5° et égal à la scène historique au 1e-3° près), et le **jeu
  main–hanche** (`repos.jeu_main_cuisse`, « avant » avec la main de Dummy 13 : la paire de l'étape 4) ;
- l'**ancre de non-régression `B5 8`** est préservée : elle lit toujours `mesures_b3_coude.json`, gelé, et la mesure
  « avant » de la scène pivot le reproduit (3,4416 cm des deux côtés).

Valeurs (artefacts rejoués) : angle de port de B3 dans la scène pivot **15,0° / 15,0°** (G / D), scène historique
15,0° / 15,0° ; jeu main–hanche « avant » 3,4416 / 3,4416 cm (`D13_hand / D13_thigh`), « après » (B5) 7,9311 / 7,9311
cm (`pouce_mcp_joue_r / D13_thigh`). Durées du dernier rejeu : `scene_coude` 35 s, `scene_longueurs` 35 s.

## 6. Ligne de base figée au SHA `5c91e7a`

`fr3d/ligne_de_base/5c91e7a/` : les sept artefacts de scène tels qu'à `5c91e7a`, octet pour octet (`git show`), avec
`SHA256SUMS` (empreinte, chemin d'origine, blob git). La PR B comparera avant / après dans la même scène contre ces
copies, et chaque delta portera sa cause (paire -> paire).

Contrôle `étape 8 — 6.` (`fr3d.checks.ossature.ecarts_ligne_de_base`) : chaque artefact courant est comparé à sa copie
feuille par feuille, **exactement** (même scène, mêmes arrondis). Passent seulement : les champs ajoutés qui ne
mesurent rien (`AJOUTS` : déclaration de l'ossature, vue et matrice des caméras, `b3_scene_pivot`) et les écarts
déclarés (`DELTAS_DECLARES` : l'annulaire, avant -> après, avec sa cause). Un écart déclaré mais non constaté est
aussi une erreur.

Sortie, après le rejeu des sept scènes (`scene_coude` et `scene_longueurs` comprises) :

    mesures_b3_coude.json   : 55 champs ajoutés, 0 écart déclaré, 0 non déclaré
    mesures_longueurs.json  : 38 champs ajoutés, 0 écart déclaré, 0 non déclaré
    mesures_b2_b4.json      : 105 champs ajoutés, 0 écart déclaré, 0 non déclaré
    mesures_a1_a4.json      : 105 champs ajoutés, 0 écart déclaré, 0 non déclaré
    mesures_c1_c3.json      : 258 champs ajoutés, 0 écart déclaré, 0 non déclaré
    mesures_c4.json         : 71 champs ajoutés, 0 écart déclaré, 0 non déclaré
    mesures_b5.json         : 124 champs ajoutés, 4 écarts déclarés (l'annulaire), 0 non déclaré

Les sept scènes reproduisent leur artefact au dernier chiffre près : la ligne de base est rejouable.

**Preuve du rouge** : un chiffre déplacé de 0,01 cm (majeur MCP, gauche) -> `butees/B5_main/L/majeur_mcp_flexion/
distance_cm : 0.2467 -> 0.2567 (écart non déclaré à la ligne de base 5c91e7a)` (test `test_rouge_chiffre_non_declare`).

## 7. Commandes

Rejouer une scène vivante (ici les sept, en parallèle, `scene_mains` après `scene_epaule_poignet` dont elle lit
l'artefact) :

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/scene_mains.py -- \
        --refs C:/Sessions/_refs/fr3dv2-dummy13 --bundle <dossier>/human_base_meshes_bundle.blend \
        --sortie out/scene_mains/scene.blend --mesures fr3d/articulations/mesures_b5.json

Une scène historique exige en plus `--rejouer-historique` (et son artefact gelé change d'empreinte : c'est voulu).
Durées de ce rejeu : `scene_coude` 35 s, `scene_longueurs` 35 s, `scene_orteils` 40 s, `scene_mains` 120 s,
`scene_epaule_poignet` 320 s, `scene_colonne_cou` 425 s, `scene_jambes` 445 s.

Contrôles : `python build.py` (Blender compris) et `python build.py --sans-blender`.

## 8. Pour la PR B

- passer les scènes vivantes à `main: b5` (et `droite: miroir`) dans `SCENES` : leurs artefacts sont rouges jusqu'au
  rejeu ; chaque chiffre qui bouge s'ajoute à `DELTAS_DECLARES` avec sa cause (paire -> paire, main ou miroir) ;
- départager les paires ex aequo indépendamment du côté (§ 3) ;
- coût : § 4.
