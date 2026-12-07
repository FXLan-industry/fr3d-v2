# FR3DV2-4 — étape 5, PR A : contrôle du poignet et centre de hanche

Branche `fr3dv2-4-etape5-pr-a-hanche-poignet`, partie de `main = e902859`. Ni la liaison de hanche, ni le genou, ni
la cheville ne sont touchés : c'est la PR B. Tous les chiffres sortent de scripts du dépôt, cités à chaque fois ;
une valeur qui n'en sort pas est écrite « à mesurer ». H = 160,00 cm.

## 1. Le contrôle du poignet n'était pas un contrôle (commit 1)

**Le défaut.** `scene_epaule_poignet.py` mesurait au poignet la distance « membre / corps » : le **bras entier**
contre un groupe qui **contenait la clavicule**. La paire la plus proche était donc toujours la cuvette d'épaule
contre la clavicule, à **0,5406 cm**, dans les six poses et des deux côtés, quelle que soit la pose du poignet. Le
contrôle `≤ 0` ne pouvait jamais passer au rouge. Renommer le champ aurait gardé un contrôle aveugle.

**La mesure corrigée** (`fr3d/checks/poignet.py`, `controle_poignet_corps`) : la **main et l'avant-bras** du côté
mesuré (niveaux `avant_bras`, `radius`, `carpe`, `main` de la chaîne) contre le **torse** (poitrine, abdomen,
taille de Dummy 13), le **bassin** (bassin, pièce de hanche) et la **cuisse** du même côté — **clavicule exclue**.
La paire la plus proche est nommée et vérifiée : elle doit être (main ou avant-bras du côté mesuré) / (torse, bassin
ou cuisse), sinon c'est une erreur. Une distance par cible est écrite, et la main seule contre les mêmes cibles.

| scène de l'étape 3, ossature de `main` | poignet / corps | paire | main seule / corps |
|---|---:|---|---:|
| flexion 81,9° | 8,33 cm | tenon de coude / poitrine | 14,87 cm |
| extension 72,0° | 8,33 cm | tenon de coude / poitrine | 21,75 cm |
| inclinaison radiale 22,1° | 8,33 cm | tenon de coude / poitrine | 19,89 cm |
| inclinaison cubitale 32,1° | 8,33 cm | tenon de coude / poitrine | 22,08 cm |
| pronation / supination 81,9° | 8,33 cm | tenon de coude / poitrine | 22,10 / 22,09 cm |

Côté droit identique (miroir, mesuré). Bassin 15,13 cm, cuisse 23,57 cm dans toutes les poses (coude à 90°).
Le minimum poignet / corps ne varie pas d'une pose à l'autre : c'est le tenon de coude, porté par l'avant-bras, qui
est le plus près de la poitrine, coude à 90°. Ce qui suit la pose du poignet est la **main seule** (14,87 à
22,10 cm) : elle est mesurée et contrôlée aussi.

**Preuve du rouge** (`fr3d.checks.poignet.controle_scene`, tests `TestP5PoignetCorps`) :

| artefact contrôlé | erreurs |
|---|---:|
| `mesures_b2_b4.json` de `main` (ancienne mesure « membre / corps ») | **12** (mesure poignet / corps absente) |
| l'ancienne mesure simplement renommée `poignet_corps` | **48** (paire cuvette d'épaule / clavicule refusée) |
| nouvel artefact (commit 1) | **0** |

## 2. Le centre de hanche (commit 2)

### 2.1 Recoupement indépendant et règle de décision

Trois constructions sur la silhouette (étape 4, `mesures_a1_a4.json`) : **−11,19** (axe des tranches de cuisse),
**−9,70** (axe cheville → genou prolongé, méthode actuelle), **−8,01 cm** (milieu de l'épaisseur du bassin).

Méthode indépendante (`fr3d/exploration/pivot_photos.py`, artefact `mesures_pivot_photos.json`) : sur les planches
de marche de profil `ref-01` et `ref-03`, l'**anneau doré** de la hanche est localisé (cercle ajusté sur les pixels
dorés) ; sa **position relative** dans l'épaisseur du corps à cette hauteur est reportée dans l'épaisseur du bassin
de la silhouette (aucune cote relevée sur les sculptures). Le croisement des axes des deux cuisses proposé dans la
critique n'a pas été retenu : les cuisses ne sont pas segmentables proprement sur ces planches (contours collés).

