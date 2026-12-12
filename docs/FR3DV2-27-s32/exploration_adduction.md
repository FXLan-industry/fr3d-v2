# FR3DV2-27 § 33 — EXPLORATION (branche `fr3dv2-27-explo-adduction`, NON FUSIONNÉE) : l'arc d'adduction de la CMC 1 par paliers

**Cadre** (Pepper) : sur une branche séparée, partie du commit de la branche principale `527c9f6` (§ 32 : partage
35 / 18, pivot réaligné). Pose 1 à 3,503 cm (3,607 avant le partage), plafond 3,437 cm à adduction fixée : on ouvre
l'arc d'adduction / abduction de la CMC 1 par paliers **65°, 70°, 75°**, l'abduction restant à **43°** (l'adduction
passe de 17 à 22, 27, 32°). Rotules partout : exclu, ni proposé ni testé. Rien n'est fusionné.

Mesure (même code pour chaque palier, la variante appliquée en mémoire sur le source de `b5_main` —
`python fr3d/checks/controles_s32.py <sortie> --butees-cmc 35,18,43,<adduction>`) ; brutes
`docs/FR3DV2-27-s32/brutes/palier_ad<22|27|32>.json`, résumé `exploration.json`. Chaque palier a son commit sur la
branche (B5 porte l'adduction du palier).

### 33.1 Le tableau des paliers

| arc d'adduction / abduction (adduction) | 60° (17, branche principale) | 65° (22) | 70° (27) | 75° (32) |
|---|---|---|---|---|
| **pose 1** : pulpe -> pli de la MCP de l'index (cm), visé < 0,3 | **3,503** | **3,049** | **2,509** | **1,972** |
| pose 1 : P1 (°), visé ± 5 | +16,72 | +11,71 | +7,40 | **+3,04** |
| pose 1 : CMC flex. / abd., MCP, IP (°) | 35 / −17, 10,8, −0,5 | 35 / −22, −0,5, 42,4 | 35 / −27, −0,5, 44,5 | 35 / −32, −0,5, 46,4 |
| pose 1 : pulpe (u ; v ; w) cm (pli : 10,94 ; −2,91 ; 0) | 9,32 ; −3,25 ; 3,09 | 10,86 ; −2,80 ; 3,05 | 11,01 ; −2,96 ; 2,51 | 11,04 ; −3,11 ; 1,96 |
| poing (éventail k = 31°) : paires pénétrantes / contrôlées | 0 / 7 021 | 0 / 7 021 | 0 / 7 021 | 0 / 7 021 |
| éventail k | 31° | 31° | 31° | 31° |
| pince : face à face (≤ 90°) | 66,50° | 66,50° | 66,50° | 66,50° |
| recouvrement, pose figée (≥ 1,0 cm, 88 / 88) | 1,191, 88 / 88 | 1,191, 88 / 88 | 1,191, 88 / 88 | 1,191, 88 / 88 |
| pose 2 : contact (cm) / P1 (°) | 0,0443 / 51,89 | 0,0445 / 51,90 | 0,0450 / 51,90 | 0,0449 / 52,03 |
| pénétrations (pose 1, pose 2, pose figée, poing) | aucune | aucune | aucune | aucune |

Lecture : chaque palier de 5° rapproche la pose 1 d'environ **0,5 cm** (−0,45, −0,54, −0,54), toujours **avec
l'adduction en butée** ; à 75° P1 est enfin dans les ± 5° (+3,04°) mais la pulpe reste **1,96 cm au-dessus du plan
palmaire** (w) — u et v sont à 0,1-0,2 cm du pli. Aucun palier n'atteint 0,3 cm. Extrapolation linéaire (estimation,
PAS une mesure) : 0,3 cm vers un arc de ~90° (adduction ~47°). Les quatre autres contrôles ne bougent pas : ils ne
passent pas par l'adduction (la pose figée est à +43, la pose 2 à +37, la pince à +38, le poing au neutre).
**Palier retenu : aucun** (aucun n'atteint la pose 1 ; le choix d'un arc > 60° dépasse encore plus Cooney 1981, 42°).

### 33.2 La réserve sur Cao 2021 (bout de l'os ou bout du doigt)

Le tableau 1 de Cao 2021 termine le dernier segment au « Bone Tip » ; la P2 du pouce de B5 (0,137 HL = 2,491 cm) va
jusqu'au **bout du doigt** (sphère de bout de rayon `rayons[1]` = 0,25 cm, centrée à 0,25 cm du bout). Si Cao
s'arrête au bout de l'os, B5 devrait recaler le bout : P2 = 0,137 HL **+ la pulpe**. Pulpe prise = le rayon de la
calotte de bout de B5 (0,25 cm : le bout de l'os au centre de la calotte — lecture de modélisation, pas une mesure
publiée) -> P2 = **0,150749 HL = 2,741 cm** (+0,25). Variante appliquée en mémoire (`--p2-pouce-hl 0.150749`),
pose 1 seule ; brutes `cao_pulpe_ad<17|22|27|32>.json`.

| arc | pulpe EXCLUE (bout actuel, 0,137 HL) | pulpe INCLUSE (bout recalé, 0,1507 HL) | écart |
|---|---|---|---|
| 60° | 3,503 | 3,503 | 0,000 |
| 65° | 3,049 | 3,082 | **+0,033** |
| 70° | 2,509 | 2,571 | **+0,062** |
| 75° | 1,972 | 2,026 | **+0,054** |

**Le recalage ne fait rien gagner sur la pose 1 : il fait perdre 0 à 0,06 cm.** Le manque est en hauteur (w, la
pulpe au-dessus de la paume), pas en longueur : allonger P2 pousse la pulpe au-delà du pli (u 11,18 contre 10,94 à
75°). Ni la pulpe incluse ni la pulpe exclue ne débloque la pose 1 ; ce qui la fait avancer est l'adduction.

### 33.3 Ce que contient la branche

Branche `fr3dv2-27-explo-adduction`, partie de `527c9f6` (tête de la branche principale après le § 32), **non
fusionnée** :

- `e688637` — palier 65° : `butees_cmc` adduction 17 -> 22 ; brutes `palier_ad22.json`, `cao_pulpe_ad22.json` et la
  référence 60° (`controles_3518.json`, `cao_pulpe_ad17.json`) ;
- `6b02e5e` — palier 70° : adduction 27 ; `palier_ad27.json`, `cao_pulpe_ad27.json` ;
- `6f08b92` — palier 75° : adduction 32 ; `palier_ad32.json`, `cao_pulpe_ad32.json`, `exploration.json` ;
- le commit suivant : ce document et la planche du § 32.5 (état de la branche principale `527c9f6`, mesurée et rendue
  sur son arbre ; mise ici parce que la branche principale ne bouge plus après le § 32).

Vérification de l'état commité (sans substitution) à 75° : `python fr3d/checks/controles_s32.py <sortie> --sans
poing,eventail,pince,recouvrement,pose2` -> pose 1 **1,9723 cm**, P1 +3,04° (identique à la mesure en mémoire).
Les paliers ont été mesurés pendant que le pivot suivait encore la butée (1,073 cm) : sans effet sur ces contrôles
(pose 1, pose 2, pince, pose figée sont mesurées sur B5 sans pivot ; le poing a le pouce au neutre, degré 0). La
suite complète n'a PAS été rejouée sur cette branche (les tests qui épinglent l'adduction 17 y échoueraient par
construction : c'est une exploration).
