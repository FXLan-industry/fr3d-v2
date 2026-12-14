# FR3DV2-39 — secteur 10, piste (a) : une poche qui contourne la joue (décalage ou encoche) (14/12/2026)

Décision de Pepper (14/12/2026) : la PR #51 ne se fusionne pas en l'état (0,80 cm logeables contre 2 cm), raboter la
joue latérale de la chape B3 est refusé. Trois pistes, chacune sur sa branche ; **celle-ci est la piste (a) seule**.
Rien n'est appliqué : ni `enveloppes.json`, ni zones sous-couche, ni poids, seuils, butées, B5, ni la joue.

**Base : `main` = `49600eb`** (merge-base de la branche `fr3dv2-39-s10-piste-a` = `49600eb3c323`).

## 0. Réponse courte

Deux façons de contourner la joue, deux verdicts :

**(a1) Décaler la poche le long de λ, sur l'os, au-delà de la joue — non : les lames décrochent.**
- Où elle peut se poser : à partir de **λ 2,10** (au lieu de 0,90), et la place continue jusqu'à λ 5,0 au moins
  (2,95 – 3,10 cm sous la silhouette, avec le retrait conforme de la PR #51). Poche [2,10 ; 3,70] (impression, n = 4,
  P 1,60) ou [2,10 ; 3,55] (carbone, P 1,45).
- Prix en longueur utile : **1,20 cm morts** entre la bouche (λ 0,90) et la poche, où la profondeur est **0** (la joue).
- **Course des lames** : les lames tournent autour de ω. Partie de la poche décalée, la pile ne repasse jamais dans la
  joue (révolution) — mais elle ne suit pas la bande : elle **sort de la silhouette avant d'atteindre la bouche**, à
  **42,5°** de flexion (impression + Δr), **51°** (impression), **61,5°** (carbone). **Flexion max : 42,5 / 51 /
  61,5°**, contre 135° demandés.
- Marge gagnée au secteur 10 : **0 à la bouche** ; volume touché : 0 nœud de `bras.L` (la poche décalée est déjà libre),
  poche 0,35 – 1,15 cm³.

**(a2) Une encoche : la poche passe au-dessus de la joue, en surface de révolution autour de ω — oui en carbone, non
en impression.**
- Où : à la bouche (λ 0,90), la place au-dessus de la zone de 2 m de la joue, jusqu'à la silhouette, fait **0,60 à
  1,15 cm** selon φ ; le fond de la poche est **rehaussé de 0,65 à 1,55 cm** au-dessus de l'os. La poche est le
  balayage de cette section autour de ω (les lames y glissent en tournant).
- **Carbone (pile 0,44 → 0,45 cm)** : tient sur **41 rayons sur 41**, **marge +0,15 cm** à la bouche ; longueur utile
  **≥ 2,49 cm** sans aucun blocage (P requis 1,45) ; **flexion max 145°** ; course des lames −1° → 145° suivie par
  construction (la poche est de révolution), dégagement physique minimal des lames à l'os de `bras.L` **0,352 cm** ;
  **aucun angle de décrochage**.
- **Impression (0,75)** : 24 rayons sur 41, déficit **0,15 cm** ; **carbone + Δr (0,85)** : 17 / 41, déficit 0,25 ;
  **impression + Δr (1,10)** : 4 / 41, déficit **0,50 cm**. Ces piles ne logent pas.
- Volume touché (carbone) : **26 à 30 nœuds de `bras.L` (3,25 – 3,75 cm³)** à céder à l'avant-bras, poche
  **0,82 – 0,90 cm³** ; la joue, la butée et la charnière ne sont pas touchées.

## 1. Le fait géométrique qui décide : tout est de révolution autour de ω

- La joue latérale (`b3_coude.py`) est un tube autour de l'axe de charnière ω : s 1,25 → 2,05 cm le long de k, ρ 0,5 →
  1,8 cm. Sa zone de 2 m (0,35 cm) est, en coordonnées (s, ρ), un rectangle arrondi **indépendant de la flexion** —
  d'où « la joue dans la bande à tous les angles » de la PR #51 (point le plus profond −0,395 cm, redonné au millième).
