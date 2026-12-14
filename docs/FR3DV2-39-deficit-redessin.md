# FR3DV2-39 — le déficit de place au coude, chiffré pour décider, et deux options de redessin sur papier (14/12/2026)

> **Recadrage du 14/12/2026** (avatar numérique, matériaux simulés) : les jeux d'usage 0,05 / 0,04 cm et le déficit « impression » ne sont plus des critères. Seuils en vigueur : `FR3DV2-39-seuils-reference.md`. Le texte ci-dessous est conservé tel quel.

Décision de Pepper (14/12/2026) : la piste peau continue est close ; l'hybride (soufflet au pli antérieur + lames avec
poche sur 4 – 13) ne bute que sur la place dans les enveloppes publiées. Le choix de redessiner l'enveloppe du coude
revient à **Tony**. Cette note chiffre l'écart, **n'applique rien et ne recommande rien**.

**Base : `main` = `506527e`.** Données de la PR #49 lues **en lecture seule** dans le commit `887f534`
(`docs/FR3DV2-39-bord-lisse-hybride.md`, `docs/FR3DV2-39-bord-lisse-brutes/hybride.json`). Rien n'est modifié dans les
enveloppes, les poids, les seuils ni les butées. Sans Blender.

**Script** : `docs/FR3DV2-39-deficit-redessin-brutes/deficit.py` → `deficit.json`. Il ne lit que deux artefacts publiés
sur `main` : `chiffrage.json` (bords λ⁻ / λ⁺, distances bord à bord par ligne et par angle de −1° à 145°, rayons des bords
à l'axe de charnière ω) et `fr3d/articulations/enveloppes.json` (la carte case par case : épaisseur disponible, `r_in`,
**cause de la limite**). Contrôle intégré (`controle.tout_concorde = true`) : il redonne à 10⁻³ près les longueurs de
poche requises, les minima d'épaisseur et les angles des méridiens publiés dans `hybride.json`.

