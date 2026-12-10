# B5 — Main

**Code** B5 · **Titre** Main · **Statut** `provisoire` · **Fichier** `fr3d/articulations/b5_main.py` · **Commit** : celui
de la PR de l'étape 7 (branche `fr3dv2-4-etape7-b5`). Chiffres : `python build.py` (contrôles `B5 1.` à `B5 11.`) et
`fr3d/articulations/mesures_b5.json` (scène `fr3d/blender/scene_mains.py`, Blender 4.5.9).

> **Main mécanique provisoire.** La forme fine viendra avec FR3DV2-16, qui garde **les os, les axes et les
> longueurs** de ce module et change les volumes. Elle ne se juge pas comme un design.

## 1. Principe mécanique

Paume, métacarpiens et phalanges sont des **pièces rigides en primitives** sur os (plaque, barres, disques), comme le
reste de l'ossature : rien n'est sculpté, rien n'est découpé dans la figurine. **Chaque phalange est une pièce séparée
et nommée, sur son propre os** (`FR2_sq_main_index_p2.L` sur `FR2_os_index_p2.L`).

Toutes les articulations des doigts sont la même **charnière** : côté proximal (femelle), un axe, deux joues, un pont
derrière l'axe ; côté distal (mâle), un tenon percé enfilé sur l'axe entre les joues (jeu radial 0,03 cm, axial
0,05 cm) et deux becs dans le plan du tenon. **Emboîtement** : le tenon est pris sur l'axe entre les joues, il ne peut
que tourner. **Butées** : les becs viennent sur le pont — surface dédiée, jamais l'axe ni une phalange (contrôlé).
**Congé des joues** (FR3DV2-30 § 8) : l'arête extérieure de chaque joue (face cylindrique / face extérieure) est
arrondie d'un rayon **choisi charnière par charnière** (`Parametres.conges_joues`, 0 à l'épaisseur de joue 0,20 cm) ;
le rayon de la joue dans le plan de flexion, l'axe, le tenon, le pont, les becs et les butées ne bougent pas.

**Un degré de liberté par doigt** : t = angle de l'IPP ; IPD = **0,70** t (couplage tendineux, Rijpkema & Girard 1991,
qui écrivent 2/3 ; 0,70 = 70/100, les deux butées arrivent ensemble) ; MCP = **0,90** t, **choix de conception** (aucun
couplage anatomique fixe entre MCP et IPP). **Pouce : deux degrés de liberté** — l'opposition (le métacarpien tourne
sur un axe porté par la paume, `pouce_cmc_axe`, incliné vers la paume) et la flexion couplée MCP / IP (IP = 80/60 MCP,
choix de conception). C'est le pouce qui porte la pince.

## 2. Pièces

