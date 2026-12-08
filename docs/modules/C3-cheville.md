# C3 — Cheville

**Code** C3 · **Titre** Cheville · **Statut** `livre` (`validé` — **jugé par Pepper le 2026-12-08**, sur la cohérence et la capacité de mouvement de l'ossature ; aucun écart déclaré) · **Fichier** `fr3d/articulations/c3_cheville.py` ·
**Commit** : celui de la PR FR3DV2-4 étape 5, PR B. Chiffres : `python build.py` et
`fr3d/articulations/mesures_c1_c3.json` (scène `fr3d/blender/scene_jambes.py`). H = 160,00 cm.

> **Statut `livre` — jugé par Pepper le 2026-12-08.** Tant qu'on est sur l'ossature, il n'y a pas d'esthétique à
> juger, seulement la cohérence et la capacité de mouvement : c'est Pepper qui valide l'ossature, Tony sera sollicité
> au moment des coques. La décision repose sur la course mesurée de la pose talonnée (`docs/FR3DV2-4-passe-pied.md`
> § 3.1) : **la cheville tient le talon de 4 cm et de 5 cm avec de la réserve — 37,2° et 33,6° restent avant la butée
> de flexion plantaire (51°)** ; le talon de référence retenu est 4 cm (C4). Toutes les amplitudes atteignent leur
> cible (§ 4) : aucun écart à déclarer. Aucune butée, cible ni pièce ne change avec ce statut.
> **Reste ouvert** (un statut `livre` ne le referme pas) : le **besoin de flexion plantaire du pré-envol**, « à
> mesurer » (aucune source lue dans le dépôt).

## 1. Principe mécanique — tranché : deux axes en série, pas un cardan

Un cardan (deux axes concourants, comme le croisillon du poignet B4) ferait pivoter le pied en inversion autour du
centre de la cheville, sous les malléoles : trop haut, trop en avant. La cheville humaine a deux axes distincts, l'un
sous l'autre. On les construit tels quels, **dans cet ordre** :

1. **tibia -> talus : charnière talo-crurale**, axe X (horizontal, transversal) au centre de cheville ; flexion
   dorsale et plantaire ;
2. **talus -> pied : charnière sous-talienne**, 3,5 cm sous la première (0,3 cm derrière), d'axe **oblique** :
   **42° au-dessus de l'horizontale** vers l'avant et **23° en dedans** de l'axe du pied (Inman 1976, *The Joints of
   the Ankle* : 41 ± 9° et 23 ± 11°) ; inversion et éversion autour de cet axe. L'obliquité est relue sur l'axe
   construit (contrôle propre) ; le pied seul tourne en inversion / éversion, le talus et le pied en flexion.

Inverser l'ordre ferait basculer l'axe d'inversion avec la flexion plantaire autrement que chez l'humain : non retenu.

Chaque butée porte sur une **surface dédiée**, jamais sur un axe : becs du talus contre le pont de la chape du tibia
(flexions), becs du talus contre le pont de la chape du pied (inversion, éversion) — relevé dans la scène
(`butee_contact`).

## 2. Pièces

| pièce | rôle | os |
|---|---|---|
| `joue_laterale`, `joue_mediale`, `bras_chape_*`, `pont_butee`, `axe_tc` | **femelle** talo-crurale (chape, axe, butée) | `FR2_os_tibia` |
| `fut_tibia` | entre dans le tibia de Dummy 13 (coupé) | tibia |
| `tenon_tc`, `bec_dorsal`, `bec_plantaire` | **mâle** talo-crural, becs de butée | `FR2_os_talus` |
| `col_talus`, `col_talus_bas`, `coude_col`, `tenon_st`, `bec_inversion`, `bec_eversion` | col et **mâle** sous-talien | talus |
| `axe_st`, `joue_st_avant`, `joue_st_arriere`, `bras_joue_st_*`, `pont_st` | **femelle** sous-talienne | `FR2_os_pied` |
| `patte`, `noeud`, `talon`, `avant_pied` | le pied jusqu'au talon et à la tête des métatarsiens | pied |

Les orteils sont le module C4 (étape 6, `docs/modules/C4-orteils.md`) : la barre `avant_pied` entre dans son tenon,
C3 n'a pas changé. La pièce de cheville de Dummy 13 n'est plus montée.

## 3. Centres

| | repère squelette, côté gauche (cm) |
|---|---|
| talo-crurale (centre de cheville) | **(9,45 ; −5,63 ; 8,27)** — y = la cheville mesurée sur la silhouette ; z = l'ossature |
| sous-talienne | (9,45 ; −5,33 ; 4,77) |

**Asymétrie mesurée, écrite, pas lissée.** La cheville de la silhouette est à **8,25 cm à gauche** et **8,50 cm à
droite** (`hauteur_cheville`, côté droit par miroir du nuage), sur un repère en **plateau de 0,7 cm** (le renflement
de la malléole). L'ossature est à **8,27 cm des deux côtés** : pièce commune, construite à gauche, droite par miroir.
Écart −0,02 cm (G) / +0,23 cm (D), les deux dans le plateau : **l'asymétrie n'empêche pas la pièce commune.** Une
pièce par côté ne serait justifiée qu'au-delà du plateau.

