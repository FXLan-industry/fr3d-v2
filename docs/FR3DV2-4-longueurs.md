# FR3DV2-4 — étape 2 : les longueurs (centre de hanche mesuré, fémur corrigé)

Branche `fr3dv2-4-longueurs`, partie de `main = be260b3` (coude B3 livré, non refait). Tous les chiffres
sortent de deux artefacts versionnés, produits par des scripts du dépôt :

- **`fr3d/exploration/mesures_silhouette.json`** — repères de la silhouette mesurés sur ses sommets
  (`fr3d/blender/exploration_dummy13.py` puis `python -m fr3d.exploration.table … --versionner`) ;
- **`fr3d/exploration/mesures_longueurs.json`** — l'ossature montée avant / après, mesurée sur les
  maillages posés (`fr3d/blender/scene_longueurs.py`).

`python build.py` les contrôle (`longueurs 1.` à `7.`). Une valeur qui n'en sort pas est écrite « à mesurer ».
Fractions de H : H = 160,00 cm. Écart = ossature − silhouette (positif = l'ossature est plus haute).

## En bref

| | avant (passe 3) | après | silhouette | écart après |
|---|---:|---:|---:|---:|
| centre de hanche (hauteur) | 84,59 cm (0,5287 H) | **81,14 cm (0,5071 H)** | **81,14 cm (0,5071 H)** | +0,0001 cm |
| fémur (hanche → genou) | 42,59 cm (0,2662 H) | **39,13 cm (0,2446 H)** | 39,14 cm (0,2446 H) | −0,0038 cm |
| tibia (genou → cheville) | 33,73 cm (0,2108 H) | 33,73 cm | 33,75 cm | inchangé |
| colonne lombaire (hanche → torse) | 24,36 cm | **27,81 cm** | — | elle absorbe +3,45 cm |
| genou | 42,004 cm | 42,004 cm | 42,000 cm | **+0,04 mm** |
| cheville | 8,272 cm | 8,272 cm | 8,250 cm | **+0,22 mm** |
| hauteur totale | 160,00 cm | 160,00 cm | 160,00 cm | — |
| jeu main–hanche os contre os (coude B3) | 3,28 cm | **2,98 cm** | — | ≥ 2 cm, tenu |

- **Le centre de hanche est mesuré** sur la silhouette : **81,14 cm = 0,5071 H**, abscisse **9,26 cm (G) /
  9,23 cm (D) = 0,058 H** du plan sagittal. Le code utilisait **84,59 cm** (référence Drillis & Contini) :
  la hanche était **3,45 cm trop haute** ; abscisse du code 9,45 cm : **0,19 / 0,22 cm trop large** (non
  corrigée, §1.4).
- **Le fémur est corrigé** de **−3,454 cm (−0,0216 H)** — paramètre `CORRECTION_FEMUR_CM_160` : hanche
  et genou tombent tous deux sur la silhouette. Le **segment qui absorbe** est la **colonne lombaire**
  (taille + abdomen de Dummy 13), qui rallonge de 3,454 cm ; la hauteur reste **160,00 cm**.
- **Largeur frontale du coude** : silhouette **7,63 cm (G) / 7,67 cm (D) = 0,048 H** au niveau du coude de
  l'ossature ; chape B3 **5,07 cm = 0,032 H** ; écart **−2,56 / −2,60 cm**, au-delà du seuil de 5 mm,
  **dans le sens « B3 plus étroite »** : la pièce ne sort pas de la peau. **Non reprise** dans ce
  chantier (§3, décision proposée).

## 1. Le centre de hanche, mesuré sur la silhouette

### 1.1 Méthode (reproductible)

Code : `fr3d.exploration.silhouette.centre_hanche`, appelée par `silhouette.mesurer` ; aucune valeur lue
sur une image, aucune valeur de table. Silhouette : Human Base Meshes v1.4.1 `GEO-body_female_realistic`,
multirésolution niveau 2, 169 362 sommets, mise à 160,00 cm (comme FR3DV2-15).

**Vue de profil — la hauteur.** Le relief anatomique est le **pli de l'aine**, le pli de flexion de la
hanche : la peau se plie au-dessus de l'articulation, comme au poignet ou au coude. En vue de profil, le
contour avant du corps est, au-dessus de l'entrejambe, celui de la cuisse, qui **recule** en montant, puis
celui du bas-ventre, qui **avance** : le pli est le point le plus en arrière de ce contour.

1. tranches horizontales de ± 0,4 cm tous les 0,25 cm, de l'entrejambe (74,14 cm, point le plus bas du
   plan médian au-dessus de 30 % de H) à 10 % de H au-dessus (90,14 cm) ;
