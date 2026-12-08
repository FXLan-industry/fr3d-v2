# B3 — Coude : charnière unique à axe incliné

**Code** B3 · **Titre** Coude · **Statut** `provisoire` (mécanisme complet et mesuré ; Tony valide sur
images) · **Fichier** `fr3d/articulations/b3_coude.py` · **Commit** : celui de la PR FR3DV2-4 « coude ».

Tous les chiffres ci-dessous sortent de `python build.py` (contrôles B3_coude) ou de l'artefact de la
scène Blender **`fr3d/articulations/mesures_b3_coude.json`** (script `fr3d/blender/scene_coude.py`).
Une valeur qui n'en sort pas est écrite « à mesurer ».

**Pourquoi ce chantier.** FR3DV2-15 passe 3 a mesuré que bras le long du corps, la main de l'ossature
touche la hanche, et ne s'en dégage qu'avec 15° d'angle de port au coude — que la double charnière
plane de Dummy 13 ne produit pas. **Décision de Tony** : une seule charnière, un seul degré de liberté,
axe incliné, 15° d'angle de port en extension complète ; pas de rotule ; main, épaule et bassin non
touchés (`ELARGISSEMENT_EPAULES_CM_160 = AMINCISSEMENT_BARRE_CM_160 = 0`).

## 1. Principe mécanique

Un coude humain est une charnière pure dont l'axe est **oblique**. Côté gauche, bras le long du corps :

| | direction | |
|---|---|---|
| bras | a = +Z | vers l'épaule |
| avant-bras en extension | f = (sin α, 0, −cos α) | écarté de **α = `ANGLE_PORT_COUDE_DEG` = 15°** dans le plan frontal |
| axe de la charnière | k = (cos β, 0, sin β) | extrémité latérale relevée de **β = `PART_HUMERALE` × α = 0,75 × 15° = 11,25°** |

L'axe fait β = 11,25° avec la perpendiculaire au bras et α − β = 3,75° avec la perpendiculaire à
l'avant-bras : les deux obliquités s'additionnent en 15° d'angle de port. Rien d'autre qu'une rotation
autour de k : en pliant, l'avant-bras décrit un cône autour de k et **l'angle de port se referme**.

**La répartition n'est pas libre** (mesuré, `fr3d.checks.coude.main_en_flexion`, butée 145°) :

| répartition β / (α − β) | main à 145° par rapport au centre d'épaule | contrôle 5 |
|---|---|---|
| 0° / 15° (axe perpendiculaire au bras, valgus constant) | 15,73 cm devant, **7,45 cm en dehors** | échec |
| 7,5° / 7,5° (parts égales : repli exact sur le bras) | 16,15 cm devant, **0,58 cm en dehors** | échec |
| **11,25° / 3,75° (retenu)** | **16,25 cm devant, 2,88 cm en dedans** | conforme |

Avec la répartition retenue, l'angle de port passe de 15° de valgus en extension à environ 7,5° de
varus replié à fond, comme le coude humain (l'angle de port décroît avec la flexion, Morrey & Chao
1976). C'est un paramètre nommé : il se règle sans toucher au reste.

**Emboîtement.** Le tenon (mâle) est enfilé sur la goupille et pris entre les deux joues de la chape
(femelle) : il ne peut ni glisser le long de l'axe (jeu axial), ni basculer (jeu radial + joues),
seulement tourner. **Butées** : en flexion, le fût de l'avant-bras vient sur le pont de la chape
(position du pont calculée depuis `butee_flexion_deg`, réglable) ; en extension, le bec olécranien vient
sur le même pont après `butee_extension_deg` = 1°.

## 2. Pièces

| pièce | rôle | os |
|---|---|---|
| `FR2_sq_coude_axe.L/.R` | goupille Ø1,0 cm, ajustée serré dans les joues | `FR2_os_humerus.L/.R` |
| `FR2_sq_coude_joue_laterale.L/.R`, `…_joue_mediale.L/.R` | **femelle** — joues percées de la chape | `FR2_os_humerus.L/.R` |
| `FR2_sq_coude_bras_chape_lateral.L/.R`, `…_medial.L/.R` | bras de chape, dans l'épaisseur de chaque joue | `FR2_os_humerus.L/.R` |
| `FR2_sq_coude_pont.L/.R` | pont de la chape ; butée de flexion et d'extension | `FR2_os_humerus.L/.R` |
| `FR2_sq_coude_fut_bras.L/.R` | fût du bras, jusqu'à la membrure de Dummy 13 | `FR2_os_humerus.L/.R` |
| `FR2_sq_coude_tenon.L/.R` | **mâle** — tenon percé, tourne sur la goupille | `FR2_os_avant_bras.L/.R` |
| `FR2_sq_coude_fut_avant_bras.L/.R` | fût de l'avant-bras | `FR2_os_avant_bras.L/.R` |
| `FR2_sq_coude_bec.L/.R` | bec olécranien (butée d'extension) | `FR2_os_avant_bras.L/.R` |

Le côté droit est le **miroir** du gauche (`Maillage.miroir_x`), testé pièce par pièce par empreinte.

**Raccord à l'ossature de Dummy 13** (scène seulement, aucune géométrie de la figurine n'est versionnée) :
le clip en C double de Dummy 13 n'est **plus monté** ; l'œil de charnière au bout du bras et de
l'avant-bras est **coupé** (plan local, cm de figurine : bras y = +0,575, avant-bras y = −0,375, chacun
dans une plage vide de sommets ; coupe refermée, maillage fermé contrôlé). Le fût du bras entre de
0,5 cm dans la membrure pleine ; le haut de l'avant-bras est une fourche (deux plaques de 1 mm, la fente
de l'ancien clip) jusqu'à y = −0,50 : le fût d'avant-bras passe entre les plaques et entre de 0,5 cm dans
la membrure pleine (recouvrement 2,0 cm depuis la coupe).

