# A4 — Cou

**Code** A4 · **Titre** Cou · **Statut** `provisoire` · **Fichier** `fr3d/articulations/a4_cou.py` (liaison
commune : `fr3d/articulations/rotule_butees.py`) · **Commit** : celui de la PR FR3DV2-4 étape 4.
Chiffres : `python build.py` (contrôles `A4_cou …`) et `fr3d/articulations/mesures_a1_a4.json`.

## 1. Principe mécanique

Le mécanisme de la colonne (docs/modules/A1-lombaire.md §1) à **deux étages**, aux deux pivots du cou de Dummy 13,
qui se partagent chaque mouvement à parts égales : rotule basse (hauteur du pivot bas du cou de Dummy 13) et
rotule haute (hauteur du **pivot de tête étiqueté à la passe 1**). Les deux pivots sont **avancés de 4,75 cm sur
l'axe du cou mesuré** (`AXE_COU_Y_CM` = −11,37 cm) ; la tête de Dummy 13 est translatée d'autant (regard au repos
inchangé), l'équerre `membrure_thorax` relie la rotule basse à la poitrine. Les pièces de l'os du bas de la rotule
haute restent dans la sphère de la cuvette de la tête (3,43 cm à 1,60 m, concentrique au pivot) : une rotation
autour du pivot ne les en approche pas — c'est ce qui dimensionne le plateau (contrôle propre).

## 2. Pièces

Par rotule `r1`, `r2` : bille, col, plateau, plots (**mâle**, os du bas) ; coque, couronne, doigts, bouts, ergot
(**femelle**, os du haut). Plus `membrure_thorax` (os `thorax`, dans la poitrine de Dummy 13), `membrure_cervicales`,
`membrure_tete` (dans la tête de Dummy 13). Os : `thorax` (fixe) → `cervicales` → `tete`. Le cou de Dummy 13
(frame-neck) n'est plus monté.

## 3. Centres de rotation (repère squelette, cm)

| rotule | x | y | z | × H |
|---|---:|---:|---:|---:|
| r1 (pivot bas) | 0 | −11,37 | 133,18 | 0,8324 |
| r2 (pivot de tête, passe 1) | 0 | −11,37 | 144,99 | 0,9062 |

y = axe du cou mesuré ; Dummy 13 : y = −6,62 (sur la peau de la nuque).

## 4. Amplitudes

Voir docs/FR3DV2-4-colonne-cou.md §3.

## 5. Dimensions (`ROTULE`, `fr3d/articulations/a4_cou.py`)

| paramètre | valeur | unité |
|---|---:|---|
| `rayon_bille` / `jeu_radial` / `epaisseur_coque` | 0,7 / 0,03 / 0,3 | cm |
| `couverture_deg` / `rayon_col` | 115 / 0,35 | ° / cm |
| `profondeur_plateau` / `epaisseur_plateau` | 1,7 / 0,35 | cm |
| `rayon_doigts` / `rayon_doigt` / `rayon_bout` | 1,5 / 0,2 / 0,28 | cm |
| `rayon_plots` / `rayon_ergot` / `rayon_plot` | 2,15 / 0,22 / 0,22 | cm |
| `butee_flexion_deg` / `butee_extension_deg` | 25,5 / 30,5 | ° par rotule |
| `butee_inclinaison_deg` / `butee_torsion_deg` | 23 / 40,5 | ° par rotule, de chaque côté |
| `RAYON_MEMBRURE` / `ENTREE_DUMMY13` | 0,55 / 2,0 | cm |
| `RAYON_CUVETTE_DUMMY13_CM` / `GARDE_CUVETTE_CM` | 3,43 / 0,1 | cm |
| `AXE_COU_Y_CM` (mesuré) | −11,37 | cm |

Dérivés : doigt avant 0,858 cm sous le centre, arrière 0,764, latéraux 0,906 ; ergot 0,550 ; plots à 52,2° de
l'ergot ; plateau Ø 4,46 cm décalé de 0,35 cm vers l'avant, son coin le plus loin à 3,30 cm du pivot (< 3,33).

## 6. Contrôles

`python build.py` : `A4_cou : contrôles propres` (dont : plateau dans la cuvette de Dummy 13), `A4_cou 3.` à
`A4_cou 6.` (docs/FR3DV2-4-colonne-cou.md §5).

## 7. Images

`content/rendus/FR3DV2-4-passe-4/` : `face-max-cou.png`, `trois-quarts-max-cou.png`, `profil-max-cou.png`.
