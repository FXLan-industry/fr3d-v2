# FR3DV2-39 — secteur 10, piste (c) : la joue latérale B3 déplacée ou réorientée vers l'intérieur (14/12/2026)

Décision de Pepper (14/12/2026) : la PR #51 ne se fusionne pas en l'état, raboter la joue latérale est refusé. Trois
pistes, chacune sur sa branche ; **celle-ci est la piste (c) seule**. Rien n'est appliqué : `b3_coude.py` est lu, jamais
écrit ; ni `enveloppes.json`, ni zones sous-couche, ni poids, seuils, **butées**, B5.

**Base : `main` = `49600eb`** (merge-base de la branche `fr3dv2-39-s10-piste-c` = `49600eb3c323`).

## 0. Réponse courte

**Impossible à épaisseur conservée, et le déplacement faisable va dans le mauvais sens.**

- **Où la joue devrait aller** : pour que toute la bande de la poche (λ 0,90 → 2,90, secteur 10) soit à ≥ 2 m
  (0,35 cm) de la joue, il faut la décaler de **1,82 cm vers l'intérieur** (le long de l'axe de charnière, vers le
  tenon), quelle que soit la profondeur (carbone 0,45 à impression + Δr 1,10) : la joue passerait de s 1,25 → 2,05 à
  **s −0,57 → 0,23**, c'est-à-dire **à la place du tenon** (s −1,20 → 1,20) et du fût de l'avant-bras.
- **Ce qu'elle peut faire** : la joue ne rentre vers l'intérieur que si la face latérale du tenon recule d'autant (jeu
  axial 0,05 cm conservé). Le tenon contient le fût de l'avant-bras jusqu'à s = 0,92 cm : **0,28 cm au plus** (tenon
  2,40 → 2,12 cm de large, paroi du tenon autour du fût réduite à 0).
- **Ce que ces 0,28 cm libèrent** : **rien à l'entrée de la poche, et ils en reprennent ailleurs.** La bande que la
  PR #51 libérait (λ 2,10 → 2,90) est **du côté médial** de la joue (s 0,58 → 1,23) : rapprocher la joue du milieu
  la rapproche de cette bande. Rayons logés (impression + Δr) : **829 → 724** ; longueur logée 0,85 → 0,80 cm ;
  à la bouche (λ 0,90) : 0 → 0 ; déficit inchangé (1,10 cm impression + Δr, 0,45 carbone).
- **Butée** : les angles ne bougent pas (flexion **145,0°**, extension **−1,0°**, recalculés analytiquement à chaque
  déplacement : le fût touche le pont, le bec touche le pont, le pont n'est pas raccourci). **Mais le déplacement
  touche la charnière** : il faut rétrécir le tenon de 0,28 cm. C'est une décision qui remonte, pas une valeur réglée
  ici.
- **Marge gagnée au secteur 10 : 0** (négative hors bouche). **Flexion max : aucune** (pas de poche logée à la bouche,
  les lames restent impossibles au 10). **Volume touché** (au maximum faisable) : tenon **−2,60 cm³**, joue
  **7,52 cm³ déplacés** (non retirés), bras de chape latéral déplacé de 0,28 cm ; aucun gain d'enveloppe.

**« Réorientée »** : la joue est un disque complet autour de ω ; la tourner autour de ω ne change rien (révolution).
La seule réorientation qui agit est de **ne garder qu'un secteur** de joue, tourné du côté où la bande ne passe pas.
Chiffré (option fermée, hors consigne : elle retire de la matière sans amincir) : sur la flexion −1° → 145°, la bande
balaie **199°** du tour de la joue, **213°** avec le dégagement de 2 m ; il resterait un secteur de **147°**, qui
contient le bras de chape (0°) — soit **4,45 cm³ retirés sur 7,52 (59 %)**, épaisseur 0,8 conservée, appui du tenon
réduit à 147°. C'est un changement de charnière plus lourd que le rabotage refusé ; il est écrit pour que Pepper
sache qu'il existe, pas proposé.

## 1. La joue et la bande, en coordonnées de charnière

`b3_coude.py` (paramètres inchangés) : la joue latérale est un **tube autour de l'axe de charnière ω** (rayon 0,5 →
1,8 cm, de s = 1,25 à 2,05 cm le long de k depuis le centre O, épaisseur 0,8, **7,52 cm³**). Le tenon de l'avant-bras
(rayon 0,53 → 1,8) occupe s −1,20 → 1,20 ; jeu axial 0,05 de chaque côté. La joue est un solide de révolution autour de
ω : sa distance à un point de l'avant-bras **ne dépend pas de la flexion** — c'est pourquoi la PR #51 la trouvait dans
la bande à ses 585 angles.

