# FR3DV2-29 — revue des longueurs de phalanges : mesure, référence, corrections proposées

Branche `fr3dv2-29-longueurs-phalanges`, partie de `origin/main = 1db6678` (merge de la PR #29). **SHA de référence de
la passe : `1db6678`.** Passe de **mesure et de méthode** : aucune longueur, aucun angle, aucune pièce, aucune pose,
aucun contrôle de B5 n'est modifié. Les corrections sont **proposées**, chiffrées, et soumises à Pepper.

**Ordre d'écriture.** Les §§ 1 à 5 (méthode) sont écrits et committés **avant tout chiffre de longueur** ; les
chiffres (§ 6 et suivants) viennent dans un commit séparé. Code : `fr3d/checks/longueurs_phalanges.py` (Python pur :
centres articulaires de B5, longueurs, invariance de pose, propositions), `fr3d/blender/longueurs_phalanges.py`
(Blender : silhouette, points de peau, décomposition). Artefact : `fr3d/articulations/longueurs_phalanges.json`.

## 0. Ce que les chiffres qu'on traîne mesuraient — et ce qu'ils ne mesuraient pas

Les « phalanges au-dessus de 0,22 cm », le « 1,999 cm » puis « 0,94 cm » du pouce, et le « 1,73 cm » de FR3DV2-26
(§ 9 à § 11.9 de `docs/FR3DV2-26-main-doigts.md`) sont **tous des p95 de distance signée des points de peau de B5 à la
peau de la silhouette, après recalage** (§ 8.4 de FR3DV2-26). Ce ne sont **pas des longueurs** : un p95 de distance
mélange la longueur, la section (rayon des pièces, chapes) et le placement (pose). C'est exactement la confusion que
cette passe doit lever ; aucun de ces chiffres n'est repris comme écart de longueur ici.

## 1. Quelle longueur on mesure, côté B5 — centre articulaire à centre articulaire, indépendante de la pose

**Objet mesuré** : les **pièces montées** de B5, telles que les scènes les montent : `B5.pieces(côté)` portées par
`B5.transformations_repos(côté)` (la source unique de la pose de repos, § 11.10 de FR3DV2-26), côté gauche **et** côté
droit. Repère : repère squelette (cm).

**Centre articulaire** (un point par articulation, lu sur les sommets des pièces, pas sur les paramètres) :

| articulation | pièce lue | point |
|---|---|---|
| MCP, IPP, IPD (4 doigts longs) ; MCP et IP du pouce | `<préfixe>_axe` (cylindre de l'axe de la charnière, sur l'os proximal) | **centroïde des sommets** : le milieu de l'axe, sur l'axe de rotation (le cylindre est symétrique de part et d'autre de son centre) |
| CMC du pouce | `pouce_cmc_manchon` (tube de la base du métacarpien, sur l'os `pouce_mc`) | centroïde des sommets : `C`, la base du métacarpien, le point d'où B5 compte `L_mc` |
| bout du doigt (fin de la phalange distale) | `<doigt>_bout` / `pouce_bout` (sphère) | **centre de la sphère + son rayon, le long de l'axe de la phalange distale** (axe = centre articulaire proximal → centre de la sphère) : le point extrême du doigt |
| poignet W (origine de B5) | aucune pièce de B5 | `B4.repere_gauche()["W"]` (miroir X à droite), le centre du poignet de B4 sur lequel B5 est construit |

**Longueurs** (Buchholz, Armstrong & Goldstein 1992, définition de `SEGMENTS_BUCHHOLZ` : centre à centre, p3 jusqu'au
bout du doigt) :
- doigts longs : `p1 = |MCP → IPP|`, `p2 = |IPP → IPD|`, `p3 = |IPD → bout|` ;
- pouce : `mc = |CMC → MCP|`, `p1 = |MCP → IP|`, `p2 = |IP → bout|` ;
- **métacarpiens des doigts longs** : B5 n'a **pas** de CMC pour les doigts longs (la paume est une plaque ; la base du
  métacarpien n'est pas une articulation ni une pièce) : le métacarpien n'a pas de centre proximal mesurable. On
  mesure donc le **rayon de paume** `|W → MCP|` (centres réels), et on publie à côté le métacarpien **de construction**
  (`u_MCP − u_CMC implicite`, la valeur que B5 tire de Buchholz), marqué comme tel.

**Indépendance de la pose — exigée et vérifiée, pas supposée.** Les mêmes longueurs sont relues sur les pièces portées
par une **pose d'essai** (toutes les flexions à 45°, écartements à +10°, CMC du pouce à (+10°, +10°), MCP / IP du pouce
à 30°). Critère : **|L(repos) − L(essai)| ≤ 1·10⁻⁶ cm** pour chaque longueur, sinon un centre n'est pas sur son axe et la
mesure est déclarée fausse (arrêt, rien n'est publié). C'est ce qui garantit qu'une longueur de ce tableau ne contient
**aucune** part de pose.

**Écart gauche / droite** : `L(G) − L(D)` pour chaque pièce, sur les pièces montées des deux côtés. B5 droit est le
miroir de B5 gauche (`miroir_x`) : un écart non nul serait une faute de B5. L'**asymétrie miroir de Dummy 13
(+0,0494 cm, `part_miroir`, C1 D rotation interne, segment main / cuisse)** est une asymétrie des pièces de Dummy 13
(cuisse, bras, avant-bras imprimés une fois, posés par rotation) : elle **ne peut pas** entrer dans une longueur de B5,
qui ne porte aucune pièce de Dummy 13. Elle peut entrer dans le **placement** de la main (l'avant-bras D13 est
asymétrique) : elle est donc lue au § 3, côté pose, pas ici.

## 2. Contre quelle référence

### 2.1 La source des dimensions de B5 : une seule mesure de peau

Les longueurs de B5 sont `k × longueur_main` (`Parametres.longueurs`), avec :
- `longueur_main = 17,2333 cm` : **la longueur de la main de la silhouette**, pli du poignet → bout du majeur
  (`fr3d/exploration/mesures_silhouette.json`, `longueur_main_le_long_de_l_axe`) ; silhouette **Human Base Meshes
  v1.4.1, `GEO-body_female_realistic`, multirésolution niveau 2, mise à 160,00 cm** — le même maillage que celui dont
  les 14 910 points hors du corps ont été comptés (FR3DV2-26 § 7.4) ;
- `k` : les coefficients de **Buchholz 1992** (`SEGMENTS_BUCHHOLZ`, dette : non relus dans le texte primaire).

**Référence « même source » (R_src)** : `k × 17,2333` pour chaque pièce. L'écart `L_mes − R_src` est l'**écart de
construction** (B5 réalise-t-il ses propres cotes ?). Il ne dit **rien** de la peau phalange par phalange : la source ne
contient **qu'une** mesure de peau (la longueur de la main) ; tout le reste vient des rapports de Buchholz.

### 2.2 La peau, phalange par phalange : non observable sur cette silhouette — dit avant les chiffres

Pour comparer une phalange à la peau, il faudrait les **centres articulaires de la silhouette**. Le maillage n'a pas de
squelette (FR3DV2-26 § 8.2) ; un centre ne se lirait que par un relief de la peau (bosse dorsale de la tête de la
phalange, pli de flexion, coude de la ligne médiane). **Inspection de l'instrument, faite avant d'écrire cette méthode
et sans calculer aucune longueur** (main gauche, script hors dépôt, mêmes branches que FR3DV2-26 § 8.2) :
- arêtes du maillage dans la main : **médiane 0,21 cm**, moyenne 0,22 cm, p95 0,35 cm — plus que le seuil (0,10 cm) ;
- rayon moyen de section le long des cinq doigts : **décroissance régulière** (≈ 0,85 → 0,42 cm), bruit de station à
  station **≈ ±0,04 cm**, **aucun maximum local** aux endroits attendus des IPP / IPD : pas de bosse articulaire ;
- coude de la ligne médiane (centroïdes de bandes géodésiques de 0,25 cm) : **5 à 15° de bruit** d'un pas à l'autre,
  plus que les flexions de la silhouette aux IPP (0 à 6°, FR3DV2-26 § 9.3) : le coude d'une articulation n'en sort pas ;
- la **MCP est sous la paume** (la branche du doigt ne commence qu'à la commissure, 10,5 à 11,75 cm géodésiques du
  poignet) : aucun relief de la branche ne la donne.

**Conclusion de méthode** : une référence de peau **phalange par phalange** à 0,10 cm **n'existe pas** sur cette
silhouette. Un estimateur qui en fabriquerait une (bosse, pli, coude) aurait une incertitude plus grande que le seuil ;
il n'est pas construit. Ce constat est l'**anomalie de méthode** de la passe, il passe en tête du rapport.

### 2.3 La référence de substitution : par doigt, deux points que la peau donne

La peau donne, à mieux que 0,10 cm, **deux points** par doigt :
- **W_s**, le centre du poignet de la silhouette (`poignet_apose_xyz`, le point **même** de la source : la longueur de
  main part du pli du poignet) ;
- **le bout du doigt** `bout_s(f)` : le sommet de distance géodésique maximale de la branche du doigt (FR3DV2-26 § 8.2,
  `lignes_mediane`, inchangée), côté gauche (x > 0) **et** côté droit (x < 0, ramené par le miroir X).

**Référence par doigt** : la corde `D_s(f) = |W_s → bout_s(f)|` (cm). Elle dépend de la pose de la silhouette ; la
comparaison avec B5 se fait donc de deux façons, qui séparent la dimension et la pose :

1. **Borne sans pose (dimension seule, prouvée)** : la portée maximale de B5, `P_B5(f) = |W → MCP| + p1 + p2 + p3`
   (pouce : `|W → CMC| + mc + p1 + p2`), est un majorant de la corde poignet → bout de B5 **dans toute pose**
   (inégalité triangulaire sur les centres du § 1). Si `D_s(f) > P_B5(f)`, **aucune pose** ne met le bout de B5 au bout
   de la peau : le doigt est **trop court d'au moins** `Δ_min(f) = D_s(f) − P_B5(f)`. Si `D_s(f) ≤ P_B5(f)`, aucun
   déficit de longueur n'est prouvé (un excès ne peut pas être prouvé de cette façon : la silhouette peut être fléchie).
2. **Estimation à pose appariée** : la corde de B5 `D_B5(f) = |W' → bout'(f)|` dans la pose **recalée** sur la
   silhouette (repère rigide du poignet + angles dans les butées admissibles, **ceux de l'artefact du modèle courant**
   `recalage_main_b5_arc_27_18.json`, relus, pas recalculés). `Δ(f) = D_s(f) − D_B5(f)` est l'écart de longueur **du
   doigt entier** une fois la pose appariée autant que les butées le permettent. `Δ(f) ≥ Δ_min(f)` à pose appariée
   (la corde recalée est au plus la portée). La différence `Δ(f) − Δ_min(f)` est la part de flexion de la posture.

**Ce que la substitution ne donne pas** : la répartition d'un écart de doigt entre ses phalanges (et le métacarpien).
Aucune répartition observée n'existe (§ 2.2) ; une correction proposée la répartit **au prorata des coefficients de
Buchholz du doigt** (changer d'échelle le doigt, pas sa forme), et le dit.

### 2.4 Le seuil

Seuil de calibrage des dimensions : **|écart| < 0,10 cm**. Une pièce (§ 2.1) ou un doigt (§ 2.3) à **|écart| ≥ 0,10 cm**
est **nommé** avec son chiffre. Incertitude de la référence publiée à côté : W_s est commun à tous les doigts (son
erreur se voit sur le majeur, dont la corde est la définition même de la longueur de la main) ; le bout est un sommet
du maillage (arêtes 0,21 cm, au bout arrondi d'un doigt l'erreur sur le point extrême est l'écart du sommet au point
extrême de la surface, publié comme l'écart de `bout_s` au point le plus distal du maillage dans la direction W_s → bout).
**Écart gauche / droite de la silhouette** : `D_s(G) − D_s(D)` par doigt (la silhouette n'est pas exactement symétrique,
FR3DV2-4 § 1.2 : 9,2646 / 9,2344 cm à la hanche) ; à comparer à l'écart G / D de B5 (§ 1, nul attendu).

## 3. Séparer l'écart de dimension et l'écart de pose

- **Écart de dimension** = `L_mes − R` (§§ 1, 2) : longueurs centre à centre, **invariance de pose vérifiée**
  (≤ 1·10⁻⁶ cm), donc **sans** part de pose ; par doigt contre la peau, la borne `Δ_min` est **sans pose** par
  construction (une portée maximale).
- **Écart de pose** = ce que le recalage déplace : rotation rigide du poignet, angles des articulations (artefact
  `recalage_main_b5_arc_27_18.json`), et par doigt `Δ(f) − Δ_min(f)` (la flexion de la posture). Un doigt dont `Δ_min`
  est nul et dont les points sortent est un doigt **bien dimensionné mais mal placé** (ou mal sectionné, § 4).
- **Longueur observée sur la silhouette** (dépend des deux) : la corde `D_s` ; elle n'est jamais lue seule comme une
  longueur.

## 4. Le lien avec la silhouette : longueur, section ou placement, doigt par doigt

Points : **les 16 950 points de peau de `doigts.L`** de FR3DV2-26 (passe 2, δ_s 0,1 cm, graine 26, `out/surface/
r1_doigts_L`), les mêmes que les 14 910 hors du corps. Distance signée au maillage de la silhouette, **+ hors du corps**,
signe par parité 3 axes, vote 2 / 3 (`enveloppes.point_dedans`), comme FR3DV2-26 § 8.1. Côté **gauche** seulement :
les points de peau n'existent que pour `doigts.L` (le côté droit des points n'est pas tiré ; c'est dit, pas extrapolé).

États, du plus brut au plus corrigé, chacun compté par doigt (`n` hors du corps, profondeur moyenne et somme des
profondeurs hors du corps) :

| état | ce qui change | part attribuée |
|---|---|---|
| **S0** | pose de référence telle quelle (l'état du § 7.4 de FR3DV2-26 : 14 910 attendus, contrôle de reproduction) | — |
| **S1** | placement : repère rigide + angles de l'artefact `recalage_main_b5_arc_27_18.json` (relus) | **placement** = S0 − S1 |
| **S2** | S1 + longueur : chaque doigt allongé / raccourci de `Δ(f)` (§ 2.3, estimation à pose appariée), réparti au prorata de Buchholz sur ses phalanges ; dans une phalange, le fût est étiré, la charnière distale et tout ce qui suit sont translatés le long de l'axe ; angles de S1 inchangés | **longueur** = S1 − S2 |
| **S3** | lecture des points encore dehors en S2, sans rien bouger — **règle de la révision 1 ci-dessous** | **section** et **placement résiduel** = partage de S2 |

**Révision 1 du § 4 (S3), écrite et commitée avant tout chiffre de S3.** La règle d'abord écrite (« distance du point à
la ligne médiane > rayon *moyen* de section ») ne sépare pas : un point d'une pièce décentrée dépasse le rayon moyen
par placement, et un point d'une pièce centrée peut sortir d'une section aplatie sans dépasser le rayon moyen. La
règle retenue compare **l'épaisseur de B5** à **la place que la peau offre si la pièce était centrée** :
- **ρ_B5(x)** : distance du point de peau de B5 à l'**axe de son doigt dans B5** (doigts longs : droite MCP → bout ;
  pouce : droite CMC → bout ; repère de construction, avant toute pose) — le rayon de la pièce à cet endroit
  (fût 0,22 à 0,28 cm, joues 0,63 cm, etc.) ;
- **station** : projection du point (posé en S2) sur la polyligne des centroïdes du doigt de la silhouette ;
- **r_in(station)** : **rayon inscrit de la peau** à cette station = plus petite distance du centroïde au maillage de
  la silhouette sur 16 rayons dans le plan normal à la ligne médiane (lancer de rayons BVH, premier impact) ;
- **« section »** si ρ_B5(x) > r_in(station) : la pièce sortirait **même centrée** sur l'axe du doigt de la peau ;
  **« placement résiduel »** sinon : la pièce tiendrait centrée, elle sort parce qu'elle est à côté de l'axe ;
- **« avant la commissure »** : point dont la projection tombe avant le premier centroïde de la branche (paume de la
  silhouette, pas de section de doigt) — compté à part, non attribué.

Les parts sont publiées en **nombre de points** et en **somme des profondeurs hors du corps (cm)**, par doigt, avec
l'ordre inverse pour contrôle (longueur d'abord sur S0, puis placement) : si les deux ordres diffèrent de plus de 10 %
sur une part, c'est écrit. Les points sont aussi classés par **type de pièce** : fût de phalange (`<doigt>_p<i>`, rayon
0,28 / 0,25 / 0,22 cm), charnière (axe, joues, pont, tenon, becs : rayon des joues 0,63 cm, largeur ±0,55 cm), bout.

**Réponse à la question de Pepper** (« corriger les longueurs ferme-t-il le trou des doigts, ou faut-il aussi revoir
les sections ? ») : lue sur la part **longueur** contre la part **section**, après placement, en points et en
profondeur, doigt par doigt et pour la main. Aucune autre lecture.

## 5. Les propositions de correction, sans les appliquer

Pour chaque pièce (§ 2.1) ou doigt (§ 2.3) à |écart| ≥ 0,10 cm : la correction **chiffrée** (de combien, dans quel sens,
sur quelle pièce ; pour un doigt, répartie au prorata de Buchholz, et dit comme tel), et son **effet attendu**, calculé
sur une **copie** des paramètres (rien n'est écrit dans B5) :
- **pince** pouce–index : le solveur du modèle courant (`fr3d.checks.main`, CMC Crisco 27 / 18°, marge 5°), aux trois
  longueurs × 0,9 / 1,0 / 1,1 — face à face (aujourd'hui **87,89 / 85,77 / 83,74°**) et marge (aujourd'hui **4,99–5,00°**) ;
  seulement si la correction touche le pouce ou l'index (sinon : inchangée par construction, dit) ;
- **dégagements** main / cuisse : la plus petite distance publiée d'une pièce de B5 à la cuisse (relue dans
  `degagements.json` ; le ticket donne **3,92 cm**) ; effet borné : un bout de doigt allongé de ΔL s'approche au plus
  de ΔL (`d' ≥ d − ΔL`), raccourci, il ne s'approche pas ;
- **opposition** annulaire / auriculaire : **reste en échec attendu** (FR3DV2-27) ; l'effet de la correction sur les
  distances d'opposition est calculé et publié pour lecture, **sans** « corriger » l'opposition.

**Rien n'est appliqué.** Le tableau et les propositions sont soumis à Pepper.

## 6. Chiffres (écrits après les commits de méthode `f3d9afc` et `eda2c0a`)

Calculs, sur `1db6678` : `fr3d.checks.longueurs_phalanges` (Python pur, longueurs de B5) ;
`fr3d/blender/longueurs_phalanges.py` (Blender 4.5.9, 4 s : peau, états S0 → S3) ;
`fr3d/blender/longueurs_phalanges_recalage.py` (le recalage de FR3DV2-26 rejoué à d'autres longueurs, 3 × ~70 s,
pour lecture) ; `fr3d.checks.longueurs_phalanges_effets` (pince et oppositions des propositions, 73 s, 12 processus).
Artefact : `fr3d/articulations/longueurs_phalanges.json`. **Rien n'a bougé dans B5, la pose, la silhouette ni les
contrôles.** Contrôles de reproduction : S0 redonne **14 910** points hors du corps (FR3DV2-26 § 7.4), S1 **2 288**
(§ 11.9), le recalage rejoué sans changement **2 288**, la pince « actuel » **87,89 / 85,77 / 83,74°** et les
oppositions **2,45 / 2,34 / 2,27** et **3,43 / 3,10 / 2,81 cm** : tous identiques.

### 6.1 Anomalies, en tête

1. **La source des dimensions de B5 sous-estime la main de 1,24 cm.** `longueur_main = 17,2333 cm` est une
   *projection* : (z du pli du poignet − z du bout des doigts) / cos(21,8°), la hauteur divisée par le cosinus de
   l'inclinaison du bras (`silhouette.py`, `longueur_main_le_long_de_l_axe`). Sur le même maillage, entre les **mêmes deux
   points** (centre du poignet `W_s`, bout du majeur), la distance vraie est **18,47 cm** à gauche (vecteur
   +7,19 / −7,13 / −15,45 cm : la main n'est pas dans la direction supposée, écart de 21°). Le doigt de la silhouette
   est un peu fléchi : 18,47 cm est un **minorant** de la longueur de la main tendue.
2. **Cette source n'est pas plus fine que 0,25 cm.** Les deux hauteurs qu'elle utilise sont des niveaux de tranche au
   pas de 0,25 cm (poignet 83,3867 / 83,1367 cm, bout 67,3867 cm, exactement 16,00 cm plus bas) : la même mesure donne
   **17,2333 cm à gauche et 16,9696 cm à droite** (0,264 cm d'écart, une tranche). Le sommet le plus bas des bouts de
   doigts est à 67,7153 cm (G), pas à 67,3867 cm. **Une référence qui bouge d'une tranche entre G et D ne calibre pas
   au seuil de 0,10 cm.**
3. **Les doigts longs de B5 sont trop courts, et c'est prouvé sans pose** (§ 2.3, borne) : déficit **d'au moins 0,75
   (index), 1,19 (majeur), 1,26 (annulaire), 1,79 cm (auriculaire)** à gauche, 0,53 / 0,88 / 0,92 / 1,45 cm à droite.
   **Aucune pose** ne met leur bout au bout de la peau.
4. **Corriger les longueurs ne ferme pas le trou des doigts** (§ 6.4) : sous toutes les variantes calculées, la part
   « longueur » des points hors du corps est **nulle ou négative** (+73 à +1 752 points). Après le placement, le trou
   est d'abord une **question de section** : 53 % des points et 78 % de la profondeur.
5. **Le « 3,92 cm » des dégagements est celui du pouce**, pas le plus petit de la main : à leur butée de flexion MCP,
   les bouts du **majeur (0,2467 cm), de l'annulaire (0,3594), de l'index (0,9882)** et de l'auriculaire (2,1806) sont
   plus près de la cuisse (`mesures_b5.json`, ligne de base `b1ea430`). Tout allongement des doigts longs se lit contre
   ces chiffres, pas contre 3,92.
6. **Les chiffres qu'on traîne ne sont pas des longueurs** (§ 0). Et les **14 910** points de FR3DV2-26 § 7.4 sont
   ceux du pouce en **pose de construction** ; au repos de `1db6678` (pouce au neutre), c'est **12 409** (pouce 3 842 →
   1 341). S0 garde 14 910 pour la reproduction, le chiffre du repos courant est publié à côté.
7. **La peau ne donne pas les centres articulaires** (§ 2.2) : la référence de peau phalange par phalange n'existe pas
   sur cette silhouette. Les écarts de peau sont **par doigt** ; leur répartition par phalange est au prorata de
   Buchholz, **pas observée**.

### 6.2 Les 30 phalanges et les métacarpiens (cm) — centre à centre, pièces montées, `1db6678`

Mesure sur les pièces montées (§ 1), référence « même source » R_src = Buchholz × 17,2333 (§ 2.1). **G = D** pour toutes
les pièces (|G − D| < 1·10⁻⁹ cm) ; **écart à la source < 1·10⁻¹³ cm** partout ; **invariance de pose** 2,4·10⁻¹⁴ cm au
plus (critère 1·10⁻⁶) : aucune part de pose. Dernière colonne : l'écart G / D **de la source elle-même** (k × 0,2637 cm,
la longueur de main G − D de la silhouette), ce qu'une B5 construite sur chaque côté de la silhouette aurait d'écart.

| doigt | pièce | mesuré G | mesuré D | R_src | écart (mesuré − R_src) | G − D (B5) | G − D de la source |
|---|---|---:|---:|---:|---:|---:|---:|
| pouce | mc (CMC → MCP) | 4,3256 | 4,3256 | 4,3256 | 0,0000 | 0,0000 | 0,0662 |
| pouce | p1 | 3,3777 | 3,3777 | 3,3777 | 0,0000 | 0,0000 | 0,0517 |
| pouce | p2 (IP → bout) | 2,7229 | 2,7229 | 2,7229 | 0,0000 | 0,0000 | 0,0417 |
| index | p1 | 4,5668 | 4,5668 | 4,5668 | 0,0000 | 0,0000 | 0,0699 |
| index | p2 | 2,4644 | 2,4644 | 2,4644 | 0,0000 | 0,0000 | 0,0377 |
| index | p3 | 1,6716 | 1,6716 | 1,6716 | 0,0000 | 0,0000 | 0,0256 |
| majeur | p1 | 4,7736 | 4,7736 | 4,7736 | 0,0000 | 0,0000 | 0,0730 |
| majeur | p2 | 2,9297 | 2,9297 | 2,9297 | 0,0000 | 0,0000 | 0,0448 |
| majeur | p3 | 1,8612 | 1,8612 | 1,8612 | 0,0000 | 0,0000 | 0,0285 |
| annulaire | p1 | 4,4634 | 4,4634 | 4,4634 | 0,0000 | 0,0000 | 0,0683 |
| annulaire | p2 | 2,8435 | 2,8435 | 2,8435 | 0,0000 | 0,0000 | 0,0435 |
| annulaire | p3 | 1,8440 | 1,8440 | 1,8440 | 0,0000 | 0,0000 | 0,0282 |
| auriculaire | p1 | 3,5501 | 3,5501 | 3,5501 | 0,0000 | 0,0000 | 0,0543 |
| auriculaire | p2 | 2,0163 | 2,0163 | 2,0163 | 0,0000 | 0,0000 | 0,0309 |
| auriculaire | p3 | 1,6027 | 1,6027 | 1,6027 | 0,0000 | 0,0000 | 0,0245 |
| index | rayon de paume W → MCP | 8,1219 | 8,1219 | 8,1219 | 0,0000 | 0,0000 | — |
| majeur | rayon de paume W → MCP | 7,7186 | 7,7186 | 7,7186 | 0,0000 | 0,0000 | — |
| annulaire | rayon de paume W → MCP | 7,0854 | 7,0854 | 7,0854 | 0,0000 | 0,0000 | — |
| auriculaire | rayon de paume W → MCP | 6,8477 | 6,8477 | 6,8477 | 0,0000 | 0,0000 | — |
| pouce | W → CMC (dépend de la pose : axes décalés) | 4,6314 | 4,6314 | 4,6314 | 0,0000 | 0,0000 | — |
| index / majeur / annulaire / auriculaire | métacarpien **de construction** (u_MCP − u_CMC implicite, CMC implicite à u = 1,2408 cm pour les quatre) | 6,4453 / 6,4280 / 5,7904 / 5,0838 | = G | = | non mesurable (pas de CMC dans B5) | — | 0,0986 / 0,0984 / 0,0886 / 0,0778 |

**Au-dessus de 0,10 cm contre la source : aucune pièce.** B5 réalise exactement ses cotes. **Gauche / droite** : B5
n'en a aucun (miroir exact) ; l'**asymétrie miroir de Dummy 13 (+0,0494 cm) n'entre dans aucune longueur** (aucune
pièce de Dummy 13 dans B5) ; **tout l'écart G / D vient de la silhouette** : 0,264 cm sur la longueur de main source,
0,23 à 0,34 cm sur les cordes de peau (§ 6.3).

### 6.3 Contre la peau, par doigt (§ 2.3) — dimension et pose séparées

| doigt | corde de peau W_s → bout, G / D | incertitude du bout G / D | portée B5 (sans pose) | **Δ_min G / D (dimension, prouvée)** | corde B5 recalée | **Δ à pose appariée (G)** | part de la flexion (Δ − Δ_min) | bout B5 recalé → bout de peau |
|---|---|---|---:|---|---:|---:|---:|---:|
| pouce | 12,5125 / 12,2178 | 0,17 / 0,20 | 15,0576 | −2,55 / −2,84 (aucun déficit prouvé) | 12,6303 | −0,12 | — | 2,48 |
| index | 17,5769 / 17,3511 | 0,12 / 0,08 | 16,8248 | **+0,75 / +0,53** | 15,9554 | **+1,62** | 0,87 | 4,34 |
| majeur | 18,4700 / 18,1625 | 0,08 / 0,10 | 17,2831 | **+1,19 / +0,88** | 17,0513 | **+1,42** | 0,23 | 1,49 |
| annulaire | 17,4991 / 17,1599 | 0,05 / 0,05 | 16,2363 | **+1,26 / +0,92** | 15,9646 | **+1,53** | 0,27 | 1,66 |
| auriculaire | 15,8038 / 15,4661 | 0,04 / 0,08 | 14,0168 | **+1,79 / +1,45** | 13,1358 | **+2,67** | 0,88 | 4,94 |

**Doigts nommés au-dessus de 0,10 cm** (dimension, sans pose) : **index +0,75, majeur +1,19, annulaire +1,26,
auriculaire +1,79 cm** (G). Le pouce n'a pas de déficit prouvable (sa corde de peau est plus courte que sa portée : la
silhouette le tient fléchi et en abduction) ; à pose appariée il serait 0,12 cm trop long, mais son bout recalé est à
2,48 cm du bout de la peau : c'est un **écart de pose**, pas un chiffre de longueur. L'index et l'auriculaire recalés ont
leur bout à **4,3 et 4,9 cm** du bout de leur doigt de peau : leur posture recalée n'est pas celle de la silhouette
(le critère du recalage récompense toute profondeur, FR3DV2-26 § 9.3) ; pour eux, `Δ` mélange encore de la pose, et
**seul `Δ_min` est un chiffre de dimension**.

