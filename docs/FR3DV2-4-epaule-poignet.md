# FR3DV2-4 — étape 3 : l'épaule (B2) et le poignet (B4)

Branche `fr3dv2-4-epaule-poignet`, partie de `main = 22cf047` (coude B3 et longueurs livrés, non refaits). Tous les
chiffres sortent de deux sources, produites par des scripts du dépôt :

- **`python build.py`** — butées mesurées sur les maillages des modules (`fr3d.checks.amplitudes`, dichotomie
  0,1°), jeux, degrés de liberté, coude B3 ; contrôles `B2_epaule …` et `B4_poignet …` ;
- **`fr3d/articulations/mesures_b2_b4.json`** — l'ossature entière de Dummy 13 avec B2, B3 et B4, posée à chaque
  butée et mesurée os contre os (`fr3d/blender/scene_epaule_poignet.py`, arbres BVH).

Une valeur qui n'en sort pas est écrite « à mesurer ». H = 160,00 cm. G = gauche du personnage (+X), D = droite ;
le côté droit est le miroir exact du gauche (empreintes comparées pièce par pièce, contrôle du build).
Fiches des modules : `docs/modules/B2-epaule.md`, `docs/modules/B4-poignet.md`.

## En bref

- **Épaule** : une **rotule** (trois degrés de liberté) inversée et **ajourée** — bille fixe sur une tige qui
  vient de la clavicule, coque mobile sur le bras, percée de lumières. **Quatre amplitudes sur cinq atteintes**
  (lever devant 182,0°, sur le côté 182,0°, en arrière 52,0°, rotation externe 92,0°), sans que la clavicule ait à
  participer.
- **Rotation interne : 62,0° au lieu de 70°.** Bras au corps, coude à 90°, l'avant-bras **touche l'abdomen de
  l'ossature à 64,7°** (mesuré dans la scène). La butée est posée juste avant : **à 62,0°, 0,42 cm de l'abdomen**.
  La mécanique sait faire 72° (mesuré, voir §1.5) ; c'est le corps qui arrête le bras. Information de conception.
- **Poignet** : un **croisillon** (deux degrés de liberté) ; les quatre amplitudes atteintes (flexion 81,9°,
  extension 72,0°, inclinaisons 22,1° et 32,1°).
- **Prono-supination dans l'avant-bras** : un **manchon tournant** sur un tourillon d'axe l'avant-bras, à mi-longueur
  (pronation 81,9°, supination 81,9°). **Le coude B3 reste une charnière à un degré de liberté** : angle de port
  **15,000°** en extension, prono-supination à fond comprise.
- **Aucun contact à fond de course** : à chaque butée, distances minimales au torse, à la tête et (poignet) à
  l'avant-bras toutes **strictement positives** (§1.2, §2.2).

## 1. L'épaule

### 1.1 Tableau de correspondance

Butées mesurées par `python build.py` sur les maillages du module (G et D), relues identiques dans la scène.
Flexion, extension et abduction coude tendu ; rotations bras au corps, **coude fléchi à 90°** (avant-bras en avant :
position clinique de mesure des rotations).

| mouvement | amplitude visée | mesurée G | mesurée D | écart | verdict |
|---|---:|---:|---:|---:|---|
| lever devant (flexion) | 180° | **182,0°** | 182,0° | +2,0° | atteint |
| en arrière (extension) | 50° | **52,0°** | 52,0° | +2,0° | atteint |
| sur le côté (abduction) | 180° | **182,0°** | 182,0° | +2,0° | atteint — **la rotule seule suffit**, la clavicule n'a pas à participer |
| rotation interne (coude 90°) | 70° | **62,0°** | 62,0° | **−8,0°** | **non atteint : le corps arrête le bras à 64,7°** (§1.5) |
| rotation externe (coude 90°) | 90° | **92,0°** | 92,0° | +2,0° | atteint |

Chaque butée est **propre** : le premier contact est une surface prévue pour ça (dernière colonne du §1.2) ; les
butées sont posées 2° au-delà de la valeur visée pour qu'elle soit atteinte malgré les facettes.