Bande Z de la poche (définition de la PR #51, retrait conforme) : 36 982 points en impression + Δr (redonnés exactement),
dont **14 388 à moins de 2 m de la joue** :

| profondeur | points Z | sous 2 m de la joue | s des points bloqués | ρ des points bloqués | λ bloqués |
|---|---:|---:|---|---|---|
| carbone 0,45 | 15 129 | 6 493 | 0,90 → 1,57 | 1,13 → 2,12 | 0,90 → 2,05 |
| impression 0,75 | 25 215 | 11 009 | 0,90 → 1,82 | 1,13 → 2,15 | 0,90 → 2,05 |
| carbone + Δr 0,85 | 28 577 | 12 190 | 0,90 → 1,90 | 1,13 → 2,15 | 0,90 → 2,05 |
| impression + Δr 1,10 | 36 982 | 14 388 | 0,90 → 2,11 | 1,13 → 2,15 | 0,90 → 2,05 |

Les points bloqués sont **au-dessus du tenon et à côté de lui** (s dès 0,90, ρ dès 1,13) : la bande, à l'entrée de la
poche, est dans la chape elle-même.

## 2. Où la joue devrait aller, et où elle peut aller

| profondeur | **vers l'intérieur** (médial, vers le tenon) | vers l'extérieur (latéral) — hors consigne, pour mémoire |
|---|---|---|
| carbone 0,45 | 1,82 cm → joue en s −0,57 → 0,23 | 0,68 cm → s 1,93 → 2,73 |
| impression 0,75 | 1,82 cm | 0,93 cm → s 2,18 → 2,98 |
| carbone + Δr 0,85 | 1,82 cm | 1,01 cm → s 2,26 → 3,06 |
| impression + Δr 1,10 | 1,82 cm | 1,22 cm → s 2,47 → 3,27 |

- **Vers l'intérieur** : 1,82 cm pour toutes les profondeurs (ce sont les points bas de la bande, s ≈ 0,90, qui
  décident). La joue serait au milieu du tenon : **impossible**.
- **Course possible vers l'intérieur** : la face latérale du tenon doit reculer avec la joue. Le fût de l'avant-bras
  (rayon 0,8, axe à 86,25° de ω) atteint **s = 0,92 cm** dans le tenon, le bec 0,45 : **0,28 cm au plus**.
- **Vers l'extérieur** (pas demandé, chiffré parce qu'il est la seule direction qui dégage) : 0,68 à 1,22 cm ; la joue
  ne toucherait plus le tenon (écart 0,73 à 1,27 cm au lieu de 0,05) : elle ne le guiderait plus axialement. C'est une
  autre charnière, pas un déplacement.

## 3. Ce que la course possible libère : rien, elle reprend

Place disponible au-dessus de l'os de l'avant-bras, empreinte λ 0,90 → 2,90, φ 213,75 → 236,25° (1 681 rayons), règle
de retrait de la PR #51 (≥ 2 m de l'os de `bras.L` à toute flexion −1° → 145°), joue et tenon déplacés analytiquement :

