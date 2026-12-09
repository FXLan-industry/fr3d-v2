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

## 6. Chiffres

*(commit séparé, après celui de cette méthode)*
