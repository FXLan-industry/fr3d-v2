# C4 — Orteils

**Code** C4 · **Titre** Orteils · **Statut** `livre` (`validé` — **jugé par Pepper le 2026-12-08**, sur la cohérence et la capacité de mouvement de l'ossature ; aucun écart déclaré) · **Fichier** `fr3d/articulations/c4_orteils.py` ·
**Commit** : celui de la PR FR3DV2-4 étape 6. Chiffres : `python build.py` (contrôles `C4 0.` à `C4 6.`) et
`fr3d/articulations/mesures_c4.json` (scène `fr3d/blender/scene_orteils.py`). H = 160,00 cm.

> **Statut `livre` — jugé par Pepper le 2026-12-08.** Tant qu'on est sur l'ossature, il n'y a pas d'esthétique à
> juger, seulement la cohérence et la capacité de mouvement : c'est Pepper qui valide l'ossature, Tony sera sollicité
> au moment des coques. Décision : **talon de référence 4 cm** — la MTP y garde 47,18° pour le roulement, au-dessus du
> minimum fonctionnel de la marche (45°). **5 cm n'est pas retenu en l'état** (43,63° < 45°) : il reviendra seulement
> avec une chaussure à bout relevé, traitée dans **FR3DV2-24** ; la pose de 5 cm reste mesurée, comme preuve.
> **La butée de la MTP ne bouge pas** (cible 60°, butée 61°) : on ne relève pas une butée pour faire passer une pose.
> Toutes les amplitudes atteignent leur cible (§ 4) : aucun écart à déclarer. Aucune butée, cible ni pièce ne change.
> **Restent ouverts** (un statut `livre` ne les referme pas) : la **tête des métatarsiens à 73 %** de la longueur du
> pied (hypothèse, non mesurable sur la silhouette, § 3) et l'**axe oblique des têtes 2 à 5** (« low gear », dette, § 1).

## 1. Principe mécanique — une charnière sur l'axe transverse des 1re et 2e têtes

La métatarso-phalangienne (MTP) est une **charnière** : les orteils tournent autour d'un axe, rien d'autre.

**L'axe (décision 4, tranchée)** : l'**axe transverse passant par les têtes des 1er et 2e métatarsiens** (Bojsen-Møller
1979, *Calcaneocuboid joint and stability of the longitudinal arch of the foot at high and low gear push off*, J Anat
129:165–176 : le « high gear »). Dans le repère du squelette, il est **parallèle à X**, à la position (y, z) de la tête
du 1er métatarsien, le bout de la barre `avant_pied` de C3. La **ligne de coupe des coques** (FR3DV2-24) suit cet axe.
**Dette** : l'axe oblique des têtes 2 à 5 (« low gear ») n'est pas construit.

Pièces mâle et femelle, **C3 inchangé** :

- **pied (fixe), mâle** : un tenon plein centré sur l'axe, où entre la barre `avant_pied` de C3 (même os : le
  recouvrement est voulu), l'axe qui le traverse, et la butée — une traverse (`pont_butee`) à 1,7 cm de l'axe, relevée de
  **35° au-dessus de la barre** du pied et portée par un bras (`bras_pont`) dans le plan médian du tenon ;
- **orteils (mobile), femelle** : deux joues percées qui tournent sur l'axe de part et d'autre du tenon (jeu axial),
  une traverse avant (`pont_avant`) qui les réunit devant le tenon, la barre des phalanges jusqu'au bout des orteils,
  et quatre becs (un par joue et par sens) qui viennent sur `pont_butee`.

Emboîtement : les joues sont enfilées sur l'axe et prises de part et d'autre du tenon ; elles ne peuvent que tourner.
Chaque butée porte sur une **surface dédiée** (becs contre `pont_butee`), jamais sur l'axe (relevé dans la scène,
`butee_contact`).

**Pourquoi le pont est relevé de 35°.** Posé sur la barre du pied (0°), le bec de flexion pointait vers le sol à
l'extension 61°, pied à plat : 0,09 cm au-dessus de z = 0 (première passe de la scène). Positif, donc conforme, mais
une coque autour de ce bec passerait sous la semelle. Relevé de 35°, il reste à **0,47 cm** (mesuré, scène et Python).

