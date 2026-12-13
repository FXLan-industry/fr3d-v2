# FR3DV2-39 A1 — peau continue du coude par relaxation ARAP, recouvrement aux secteurs 10, 11, 12

Suite de `docs/FR3DV2-39-chair-deformable.md` (parties 1 à 4 : audit, note de méthode, pilote, passe 2). Document
séparé pour ne pas toucher au document principal, qu'une autre session (PR #48) modifie en parallèle.

**Base** : `main` = `844d0c6` (merge de la PR #47) ; `merge-base` de la branche = `844d0c6`.
**Décisions de Pepper (13/12/2026)** sur le chiffrage A/B/C : B écarté ; C retenu pour les secteurs **10, 11, 12
seulement** (la peau y glisse sous l'enveloppe voisine) ; les formes de coques sont pour plus tard : ici on mesure.

Artefact (nouveau, rien d'écrasé) : `fr3d/articulations/chair_deformable_coude_a1.json`. Code :
`fr3d/checks/chair_a1.py` (numpy, testé sans Blender : `tests/test_chair_a1.py`),
`fr3d/blender/chair_deformable_coude_a1.py` (passe : résolution, rendu),
`fr3d/blender/chair_deformable_coude_a1_lancer.py` (lanceur, assemblage). Aucune enveloppe publiée, aucun poids, aucun
seuil, aucune butée modifiés ; les artefacts du pilote et de la passe 2 ne sont pas réécrits.

## 1. Ce qui est construit

**Entrées** : les preps du pilote (§ 9.5 et chair déformable, bande du pilote non lissée), reprises telles quelles
(empreintes sha256 dans l'artefact, `entrees.preps_du_pilote`). La peau est le maillage de peau de `U` du pilote
(remaillage 0,25 cm : 31 423 sommets, 62 078 triangles).

**Contraintes dures.**
- *Enveloppes publiées* : un sommet hors de la bande du pilote (`w_B` = 0 ou 1) est sous une enveloppe publiée : il est
  posé **rigidement** avec son os (`w` = 0 : `bras.L` ; `w` = 1 : le site de l'avant-bras le plus proche au repos). Les
  sommets de la bande (0 < `w` < 1) sont **libres**.
- *Os* : un sommet libre ne s'enfonce dans aucune pièce d'un site du coude plus qu'il n'y était au repos ; sinon il est
  ramené sur la surface de la pièce (point le plus proche), après chaque pas global. **Pont et fût**
  (`FR2_sq_coude_pont.L`, `FR2_sq_coude_fut_avant_bras.L`) : à part, **non corrigés** (pas de projection), mesurés.
- *Contact peau / peau* : deux triangles sans sommet commun, dont les centres au repos sont à plus de 1 cm (deux
  surfaces, pas la même nappe), ne doivent pas se couper (sauf s'ils se coupaient déjà au repos) ; un sommet libre
  passé derrière le plan du triangle d'en face y est ramené (+ 1 µm).
- *Secteurs 10, 11, 12* : la peau y est **coupée** le long de l'interface. **Tous** les triangles de ces secteurs vont
  au côté A (`w` moyen ≤ ½) ou au côté B (> ½) — pas seulement ceux de la bande, sinon un sommet du volet A reste cousu
  à un triangle rigide du côté B (défaut trouvé à l'essai 3, voir § 3) ; les sommets communs aux deux côtés sont
  dédoublés (85 sommets, 83 arêtes de coupe) et chaque côté garde sa copie. Dans un volet, un sommet rigide de l'autre
  côté (un `w` = 1 dans un triangle du côté A, la bande étant plus étroite qu'un triangle) suit son volet : il devient
  libre. Le **volet B glisse sous le volet A** : dans un contact A / B, seul B est poussé, vers
  l'intérieur de A ; un sommet libre de B dont le pied orthogonal tombe dans un triangle de A (à moins de 0,5 cm), du
  côté extérieur, est ramené dessous. Il ne traverse aucun os (même projection).

**Énergie** : ARAP de surface (Sorkine & Alexa 2007) sur les arêtes, poids cotangents de la peau au repos.
**Pourquoi** : c'est l'énergie la plus simple qui ne pénalise que la déformation (rotations libres par sommet) et dont
le pas global a une matrice **constante** : avec 5 789 sommets libres, son inverse dense (≈ 270 Mo) se calcule une fois
(2 s dans le Python du système, 76 s dans le numpy de Blender 4.5) et chaque pas global n'est plus qu'un produit matrice-vecteur (pas de scipy dans les Python disponibles).
Les poids cotangents négatifs (angles obtus du remaillage, 15 708 arêtes) sont ramenés à 10⁻³ × la médiane : sans cela
le système n'est pas défini positif.

**Solveur** : local / global (rotation par sommet par SVD 3×3 ; pas global sur les sommets libres), puis les projections
(os à chaque itération, volet à chaque itération, peau / peau toutes les 3 itérations et à la dernière).
**Continuation** : de la référence (17°) vers 145° et vers −1°, pas de 1° ; l'état initial d'un angle est la solution
de l'angle précédent transportée par le DQS incrémental de chaque sommet. **Pourquoi** : le contact dépend du chemin ;
une résolution indépendante par angle partirait du DQS, qui se replie (passe 2).

**Itérations, arrêt** : au plus 60 itérations par angle ; arrêt avant si le plus grand pas d'un sommet libre entre deux
itérations est < 10⁻⁴ cm **et** qu'aucune paire peau / peau n'est à projeter. Les dernières itérations, le pas et
l'énergie sont publiés par angle (`resolution_par_angle`) : un angle non convergé est dit, pas caché.

**Sommets non résolus (dit)** : 520 sommets de la bande forment des îlots sans aucun sommet rigide (composantes du
remaillage coupées du reste) et 3 ne sont dans aucun triangle : sans ancre, l'ARAP n'a pas de solution unique ; ils
restent posés par le DQS du pilote et leurs triangles sont comptés dans la porte 2 comme les autres.

## 2. Ce qui est mesuré

- **Porte 1 (référence, 17°)** : écart au repos de chaque sommet, det J, paires de peau coupées, os résiduel.
- **Porte 2 (pas de repli)** : pour chaque triangle, `det J` = aire posée orientée par la normale **attendue** (normale
  au repos tournée par la rotation rigide du DQS du triangle — elle ne se retourne jamais), divisée par l'aire au repos.
  `det J ≤ 0` : le triangle s'est retourné par rapport à ses voisins posés rigidement, c'est un repli. Tous les
  triangles de la peau, à chaque angle de −1° à 145°.
- **Recouvrement (secteurs 10, 11, 12)** : sur la ligne de coupe, pour chaque sommet dédoublé, `d = x_B − x_A` ;
  `m` = direction de A vers B dans la surface posée du volet A (direction axiale tangente au repos, tournée avec le
  bras). `s = d·m` : **s > 0**, la fente s'ouvre de `s` — c'est le **recouvrement à prévoir au repos** pour qu'aucune
  fente n'apparaisse ; **s < 0**, le volet B glisse sous le volet A de `|s|`. Publiés aussi : le cisaillement le long
  de la coupe, la composante normale (< 0 : B sous A), l'écart total.

## 3. Résultats

### Porte 1 — référence (17°) : PASSE

Écart maximal d'un sommet à sa position de repos **1,8·10⁻¹¹ cm** (arrondi flottant), énergie ARAP 5,1·10⁻²¹,
det J = 1,0000 sur tous les triangles, **0** paire de peau coupée, **0** entrée dans un os, convergence en 2
itérations (pas 5,6·10⁻¹² cm). La peau est au repos exactement.

### Porte 2 — pas de repli : CASSE (arrêt)

| sens | premier angle où det J ≤ 0 | triangle(s) | secteur | det J à l'angle | vérification (+ 600 itérations) |
|---|---|---|---|---|---|
| **flexion** | **25°** (24° : det min **+0,021**) | 3 | **13** | −0,121 | det −0,121, pas 3,3·10⁻⁴ cm : le repli **reste** |
| **extension** | **2°** (3° : det min **+0,018**) | 1 | **13** | −0,082 | det −0,358 (3 triangles ; le pire passe au secteur 10), pas 0,25 cm : non convergé, le contact oscille |

**Où** : les deux replis sont au **secteur 13**, au bord distal de sa bande (λ ≈ −2,96 cm pour λ⁺ ≈ −2,76 cm,
`w` ≈ 0,96, c'est-à-dire contre l'enveloppe rigide de l'avant-bras), à 9° – 13° d'arc (≈ 0,9 – 1,3 cm à ρ ≈ 5,9 cm)
**du bout de la coupe** (limite 12 / 13 à φ = 281,25°). Centres des triangles (repère monde au repos, cm) : flexion
`[24,757 ; −6,862 ; 108,694]` (triangle 47969, `w` 0,955) ; extension `[24,629 ; −7,207 ; 108,783]` (triangle 47900,
`w` 0,962) — à 0,4 cm l'un de l'autre (artefact : `porte_2_jacobien`).

**Pourquoi c'est un repli de la peau et pas du solveur** :
- en flexion, à 25°, aucun contact n'est encore actif (0 paire) ; 600 itérations de plus ne changent pas le det
  (−0,1209 → −0,1211) et le pas tombe à 3·10⁻⁴ cm ;
- en extension, le det min du secteur 13 décroît **linéairement** (0,58 à 10°, 0,30 à 6°, 0,12 à 4°, 0,018 à 3°) ;
  un essai numpy **sans aucune contrainte de contact ni d'os** (même maillage, même coupe) donne **exactement** le même
  det à 6° (0,2973) : le contact n'y est pour rien ;
- au même lieu, la passe 2 trouvait déjà le pire repli (secteur 13, interface) : la bande du secteur 13 fait 2,79 cm
  et son voisin 12 est coupé ; le bout de la coupe laisse la peau du 13 seule entre deux enveloppes rigides.

Conformément à la consigne, **arrêt** : les mesures de la porte 3 ne sont pas lancées, la limite utile n'est pas établie.

**Convergence (dit, pas caché)** : seule la référence atteint le critère (pas < 10⁻⁴ cm). Sans contact (17° – 30°),
le pas à 60 itérations est de 4·10⁻⁴ à 2·10⁻³ cm. Dès que le contact peau / peau s'active (≈ 30° en flexion, ≈ 15°
en extension), la projection et l'ARAP se disputent les mêmes sommets : le pas reste à 0,1 – 0,5 cm et **des paires de
peau coupées subsistent** (jusqu'à ≈ 200 à 60°) — la non-pénétration n'est **pas** tenue par ce solveur aux grands
angles. Les replis de la porte 2 arrivent **avant** (flexion) ou **indépendamment** (extension) de ce défaut.

**Sur tout le balayage** (information, la porte a déjà cassé) :

| flexion | det J min | secteur | triangles det ≤ 0 | paires de peau coupées (surfaces opposées / même nappe) | os résiduel hors pont et fût cm | dernier pas cm (60 it.) |
|---:|---:|---:|---:|---|---:|---:|
| −1° | −0,380 | 13 | 8 (secteurs 5, 10, 13) | 66 (42 / 24) | 0,0001 | 0,33 |
| 2° | −0,082 | 13 | 1 | 56 (16 / 40) | 0,0001 | 0,17 |
| 4° | +0,117 | 13 | 0 | 45 (6 / 39) | 0,0001 | 0,15 |
| 16° | +0,948 | 13 | 0 | 0 | 0,0001 | 0,0014 |
| **17° (réf.)** | **1,000** | — | **0** | **0** | **0** | 5,5·10⁻¹² |
| 20° | +0,627 | 13 | 0 | 0 | 0,0001 | 0,0007 |
| 24° | +0,021 | 13 | 0 | 0 | 0,0001 | 0,0008 |
| **25°** | **−0,121** | **13** | **3** | 0 | 0,0001 | 0,0019 |
| 30° | −0,580 | 13 | 32 | 11 (0 / 11) | 0,0001 | 0,0016 |
| 40° | −1,445 | 13 | 122 (12, 13) | 99 (59 / 40) | 0,0001 | 0,43 |
| 60° | −3,158 | 13 | 476 (11 secteurs) | 200 (122 / 78) | 0,0001 | 0,56 |
| 100° | −7,392 | 13 | 888 (15 secteurs) | 268 (194 / 74) | 0,0005 | 0,59 |
| 135° | −8,425 | 13 | 1 391 | 816 (601 / 215) | 0,295 | 0,68 |
| 145° | −8,272 | 13 | 1 536 | 1 068 (839 / 229) | 0,194 | 0,72 |

Minimum du balayage : −9,90 (secteur 6, 132°). Seul le secteur **11** reste sans repli jusqu'à 145° (det min 0,64).
**Pont et fût, à part, non corrigés**, à 145° : la peau entre de **0,753 cm** dans `FR2_sq_coude_fut_avant_bras.L` et
de **0,734 cm** dans `FR2_sq_coude_pont.L` (même ordre que la chair rigide et le pilote, 0,75 – 0,79 cm).

### Recouvrement des secteurs 10, 11, 12 (contrainte pour la phase coques, FR3DV2-24)

Glissement du volet B (avant-bras) par rapport au volet A (bras), sur la ligne de coupe, de −1° à 145° (définition au
§ 2). Il ne modifie **aucune** enveloppe publiée.

| secteur | sommets de la ligne | **recouvrement à prévoir au repos** (la fente s'ouvre) — max, angle | **glissement sous l'enveloppe voisine** — max, angle | course totale | cisaillement le long de la coupe — max, angle |
|---:|---:|---|---|---:|---|
| **10** | 17 | **1,658 cm**, 82° | **2,385 cm**, 145° | 4,04 cm | 2,99 cm, 145° |
| **11** | 16 | **0,772 cm**, 58° | **5,550 cm**, 145° | 6,32 cm | 4,86 cm, 126° |
| **12** | 46 | **0,278 cm**, −1° | **6,527 cm**, 145° | 6,81 cm | 4,86 cm, 120° |

Par angle (s min ; s max, cm ; s > 0 = fente qui s'ouvre, s < 0 = B sous A) :

| flexion | secteur 10 | secteur 11 | secteur 12 |
|---:|---|---|---|
| −1° | −0,752 ; −0,098 | −0,732 ; −0,395 | −0,403 ; +0,278 |
| 8° | −0,338 ; −0,062 | −0,322 ; −0,146 | −0,153 ; +0,137 |
| 17° | 0 ; 0 | 0 ; 0 | 0 ; 0 |
| 25° | +0,127 ; +0,325 | +0,117 ; +0,268 | −0,118 ; +0,105 |
| 45° | +0,356 ; +1,041 | +0,059 ; +0,691 | −0,539 ; +0,075 |
| 60° | +0,569 ; +1,440 | −0,307 ; +0,771 | −1,118 ; +0,101 |
| 90° | +0,190 ; +1,646 | −1,748 ; +0,315 | −2,896 ; +0,159 |
| 120° | −1,045 ; +1,455 | −3,786 ; −0,864 | −4,971 ; +0,131 |
| 145° | −2,385 ; +0,874 | −5,550 ; −2,162 | −6,527 ; −0,001 |

Lecture : en flexion, le secteur 10 s'ouvre d'abord (jusqu'à 1,66 cm vers 82°), puis les trois secteurs passent sous
l'enveloppe voisine, de plus en plus (2,4 à 6,5 cm à 145°) ; en extension, B glisse sous A de 0,4 à 0,75 cm à −1°.
Ces grandeurs viennent surtout du mouvement presque rigide des deux volets l'un par rapport à l'autre : les bandes de
10 – 12 sont à λ ≈ +4 à +5 cm du centre, loin de l'axe de la charnière, d'où un écart de 5,7 à 7,7 cm à 145°. Les
volets eux-mêmes ne se replient pas (secteur 11 : det ≥ 0,64 sur tout le balayage ; secteurs 10 et 12 : les replis
sont dans la peau continue, au bout de la coupe). **Réserve** : au-delà de 25°, la peau continue voisine (secteur 13) se
replie et le contact ne converge pas : ces valeurs sont celles d'un volet attaché à une peau qui, elle, ne passe pas la
porte 2.

`r` (rayon) : non utilisé ici ; la seule distance à l'axe employée est ρ ≈ 5,9 cm du point du repli (coordonnées de
la carte, calculée par cette passe).

### Rendu (145°)

`docs/FR3DV2-39-chair-deformable-a1-brutes/coude-a1-145_laterale.png` (vue brute de contrôle, pas une planche) : vue
latérale large, orthographique, Cycles CPU 16 échantillons ; gris = peau rigide sous une enveloppe, jaune = bande
ARAP, orange = volets A / B des secteurs 10 – 12 (la fente est visible), **rouge = triangles repliés (det J ≤ 0,
1 536 à 145°)** : au secteur 13, contre la fente, et dans le pli antérieur.

### Processus

8 Blender au total, tous BelowNormal : essais rejetés 1 à 3 (2 chacun, § 4 point 9), résolution finale 2 (flexion avec
le rendu, extension ; 1 846 s), registres `lots/a1_resolution_processus.json` (final) et
`lots/a1_essai2_resolution_processus.json` ; **aucun PID vivant à la fin** (relu par le lanceur à l'assemblage :
`pid_encore_vivants_apres_toutes_les_etapes = []`, et `tasklist` vide).

## 4. Ambiguïtés de la consigne et décisions prises

1. **« Les enveloppes publiées sont des contraintes dures »** : lu comme « la peau sous une enveloppe publiée est
   rigide avec son os » (sommets hors de la bande du pilote, `w` = 0 ou 1). C'est la lecture du pilote (décision 1 :
   la bande du pli est le complément des enveloppes). La bande n'est ni élargie ni lissée (bande du pilote).
2. **« det J » pour une surface** : le jacobien 3D d'une peau n'existe pas ; la porte décide sur le signe de l'aire
   orientée de chaque triangle (définition au § 2). La normale attendue est tournée par une rotation **rigide** (le DQS
   du poids moyen du triangle) : elle ne peut pas se retourner elle-même, un signe négatif est un vrai retournement.
3. **Quel volet passe dessous** : le volet de l'avant-bras (B) sous celui du bras (A), choix fait avant la mesure (la
   consigne dit « sous l'enveloppe voisine » sans dire laquelle). Le glissement mesuré ne dépend pas de ce choix au
   premier ordre (c'est le mouvement relatif des deux volets).
4. **Où couper** : à l'interface `w` = ½ (le partage A / B des triangles), seul lieu défini dans les trois secteurs
   (bandes de 0,61 à 0,96 cm).
5. **Contact peau / peau** : imposé entre surfaces **opposées** seulement (centres au repos à plus de 1 cm) ; deux
   triangles plus proches sont la même nappe : s'ils se coupent, c'est un repli, compté (et la porte 2 le voit).
6. **Os** : la tolérance est la profondeur **au repos** de chaque sommet dans chaque pièce (260 sommets libres sont
   déjà dans une pièce au repos) : sans elle, la référence ne serait pas au repos.
7. **Volet au repos** : 72 sommets du volet B ont leur pied orthogonal dans un triangle du volet A au repos (les copies
   de la ligne de coupe sont SUR le bord de A), à une hauteur ≤ 0. Une première version poussait sous A tout sommet de
   hauteur > 0 : l'arrondi (≈ 10⁻¹² cm) suffisait, et la référence bougeait de 1 µm (+ la marge). La contrainte
   tolère maintenant la hauteur au repos (+ 10⁻⁹ cm) ; toute la résolution a été refaite.
9. **Trois essais rejetés, dits** (Blender : 6 des 8 processus ; PID dans l'artefact, `essais_rejetes`, revérifiés
   morts) : (1) projection sur les os trop lente (test de rayon par sommet et par itération), arrêté avant le premier
   angle, remplacée par un crible exact (un sommet hors d'une pièce au repos n'y entre qu'après s'être déplacé, au repère
   de la pièce, d'au moins sa distance au repos) ; (2) le défaut du point 7 ; (3) **coupe incomplète** : les triangles
   rigides du côté B gardaient l'indice de la copie A d'un sommet dédoublé, le volet A restait cousu à l'avant-bras et se
   repliait au secteur 12 dès 8° en extension — un artefact de la coupe, pas de la peau. Les essais 2 et 3 donnaient
   la porte 2 cassée en flexion à 25° (secteur 13). Seule la résolution finale (`sortie/a1_final`, 2 processus, rendu
   compris) est dans l'artefact.
8. **Ordre des portes** : la porte 2 casse ; conformément à la consigne, **les mesures de la porte 3 ne sont pas
   lancées** (chair/chair, contact au pli, peau non traversée, chair/os ≥ `e_min`, volume, pont et fût), et la limite
   utile n'est pas établie. Ce qui est publié en plus sort de la résolution elle-même, sans mesure supplémentaire : les
   paires de peau coupées qui restent, l'os résiduel (projection) et le **glissement des volets** — le recouvrement est
   demandé comme contrainte de la phase coques, il est publié avec la réserve qu'au-delà de l'angle de la porte 2 la
   peau voisine contient des replis.

## 5. Diagnostic du secteur 13, et la porte 2 sans lui (13/12/2026, mesure seule)

Demande de Pepper après lecture d'A1 : le secteur 13 est-il de la vraie peau ou un artefact du bord de coupe du
maillage pilote ? **Aucune nouvelle résolution** : relecture des positions d'A1 (`sortie/a1_final`). Artefact neuf :
`fr3d/articulations/chair_deformable_coude_a1_diag13.json` ; script `fr3d/blender/chair_deformable_coude_a1_diag13.py`
(numpy) ; vues rapprochées (1 Blender, mode `carte_det`) :
`docs/FR3DV2-39-chair-deformable-a1-brutes/coude-a1-25-flexion_det_rapprochee.png` et `coude-a1-2-extension_det_rapprochee.png`.
Aucun poids, seuil, butée ni enveloppe touché ; **aucune condition aux limites appliquée**.

### 5.1 Ce qu'est le secteur 13

- Secteur latéral-avant, φ ∈ [281,25° ; 303,75°], **continu** (pas coupé). Bande du pilote **[−6,349 ; −3,559] cm**
  (2,79 cm). Voisins : **12**, coupé (volet), bande [4,056 ; 4,901] ; **14**, pli antérieur, bande [−8,428 ; 6,316].
- Sa bande est donc une **langue de l'enveloppe rigide de l'avant-bras** qui remonte jusqu'à λ⁺ = −3,56 cm, entre deux
  voisins où cette enveloppe commence à +4,9 et +6,3 cm. L'interpolation angulaire (décision 3 du pilote) fait des deux
  flancs de la langue des limites rigides **presque axiales** : pente 3,6 à 4,2 cm de λ par cm d'arc, soit **13° à 15°
  de l'axe du membre**.
- Sommets du secteur : 313 libres, **0 îlot** posé par le DQS ; rigides : 3 782 bras, 704 avant-bras, 275 radius.
- La ligne de coupe 10-12 finit à φ = 281,25° (limite 12 / 13). Le remaillage du pilote a 102 arêtes de bord ouvert
  dans le secteur, toutes loin des replis.

### 5.2 Les éléments inversés

| angle | triangles inversés | det | φ | sommets | distance au bord ouvert du remaillage | à la ligne de coupe | **à la limite rigide** | flanc |
|---|---:|---|---|---|---:|---:|---:|---|
| **25° (flexion)** | **3** (47969, 47968, 47913) | −0,121 ; −0,046 ; −0,021 | 290,4° – 292,4° | 2 libres + 1 rigide avant-bras | 13,4 cm | 2,3 – 2,6 cm | **0,04 – 0,09 cm** | côté 12 (pente −3,6 à −3,7) |
| **2° (extension)** | **1** (47900) | −0,082 | 293,9° | 1 libre + 2 rigides avant-bras | 13,3 cm | 2,5 cm | **0,06 cm** | côté 14 (pente +4,2) |

**Où** : ni sur le bord de coupe (≥ 2,3 cm), ni sur un bord ouvert du maillage (≥ 13 cm), ni sur un îlot. **Tous** sont
dans le dernier rang de triangles contre la limite rigide de l'avant-bras (`w` des sommets libres 0,87 – 0,99), dans
une encoche de cette limite (elle suit les arêtes du remaillage à 0,25 cm, en dents de scie : visible sur les deux vues
rapprochées). En flexion, la limite repliée est le flanc côté 12 de la langue ; en extension, le flanc côté 14.

### 5.3 La porte 2 sans le secteur 13

Le secteur 13 est exclu de la **lecture**, pas de la résolution (ses replis restent dans la peau et peuvent peser sur
les voisins).

| secteur | flexion : 1er angle de casse | extension : 1er angle de casse | où (au premier angle) | solveur à cet angle |
|---:|---|---|---|---|
| 0 | 56° | tient (det min 0,98) | intérieur de la bande | contact actif, pas 0,43 cm |
| 1 | 57° | tient (0,93) | intérieur | pas 0,64 cm |
| 2 | 87° | tient (0,97) | intérieur | pas 0,67 cm |
| 3 | 66° | tient (0,90) | intérieur | pas 0,55 cm |
| 4 | 65° | tient (0,41) | intérieur | pas 0,50 cm |
| 5 | 43° | **1°** | contre la limite rigide (les deux) | pas 0,44 / 0,12 cm |
| 6 | 54° | tient (0,38) | près de la limite rigide (0,3 cm) | pas 0,55 cm |
| 7 | 55° | tient (0,42) | intérieur | pas 0,45 cm |
| 8 | 60° | tient (0,21) | près de la limite rigide | pas 0,56 cm |
| 9 | 55° | tient (0,10) | contre la ligne de coupe | pas 0,45 cm |
| 10 (volet) | 44° (volet A) | **1°** (volet B) | contre la ligne de coupe | pas 0,43 / 0,12 cm |
| **11 (volet)** | **tient** (0,64) | **tient** (0,60) | — | — |
| 12 (volet) | **32°** (volet A) | tient (0,28) | contre la limite rigide | 40 paires coupées, pas 0,21 cm |
| 14 | 47° | tient (0,84) | intérieur | pas 0,52 cm |
| 15 | 96° | tient (0,995) | intérieur | pas 0,63 cm |

**Lecture.** Sans le secteur 13, la porte 2 **tient de 2° à 31°** : la première casse est le secteur 12 à **32°** en
flexion et les secteurs 5 et 10 à **1°** en extension. **Toutes** ces casses arrivent quand le contact peau / peau est
actif et ne converge pas (pas de 0,12 à 0,67 cm) : là où le solveur se comporte, le reste de la peau tient en ARAP ;
au-delà, A1 ne permet pas de séparer un vrai pli d'un effet du contact. Le secteur 11 est le seul qui tient sur tout le
balayage. Rappel des limites d'A1 qui pèsent ici : convergence non atteinte hors référence (pas de 4·10⁻⁴ à
2·10⁻³ cm sans contact), non-pénétration non tenue au-delà de ≈ 30° en flexion et ≈ 15° en extension, 520 sommets de
bande restés sur le mélange du pilote (aucun dans le secteur 13).

### 5.4 Verdict et condition aux limites (proposée, non appliquée)

**Le secteur 13 n'est pas un bord de coupe : c'est de la vraie peau, à l'intérieur du maillage.** Son repli est un vrai
pli **sous la condition aux limites actuelle**, qui est déjà « accroché au segment rigide auquel il appartient »
(l'avant-bras, au bord distal de sa bande). Il naît exactement sur cet accrochage, aux flancs presque axiaux de la langue
d'enveloppe que dessine la bande de 13 entre 12 et 14.

Donc, selon la consigne, **à traiter comme un vrai pli**. Ce qui suit est une information pour la décision de Pepper,
pas une proposition de condition pour un bord de coupe :
- l'accrochage est déjà celui qui casse : le garder, c'est garder le pli à 25° / 2° ;
- un « bord glissant comme 10 à 12 » sur 13 reviendrait à étendre l'option C au secteur 13, contre la décision du
  13/12 (C pour 10, 11, 12 seulement). Ce que ça changerait : les triangles de 13 seraient partagés en côté A / côté B
  au milieu de la bande, **41 sommets dédoublés de plus** (85 → 126, compté avec `decouper_volets`), le bout de la coupe passerait à la limite 13 / 14
  (φ = 303,75°), contre le pli antérieur, et le recouvrement de 13 serait à mesurer comme celui de 10 à 12. Le flanc
  côté 14 de la langue (celui de l'extension) resterait accroché ;
- ce qui ferait la différence entre « pli de la peau » et « pli de la discrétisation de l'accrochage » : la même
  résolution avec une limite rigide lissée (remaillage aligné sur λ = λ⁺(φ), ou pas de 0,125 cm dans le secteur 13).
  Non fait ici.

### 5.5 La carte det J au premier repli (25° en flexion, 2° en extension)

Vues rapprochées déjà produites par la partie 5 (aucun nouveau rendu). Champ ≈ 7 cm, regard le long de la normale
posée du pire triangle. Couleurs (`chair_deformable_coude_a1.py --mode carte_det`) : **rouge** det J ≤ 0,
**orange** 0 – 0,25, **jaune** 0,25 – 0,75, **vert pâle** ≥ 0,75 (peau libre de la bande), **gris** = peau rigide
sous une enveloppe publiée.

![carte det J, 25° de flexion](FR3DV2-39-chair-deformable-a1-brutes/coude-a1-25-flexion_det_rapprochee.png)

*25° de flexion, secteur 13.* À droite, en gris, la peau rigide de l'avant-bras ; à gauche, en vert, la bande libre.
La frontière entre les deux est la **pince rigide** : elle suit les arêtes du remaillage à 0,25 cm, en dents de scie.
Le liseré jaune-orange qui la longe est le dernier rang de triangles libres, écrasé contre elle. Les 3 triangles
inversés (47969, 47968, 47913, det −0,121 / −0,046 / −0,021) sont **dans ce liseré**, à 0,04 – 0,09 cm de la limite
rigide, dans une encoche de la pince (le filet orange foncé au centre de l'image). Ce qu'on regarde : de la peau
écrasée contre la pince, **pas un bord de coupe** — la ligne de coupe 10-12 est à 2,3 – 2,6 cm, le bord ouvert du
maillage à 13,4 cm, tous deux hors champ.

![carte det J, 2° d'extension](FR3DV2-39-chair-deformable-a1-brutes/coude-a1-2-extension_det_rapprochee.png)

*2° d'extension, secteur 13, autre flanc de la langue (côté 14).* Même lecture : le seul triangle inversé (47900,
det −0,082, trait rouge au centre) est contre la limite rigide de l'avant-bras (0,06 cm), dans une encoche de la pince
en dents de scie (gris), avec ses deux sommets rigides sur elle. Rien en rouge ailleurs ; la ligne de coupe est à
2,5 cm.

**Processus (partie 5)** : 3 Blender BelowNormal, tous pour les vues rapprochées (les deux premiers rendus, délavés
puis sans les triangles inversés visibles, ont été refaits ; registres `lots/a1_carte_det_essai1_processus.json`,
`a1_carte_det_essai2_processus.json`, `a1_carte_det_processus.json`) ; aucun PID vivant à la fin. Diagnostic et porte 2
sans le secteur 13 : numpy, sans Blender.

## 6. Clôture : la piste « peau continue sur segments rigides » est fermée au coude (13/12/2026)

Décision de Pepper du 13/12/2026, après le § 5. **Mesure négative, écrite comme telle.** Rien n'est supprimé : les
parties 1 à 5 de `docs/FR3DV2-39-chair-deformable.md` et les parties 1 à 5 de ce document restent telles quelles, avec
leurs artefacts. Cette partie ne lance aucun calcul : elle relit les chiffres publiés.

### 6.1 Les quatre méthodes

| méthode | où c'est publié | **cause de casse** (en clair) | **angle atteint** (depuis la référence 17°) | chiffres |
|---|---|---|---|---|
| **Chair seule** (chair rigide avec son os, sans couche) | `FR3DV2-24-sous-couche.md` § 9.5, `chair_coude.json` | Chaque morceau de chair suit son os en bloc. La frontière entre les deux chairs est figée au repos, donc dès que le coude tourne, la chair de l'avant-bras rentre dans celle du bras. | **20,1 – 21,4°** en flexion, **13,8 – 14,5°** en extension | croisement dès 17,0 ± 0,1° ; **2,38 – 2,97 cm** de croisement à 145° (`e_min` = 0,21 cm) |
| **DQS rigide sur une bande de transition** (pilote) | `FR3DV2-39-chair-deformable.md` partie 3, `chair_deformable_coude.json` | La bande où la chair se mélange est trop étroite là où les enveloppes publiées se touchent presque (0,61 / 0,96 / 0,85 cm aux secteurs 10 / 11 / 12 ; langue de 2,79 cm au 13) ; la chair y passe quand même dans la chair d'en face. | **31,2°** (majorant) / 46,0° (minorant) en flexion ; **1,55°** en extension | **[1,81 ; 2,06] cm** à 145° ; jacobien négatif dès 20° ; peau contre peau dans le pli dès 113° |
| **Mélange de bande à pente bornée** (passe 2) | idem, partie 4, `chair_deformable_coude_p2.json` | Les bandes des secteurs 12 et 13 sont **disjointes** de 7,615 cm : entre ces deux secteurs, sur 1,2 cm d'arc, le poids passe de 0 à 1. La matière s'y retourne quelle que soit la borne de pente, puisqu'on n'a le droit que de rétrécir. | **aucun** : det J < 0 dès **16°** (à 1° de la référence) et dès −1° | pire det J **−29 516** (secteur 13, 145°) ; 13 secteurs sur 16 négatifs ; aucune borne S ≥ 7,615 ne rend det J > 0 |
| **ARAP continu** (A1) | ce document, §§ 3 et 5, `chair_deformable_coude_a1.json`, `…_a1_diag13.json` | La peau du secteur 13 est prise **contre la pince rigide de l'avant-bras** et s'y replie. Sans le 13, c'est le volet 12 qui casse à 32°, quand le contact peau / peau s'active et ne converge plus. | **25°** en flexion, **2°** en extension ; **32°** sans le secteur 13 | 3 triangles inversés à 25° (det −0,121), 1 à 2° (det −0,082), à 0,04 – 0,09 cm de la limite rigide ; 1 536 inversés à 145° |

**Quatre méthodes, quatre causes différentes, aucune au-delà de 32°.**

### 6.2 La carte det J à 25°

C'est la vue du § 5.5 (`docs/FR3DV2-39-chair-deformable-a1-brutes/coude-a1-25-flexion_det_rapprochee.png`, et
`coude-a1-2-extension_det_rapprochee.png` pour l'extension). On y voit les triangles inversés **contre la pince
rigide**, dans le dernier rang de peau libre au bord de l'enveloppe de l'avant-bras. Ce ne sont **pas** des triangles
au bord de coupe : la coupe est à 2,3 cm et plus, le bord ouvert du maillage à 13 cm et plus.

### 6.3 Conclusion (négative)

**La piste « peau continue sur segments rigides » est fermée au coude.** La limite utile mesurée est **32°** (ARAP
sans le secteur 13 ; 31,2° pour la bande DQS). C'est **très en dessous du plancher de 135°**, et les quatre casses
n'ont pas la même cause. Ce n'est donc pas un réglage qui manque : c'est l'architecture. Une peau continue prise entre
deux coques rigides de deux os différents se replie sur la frontière rigide dès qu'il reste du chemin à faire.
Ce document reste la trace de cette mesure. Ses chiffres servent de données d'entrée au chiffrage des architectures de
couverture (`docs/FR3DV2-39-chiffrage-architectures-coude.md`).

### 6.4 Réserve : la vérification suivante, non faite ici

**Ce n'est pas un résultat.** Le repli du secteur 13 naît dans une encoche d'une pince en dents de scie, au pas de
0,25 cm du remaillage. Une vérification trancherait entre « vrai pli de peau » et « artefact de la pince en dents de
scie » : refaire le même calcul A1 avec un bord rigide **lissé**, soit par un remaillage aligné sur la limite
λ = λ⁺(φ) le long de la pince, soit par un raffinement à 0,125 cm dans le secteur 13. **Non faite et à ne pas faire
dans ce lot.** Même si elle montrait un artefact, elle ne relèverait pas la limite au-delà de 32° : sans le secteur 13,
la porte 2 casse quand même à 32° (secteur 12), 1° (secteurs 5 et 10, extension), puis 43 – 60° ailleurs (§ 5.3).

**Réserve levée le 14/12/2026** (`docs/FR3DV2-39-bord-lisse-hybride.md` § 1, artefact
`fr3d/articulations/chair_deformable_coude_a1_bord.json`) : même calcul avec un bord rigide progressif (rampe de
raideur sur la limite lisse λ±(φ), trois largeurs). Le repli du secteur 13 en flexion arrive **plus tôt**, pas plus
tard : c'est un vrai pli de la peau, pas un artefact de la dent de scie. La porte 2 ne dépasse pas 135° : **la piste
« peau continue sur segments rigides » est définitivement close au coude**, sans réserve résiduelle.
