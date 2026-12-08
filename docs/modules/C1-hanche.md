# C1 — Hanche

**Code** C1 · **Titre** Hanche · **Statut** `provisoire` · **Fichier** `fr3d/articulations/c1_hanche.py` ·
**Commit** : celui de la PR FR3DV2-4 étape 5, PR B (remplace la hanche d'essai de FR3DV2-3, docs/MODULE.md).
Chiffres : `python build.py` et `fr3d/articulations/mesures_c1_c3.json` (scène `fr3d/blender/scene_jambes.py`).
H = 160,00 cm.

## 1. Principe mécanique

Une **rotule** (trois degrés de liberté) à **coque ajourée** : le mécanisme de l'épaule B2, réglé pour une hanche.
Un cotyle plein qui retient sa tête ne laisse au col qu'un cône de moins de 90° d'ouverture ; flexion (120°) +
extension (20°) font 140° dans le plan de profil. On inverse la rotule :

- **mâle, fixe (os bassin)** : la bille, centrée sur le centre de hanche, portée par une tige horizontale vers le
  dedans, qui entre dans la barre de bassin de Dummy 13 (coupée : ses billes de Ø 7,1 cm à 1,60 m sont parties) ;
- **femelle, mobile (os fémur)** : une coque creuse en cinq pièces, percée de **lumières** où passe la tige ; le fût
  du fémur en part et entre dans la cuisse de Dummy 13 (coupée à ses deux bouts).

Flexion / extension = rotation autour de la tige : aucune lumière, deux butées fixes en dedans de la coque arrêtent
le fût. Abduction : la tige monte dans une lumière méridienne qui s'arrête à la butée ; adduction : elle y descend sous
l'équateur ; rotations : elle glisse dans la lumière équatoriale. Calotte haute, fond et pourtour **retiennent** la
bille (emboîtement). Parois exactes (cônes, demi-plans) : jeux constants.

**Repère** : l'axe polaire de la coque est l'**axe mécanique** du membre (hanche -> cheville, 3,20° en profil, le bas
en arrière) ; les rotations tournent autour de lui.

**Adduction : « à mesurer »** — la feuille de route n'a pas de cible. **Protocole écrit : l'autre jambe est fixée au
repos (debout)** pendant toutes les mesures, adduction comprise. La valeur atteinte est celle du premier contact avec
l'autre jambe, mesurée dans la scène (**11,38°**, tibia contre tibia) ; la butée est posée avant : **9,0°**.

## 2. Pièces

| pièce | rôle | os |
|---|---|---|
| `FR2_sq_hanche_rotule.L/.R` | **mâle** — bille Ø 4,6 cm | `FR2_os_bassin` |
| `FR2_sq_hanche_tige.L/.R` | tige vers la barre de bassin | bassin |
| `FR2_sq_hanche_bras_butee_*`, `_butee_flexion`, `_butee_extension` | butées de flexion / extension | bassin |
| `FR2_sq_hanche_coque_pole/_haut/_bande/_bas/_fond.L/.R` | **femelle** — coque ajourée | `FR2_os_femur.L/.R` |
| `FR2_sq_hanche_fut_femur.L/.R` | fût du fémur (vers la cuisse de Dummy 13) | fémur |

## 3. Centre de rotation

Repère squelette, côté gauche : **(9,45 ; −9,70 ; 81,14) cm**. Profondeur **−9,70 cm = meilleure estimation à
± 1,59 cm** (PR A : trois constructions de −11,19 à −8,01 cm ; recoupement indépendant non concluant,
`fr3d/exploration/mesures_pivot_photos.json`). Hauteur : le pli de l'aine mesuré (81,14 cm). La pièce de hanche de
Dummy 13 n'est plus montée.

## 4. Amplitudes (mesurées, `python build.py`, dichotomie 0,1°) — G = D

| mouvement | cible | butée mesurée | surface de butée | distance jambe–corps à la butée | paire |
|---|---:|---:|---|---:|---|
| flexion | 120° | **121,4°** | fût / `butee_flexion` | 7,68 cm | `D13_thigh.L / D13_forearm.L` |
| extension | 20° | **20,6°** | fût / `butee_extension` | 8,20 cm (2,93 avec la main de Dummy 13) | `D13_thigh.L / FR2_sq_main_paume.L` |
| abduction | 45° | **45,9°** | tige / `coque_pole` | **0,7158 cm** (bras écarté de 7,0°) ; 0,3441 cm et 10,5° avec la main de Dummy 13 | `D13_thigh.L / FR2_sq_main_majeur_bout.L` |
| adduction | **à mesurer** | **9,0°** (premier contact : 11,38°) | tige / `coque_fond` | 2,68 cm | `D13_shin.L / D13_shin.R` |
| rotation interne (genou 90°) | 35° | **35,9°** | tige / `coque_bande` | 6,72 cm (3,39) | `D13_thigh.L / FR2_sq_main_majeur_mcp_joue_c.L` |
| rotation externe (genou 90°) | 45° | **45,9°** | tige / `coque_bande` | 6,77 cm (5,00) | `D13_thigh.L / FR2_sq_main_pouce_cmc_axe.L` |

Depuis la PR B de l'étape 8, la scène monte la main B5 (`mesures_c1_c3.json`, section `avant_apres` : avant = main de
Dummy 13, chaque écart avec sa cause, ici toujours « main ») ; entre parenthèses, la valeur avec la main de Dummy 13.