- Les lames de l'hybride **tournent autour de ω** (note hybride § 2.2). Un point de lame garde son (s, ρ) sur toute sa
  course. Donc : **une lame qui n'est pas dans la zone de la joue à un angle ne l'est à aucun** ; et inversement.
- Au secteur 10, ce mouvement est surtout **autour de l'avant-bras**, pas le long de λ : pour 20° de rotation, un point
  de la bande avance de 0,46 cm en λ et tourne de 15,8° en φ. La convention « poche de longueur P le long de λ » (note
  déficit) décrit mal ce glissement ; ici la longueur est l'arc parcouru (au ρ médian de la section).

Conséquence : contourner la joue, c'est choisir **le profil (s, ρ) de la pile**, pas sa position le long du glissement.

## 2. (a1) Le décalage le long de λ

Place au-dessus de l'os de l'avant-bras, minimum sur φ, règle de retrait de la PR #51 (≥ 2 m de l'**os** de `bras.L`
à toute flexion −1° → 145°), deux mesures de l'os du bras (joue analytique exacte ; champ Blender de la PR #51) :

| λ (cm) | 0,90 → 1,65 | 1,80 | 2,00 | 2,05 | **2,10** | 2,50 | 2,90 | 3,50 | 4,00 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| analytique | **0** | 0,20 | 0,25 | 0,30 | **2,95** | 2,95 | 3,00 | 3,05 | 3,10 |
| champ Blender | 0 | 0,25 | 0,25 | 0,40 | 2,95 | 2,95 | 3,00 | 3,05 | 3,10 |
| cause | joue latérale | joue | joue | joue | silhouette | | | | |

**Première position logée : λ 2,10 pour toutes les piles** (carbone à impression + Δr), puis place continue jusqu'à
λ 5,0 (bout de la grille). Pile dans la poche décalée : s 0,58 → 1,78, ρ 2,10 → 3,94, à **0,351 cm** au plus près de
la joue (≥ 2 m). Passage de la bouche à la poche (λ 0,90 → 2,05) : 0 cm de profondeur, 68 – 74 % de ses points sous
2 m de la joue.

**Course** (`course()`, pile partie rentrée à 3° — l'angle du plus petit écart bord à bord, 0,375 cm — tournée vers la
bouche par pas de 0,5° ; à chaque pas, ce qui reste côté avant-bras doit pouvoir être une poche : dans la silhouette,
hors de l'os de l'avant-bras, marges des autres paires ≥ 0,35, ≥ 2 m de la joue et des autres pièces de `bras.L` à
toute flexion) :

| pile | poche | premier point hors de toute poche possible | flexion (lame extérieure) | cause | pile entièrement sortie |
|---|---|---|---|---|---|
| carbone 0,45 | 2,10 → 3,55 | α 58,5° | **61,5°** | hors silhouette | α 69° |
| impression 0,75 | 2,10 → 3,70 | α 48,0° | **51,0°** | hors silhouette | α 70° |
| impression + Δr 1,10 | 2,10 → 3,70 | α 39,5° | **42,5°** | hors silhouette | α 70° |

La pile ne rencontre pas la joue (révolution) ; elle n'a pas non plus de chemin vers la bouche : son cercle autour de
ω perce la peau de l'avant-bras avant de passer le bord de coque. **Angle de décrochage : 42,5° / 51° / 61,5°.** Au
mieux (carbone), la flexion tiendrait jusqu'à 61,5°. Volume touché : 0 nœud de `bras.L` (la bande λ ≥ 2,10 n'est
balayée par aucun nœud publié), poche 0,35 (carbone) / 0,70 / 1,15 cm³ (voxels 0,05 cm).

## 3. (a2) L'encoche : la poche au-dessus de la joue

