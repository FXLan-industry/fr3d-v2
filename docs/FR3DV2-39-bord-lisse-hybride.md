# FR3DV2-39 — bord rigide lissé (la réserve d'A1 § 6.4 levée), puis la combinaison hybride sur papier (14/12/2026)

> **Recadrage du 14/12/2026** (avatar numérique, matériaux simulés) : les jeux d'usage 0,05 / 0,04 cm et les chiffres « impression » ne sont plus des critères. Seuils en vigueur : `FR3DV2-39-seuils-reference.md`. Le texte ci-dessous est conservé tel quel.

Suite décidée par Pepper le 13/12/2026 après le chiffrage des trois architectures
(`docs/FR3DV2-39-chiffrage-architectures-coude.md`). **Base : `main` = `506527e`** (merge de la PR #48) ;
`merge-base` de la branche `fr3dv2-39-bord-lisse-hybride` = `506527e`.

Cadre : **rien n'est modifié** dans les enveloppes publiées, les poids, les seuils ni les butées ; aucun artefact
existant n'est réécrit. Blender : la mesure du § 1 seulement (6 processus, BelowNormal, registre du lanceur) ; le § 2 est
sur papier (numpy, sans Blender) ; aucun choix d'architecture ici.

## 1. Lever la réserve du bord rigide lissé (A1 § 6.4) — mesure seule

**Même ARAP, même cadre, une seule chose change** : la frontière entre la peau rigide (sous une enveloppe publiée) et
la peau libre de la bande devient **progressive** au lieu d'être franche.

### 1.1 Le moyen choisi : une rampe de raideur vers la pose rigide, sur la limite lisse λ±(φ)

**Ce qui est fait.** Chaque sommet libre reçoit, en plus de l'énergie ARAP, un terme de position
κ_i · D_i · |x_i − y_i|², où :
- y_i est la **pose rigide** du sommet avec l'os de son côté de la bande : `bras.L` près de la limite λ⁻, son site de
  l'avant-bras près de λ⁺ ; dans les volets 10 – 12, toujours le côté du volet (A : bras, B : avant-bras), sinon le
  volet serait recousu à l'autre os à travers la coupe ;
- D_i est la somme des poids cotangents des arêtes du sommet : κ_i = 1 tire autant que toutes ses arêtes ;
- **κ = ((1 − t)/t)², t = δ/h**, où δ est la distance du sommet à la **courbe lisse** λ = λ±(φ) de la bande du pilote
  (interpolation linéaire en φ, celle qui définit les poids), dans la carte (arc ρ·Δφ, λ), et non aux arêtes du
  remaillage. κ = 0 à δ ≥ h, 1 à δ = h/2, ≈ 10⁴ sur la limite (t plancher 0,01 : la raideur reste finie, le système
  reste défini positif).

Le pas global reste linéaire à matrice **constante** (L_FF + diag(κ·D)), inversée une fois ; la cible y change à chaque
angle (pose rigide). Code : `fr3d/checks/chair_a1.py` (`distance_courbe`, `kappa_rampe`, `rampe_bord`,
`ARAP(kappa=…)`, testés sans Blender : `tests/test_chair_a1.py`), option `--rampe-cm` de
`fr3d/blender/chair_deformable_coude_a1.py`, étapes `resolution_bord` / `assembler_bord` du lanceur.

**Pourquoi celui-là** :
- **c'est le seul des trois qui ne touche à rien de publié** : les sommets rigides restent rigides, les poids et la
  bande ne changent pas ; à la référence la cible est la position de repos, donc la porte 1 reste exacte (vérifié : écart
  au repos 1,8·10⁻¹¹ cm, det J = 1,0000, 0 paire coupée, comme A1) ;
- il **efface la dent de scie sans changer le maillage** : la transition suit la courbe lisse, pas les arêtes ; la dent
  (0,25 cm d'amplitude) est sous la largeur de la rampe dès h ≥ 0,25 cm ;
- le **raffinement à 0,125 cm** demandait un nouveau remaillage, donc de nouveaux poids, une nouvelle coupe, de nouveaux
  îlots et un autre système (≈ 2× les sommets libres le long des frontières) : ce n'est plus « une seule chose change » ;
  et il ne fait que diviser la dent par deux ;
- le **lissage de la géométrie du bord** déplace des sommets rigides, donc de la peau sous une enveloppe publiée :
  interdit par le cadre.

**Ce que ça change d'autre (dit)** : la rampe **raidit** la peau libre près des limites. Sur h, la bande devient moins
libre : la bande de 2,79 cm du secteur 13 perd 2 × h de liberté effective, celles de 0,61 – 0,96 cm des secteurs 10 – 12
en perdent une part plus grande encore. Ce n'est pas neutre : à la limite h → ∞, la rampe redonnerait la pose rigide de
chaque côté (la « chair seule »). Trois largeurs sont donc comparées, porte 2 contre porte 2 : **h = 0,125 cm** (une
demi-arête), **0,25 cm** (une arête, l'amplitude de la dent) et **0,5 cm**. Sommets libres dans la rampe : 549 / 1 058 /
1 890 (sur 5 789), dont 276 / 549 / 1 058 avec κ ≥ 1.

**Contrôle avant Blender** (`docs/FR3DV2-39-bord-lisse-brutes/precontrole_numpy.py` → `precontrole_numpy.json`, numpy, ARAP
**sans** contact ni os, 17° → 26° et 17° → 1°) : w recalculé depuis (λ, φ) = w du pilote à 1,9·10⁻⁶ ; sans rampe
(h = 0), **exactement** A1 (25° : −0,1208 ; 2° : −0,0818, secteur 13). La passe Blender redonne ces det à 4 décimales
tant qu'aucun contact n'est actif (18° – 22°, h = 0,25 : 0,8380 / 0,6771 / 0,5175 / 0,3581 / 0,1910 des deux côtés).

### 1.2 Porte 2 sur tout le balayage, −1° → 145° — porte contre porte

Artefact neuf : `fr3d/articulations/chair_deformable_coude_a1_bord.json` (A1 relu depuis son artefact publié, les trois
variantes résolues ici ; `porte2_chaine` redonne exactement le tableau d'A1 § 5.3). Porte 1 : **passe** pour les trois
largeurs (écart au repos 1,8 – 2,2·10⁻¹¹ cm, det J = 1,0000, 0 paire coupée).

**Premier angle de casse (det J ≤ 0)** :

| | flexion : 1er angle, secteur, det | vérif. + 600 itérations | extension : 1er angle, secteur, det | det J min du balayage |
|---|---|---|---|---|
| A1, frontière franche (publié) | **25°**, 13, −0,121 (3 tri.) | −0,121 : reste | **2°**, 13, −0,082 | −9,90 (6, 132°) |
| bord progressif **h = 0,125 cm** | **24°**, 13, −0,011 (2 tri.) | −0,011 : reste | **1°**, 10, −0,070 | −12,63 (7, 136°) |
| bord progressif **h = 0,25 cm** | **23°**, 13, −0,017 (2 tri.) | −0,017 : reste | **0°**, 9, −0,022 | −13,18 (7, 143°) |
| bord progressif **h = 0,5 cm** | **21°**, 13, −0,172 (4 tri.) | −0,172 : reste | **4°**, 9, −0,034 | −25,15 (13, 136°) |

En flexion, les replis du 13 arrivent **sans aucun contact actif** (0 à 1 paire coupée, pas 0,003 – 0,012 cm) : ce
n'est pas le solveur. Les replis sont au même lieu qu'A1 (centres au repos à 0,11 / 0,45 / 0,19 cm du triangle 47969 d'A1).

**Premier angle de casse, secteur par secteur** (flexion / extension ; « tient (x) » = det min x > 0 sur le sens) :

| secteur | A1 | h = 0,125 | h = 0,25 | h = 0,5 |
|---:|---|---|---|---|
| 0 | 56° / tient (0,98) | 55° / tient (0,99) | 53° / tient (0,98) | 52° / tient (0,98) |
| 1 | 57° / tient (0,93) | 56° / tient (0,91) | 54° / tient (0,97) | 54° / tient (0,97) |
| 2 | 87° / tient (0,97) | 79° / tient (0,97) | 79° / tient (0,98) | 75° / tient (0,97) |
| 3 | 66° / tient (0,90) | 66° / tient (0,90) | 66° / tient (0,89) | 62° / tient (0,87) |
| 4 | 65° / tient (0,41) | 65° / tient (0,62) | 65° / tient (0,67) | 57° / tient (0,65) |
| 5 | 43° / **1°** | 46° / tient (0,45) | 51° / tient (0,43) | 56° / tient (0,34) |
| 6 | 54° / tient (0,38) | 50° / tient (0,54) | 51° / tient (0,65) | 51° / tient (0,66) |
| 7 | 55° / tient (0,42) | 56° / tient (0,35) | 61° / tient (0,35) | 65° / tient (0,32) |
| 8 | 60° / tient (0,21) | 71° / tient (0,14) | 80° / tient (0,15) | 81° / tient (0,16) |
| 9 | 55° / tient (0,10) | 63° / tient (0,08) | 75° / **0°** | 79° / **4°** |
| 10 | 44° / **1°** | 46° / **1°** | 50° / tient (0,14) | 70° / **0°** |
| **11** | **tient (0,64) / tient (0,60)** | **tient (0,70) / tient (0,47)** | **tient (0,70) / tient (0,61)** | **tient (0,70) / tient (0,68)** |
| 12 | 32° / tient (0,28) | 34° / tient (0,18) | 32° / tient (0,28) | 34° / tient (0,38) |
| **13** | **25° / 2°** | **24° / 0°** | **23° / −1°** | **21° / −1°** |
| 14 | 47° / tient (0,84) | 41° / tient (0,80) | 41° / tient (0,91) | 36° / tient (0,86) |
| 15 | 96° / tient (1,00) | 70° / tient (0,98) | 81° / tient (0,93) | 68° / tient (0,89) |

**Sans le secteur 13** (lecture seulement, comme A1 § 5.3) : flexion **34° / 32° / 34°** (secteur 12) contre 32° pour
A1 ; extension **1° / 0° / 4°** (secteurs 10 / 9 / 9) contre 1° pour A1. Au-delà de ≈ 30° en flexion, le contact peau /
peau est actif et ne converge pas (pas 0,3 – 0,8 cm, jusqu'à 1 093 paires coupées à 145°) : même limite de solveur
qu'A1, les casses après 30° ne séparent pas un vrai pli d'un effet du contact.

### 1.3 Lecture et verdict

- **Le bord progressif ne recule pas le repli du secteur 13, il l'avance** : 25° → 24° / 23° / 21°, d'autant plus que
  la rampe est large. Sans dent de scie, le pli est toujours là, au même endroit. C'est donc **un vrai pli de la peau**
  dans la langue de 2,79 cm du secteur 13, comprimée entre deux enveloppes rigides de deux os : on lui retire de la
  liberté et il se replie plus tôt. Le scénario « artefact de la dent de scie » est écarté.
- En extension, la rampe déplace la casse (2° → 1° / 0° / 4°) sans la supprimer : le 13 tient un peu plus loin, mais le
  9 ou le 10 cassent au même endroit du balayage.
- **Seul le secteur 11 tient de −1° à 145°**, comme dans A1. Aucun autre secteur n'atteint 135° dans aucune variante ;
  le meilleur premier angle de casse hors 11 est **96°** (secteur 15, A1) et 79 – 81° avec la rampe.
- **Porte du ticket : 135° n'est atteint par aucune des trois variantes** (meilleur premier angle de casse : 24° en
  flexion ; 34° sans le secteur 13). **La piste « peau continue sur segments rigides » est définitivement close au
  coude**, sans réserve résiduelle : la réserve d'A1 § 6.4 est levée, et dans le sens de la clôture.

**Processus** : 6 Blender (2 sens × 3 largeurs), BelowNormal, en parallèle, 2 237 – 2 279 s ; registre
`lots/bord_resolution_processus.json` relu à l'assemblage, `pid_encore_vivants_apres_toutes_les_etapes = []`,
`tasklist` vide. Pas de rendu (la carte det J d'A1 § 5.5 montre le même lieu).

## 2. La combinaison hybride, sur papier : soufflet au pli antérieur + lames avec poche sur les secteurs 4 à 13

**Sans Blender, sans choix d'architecture.** Script : `docs/FR3DV2-39-bord-lisse-brutes/hybride.py` → `hybride.json`.
Il relit les distances bord à bord du chiffrage (`chiffrage.json`, par ligne et par angle, −1° à 145°), la carte
`fr3d/articulations/epaisseurs_vue.md`, et les preps du pilote (mêmes sha256 qu'A1) pour trois mesures neuves : la
distance bord à bord **sur** la frontière soufflet / lames, le secteur 3 (non échantillonné au chiffrage) et le creux du
pli recalculé.

**Répartition.** Soufflet : secteurs **14, 15, 0, 1, 2 et 3** (le pli, `cd.SECTEURS_PLI`). Lames avec poche : secteurs
**4 à 13**. Joint déplacé (c) : secours seulement.

### 2.1 Couverture des seize secteurs, de −1° à 145°

| secteurs | élément | distance bord à bord, pire ligne (cm) | ce qui la couvre sur papier, −1° → 145° |
|---|---|---|---|
| 14, 15, 0, 1, 2 | soufflet | 17,2 / 5,07 ; 19,0 / 3,85 ; 28,1 / 9,04 ; 11,7 / 1,92 ; 22,0 / 6,15 (chiffrage) | oui : compression 68 – 84 %, plis de 0,40 – 0,81 cm (chiffrage b) |
| **3** (neuf) | soufflet | **16,33 / 6,82** (1 ligne, φ = 67,5° ± 11,25°, bords à λ = −7,33 / +8,80 cm) ; se ferme de façon monotone de 12° à 145° | oui : compression **58 %**, 29 plis au pas de 0,23 cm, profondeur ≥ **0,31 cm** |
| 4 – 9 | lames | d min 2,91 – 8,07 / d max 5,84 – 11,01 | oui, **sans poche** : n = 2 – 4 lames suffisent de −1° à 145° selon le jeu (§ 2.3) ; l'anneau en a 3 – 4 |
| 10, 11, 12 | lames | **0,38 / 4,98 ; 0,92 / 8,08 ; 0,96 / 7,56** | **seulement avec poche** (longueur au § 2.4) ; sans poche, voir la liste ci-dessous |
| 13 | lames | 3,38 / 10,69 | oui ; poche de 0,05 – 0,67 cm à n = 3, aucune à n ≥ 4 |

**Secteurs encore découverts.** Aucun, **si** la poche des secteurs 10 – 12 est logée. Là où elle ne rentre pas
(§ 2.4), le secteur n'est couvert que sur la plage où les lames **sans poche** suffisent (n de l'anneau, plage
étendue d'abord en flexion depuis 17°, puis en extension) :

| secteur | jeu du dépôt (n = 3) | impression (n = 4) | carbone (n = 4) |
|---:|---|---|---|
| **10** | 17° → **38°** ; découvert en extension (dès 16°) et au-delà de 38° | **aucun angle** (o = 0,57 cm > d min = 0,38 cm) : découvert de −1° à 145° | **aucun angle** : découvert de −1° à 145° |
| **11** | 17° → **44°** | 17° → **20°** | 17° → **31°** |
| **12** | 17° → **48°** | 13° → **19°** | 17° → **33°** |

### 2.2 La frontière soufflet / lames

**Où elle tombe** (dans le repère de l'avant-bras) : **φ = 78,75°** (limite 3 | 4, médiale) et **φ = 303,75°** (limite
13 | 14, latérale-avant).

**Distance bord à bord sur la frontière même** (mesurée, `hybride.json` → `geometrie.frontiere`) :

| frontière | −1° | 17° | min (angle) | max (angle) | 145° | max / min | comportement |
|---|---:|---:|---|---|---:|---:|---|
| **3 \| 4** (1 ligne, ± 2°) | 13,75 | 13,80 | 5,95 (145°) | 13,82 (11°) | 5,95 | **2,32** | se ferme comme le pli (à 84,4°, déjà dans le 4 : 8,08 → 5,54, encore fermant) ; au cœur du 4 (90°) elle s'ouvre (3,62 → 5,84) |
| **13 \| 14** (4 lignes, ± 2°) | 10,34 | 9,68 | 7,29 (118°) | 11,52 (−1°) | 8,22 | **1,58** | **non monotone** : se ferme jusqu'à 118°, se rouvre ensuite |

**Ce qui garantit qu'il n'y a pas de trou** (en longueur) : sur la ligne de frontière, les deux éléments savent suivre
la même distance. Le soufflet y travaille à 57 % (médial) et 37 % (latéral) de compression, moins qu'au pli (68 – 84 %) ;
les lames y demandent n ≥ (d max + o) / (d min − o) = **3** (médial) et **2** (latéral) **sans poche** avec le
recouvrement réaliste d'impression (o = 0,57 cm), moins que les 4 de l'anneau. Aucun trou ne vient donc de la longueur à
couvrir.

**Ce qui ne garantit rien, et reste ouvert : la surface de la frontière.** Les lames tournent autour de l'axe de
charnière ω ; un bord de lame ne reste dans une surface que si elle est **de révolution autour de ω** (un plan ⟂ ω, un
cône coaxial). Or les deux méridiens de la frontière font **11,2°** (3 | 4) et **33,7°** (13 | 14) avec ω, alors qu'un
plan ⟂ ω ferait 90° (les méridiens des secteurs 0 et 8 en font 86,25° ; ceux de 4 et 12, 0° : ω y est contenu). En
146° de rotation, le bord de la dernière lame **balaie** donc le flanc du soufflet au lieu de glisser dedans. Pour
qu'il n'y ait ni trou ni marche, il faut une surface de raccord de révolution autour de ω, à laquelle le flanc du
soufflet est fixé et sur laquelle les bords de lames glissent. Elle **ne coïncide pas** avec les limites de secteurs : où
elle coupe la peau n'est **pas calculé ici** (découpe dans le repère de la charnière, en 3D).

**Marche à la frontière.** Côté soufflet, les plis font 0,40 – 0,81 cm d'épaisseur là où l'épaisseur disponible est
nulle (secteurs 0, 1, 15 ; côté avant-bras de 14 et 2 : chiffrage b) ; côté lames, l'empilement fait 0,42 – 0,73 cm
plus la marche Δr entre les deux bords de coque, **3,62 cm au secteur 4 et 3,47 cm au secteur 13**, les deux voisins
de la frontière. **Sans enveloppe modifiée, la frontière a une marche** ; sa hauteur dépend du raccord ci-dessus.

**Inconnu** : la forme et la position de cette surface de raccord ; l'étanchéité (frottement) entre le flanc du soufflet
et les bords de lames ; les interférences en 3D (à vérifier dans Blender) ; le flambage des plis du soufflet contre ce
flanc.

### 2.3 Le jeu des lames — la première chose à dimensionner si la piste des lames est retenue

Le chiffrage supposait le jeu de pièces du dépôt, **g = 0,03 cm**, avec un recouvrement minimal **o = 0,1 cm** :
d'où les recouvrements au repos de 0,51 / 0,29 / 0,17 cm aux secteurs 10 / 11 / 12. Pepper le juge trop juste
(frottement, usure, pincement), à raison : une lame tenue sur un recouvrement o dans un jeu g bascule de
≈ atan(g/o) ; avec 0,03 / 0,10, c'est **17°**, de quoi accrocher un bord.

**Critère retenu (hypothèse, dite)** : basculement ≤ **5°**, soit **o ≥ g / tan 5° = 11,4 g**. Les jeux ci-dessous sont
des **valeurs d'usage, non mesurées** ; ils sont à confirmer par une éprouvette (deux lames et une poche imprimées, ou
deux plaques moulées) avant tout dimensionnement.

| | paroi t | **jeu g** | **o = g / tan 5°** | pile rentrée n·t + (n + 1)·g | recouvrement au repos par jonction, 10 / 11 / 12 (`s⁺/(n + 1) + o`) |
|---|---:|---:|---:|---:|---|
| dépôt (chiffrage) | 0,10 | 0,03 | 0,10 (pris tel quel) | 0,42 (n = 3) | 0,51 / 0,29 / 0,17 |
| **impression** (FDM, pièces glissantes imprimées séparément) | 0,12 | **0,05** (0,4 – 0,5 mm d'usage, pris au haut) | **0,57** | **0,73** (n = 4) | **0,90 / 0,73 / 0,63** |
| **carbone** (plaques moulées 0,6 mm) | 0,06 | **0,04** (tolérance d'épaisseur des deux faces + défaut de forme d'une coque moulée) | **0,46** | **0,44** (n = 4) | **0,79 / 0,61 / 0,51** |

**Ce que ça coûte en nombre de lames** (anneau entier : même n sur tout le tour, le pire secteur l'impose) :

| poche P d'un seul côté | dépôt | impression | carbone |
|---|---:|---:|---:|
| **P = 0** (pas de poche) | 19 (secteur 10) | **impossible** : o > d min = 0,38 cm au secteur 10, aucun n ne suffit | **impossible** (même raison) |
| P = 1 cm | 5 | **7** | **6** |
| **P = 2 cm** | **3** | **4** | **4** |
| P = 3 cm | 3 | 3 | 3 |

Longueur d'une lame (glissement par jonction + 2·o) aux secteurs 10 / 11 / 12 : 1,4 – 2,0 cm au chiffrage ;
**2,06 / 2,57 / 2,46 cm** en impression ; **1,83 / 2,34 / 2,23 cm** en carbone.

**Lecture** : avec un jeu réaliste, **sans poche, les lames sont impossibles au secteur 10** ; avec la poche de 2 cm, il
faut **une lame de plus** (3 → 4), une pile **plus épaisse de 74 %** en impression (0,42 → 0,73 cm) et des recouvrements
au repos de 0,5 – 0,9 cm au lieu de 0,17 – 0,51 cm.

### 2.4 La poche, secteur par secteur — longueur, épaisseur, où ça ne rentre pas

Deux dimensions, à ne pas confondre :
- la **longueur** P (le long du glissement, sous la coque) : celle qu'il faut pour que n lames rentrées tiennent dans
  l'écart le plus court, **P ≥ (d max + o) / n + o − d min**, pire ligne, −1° → 145° ;
- la **profondeur** : la pile rentrée (+ la marche Δr si les lames la rattrapent dans la poche), qui doit tenir **sur
  toute la longueur P** dans l'épaisseur disponible publiée.

« 2 cm » (Pepper) est une longueur ; « 0,95 cm » (secteur 10) une épaisseur : ils ne se comparent pas directement. La
comparaison juste est ci-dessous. **Épaisseur disponible** : sur l'intervalle de la poche, le **minimum** des lignes de
`epaisseurs_vue.md` qui l'encadrent (de la ligne sous l'intervalle à la ligne au-dessus, **sans interpolation**) ; la cote
λ est ramenée sur l'axe du segment (t = 1 + λ / 26,233 au bras, t = λ / 22,77 à l'avant-bras ; les deux axes font 15° :
approximation dite).

**Longueur de poche nécessaire (cm)**, par secteur :

| secteur | dépôt, n = 3 | dépôt, n = 4 | impression, n = 4 | carbone, n = 4 |
|---:|---:|---:|---:|---:|
| 4 – 9 | 0 | 0 | 0 (5 : 0,09 à n = 3) | 0 |
| **10** | **1,42** | 0,99 | **1,58** | **1,44** |
| **11** | **1,84** | 1,17 | **1,76** | **1,62** |
| **12** | **1,69** | 1,05 | **1,64** | **1,50** |
| 13 | 0,05 | 0 | 0 (0,67 à n = 3) | 0 (0,52 à n = 3) |

Les « 2 cm » du chiffrage viennent du **secteur 11 à n = 3** (1,84 cm) ; à n = 4, 1,2 cm suffisent au jeu du dépôt,
mais **1,6 – 1,8 cm** au jeu réaliste.

**Profondeur : où la poche rentre, où elle ne rentre pas** (pile à n = 4 : impression **0,73**, carbone **0,44** ; dépôt
n = 3 : 0,42 ; Δr : 0,37 / 1,17 / 1,13 cm aux secteurs 10 / 11 / 12) :

| secteur | **sous la coque du bras** : intervalle t, épaisseur publiée min | **sous la coque de l'avant-bras** : intervalle t, épaisseur publiée min | verdict |
|---:|---|---|---|
| **10** | t 0,935 – 1,011 : **0,95** (ligne 1,0) ; **les derniers 0,29 cm sont au-delà de t = 1,0, hors carte** | t 0,04 – 0,13 : **0** (ligne 0,0) | **ne rentre que sous le bras.** Sans Δr : rentre (0,42 / 0,73 / 0,44 ≤ 0,95). **Avec Δr : ne rentre pas en impression (1,10 > 0,95)** ; rentre au dépôt (0,79) et en carbone (0,81), à 0,14 – 0,16 cm près. Le bout de la poche (0,29 cm) est **inconnu**. |
| **11** | t 1,07 – 1,15 : **hors carte** (aucune ligne publiée au-delà de t = 1,0 ; la ligne 1,0 dit 1,95, ce n'est pas une mesure de la poche) | t 0,21 – 0,30 : **2,80** | **rentre sous l'avant-bras**, même avec Δr (1,59 / 1,90 / 1,61 ≤ 2,80). Côté bras : inconnu. |
| **12** | t 1,08 – 1,16 : **hors carte** (ligne 1,0 : 2,90, même réserve) | t 0,22 – 0,30 (lignes 0,2 – 0,4) : **0,90** | sous l'avant-bras : **rentre sans Δr** (≤ 0,73), **ne rentre pas avec Δr** (1,55 / 1,86 / 1,57 > 0,90). Côté bras : inconnu. |
| 13 | t 0,68 – 0,76 : 1,35 | λ⁺ < 0 : hors carte | poche inutile à n ≥ 4 ; mais **Δr = 3,47 cm** ne tient nulle part (≤ 1,35) |
| 4, 5 | 0,05 / 0,25 | 0 / 0 | poche inutile ; **Δr = 3,62 / 2,91 cm** ne tient nulle part |
| 6 – 9 | 0 – 0,15 | 0,45 – 0,70 | poche inutile ; Δr 0,18 – 1,33 cm |

**Correction de lecture du chiffrage**, sans arrondir en faveur de l'architecture : le chiffrage a pris, côté bras, la
ligne t = 1,0 (« au coude ») et, côté avant-bras, la ligne t = 0,1. Aux secteurs 11 et 12, le bord de la coque du bras
est en réalité à λ⁻ = +3,8 / +4,1 cm, **au-delà** du bout de l'axe du bras : la poche y tombe **hors de la carte
publiée** — les 1,95 et 2,90 cm du chiffrage n'y sont pas mesurés. À l'inverse, le bord de la coque de l'avant-bras y
est à t ≈ 0,21, où la carte donne 2,80 (11) et 0,90 (12), et non 0,25 / 0,15.

**Ce qui ne rentre pas, en clair** :
- **le secteur 10 côté avant-bras** (0 cm), quel que soit le jeu ;
- **le secteur 10 côté bras en impression**, dès que la poche rattrape la marche Δr (1,10 cm contre 0,95) ; et le bout de
  sa poche (0,29 cm) est hors carte ;
- **le secteur 12 côté avant-bras** avec Δr (1,55 – 1,86 cm contre 0,90) ; côté bras, inconnu ;
- **la marche Δr des secteurs 4, 5 et 13** (2,9 – 3,6 cm) : aucune épaisseur publiée ne la loge (≤ 1,35 cm).

### 2.5 Le creux du pli, recalculé (pour le soufflet)

Deux chiffres cohabitaient : `chiffrage.json` (`b_pli_ecart_min_peau_rigide_cm`) donne **0,04 cm à 145°**, le texte du
chiffrage **0,985 cm**. Recalcul (`geometrie.creux_du_pli`) :
- toute la peau rigide des secteurs du pli : **1,04 cm à 135°, 0,02 cm à 140°, 0,04 cm à 145°** — c'est l'avant-bras
  (λ ≈ 19 – 22 cm, côté poignet) contre le bras (λ ≈ −12,6 cm), coque contre coque, **loin des bords** : un contact
  des enveloppes elles-mêmes, pas le logement des plis ;
- entre les **bords de coque** (± 1 cm autour de λ±) : **2,33 cm à 135°** (le chiffre du chiffrage), **1,92 à 140°,
  1,52 à 145°**.

Les plis du soufflet (0,40 – 0,81 cm) tiennent donc dans le creux entre les bords jusqu'à 145° (1,52 cm). Le 0,985 cm
du texte n'est reproduit par **aucun** des deux filtres ; il n'est pas corrigé dans le chiffrage (sa source n'est pas
retrouvée), il est signalé ici.

### 2.6 Ce que dit la combinaison, sans choisir

- **Couverture** : sur papier, les seize secteurs sont couverts de −1° à 145° **à condition** que la poche des
  secteurs 10 – 12 soit logée ; sinon 10, 11, 12 restent découverts hors des plages du § 2.1.
- **Épaisseur** : la poche ne rentre **jamais** sous l'avant-bras au secteur 10, et **pas avec la marche Δr** en
  impression au 10 ni au 12 ; aux secteurs 11 – 12, côté bras, la carte publiée **ne dit rien**. La marche Δr de
  2,9 – 3,6 cm des secteurs 4, 5 et 13 ne tient nulle part.
- **Frontière** : la longueur ne fait pas de trou ; la surface de raccord (de révolution autour de ω) reste à
  dessiner, et c'est elle qui décide du trou et de la marche.
- **Premier dimensionnement si les lames sont retenues** : le jeu (§ 2.3). Avec un jeu réaliste, il n'y a pas de
  lames sans poche au secteur 10, et la poche passe de « 2 cm » à **1,6 – 1,8 cm de long pour 0,44 – 0,73 cm de profond**
  (+ Δr), avec 4 lames.
- Le joint déplacé (c) reste le secours des secteurs latéraux qui resteraient découverts (10 – 12).