### 6.4 Longueur contre épaisseur : la réponse chiffrée

**Points de peau des doigts hors du corps (gauche, 16 950 points ; n et somme des profondeurs, cm)**

| état | pouce | index | majeur | annulaire | auriculaire | **tous** |
|---|---|---|---|---|---|---|
| S0, pose de référence (pouce en construction) | 3 842 / 7 368 | 2 534 / 1 773 | 2 498 / 1 955 | 3 035 / 2 379 | 3 001 / 3 333 | **14 910 / 16 808** |
| S0, repos courant (pouce au neutre), lecture | 1 341 / 632 | idem | idem | idem | idem | 12 409 / 10 071 |
| **S1, placement** (recalage du modèle courant) | 937 / 466 | 645 / 109 | 136 / 7 | 263 / 21 | 307 / 31 | **2 288 / 634** |
| **S2, S1 + longueur Δ** (angles de S1, méthode) | 896 / 434 | 1 113 / 385 | 370 / 64 | 724 / 145 | 937 / 377 | **4 040 / 1 404** |
| S2′, longueur Δ sur S0 (ordre inverse) | 3 842 / 7 303 | 2 614 / 2 436 | 2 609 / 2 872 | 3 066 / 3 266 | 3 001 / 4 023 | 15 132 / 19 900 |
| *lecture :* longueur Δ_min, recalage **rejoué** | 937 | 231 | 260 | 475 | 458 | **2 361** |
| *lecture :* longueur Δ, recalage **rejoué** | 902 | 417 | 293 | 515 | 594 | **2 721** |