**Profondeur.** La cheville de l'ossature était à −6,62 cm (plan des talons de Dummy 13) ; elle est à **−5,63 cm**,
la silhouette (écart résiduel **0,00 cm**). C'est la liaison qui résorbe l'écart : le fût du tibia de C3 rejoint le
tibia de Dummy 13, qui ne bouge pas.

**Pied.** Repères sur le pied de la silhouette relevé dans la scène (talon y +0,04 cm, bout des orteils −22,91 cm,
22,94 cm ; côté droit 22,80 cm) : barre du talon jusqu'à y −1,46 (1,5 cm devant l'arrière du talon), barre de
l'avant-pied jusqu'à la tête des métatarsiens, y −16,71, z 1,8.
Tête des métatarsiens (étape 6, avec C4) : NON MESURABLE sur la silhouette, hypothèse source gardée.
Protocole commité avant la mesure, règle de décision et chiffres : `docs/FR3DV2-4-etape6-c4.md` ; artefact
`fr3d/exploration/mesures_pied.json`. Le bord médial du pied de la silhouette n'a pas de renflement (monotone) : la
règle s'arrête à l'étape 1 et garde 73 % de la longueur du pied depuis le talon (y −16,71) ; z = 1,8 cm reste une
hypothèse (une peau ne dit pas où est le centre d'un os). Le paramètre `tete_metatarsiens_y` n'a donc pas changé ;
le build rejoue la décision (`C4 1.`). Contrôlé : les barres restent dans le pied de la silhouette.

**Inclinaison du pied au repos (décision 8 de l'étape 6)** : 0° — pied à plat, talon à 0, inchangée par la passe du
pied. Le talon de 4 à 5 cm (décision de Tony, 2026-12-08) est une **pose mesurée**, `c4_orteils.pose_talon(hauteur)` :
la cheville fournit une flexion plantaire de 13,8191° (4 cm) ou 17,3718° (5 cm), soit 28 % et 35 % de sa cible de
50° ; il reste 37,18° et 33,63° avant la butée de 51°. C3 n'est pas reconstruit. Voir `docs/modules/C4-orteils.md` § 5
et `docs/FR3DV2-4-passe-pied.md`.

## 4. Amplitudes (mesurées, dichotomie 0,1°)

| mouvement | axe | centre | cible | butée | surface |
|---|---|---|---:|---:|---|
| flexion dorsale | −X | talo-crural | 20° | **21,0°** | `bec_dorsal` / `pont_butee` |
| flexion plantaire | +X | talo-crural | 50° | **51,0°** | `bec_plantaire` / `pont_butee` |
| inversion | −u (u : 42° / 23°) | sous-talien | 20° | **21,25°** | `bec_inversion` / `pont_st` |
| éversion | +u | sous-talien | 20° | **21,25°** | `bec_eversion` / `pont_st` |

Aucune collision avec la jambe (scène, distance minimale, paire nommée) :

| butée | distance minimale | paire |
|---|---:|---|
| flexion dorsale 21,0° | **4,35 cm** (0,0272 H) | `FR2_sq_cheville_bec_dorsal.L / D13_shin.L` |
| flexion plantaire 51,0° | **4,29 cm** (0,0268 H) | `FR2_sq_cheville_bec_plantaire.L / D13_shin.L` |
| inversion 21,25° | **0,56 cm** (0,0035 H) | `FR2_sq_cheville_joue_st_avant.L / FR2_sq_cheville_joue_mediale.L` |
| éversion 21,25° | **0,56 cm** (0,0035 H) | idem |

G = D (mesuré). La plus faible marge est la joue avant de la sous-talienne contre la joue médiale de la chape du
tibia : 0,56 cm.

## 5. Dimensions (cm)

| paramètre | valeur | plage de réglage (squelette masculin) |
|---|---:|---|
| talo-crurale : axe / tenon (rayon, largeur) / joue | 0,45 / 1,6, 2,2 / 0,6 | 0,45 – 0,6 / 1,6 – 2,0 / 0,6 – 0,8 |
| jeux radial / axial | 0,03 / 0,05 | fixe |
| pont talo-crural : distance / rayon ; becs | 2,6 / 0,6 ; 0,4 | position du pont réglable |
| sous-talienne : axe / tenon (rayon, longueur) / joues | 0,4 / 1,0, 2,0 / 0,8 × 0,5 | 0,4 – 0,5 / 1,0 – 1,2 |
| pont sous-talien : distance / rayon ; becs | 2,2 / 0,45 ; 0,35 | |
| descente de la sous-talienne | (0 ; 0,3 ; −3,5) | à reprendre avec la hauteur de cheville |
| obliquité de l'axe d'inversion | 42° / 23° | 33 – 50° / 12 – 34° (dispersion d'Inman) |

Section : chape Ø 3,2 cm pour une cheville de 7,19 cm de profondeur (`section_cheville_profondeur`).

## 6. Contrôles

Propres (jeux, ponts hors de la course des tenons, obliquité relue, ordre des axes, fût dans le tibia de Dummy 13) ;
communs ; scène (`C1/C2/C3 1.` à `5.`). Tests : `tests/test_jambe.py` (`TestC3Cheville`, `TestScene`).

## 7. Images

`content/rendus/FR3DV2-4-passe-6/*-max-jambe.png` (flexion dorsale G / plantaire D ; inversion G / éversion D) et
`*-140-genoux.png` (flexion plantaire 50°), `*-90-fente.png` (flexion dorsale 15° / 20°).