**Section à la bouche** (λ 0,90, 41 rayons φ 213,75 → 236,25°) : sur chaque rayon, la course libre au-dessus de l'os
qui commence là où le point est à ≥ 2 m de la joue **et** de toutes les pièces de `bras.L` à toute flexion (analytique,
pas 1°, et champ Blender), dans la silhouette, hors os de l'avant-bras, marges des autres paires ≥ 0,35 :

| φ (°) | 213,75 | 219,38 | 225,00 | 227,81 | 230,63 | 236,25 |
|---|---:|---:|---:|---:|---:|---:|
| os (r_os) | 1,75 | 1,70 | 1,60 | 1,50 | 1,45 | 1,35 |
| bas de la place (r) | 2,40 | 2,60 | 2,85 | 2,95 | 2,95 | 2,85 |
| haut (silhouette) | 3,50 | 3,50 | 3,50 | 3,50 | 3,55 | 3,70 |
| **libre** | 1,15 | 0,95 | 0,70 | **0,60** | 0,65 | 0,90 |
| rehausse du fond | 0,65 | 0,90 | 1,25 | 1,45 | 1,50 | 1,50 |

| pile | rayons où elle tient | déficit à la bouche | verdict |
|---|---|---:|---|
| **carbone 0,45** | **41 / 41** | 0 (**marge +0,15**) | **loge** |
| impression 0,75 | 24 / 41 | 0,15 | ne loge pas |
| carbone + Δr 0,85 | 17 / 41 | 0,25 | ne loge pas |
| impression + Δr 1,10 | 4 / 41 | 0,50 | ne loge pas |

**Balayage autour de ω** (la poche elle-même : la section tournée vers l'intérieur de l'avant-bras par pas de 0,25°,
chaque point contrôlé comme ci-dessus) — deux placements de la pile dans la place libre :

| pile carbone 0,45 | ρ médian | longueur utile (arc) | blocage | flexion max (n = 4) | dégagement physique lames / os bras sur la course | nœuds `bras.L` pris (volume) | volume de poche |
|---|---:|---:|---|---:|---:|---|---:|
| contre la peau | 2,45 | **≥ 2,50 cm** | aucun | **145°** | 0,502 cm | 30 (3,75 cm³) | 0,90 cm³ |
| contre la joue | 2,23 | **≥ 2,49 cm** | aucun | **145°** | 0,352 cm | 26 (3,25 cm³) | 0,82 cm³ |