### 1.2 Distances minimales à chaque butée (scène, os contre os)

Membre = bras de Dummy 13 coupé + toutes les pièces mobiles de B2, B3 et B4 + avant-bras et main ; torse = poitrine,
abdomen, taille, bassin de Dummy 13 ; tête = tête et cou. Valeurs G et D identiques à 0,002 cm près (miroir).

| mouvement | côté | butée | membre / torse | membre / tête | membre / clavicule | le membre touche le corps à | butée = contact de |
|---|---|---:|---:|---:|---:|---:|---|
| lever devant | G | 182,0° | 2,54 cm (0,0159 H) | 7,43 cm (0,0465 H) | 0,85 cm (0,0053 H) | aucun contact jusqu'à 242° | `fut_humerus` / `butee_flexion` |
| lever devant | D | 182,0° | 2,54 cm (0,0159 H) | 7,43 cm (0,0465 H) | 0,85 cm (0,0053 H) | aucun contact jusqu'à 242° | idem |
| en arrière | G | 52,0° | 2,15 cm (0,0134 H) | 8,78 cm (0,0549 H) | 0,57 cm (0,0036 H) | aucun contact jusqu'à 112° | `fut_humerus` / `butee_extension` |
| en arrière | D | 52,0° | 2,15 cm (0,0134 H) | 8,78 cm (0,0549 H) | 0,57 cm (0,0036 H) | aucun contact jusqu'à 112° | idem |
| sur le côté | G | 182,0° | 2,56 cm (0,0160 H) | 6,91 cm (0,0432 H) | 0,87 cm (0,0054 H) | 202,4° | `cuvette_calotte` / `tige` |
| sur le côté | D | 182,0° | 2,56 cm (0,0160 H) | 6,91 cm (0,0432 H) | 0,87 cm (0,0054 H) | 201,6° | idem |
| rotation interne | G | 62,0° | **0,42 cm (0,0026 H)** | 8,69 cm (0,0543 H) | 0,54 cm (0,0034 H) | **64,7°** (avant-bras / abdomen) | `cuvette_bande_avant` / `tige` |
| rotation interne | D | 62,0° | **0,42 cm (0,0026 H)** | 8,69 cm (0,0543 H) | 0,54 cm (0,0034 H) | **64,7°** | idem |
| rotation externe | G | 92,0° | 0,83 cm (0,0052 H) | 8,69 cm (0,0543 H) | 0,54 cm (0,0034 H) | aucun contact jusqu'à 152° | `cuvette_bande_arriere` / `tige` |
| rotation externe | D | 92,0° | 0,83 cm (0,0052 H) | 8,69 cm (0,0543 H) | 0,54 cm (0,0034 H) | aucun contact jusqu'à 152° | idem |

« Le membre touche le corps à » : on continue le mouvement au-delà de la butée, pièces internes de l'articulation
ignorées, jusqu'au premier contact du membre avec le corps (torse, tête, clavicule, bassin, jambes, autre bras ;
balayage 2°, dichotomie 0,05°). Au repos : membre / torse 2,10 cm, membre / tête 9,05 cm, membre / clavicule 0,54 cm.

### 1.3 Paramètres nommés (`fr3d/articulations/b2_epaule.py`, `Parametres`)