## 2. Pièces

| pièce | rôle | os |
|---|---|---|
| `tenon`, `axe`, `pont_butee`, `bras_pont` | **mâle** (tenon, axe, butée) | `FR2_os_pied` |
| `joue_laterale`, `joue_mediale`, `pont_avant` | **femelle** (chape des orteils) | `FR2_os_orteils` |
| `phalanges`, `bout` | les orteils jusqu'à leur bout | orteils |
| `bec_extension_laterale/_mediale`, `bec_flexion_laterale/_mediale` | becs de butée | orteils |

Os : `FR2_os_orteils.L/.R`, parent `FR2_os_pied` (`fr3d/squelette.py`). Niveau de jambe `orteils`
(`fr3d/blender/jambes.py`), après `pied` : chaîne hanche → genou → talo-crurale → sous-talienne → MTP.

## 3. Centre de rotation

| | repère squelette, côté gauche (cm) |
|---|---|
| MTP (axe transverse) | **(9,45 ; −16,71 ; 1,80)** = `c3_cheville.tete_metatarsiens` |
| bout des orteils (centre du bout de la barre) | (9,45 ; −22,00 ; 1,00) |

**La tête des métatarsiens est non mesurable sur la silhouette.** Protocole commité avant la
mesure (`docs/FR3DV2-4-etape6-c4.md` § 1), mesure `fr3d/blender/mesure_pied.py` -> `fr3d/exploration/mesures_pied.json`,
décision rejouée par le build (`C4 1.`). Le bord médial du pied de la silhouette n'a **aucun renflement** (il s'écarte
de façon monotone, 10,00 -> 12,45 cm de 0,45 L à 0,95 L) : la 1re tête est non mesurable, la règle s'arrête là, la
position reste l'**hypothèse source de C3** : 73 % de la longueur du pied depuis le talon (y = −16,71). La hauteur
z = 1,80 cm est une **hypothèse** (une peau ne dit pas où est le centre d'un os) ; contrôlée dans l'épaisseur de
l'avant-pied au droit de la tête (0,01 à 3,94 cm).

## 4. Amplitudes (mesurées, dichotomie 0,1°)

| mouvement | axe (côté L) | cible | butée | surface |
|---|---|---:|---:|---|
| extension (les orteils montent) | −X | **60°** | **61,0°** | `bec_extension_*` / `pont_butee` |
| flexion (les orteils descendent) | +X | **0°** (butée explicite) | **0,5°** (le jeu) | `bec_flexion_*` / `pont_butee` |

- 60° avec ~1° de marge, comme C3 (51° pour 50°) ; **45° est le minimum fonctionnel de la marche, pas l'amplitude
  humaine** : il n'est la cible de rien.
- Flexion : **butée explicite à 0°** (0,5° = le jeu de la butée, comme l'extension du genou C2). Pied levé, rien ne
  retient l'orteil : sans elle, il passerait sous la semelle.
- G = D (mesuré des deux côtés). Les orteils ne touchent le corps à aucun angle jusqu'à la butée + 40° (scène).

| butée | distance minimale | paire (du maillage) |
|---|---:|---|
| extension 61,0° | 0,16 cm (0,0010 H) | `FR2_sq_orteils_joue_mediale.L / FR2_sq_cheville_avant_pied.L` |
| flexion 0,5° | 0,16 cm (0,0010 H) | idem |

**La paire la plus proche est triviale** : la joue médiale des orteils contre la barre du même pied, à la même distance
à toutes les positions (la joue est un disque autour de l'axe). Ce n'est pas elle qui informe FR3DV2-24 : c'est
**l'axe, sa position, l'amplitude et le sol** (`mesures_c4.json`, clés `axe` et `sol`).

## 5. Dimensions (cm)

| paramètre | valeur | plage de réglage (squelette masculin) |
|---|---:|---|
| axe / alésage des joues (jeu radial) | 0,25 / 0,28 (0,03) | 0,25 – 0,35 |
| tenon (rayon, largeur) | 0,9, 1,6 (> Ø 1,2 de la barre de C3) | suit la barre de C3 |
| joues (rayon, épaisseur, jeu axial) | 1,1, 0,5 (0,05) | rayon ≤ hauteur de la tête − 0,5 |
| pont de butée (distance, angle, rayon) ; becs | 1,7, −35°, 0,4 ; 0,22 | angle réglable (marge au sol) |
| pont avant (distance, rayon) ; phalanges | 1,5, 0,4 ; 0,45 | |
| bout des orteils (y, z) | −22,00, 1,00 | suit la longueur du pied |
| inclinaison du pied au repos | **0°** (pied à plat, talon à 0) | `INCLINAISON_PIED_REPOS_DEG` — décision 8 |

**Inclinaison du pied au repos (décision 8).** Le repos de l'ossature nue reste pied à plat, semelle à z = 0
(`INCLINAISON_PIED_REPOS_DEG = 0`) : une ossature nue posée sur un talon flotterait, aucune chaussure n'existe avant
FR3DV2-24.

**Pose talonnée (passe du pied, décision de Tony du 2026-12-08).** 1,60 m pieds nus, mesurés depuis la semelle ; talon
de 4 à 5 cm, chaussure de ville sobre ; 7 cm écarté. `pose_talon(hauteur)` produit une **pose mesurée** :
le pied tourne de `alpha = asin(h / levier)` autour de l'**appui de l'avant-pied** (le sol sous l'axe de la MTP), seul
appui ; levier = assise du talon (arrière du talon de la silhouette, y +0,0364, maillage : `mesures_c1_c3.json`) ->
appui = **16,7464 cm** ; cheville en flexion plantaire de alpha, MTP en extension de alpha (orteils parallèles au
sol) ; le corps entier est translaté de ce dont monte la cheville. Chiffres (Python, rejoués dans la scène
`scene_orteils`, poses `talon_4cm` et `talon_5cm` de `mesures_c4.json`) :

| talon | alpha | corps (y, z) | MTP : pris / reste à la butée 61° | cheville : pris / reste à la butée 51° |
|---|---:|---|---|---|
| 4 cm | **13,8191°** | −2,2965 ; +2,4072 cm | 23 % de la cible / **47,18°** (≥ 45°, minimum de la marche) | 28 % / 37,18° |
| 5 cm | **17,3718°** | −2,9751 ; +2,9309 cm | 29 % / **43,63°** (< 45° : **minimum de la marche non tenu**) | 35 % / 33,63° |

La butée (61°), la cible (60°) et l'axe de la MTP ne changent pas : c'est la pose qui change, pas l'articulation.
**Décision de Pepper (2026-12-08)** : 4 cm est le talon de référence (`HAUTEUR_TALON_REFERENCE_CM`) ; 5 cm renvoyé à
FR3DV2-24 (chaussure à bout relevé) ; butée de la MTP inchangée.
Analyse et planches : `docs/FR3DV2-4-passe-pied.md`, `content/rendus/FR3DV2-4-passe-11/`.

## 6. Contrôles

`python build.py` : propres (jeux, ponts hors de la course, bec dans sa joue, butée d'extension dans ]60 ; 62°],
butée de flexion dans ]0 ; 1°], axe transverse, rien sous le sol au repos, inclinaison au repos nulle) ; communs
(maillages, collisions au repos, amplitudes, miroir) ; `C4 1.` à `C4 6.` (tête des métatarsiens, amplitudes, scène,
sol en Python et en scène, poses d'acceptation, dégagement). Tests : `tests/test_orteils.py`.

## 7. Images

`content/rendus/FR3DV2-4-passe-7/` : `face-max-orteils.png`, `trois-quarts-max-orteils.png`, `profil-max-orteils.png`
(repos ; extension G / flexion D à la butée) et `profil-60-orteils.png` (pied à plat contre demi-pointe), chacune avec
deux encarts du pied à échelle fixe (×4) dans la marge grise.

`content/rendus/FR3DV2-4-passe-11/` (passe du pied) : `<vue>-repos-pied.png`, `<vue>-14-pied.png` (talon 4 cm),
`<vue>-17-pied.png` (talon 5 cm) de face, trois-quarts et profil, même cadre pour les trois poses d'une vue, encart du
pied gauche (×2) ; `planche-ensemble-pied.png` : les trois profils côte à côte. Contrôles : `passe du pied — 1.` et
`— 2.` de `python build.py`.