- **Placement** (S0 → S1) : **−12 622 points (85 %)**, −16 174 de profondeur (96 %).
- **Longueur** : **0 %**. Allonger les doigts **ajoute** des points dehors dans les quatre calculs : +1 752 (angles de
  S1), +222 (ordre inverse), +73 (Δ_min, pose réajustée), +433 (Δ, pose réajustée). Seul l'index gagne (645 → 231 avec
  Δ_min) ; le majeur, l'annulaire et l'auriculaire perdent. Les deux ordres donnent le même signe (pas de réserve de
  10 % à faire : la part est négative dans les deux).
- **Pourquoi** : allongés, les doigts portent leurs charnières plus loin, là où la peau est plus fine. Rayon inscrit de
  la peau des doigts (§ 4, révision 1), médiane **0,62 / 0,59 / 0,58 / 0,54 / 0,47 cm** (pouce → auriculaire) ; les
  **joues des charnières font 0,63 cm** de rayon : elles ne tiennent pas, **même centrées**, sur **50 / 68 / 70 / 79 /
  100 %** de la ligne médiane de chaque doigt. Les fûts (0,22–0,28 cm) tiennent sur 89 à 93 % de la ligne médiane.

**Ce qui reste dehors après le placement (S1, 2 288 points), par la règle S3** :

| | section | placement résiduel | avant la commissure |
|---|---|---|---|
| points | **1 219 (53 %)** | 370 (16 %) | 699 (31 %) |
| somme des profondeurs (cm) | **494 (78 %)** | 38 (6 %) | 102 (16 %) |
| par type de pièce (S1) | charnières 1 699 points (223 cm), fûts 497 (313 cm, dont pouce 338 / 295), bouts 92 (98 cm) | | |

(S3 sur S2, la règle de la méthode : section 2 075 / 955, placement résiduel 1 654 / 421, avant la commissure 311 / 29.)

**Réponse à Pepper : non, corriger les longueurs ne ferme pas le trou des doigts.** La part de la longueur dans les
points hors du corps est **nulle (négative)** ; après le placement, **53 % des points et 78 % de la profondeur sont de la
section** — d'abord les **charnières** (joues de 0,63 cm dans des doigts de 0,47 à 0,62 cm de rayon inscrit), et le
**pouce** (452 des 494 cm de profondeur classés « section » ; ses fûts et son bout y pèsent plus que ses charnières). Le reste : 31 % des points avant la commissure (index et
auriculaire, la paume de la silhouette entre les doigts) et 16 % de placement résiduel. **Les deux sont à corriger,
mais pas pour la même raison** : la longueur parce que les doigts sont trop courts de 0,75 à 1,79 cm (prouvé, § 6.3)
— ce qui ne se voit pas dans les points dehors, puisqu'un doigt trop court reste *dedans* ; la section parce que c'est
elle qui fait sortir la peau.

## 7. Propositions (rien n'est appliqué)

Seuil dépassé par doigt, pas par phalange (§ 6.1, 7) : les propositions corrigent des doigts. Effets calculés sur une
copie des paramètres, recopiés dans l'artefact (`complements.effets`). Pour rejouer :

```
python -m fr3d.checks.longueurs_phalanges_effets --propositions <json> --sortie <effets.json> --processus 12
blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/longueurs_phalanges_recalage.py -- \
    --facteurs '{"index": 1.086421, ...}' --dossier <travail> --bundle <…> --cache <…> --peau <r1_doigts_L> --sortie <r.json>
blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/longueurs_phalanges.py -- --bundle <…> \
    --cache <…> --peau <r1_doigts_L> --sortie fr3d/articulations/longueurs_phalanges.json \
    --recalages base=<r0.json> delta_min=<r1.json> delta_pose_appariee=<r2.json> --effets <effets.json>
```

Propositions calculées : `{"source_18_47": {"longueur_main": 18.47}, "phalanges_delta_min": {"facteurs": {"index":
1.086421, "majeur": 1.124094, "annulaire": 1.137997, "auriculaire": 1.249264}}}` ; recalages rejoués avec `{}`, ces
facteurs, et ceux de Δ (pouce 0,98069, index 1,186319, majeur 1,14833, annulaire 1,167689, auriculaire 1,372155).

### 7.1 P1 — corriger la source : `longueur_main` 17,2333 → **18,47 cm** (+1,2367 cm, × 1,0718), toute la main à l'échelle