| os | pièces | rôle |
|---|---|---|
| `FR2_os_main` (B4) | `paume` (plaque), `<doigt>_mc` (métacarpiens), `<doigt>_mcp_axe / joue_r / joue_c / pont`, `pouce_cmc_axe`, `pouce_cmc_bras` | **femelle** des MCP et de l'opposition |
| `FR2_os_<doigt>_p1` | `<doigt>_p1`, `<doigt>_mcp_tenon / bec_flexion / bec_extension` (mâle MCP), `<doigt>_ipp_axe / joue_* / pont` (femelle IPP) | phalange proximale |
| `FR2_os_<doigt>_p2` | `<doigt>_p2`, tenon et becs de l'IPP, femelle de l'IPD | phalange moyenne |
| `FR2_os_<doigt>_p3` | `<doigt>_p3`, `<doigt>_bout`, tenon et becs de l'IPD | phalange distale |
| `FR2_os_pouce_mc` | `pouce_mc`, `pouce_cmc_manchon` (mâle de l'opposition), femelle de la MCP du pouce | métacarpien du pouce |
| `FR2_os_pouce_p1`, `FR2_os_pouce_p2` | `pouce_p1`, `pouce_p2`, `pouce_bout`, charnières MCP et IP | phalanges du pouce |

`<doigt>` ∈ index, majeur, annulaire, auriculaire. 126 pièces par côté ; le droit est le miroir exact du gauche
(empreintes, contrôlé).

## 3. Centre de rotation

Repère du module = celui du poignet B4 au centre W (u vers le bout des doigts, v = +Y côté cubital, w = palmaire).
Centre de référence : la MCP du majeur, à 7,67 cm de W le long de u. Les MCP sont à u = 7,69 / 7,67 / 7,03 / 6,33 cm
(index … auriculaire), v = −2,63 / −0,88 / +0,88 / +2,63 cm. CMC du pouce (centre de l'opposition) : (u, v, w) =
(2,6 ; −3,7 ; 1,0) cm. Repère squelette : `os_du_module(côté)`.

Longueurs des segments : fractions de la longueur de la main (Buchholz, Armstrong & Goldstein 1992 — **coefficients
non relus dans le texte primaire, dette**), la longueur de la main étant celle de la silhouette (17,2333 cm).

## 4. Amplitudes (côté gauche ; le droit est identique, contrôlé)

Mesurées par `python build.py` (une charnière seule, balayage 4°, dichotomie 0,1°) ; dernier angle sans contact.

| charnière | cible (AMA 5e éd., active) | butée mesurée | surface | extension |
|---|---:|---:|---|---:|
| MCP (4 doigts) | 90° | **90,69°** | bec de flexion / pont | **0,5°** (butée à 0°) |
| IPP (4 doigts) | 100° | **100,69°** | bec de flexion / pont | **0,5°** |
| IPD (4 doigts) | 70° | **70,69°** | bec de flexion / pont | **0,5°** |
| MCP du pouce | 60° (choix) | **60,56°** | bec de flexion / pont | **0,5°** |
| IP du pouce | 80° (choix) | **80,56°** | bec de flexion / pont | **0,5°** |

Tolérance en dépassement : **+1°** (comme C4). **Pas d'hyperextension** de la MCP : décision (les *Guides* donnent
+20° normaux). L'opposition du pouce n'a **pas de butée dédiée** (dette) : de 0 à 120°, aucune interpénétration.

**Poing** (fin de course : le premier contact avec la paume ou un autre doigt, sinon les butées) : **aucun doigt
n'est arrêté par la paume** — fin de course aux butées, t = 100,69°, soit **MCP 90,62° / IPP 100,69° / IPD 70,48°**
face aux cibles 90 / 100 / 70°. C'est un **poing carré** : un DDL par doigt.

**Pince** bout à bout (résolue) : index t = 62,18° (MCP 55,96 / IPP 62,18 / IPD 43,53°), opposition 101,15°, flexion
du pouce 49,04° (IP 65,38°) ; bouts à 0,05 cm, face à face 17,4°. Résolue aussi à 0,9 et 1,1 fois la longueur.

## 5. Dimensions (cm)

| paramètre | valeur | plage de réglage (squelette masculin) |
|---|---|---|
| longueur de la main (W -> bout du majeur) | 17,23 (silhouette) | `avec_longueur` : tout suit (pince contrôlée à ± 10 %) |
| largeur de paume (ossature, aux MCP) | 6,45 (plafond 7,68, ANSUR II femmes) | `entraxe_doigts` 1,75 |
| épaisseur de paume (ossature) | 1,26 (plafond 3,0 : hypothèse) | `epaisseur_paume` 1,2 |
| début de la paume (depuis W) | 2,7 | fixe : plus près, elle s'approche des joues du radius |
| axe / tenon / joue | Ø 0,20 / Ø 0,60 × 0,60 / 0,20 | fixe |
| jeu radial / axial | 0,03 / 0,05 | fixe |
| pont / bec | Ø 0,56 / Ø 0,20 | fixe |
| phalanges p1 / p2 / p3 | Ø 0,56 / 0,50 / 0,44 | réglable sous Ø 0,60 (le tenon) |
| pouce : CMC, angle au repos, plan de flexion, axe d'opposition | (2,6 ; −3,7 ; 1,0), 60°, 45°, (1 ; 0 ; 0,5) | choisis par la résolution de la pince |

## 6. Contrôles

Commande : `python build.py` (code 0 = conforme). `B5_main : miroir`, puis `B5 1.` proportions selon le protocole
(rouge sur la main de Dummy 13), `B5 2.` couplage, `B5 3.` butées, `B5 4.` poing, `B5 5.` pince à trois longueurs,
`B5 6.` interpénétration (binaire, exclusions écrites), `B5 7.` à `B5 11.` sur l'artefact de scène (à jour, sans coque,
jeu main–cuisse avant / après, poignet B4 inchangé, poses sur le corps entier, dégagement par butée). Communs : pièces
fermées et orientées, aucune collision au repos entre os différents, amplitudes mesurées. Tests : `tests/test_main.py`.

## 7. Images

`content/rendus/FR3DV2-4-passe-8/` : `face-` et `trois-quarts-repos-main.png` (main ouverte), `-max-poing.png`,
`-62-pince.png` (corps entiers, bras écartés de 20°, encart ×8 de la main gauche), `face-repos-comparaison.png` (main de
Dummy 13 et main B5 à la même échelle).