| | axe → plan de coupe | longueur de membrure de Dummy 13 retirée depuis l'ancien œil |
|---|---:|---:|
| bras | 10,34 cm | 6,79 cm |
| avant-bras | 7,98 cm | 4,43 cm |

Pourquoi le bras est coupé plus haut que l'avant-bras : avec les deux coupes à 7,98 cm, **les membrures
de Dummy 13 se touchaient à 140,9° (D) / 141,5° (G)**, avant la butée du module (mesuré dans la scène,
premier contact `D13_forearm / D13_upper_arm`). Couper le bras dans la plage vide suivante libère 145° :
la butée du module redevient le premier contact de toute la chaîne.

## 3. Centre de rotation

- Repère du module : l'origine, sur l'axe k, au milieu du tenon.
- Repère squelette (cm, 1,60 m) : **(±13,854, −6,617, 101,561)** = milieu des deux axes de l'ancien clip
  de Dummy 13, ossature réglée de la passe 3 (`fr3d/exploration/dummy13.py`), bras le long du corps.
  Os : humérus de (±13,854, −6,617, 127,795) [centre d'épaule] à ce centre ; avant-bras de ce centre au
  poignet, le long de f.

## 4. Amplitudes (mesurées, `python build.py`, dichotomie à 0,1°)

| mouvement | axe (côté L) | cible (FR3DV2-4) | butée mesurée | première butée | état |
|---|---|---|---|---|---|
| flexion | −k | 145° | **145,0°** | fût d'avant-bras sur le pont | ok |
| hyperextension | +k | 0° (« sans hyperextension ») | **1,0°** | bec sur le pont | ok |

Dans la scène complète (ossature entière, balayage 1° puis dichotomie à 0,05°) : première butée à
**145,0° des deux côtés**, contact `FR2_sq_coude_fut_avant_bras / FR2_sq_coude_pont` — aucune pièce de
Dummy 13 ne touche avant.

## 5. Dimensions (cm)

Sections proportionnées au coude de la silhouette (profondeur **6,41 cm**, artefact
`fr3d/exploration/mesures_silhouette.json`, `section_coude_profondeur`) — ni la bille Ø6 mm de la figurine
(7,1 cm à 1,60 m), ni son clip de coude (11,3 cm à 1,60 m).

| paramètre | valeur | plage de réglage proposée (squelette masculin, non mesurée) |
|---|---|---|
| angle de port | 15° | 10 – 15° (l'homme porte moins) |
| part humérale de l'obliquité | 0,75 | 0,6 – 0,9 (en dessous de ~0,55 la main passe en dehors de l'épaule) |
| goupille, rayon | 0,50 | 0,50 – 0,60 |
| jeu radial | 0,03 (0,3 mm) | fixe |
| jeu axial, par face | 0,05 (0,5 mm) | fixe |
| tenon : rayon / largeur | 1,80 / 2,40 | 1,8 – 2,2 / 2,4 – 3,0 |
| joues : épaisseur | 0,80 | 0,8 – 1,0 |
| largeur de chape hors goupille | 4,10 | suit tenon et joues |
| profondeur de la charnière | 3,60 (< 6,41) | ≤ profondeur du coude − 2 × plaque |
| pont / fûts : rayon | 0,80 | 0,8 – 1,0 |
| distance axe → pont | 2,79 (calculée depuis la butée) | — |
| bec : rayon, position | 0,45 ; 27,6° derrière le pont | — |
| butée de flexion | 145° | réglable |
| segments | 64 | fixe |

## 6. Contrôles — `python build.py` (code 0 = conforme)

Propres au module (`controles_propres`) : jeu radial > 2 × flèche de corde ; jeux non nuls ; axe
incliné sur les deux pièces ; pont hors de la course du tenon ; fût d'avant-bras plus étroit que le
tenon ; charnière moins profonde que le coude ; fût du bras qui sort du pont.

Les **six contrôles de FR3DV2-4** (`fr3d/checks/coude.py`, chacun avec un test qui échoue sans le
correctif, `tests/test_coude.py`) :

| # | contrôle | mesuré | tolérance | verdict | le test échoue sur |
|---|---|---|---|---|---|
| 1 | angle de port, axes principaux des fûts, plan frontal | **G 15,000°, D 15,000°** ; scène : 15,0° (fûts et épaule-coude-poignet) | 15,0° ± 0,5° | conforme | charnière plane (0°) |
| 2 | symétrie du miroir | **\|G − D\| = 0,0000°** | 0,1° | conforme | côté droit non miroir (14°) |
| 3 | un seul degré de liberté | rotation autour de l'axe libre (±10° à 60°) ; bloqués au jeu près : bascules **1,39°**, translation axiale **0,0492 cm**, radiale **0,0289 cm** ; goupille inclinée de **11,250°** (bras) et **3,750°** (avant-bras), à 0,000° de l'axe de rotation | 5 mouvements bloqués, inclinaison écrite ± 0,1° | conforme | rotule (C1 : bascules libres), axe non incliné |
| 4 | jeu de fonctionnement, 0° → 145° tous les 5° | radial **0,0300 – 0,0306 cm**, axial **0,0500 cm**, aucune collision | > 0, constant à 0,0026 cm (flèches de corde) | conforme | jeu radial nul |
| 5 | main en flexion maximale | module 145,0° et scène 145,0° : **16,25 cm devant** le centre d'épaule, **2,88 cm en dedans** (G et D) | devant (y) et en dedans (\|x\|) | conforme | axe non incliné (7,45 cm dehors), parts égales (0,58 cm dehors) |
| 6 | jeu main–hanche os contre os, bras le long du corps | **G 3,44 cm, D 3,44 cm** (pièce la plus proche : cuisse) ; avant-bras–hanche 3,09 cm (centre de hanche avancé de 3,08 cm, FR3DV2-4 étape 5 PR A ; 2,98 et 3,14 cm avant, à fémur corrigé ; 3,28 et 2,14 cm avec la hanche de la passe 3) | ≥ 2,0 cm | conforme | charnière plane : contact des deux côtés |

Contrôles communs : pièces fermées et orientées, aucune collision au repos, amplitudes mesurées,
symétrie, résultat indépendant de l'ordre des sommets, empreinte identique en Python et dans Blender.
Le build vérifie aussi que l'artefact de scène a été produit avec les paramètres courants du module
(sinon : « artefact périmé, relancer la scène »).

**Largeur frontale** (mesurée depuis, docs/FR3DV2-4-longueurs.md §3) : silhouette 7,63 cm (G) / 7,67 cm (D)
au niveau du coude de l'ossature, chape B3 5,07 cm (goupille, joues, pont) : la pièce est 2,6 cm plus étroite
que le coude, elle ne sort pas de la peau ; non reprise.

Le build vérifie aussi que l'artefact de scène a été mesuré sur les réglages courants de l'ossature (la
hauteur de hanche change le jeu main–hanche).

## 7. Images

`content/rendus/FR3DV2-4-passe-1/` (128 échantillons, `rendus.yaml`) : `face-repos-coude.png` (bras le
long du corps, jeu coté des deux côtés, coudes entourés avec l'angle de port), `trois-quarts-90-coude.png`,
`trois-quarts-max-coude.png` (la main devant l'épaule). Tout rejouer :

```
blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/scene_coude.py -- \
    --refs <références Dummy 13> --bundle <human_base_meshes_bundle.blend> \
    --sortie out/coude/scene-coude.blend --mesures fr3d/articulations/mesures_b3_coude.json
blender -b out/coude/scene-coude.blend --python-exit-code 1 --python fr3d/blender/rendu_coude.py -- \
    --dossier content/rendus/FR3DV2-4-passe-1 --echantillons 128 --largeur 1920
```

Attribution : ossature Dummy 13 © 2024 Gabriel Rosiak (soozafone, Lucky 13 Toys), CC BY 4.0 —
déshabillée, clip de coude retiré, œils coupés, réglée et recolorée ; silhouette Human Base Meshes
v1.4.1, Blender Foundation, CC0.

**Ossature actuelle (FR3DV2-4 étape 8, PR C).** La passe 1 vient de `scene_coude`, scène historique gelée (main et
avant-bras de Dummy 13 en bloc, sans B4) : elle n'est ni rejouée ni re-rendue. Le coude a sa planche avec l'ossature
actuelle (main B5, côté droit en miroir) dans la **passe 10** (`content/rendus/FR3DV2-4-passe-10/`, script
`fr3d/blender/planche_ossature.py`) : `face-repos-coude.png` (angle de port 15,0°, lu dans `mesures_b5.json`,
`b3_scene_pivot`) et `profil-max-coude.png` (flexion à la butée 145,0° ; marge avant-bras / bras 0,4095 cm entre pièces
de Dummy 13, provisoire, lue dans `fr3d/articulations/degagements.json`). docs/FR3DV2-4-etape8-pr-c.md § 4.