La correction porte sur **la mesure de la source** (§ 6.1, 1), pas sur un rapport de Buchholz : 18,47 cm = la distance
vraie W_s → bout du majeur (G), mesurée sur le même maillage. Chaque pièce × 1,0718 : pouce mc / p1 / p2 +0,31 / +0,24 /
+0,20 ; index p1 / p2 / p3 +0,33 / +0,18 / +0,12 ; majeur +0,34 / +0,21 / +0,13 ; annulaire +0,32 / +0,20 / +0,13 ;
auriculaire +0,25 / +0,14 / +0,12 ; rayons de paume +0,49 à +0,58 cm.
- **Ce qu'il reste contre la peau** (Δ_min après P1, G / D) : index −0,46 / −0,68, majeur −0,05 / −0,36, annulaire
  **+0,10** / −0,24, **auriculaire +0,78 / +0,44** : le majeur est ramené à sa peau (par construction), l'**auriculaire
  reste court de 0,78 cm** (le rapport de Buchholz de l'auriculaire ne colle pas à cette silhouette).
- **Pince** (× 0,9 / 1,0 / 1,1 de 18,47 cm) : **exacte, 86,51 / 84,30 / 82,22°**, marge **5,00°** partout, CMC +16,6 /
  +16,0 / +15,4°, abduction 22,0° (aujourd'hui 87,89 / 85,77 / 83,74°) : **tenue, plus en face de 1,4 à 1,5°**.
- **Dégagements** (borne `d' ≥ d − déplacement du bout`, déplacement ≤ 0,0718 × portée) : pouce 3,92 → ≥ 2,84 cm ;
  auriculaire 2,18 → ≥ 1,18 ; **index 0,99 → ≥ −0,22, majeur 0,25 → ≥ −0,99, annulaire 0,36 → ≥ −0,81** : la borne
  n'exclut plus le contact avec la cuisse aux butées de flexion MCP de ces trois doigts. Le chiffre exact demande la
  scène des mains rejouée (Blender, `scene_mains.py`), **non faite** ici.
- **Opposition** annulaire / auriculaire : **reste en échec** (résidu 2,38 / 2,30 / 2,21 et 3,21 / 2,89 / 2,69 cm,
  aujourd'hui 2,45 / 2,34 / 2,27 et 3,43 / 3,10 / 2,81) ; FR3DV2-27, pas touchée.
- Effet sur les points de peau : **non calculé** (une main à l'échelle demande un nouveau tirage des points de peau de
  B5 ; § 6.4 dit déjà que la longueur ne ferme pas le trou).

### 7.2 P2 — phalanges seules, de Δ_min, MCP et CMC fixes (pour comparaison)

Index × 1,0864, majeur × 1,1241, annulaire × 1,1380, auriculaire × 1,2493 sur p1, p2, p3 (prorata de Buchholz) ; pouce
inchangé. Index p1 / p2 / p3 +0,39 / +0,21 / +0,14 ; majeur +0,59 / +0,36 / +0,23 ; annulaire +0,62 / +0,39 / +0,25 ;
auriculaire +0,88 / +0,50 / +0,40 cm.
- **Pince : perdue.** Résidu **0,38 / 0,42 / 0,46 cm**, pas exacte, bouts qui se recouvrent (−0,18 / −0,12 / −0,23 cm),
  CMC au coin du domaine réduit (21,5 / 22,0°). Un index plus long sans pouce plus long sort de la portée du pouce.
- **Dégagements** : index → ≥ 0,24, auriculaire → ≥ 0,39, **majeur → ≥ −0,94, annulaire → ≥ −0,90** ; pouce inchangé.
- **Opposition** : échec, plus loin (3,03–3,07 et 3,51–3,84 cm).
- Points de peau (recalage rejoué) : 2 288 → 2 361.
- **Non recommandée** : elle casse la pince et ne ferme pas le trou.

## 8. Ce qui attend la décision de Pepper

1. **La source** : remplacer `longueur_main = 17,2333` (projection, au pas de 0,25 cm) par une distance vraie W_s → bout
   du majeur (18,47 cm à gauche, 18,16 cm à droite), et **choisir le côté ou la moyenne** (la silhouette diffère de
   0,23 à 0,34 cm entre G et D). P1 est l'option chiffrée ; elle garde la pince.
2. **L'auriculaire** : après P1, encore 0,78 cm (G) / 0,44 cm (D) trop court : changer son rapport (Buchholz 0,295 /
   0,206 / 0,117 / 0,093) ou l'accepter.
3. **Les sections** : les joues des charnières (rayon 0,63 cm, `Charniere.distance_pont`) dépassent la peau des doigts
   sur 50 à 100 % de leur longueur ; c'est la première cause du trou (53 % des points, 78 % de la profondeur). À
   rouvrir avec FR3DV2-16 (forme fine) ou dans un ticket de charnière : la longueur ne le réglera pas.
4. **Les dégagements des doigts longs à la butée MCP** (0,25 / 0,36 / 0,99 cm aujourd'hui) : toute correction de
   longueur doit être rejouée dans la scène des mains avant d'être appliquée.
5. **La répartition par phalange** n'est pas observable sur cette peau : si Pepper veut une correction phalange par
   phalange, il faut une autre référence (une main squelettée, ou des repères posés à la main sur la silhouette).
6. **Opposition annulaire / auriculaire** : inchangée, FR3DV2-27.

## 9. Passe 2 — décisions de Pepper : mesure exacte de la main, P1, déficit résiduel par doigt

Décisions de Pepper sur le § 8 : **P1 retenue** (toute la main à l'échelle de la longueur mesurée), **P2 rejetée** (elle
perd la pince). La longueur se **mesure** avant de se corriger ; le déficit résiduel de chaque doigt après P1 se corrige
**au niveau du doigt entier**. Les sections des charnières (§ 8, 3) sont **hors de cette passe** : FR3DV2-30, bloqué par
ce ticket (la nouvelle longueur déplace les charnières par rapport à la peau). Un commit par étape, dans l'ordre
ci-dessous ; la ligne de base de comparaison est la scène des mains **rejouée** sur `1db6678`.

### 9.1 Ligne de base : la scène des mains rejouée sur `1db6678`

`fr3d/blender/scene_mains.py`, inchangé, sur le modèle de `1db6678` (la branche n'a touché à aucun fichier de B5, de la
pose ni des contrôles depuis `1db6678`). Valeurs relevées (artefact `fr3d/articulations/longueur_main_p1.json`, clé
`ligne_de_base`) : dégagement de chaque bout de doigt à la cuisse à sa butée de flexion MCP (`par_cible.corps` de
`degagement.B5_main`) ; pince pouce–index aux trois longueurs (face à face, résidu, marge) ; contacts main / corps des
poses ; et, **relus** dans les artefacts de la passe 1 (pas rejoués : les points de peau de B5 de FR3DV2-26 passe 2 ne
sont plus sur disque, § 9.7), les points hors du corps et les p95. Ce sont les « avant » de chaque étape.

**Rejeu** : Blender 4.5.9, `scene_mains.py` → `out/base/mesures_b5.json` (hors dépôt) ; comparé clé par clé à
`fr3d/articulations/mesures_b5.json` de `1db6678` (durées et compteurs exclus) : **0 différence**. La scène des mains de
`1db6678` est reproduite exactement ; ses chiffres sont la ligne de base. Relevé :
`python -m fr3d.checks.longueur_main_p1 --etat ligne_de_base_1db6678 --scene out/base/mesures_b5.json` (57 s) et
`--points-relus`.

| ligne de base `1db6678` (G = D) | valeur |
|---|---|
| longueur_main (source, projection) | 17,2333 cm |
| pince × 0,9 / 1,0 / 1,1 : face à face | **87,89 / 85,77 / 83,74°**, exacte (résidu 1·10⁻⁶ cm), bouts à 0,05 cm |
| pince : marge min aux butées de CMC | **5,00 / 5,00 / 5,00°** (abduction ; CMC flexion 16,89 / 16,41 / 15,87°) |
| bout du doigt → cuisse, à la butée de flexion MCP (90,688°), bras pendant | pouce 3,9165 (butée MCP 60,562°) ; **index 0,9882 ; majeur 0,2467 ; annulaire 0,3594 ; auriculaire 2,1806 cm** (paire `<doigt>_bout / D13_thigh`) |
| plus petit dégagement main / corps sur toutes les butées | majeur MCP flexion, 0,2467 cm |
| jeu main–cuisse au repos (B5) | 4,9545 cm |
| contacts main / corps (repos ; ouverte, poing, pince × coude 90° et abduction 20°) | aucun ; erreurs de scène : aucune |
| points de peau de B5 hors du corps (16 950, relus) | S0 construction **14 910** (p95 3,03 cm) ; S0 repos courant 12 409 (p95 1,57) ; **S1 placement 2 288 (p95 0,187 cm, max 2,11)** |
| S1 par doigt, pouce / index / majeur / annulaire / auriculaire | 937 / 645 / 136 / 263 / 307 points ; p95 0,94 / 0,25 / −0,02 / 0,05 / 0,09 cm |

### 9.2 La longueur de la main : définition, écrite avant la mesure

**Ce qu'on mesure** : la distance **euclidienne** du **centre du poignet** `W_c` au **sommet de peau le plus distal du
majeur** `T`, lue **sur les sommets du maillage**. Aucune tranche horizontale, aucune projection, aucun cosinus.

**La peau** : la silhouette de la source, **Human Base Meshes v1.4.1, `GEO-body_female_realistic`, multirésolution
niveau 2, mise à 160,00 cm** (`exploration_dummy13.silhouette(scène, bundle, 2)`, le maillage même des passes 1 et
FR3DV2-26). Côté **gauche** = `x > 0` ; côté **droit** = le même maillage miroir en X (`x → −x`), mesuré par la même
procédure (les points de départ du côté droit sont ceux de `details_silhouette_cote_droit`, déjà ramenés à `x > 0`).

**Le centre du poignet `W_c`** — comment il est obtenu :
1. **Repère : l'axe de l'avant-bras de la peau**, `a`. Départ : la direction coude → poignet de la source
   (`coude_apose_xyz` → `poignet_apose_xyz`), qui ne sert que de point de départ. Le long de cette direction, sections
   **planes perpendiculaires** de l'avant-bras à `s = −12 … −3 cm` du poignet de la source (pas de 0,5 cm) ; `a` = la
   droite des moindres carrés (SVD) par leurs centroïdes ; on recommence une fois avec `a`. L'axe est donc celui de la
   peau, pas celui des niveaux de tranche.
2. **Section** : intersection **exacte** du maillage par le plan normal à `a` à l'abscisse `s` (chaque arête qui
   traverse le plan donne un point, par interpolation linéaire sur l'arête), points à moins de 6 cm de l'axe (le
   poignet seul ; le corps est à plus de 15 cm). **Périmètre** = périmètre de l'enveloppe convexe de ces points (la
   mesure de la source, `perimetre_convexe`) ; **centre de la section** = centroïde d'aire de cette enveloppe convexe.
3. **Où est le poignet le long de `a`** : la **règle même de la source** (`silhouette.py` : « bout distal de
   l'étranglement de l'avant-bras, périmètre à moins de 10 % du minimum, là où la main commence à s'élargir »), lue en
   **continu** au lieu de tranches de 0,25 cm : `p_min` = minimum du périmètre sur `s ∈ [−12 ; +1] cm` (balayage au pas
   de 0,05 cm, puis section dorée à 10⁻⁴ cm) ; `s_W` = la **première** abscisse distale du minimum où le périmètre
   dépasse `1,10 · p_min` (bissection à 10⁻⁴ cm entre le dernier pas sous le seuil et le premier au-dessus).
4. `W_c` = le **centre de la section** à `s_W`.

**Pourquoi ce point-là** :
- c'est le point que **la source** appelle le pli du poignet (même règle, même seuil de 10 %) : on change la précision
  de la lecture (continue, dans le plan de l'avant-bras), **pas** le repère anatomique ; la valeur mesurée remplace la
  source sans changer ce qu'elle désigne ;
- c'est le point que le recalage de FR3DV2-26 associe à **W**, le centre du poignet de B4 (`W ↔ W_s`) ; et W est
  l'origine d'où B5 compte `longueur_main` (le majeur finit à `longueur_main` de W le long de u, `b5_main.u_mcp`) : la
  longueur mesurée depuis ce point est donc exactement celle que B5 doit réaliser depuis W ;
- le **centre** de la section (et non un point de la peau dorsale ou palmaire) parce que W est un centre articulaire :
  sur la peau, le seul point qui lui correspond sans hypothèse d'épaisseur est le centre de la section du poignet.

**Ce qu'il ne contient pas, et la sensibilité publiée** : `W_c` est un repère de peau, pas le centre de rotation du
carpe (la silhouette n'a pas de squelette, § 2.2). Publiés à côté de la mesure : le déplacement de `W_c` et de la
longueur pour un seuil de **5 % et 15 %** au lieu de 10 %, et pour une fenêtre du minimum de **[−10 ; +1] cm** ; la
distance de `W_c` au poignet de la source (`poignet_apose_xyz`).

**Le bout `T`** : `T = argmax |v − W_c|` sur les **sommets de la branche du majeur** (branches de `lignes_mediane`,
FR3DV2-26 § 8.2, inchangée, partant de `W_c` et de `a`). Sur un maillage triangulé, la distance à un point est convexe :
son maximum sur la surface est **atteint en un sommet**. `L = |T − W_c|` est donc la distance exacte, sur ce maillage,
du centre du poignet au point de peau le plus distal du majeur — sans erreur de lecture du bout. Le majeur de la
silhouette est un peu fléchi : `L` est un minorant de la main tendue (dit, pas corrigé).

**Les deux côtés** : `L_G` et `L_D`. **On retient le côté gauche**, côté source (B5 droit est le miroir de B5 gauche).
L'écart `L_G − L_D` est publié **pour information** ; il appartient à l'asymétrie connue de la silhouette / Dummy 13
(l'asymétrie miroir de Dummy 13, +0,0494 cm) et n'entre **pas** dans la source.

**Contrôle de reproduction** : la même procédure, avec le poignet de la source `poignet_apose_xyz` à la place de `W_c` et
le bout géodésique de la passe 1, doit redonner **18,4700 cm** (G) — sinon le maillage ou les branches ont changé.

### 9.3 P1 : la source de B5 remplacée par la mesure

- `b5_main.Parametres.longueur_main` (aujourd'hui **17,2333**, la projection `longueur_main_le_long_de_l_axe` de
  `mesures_silhouette.json`) devient **`L_G` arrondie à 10⁻⁴ cm**. Toutes les longueurs de B5 restent
  `Buchholz × longueur_main` : **toute la main à l'échelle** (P1). La constante n'est écrite **qu'à un endroit**
  (`Parametres.longueur_main`) ; un test la compare à l'artefact de la mesure (comme `test_neutre_mesure`).
- Le **protocole de proportions** (contrôle « B5 1 », `fr3d.checks.main.reference`) lit aujourd'hui sa longueur de
  référence dans la projection (17,2333 ± 0,5386 cm, deux tranches / cos). Il lira **la mesure exacte**
  (`longueur_main_p1.json`), et sa tolérance devient le **seuil de calibrage de 0,10 cm** (la mesure n'a plus
  l'incertitude de deux tranches). La projection reste dans `mesures_silhouette.json` (artefact d'exploration), lue par
  plus personne pour B5.
- **Critères de la pince inchangés** : face à face < 90° et marge ≥ 4,99° aux trois longueurs (× 0,9 / 1,0 / 1,1) — lus
  dans le contrôle « B5 5 » du build, pas recopiés de la projection (86,51 / 84,30 / 82,22° y étaient calculés à 18,47).

### 9.4 Le déficit résiduel par doigt, après P1

Même borne **sans pose** qu'au § 2.3, avec le repère du § 9.2 : `D_s(f) = max |v − W_c|` sur les sommets de la branche
du doigt `f` (même définition que `L`, doigt par doigt) ; `P_B5(f) = |W → MCP| + p1 + p2 + p3` (pouce : `|W → CMC| +
mc + p1 + p2`), sur les pièces montées après P1 (`fr3d.checks.longueurs_phalanges`) ; **déficit résiduel**
`Δ(f) = D_s(f) − P_B5(f)` (G ; D pour information). Le majeur est ~0 par construction (il est la définition de `L`, à
l'écart près de `|W → MCP|` à `u_MCP`, l'entraxe).

### 9.5 La correction au niveau du doigt entier

Chaque doigt à **Δ(f) > 0,10 cm** après P1 :
- **longueur totale du doigt sur la peau** : `S(f) = D_s(f) − |W → MCP(f)|` (pouce : `− |W → CMC| − mc`), la somme des
  phalanges qui met la portée de B5 au bout de la peau ;
- **répartie entre ses phalanges dans les proportions actuelles de B5** (Buchholz) : `p_i' = S(f) · k_i / Σ k`, soit un
  facteur unique `λ(f) = S(f) / Σ p_i` sur les trois phalanges ; **la MCP ne bouge pas** (le métacarpien et la paume
  restent ceux de P1) ;
- écrite dans B5 comme **un facteur par doigt** (`Parametres.facteurs_doigts`, arrondi à 10⁻⁶), relatif à
  `longueur_main` (il suit donc les × 0,9 / 1,1 de la pince) ; `u_mcp` reste calculé sur les rapports de Buchholz seuls
  (la paume ne change pas avec un doigt).
- **Pas de correction phalange par phalange** : la peau de la silhouette ne donne **aucune** référence par phalange
  (§ 2.2 : pas de squelette, pas de relief articulaire, arêtes de 0,21 cm) ; la répartition est celle de B5, **pas
  observée**, et on n'en invente pas d'autre.
- **L'index et le pouce** : leur correction toucherait la pince pouce–index. Si l'un d'eux est au-dessus de 0,10 cm
  après P1, il **n'est pas corrigé dans cette passe** : son chiffre et l'effet attendu sur la pince (calculé sur une
  copie des paramètres) sont donnés, et la décision attend Pepper.

### 9.6 Les dégagements, relus dans la scène rejouée

Après P1 et la correction des doigts : `scene_mains.py` **rejouée** (pas de borne, pas de projection) ; pour chaque doigt
long, **à sa butée de flexion MCP** (une charnière seule à sa butée, les autres au repos, bras pendant : la pose de
`degagement_butee`, inchangée), la plus petite distance de ce que porte la charnière à la cuisse (`par_cible.corps`) —
avant (§ 9.1) et après. Les autres butées et les poses de la scène sont relues par le même artefact (erreurs de scène).
**Un dégagement nul ou négatif** (contact) dans une pose atteignable **bloque** : aucune butée n'est déplacée ; sont
donnés la pose, la pièce, la profondeur (distance signée du bout au maillage de la cuisse) et la butée qui l'éviterait.

### 9.7 Ce que cette passe ne mesure pas

Les **points de peau hors du corps** après P1 : il faudrait un nouveau tirage des points de peau de B5 (passe 2 de
FR3DV2-26, `enveloppes_surface`) et un recalage rejoué ; les points de la passe 1 (`r1_doigts_L`) ne sont plus sur disque.
Leur question — la section — est celle de FR3DV2-30. Les valeurs « avant » (14 910 / 2 288 / p95) sont relevées au
§ 9.1 pour que FR3DV2-30 parte d'elles.

## 10. Chiffres de la passe 2 (écrits après le commit de méthode `ec028ed`)

### 10.1 La longueur de la main, mesurée (§ 9.2)

`blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/longueur_main_exacte.py -- --bundle <…>`
(Blender 4.5.9, 8 s, déterministe : deux exécutions, mêmes chiffres) → clé `mesure` de
`fr3d/articulations/longueur_main_p1.json`.

**Contrôle de reproduction** (poignet et axe de la source, bout géodésique, comme la passe 1) : **18,4700** cm au majeur
gauche, et les dix cordes de la passe 1 (§ 6.3, G et D) redonnées **à 10⁻⁴ cm près**. Contrôles : le sommet le plus loin
de `W_c` sur les cinq branches est celui du majeur, des deux côtés ; le nommage des doigts (par le bout de la passe 1)
concorde avec l'ordre indépendant (pouce = séparation la plus précoce, doigts longs rangés depuis le pouce).

| | gauche (retenu) | droit (information) |
|---|---:|---:|
| **L = \|T − W_c\|** (centre du poignet → sommet le plus distal du majeur) | **18,1831 cm** | 18,2702 cm |
| source actuelle (projection, tranches de 0,25 cm) | 17,2333 | 16,9696 |
| passe 1 (poignet de la source, bout géodésique) | 18,4700 | 18,1625 |
| `W_c` (repère squelette, cm) | (33,7376 ; −11,5321 ; 82,9105) | (33,7069 ; −11,4710 ; 82,9386) en miroir |
| distance de `W_c` au poignet de la source | 0,5762 | 0,5218 |
| axe de l'avant-bras de la peau / direction coude → poignet de la source | 1,08° | 0,92° |
| minimum du périmètre (s, périmètre) | −2,2145 cm ; 15,0076 cm | −2,1612 ; 14,9730 |
| poignet : s_W (depuis le poignet de la source), périmètre (1,10 × min) | +0,4204 cm ; 16,5083 cm | +0,0594 ; 16,4704 |
| section du poignet : points, aire | 191 ; 20,01 cm² | 189 ; 19,84 cm² |

**Écart G − D = −0,0871 cm**, pour information (le droit est plus long d'un peu moins d'une demi-tranche ; il n'entre
pas dans la source). Le signe est l'inverse de celui de la projection (+0,264) : l'écart G / D de la projection était
celui des niveaux de tranche du poignet (83,3867 / 83,1367), pas celui de la main.

**Sensibilité au repère du poignet (§ 9.2, publiée, pas retenue)** :

| variante | s_W (G) | déplacement de W_c | L (G) | écart à 18,1831 | L (D) | écart |
|---|---:|---:|---:|---:|---:|---:|
| seuil 5 % | −0,3512 | 0,7955 | 18,9694 | **+0,7863** | 18,9891 | +0,7189 |
| seuil 15 % | +0,9024 | 0,5186 | 17,6843 | **−0,4988** | 17,7338 | −0,5364 |
| fenêtre du minimum [−10 ; +1] cm | +0,4204 | 0 | 18,1831 | 0 | 18,2702 | 0 |

**Anomalie** : la lecture est exacte, mais **le repère du poignet ne l'est pas au seuil de 0,10 cm** : la règle des 10 %
de la source (« là où la main commence à s'élargir ») déplace la longueur de **≈ 0,13 cm par point de seuil**
(+0,79 cm à 5 %, −0,50 cm à 15 %). La section du poignet s'élargit lentement (16,5 cm de périmètre à `s_W` pour 15,0 au
minimum, sur 2,6 cm) : le pli du poignet n'a pas de signature nette sur cette peau. **18,1831 cm est la valeur de la
méthode commitée** (seuil 10 %, celui de la source) ; sa précision sur le repère est de l'ordre de ± 0,5 cm, pas de
0,10 cm. La source de B5 prend 18,1831 (§ 9.3) ; le choix d'un autre repère du poignet (un seuil sourcé, ou le centre
articulaire d'une main squelettée) est une décision à part (§ 11).

### 10.2 P1 appliquée : la source de B5 = 18,1831 cm, toute la main à l'échelle

**Ce qui est remplacé** : `fr3d/articulations/b5_main.py`, `Parametres.longueur_main` : **17,2333 → 18,1831 cm**
(× 1,055114, +0,9498 cm). Toutes les longueurs de B5 restent `Buchholz × longueur_main` : `SEGMENTS_BUCHHOLZ` ne change
pas, chaque pièce et chaque rayon de paume sont multipliés par 1,055114. La valeur n'est écrite **que là** ; elle est
la mesure (`longueur_main_p1.json`, `mesure.retenu`) arrondie à 10⁻⁴, et `tests/test_main.py::test_longueur_main_mesuree`
les compare. Le protocole de proportions (`fr3d.checks.main.reference`, contrôle « B5 1 ») lit la mesure
(`longueur_main_mesuree`) avec la tolérance de 0,10 cm ; la projection 17,2333 reste dans `mesures_silhouette.json`
(artefact d'exploration) et n'est plus lue pour B5. `rendu_mains.py` lit la référence au lieu de « 17,23 ± 0,54 » écrit
en dur. Ce qui ne change pas : les rayons des phalanges, les charnières, la paume (largeur, épaisseur, début), les
butées, la CMC du pouce (`Parametres.cmc` est en cm absolus : la base du pouce ne bouge pas, ses longueurs oui).

**Déficit résiduel par doigt après P1** (§ 9.4 ; `python -m fr3d.checks.longueur_main_p1 --residuels apres_P1`) :

| doigt | corde de peau G (D) | portée B5 après P1 | **Δ G** | Δ D (information) | au-delà de 0,10 cm |
|---|---:|---:|---:|---:|---|
| pouce | 12,6797 (12,7535) | 15,6322 | −2,9525 | −2,8787 | non (aucun déficit prouvable) |
| index | 17,4344 (17,5477) | 17,7064 | **−0,2720** | −0,1587 | non |
| majeur | 18,1831 (18,2702) | 18,2303 | **−0,0472** | +0,0399 | non |
| annulaire | 17,1112 (17,1380) | 17,1254 | **−0,0142** | +0,0126 | non |
| auriculaire | 15,3264 (15,3267) | 14,7351 | **+0,5913** | +0,5916 | **oui** |

Un Δ négatif n'est pas un excès prouvé (la silhouette peut être fléchie, § 2.3) : seul un Δ positif est un déficit. Après
P1, **seul l'auriculaire** reste court au-delà du seuil (la projection disait 0,78 cm ; la mesure dit **0,59 cm**).
**L'index ne bouge pas** (Δ = −0,27) : la pince pouce–index n'est pas touchée par la correction des doigts (§ 9.5).

### 10.3 Correction au niveau du doigt entier : l'auriculaire

Un seul doigt au-delà de 0,10 cm après P1 : **l'auriculaire, +0,5913 cm** (G). Pas l'index, pas le pouce : **la pince
n'est pas touchée** par cette correction (§ 9.5).

- **Longueur totale du doigt sur la peau** : `S = D_s − |W → MCP| = 15,3264 − 7,1709 =` **8,1555 cm** ; somme des
  phalanges de B5 après P1 : 7,5642 cm ; **facteur du doigt entier λ = 8,1555 / 7,5642 = 1,078172** (arrondi à 10⁻⁶).
- **Répartie dans les proportions actuelles de B5** (Buchholz 0,206 / 0,117 / 0,093) : **p1 3,7457 → 4,0385 (+0,2928),
  p2 2,1274 → 2,2937 (+0,1663), p3 1,6910 → 1,8232 (+0,1322) cm**. Métacarpien, MCP, paume : inchangés
  (`u_mcp` sur les rapports de Buchholz seuls ; test `test_doigt_entier_ne_deplace_ni_mcp_ni_proportions`).
- **Pas de correction phalange par phalange** : la peau de la silhouette ne donne aucune référence par phalange (§ 2.2) ;
  la répartition est celle de B5, pas une observation.
- Où c'est écrit : `b5_main.Parametres.facteurs_doigts = (("auriculaire", 1.078172),)`, relatif à `longueur_main` (il
  suit les × 0,9 / 1,1) ; `Parametres.longueurs(doigt)` l'applique aux phalanges ; test `test_facteur_doigt_entier_mesure`
  (la valeur = `residuels.apres_P1` de l'artefact, et plus aucun doigt au-delà du seuil après correction).

**Tableau des résiduels** (G ; D pour information ; `--residuels apres_P1` puis `--residuels apres_doigt_entier`) :

| doigt | Δ avant P1 (projection 17,2333, peau du § 9.2) | **Δ après P1** | correction | **Δ après correction du doigt entier** |
|---|---:|---:|---|---:|
| pouce | −2,3779 (D −2,3041) | −2,9525 (D −2,8787) | aucune | −2,9525 (D −2,8787) |
| index | +0,6096 (D +0,7229) | **−0,2720** (D −0,1587) | aucune (sous le seuil ; la pince) | −0,2720 (D −0,1587) |
| majeur | +0,9000 (D +0,9871) | −0,0472 (D +0,0399) | aucune | −0,0472 (D +0,0399) |
| annulaire | +0,8749 (D +0,9017) | −0,0142 (D +0,0126) | aucune | −0,0142 (D +0,0126) |
| auriculaire | +1,3096 (D +1,3099) | **+0,5913** (D +0,5916) | **λ = 1,078172** sur p1, p2, p3 | **0,0000** (D +0,0003) |

(La colonne « avant P1 » est la borne du § 9.4 avec le repère du § 9.2 ; la passe 1 donnait 0,75 / 1,19 / 1,26 / 1,79
avec le poignet de la source et le bout géodésique, § 6.3 : les deux poignets diffèrent de 0,58 cm.)

### 10.4 La pince, aux trois longueurs (contrôle « B5 5 », critères inchangés)

`python -m fr3d.checks.longueur_main_p1 --etat <état> --scene <mesures_b5.json rejouée>` (le solveur du build,
`mesure_crisco_marge.mesurer`, aux × 0,9 / 1,0 / 1,1 de `longueur_main`) :

| état | longueur_main | face à face × 0,9 / 1,0 / 1,1 | marge min aux butées de CMC | CMC flexion | exacte, bouts |
|---|---:|---|---|---|---|
| ligne de base `1db6678` | 17,2333 | 87,89 / 85,77 / 83,74° | 5,00 / 5,00 / 5,00° | 16,89 / 16,41 / 15,87° | oui, 0,05 cm |
| **après P1** | 18,1831 | **86,83 / 84,64 / 82,56°** | **5,00 / 5,00 / 5,00°** | — | oui, 0,05 cm |
| **après P1 + auriculaire** | 18,1831 | **86,83 / 84,64 / 82,56°** | **5,00 / 5,00 / 5,00°** | — | oui, 0,05 cm |

**Tenue** : face à face < 90° et marge ≥ 4,99° aux trois longueurs. La projection donnait 86,51 / 84,30 / 82,22° **à
18,47 cm** ; à la longueur mesurée (18,1831) c'est 86,83 / 84,64 / 82,56° — plus en face que la ligne de base de 1,06 à
1,18°. La correction de l'auriculaire ne change pas la pince (l'index et le pouce n'ont pas bougé) : chiffres
identiques au centième.

### 10.5 Les dégagements, relus dans la scène rejouée — **un contact : le majeur**

`scene_mains.py` rejouée deux fois (P1 seule : `out/p1/`, hors dépôt ; P1 + auriculaire : `fr3d/articulations/
mesures_b5.json`). Pose : la charnière MCP seule à sa butée de flexion (90,688°, mesurée, inchangée), les autres au
repos, bras pendant (`degagement_butee`). Distance de ce que porte la MCP à la cuisse (`par_cible.corps`, paire
`<doigt>_bout / D13_thigh`) ; G = D partout.

| doigt (butée MCP 90,688°) | ligne de base `1db6678` | après P1 | **après P1 + auriculaire** |
|---|---:|---:|---:|
| index | 0,9882 | 0,5344 | **0,5344** |
| **majeur** | 0,2467 | **contact** | **contact : 0,269 cm dans la cuisse** |
| annulaire | 0,3594 | 0,1230 | **0,1230** |
| auriculaire | 2,1806 | 1,8536 | **1,3215** |
| (pouce, butée MCP 60,562°) | 3,9165 | 3,7607 | 3,7607 |

Profondeur et angle de contact : `fr3d/blender/contact_doigts_cuisse.py` → `fr3d/articulations/contact_doigts_cuisse.json`
(même scène ; profondeur = plus grande distance d'un sommet des pièces du doigt au-dedans de `D13_thigh`, parité de
rayons ; angle = plus grand angle de flexion MCP sans contact, dichotomie à 0,001°).

**Le contact (bloquant, présenté avant de toucher aux butées — aucune butée n'a été déplacée)** :
- **pose** : majeur, MCP seule fléchie à sa butée **90,688°** (IPP et IPD à 0°), tous les autres doigts au repos, bras
  pendant au repos (ossature entière, côté droit en miroir) ; G et D ;
- **pièce** : `FR2_sq_main_majeur_bout.<c>` (le bout du majeur) contre `D13_thigh.<c>` (la membrure de cuisse de
  Dummy 13) ;
- **profondeur** : **0,269 cm** dans la cuisse ;
- **ce que la butée devrait devenir pour l'éviter** : le dernier angle sans contact est **86,119°** (distance 0,0011 cm) :
  la butée de flexion MCP du majeur devrait descendre à **≤ 86,1°** (−4,57°), **sous la cible AMA de 90°** (contrôle
  « B5 3 » : cible ≤ butée ≤ cible + 1°) — ce serait un écart déclaré, pas un réglage. Autres voies, hors de cette passe :
  écarter le bras (abduction de repos), ou relire la cuisse provisoire de Dummy 13.
- **effet sur le build** : la scène des mains écrit le contact dans ses erreurs (« B5 L / R majeur_mcp flexion : contact
  à la butée ») ; les contrôles « B5 7 » et « B5 11 » échouent sur ces deux lignes et rien d'autre (§ 10.7).

**L'annulaire passe à 0,123 cm** et l'index à 0,534 cm : positifs, mais l'annulaire est à 1,2 mm de la cuisse.

**La pose du contact est-elle atteignable ?** C'est la question que la décision demande, et elle n'est pas tranchée par
le dépôt. La pose de la table des butées (FR3DV2-24) fléchit **la MCP seule**, IPP et IPD tendues. Or B5 est décrit
avec **un degré de liberté par doigt** (MCP = 0,9 t, IPD = 0,7 t ; FR3DV2-4 étape 7 § 1.7, « choix de conception ») —
mais **aucune réalisation mécanique du couplage n'est écrite** : chaque charnière a son axe, ses becs et son pont, et
rien n'empêche, sur la pièce imprimée, de plier la MCP seule. Le long de la **flexion couplée** (t de 0 à 100,5°, pas
de 1°, même scène, bras pendant), le bout de chaque doigt reste loin de la cuisse :

| doigt (G = D) | minimum au corps sous la flexion couplée | à t (MCP / IPP / IPD) |
|---|---:|---|
| index | 2,6408 cm | 59° (53,1 / 59,0 / 41,3°) |
| **majeur** | **1,8762 cm** | 58° (52,2 / 58,0 / 40,6°) |
| annulaire | 2,0230 cm | 55° (49,5 / 55,0 / 38,5°) |
| auriculaire | 3,0716 cm | 56° (50,4 / 56,0 / 39,2°) |

Donc : **si le couplage est mécanique** (un tendon, une bielle), la pose du contact n'est pas atteignable et rien ne
touche ; **si les charnières sont libres** (charnières à friction, comme Dummy 13), elle l'est, et le majeur entre de
0,269 cm dans la cuisse. Décision de Pepper (§ 11).

### 10.6 Ce que P1 entraîne hors des doigts — relu, pas corrigé

- **Le neutre de la CMC du pouce** (`pouce_neutre_radial_deg` / `_palmaire_deg` = 37,6 / 23,8°, FR3DV2-26 § 10.8) est une
  **mesure qui lit la longueur du métacarpien de B5** (`fr3d.checks.neutre_cmc` : la MCP de la silhouette est prise à
  `L_mc` de la CMC sur l'axe proximal du pouce). À 17,2333 : 37,6458 / 23,7918° (→ 37,6 / 23,8) ; **à 18,1831 (P1) :
  37,7228 / 23,4086°** (→ 37,7 / 23,4), avec le repère rigide du poignet du recalage d'alors (`recalage_main_b5.json`,
  calculé aux anciennes longueurs ; le rejouer demande les points de peau de FR3DV2-26 passe 2, qui ne sont plus sur
  disque). **Non changé ici** : il déplacerait le pouce, et la pince est décidée sous FR3DV2-26. Effet lu sur une copie
  des paramètres : avec 37,7 / 23,4°, la pince serait **87,96 / 85,84 / 83,84°, marge 5,00°** — elle tiendrait.
  `test_neutre_mesure` compare désormais à la mesure faite **avec la géométrie de son recalage** (longueur 17,2333) ;
  c'est écrit dans le test. L'orientation axiale (19,1°) ne bouge pas : 19,0645 → 19,0835°.
- **Les scènes qui montent B5** : rejouées toutes les cinq (mains, épaule-poignet, colonne-cou, jambes, orteils), table
  des dégagements régénérée ; ce qui bouge est relevé en § 10.7. Ligne de base de `mesures_b5.json` déplacée (§ 10.7).
- **Les enveloppes (FR3DV2-24, `enveloppes.json`)** gardent les points d'ossature de `main.L` / `doigts.L` (31 / 49 points)
  **aux anciennes longueurs** ; aucun contrôle ne le voit (les entrées B5 de la table sont « à mesurer »). À régénérer
  après FR3DV2-30, qui change encore les pièces de la main : **dette écrite**, pas corrigée ici.
- **Les points de peau hors du corps** (§ 9.7) : non rejoués.

## 11. Ce qui attend la décision de Pepper (passe 2)

0. **L'index n'a pas bougé** (Δ = −0,27 cm après P1) : la pince pouce–index n'est touchée par aucune correction de doigt.
1. **Le contact du majeur à sa butée de flexion MCP** (§ 10.5) : 0,269 cm dans la cuisse, MCP seule à 90,688°, bras
   pendant ; dernier angle libre 86,119°. Aucune butée déplacée. À trancher : la pose « MCP seule, IP tendues » est-elle
   atteignable (charnières libres) ou non (couplage mécanique) ? Si oui : butée MCP du majeur à ≤ 86,1° (écart déclaré
   sous la cible de 90°), ou repos du bras plus écarté, ou autre. Le build reste rouge sur ces deux lignes de scène tant
   que ce n'est pas tranché.
2. **Le repère du poignet** (§ 10.1) : la longueur mesurée dépend du seuil de 10 % de la source à ≈ 0,13 cm par point
   (+0,79 / −0,50 cm à 5 / 15 %). 18,1831 cm est la valeur de la méthode ; une précision de 0,10 cm sur la longueur de
   main demanderait un repère du poignet sourcé (seuil justifié, ou repère anatomique lu sur une main squelettée).
3. **Le neutre de la CMC du pouce** (§ 10.6) : à P1 sa mesure donne 37,72 / 23,41° au lieu de 37,6 / 23,8° ; non changé.
   Le relire proprement demande de rejouer le recalage (et donc de régénérer les points de peau de FR3DV2-26 passe 2).
4. **L'annulaire à 0,123 cm** de la cuisse à sa butée MCP : positif, mais à 1,2 mm.
5. **Enveloppes FR3DV2-24** : points d'ossature de la main aux anciennes longueurs ; à régénérer après FR3DV2-30.
6. FR3DV2-30 (sections des charnières) et FR3DV2-27 (arche palmaire) : non traités ici, comme demandé ; les
   oppositions annulaire / auriculaire restent en échec attendu après P1 et la correction de l'auriculaire.

### 10.7 Les scènes rejouées, la ligne de base, le build

**Scènes qui montent B5, rejouées avec P1 + auriculaire** (Blender 4.5.9, en parallèle, ~17 min) ; ce qui bouge (côté
gauche ; le droit en miroir), chaque écart porte sa cause « main » dans `avant_apres` :
- `mesures_b5.json` (scene_mains) : § 10.4, § 10.5 ; jeu main–cuisse au repos 4,9545 → 4,9453 ; poignet B4 en flexion,
  main–corps 15,1377 → 14,9758 ; **erreurs : les deux contacts du majeur** (G, D) ;
- `mesures_b2_b4.json` (épaule-poignet) : erreurs [] ; plus grand écart : coude en flexion, main / tête 5,5938 → 5,2939 ;
  B4 flexion / torse 15,1377 → 14,9758 (= scene_mains, contrôle « B5 9 ») ;
- `mesures_a1_a4.json` (colonne-cou) : erreurs [] ; inclinaison latérale du tronc, bras / jambes à la butée 0,8116 →
  0,9153 ; inclinaison disponible bras pendant 12,49 → 12,31° (abduction nécessaire 12,25 → 12,19°, posée 13° inchangée) ;
- `mesures_c1_c3.json` (jambes) : erreurs [] ; abduction de hanche : abduction d'épaule nécessaire 6,31 → 6,69°, posée
  7,0 → 7,5°, dégagement 0,7158 → 0,9104 (paire majeur_bout → majeur_p3 / cuisse) ; cheville / main −0,82 cm ;
- `mesures_c4.json` (orteils) : erreurs [] ; orteils / main −0,81 à −0,83 cm ; cadrage de deux caméras.
`degagements.json` et sa vue régénérés (`python -m fr3d.checks.degagement --ecrire`, 326 entrées).

**Ligne de base de `mesures_b5.json`** : b1ea430 → **72ccf42** (la scène rejouée ; copie `fr3d/ligne_de_base/72ccf42/`,
contrôlée) ; b1ea430 reste une base historique contrôlée, et l'annulaire droit de la PR A est vérifié entre 5c91e7a et
b1ea430, la base où il est entré (`ossature.BASE_ANNULAIRE_5C91E7A`). Les autres scènes restent sur 5c91e7a.

**Build** (`python -u build.py`, avec Blender, sur `0fa262b`, 1 889 s) : **ÉCHEC, 11 erreurs**, toutes expliquées :
- **7 dues au contact du majeur** (§ 10.5, la décision attendue) : tests `test_etape8_prb.TestDegagement.test_table_conforme`
  et `test_main.TestArtefact.test_sans_erreur_ni_coque` ; contrôles « B5 7 » (2 lignes : erreurs de scène G, D),
  « B5 11 » (2 : dégagement −1,0 cm G, D), « étape 8 — 9 » (2 : la table des dégagements porte le contact) — elles
  tomberont avec la décision, sans rien d'autre à changer ;
- **2 tests épinglés sur l'état d'avant, corrigés ensuite** (commit suivant, relancés seuls : OK) :
  `test_pose_repos_pouce` (le nouveau script de contact monte B5 : ajouté à la liste des scènes vérifiées, le pouce y est
  au repos) et `test_planche_repos_bras` (la planche publiée de la passe 9 montre 7,0° d'abduction d'épaule pour la
  main d'alors ; la scène des jambes rejouée pose 7,5° ; la planche est gelée, pas re-rendue : le test la tient pour
  historique) ;
- **1 contrôle des enveloppes, « FR3DV2-24 — 8 » (recoupement)** : un témoin de la table n'est pas recoupé
  (`A1 inclinaison_gauche`, la paire la plus proche est passée de `index_ipd_bec_flexion` à `index_ipd_joue_r` / cuisse) :
  `enveloppes.json` date d'avant P1 (§ 10.6, dette). Sa régénération (`enveloppes_lancer.py`, ~6 550 s la dernière fois)
  n'est **pas** faite ici : elle dépend de la butée MCP du majeur (que les enveloppes lisent) et de FR3DV2-30 ; la faire
  maintenant serait la refaire après la décision.
- Tout le reste du build est vert (géométrie, butées, pince « B5 5 », oppositions « B5 5 bis » en échec attendu, poignet
  « B5 9 », lignes de base de l'étape 8, passe du pied, Blender).

## 12. Passe 3 — trois mesures avant tout reclassement

Décisions de Pepper sur le § 11 (écrites, pas rediscutées) : charnières du majeur **libres** (la pose « MCP à 90°, IPP /
IPD tendues » existe : le couplage 0,9 n'est pas une contrainte mécanique, on ne l'introduit pas) ; **butée MCP gardée à
90°** ; le contact du majeur est un **contact corps contre corps** (cuisse devant le doigt, bras pendant), de la famille
du contact bras–cuisse à 12,49°, **sous la condition mesurée au § 12.1** ; index corrigé au doigt entier (§ 12.2) ; pouce
non corrigé, origine de sa mesure à donner (§ 12.3). **Rien d'autre ne bouge dans cette passe** : aucune butée, aucun
test reclassé, `enveloppes.json` non régénéré, doc des limites non écrite (points 3, 6, 7 de Pepper : après décision).

### 12.1 L'abduction d'épaule qui dégage le majeur à sa butée MCP

`fr3d/blender/abduction_degagement_majeur.py` (Blender 4.5.9, 115 s) → `fr3d/articulations/abduction_degagement_majeur.json`.
Scène et pose **du contact constaté** (§ 10.5, `contact_doigts_cuisse.py`) : ossature entière, côté droit en miroir, la
MCP du doigt seule à sa butée de flexion mesurée (**90,688°**), IPP / IPD à 0°, les autres doigts au repos ; **seule
différence** : l'épaule du côté mesuré en abduction de `a` (le mouvement `("abduction", a)` des scènes colonne-cou et
jambes), coude tendu. Balayage `a = 0 … 20°` au pas de 0,5°, puis dichotomie à 0,001° ; critère « contact nul » :
distance au corps > `PLANCHER_CM` **et** aucun sommet du doigt dans la cuisse (parité de rayons) ; critère « +0,10 cm » :
distance au corps > 0,10 cm. L'abduction seule suffit : aucun décalage du bras n'a été nécessaire.

**Contrôle de reproduction** (`a = 0`) : majeur **dans la cuisse de 0,269 cm** (`majeur_bout / D13_thigh`), index 0,5344,
annulaire 0,1230, auriculaire 1,3215 cm — les chiffres du § 10.5, à 10⁻⁴ cm.

| majeur, MCP à 90,688° (G = D) | abduction d'épaule | distance à la cuisse |
|---|---:|---:|
| contact constaté (bras pendant) | 0° | dans la cuisse, 0,269 cm |
| **contact nul** | **0,346°** (0,345° : encore en contact) | 0,0019 cm |
| **+0,10 cm** | **0,442°** (0,441° : sous 0,10 cm) | 0,0999 cm (à l'angle arrondi au millième) |

Le dégagement croît d'environ **1,02 cm par degré** d'abduction (0,16 cm à 0,5°, 1,69 cm à 2°, 3,73 cm à 4°, 6,28 cm à
6,5°) et ne se reperd pas jusqu'à 20° (à partir de 7°, la paire la plus proche n'est plus la cuisse mais le bec MCP /
l'ergot radial du poignet, 6,30 cm, constant). L'index, l'annulaire (0,123 cm) et l'auriculaire sont libres bras pendant
(abduction nécessaire 0°).

**Verdict : local à la pose** (0,44° ≪ 5°). Le contact du majeur à sa butée MCP est une **limite connue** de la pose
« bras pendant, abduction 0° » : profondeur **0,269 cm**, dernier angle MCP libre bras pendant **86,119°**, abduction
d'épaule qui le lève **0,346°** (contact nul) / **0,442°** (+0,10 cm). Pour comparaison, les abductions déjà posées par
les scènes : 7,5° (jambes, abduction de hanche), 13° (colonne-cou), 20° (planches des mains). Classement écrit ici ; les
tests, les butées et la doc des limites ne sont pas touchés dans cette passe (point 3 de Pepper).

### 12.2 L'index corrigé au doigt entier, et la pince relue

> **Annulé en passe 4 (§ 13.1)** : un écart négatif n'est pas un excès prouvable ; l'index revient aux longueurs de B5
> après P1. Le texte ci-dessous est gardé pour l'historique.

**L'index a bougé : −0,2720 cm** (raccourci), décision de Pepper (point 4 : |Δ| = 0,27 au-delà de 0,10 cm).

- **Longueur totale du doigt sur la peau** (même règle que l'auriculaire, § 10.3) : `S = D_s − |W → MCP| = 17,4344 −
  8,5239 =` **8,9105 cm** ; somme des phalanges de B5 après P1 : 9,1825 cm ; **facteur du doigt entier λ = 8,9105 /
  9,1825 = 0,970380** (`residuels.apres_P1`, `facteur_doigt_entier`, arrondi à 10⁻⁶).
- **Réparti dans les proportions actuelles de B5** (Buchholz) : **p1 4,8185 → 4,6758 (−0,1427), p2 2,6002 → 2,5232
  (−0,0770), p3 1,7638 → 1,7115 (−0,0523) cm**. Métacarpien, MCP, paume : inchangés. Pas de correction phalange par
  phalange.
- Où c'est écrit : `b5_main.Parametres.facteurs_doigts = (("auriculaire", 1.078172), ("index", 0.97038))` ;
  `test_facteur_doigt_entier_mesure` tient la décision (l'index entre parce que Δ < −0,10 cm ; le pouce n'entre pas).
- **Résiduels après correction** (`--residuels apres_index`) : index **G 0,0000** (D +0,1133, pour information : le côté
  droit de la peau est plus long, § 10.1) ; les autres doigts inchangés.
- **Lecture de méthode, pour Pepper** (pas une objection) : au § 2.3, un Δ négatif n'est pas un excès prouvé (la peau
  peut être fléchie). Raccourcir l'index à sa corde de peau suppose l'index de la silhouette tendu ; s'il est fléchi,
  l'index de B5 devient un peu court. Le chiffre est celui de la décision.

**La pince, aux trois longueurs, relue avant le commit** (le solveur du build, `mesure_crisco_marge.mesurer`, sur une
copie des paramètres ; puis relevée après le commit par `python -m fr3d.checks.longueur_main_p1 --etat apres_index`) :

| état | face à face × 0,9 / 1,0 / 1,1 | marge min aux butées de CMC (× 0,9 / 1,0 / 1,1) | CMC flexion | exacte, bouts |
|---|---|---|---|---|
| avant (P1 + auriculaire) | 86,83 / 84,64 / 82,56° | 5,00 / 5,00 / 5,00° (abduction) | 16,66 / 16,12 / 15,52° | oui, 0,05 cm |
| **index × 0,970380** | **83,47 / 81,19 / 79,03°** | **5,00 / 5,00 / 5,00°** (abduction) | 12,51 / 11,63 / 10,72° | oui, 0,05 cm |

**Tenue** : marge ≥ 4,99° aux trois longueurs, face à face < 90°, plus en face de 3,4 à 3,5°. Comme avant, la marge la plus
faible est sur la butée d'**abduction** (le solveur rend la pince la plus en face, qui s'appuie sur la marge de 5°,
FR3DV2-26) ; les marges de flexion grandissent (9,8 / 10,4 / 11,0 → 14,0 / 14,9 / 15,8°). Le commit est fait.

**Scènes rejouées avec l'index corrigé** (Blender 4.5.9, en parallèle : mains, épaule-poignet, colonne-cou, jambes,
orteils, contact, abduction) ; `degagements.json` et sa vue régénérés (`python -m fr3d.checks.degagement --ecrire`, 326
entrées). Ce qui bouge (G = D) :
- `mesures_b5.json` : **index à sa butée MCP, bout → cuisse 0,5344 → 0,7989 cm** (plus court, plus loin) ; flexion couplée,
  minimum de l'index 2,6408 → 2,8400 cm ; extension MCP index / majeur 0,55 → 0,5697 / 0,5689 cm (main) ; IPD index /
  majeur, voisins 0,8989 → 0,9000 cm ; pince : § ci-dessus ; **majeur (contact 0,269 cm), annulaire 0,1230, auriculaire
  1,3215, pouce 3,7607 : inchangés** ; erreurs de scène : les deux mêmes lignes du contact du majeur, rien d'autre ;
- `mesures_a1_a4.json` (colonne-cou) : inclinaison latérale, bras / jambes à la butée 0,9153 → 0,8446 cm ; abduction
  nécessaire 12,19 → 12,25° (inclinaison disponible bras pendant 12,31°, abduction posée 13° : inchangées) ;
- `mesures_c1_c3.json`, `mesures_c4.json` : cadrage de caméras seulement ; `mesures_b2_b4.json` : inchangé ;
- `contact_doigts_cuisse.json`, `abduction_degagement_majeur.json` : l'index seul ; **le majeur y est identique au
  millième** (contact nul 0,346°, +0,10 cm 0,442°).

### 12.3 Le pouce : l'origine de la mesure à −2,95 cm (rien ne bouge sur le pouce)

`fr3d/blender/pouce_origine_cmc.py` (Blender 4.5.9, 3 s) → `fr3d/articulations/pouce_origine_cmc.json`. Côté gauche (le
côté retenu ; la CMC n'est portée dans la silhouette que du côté gauche, les recalages étant faits sur `doigts.L`).

**L'origine du −2,95 cm : le centre du poignet, pas la CMC.** Le chiffre est le Δ du § 9.4 / § 10.2 :
`Δ(pouce) = D_s − P_B5` avec
- `D_s = max |v − W_c|` sur les sommets de la branche du pouce : la corde de peau **depuis `W_c`, le centre du poignet de
  la peau** (§ 9.2), **12,6797 cm** ;
- `P_B5 = |W → CMC| + mc + p1 + p2` : la portée de B5 **depuis W, le centre du poignet de B4**, = 4,6314 + 4,5640 + 3,5639
  + 2,8729 = **15,6322 cm** (après P1) ;
- Δ = 12,6797 − 15,6322 = **−2,9525 cm**. Les deux termes partent du poignet ; la jambe poignet → CMC est **dans** la
  portée de B5 (4,6314 cm, une borne qui la suppose alignée avec le pouce).

**La même mesure depuis la base de la CMC.** La silhouette n'a pas de squelette : sa CMC ne se lit pas sur la peau. Le
seul centre de CMC que le dépôt porte dans le repère de la silhouette est celui du neutre de la CMC
(`fr3d.checks.neutre_cmc`) : la CMC de B5 (`Parametres.cmc`, en cm absolus, inchangée par P1) posée par le repère rigide
du poignet du recalage (Kabsch sur W + 4 MCP ; `recalage_main_b5.json` et `recalage_main_b5_arc_27_18.json` ont le même
rigide, donc le même point) : `C_s` = (33,8928 ; −16,1114 ; 81,8839), à 4,6955 cm de `W_c` et à 0,56 cm de l'axe proximal
du pouce de la peau. Corde `max |v − C_s|` sur la même branche, contre la portée de B5 **depuis la CMC**, `mc + p1 + p2`.

| origine | corde de peau | portée de B5 | **Δ** |
|---|---:|---:|---:|
| **centre du poignet** `W_c` / W (le calcul du −2,95) | 12,6797 | 15,6322 | **−2,9525** |
| **base de la CMC** `C_s` / C | 8,2302 | 11,0008 | **−2,7706** |
| base de la CMC, `C_s` translatée de `W_c − W_s` (le recalage pose W sur le poignet de la source, à 0,58 cm de `W_c`) | 8,1683 | 11,0008 | −2,8325 |

Depuis la CMC, l'écart reste de **−2,77 cm** (−2,83 selon le poignet qui ancre le recalage) : l'origine n'en explique que
**0,18 cm** (la jambe W → CMC supposée alignée dans la borne). Le reste est la **pose de la peau** : le pouce de la
silhouette est fléchi et en abduction, sa corde est celle d'une chaîne pliée.

**La contradiction avec la passe précédente : il n'y en a pas sur le verdict ; il y a un changement de point de départ et
de référence sur le chiffre, et une lecture du signe.**
- **Le signe.** Δ = corde de peau − portée de B5. **Négatif** = la peau est plus courte que la portée maximale de B5 :
  **aucun déficit** (§ 2.3) — et pas non plus un excès prouvé (la peau peut être pliée). Un déficit serait un Δ
  **positif**. La passe 1 disait −2,55 « aucun déficit prouvé » (§ 6.3) ; la passe 2 disait −2,95 « non (aucun déficit
  prouvable) » (§ 10.2, dernière colonne) : **même verdict**. Le −2,95 du rapport précédent était listé à côté de
  dégagements (majeur 0,269 dans la cuisse, annulaire 0,12) dont le signe veut dire autre chose : ce ne sont pas des
  grandeurs de même nature.
- **Le chiffre**, de −2,55 à −2,95, a bougé par deux changements, **ni de seuil ni de définition de Δ** :
  1. **point de départ** (et bout) : poignet de la source `W_s` (niveau de tranche) → centre du poignet mesuré `W_c`
     (§ 9.2, à 0,58 cm), bout géodésique → sommet le plus loin : corde 12,5125 → 12,6797, Δ −2,5451 → **−2,3779** ;
  2. **référence** : la portée de B5 a grandi avec P1 (× 1,055114) : 15,0576 → 15,6322, Δ −2,3779 → **−2,9525**.
- Depuis la CMC, à P1 : **−2,7706**. Dans les trois lectures, aucun déficit du pouce n'est prouvable. **Aucune correction
  du pouce n'est proposée.**

## 13. Passe 4 — décisions de Pepper sur la passe 3

Décisions (écrites, pas rediscutées) : **le contact du majeur est validé** comme limite locale de la pose « bras
pendant » (butée MCP gardée à 90°, tests reclassés en contact attendu et documenté, § 13.3) ; **la correction de
l'index est annulée** (§ 13.1) ; **rien ne bouge sur le pouce** ; **la ligne de base revient à `72ccf42`** si plus rien
ne la sépare de la scène (§ 13.2) ; les limites vont dans **une seule section**, § 14. Un commit par point.

### 13.1 L'index annulé : retour aux longueurs de B5 après P1

**Pourquoi** : la règle corrige un doigt **trop court**, parce qu'un déficit (Δ positif) est prouvable. Un écart
**négatif** ne l'est pas : un doigt légèrement fléchi sur la silhouette mesure forcément plus court que l'os réel, et
peut fabriquer un excès qui n'existe pas. On ne raccourcit pas un doigt sur cette base (§ 2.3). Le −0,27 cm de l'index
va dans la doc des limites comme **écart non prouvé** (§ 14.5).

**Ce qui revient** (code et artefacts de `d6b9e3f` rendus à leur état de `b44b1b4`, le commit d'avant la correction) :
`b5_main.Parametres.facteurs_doigts = (("auriculaire", 1.078172),)` ; `test_facteur_doigt_entier_mesure` tient à nouveau
« ni l'index ni le pouce » ; les artefacts des scènes qui montent B5 (`mesures_b5.json`, `mesures_a1_a4.json`,
`mesures_c1_c3.json`, `mesures_c4.json`, `contact_doigts_cuisse.json`, `abduction_degagement_majeur.json`,
`degagements.json` et sa vue) et `longueur_main_p1.json` (l'état `apres_index` et les résiduels `apres_index` retirés).
Le § 12.2 reste dans le texte, marqué annulé.

**Relu par la mesure, pas recopié** :
- **longueurs de l'index**, lues sur les pièces montées (`longueurs_phalanges.longueurs("L", None, PARAMS)`) : **p1 4,8185,
  p2 2,6002, p3 1,7638 cm** — les longueurs de B5 après P1 ;
- **la pince aux trois longueurs**, le solveur du build (`mesure_crisco_marge.mesurer`, par `longueur_main_p1.pince`) ;
  état écrit `etats.apres_annulation_index` de `longueur_main_p1.json`
  (`python -m fr3d.checks.longueur_main_p1 --etat apres_annulation_index --scene fr3d/articulations/mesures_b5.json`,
  72 s ; scène à jour, pas de `scene_perimee`) :

| état | face à face × 0,9 / 1,0 / 1,1 | marge min aux butées de CMC | CMC flexion | exacte, bouts |
|---|---|---|---|---|
| index × 0,970380 (passe 3, annulé) | 83,47 / 81,19 / 79,03° | 5,00 / 5,00 / 5,00° | 12,51 / 11,63 / 10,72° | oui, 0,05 cm |
| **après annulation** | **86,83 / 84,64 / 82,56°** | **5,00 / 5,00 / 5,00°** (abduction) | 16,66 / 16,12 / 15,52° | oui, 0,05 cm (résidu ≤ 2·10⁻⁶) |

**Tenue** : face à face < 90°, marge ≥ 4,99° aux trois longueurs. Ce sont les chiffres « après P1 + auriculaire » du
§ 10.4, retrouvés au centième. Relevé de la scène dans le même état : index à sa butée MCP 0,5344 cm de la cuisse,
annulaire 0,1230, auriculaire 1,3215, pouce 3,7607 ; majeur en contact (les deux lignes de scène, rien d'autre).

### 13.2 La ligne de base de `mesures_b5.json` revient à `72ccf42`

Le commit `25921f0` (bascule 72ccf42 → d6b9e3f) est défait : `ossature.LIGNES_DE_BASE` remet `mesures_b5.json` sur
**`72ccf42`**, `BASES_HISTORIQUES` redevient `(b1ea430,)`, la copie `fr3d/ligne_de_base/d6b9e3f/` est retirée,
`test_base_b5_72ccf42` revient (et `test_rouge_b5_contre_72ccf42`, propre à la bascule, s'en va). La bascule n'avait
qu'une cause, l'index ; l'index annulé, **les 147 écarts disparaissent**, et rien d'autre ne sépare la scène de la base.

**Vérifié par la mesure, pas par le seul retour des fichiers** — les scènes qui montent B5 **rejouées** sur le code du
§ 13.1 (Blender 4.5.9, en parallèle, hors dépôt dans `out/annul/`), comparées clé par clé (durées et chemins de sortie
exclus) aux artefacts versionnés :

| scène | valeurs comparées | différences |
|---|---:|---:|
| mains (`mesures_b5.json`) | 2 725 | **0** |
| épaule-poignet (`mesures_b2_b4.json`) | 11 289 | **0** |
| colonne-cou (`mesures_a1_a4.json`) | 4 478 | **0** |
| jambes (`mesures_c1_c3.json`) | 2 478 | **0** |
| orteils (`mesures_c4.json`) | 1 137 | **0** |
| contact (`contact_doigts_cuisse.json`) | 150 | 0 (hors l'étiquette `etat`, le script lancé sans `--etat`) |
| abduction (`abduction_degagement_majeur.json`) | 1 449 | **0** |

Et la scène des mains rejouée contre la copie `fr3d/ligne_de_base/72ccf42/` (`ossature.ecarts_ligne_de_base`, ajouts et
cadrage du code) : **0 écart non déclaré, 0 déclaré, 0 de cadrage** ; le fichier versionné est identique octet pour octet
à la copie. **Aucun écart restant** : ni attendu (P1, auriculaire — ils sont déjà dans `72ccf42`), ni à expliquer. La
ligne de base revient sans rien déplacer.

### 13.3 Le contact du majeur reclassé : contact attendu et documenté

Décision de Pepper : le contact du majeur à sa butée MCP est une **limite locale de la pose « bras pendant »**
(0,346° d'abduction d'épaule le supprime, 0,442° donne +0,10 cm, très loin du seuil de 5°) ; **la butée MCP reste à
90°**. Les **2 tests** qui le portaient en rouge sont **reclassés** — ils ne l'ignorent pas, ils le **déclarent** :
- `fr3d.checks.main.CONTACTS_ATTENDUS` écrit le contact : pose (MCP du majeur seule à 90,688°, IPP / IPD à 0°, bras
  pendant), paire `FR2_sq_main_majeur_bout / D13_thigh`, **profondeur 0,269 cm**, **dernier angle libre 86,119°**,
  **abduction de dégagement 0,346° / 0,442°** ;
- `separer_contacts_attendus` ne retire que les **lignes exactes** de ce contact, G et D (scène « B5 7 », dégagement
  « B5 11 », table « étape 8 — 9 ») ; toute autre ligne reste une erreur ;
- `controle_contacts_attendus` **tient chaque chiffre par la mesure** (`mesures_b5.json`, `contact_doigts_cuisse.json`,
  `abduction_degagement_majeur.json`, joués aux longueurs du code) : si le contact s'approfondit, change de paire ou de
  butée, ou disparaît, le build et les tests redeviennent rouges.

Tests : `test_main.TestArtefact.test_sans_erreur_ni_coque` et `test_etape8_prb.TestDegagement.test_table_conforme`
(contact attendu présent exactement, rien d'autre) ; rouges ajoutés : `test_rouge_contact_non_declare` (les deux
fichiers : un contact de l'annulaire reste une erreur) et `test_rouge_contact_attendu_qui_bouge` (profondeur changée,
contact disparu). Build : « B5 7 », « B5 11 » et « étape 8 — 9 » affichent le contact comme ligne d'information
« contact attendu et documenté » au lieu d'une erreur. **L'annulaire (0,123 cm) n'est pas déclaré** : positif, il n'est
pas un contact ; il va dans la même section des limites (§ 14.4), sans test rouge. Aucune butée déplacée.

## 14. Limites connues de B5 après FR3DV2-29

Une section, un seul endroit. Chaque limite : **ce qu'elle est**, **son chiffre**, **pourquoi elle n'est pas corrigée**,
**quand on la reprendra** (si c'est connu). Aucune n'est un test rouge ; celles qu'un contrôle verrait sont tenues par
la mesure (si le chiffre bouge, le contrôle redevient rouge).

### 14.1 Le repère du poignet : sensibilité au seuil de la source

- **Ce que c'est** : la longueur de la main (18,1831 cm, § 9.2 / § 10.1) se compte depuis `W_c`, le centre de la section
  du poignet de la peau, placé par la règle de la source (« là où la main commence à s'élargir », périmètre à 10 % du
  minimum). Sur cette peau, le pli du poignet n'a pas de signature nette (16,5 cm de périmètre à `s_W` pour 15,0 au
  minimum, sur 2,6 cm).
- **Chiffre** : **+0,79 cm** au seuil de 5 % (+0,7863 G), **−0,50 cm** au seuil de 15 % (−0,4988 G) ; ≈ 0,13 cm par
  point de seuil. La précision du repère est de l'ordre de ± 0,5 cm, pas de 0,10 cm.
- **Pourquoi ce n'est pas corrigé** : **la définition commitée est conservée** (seuil 10 %, celui de la source). On ne
  règle pas un seuil pour arranger un chiffre : changer de repère demande un repère sourcé (un seuil justifié, ou le
  centre articulaire lu sur une main squelettée), pas un réglage.
- **Quand** : pas de ticket ; à reprendre si une main squelettée ou un repère du poignet sourcé entre dans le dépôt.

### 14.2 Le neutre de la CMC du pouce, relu à P1

- **Ce que c'est** : le neutre de la CMC (`pouce_neutre_radial_deg` / `_palmaire_deg` = 37,6 / 23,8°, FR3DV2-26
  § 10.8) est une mesure qui lit la longueur du métacarpien de B5 (`fr3d.checks.neutre_cmc`) ; il a été pris aux
  longueurs d'avant P1.
- **Chiffre** : relu à P1 (18,1831 cm) : **37,72 / 23,41°** (37,7228 / 23,4086°), au lieu de 37,6 / 23,8°. **La pince
  tient avec le neutre relu**, relue en passe 4 par le solveur du build (`mesure_crisco_marge.mesurer` sur une copie des
  paramètres, index annulé) : au neutre relu 37,7228 / 23,4086°, **87,94 / 85,82 / 83,82°** face à face, marge
  **5,00°** aux trois longueurs, exacte ; arrondi à 37,7 / 23,4° : 87,96 / 85,84 / 83,84° (le chiffre du § 10.6).
  Face à face < 90° : elle tient, de 2,06° au plus juste (× 0,9).
- **Pourquoi ce n'est pas corrigé** : le relire proprement demande de rejouer le recalage de FR3DV2-26 (les points de peau
  de sa passe 2 ne sont plus sur disque) ; la valeur relue l'est avec le repère rigide d'un recalage calculé aux
  anciennes longueurs. Changer le neutre déplacerait le pouce, dont la pince est décidée sous FR3DV2-26.
  `test_neutre_mesure` compare à la mesure faite avec la géométrie de son recalage (longueur 17,2333).
- **Quand** : pas de ticket ; au prochain rejeu du recalage de la main sur la peau.

### 14.3 L'asymétrie miroir de Dummy 13

- **Ce que c'est** : le côté droit est le miroir du gauche, mais l'ossature de Dummy 13 n'est pas exactement symétrique ;
  un chiffre peut donc bouger « au miroir ». Après P1 et l'auriculaire, le segment main / cuisse de C1 D en rotation
  interne (butée et dégagement) bouge aux deux pas : 3,3893 → 6,1743 (main) → 6,2322 (miroir).
- **Chiffre** : part miroir **0,0579 cm**, classée « indéterminée, bornée à 6e-2 cm » (§ 10.7 ; `fr3d.checks.degagement`,
  `test_etape8_prc.BorneIndeterminee`).
- **Pourquoi ce n'est pas corrigé** : c'est une propriété du modèle de référence (Dummy 13), pas de B5 ; le build la
  borne par la mesure au lieu de l'attribuer au hasard.
- **Quand** : pas de ticket ; tenue par le contrôle de la borne.

### 14.4 Contacts aux butées des doigts, bras pendant : le majeur (contact attendu), l'annulaire (proche)

**Le majeur — contact attendu et documenté** (décision de Pepper, passe 4) :
- **Ce que c'est** : la pose de la table des butées (FR3DV2-24), **MCP du majeur seule à sa butée de flexion
  (90,688°)**, IPP / IPD à 0°, les autres doigts au repos, **bras pendant au repos (abduction d'épaule 0°)**, ossature
  entière, côté droit en miroir ; le bout du majeur (`FR2_sq_main_majeur_bout`) entre dans la cuisse de Dummy 13
  (`D13_thigh`). Les charnières du majeur sont libres (§ 12) : la pose existe.
- **Chiffres** (G = D) : **profondeur 0,269 cm** ; **dernier angle MCP libre 86,119°** (0,0011 cm) ; **abduction d'épaule
  de dégagement 0,346°** (contact nul) / **0,442°** (+0,10 cm), le dégagement croissant d'environ 1,02 cm par degré (§ 12.1).
- **Pourquoi ce n'est pas corrigé** : c'est une **limite locale de la pose « bras pendant »**, pas de la main : 0,346°
  d'abduction le supprime, très loin du seuil de 5° (les scènes posent déjà 7,5°, 13° et 20° d'abduction). Descendre la
  butée MCP à ≤ 86,1° la mettrait sous la cible AMA de 90° : **la butée MCP reste à 90°** (90,688° mesurée).
- **Où c'est tenu** : `fr3d.checks.main.CONTACTS_ATTENDUS` — les lignes exactes du contact (scène « B5 7 », dégagement
  « B5 11 », table « étape 8 — 9 ») ne sont plus des erreurs, et `controle_contacts_attendus` recontrôle chaque chiffre
  ci-dessus dans `mesures_b5.json`, `contact_doigts_cuisse.json` et `abduction_degagement_majeur.json` : si le contact
  s'approfondit, change de paire, de butée, ou disparaît, le build redevient rouge. Tests :
  `test_main.TestArtefact.test_sans_erreur_ni_coque`, `test_etape8_prb.TestDegagement.test_table_conforme` (et leurs
  rouges `test_rouge_contact_*`).
- **Quand** : FR3DV2-30 (sections des charnières : la main bouge encore) ; à relire avec la cuisse définitive (la membrure
  `D13_thigh` est provisoire).

**L'annulaire — proche, sans contact, sans test rouge** :
- **Ce que c'est** : même pose (MCP de l'annulaire seule à 90,688°, bras pendant) ; le bout de l'annulaire reste hors de
  la cuisse.
- **Chiffre** : **0,123 cm** (0,1230, `annulaire_bout / D13_thigh`, G = D), 1,2 mm.
- **Pourquoi ce n'est pas corrigé** : positif, donc pas un contact ; même famille et même cause que le majeur (cuisse
  devant le doigt, bras pendant), dégagé par la même abduction. Pas de test rouge : la table des dégagements le porte
  comme une entrée ordinaire ; s'il devenait un contact, il serait une erreur (non déclaré,
  `test_rouge_contact_non_declare`).
- **Quand** : FR3DV2-30, avec le majeur.

### 14.5 Écarts négatifs non prouvés : l'index et le pouce

Règle (§ 2.3, rappelée par Pepper en passe 4) : on corrige un doigt **trop court**, parce qu'un **déficit** (Δ positif :
la peau plus longue que la portée de B5) est prouvable. **Un écart négatif ne l'est pas** : un doigt fléchi sur la
silhouette mesure forcément plus court que l'os réel, et peut donc fabriquer un excès qui n'existe pas. **On ne
raccourcit pas un doigt sur cette base.**

- **L'index** : **Δ = −0,27 cm** (−0,2720, G, après P1 ; `longueur_main_p1.json`, `residuels.apres_P1`).
  - **Ce que c'est** : la corde de peau de l'index, du centre du poignet `W_c` au sommet le plus loin de sa branche, est
    plus courte de 0,27 cm que la portée de B5.
  - **Hypothèse** : **l'index de la silhouette est légèrement fléchi** ; sa corde est celle d'une chaîne pliée, plus courte
    que l'os tendu.
  - **Pourquoi ce n'est pas corrigé** : écart non prouvé. Une correction (× 0,970380) a été faite puis **annulée** en
    passe 4 (§ 12.2, § 13.1) : l'index garde les longueurs de B5 après P1, **4,8185 / 2,6002 / 1,7638 cm**.
  - **Quand** : pas de ticket ; seulement si une peau à index tendu (ou un squelette de main) entre dans le dépôt.
- **Le pouce** : **Δ = −2,95 cm depuis le centre du poignet, −2,77 cm depuis la base de la CMC** (§ 12.3).
  - **Les deux origines de mesure** : (1) **centre du poignet** — corde de peau depuis `W_c` (12,6797) contre la portée
    de B5 depuis W, `|W → CMC| + mc + p1 + p2` (15,6322) : **−2,9525 cm** ; (2) **base de la CMC** — corde depuis `C_s`,
    la CMC de B5 posée par le rigide du recalage (le point du neutre de la CMC) (8,2302), contre `mc + p1 + p2`
    (11,0008) : **−2,7706 cm** (−2,8325 avec `C_s` recalée sur `W_c`). L'origine n'explique que 0,18 cm.
  - **Hypothèse** : la pose de la peau — le pouce de la silhouette est fléchi et en abduction.
  - **Pourquoi ce n'est pas corrigé** : **même règle que l'index**, les deux chiffres sont négatifs : écart non prouvé.
    Rien ne bouge sur le pouce.
  - **Quand** : pas de ticket ; comme l'index.

### 14.6 Ce qui n'est pas dans cette section

Les **sections des charnières** (§ 8, 3) : **FR3DV2-30**. L'**arche palmaire** et les oppositions annulaire /
auriculaire (en échec attendu) : **FR3DV2-27**. Les points de peau hors du corps (§ 9.7) : non rejoués.

### 13.4 `enveloppes.json` régénéré, une fois, en dernier

Quand plus rien ne bougeait (points 1 à 4 commités, build complet sur `ab7dfc2` : 622 tests OK, une seule erreur,
« FR3DV2-24 — 8 », la dette du § 10.6 — `enveloppes.json` d'avant P1). Une seule régénération, cache neuf :
`python fr3d/blender/enveloppes_lancer.py --refs … --bundle … --mesures fr3d/articulations/enveloppes.json --cache
<neuf> --processus 14` (Blender 4.5.9, **5 063 s** : prep 191 s ; niveaux 1 332 s, 525 tâches ; niveau 3 985 s, 421
tâches ; essai de la règle d'arrêt 2 444 s, 1 030 tâches ; assemblage), puis `python -m fr3d.checks.enveloppes --vue`.

Ce qui change : **erreurs []** ; plan identique (42 paires retenues, niveau 3 pour 30 ; 55 paires) ; **cuisse.L 780,88 →
682,12 cm³** (non convergé, comme avant : la main de P1, plus longue, descend plus près de la cuisse), thorax 4 532,88
→ 4 528,75 cm³, main.L 0,00 → 0,12 cm³ (reporté, comme avant) ; les autres segments inchangés ; vérification exacte
262 → 264 mesures, distance min 0,3804 cm (inchangée) ; recoupement 231 unités, 0 contradiction, cas 0 : 122, cas 2 :
109 (inchangés). Le contrôle « FR3DV2-24 — 8 » passe. **Build complet (`python build.py --sans-blender`) : SUCCÈS,
0 erreur, 622 tests OK** (1 971 s).