Distance « jambe » : ce que le mouvement fait tourner, coque de hanche retirée (le segment), contre tout le reste de
l'ossature. La coque, sphère autour du centre, reste à **1,28 cm** de la barre de bassin dans toutes les poses
(`FR2_sq_hanche_coque_fond.L / D13_hips` ; 1,10 cm en adduction et en rotation) : c'est la distance minimale os contre
os à chaque butée, positive partout.

**Abduction et bras.** Bras pendant, la cuisse touche la main B5 à **31,25°** d'abduction (19,0° avec la main de
Dummy 13). À la butée (45,9°), l'épaule écarte le bras de **7,0°** (6,31° nécessaires, mesuré ; 10,5° avec la main de
Dummy 13). Cette marge est **conditionnelle** à la pose du bras et **sous l'incertitude** du centre de hanche
(table des dégagements, `fr3d/articulations/degagements.json`) : comme pour l'inclinaison du tronc (étape 4), chez l'humain la
main glisse sur la cuisse ; ici, sans coque, c'est l'épaule qui la décolle. Information de conception.

## 5. Dimensions (cm)

| paramètre | valeur | plage de réglage (squelette masculin) |
|---|---:|---|
| bille / jeu radial / coque | 2,3 / 0,03 / 0,6 | 2,3 – 2,8 / fixe / 0,6 – 0,8 |
| tige / jeu de lumière | 0,7 / 0,05 | 0,7 – 0,9 / fixe |
| demi-ouverture méridienne | 30° | fixe |
| butées flex. / ext. / abd. / add. / RI / RE | 121 / 21 / 46 / 9 / 36 / 46° | la butée d'adduction suit le contact mesuré |
| fût du fémur | 1,1 | 1,1 – 1,5 (dans la cuisse de Dummy 13 : demi-épaisseur 1,83) |
| butées : distance / rayon / bras | 5,5 / 0,5 / 0,4 | |

Sections : coque Ø 5,86 cm ≤ la moitié de la profondeur de la cuisse (16,25 cm, `section_cuisse_profondeur`) —
contrôlé ; aucune bille recopiée de Dummy 13.

## 6. Contrôles

Propres (jeux > 2 × flèche de corde, lumières cohérentes, sections, fût dans la cuisse, coque hors de la barre de
bassin) ; communs (pièces fermées, aucune collision au repos, miroir exact) ; `C1/C2/C3 1.` (amplitudes, adduction
avant le contact), `2.` (aucun contact à aucun fond de course, paire nommée, surface de butée), `4.` (dégagement),
`5.` (poses). Tests : `tests/test_jambe.py`.

## 7. Images

`content/rendus/FR3DV2-4-passe-6/face-max-hanche.png`, `trois-quarts-max-hanche.png`, `profil-max-hanche.png` ;
poses `*-90-assise.png`, `*-90-fente.png`.