**Hypothèses reprises telles quelles de la note hybride (§ 2.3 – 2.4)** : jeux d'usage non mesurés — impression
t = 0,12 / g = 0,05 / o = 0,57 cm, carbone 0,06 / 0,04 / 0,46, dépôt 0,10 / 0,03 / 0,10 ; n = 4 lames (3 au dépôt) ;
pile rentrée n·t + (n + 1)·g = **0,73** (impression) / **0,44** (carbone) / 0,42 (dépôt) ; poche d'un seul côté, sous la
coque du bras λ ∈ [λ⁻ − P ; λ⁻] ou de l'avant-bras λ ∈ [λ⁺ ; λ⁺ + P] ; cote λ ramenée sur l'axe du segment
(t = 1 + λ / 26,233 au bras, t = λ / 22,77 à l'avant-bras ; les deux axes font 15°, approximation dite). φ : secteur k
= k × 22,5° ± 11,25°. λ = 0 est le coude (bout de l'axe du bras, début de celui de l'avant-bras).

## 0. Deux façons de lire la carte — elles ne donnent pas le même déficit

- **Encadrement** (convention de la note hybride, prudente) : le minimum des stations de floor(t) à ceil(t) au pas
  0,1. Une poche qui finit à t = 0,303 est jugée sur la station 0,4 qu'elle n'atteint pas.
- **Case par case** (ajoutée ici) : chaque bout de la poche est lu dans la case de la station la plus proche
  (t ± 0,05) ; au bout publié d'une carte, la case s'arrête à sa station, ce qui dépasse est **hors carte**. C'est ce
  qui donne une **longueur** de déficit et son **λ**.

La **cause** de chaque case compte pour l'option (a) : là où l'épaisseur est limitée par la **silhouette**, élargir
l'enveloppe ajoute de la place ; là où elle est limitée par un **autre segment** (`bras.L`, `avant_bras.L`) ou par la
règle prudente de compression, élargir la silhouette **n'en ajoute pas**.

## 1. Le déficit de place, chiffré

### 1.1 La poche de 2 cm, secteurs 10 à 12

Besoin en profondeur : la pile, **avec ou sans** la marche Δr (Δr = 0,37 / 1,17 / 1,13 cm aux secteurs 10 / 11 / 12).
Longueur : la poche inscrite **P = 2 cm** (la longueur requise à n = 4 n'est que 1,58 / 1,76 / 1,64 cm en impression,
1,44 / 1,62 / 1,50 en carbone ; elle ne change aucun verdict ci-dessous).

**Déficit = profondeur requise − épaisseur publiée** (0 = ça rentre). Impression / carbone / dépôt.

| secteur, côté | où (λ, t, φ) | cases lues (épaisseur, cause) | déficit **sans Δr** | déficit **avec Δr** | longueur en déficit |
|---|---|---|---|---|---|
| **10, bras** | λ −1,71 → +0,29 ; t 0,935 – 1,011 ; φ 213,75 – 236,25° | t 0,9 : 2,85 (silhouette) sur 0,40 cm ; t 1,0 : **0,95** (silhouette) sur 1,31 cm ; **0,29 cm hors carte** (λ 0 → 0,29) | 0 / 0 / 0 | **0,15** / 0 / 0 | **1,31 cm** (λ −1,31 → 0), impression avec Δr ; + 0,29 cm **inconnu** |
| **10, avant-bras** | λ 0,90 → 2,90 ; t 0,04 – 0,13 | t 0,0 : **0** (bras.L) sur 0,24 cm ; t 0,1 : **0,40** (bras.L) sur 1,76 cm | **0,73** / 0,44 / 0,42 | **1,10** / 0,81 / 0,79 | **2,0 cm, toute la poche** |
| **11, bras** | λ 1,81 → 3,81 ; t 1,07 – 1,15 ; φ 236,25 – 258,75° | **hors carte sur 2,0 cm** (station 1,1 : « hors ossature ») | **non lisible** | **non lisible** | — |
| **11, avant-bras** | λ 4,77 → 6,77 ; t 0,21 – 0,30 | t 0,2 : 2,80 (bras.L) sur 0,92 ; t 0,3 : 3,40 (silhouette) sur 1,08 | 0 / 0 / 0 | **0 / 0 / 0** | aucune : **rentre**, même avec Δr (besoin 1,90 / 1,61 / 1,59) |
| **12, bras** | λ 2,06 → 4,06 ; t 1,08 – 1,15 ; φ 258,75 – 281,25° | **hors carte sur 2,0 cm** | **non lisible** | **non lisible** | — |
| **12, avant-bras** | λ 4,90 → 6,90 ; t 0,22 – 0,30 | t 0,2 : **1,65** (bras.L) sur 0,79 ; t 0,3 : 3,55 (silhouette) sur 1,21 | 0 / 0 / 0 | case par case : **0,21** / 0 / 0 ; encadrement : **0,96 / 0,67 / 0,65** | case par case : **0,79 cm** (λ 4,90 → 5,69), impression seulement |

Lectures croisées des parts hors carte (**indicatives**, pas une mesure de la poche : c'est la place au-dessus de
l'ossature de l'**autre** segment, à la pose de référence) :
- 10 bras, λ 0 → 0,29 : la carte de l'avant-bras y dit **0** (cause `bras.L`) ;
- 11 bras, λ 2,28 → 3,81 : **0,25** (t 0,1, sur 1,14 cm) puis 2,80 ; 12 bras, λ 2,28 → 4,06 : **0,15** (t 0,1, sur
  1,14 cm) puis 1,65. Si ces chiffres valaient pour la poche, il y manquerait 0,17 – 1,71 cm (selon le jeu et Δr) sur
  ≈ 1,1 cm de long ; ce n'est **pas** établi.

**Ce que ça dit, en clair** :
- **Le seul déficit mesuré qui ne dépend ni du jeu ni de la convention est au secteur 10, côté avant-bras** : 0,42 à
  1,10 cm de profondeur sur **toute** la longueur de la poche (λ 0,90 → 2,90), et la case est limitée par **le bras**
  (son balayage), pas par la silhouette.
- **Côté bras, au 10, il ne manque que 0,15 cm, sur 1,31 cm**, et seulement en impression avec Δr ; carbone et dépôt
  rentrent. Le bout de la poche (0,29 cm, λ 0 → 0,29) est hors carte.
- **Au 11, la poche rentre sous l'avant-bras**, avec Δr, quel que soit le jeu, dans les deux conventions.
- **Au 12, sous l'avant-bras**, elle rentre sans Δr ; avec Δr, il manque **0,21 cm sur 0,79 cm** (impression, case par
  case) ou **0,65 – 0,96 cm** (encadrement : la station t = 0,4, à λ ≈ 9,1, que la poche n'atteint pas).
- **Côté bras aux 11 et 12, la carte publiée ne dit rien** (la poche tombe au-delà du bout de l'axe du bras). Pour le
  savoir, il faut étendre la carte du bras au-delà de t = 1,0 (stations 1,1 – 1,2) : une passe Blender, hors de cette
  note.

### 1.2 La marche Δr, secteurs 4, 5 et 13

Δr = écart de distance à ω entre les deux bords de coque (`chiffrage.json`). Lu sur 2 cm sous chaque coque, comme au
§ 1.1 (même convention que la note hybride). Déficit **Δr seul** puis **Δr + pile** (impression / carbone / dépôt).

| secteur | Δr (bord le plus loin de ω) | côté | où (λ, t) | cases lues | déficit Δr seul | déficit Δr + pile | longueur en déficit |
|---|---|---|---|---|---|---|---|
| **4** (φ 78,75 – 101,25°) | **3,62** (avant-bras : 4,91 contre 1,29) | bras | λ −0,80 → 1,20 ; t 0,97 – 1,05 | t 1,0 : 0,40 (silhouette) sur 0,80 ; **1,20 cm hors carte** | **3,22** (encadrement 3,57) | 3,95 / 3,66 / 3,64 | 0,80 cm + 1,20 inconnu |
| | | avant-bras | λ 4,54 → 6,54 ; t 0,20 – 0,29 | t 0,2 : 1,80 (bras.L) sur 1,15 ; t 0,3 : **0** (zone de compression, règle prudente) sur 0,85 | **3,62** (1,82 sur la case 0,2) | 4,35 / 4,06 / 4,04 | **2,0 cm** |
| **5** (φ 101,25 – 123,75°) | **2,91** (avant-bras : 4,93 contre 2,03) | bras | λ −0,21 → 1,79 ; t 0,99 – 1,07 | t 1,0 : 0,25 (silhouette) sur 0,21 ; **1,79 cm hors carte** | **2,66** | 3,39 / 3,10 / 3,08 | 0,21 cm + 1,79 inconnu |
| | | avant-bras | λ 4,41 → 6,41 ; t 0,19 – 0,28 | t 0,2 : 2,50 (silhouette) sur 1,28 ; t 0,3 : **0** (zone de compression) sur 0,72 | **2,91** (0,41 sur la case 0,2) | 3,64 / 3,35 / 3,33 | **2,0 cm** |
| **13** (φ 281,25 – 303,75°) | **3,47** (bras : 7,64 contre 4,17) | bras | λ −8,35 → −6,35 ; t 0,68 – 0,76 | t 0,7 : **1,35** (avant_bras.L) sur 1,79 ; t 0,8 : 3,90 (avant_bras.L) sur 0,21 | **2,12** | 2,85 / 2,56 / 2,54 | 1,79 cm (2,0 avec pile) |
| | | avant-bras | λ −3,56 → −1,56 ; t −0,16 – −0,07 | **hors carte sur 2,0 cm** | **non lisible** | non lisible | — |

Lecture croisée (indicative) au 13, côté avant-bras : la carte du **bras** y donne **3,20** (t 0,9, silhouette) sur les
2 cm ; si elle valait pour la marche, il manquerait **0,27 cm** (Δr seul), 0,69 – 1,00 cm avec la pile. Aux 4 et 5,
la carte de l'avant-bras ne couvre pas la part hors carte du bras (« hors ossature »).

**En clair** : la marche manque de **2,1 à 3,2 cm** de profondeur, jusqu'à 3,6 du mauvais côté (Δr seul, meilleur côté lisible : 3,22 au 4, 2,66 au
5, 2,12 au 13), contre 0,15 cm pour la poche sous le bras au 10 et 1,10 cm au pire sous l'avant-bras. Le seul endroit où elle pourrait presque tenir est le **13 côté avant-bras**, et justement la
carte publiée n'y lit rien. Aux 4 et 5, côté avant-bras, la case qui bloque (t = 0,3) est mise à 0 par la **règle
prudente de compression**, pas par la géométrie ; sans elle, la case t = 0,2 donne encore un déficit de 1,82 (4) et
0,41 cm (5).

## 2. Deux options de redessin — en mots et en chiffres, sans rien appliquer

### (a) Élargir localement l'enveloppe du bras aux secteurs 10 – 12

**Ce qu'il faut ajouter, secteur par secteur** (rayon de silhouette en plus, sur la longueur en déficit du § 1.1) :

| secteur | ajout au rayon du bras | sur quelle longueur | élargir agit-il ? | largeur médio-latérale du coude | ce qui se voit |
|---|---|---|---|---|---|
| **10** | **0,15 cm** (impression + Δr) ; **0** en carbone et au dépôt | 1,31 cm (λ −1,31 → 0) + 0,29 cm hors carte | **oui** (cause : silhouette) | **+ 0,11 cm** (sin 45°) ; + 0,11 cm aussi en avant-arrière | rayon 3,58 → 3,72 cm ; la silhouette du bras 2,6 cm plus haut (t 0,9) est déjà à 3,98 : la bosse reste **sous** le profil du bras, elle adoucit le rétrécissement du coude au lieu de dépasser |
| **11** | **non chiffrable** (hors carte) — et **inutile** si la poche va sous l'avant-bras (§ 1.1 : elle y rentre) | — | — | 0 | rien |
| **12** | **non chiffrable** côté bras (hors carte) | — | — | — | — |

**Total, élargissement du bras** : **0,15 cm** sur un seul secteur (10), seulement au jeu d'impression avec Δr ; largeur
du coude au niveau t = 1,0 (médial 2,68 + latéral 5,18 = **7,85 cm**, rayons déduits r_in + épaisseur + marge, cases
« silhouette ») → **7,96 cm**, soit **+ 1,3 %**.

**Ce que (a) ne règle pas** :
- **Le secteur 10 côté avant-bras** (0,42 – 1,10 cm sur 2 cm) : la limite y est le **bras** lui-même (cause `bras.L`),
  élargir la silhouette n'y ajoute rien. La poche du 10 se loge donc **sous le bras ou nulle part**.
- **Le 12 avec Δr** (seul déficit mesuré au 12, côté avant-bras) : la case limitante (t = 0,2, 1,65 cm) est limitée par
  `bras.L`, élargir n'agit pas ; la lecture prudente (0,65 – 0,96 cm) vient de la station t = 0,4, limitée par la
  silhouette de l'**avant-bras** (rayon 4,03 cm) : l'élargir là serait toucher l'enveloppe de l'avant-bras à λ ≈ 9,1,
  hors du coude et hors de l'option (a), et la poche n'y descend pas en lecture case par case.
- **Les 11 et 12 côté bras** restent illisibles : avant de chiffrer un élargissement là, il faut la carte du bras
  au-delà de t = 1,0.

**En dehors du coude** : l'ajout au 10 commence à λ −1,31 (t 0,95) ; au-dessus, la carte du bras a 2,85 cm de marge
(t 0,9) et une silhouette déjà plus large : **aucun raccord n'est à reprendre vers le bras**. Vers l'avant-bras, le bout
de la bosse (λ 0 → 0,29) est hors carte : sa continuité n'est **pas chiffrable** ici. Rien ne change sur les secteurs
voisins (9 et 11) : la poche est d'un secteur.

### (b) Prolonger le soufflet sur 10 – 12 au lieu des lames

Mêmes règles que le chiffrage (b) : compression 1 − min / max sur la pire ligne, −1° → 145° ; pas comprimé d'un pli
2t + g = 0,23 cm ; nombre de plis = ⌊d min / 0,23⌋ ; profondeur de pli = d max / (2 × 0,9 × n) (flancs ouverts à 90 %
au plus) ; longueur développée = 2 × n × profondeur.

| secteur | distance bord à bord min (angle) → max (angle) | **compression** | plis | **profondeur de pli** | longueur à couvrir / développée | épaisseur sous la bande (λ⁻ → λ⁺) | déficit de profondeur |
|---:|---|---:|---:|---:|---|---|---:|
| **10** | 0,38 (0°) → 4,98 (145°) | **92,5 %** | **1** | **2,77 cm** | 4,98 / 5,54 cm | **0** (avant-bras t 0,0, cause bras.L ; bras hors carte) | **2,77 cm** |
| **11** | 0,92 (11°) → 8,08 (145°) | **88,6 %** | 4 | **1,12 cm** | 8,08 / 8,98 cm | 2,80 (avant-bras t 0,2, cause bras.L ; bras hors carte) | 0 |
| **12** | 0,96 (17°) → 7,56 (145°) | **87,3 %** | 4 | **1,05 cm** | 7,56 / 8,40 cm | 1,65 (avant-bras t 0,2, cause bras.L ; bras hors carte) | 0 |
| *pli (rappel, chiffrage b)* | | *68 – 84 %* | *8 – 39* | *0,40 – 0,81* | *11,7 – 28,1* | | |

**Ce que ça coûte en compression** : **87 à 92,5 %**, au-dessus des 68 – 84 % du pli ; au 10, le soufflet passe de
0,38 à 4,98 cm, un facteur **13,3** (le pli le plus dur, le secteur 1, fait 6,1). Et le sens est inverse : ces
secteurs sont **comprimés en extension** (0° – 17°) et **tendus en flexion**, alors que le pli se comprime en flexion.

**Si l'accordéon tient dans le creux** : il n'y a pas de creux de pli au 10 – 12 (côté de l'olécrâne, qui s'ouvre en
flexion) ; les plis se rangent dans l'épaisseur sous la bande ou débordent la silhouette.
- **Au 10, non** : un seul pli tient dans 0,38 cm, il lui faut 2,77 cm de profondeur et l'épaisseur sous la bande est
  **0**. Il déborderait de **2,77 cm** — vingt fois l'élargissement de l'option (a). Même avec des parois deux fois plus
  fines (pas 0,12 cm, 3 plis), il faut 0,92 cm de profondeur contre 0.
- **Aux 11 et 12, oui** sur la lecture de l'avant-bras (1,12 ≤ 2,80 ; 1,05 ≤ 1,65), mais ces cases sont limitées par le
  bras (`bras.L`) : c'est la place au repos, pas garantie sur le balayage. Côté bras, hors carte.

**Supprime-t-elle la poche, ou la déplace-t-elle ?** Elle **supprime la poche** : sans lames sur 10 – 12, aucun secteur
lames n'en demande à n = 4 (le 13 n'en demande qu'à n = 3 ; 4 – 9 jamais). Mais elle **déplace** le problème :
- **au 10**, d'un déficit de **0,15 cm** côté bras (impression + Δr) vers un déficit de **2,77 cm** de profondeur de
  pli ;
- **sur les frontières** : le secteur 13 devient un îlot de lames entre deux soufflets. Les frontières soufflet / lames
  passent de 2 (3 | 4, 13 | 14) à **4** (+ **9 | 10** et **12 | 13**). Angle de leur méridien avec ω : **56,1°**
  (9 | 10) et **11,2°** (12 | 13), contre 11,2° et 33,7° pour les deux existantes (forme fermée
  asin(sin 86,25° · |cos φ|), qui redonne exactement les six angles de `hybride.json`). 12 | 13 est aussi mal orientée
  que 3 | 4 : un raccord de révolution autour de ω de plus à dessiner, au voisinage du point où ω sort de la peau
  (secteur 12, parois en **cisaillement**, chiffrage b) ;
- la marche Δr du 13 (3,47 cm) reste entière.
- Variante « soufflet sur 10 – 13 » (pour mémoire) : le 13 en soufflet = 68,4 % de compression, 14 plis de 0,42 cm,
  il tient sous la bande (3,20 cm, carte du bras) ; les frontières redeviennent deux (3 | 4 et 9 | 10, 56,1°).

## 3. Ce que ce chiffrage précise dans ce qui est inscrit dans FR3DV2-24

- **« Poche 10 – 12 non logeable en l'état »** : **trop large**. Mesuré sur la carte publiée :
  - **11 : logeable** sous l'avant-bras, avec Δr, quel que soit le jeu (2,80 / 3,40 cm contre 1,59 – 1,90) ;
  - **12 : logeable** sous l'avant-bras sans Δr ; avec Δr, il manque 0,21 cm (impression, case par case) ou 0,65 –
    0,96 cm (lecture prudente) ;
  - **10 : non logeable** sous l'avant-bras (0,42 – 1,10 cm sur 2 cm, limite = le bras) ; **sous le bras, il ne manque
    que 0,15 cm** sur 1,31 cm, et seulement en impression avec Δr — plus 0,29 cm hors carte ;
  - côté bras aux 11 et 12 : **inconnu**, pas « non logeable ».
- **« 4 lames, poche de 2 cm »** : cohérent ; à n = 4, 1,44 – 1,76 cm suffisent (marge de 0,24 – 0,56 cm).
- **Jeux 0,05 / 0,04 cm**, **frontières 3 | 4 et 13 | 14**, **raccord de révolution** : rien ici ne les contredit.
- **La contrainte qui pèse le plus n'est pas la poche, c'est la marche Δr des 4, 5 et 13** : 2,1 – 3,6 cm de profondeur
  manquante là où elle est lisible, contre 0,15 cm pour la poche sous le bras au 10.

## 4. Non lisible dans les artefacts publiés (dit, pas estimé)

- carte du bras au-delà de t = 1,0 (poche côté bras aux 11 – 12 ; bouts de poche ou de marche aux 4, 5, 10) ;
- carte de l'avant-bras en deçà de t = 0 aux 11 – 13 (marche du 13 côté avant-bras) ;
- tenue des cases limitées par l'autre segment (`bras.L`) sur le balayage : la carte est la place **au repos**.

Commande : `python docs/FR3DV2-39-deficit-redessin-brutes/deficit.py docs/FR3DV2-39-deficit-redessin-brutes/deficit.json`
(affiche « contrôles : OK »).

## 5. Le chiffre demandé : combien ajouter à l'enveloppe de l'avant-bras au secteur 10, sans toucher `bras.L` (14/12/2026)

Question de Pepper (14/12/2026), (a) et (b) écartées : de combien faudrait-il pousser **localement** la paroi de
l'enveloppe de l'**avant-bras**, au secteur 10, côté silhouette, pour loger la poche de 2 cm **sans toucher `bras.L`** ?
Calcul sur papier, lecture seule de `enveloppes.json` et de `deficit.json` ; rien n'est appliqué.

**Réponse : c'est impossible sans toucher `bras.L`. Pousser la silhouette de l'avant-bras n'y ajoute rien, quel que soit
le nombre de centimètres.** Les deux cases que la poche traverse sont limitées par `bras.L` (cause publiée), pas par la
silhouette : sur le rayon du secteur 10 issu de l'axe de l'avant-bras, ce qui arrête l'épaisseur est l'enveloppe du
**bras** (son balayage en flexion, paire `coude.L`, `B3.L.flexion`), qui commence **à l'intérieur** du corps — à 1,33 –
1,88 cm de l'axe, quand les silhouettes publiées voisines sont à 3,58 – 4,13 cm. La place qui manque est **dans** le
volume réservé au bras, pas sous la peau.

**Script** : `docs/FR3DV2-39-deficit-redessin-brutes/chiffre_s10.py` → `chiffre_s10.json`. Par case : r_obstacle = r_in
+ épaisseur + marge (0,175) = où commence la cause ; r_requis = r_in + profondeur requise + marge ; déficit = r_requis −
r_obstacle. Contrôle intégré (`check_matches_deficit_note = true`) : cause unique `bras.L`, encadrement 0,42 – 1,10 cm
identique au § 1.1.

### 5.1 Déplacement radial nécessaire, case par case (poche λ 0,90 → 2,90 ; t 0,04 → 0,13 ; φ 213,75 – 236,25°)

Dépôt / carbone / impression ; **sans Δr → avec Δr** (Δr = 0,37 cm). « Silhouette poussée utile » = ce qu'un ajout à la
paroi de l'avant-bras apporterait réellement.

| case (station t) | λ, longueur | épaisseur publiée, cause | r_obstacle | r_requis (max) | déficit radial : dépôt / carbone / impression, sans → avec Δr | **min – max** | silhouette poussée utile | pris dans `bras.L` |
|---|---|---|---:|---:|---|---:|---:|---:|
| **t 0,0** | 0,90 → 1,14 ; **0,24 cm** | **0** (r_in 1,70), `bras.L` | 1,88 | 2,97 | 0,42 / 0,44 / 0,73 → 0,79 / 0,81 / **1,10** | **0,42 – 1,10** | **0** | 0,42 – 1,10 |
| **t 0,1** | 1,14 → 2,90 ; **1,76 cm** | **0,40** (r_in 0,75), `bras.L` | 1,33 | 2,02 | 0,02 / 0,04 / 0,33 → 0,39 / 0,41 / **0,70** | **0,02 – 0,70** | **0** | 0,02 – 0,70 |

**Deux lectures** :
- **case par case** : **0,02 – 1,10 cm**, dont 0,42 – 1,10 sur les 0,24 premiers cm (λ 0,90 → 1,14) et 0,02 – 0,70 sur
  les 1,76 cm suivants (λ 1,14 → 2,90) ;
- **encadrement** (prudente, convention de la note hybride : min des stations t 0,0 → 0,2 = 0) : **0,42 – 1,10 cm sur
  toute la poche, 2 cm**.

**À retenir : l'encadrement, 0,42 – 1,10 cm sur 2 cm** (1,10 = impression avec Δr). La case t 0,0 est à **0** et la
station suivante (0,1) est 2,28 cm plus loin : entre les deux la carte n'a pas de résolution, et la frontière de case à
t 0,05 est une convention, pas une mesure ; rien ne dit que l'épaisseur remonte à 0,40 dès λ 1,14. Le case par case est
un plancher optimiste. **Le verdict ne dépend pas de la lecture** : dans les deux, toute la profondeur qui manque est
dans `bras.L`, et la part qu'une paroi d'avant-bras poussée apporterait est **0**.

### 5.2 Ce qu'on verrait de l'extérieur

- **Par la silhouette de l'avant-bras seule** : aucun ajout ne loge la poche — ni 1 cm, ni 3. Pas d'épaisseur au pli à
  donner, parce qu'il n'y a pas de chiffre qui marche.
- **Si on prend la place dans `bras.L`** (hors du cadre posé, dit pour que Tony sache ce que ça coûte) : rayon atteint
  **2,02 – 2,97 cm** au plus, sous toutes les silhouettes voisines publiées (avant-bras t 0,2 / 0,3 : 4,13 / 4,08 ; bras
  t 1,0 / 0,9 : 3,58 / 3,98). **Épaisseur ajoutée au pli : 0 cm, largeur du coude inchangée, 7,85 cm.** C'est
  l'enveloppe du bras qu'on creuserait de **0,42 – 1,10 cm sur 2 cm** (lecture retenue), à l'arrière-latéral du coude,
  côté olécrâne — invisible, mais à revérifier sur le balayage du coude (la case `bras.L` vient de la paire
  `coude.L`), donc une passe Blender.
- La silhouette exacte de l'avant-bras à t 0,0 – 0,1, secteur 10, **n'est pas publiée** (la cause y est `bras.L`) ; le
  « sous la peau » repose sur les voisines, pas sur une mesure de la case.

### 5.3 En clair, pour décider

- **Sous l'avant-bras au 10, sans toucher `bras.L` : impossible.** Il manque 0,42 – 1,10 cm de profondeur sur 2 cm, et
  cette place est occupée par l'enveloppe du bras, pas par l'extérieur.
- **Pour mémoire (déjà au § 1.1 et § 2 (a), pas une recommandation)** : la poche est d'un seul côté. Au 10, **sous le
  bras**, la case est limitée par la silhouette et il ne manque que **0,15 cm sur 1,31 cm** (impression avec Δr ; 0 en
  carbone et au dépôt), + 0,29 cm hors carte. C'est la seule voie au 10 où ajouter à une silhouette agit — mais c'est celle du bras, donc l'option (a) que Pepper a
  écartée.

Commande : `python docs/FR3DV2-39-deficit-redessin-brutes/chiffre_s10.py docs/FR3DV2-39-deficit-redessin-brutes/chiffre_s10.json`
(affiche « check: OK »).