| planche | y | sensibilité (seuils de fond et de fusion) | contour du corps à la hauteur de l'anneau | retenue |
|---|---:|---|---|---|
| ref-01 profil droit | −8,42 cm | −8,49 à −6,12 cm (2,37 cm) | **non libre** (saut de 53 px : un autre membre collé) | non |
| ref-03 profil gauche | −9,25 cm | −9,84 à −4,99 cm (4,85 cm) | **non libre** (saut de 88 px) | non |

Une planche ne compte que si son contour est libre et si sa sensibilité ne dépasse pas la tolérance de concordance
(1 cm) : une mesure qui bouge de 2 à 5 cm selon le seuil ne peut pas « tomber à moins de 1 cm » d'une valeur. **La
méthode indépendante ne donne pas de résultat.**

Règle de Tony appliquée telle quelle (`pivot_photos.decider`, contrôle `hanche (profondeur) 1.`) : pas de valeur
indépendante concordante → **on garde −9,70 cm**.

> **Centre de hanche : meilleure estimation y = −9,70 cm, incertitude ± 1,59 cm** (demi-étendue des trois
> constructions). Ossature : −6,62 cm. Correction **3,08 cm > 1,59 cm** : on déplace la jambe.

### 2.2 La chaîne en profondeur (contrôle `hanche (profondeur) 2.`)

| centre | ossature avant | ossature après | silhouette G (D) | écart après |
|---|---:|---:|---:|---:|
| hanche | −6,62 cm | **−9,70 cm** | −9,70 cm (−9,82) | 0,00 cm |
| genou (z 42,00) | −6,62 cm | −6,62 cm | −7,51 cm (−7,49) | +0,90 cm — **PR B** |
| cheville (z 8,25 G / 8,50 D) | −6,62 cm | −6,62 cm | −5,63 cm (−5,49) | −0,99 cm — **PR B** |

Genou et cheville ne bougent pas dans la PR A ; leurs écarts sont écrits, non corrigés. La cheville mesurée est
asymétrique (8,25 / 8,50 cm, repère en plateau de 0,7 cm) : à reprendre en PR B.

### 2.3 Ce qui bouge, et la preuve chiffrée (contrôle `hanche (profondeur) 3.`)

`fr3d/exploration/dummy13.py`, réglage `avancee_hanche_cm_160 = 3,0826` (= y de l'ossature − y retenu ; le build
vérifie l'égalité et que la règle de décision dit bien « déplacer ») :

- le **bassin de Dummy 13** et les deux centres de hanche avancent de 3,08 cm (vers −Y) — sinon le cotyle sortirait
  de son os ;
- la **cuisse et la pièce de hanche** s'inclinent de **4,95°** autour du centre de hanche et la cuisse s'allonge de
  **0,133 cm** le long de son axe : le genou ne bouge pas ;
- la **taille et l'abdomen** de Dummy 13 (présents seulement dans les scènes des étapes 2 et 3) s'inclinent de
  **6,32°** autour du bassin et s'allongent de **0,170 cm** : la poitrine ne bouge pas ;
- la colonne A1 (étape 4) ne change pas : elle était déjà à l'aplomb de −9,70 ; son équerre de bassin devient
  verticale.

| | avant (main) | après (PR A) | silhouette |
|---|---:|---:|---:|
| segment hanche → base du thorax (3D) | 23,12 cm | **22,91 cm** | 22,91 cm |
| hauteur totale | 160,00 cm | **160,00 cm** | 160,00 cm |
| hauteur de chaque centre | — | inchangée (contrôlé à 0,001 cm) | |

Aucune hauteur ne change : rien n'absorbe en hauteur. La longueur absorbée est **dans l'axe** de la cuisse
(+0,133 cm) et de la lombaire de Dummy 13 (+0,170 cm), pour que le genou et la poitrine restent en place.

## 3. Relance des étapes 2 à 4 (commit 3)

Les quatre scènes rejouées sur l'ossature de la PR A (`scene_coude.py`, `scene_longueurs.py`,
`scene_epaule_poignet.py`, `scene_colonne_cou.py`), aucune erreur de scène. Avant = `main e902859` (et commit 1
pour le poignet), après = PR A.