2. dans chaque tranche, la grappe de sommets qui traverse le plan médian (le tronc ; les mains, détachées
   en A-pose, n'en font pas partie), réduite à sa moitié x ≥ 0 ; contour avant = y minimal (regard −Y) ;
3. hauteur du pli = la tranche où ce contour avant est le plus en arrière (y maximal ; à égalité, la plus
   basse) ; **le centre de hanche est pris à cette hauteur, sans décalage ajouté**.

Contour avant mesuré autour du pli (artefact, `details_silhouette.hanche_contour_profil`) : −18,26 cm à
80,14 ; −18,17 à 80,64 ; **−18,08 à 81,14** ; −18,35 à 81,39 ; −18,65 à 82,39 ; −18,93 à 83,14 cm.

**Contrôle indépendant, non utilisé dans la valeur** : le sommet de la fesse (contour arrière le plus en
arrière, même fenêtre) est à **81,64 cm (G) / 80,64 cm (D)** — à ±0,5 cm du pli, des deux côtés.

**Vue de face — l'abscisse.** L'axe mécanique du membre inférieur passe par les centres de hanche, de
genou et de cheville. On prolonge la droite cheville → genou (centres des tranches de jambe dans le plan
frontal, déjà mesurés pour le genou et la cheville : genou x = 10,76 cm à 42,00 cm, cheville x = 12,05 cm à
8,25 cm) jusqu'à la hauteur du pli : **x = 9,26 cm (G), 9,23 cm (D)**.

La **vue de face ne donne pas la hauteur** : le contour latéral du bassin n'a pas de relief au trochanter
(sa largeur maximale, 35,46 cm, tombe à 73,6–74,1 cm, au niveau de l'entrejambe, sous le pli). Ce contour
n'est pas utilisé.

### 1.2 Résultat

| | gauche | droite (miroir du nuage) | retenu (côté gauche, comme le genou) | × H |
|---|---:|---:|---:|---:|
| hauteur du centre de hanche | 81,1367 cm | 81,1367 cm | **81,14 cm** | **0,5071** |
| abscisse (écart au plan sagittal) | 9,2646 cm | 9,2344 cm | **9,26 cm** | **0,0579** |
| entraxe des centres de hanche | | | **18,53 cm** | 0,1158 |

### 1.3 Sensibilité de la mesure (dite, pas lissée)

Rejouée sur le nuage avec d'autres tranches : ± 0,4 cm → 81,04 (pas 0,1) / 81,14 cm (pas 0,25) ;
± 0,6 cm → 80,54 / 80,64 cm ; ± 0,25 cm : inutilisable (des tranches sans aucun sommet à l'avant, le
maillage est plus lâche que 0,5 cm). **La mesure est donc à ± 0,3 cm environ** : même ordre que celle du
genou (± 0,5 cm, FR3DV2-15 §5). Le réglage suit la mesure retenue (paramètres par défaut de la méthode,
ceux de tous les autres repères) ; il se rejoue sur une autre silhouette.

### 1.4 Comparaison avec le code d'avant

| | code avant (passe 3) | mesuré | écart (code − mesure) |
|---|---:|---:|---:|
| hauteur du centre de hanche | 84,59 cm (0,5287 H), calée sur Drillis & Contini 0,530 H | 81,14 cm (0,5071 H) | **+3,45 cm (+0,0216 H)** |
| abscisse | 9,45 cm (bille de `frame-hips`) | 9,26 cm (G) / 9,23 cm (D) | **+0,19 / +0,22 cm** |
| entraxe | 18,91 cm | 18,53 cm | +0,38 cm |

**La hauteur est corrigée** (§2). **L'abscisse ne l'est pas** : 0,19 / 0,22 cm, c'est la tolérance de 2 mm
à la limite (dépassée de 0,2 mm à droite), et la corriger, c'est raccourcir la barre de bassin de Dummy 13 (`AMINCISSEMENT_BARRE_CM_160`),
donc rapprocher les cuisses des mains : hors du mandat de ce chantier (« corriger le fémur ») et à
arbitrer avec le jeu main–hanche (2,98 cm). Proposition : `AMINCISSEMENT_BARRE_CM_160 = 0,38` (entraxe
18,91 → 18,53 cm), à mesurer avec le jeu avant d'être appliqué.

Ce que l'ancienne table appelait « écart des centres de hanche » (19,48 cm) était l'entraxe des deux
cuisses 3 % de H sous l'entrejambe — un centre de cuisse, pas un centre articulaire. La ligne de la table
(docs/EXPLORATION-DUMMY13.md §3) utilise désormais le centre mesuré ; l'ancien chiffre reste dans
l'artefact (`entraxe_cuisses_sous_entrejambe`).

## 2. Le fémur corrigé

### 2.1 Le paramètre

`fr3d/exploration/dummy13.py` :

| paramètre | valeur | × H | valeur mesurée à côté |
|---|---:|---:|---|
| `CORRECTION_FEMUR_CM_160` | **−3,454 cm** | **−0,0216** | hanche silhouette 81,137 − hanche passe 3 84,591 |
| `REMONTEE_HANCHE_CM_160` (passe 3, inchangé) | +4,0 cm | +0,025 | hanche figurine 80,59 cm contre D-C 84,8 cm |
| montée totale de la hanche depuis la figurine (`Reglages.montee_hanche_cm_160`) | +0,546 cm | +0,0034 | 80,591 → 81,137 cm |
| `TOLERANCE_REPERE_CM` | 0,2 cm | — | tolérance de chaque repère contre la silhouette |

L'état d'avant est nommé `d13.PASSE_3` (correction nulle) : la passe 3 se rejoue à l'identique (l'artefact
de la scène d'exploration régénéré a les mêmes leviers au dix-millième près).

### 2.2 Longueurs et hauteur, avant / après (mesurées sur les maillages posés)

Relues sur les objets de la scène (`scene_longueurs.py`, artefact `avant` / `apres`), identiques à
gauche et à droite :

| | avant | après | variation |
|---|---:|---:|---:|
| centre de hanche | 84,5908 cm | 81,1368 cm | −3,4540 |
| genou | 42,0040 cm | 42,0040 cm | 0 |
| cheville | 8,2718 cm | 8,2718 cm | 0 |
| **fémur** | **42,5869 cm (0,2662 H)** | **39,1329 cm (0,2446 H)** | **−3,4540** |
| **tibia** | **33,7322 cm (0,2108 H)** | **33,7322 cm (0,2108 H)** | 0 |
| **colonne lombaire** (hanche → cuvette du torse) | 24,3604 cm | 27,8144 cm | **+3,4540** |
| torse (cuvette) | 108,9513 cm | 108,9513 cm | 0 |
| sommet de la chaîne (cuvette de tête + coque lue) | 160,0000 cm | 160,0000 cm | 0 |
| **hauteur totale** (semelle → sommet) | **160,00 cm** | **160,00 cm** | 0 |
| étendue verticale des maillages de l'ossature | 3,5155 → 150,3398 cm | 3,5155 → 150,3398 cm | 0 |

**Segment qui absorbe : la colonne lombaire seule** (frame-waist + frame-abdomen, raccourcies dans leurs
plages vides de sommets ; elles l'étaient de 4,0 cm en passe 3, elles ne le sont plus que de 0,546 cm).
Rien au-dessus du torse ne bouge : épaule, coude B3, poignet et tête sont aux mêmes cotes.

Aucun contact nouveau entre pièces (contrôle par paires, arbres BVH, avant contre après : `contacts_nouveaux:
[]`). La cuisse reste étirée dans sa plage vide (y 0,52–1,44 cm de figurine), de 2,9 + 0,546 cm au lieu
de 2,9 + 4,0 cm.

### 2.3 Genou et cheville revérifiés

Écarts résiduels mesurés sur les maillages posés (centre relu sur l'objet − repère de la silhouette,
côté gauche de la silhouette appliqué aux deux côtés, comme depuis la passe 2) ; tolérance 2 mm :

| | ossature (G = D) | silhouette | écart résiduel | verdict |
|---|---:|---:|---:|---|
| hanche | 81,1368 cm | 81,1367 cm | **+0,0011 mm** | conforme |
| genou | 42,0040 cm | 42,0000 cm | **+0,040 mm** | conforme — il n'a pas re-dérivé |
| cheville | 8,2718 cm | 8,2500 cm | **+0,218 mm** | conforme |

À dire sur la cheville : mesurée sur le côté droit de la silhouette (miroir du nuage), elle tombe à
8,50 cm, écart −2,28 mm, **hors tolérance**. La malléole n'est pas un pic mais un **plateau** : la largeur
de jambe varie de moins de 0,5 mm entre 8,0 et 8,7 cm (des deux côtés) ; avec un pas de 0,1 cm au lieu de
0,25, le maximum passe à 8,1 (G) et 8,3 cm (D). La tolérance de 2 mm est plus fine que la résolution de
ce repère ; la cheville n'est pas touchée par ce chantier. **À mesurer** mieux (centre du plateau, ou
sommet des malléoles en vue de face) si la cheville doit être recalée.

### 2.4 Conséquence sur le coude B3 (mesurée, pas reprise)

La hanche descend de 3,45 cm : le jeu main–hanche os contre os du coude B3 (bras le long du corps, 15°
d'angle de port) passe de **3,28 à 2,98 cm** des deux côtés (pièce la plus proche : la cuisse), toujours
≥ 2 cm ; l'avant-bras s'écarte du bassin (2,14 → 3,14 cm). Flexion maximale inchangée (145,0°). Artefact du
coude régénéré (`fr3d/articulations/mesures_b3_coude.json`) ; le build refuse désormais un artefact du
coude mesuré sur d'autres réglages d'ossature (`coude.controle_artefact_ossature`).

## 3. Largeur frontale du coude

**Silhouette.** `silhouette.largeur_frontale_segment` : le bras de la silhouette (A-pose) est coupé par le
plan perpendiculaire à son axe (centre d'épaule → centre de coude mesurés) à **26,23 cm du centre
d'épaule** — la distance épaule → centre du coude B3 de l'ossature, bras le long du corps : c'est « le même
niveau que l'articulation de la figurine » ; sommets à ± 0,4 cm du plan et à moins de 6 cm de l'axe ;
largeur = étendue selon la direction du plan frontal perpendiculaire à l'axe.

**B3.** `longueurs.largeur_frontale_b3` : étendue en X (bras le long du corps, extension) des sommets de la
goupille, des joues, du tenon, des bras de chape et du pont.

| | gauche | droite | × H |
|---|---:|---:|---:|
| silhouette, au niveau du coude de l'ossature (26,23 cm sous l'épaule) | **7,63 cm** | **7,67 cm** | 0,048 |
| *information* : silhouette à son propre coude (26,81 / 26,93 cm) | 7,77 cm | 7,84 cm | 0,049 |
| *information* : profondeur au même niveau | 6,39 cm | 6,36 cm | 0,040 |
| chape B3, largeur frontale | **5,07 cm** | 5,07 cm | 0,032 |
| **écart B3 − silhouette** | **−2,56 cm** | **−2,60 cm** | −0,016 |

**Décision écrite.** L'écart dépasse le seuil de 5 mm, mais dans le sens où la pièce est **plus étroite**
que le coude : elle ne sort pas de la peau, et il reste 1,28 cm par côté pour la plaque (en profondeur,
le module laissait déjà 3,6 cm pour 6,41 cm). **Je ne reprends pas B3 dans ce chantier** : l'élargir n'est
pas une correction de mesure mais un choix de dessin (plus de matière contre moins de place pour la coque),
et B3 est livré. Si Tony veut une chape proportionnée à la largeur du coude, c'est un réglage de
`largeur_tenon` / `epaisseur_joue` (`fr3d/articulations/b3_coude.py`), à rejouer avec la scène du coude.

## 4. Contrôles — `python build.py`

Chaque contrôle a un test qui **échoue sans le correctif** (`tests/test_longueurs.py`) :

| # | contrôle | mesuré (après) | tolérance | sans le correctif, le test échoue sur |
|---|---|---|---|---|
| 1 | centre de hanche sur la silhouette | +0,0001 cm (chaîne) ; scène G/D +0,0011 mm | 0,2 cm | passe 3 : **+3,4541 cm** |
| 2 | fémur = hanche → genou de la silhouette | −0,0038 cm | 0,2 cm | passe 3 : **+3,4502 cm** |
| 3 | genou : ne re-dérive pas | +0,0040 cm ; scène G/D +0,040 mm | 0,2 cm | même fémur obtenu en **remontant le genou** au lieu d'abaisser la hanche : genou et hanche hors tolérance ; figurine d'origine : +2,9 cm |
| 4 | cheville | +0,0218 cm ; scène G/D +0,218 mm | 0,2 cm | cheville déplacée de 2,5 mm |
| 5 | hauteur 160,00 cm, la colonne lombaire absorbe | 160,0000 cm avant et après ; fémur −3,4540, colonne +3,4540 ; tibia, genou, cheville, torse, sommet inchangés ; étendue des maillages identique | 0,001 cm | fémur raccourci **sans** que la colonne absorbe (156,546 cm) ; absorption par le tibia |
| 6 | largeur frontale du coude | silhouette 7,63 / 7,67 cm, B3 5,07 cm, écart −2,56 / −2,60 cm | mesure présente | — (mesure, décision écrite §3) |
| 7 | artefact de scène à jour | réglages, hanche de la silhouette, erreurs de scène | égalité | artefact mesuré sur les réglages de la passe 3 : « périmé » |
| — | coude B3, contrôle 5 : artefact du coude sur les réglages courants | — | égalité | artefact du coude d'avant (sans `femur_cm_160`) : « périmé » |

Preuve du rouge : avec `CORRECTION_FEMUR_CM_160 = 0.0` (seul ce chiffre changé), `python build.py
--sans-blender` sort en **ÉCHEC, 17 erreurs**, dont :

```
[ÉCHEC] B3_coude 5. flexion maximale : la main devant l'épaule
        - artefact fr3d/articulations/mesures_b3_coude.json périmé : réglages de l'ossature changés (hanche, fémur…), relancer la scène
[ÉCHEC] longueurs 1. centre de hanche sur la silhouette
        - hanche : ossature 84.5908 cm, silhouette 81.1367 cm, écart +3.4541 cm > 0.2 cm
[ÉCHEC] longueurs 2. fémur = hanche -> genou de la silhouette
        - femur : ossature 42.5869 cm, silhouette 39.1367 cm, écart +3.4502 cm > 0.2 cm
[ÉCHEC] longueurs 7. artefact de scène à jour
        - artefact fr3d/exploration/mesures_longueurs.json périmé : réglages de l'ossature changés, relancer la scène
```

et 13 tests unitaires en échec (`test_1_hanche`, `test_2_femur`, `test_3_genou_ne_re_derive_pas`,
`test_5_hauteur_et_absorption`, la table du document…). Avec le correctif : **SUCCÈS, 0 erreur**.

## 5. Planches

`content/rendus/FR3DV2-4-passe-2/` (128 échantillons, `rendus.yaml`) : `face-repos-longueurs.png` et
`profil-repos-longueurs.png`, 2 880 × 1 800 px (deux corps entiers côte à côte, 1 440 px chacun),
**avant à gauche, après à droite, même cadrage et même échelle** ; silhouette en calque à 40 % ; zones
modifiées entourées avec la valeur du changement (hanche −3,45 cm, fémur −3,45 cm, colonne +3,45 cm) ;
écarts résiduels au genou et à la cheville désignés par une flèche et un libellé court ; aucun gros plan,
aucune coque. En profil, l'anneau vert de la hanche est **sur la peau, au pli de l'aine** : c'est là que la
hauteur est mesurée (sa profondeur n'est pas un centre articulaire).

Tout rejouer :

```
blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/exploration_dummy13.py -- \
    --refs <références Dummy 13> --bundle <human_base_meshes_bundle.blend> \
    --sortie out/exploration-dummy13/exploration-dummy13.blend --mesures out/exploration-dummy13/mesures.json
python -m fr3d.exploration.table out/exploration-dummy13/mesures.json --versionner
blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/scene_coude.py -- \
    --refs <…> --bundle <…> --sortie out/coude/scene-coude.blend --mesures fr3d/articulations/mesures_b3_coude.json
blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/scene_longueurs.py -- \
    --refs <…> --bundle <…> --sortie out/longueurs/scene-longueurs.blend --mesures fr3d/exploration/mesures_longueurs.json
blender -b out/longueurs/scene-longueurs.blend --python-exit-code 1 --python fr3d/blender/rendu_longueurs.py -- \
    --dossier content/rendus/FR3DV2-4-passe-2 --echantillons 128
python build.py
```

## 6. Ce qui reste ouvert

- **Abscisse du centre de hanche** : 0,19 / 0,22 cm trop large (§1.4) — à arbitrer avec le jeu main–hanche.
- **Cheville** : repère en plateau, résolution moins fine que la tolérance (§2.3) — à mesurer mieux.
- **Profondeur (y) du centre de hanche** : à mesurer (la méthode donne la hauteur et l'abscisse ; le y du
  pli est celui de la peau).
- **Largeur du coude B3** : proposée telle quelle (§3), à valider sur image.

Attribution : ossature Dummy 13 © 2024 Gabriel Rosiak (soozafone, Lucky 13 Toys), CC BY 4.0 —
déshabillée, réglée et recolorée ; silhouette Human Base Meshes v1.4.1, Blender Foundation, CC0.
