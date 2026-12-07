# A1 — Colonne (rachis lombaire et torsion du tronc)

**Code** A1 · **Titre** Colonne · **Statut** `provisoire` · **Fichier** `fr3d/articulations/a1_lombaire.py`
(liaison commune : `fr3d/articulations/rotule_butees.py`) · **Commit** : celui de la PR FR3DV2-4 étape 4.
Chiffres : `python build.py` (contrôles `A1_lombaire …`) et `fr3d/articulations/mesures_a1_a4.json` (scène
`fr3d/blender/scene_colonne_cou.py`). Détail et mesures de la silhouette : docs/FR3DV2-4-colonne-cou.md.

## 1. Principe mécanique

Une colonne, pas une charnière : **quatre rotules à butées identiques**, empilées entre le bassin et la base du
thorax, se partagent chaque mouvement à parts égales. Une rotule :

- **mâle** (os du bas) : bille Ø 1,6 cm sur un col, qui sort d'un **plateau** ; deux **plots** sur le plateau ;
- **femelle** (os du haut) : **coque** sphérique creuse autour de la bille, ouverte vers le bas, couverture 115° :
  sa lèvre retient la bille (emboîtement) ; une **couronne** au-dessus, d'où pendent **quatre doigts** (avant,
  arrière, gauche, droit) terminés par une sphère, et un **ergot** derrière l'axe (`ergot_arriere` : l'avant reste
  libre pour l'avant-bras en rotation interne d'épaule — marge FR3DV2-6).

Flexion : le doigt avant descend sur le plateau ; extension : le doigt arrière ; inclinaison : le doigt du côté ;
torsion : les doigts tournent à hauteur constante, l'ergot vient sur un plot. Chaque doigt est réglé en longueur
pour toucher à l'angle voulu (formule exacte dans le docstring de `rotule_butees.py`). A2 (rachis thoracique) n'est
pas construit à part (thorax rigide) ; A3 (torsion) est la rotation axiale des mêmes rotules.

## 2. Pièces

Par rotule `rK` (K = 1..4) : `FR2_sq_lombaire_rK_bille`, `_col_bille`, `_plateau`, `_plot_gauche`, `_plot_droit`
(**mâle**, os du bas) ; `_coque`, `_couronne`, `_doigt_*`, `_bout_*`, `_ergot` (**femelle**, os du haut).
Plus `membrure_1..3` (une par vertèbre), `equerre_bassin` (os `bassin`, vers le bassin de Dummy 13) et
`equerre_thorax` (os `thorax`, vers la cuvette basse de la poitrine de Dummy 13 : le thorax s'allonge vers le bas).

| os | rotule du dessous | rotule du dessus |
|---|---|---|
| `bassin` (fixe) | — | r1 (mâle) |
| `lombaire_1`, `lombaire_2`, `lombaire_3` | rK (femelle) | rK+1 (mâle) |
| `thorax` | r4 (femelle) | — |

La taille et l'abdomen de Dummy 13 ne sont plus montés.

## 3. Centres de rotation (repère squelette, cm)

| rotule | x | y | z | × H |
|---|---:|---:|---:|---:|
| r1 | 0 | −9,70 | 88,04 | 0,5502 |
| r2 | 0 | −9,70 | 93,37 | 0,5836 |
| r3 | 0 | −9,70 | 98,71 | 0,6169 |
| r4 = base du thorax | 0 | −9,70 | 104,05 | 0,6503 |

z(r4) = base du thorax **mesurée** sur la silhouette ; y = profondeur du centre de hanche **mesurée** (la colonne
est à l'aplomb de la hanche) ; r1 = hanche + 6,9 cm ; rotules également espacées (5,34 cm).

## 4. Amplitudes

Voir docs/FR3DV2-4-colonne-cou.md §2 (tableau de correspondance, mesuré par `python build.py`).

## 5. Dimensions (`ROTULE`, `fr3d/articulations/a1_lombaire.py`)

| paramètre | valeur | unité | plage de réglage (squelette masculin) |
|---|---:|---|---|
| `rayon_bille` / `jeu_radial` / `epaisseur_coque` | 0,8 / 0,03 / 0,35 | cm | bille 0,8 – 1,0 |
| `couverture_deg` (emboîtement) | 115 | ° | fixe (> 90) |
| `rayon_col` | 0,4 | cm | fixe |
| `profondeur_plateau` / `epaisseur_plateau` | 1,9 / 0,4 | cm | — |
| `rayon_doigts` / `rayon_doigt` / `rayon_bout` | 1,6 / 0,22 / 0,3 | cm | — |
| `rayon_plots` / `rayon_ergot` / `rayon_plot` | 2,4 / 0,25 / 0,25 | cm | — |
| `ergot_arriere` | oui | — | — |
| `butee_flexion_deg` / `butee_extension_deg` | 20,5 / 6,75 | ° par rotule | |
| `butee_inclinaison_deg` / `butee_torsion_deg` | 9,25 / 11,75 | ° par rotule, de chaque côté | |
| `NOMBRE_ROTULES` | 4 | — | 4 – 5 (un torse plus long : une rotule de plus) |
| `PREMIERE_ROTULE_SUR_HANCHE_CM` | 6,9 | cm | |
| `HAUTEUR_BASE_THORAX_CM` (mesurée) | 104,05 | cm | se remesure sur la silhouette |
| `PROFONDEUR_HANCHE_Y_CM` (mesurée) | −9,70 | cm | se remesure sur la silhouette |
| `RAYON_MEMBRURE` | 0,7 | cm | |

Dérivés (calculés) : doigt avant 1,110 cm sous le centre, arrière 1,422, latéraux 1,361 ; ergot 1,405 (derrière) ;
plots à 23,7° de part et d'autre de l'ergot ; plateau Ø 4,74 cm décalé de 0,37 cm vers l'arrière.

## 6. Contrôles

`python build.py` : `A1_lombaire : contrôles propres` (jeux, emboîtement, doigts constructibles, aucun doigt
sur le col, plots hors du cercle des doigts), `A1 1.` à `A1_lombaire 5.` (voir docs/FR3DV2-4-colonne-cou.md §5),
et les contrôles communs (maillages fermés, aucune collision au repos, empreinte Python = Blender).

## 7. Images

`content/rendus/FR3DV2-4-passe-4/` : `face-max-colonne.png`, `trois-quarts-max-colonne.png`,
`profil-max-colonne.png`.