| paramètre | valeur | unité |
|---|---:|---|
| `rayon_rotule` | 2,0 (bille Ø 4,0) | cm |
| `jeu_radial` (bille / coque) | 0,03 (0,3 mm) | cm |
| `epaisseur_cuvette` | 0,6 → coque Ø 5,26 (bras de la silhouette : 7,15 de profondeur) | cm |
| `rayon_tige` | 0,6 (Ø 12 mm) | cm |
| `jeu_lumiere` (tige / paroi de lumière, au rayon intérieur) | 0,05 (0,5 mm) | cm |
| `demi_angle_meridien_deg` (lumière d'abduction) | 30 | ° |
| `colatitude_disque_deg` (disque polaire ouvert) | 42 | ° |
| `butee_flexion_deg` / `butee_abduction_deg` | 182 / 182 | ° |
| `butee_extension_deg` | 52 | ° |
| `butee_rotation_interne_deg` / `butee_rotation_externe_deg` | **62** / 92 | ° |
| `rayon_fut` (fût du bras) | 0,9 | cm |
| `distance_butees` / `rayon_butee` / `rayon_bras_butee` | 5,0 / 0,5 / 0,4 | cm |
| `pas_coque_deg` / `segments` | 3 / 48 | ° / — |
| `ANGLE_MAX_DEG` (recherche des butées au-delà de 180°) / `PRECISION_AMPLITUDE_DEG` | 200 / 0,1 | ° |

Dérivés (calculés, pas réglés) : rayon intérieur 2,03 ; extérieur 2,63 ; lumière équatoriale de colatitude
71,3° à 109,2° ; rotation externe arrêtée par la face à 70,8° d'azimut, interne à 259,2°.

### 1.4 Contrôles automatiques — un par exigence, et la preuve du rouge

`python build.py` (contrôles `B2_epaule 1.` à `5.`) ; tests `tests/test_epaule_poignet.py`, chacun accompagné d'un
test qui **échoue sans le correctif** :

| # | exigence | mesuré | le test échoue sur |
|---|---|---|---|
| 1 | rotule à trois DDL, bille retenue | trois axes de rotation libres (X, Y, Z, butées ci-dessus) ; six translations bloquées à 0,028–0,041 cm | une cuvette réduite à ses pièces hautes : translation +Z libre (« la bille n'est pas retenue ») ; une charnière : rotations Y et Z bloquées |
| 2 | butées propres, mesurées, à l'amplitude visée — ou juste avant le corps | tableau §1.1 ; rotation interne : écart accepté **seulement** parce que la scène mesure le contact du corps à 64,7° < 70° et que la butée est à moins de 5° avant | sans butée de flexion : « aucune butée jusqu'à 200° » ; cuvette sans lumière d'abduction : butée < 150° ; rotation interne sans la mesure du corps, ou posée 10° trop tôt : écart refusé |
| 3 | jeu bille / coque constant, jamais nul | 0,0271–0,0276 cm (à 0, mi-course et butée de chaque mouvement) ; constant à 0,0101 cm près (deux flèches de corde) | `jeu_radial = 0` : « jeu bille / coque nul » |
| 4 | jeu tige / lumière jamais nul | au plus serré : abduction 0,0348 cm, rotation interne 0,0399 cm, rotation externe 0,0399 cm (de 0° à 1° de la butée, tous les 15°) ; seuil : deux flèches de corde de la tige, 0,0103 cm | `jeu_lumiere = 0` : « jeu tige / lumière nul » |
| 5 | aucun contact à fond de course (scène) | §1.2 : toutes les distances > 0 ; le corps n'arrête jamais le bras avant la butée | un contact à la butée ; un contact du corps avant la butée ; une scène posée ailleurs qu'à la butée mesurée |

**Preuve du rouge sur la scène elle-même.** Avec la première version (butée de rotation interne à 72°), la scène a
mesuré le contact et `python build.py --sans-blender` est sorti en **ÉCHEC, 7 erreurs**, dont :

```
[ÉCHEC] B2_epaule 5. aucun contact à fond de course : membre / torse, membre / tête (scène)
        - scène : épaule L rotation_interne : contact membre / torse à la butée
        - scène : épaule R rotation_interne : contact membre / torse à la butée
        - L rotation_interne : contact membre / torse à la butée (-1.0)
        - L rotation_interne : le membre touche le corps à 64.69°, avant la butée 71.906°
```

C'est ce rouge qui a fait poser la butée à 62°.

### 1.5 Ce que la rotation interne demande (décision proposée)

La rotule tient mécaniquement 72° (première version, butée mesurée 71,9°). Ce qui arrête le bras, bras au corps et
coude à 90°, c'est l'avant-bras de Dummy 13 contre son abdomen (`D13_forearm / D13_abdomen`, 64,7°). Trois issues :

1. **garder 62°** (livré) : aucun contact, −8° sur la cible ;
2. **mesurer la rotation interne bras écarté** (position clinique à 90° d'abduction) : dans cette rotule, bras à
   90° d'abduction, la rotation axiale du bras est une rotation autour de la tige — elle n'a pas de butée propre
   aujourd'hui (à concevoir) ;
3. **remettre 72°** et accepter que le corps soit la butée (comme chez l'humain : la main vient sur le ventre) —
   refusé par la règle « aucun contact à fond de course ».

Recommandation : 1, en attendant la cage (D2) et les coques, qui changeront de toute façon la distance au ventre.

## 2. Le poignet et la prono-supination

### 2.1 Tableau de correspondance

Butées mesurées par `python build.py` sur les maillages du module, identiques G et D. Prono-supination : rotation
du `radius` (et de tout ce qui est en dessous) autour de l'axe de l'avant-bras.

| mouvement | amplitude visée | mesurée G | mesurée D | écart | verdict |
|---|---:|---:|---:|---:|---|
| flexion | 80° | **81,9°** | 81,9° | +1,9° | atteint |
| extension | 70° | **72,0°** | 72,0° | +2,0° | atteint |
| inclinaison côté pouce (radiale) | 20° | **22,1°** | 22,1° | +2,1° | atteint |
| inclinaison côté auriculaire (cubitale) | 30° | **32,1°** | 32,1° | +2,1° | atteint |
| pronation (dans l'avant-bras) | 80° | **81,9°** | 81,9° | +1,9° | atteint |
| supination (dans l'avant-bras) | 80° | **81,9°** | 81,9° | +1,9° | atteint |

### 2.2 Distances minimales à chaque butée (scène ; épaule au repos, coude à 90°)

Main = main de Dummy 13 (coupée) + `col_main` + `fut_main` ; avant-bras = tout ce qui ne bouge pas dans le mouvement
(avant-bras de Dummy 13, pièces de B3, de B4 portées par l'avant-bras et — sauf en prono-supination — par le
radius). Le contact de conception qui fait la butée est nommé à part. G = D.

| mouvement | butée | main / avant-bras | membre / corps | butée = contact de |
|---|---:|---:|---:|---|
| flexion | 81,9° | 1,08 cm (0,0068 H) | 0,54 cm (0,0034 H) | `bras_main_palmaire` et `pont_main` / `butee_flexion` |
| extension | 72,0° | 1,08 cm (0,0068 H) | 0,54 cm (0,0034 H) | `bras_main_dorsal` et `pont_main` / `butee_extension` |
| inclinaison radiale | 22,1° | 0,91 cm (0,0057 H) | 0,54 cm (0,0034 H) | `pont_main` / `ergot_radial` |
| inclinaison cubitale | 32,1° | 0,66 cm (0,0041 H) | 0,54 cm (0,0034 H) | `pont_main` / `ergot_cubital` |
| pronation | 81,9° | 8,57 cm (0,0536 H) | 0,54 cm (0,0034 H) | `ergot` / `secteur_butee` |
| supination | 81,9° | 8,57 cm (0,0536 H) | 0,54 cm (0,0034 H) | `ergot` / `secteur_butee` |

« Membre / corps » 0,54 cm : la coque de l'épaule contre le moignon de clavicule de Dummy 13, épaule au repos — le
poignet ne s'approche jamais du corps dans ces poses.

### 2.3 Comment la prono-supination est faite, et la preuve que B3 est intact

**Manchon tournant dédié, d'axe l'axe de l'avant-bras**, à 11,6–16,2 cm du centre du coude : tourillon (os
`avant_bras`, celui de B3) ; manchon (nouvel os `radius`) pris entre deux collerettes ; ergot sur secteur de butée.
Le coude B3 n'est pas modifié (aucune ligne de `b3_coude.py` changée) et les contrôles le prouvent sur la géométrie :

| preuve | mesuré | tolérance |
|---|---|---|
| la prono-supination n'entraîne aucun os de B3 | os entraînés : `radius`, `carpe`, `main` | aucun de `humerus`, `avant_bras` |
| angle de port sur les fûts de B3, extension (module) | **15,000°** | 15° ± 0,5° |
| angle de port dans la scène, extension / pronation à fond / supination à fond | **15,0° / 15,0° / 15,0°** (G et D) | 15° ± 0,5° |
| un seul DDL au coude, tenon de B3 + pièces de B4 portées par l'avant-bras | rotation autour de l'axe de B3 libre ; bascules bloquées à 1,39°, translations à 0,049 cm | 5 mouvements bloqués |
| le tenon de B3 ne pivote pas autour de l'axe de l'avant-bras | bloqué à 1,41° | bloqué |
| aucune pièce de B4 ne touche l'humérus sur la flexion du coude 0 → 145° | aucun contact | aucun |

Le test qui échoue sans le correctif : un coude « assez lâche pour laisser l'avant-bras pivoter » (jeu radial 5 mm,
axial 6 mm) → « le coude pivote autour de l'axe de l'avant-bras » ; une prono-supination qui entraîne l'os
`avant_bras` → « la prono-supination entraîne … (os du coude) ».

### 2.4 Paramètres nommés (`fr3d/articulations/b4_poignet.py`, `Parametres`)

| paramètre | valeur | unité |
|---|---:|---|
| `rayon_axe` (tourillons du croisillon) / `jeu_radial` / `jeu_axial` | 0,3 / 0,03 / 0,05 | cm |
| `j0_v`, `epaisseur_joue`, `rayon_joue_v` (chape du radius ; largeur 4,2 < poignet 5,44) | 1,6 / 0,5 / 0,75 | cm |
| `j0_w`, `epaisseur_joue_w`, `rayon_joue_w` (chape de la main) | 0,9 / 0,45 / 0,7 | cm |
| `distance_butees` / `rayon_butee` (barres de flexion / extension) | 2,0 / 0,3 | cm |
| `butee_flexion_deg` / `butee_extension_deg` | 82 / 72 | ° |
| `butee_radiale_deg` / `butee_cubitale_deg` | 22 / 32 | ° |
| `rayon_tourillon` (prono-supination) / `rayon_manchon` | 0,6 / 1,1 | cm |
| `secteur_rayons` / `ergot_rayons` / `rayon_ergot` | 1,15–1,8 / 0,9–1,6 / 0,3 | cm |
| `butee_pronation_deg` / `butee_supination_deg` | 82 / 82 | ° |
| `COUPE_AVANT_BRAS_S` (membrure de Dummy 13 retirée en dessous) | 11,0 | cm |

### 2.5 Contrôles automatiques et preuve du rouge

| # | exigence | mesuré | le test échoue sur |
|---|---|---|---|
| 1 | croisillon : deux DDL, un par étage | croisillon + main / radius : seule la rotation autour de *v* est libre (bascules 0,81°, translations 0,049 cm) ; main / croisillon : seule la rotation autour de *w* (bascules 1,27°) | une rotule (hanche C1) : « plus d'un degré de liberté » |
| 2 | butées propres | §2.1 | sans ergot : pronation libre jusqu'à 180° ; sans barre de flexion : butée > 85° ou absente |
| 3 | jeux jamais nuls, radiaux constants | tourillons / joues 0,0300–0,0318 cm (radial), moyeux / joues 0,0500 cm (axial), tourillon / manchon 0,0300–0,0336 cm, collerettes / manchon 0,0500 cm ; constance à 0,0042 cm | `jeu_radial = 0` : « jeu nul » |
| 4 | B3 intact | §2.3 | coude lâche ; prono-supination qui entraîne l'avant-bras |
| 5 | aucun contact à fond de course | §2.2 | un contact main / avant-bras à la butée |

## 3. Planches

`content/rendus/FR3DV2-4-passe-3/` (128 échantillons, `rendus.yaml`) : `face-max-epaule.png`,
`trois-quarts-max-epaule.png`, `profil-max-epaule.png`, `face-max-poignet.png`, `trois-quarts-max-poignet.png`,
`profil-max-poignet.png` — 2 880 px, trois corps entiers par planche, une position extrême par bras ; articulation
posée entourée d'un cercle **vide** ; chaque amplitude dans sa propre étiquette (« G flexion 81,9° »), posée hors de
la figure et des cercles et reliée au cercle par un trait fin qui s'arrête à son bord. Ce trait reste court : au plus
la moitié de la distance entre le cercle et le bord du cadre, et jamais à travers le tronc (bassin compris) ni une
cuisse. Faute de place du côté libre, l'étiquette passe au-dessus ou au-dessous ; en dernier recours, elle s'écrit
sur deux lignes. Un cercle ne dépasse pas 1,6 × le rayon nominal. Deux articulations à moins d'un diamètre l'une de
l'autre partagent un cercle, avec deux traits et deux étiquettes (G, D) ; plus loin, chacune a son cercle, réduit
juste assez pour ne pas toucher l'autre. Le manchon de
prono-supination, le croisillon et la rotule sont désignés par une flèche ; aucune coque, aucun gros plan. La
silhouette n'est pas montrée : elle est en A-pose, ses bras auraient brouillé la lecture des bras posés.

Mise en page contrôlée (retour de Tony, 2026-12-07 : « un texte avec un fond blanc écrit par-dessus, je ne vois pas
les poignets ») : le script relève chaque cercle, chaque boîte de texte et chaque plaque opaque dans
`mise_en_page.json` ; `tests/test_planches_etiquettes.py` (via `fr3d/render/mise_en_page.py`) refuse un texte ou
une plaque qui touche le disque d'un cercle (marge 0), deux boîtes qui se chevauchent, une boîte hors du cadre, un
cercle de plus de 1,6 × le rayon nominal, un trait plus long que la moitié de la distance cercle → bord du cadre ou
qui traverse le tronc ou une cuisse (enveloppes convexes projetées des pièces `chest`, `waist`, `hips`, `hip`,
`thigh` ; la partie du trait dans le cercle désigné ne compte pas), et une mise en page qui ne vient pas du même
passage que les PNG. Le script de rendu applique le même contrôle avant chaque rendu. Sur la première mise en page
(valeurs dans les cercles), le contrôle relevait 67 erreurs ; sur la deuxième (cercles vides, mais un cercle
fusionné qui entourait le buste), les deux contrôles ajoutés en relevaient 13 (7 cercles trop grands, 6 traits à
travers le tronc).

Tout rejouer :

```
blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/scene_epaule_poignet.py -- \
    --refs <références Dummy 13> --bundle <human_base_meshes_bundle.blend> \
    --sortie out/epaule_poignet/scene.blend --mesures fr3d/articulations/mesures_b2_b4.json
blender -b out/epaule_poignet/scene.blend --python-exit-code 1 --python fr3d/blender/rendu_epaule_poignet.py -- \
    --dossier content/rendus/FR3DV2-4-passe-3 --echantillons 128
python build.py
```

## 4. Ce qui reste ouvert

- **Rotation interne 62° au lieu de 70°** (§1.5) : à trancher.
- **Rotation axiale bras écarté** : bras à 90° d'abduction, la rotation axiale du bras tourne autour de la tige et
  n'a pas de butée propre — à concevoir si on la veut bornée (à mesurer).
- **Mouvements combinés** (lever devant puis tourner, etc.) : non mesurés ; seuls les mouvements élémentaires le sont.
- **Clavicule / omoplate (B1)** : non construite ; elle n'a pas été nécessaire pour l'abduction.
- **Coques** : aucune ; les distances au torse sont celles de l'ossature nue (0,42 cm en rotation interne : une coque
  de ventre les consommera).
- Le jeu au repos poignet / cuisse n'est pas re-mesuré poignet en butée bras le long du corps (les poses du
  poignet sont prises coude à 90°) : à mesurer si utile.

Attribution : ossature Dummy 13 © 2024 Gabriel Rosiak (soozafone, Lucky 13 Toys), CC BY 4.0 — déshabillée, pièce
d'épaule et clip de coude retirés, clavicule, bras, avant-bras et main coupés, réglée et recolorée ; silhouette
Human Base Meshes v1.4.1, Blender Foundation, CC0.
