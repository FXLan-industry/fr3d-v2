# C2 — Genou

**Code** C2 · **Titre** Genou · **Statut** `provisoire` · **Fichier** `fr3d/articulations/c2_genou.py` · **Commit** :
celui de la PR FR3DV2-4 étape 5, PR B. Chiffres : `python build.py` (contrôles `C2_genou …`, `C1/C2/C3 …`) et
`fr3d/articulations/mesures_c1_c3.json` (scène `fr3d/blender/scene_jambes.py`). H = 160,00 cm.

## 1. Principe mécanique

Une **charnière** : un seul degré de liberté, pas de rotule. Le tibia tourne autour d'un axe horizontal,
perpendiculaire au plan de profil, posé **2,5 mm derrière la ligne hanche–cheville** (distance signée mesurée
**+0,2496 cm**, contrôle `C2_genou 3.`). Une charge qui passe par la hanche et la cheville passe donc devant l'axe :
elle pousse le genou en extension, et la butée d'extension la reprend — c'est ce qui fait tenir la jambe tendue.

**« Tenue » est géométrique ici** : la chaîne n'a pas d'effort (aucune masse, aucun couple). On vérifie la position
de l'axe par rapport à la ligne de charge et l'existence de la butée, pas un équilibre.

**« Charnière + vis » de la feuille de route : tranché — vis de serrage.** L'axe est une vis à épaulement
(`vis_axe`, `tete_vis` côté latéral, `ecrou` côté médial) qui serre les joues sur le tenon : elle règle la friction
qui fait tenir une pose. La rotation axiale du tibia en flexion n'est pas construite : ce serait un second degré de
liberté, et la décision de l'étape 5 est « un degré de liberté ». Elle reste possible plus tard (module à part).

**Valgus.** Une charnière n'a pas de valgus. Il se mesure sur l'axe de la charnière : écart à l'horizontale **0°**,
écart à la perpendiculaire de l'axe mécanique (hanche -> cheville) **0°** (contrôlés). L'angle visible des cuisses
(genoux rapprochés) est renvoyé aux **coques**, pas au squelette.

Emboîtement : le tenon est pris entre les deux joues et enfilé sur la vis (jeu radial 0,03 cm, jeu axial 0,05 cm) :
il ne peut que tourner (contrôlé : une rotation de 4° autour de Y ou de Z touche aussitôt).

## 2. Pièces

| pièce | rôle | os |
|---|---|---|
| `FR2_sq_genou_joue_laterale/_mediale.L/.R` | **femelle** — chape | `FR2_os_femur.L/.R` |
| `FR2_sq_genou_bras_chape_lateral/_medial` | bras de chape (joues -> pont) | fémur |
| `FR2_sq_genou_pont_butee` | **surface de butée** (flexion et extension) | fémur |
| `FR2_sq_genou_vis_axe`, `_tete_vis`, `_ecrou` | vis de serrage (l'axe) | fémur |
| `FR2_sq_genou_fut_femur` | fût du fémur, entre dans la cuisse de Dummy 13 (coupée) | fémur |
| `FR2_sq_genou_tenon` | **mâle** — tourne sur la vis | `FR2_os_tibia.L/.R` |
| `FR2_sq_genou_fut_tibia` | fût du tibia, entre dans le tibia de Dummy 13 (coupé) | tibia |
| `FR2_sq_genou_bec` | bec d'extension | tibia |

## 3. Centre de rotation

Repère squelette, côté gauche : **(9,45 ; −7,26 ; 42,00) cm** — hauteur de l'ossature ; profondeur = la ligne
hanche (−9,70 ; 81,14) – cheville (−5,63 ; 8,27) à 42,00 cm (−7,51), reculée de 0,25 cm. Côté droit : miroir.
Le clip double de Dummy 13 (deux axes à 38,46 et 45,55 cm) n'est plus monté.

| profondeur (y, cm) | ossature avant (PR A) | après | silhouette | écart résiduel |
|---|---:|---:|---:|---:|
| genou | −6,62 | **−7,26** | −7,51 | **+0,25** (le recul voulu de l'axe) |
| cheville | −6,62 | **−5,63** | −5,63 | **0,00** |

Les membrures de Dummy 13 ne bougent pas : ce sont les liaisons (fûts de C2 et C3) qui rejoignent les moignons.

## 4. Amplitudes (mesurées, `python build.py`, dichotomie 0,1°)

| mouvement | axe (côté L) | cible | butée mesurée | surface | état |
|---|---|---:|---:|---|---|
| flexion | +X | 140° | **141,0°** | fût du tibia / `pont_butee` | ok |
| extension | −X | 0° (pas d'hyperextension) | **0,5°** | `bec` / `pont_butee` | ok — jeu de la butée |

À la butée de flexion, la jambe ne touche rien : distance minimale **1,14 cm** (tibia / cuisse de Dummy 13,
`D13_shin.L / D13_thigh.L`) ; premier contact du corps à 147,0° (scène).

## 5. Dimensions (cm)

| paramètre | valeur | plage de réglage (squelette masculin) |
|---|---:|---|
| recul de l'axe derrière la ligne de charge | 0,25 | 0,2 – 0,3 (contrôlé) |
| vis (rayon) / jeu radial / jeu axial | 0,60 / 0,03 / 0,05 | fixe |
| tenon : rayon / largeur | 2,0 / 3,0 | 2,0 – 2,6 / 3,0 – 3,6 |
| joue : épaisseur | 0,9 | 0,9 – 1,1 |
| pont de butée : rayon | 1,0 | fixe |
| fûts fémur / tibia : rayon | 1,2 / 1,2 | 1,2 – 1,5 (dans la membrure : demi-épaisseur 1,83) |
| bec : rayon | 0,5 | fixe |
| butées flexion / extension | 141° / 0,5° | réglables (position du pont, angle du bec) |

Section : charnière Ø 4,0 cm pour un genou de 10,82 cm de profondeur (`section_genou_profondeur`).

## 6. Contrôles

`python build.py` : propres (jeux > 2 × flèche de corde, pont hors de la course du tenon, recul 0,2 à 0,3 cm, valgus
nul sur l'axe, butée d'extension dans ]0 ; 1°], fûts dans les membrures de Dummy 13) ; communs (pièces fermées, aucune
collision au repos, amplitudes, miroir exact) ; scène (`C1/C2/C3 1.` à `5.`). Tests : `tests/test_jambe.py`.

## 7. Images

`content/rendus/FR3DV2-4-passe-6/` : `face-max-jambe.png`, `trois-quarts-max-jambe.png`, `profil-max-jambe.png` ;
poses fonctionnelles `*-90-assise.png`, `*-140-genoux.png`, `*-90-fente.png`.