| déplacement vers l'intérieur | tenon (cm) | rayons logés imp. + Δr / carbone | longueur logée (cm) | à la bouche | déficit imp. + Δr / carbone | butées flexion / extension |
|---:|---:|---|---:|---:|---|---|
| 0 (aujourd'hui) | 2,40 | **829** / 867 | 0,85 | 0 | 1,10 / 0,45 | 145,0° / −1,0° |
| 0,10 | 2,30 | 784 / 796 | 0,80 | 0 | 1,10 / 0,45 | 145,0° / −1,0° |
| 0,20 | 2,20 | 748 / 748 | 0,80 | 0 | 1,10 / 0,45 | 145,0° / −1,0° |
| **0,28** (maximum) | 2,12 | **724** / 724 | 0,80 | 0 | 1,10 / 0,45 | 145,0° / −1,0° |

Pourquoi ça empire : la joue dégagée (zone de 2 m) occupe s 0,90 → 2,40 ; la bande déjà libre (λ 2,10 → 2,90) est à
s 0,58 → 1,23, la bande bloquée (λ 0,90 → 2,05) à s 0,90 → 2,11. Décaler la joue vers le milieu libère un peu du haut
de la bande bloquée (s > 2,40 − δ), sans jamais atteindre ses points bas (s 0,90), et entame la bande libre par en dessous.

## 4. La butée

La butée n'est pas modifiée par cette session. Recalcul analytique (même construction que `b3_coude.py`, pas 0,01°) à
chaque déplacement : **flexion 145,0°** (le fût de l'avant-bras touche le pont) et **extension −1,0°** (le bec touche
le pont), identiques à aujourd'hui — le pont garde sa longueur (s −2,05 → 2,05) et le contact fût / pont se fait à
|s| ≤ 0,92. **Le déplacement ne déplace ni ne réduit la butée.** Il **touche la charnière ailleurs** : le tenon perd
0,28 cm de large (2,60 cm³) et sa paroi autour du fût tombe à 0. À faire remonter, pas à régler ici.

## 5. Ce qui reste inconnu

- **Tenue mécanique** d'un tenon rétréci ou d'une joue en secteur (§ 0) : non évaluée (aucun calcul de charge ici).
- La position du fût dans le tenon (s 0,92) suppose le fût cylindrique de `b3_coude.py` ; une pièce réelle avec congé
  ou nervure changerait la course possible (0,28 cm).
- Le champ Blender de l'os de `bras.L` n'est pas régénéré pour la joue déplacée : la place est calculée avec la joue
  analytique (validée : même premier λ logé que la PR #51, 829 rayons contre 843 au champ échantillonné à h 0,5 cm).
- Secteurs voisins : non regardés (la joue est un disque, la déplacer agit sur tout le pourtour du coude).

## 6. Méthode, contrôles, commandes

Passe Blender (Blender 4.5.9, **1 à 8 processus, tous BelowNormal**, registre `lots/*_processus.json` du lanceur
FR3DV2-36, **aucun Blender vivant à la fin**, vérifié par `tasklist`) : prep du cache (code inchangé, 254 s), marges des
10 paires de l'avant-bras (`mesure_s10.py --mode paire` de la PR #51, lu dans son commit), export de la grille
(`grille_s10.py`, 13 s). Puis `piste_c.py`, sans Blender. Le registre des paires a signalé « PID vivant 10736 » : les
10 lots sont finis code 0 et 10736 était, au contrôle, un `bash.exe` (PID réutilisé), pas un Blender.

**Contrôles** : point le plus profond de la PR #51 (−0,395 / −0,272 cm) redonné au millième par la joue analytique ;
nombre de points Z (36 982) identique ; méthode « champ » : 843 rayons logés et premier λ 2,10, exactement la PR #51
(`controle_pr51.py`) ; butée de flexion analytique : contact fût / pont à **145,0°** (paramètre `butee_flexion_deg`).

    python docs/FR3DV2-39-s10-piste-c-brutes/lancer.py --repo . --etape prep  --sortie <out> --refs C:/Sessions/_refs/fr3dv2-dummy13 --bundle <human_base_meshes_bundle.blend>
    python <pr51>/docs/FR3DV2-39-bras-l-s10-brutes/lancer.py --etape mesure --sortie <out> --cles "avant_bras.L / bras.L" … (10 paires)
    python docs/FR3DV2-39-s10-piste-c-brutes/lancer.py --repo . --etape grille --sortie <out>
    python docs/FR3DV2-39-s10-piste-c-brutes/controle_pr51.py --grille <out>/grille_s10.npz --repo . --sortie <dir>
    python docs/FR3DV2-39-s10-piste-c-brutes/piste_c.py --grille <out>/grille_s10.npz --sortie docs/FR3DV2-39-s10-piste-c-brutes