(2,5 cm est le bout du balayage testé, pas une limite trouvée. P requis à n = 4 pour 135° : 1,45 cm → marge de
longueur ≥ 1,0 cm. La poche de P = 1,45 cm atteint λ 1,7 → 2,4 : elle tourne surtout autour de l'avant-bras.)

**Course des lames −1° → 145°** : la poche est la surface de révolution que décrivent les lames ; une lame k (sur 4)
y est à la rotation (θ − 3°)·k/4 de sa position rentrée. Contrôlé pour les 4 lames à chaque degré : aucune ne passe
à moins de 0,352 cm des pièces de `bras.L` côté avant-bras. **Pas d'angle de décrochage.** Les nœuds de `bras.L` pris
le sont dès −1° (premiers contacts −1°, 1°, 2°, 9°, 11° contre la peau).

Pour les piles d'impression, le même balayage passe (aucun blocage sur 2,5 cm), mais **avec une pile tronquée** à la
place libre : elles ne logent pas à pleine profondeur (tableau ci-dessus) — le balayage ne les sauve pas.

## 4. Pour décider

| | décalage (a1) | encoche (a2), carbone | encoche (a2), impression |
|---|---|---|---|
| marge au secteur 10 (bouche) | 0 (passage à 0 cm) | **+0,15 cm** | −0,15 (−0,50 avec Δr) |
| flexion max | 42,5 – 61,5° (décroche) | **145°** | — (ne loge pas) |
| longueur utile | 1,45 – 1,60 cm, après 1,20 cm morts | ≥ 2,49 cm | — |
| volume touché | 0 nœud `bras.L` ; poche 0,35 – 1,15 cm³ | 26 – 30 nœuds `bras.L` (3,25 – 3,75 cm³) ; poche 0,82 – 0,90 cm³ | — |
| joue, butée, charnière | intactes | intactes | intactes |

## 5. Ce qui reste inconnu

- **La marche Δr au secteur 10** (0,37 cm) n'est pas logée par l'encoche en carbone (+ Δr : 17 / 41 rayons). Si les
  lames du 10 doivent rattraper Δr dans la poche, l'encoche ne suffit pas.
- **Les cases de la carte de `bras.L`** que les 26 – 30 nœuds cédés modifieraient : non recalculées (`enveloppes.json`
  non régénéré) ; la marche Δr des secteurs 4 / 5 / 13 non rejouée.
- **Épaisseur de coque** : la place s'arrête à la silhouette, comme toutes les cartes publiées ; une coque d'avant-bras
  au-dessus de la poche reprendrait son épaisseur sur la marge de 0,15 cm.
- **Forme des lames** : surfaces de révolution autour de ω (hypothèse de la note hybride § 2.2) ; au secteur 10 la
  section est un tronc de cône rehaussé de 0,65 – 1,55 cm, différent des secteurs voisins (9, 11) : le raccord de l'anneau
  n'est pas dessiné ni chiffré ici.
- **Côté bras** du secteur 10 (où les lames vont en flexion) : hors de cette piste.
- Les jeux (0,05 / 0,04 cm) et le basculement de 5° : hypothèses d'usage non mesurées (éprouvette).

## 6. Méthode, contrôles, commandes

Passe Blender (Blender 4.5.9, **1 à 8 processus, tous BelowNormal**, registre `lots/*_processus.json` du lanceur
FR3DV2-36, **aucun Blender vivant à la fin**, vérifié par `tasklist`) : prep du cache (code inchangé, 254 s), marges des
10 paires de l'avant-bras (`mesure_s10.py --mode paire` de la PR #51, lu dans son commit), export de deux grilles
(`grille_s10.py`, 13 s : rayons du secteur 10 au pas 0,05 cm × 0,5625°, champ de l'os de l'avant-bras, silhouette à la
pose de référence, champ de l'os de `bras.L` balayé de −1° à 145° au pas de 1°, marges des paires ; grille large
secteurs 8 → 13 pour suivre les lames). Puis `piste_a.py`, sans Blender. Le registre des paires a signalé « PID vivant
10736 » : les 10 lots sont finis code 0, et 10736 était un `bash.exe` (PID réutilisé), pas un Blender.

**Contrôles contre la PR #51** : 843 rayons logés et premier λ 2,10 redonnés exactement (champ) ; **les 8 nœuds de
`bras.L` retirés par la PR #51 redonnés à l'identique** (h·(31 – 32, −17 → −10, 200 – 204)) par la méthode de balayage
utilisée ici pour l'encoche ; point le plus profond −0,395 cm redonné par la joue analytique ; butée de flexion
analytique au contact fût / pont à 145,0°. Tolérances : un point de lame est « dans l'os de l'avant-bras » au-delà de
0,05 cm de profondeur (un pas radial) ; silhouette et marges lues en trilinéaire sur la grille large.

    python docs/FR3DV2-39-s10-piste-a-brutes/lancer.py --repo . --etape prep  --sortie <out> --refs C:/Sessions/_refs/fr3dv2-dummy13 --bundle <human_base_meshes_bundle.blend>
    python <pr51>/docs/FR3DV2-39-bras-l-s10-brutes/lancer.py --etape mesure --sortie <out> --cles "avant_bras.L / bras.L" … (10 paires)
    python docs/FR3DV2-39-s10-piste-a-brutes/lancer.py --repo . --etape grille --sortie <out>
    python docs/FR3DV2-39-s10-piste-a-brutes/controle_pr51.py --grille <out>/grille_s10.npz --repo . --sortie <dir>
    python docs/FR3DV2-39-s10-piste-a-brutes/piste_a.py --grille <out>/grille_s10.npz --sortie docs/FR3DV2-39-s10-piste-a-brutes