| chiffre de non-régression | avant | après | écart | explication |
|---|---:|---:|---:|---|
| jeu main–cuisse au repos (étapes 2 et 4 ; « jeu main–hanche » de B3, FR3DV2-15) | 2,98 cm | **3,44 cm** | +0,46 | même paire (main / cuisse) ; la cuisse s'incline de 4,95° vers l'avant autour de la hanche : à la hauteur de la main, elle s'écarte de la main restée dans le plan des épaules |
| jeu avant-bras–hanche au repos (B3) | 3,14 cm | **3,09 cm** | −0,05 | la pièce de hanche avance de 3,08 cm avec le bassin, vers l'avant-bras |
| inclinaison du tronc disponible bras pendant (étape 4) | 6,19° | **9,71°** | +3,52° | le contact limitant était avant-bras et poignet contre la hanche et la cuisse ; les deux ont avancé, loin du bras pendant |
| poignet / bassin, coude 90° (étape 3, contact main–bassin de FR3DV2-15) | 15,13 cm | **14,63 cm** | −0,50 | coude à 90° l'avant-bras pointe vers l'avant ; le bassin avancé s'en rapproche (paire : avant-bras / bassin de Dummy 13 au lieu de la pièce de hanche) |

Autres écarts écrits (information, aucun contrôle en jeu) :

- étape 4, haut / bas du corps à fond de course : flexion 11,79 → 12,36 cm, extension 4,65 → 3,36 cm, rotation
  2,27 → 2,99 cm ; thorax–bassin inchangé ; rotation interne d'épaule, membre–tronc **0,4236 cm inchangé**
  (FR3DV2-6) ;
- étape 3, **rotation interne d'épaule : membre–torse 0,4236 → 0,0345 cm** (paire avant-bras / abdomen de Dummy 13 ;
  première collision 64,69 → 62,16° pour une butée à 61,97°). Cause : l'abdomen de Dummy 13, incliné de 6,32°, a
  son bas avancé de 3,08 cm vers l'avant-bras. Cet abdomen n'existe plus dans l'ossature montée depuis l'étape 4
  (A1 le remplace) : la scène de l'étape 4, qui est l'assemblage réel, garde 0,4236 cm. Noté comme dette (§5) ;
- étape 3, main seule / corps : 14,87 → 13,32 cm (flexion) à 22,10 → 20,92 cm (pronation) ; mêmes causes ;
- taille de Dummy 13 retirée, distance signée à la peau du dos : 6,58 → −0,64 cm (elle rentre sous la peau une fois
  inclinée ; information, la pièce est retirée).

## 4. Planches

`content/rendus/FR3DV2-4-passe-5/` (`fr3d/blender/planche_hanche.py`, 128 échantillons) : `face-repos-hanche.png`
et `profil-repos-hanche.png`, 2 880 × 1 640 px, deux corps entiers au repos (avant : ossature de `main` ; après : PR
A), silhouette en calque à 40 %. Zone de la hanche entourée d'un cercle vide, valeur dans l'étiquette de la marge
grise, reliée par un trait court ; mise en page contrôlée avant le rendu (garde de **12 px** autour de la figure,
0 erreur), relevée dans `mise_en_page.json` et retestée par `tests/test_planches_etiquettes.py`. Aucun gros plan.

Tout rejouer :

```
blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/scene_epaule_poignet.py -- \
    --refs <références Dummy 13> --bundle <human_base_meshes_bundle.blend> \
    --sortie out/epaule_poignet/scene.blend --mesures fr3d/articulations/mesures_b2_b4.json
# idem scene_coude.py (mesures_b3_coude.json), scene_longueurs.py (mesures_longueurs.json),
# scene_colonne_cou.py (mesures_a1_a4.json)
blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/planche_hanche.py -- \
    --refs <…> --bundle <…> --dossier content/rendus/FR3DV2-4-passe-5 --echantillons 128
python -m fr3d.exploration.pivot_photos --versionner     # numpy + Pillow
python build.py
```

## 5. Dettes et « à mesurer »

- **Profondeur de hanche** : incertitude ± 1,59 cm non réduite ; la méthode indépendante n'a rien donné (contours
  non libres). Une vue de profil sans membre collé au contour (à fournir) permettrait de la refaire.
- **Genou (+0,90 cm) et cheville (−0,99 cm)** en profondeur : PR B.
- **Scène de l'étape 3** : elle monte encore la taille et l'abdomen de Dummy 13 (retirés de l'ossature à l'étape 4) ;
  leur inclinaison réduit la marge de rotation interne à 0,0345 cm dans cette scène. À aligner sur l'étape 4 (A1
  dans la scène de l'étape 3) ou à assumer.
- **Planches des étapes 2 à 4** (`FR3DV2-4-passe-2/3/4`) : non rendues à nouveau ; elles montrent l'ossature d'avant.
  Les artefacts sont à jour, pas les images.
