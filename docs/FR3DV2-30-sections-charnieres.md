# FR3DV2-30 — sections des charnières des doigts : peau locale, rayon de section, marge

Branche `fr3dv2-30-sections-charnieres`, partie de `origin/main = 3f93800` (merge de la PR #30). **SHA de référence de
la passe : `3f93800`** (`longueur_main` = 18,1831 cm, auriculaire × 1,078172). Passe de **méthode et de mesure** :
**aucun rayon, aucune section, aucune butée, aucune longueur n'est modifié** ; `enveloppes.json` et les lignes de base
ne sont pas régénérés ; l'arche palmaire (FR3DV2-27) n'est pas traitée. Le tableau est soumis à Pepper.

**Révision 2 (§§ 6 à 11, décisions de Pepper du 10 décembre)** : définitions MCP et commissure, puis **le congé des
joues — seule modification de B5** (`Parametres.conges_joues`, § 8) ; marge liée au maillage (§ 9) ; seuil d'orientation
du pouce retiré (§ 10). Rayons dans l'axe, butées, longueurs, amplitudes inchangés ; `enveloppes.json` **non** régénéré
(à faire à part, à la fin). **L'anomalie en tête de la révision 2 est au § 11.**

**Ordre d'écriture.** Les §§ 1 à 3 (méthode et marge) sont écrits et committés **seuls, avant tout chiffre de
section** ; le code et les chiffres (§ 4 et suivants) viennent dans des commits séparés.

**Pourquoi cette passe.** FR3DV2-29 (§ 6.4) : après le placement, 53 % des points et 78 % de la profondeur hors du corps
sont de la **section** ; les joues des charnières (0,63 cm) ne tiennent pas, même centrées, sur 50 à 100 % de chaque
doigt. Mais (a) ce chiffre comparait **un** rayon (0,63) au **rayon inscrit** de la peau (le plus petit des 16 rayons) :
il mélange deux directions différentes (la joue est haute dans le plan de flexion, la peau est étroite ailleurs) ; et
(b) il a été mesuré **avant P1** : les charnières ont bougé par rapport à la peau. Tout est donc remesuré ici, charnière
par charnière, direction par direction.

## 1. La peau locale d'une charnière

### 1.1 Les charnières

Les **14 charnières des doigts et du pouce**, par côté : MCP, IPP, IPD de l'index, du majeur, de l'annulaire et de
l'auriculaire ; MCP et IP du pouce. La CMC du pouce n'est pas une charnière de ce dessin (manchon sur un axe, cardan en
dette, FR3DV2-26 § 10.6) : elle n'est pas dans le tableau, et c'est dit.

### 1.2 La charnière, lue sur les pièces montées

- **Pièces** : `B5.pieces(côté)` portées par `B5.transformations_repos(côté)` (la pose de repos, source unique) ; pièces
  de la charnière = celles du préfixe `<doigt>_<articulation>_` : `axe`, `joue_c`, `joue_r`, `pont`, `tenon`,
  `bec_flexion`, `bec_extension`. Les fûts des phalanges ne sont **pas** la charnière (rayons 0,22–0,28 cm, plus petits
  que le pont qu'ils rejoignent).
- **Repère de la charnière** (lu sur les pièces montées, pas sur les paramètres) : `J` = centroïde des sommets de
  `*_axe` (le milieu de l'axe, FR3DV2-29 § 1) ; `k` = direction de l'axe (premier vecteur propre des sommets de
  `*_axe`) ; `a` = direction du doigt (`u` de B5 pour les doigts longs, `t` du pouce, portés par la transformation de
  repos) ; `e_w = k × a` = le côté de la flexion (palmaire). Coordonnées dans la section : `(x_k, x_w)`, abscisse le
  long du doigt `ξ = (X − J)·a`.
- **Section de la charnière au plan ξ** : section plane **exacte** de chaque triangle des pièces de la charnière par
  le plan normal à `a` à l'abscisse `ξ` (segment entre les deux points où le plan coupe ses arêtes).
- **Rayon de section dans la direction θ**, `h(ξ, θ)` : le long de la demi-droite partant de l'axe du doigt
  (`J + ξ a`) dans la direction `cos θ · k + sin θ · e_w`, la **plus lointaine** intersection avec les segments de la
  section. C'est le bord extérieur de la charnière dans cette direction, celui qui doit passer sous la peau.
  Pourquoi pas un rayon unique : la section d'une charnière n'est pas un disque. Au plan de l'axe, c'est un
  rectangle de joues (± 0,55 cm le long de `k`, ± 0,63 cm le long de `e_w`) dont le coin est à **≈ 0,84 cm** de l'axe ;
  un rayon unique (0,63) le sous-estime dans les diagonales, un rayon circonscrit (0,84) le surestime dans les axes.

### 1.3 La tranche

**Tranche d'une charnière = son étendue axiale propre, lue sur ses sommets** : `ξ ∈ [ξ_min ; ξ_max]`, du bord
proximal du pont au bord distal des joues (attendu ≈ −0,91 → +0,63 cm, soit ≈ 1,54 cm). Elle est **échantillonnée par
des plans au pas de 0,05 cm** (≈ 31 plans), chacun comparé à la peau **au même plan** (§ 1.5).

Pourquoi cette largeur :
- **pas plus fine** : une tranche plus étroite que la charnière laisse dehors une partie de la charnière (le pont, ou
  la joue loin de l'axe) — c'est la charnière entière qui doit tenir ;
- **pas plus large** : au-delà, on lit le fût de la phalange (jugé ailleurs, et plus fin) ; et **deux tranches ne se
  chevauchent jamais** : la plus courte phalange entre deux charnières (p2 de l'auriculaire, ≈ 2,3 cm) est plus longue
  que la tranche (1,54 cm) — vérifié dans le code, sinon arrêt ;
- **le bruit** : la peau n'est pas moyennée sur la tranche (chaque plan est une section exacte du maillage) ; son bruit
  de station à station est connu, **≈ ± 0,04 cm** (FR3DV2-29 § 2.2) : un excès inférieur à 0,04 cm est publié comme
  « dans le bruit », pas comme un défaut.

### 1.4 Où tombe la charnière sur la peau : la station

La peau n'a pas de centres articulaires (FR3DV2-29 § 2.2, § 6.1-7). La charnière est placée sur le doigt de peau **par
la distance au bout du doigt, le long de la ligne médiane** :
- côté B5 : `σ_J` = distance de `J` au bout du doigt le long de `a` (IPD : p3 ; IPP : p2 + p3 ; MCP : p1 + p2 + p3 ;
  pouce IP : p2 ; pouce MCP : p1 + p2), lues sur les pièces montées (centre de la sphère `*_bout` + son rayon, comme
  FR3DV2-29 § 1) ; un plan `ξ` de la tranche est à `σ = σ_J − ξ` du bout ;
- côté peau : la **branche du doigt** (`recalage_main.lignes_mediane`, FR3DV2-26 § 8.2, inchangée, partie de `W_c` et
  de l'axe de l'avant-bras de FR3DV2-29 § 9.2) ; ligne médiane = ses centroïdes de bandes, **prolongée jusqu'à son bout
  géodésique** ; la station `σ` est le point de cette polyligne à la distance curviligne `σ` du bout.

Pourquoi **depuis le bout** : (1) la longueur des doigts de B5 a été calée sur la peau (P1 : majeur ; auriculaire au
doigt entier ; FR3DV2-29 § 10) — le bout est le repère commun ; (2) la distance curviligne ne dépend pas de la flexion
de la silhouette (une corde, si) ; (3) le poignet `W_c` n'est sûr qu'à ± 0,5 cm (§ 14.1 de FR3DV2-29) et la MCP est sous
la paume : compter depuis le poignet ferait porter cette incertitude à chaque charnière. **Sensibilité publiée** : tout
le calcul est refait avec la station décalée de **± 0,3 cm** (l'écart de longueur non corrigé de l'index, −0,27 cm,
arrondi) ; une charnière dont le verdict (tient / ne tient pas) change dans ces ± 0,3 cm est signalée.

### 1.5 Les sommets de la peau locale, et la peau disponible

À la station `σ` d'un plan :
- **axe local du doigt de peau** `a_s` : droite des moindres carrés (SVD) des centroïdes de la branche à moins de
  0,75 cm (curvilignes) de la station ;
- **plan** : normal à `a_s`, passant par le point de la station ;
- **sommets de la peau locale** : les triangles du maillage dont **les trois sommets** appartiennent à la branche du
  doigt (sommets propres de la branche, après sa séparation) et qui traversent le plan ; chacun donne un segment exact
  (section plane, comme § 1.2). Les triangles de la paume, de la commissure, ou d'un autre doigt ne sont **pas** de la
  peau locale ;
- **centre** `c` : centroïde d'aire du polygone de ces segments (points rangés par angle autour de la station). C'est
  « la charnière centrée » de FR3DV2-29 § 4 : elle est posée sur l'axe de son doigt de peau. Ce centre n'est **pas**
  optimisé (le déplacer pour gagner de la place serait du placement, pas de la section) ;
- **orientation** : la direction latérale de la peau `e_ℓ` est mise sur l'axe `k` de la charnière, et `e_ws = e_ℓ × a_s`
  sur `e_w` (même convention que § 1.2 : côté de la flexion). Doigts longs : `e_ℓ` = la direction radio-cubitale de la
  main de peau, de la base de la branche de l'index à celle de l'auriculaire (premiers centroïdes), projetée dans le
  plan — c'est `v` de B5. Pouce : `e_ℓ` = l'axe principal majeur de sa section (la largeur de l'ongle, parallèle à l'axe
  de flexion), signé pour que `e_ws` pointe vers l'index (le pouce fléchit vers les doigts). **Contrôle** : l'angle
  entre ces deux définitions est publié pour chaque charnière ; et l'excès est aussi publié **pour toutes les
  orientations** de la charnière autour de son axe (pas de 5°, minimum et maximum) : si l'orientation change le
  verdict, c'est dit ;
- **peau disponible dans la direction θ**, `s(ξ, θ)` : distance de `c` à la **première** intersection de la
  demi-droite `c + r (cos θ · e_ℓ + sin θ · e_ws)` avec les segments de la peau locale, `r ≤ 1,5 cm`. Directions :
  **72, au pas de 5°**.

**Pourquoi cet estimateur** : la question est « la charnière centrée passe-t-elle sous la peau ? ». Elle se pose
direction par direction : le bord de la charnière dans la direction θ (`h`) contre la peau dans la même direction
(`s`), au même plan. Le **rayon inscrit** (plus petite distance à la peau, FR3DV2-29) compare le plus étroit de la peau
au plus haut de la charnière, qui ne sont pas dans la même direction : il fabrique de l'excès. La **distance minimale à
l'axe** des sommets a le même défaut, et dépend en plus de la densité des sommets. Le rayon inscrit (`min_θ s`) et le
rayon maximal de la charnière (`max_θ h`) sont publiés à côté, pour lecture.

### 1.6 Les sommets manquants : une charnière sans peau exploitable se dit

Un plan de la tranche est **sans peau exploitable** si :
- **avant la commissure** : sa station est plus loin du bout que le premier centroïde de la branche (`σ` au-delà de la
  longueur de la ligne médiane) : c'est la paume de la silhouette, il n'y a pas de section de doigt ;
- **peau incomplète** : au moins une des 72 directions ne rencontre aucun segment de la peau locale à moins de 1,5 cm
  (commissure, triangle de paume ou d'un doigt voisin dans le plan, trou de la branche).

Une **charnière** est **mesurée** si **tous** ses plans sont exploitables. Sinon elle est **sans peau exploitable** :
elle va **en tête du rapport** avec la cause et la part de ses plans exploitables, et **aucun excès n'est estimé** pour
elle (pas d'extrapolation depuis les plans voisins). On s'attend à ce que les **MCP des doigts longs** tombent sous la
paume (FR3DV2-29 § 2.2 : la branche d'un doigt ne commence qu'à la commissure) : ce sera vérifié, pas supposé.

## 2. La mesure

Pour chaque charnière mesurée, chaque plan `ξ` de sa tranche, chaque direction θ :
`e(ξ, θ) = h(ξ, θ) + m − s(ξ, θ)` (m : la marge, § 3).
- **Excès de la charnière** `E = max_{ξ, θ} e(ξ, θ)`, atteint en `(ξ*, θ*)`. **Rayon de section** publié = `h(ξ*, θ*)`,
  **peau disponible** = `s(ξ*, θ*)` : donc **`E = rayon + marge − peau` exactement**, sur la même ligne du tableau. Si
  `E ≤ 0` la charnière **tient** (excès « — ») et la ligne montre son point le plus juste (la plus petite réserve).
- Publiés aussi : `θ*` et `ξ*` (où ça coince : dorsal, palmaire, latéral, diagonal ; joue ou pont), `max h`, rayon
  inscrit de la peau sur la tranche, part des (plans × directions) en excès, l'excès sans marge (`m = 0` : la charnière
  sort-elle de la peau elle-même ?), l'excès pour les marges alternatives (§ 3.3), la plage sur les orientations et la
  sensibilité à la station (± 0,3 cm).
- **Deux côtés.** Gauche = la source. Droit : la même procédure sur la peau miroir (`x → −x`, branches de
  `details_silhouette_cote_droit` comme FR3DV2-29 § 9.2) et les pièces de B5 droit (`B5.pieces("R")`, ramenées par le
  miroir). B5 droit est le miroir exact du gauche : tout écart G − D vient de la peau. Il se lit contre l'**asymétrie
  miroir de Dummy 13, 0,0579 cm** (FR3DV2-29 § 14.3) : un écart G − D d'excès au-dessus de 0,0579 cm est **nommé**
  (c'est l'asymétrie de la silhouette, pas de B5).
- **Anomalies, en tête du rapport** : charnière sans peau exploitable ; rayon de section ≤ 0 ou absent dans une
  direction où la charnière existe ; excès qui ne vérifie pas `rayon + marge − peau` à 10⁻⁹ près ; `h` différent entre
  deux charnières de même dessin (toutes ont la même `Charniere`) de plus de 10⁻⁶ cm à même (ξ, θ) ; contrôle
  d'orientation du pouce en désaccord (> 30°) — **retiré en révision 2 (§ 10) : non applicable à une section ronde**.

## 3. La marge pour la sous-couche souple

### 3.1 Ce qu'elle réserve

Entre le bord extérieur d'une charnière (rigide) et la peau de référence, l'épaisseur qui reste est celle où la phase 2
mettra la **sous-couche souple** (la chair, FR3DV2-24 § 7.4 et § 7.6 : « place de la sous-couche souple, jamais de coque
rigide ») et, si Pepper en décide une, une **peau d'épaisseur propre**. La marge `m` est l'épaisseur **minimale** que
cette réserve doit avoir au-dessus d'une charnière.

### 3.2 La valeur retenue et son origine : m = 0,21 cm

**Contexte** (doctrine du 7 décembre 2026, `EXPLORATION-DUMMY13.md`) : Friday3D est un personnage **virtuel**, rien
n'est imprimé. Aucune contrainte de fabrication (paroi minimale coulée ou imprimée) ne s'applique. La contrainte est
celle de **l'usage** : la sous-couche souple de la phase 2 est ce qui **se déforme** (compression contre le corps,
plis de flexion) ; cette déformation est portée par le **maillage de la peau**, à sa résolution.

**Raisonnement** : une couche plus mince qu'**un élément** du maillage de peau ne peut contenir aucun élément dans son
épaisseur — la charnière rigide est alors représentée **directement sous la surface** de la peau, et la « sous-couche »
n'est plus un matériau qui se déforme, c'est un décalage de collision. Le minimum pour qu'elle existe est donc **un
élément de la peau de la main**. La taille d'élément est **mesurée** sur la silhouette de référence (Human Base Meshes
v1.4.1, multirésolution 2, 1,60 m), main gauche : **médiane des arêtes 0,21 cm**, p95 0,35 cm (FR3DV2-29 § 2.2). D'où
**m = 0,21 cm** (la médiane : un élément typique). La médiane des arêtes **des triangles de la peau locale** (§ 1.5) est
remesurée et publiée par le script, pour contrôle ; la marge n'en dépend pas (elle est fixée ici, avant les chiffres).
**Révision 2 (§ 9)** : la marge n'est plus écrite en dur ; elle est **calculée depuis le maillage** (médiane des arêtes
de la main, arrondie au centième, `marge_depuis_maillage`) — elle vient du maillage, pas de l'anatomie.

**Ce que cette marge n'est pas** : ni une épaisseur anatomique (une recherche de valeurs de référence d'épaisseur des
tissus mous dorsaux sur les articulations des doigts n'a rien donné de chiffré et de fiable : **aucun chiffre anatomique
n'est inventé**), ni une épaisseur de peau (elle n'en suppose aucune).

### 3.3 Ce qui n'est pas ma décision, les valeurs prises, ce qu'elles changent

Deux décisions appartiennent à Pepper : **l'épaisseur de peau visée** `e_p` (une peau à épaisseur propre au-dessus de la
sous-couche, ou une surface) et **le type de sous-couche** (simulée volumiquement — il lui faut au moins un élément, la
valeur retenue — ou réduite à un décalage — elle peut descendre sous un élément). L'excès est publié pour chaque marge :

| marge `m` | ce qu'elle suppose | effet sur l'excès |
|---|---|---|
| **0** | aucune réserve : la charnière seule contre la peau | la part de l'excès qui est **géométrique** (la charnière sort de la peau elle-même) |
| 0,10 cm | sous-couche réduite à un décalage d'un demi-élément | −0,11 cm sur chaque excès par rapport à la valeur retenue |
| **0,21 cm (retenue)** | sous-couche d'un élément médian, peau sans épaisseur propre | — |
| 0,31 cm | 0,21 + une peau `e_p` = 0,10 cm | +0,10 cm sur chaque excès |
| 0,35 cm | sous-couche d'un élément au p95 (tous les éléments de la main tiennent dans la couche) | +0,14 cm sur chaque excès |

L'effet est **exactement additif** sur une charnière qui ne tient pas (`E = max (h − s) + m`) ; une charnière qui tient
à la marge retenue peut basculer à une marge plus grande : la colonne de chaque marge est publiée, pas seulement le
décalage.

### Révision 1 (§ 1.6 et § 2) — écrite après le premier passage, avant tout chiffre qu'elle produit

**Ce que le premier passage a montré** (statuts et comptes de plans seulement, script `14edad6` + code) : sur 10
charnières par côté qui ne sont pas des MCP de doigts longs, deux ont une tranche **en partie** sur la commissure —
**l'IP du pouce** (G : 23 plans exploitables sur 32 ; D : 24) et **l'IPP de l'auriculaire** (G : 21 ; D : 16). Les plans
manquants sont tous du **côté proximal** de la tranche (le pont, ξ < −0,41 cm) : la branche du doigt de peau n'y fait
pas encore le tour (des directions sans peau locale, puis avant la commissure). Les plans des joues (ξ ≥ −0,41 cm) y
sont complets.

**Ce qui change** :
1. **Statut inchangé** : ces charnières restent **sans peau exploitable** (règle du § 1.6) et n'ont **pas** d'excès dans
   le tableau.
2. **Ajout, pour lecture : une borne basse prouvée.** Pour une charnière sans peau exploitable dont **au moins un** plan
   est exploitable, on publie `E_min = max (h + m − s)` **sur les seuls plans exploitables** : l'excès vrai est **au
   moins** `E_min` (un maximum sur une partie ne dépasse pas le maximum sur le tout). Ce n'est **pas** une estimation de
   l'excès (aucun plan manquant n'est extrapolé) ; elle est écrite « ≥ » et jamais dans la colonne « excès ».
3. **Contrôle « même dessin »** (§ 2, anomalies) : le dessin d'une charnière est la `Charniere` commune **et les butées
   de son articulation** (les becs sont posés à butée + angle de bec : MCP 90,5°, IPP 100,5°, IPD 70,5°, pouce 60,5° /
   80,5°). La comparaison à 10⁻⁶ cm se fait donc **entre charnières d'une même articulation** des quatre doigts longs.
   Les deux charnières du pouce n'ont pas de partenaire de même dessin : non comparées, dit. (La première version
   comparait toutes les charnières à `index_mcp` et signalait à tort les écarts de becs.)
4. **Contrôle d'orientation du pouce** (§ 2, anomalies, > 30° ; **retiré en révision 2, § 10**) : l'angle publié est celui entre `e_ws` (côté de la
   flexion, par l'axe principal) et la direction de l'index ; il est publié pour chaque charnière du pouce **même sans
   peau exploitable**.

## 4. Chiffres (écrits après les commits de méthode `14edad6` et `40fea3e`)

Calcul sur `3f93800` (B5 inchangé) : `fr3d/blender/sections_charnieres.py` (Blender 4.5.9, 10 s) ; la charnière est lue
par `fr3d.checks.sections_charnieres` (Python pur). Artefact : `fr3d/articulations/sections_charnieres.json`. Tests :
`tests/test_sections_charnieres.py`. **Aucun rayon, aucune section, aucune butée, aucune longueur n'a bougé**
(`test_rien_n_est_modifie` : `PARAMS.charniere == Charniere()`).

### 4.1 Anomalies, en tête

1. **Sept charnières sur quatorze, de chaque côté, n'ont pas de peau exploitable** :
   - **les quatre MCP des doigts longs et la MCP du pouce** : le plan de l'axe tombe **avant la commissure**, à
     **3,61 / 2,98 / 3,35 / 3,37 cm** au-delà (index / majeur / annulaire / auriculaire, G ; D : 3,45 / 2,91 / 3,39 /
     3,70) et à **2,68 cm** pour le pouce (D : 2,47). C'est la paume (et l'éminence thénar) de la silhouette, pas un
     doigt. Aucun plan n'est exploitable : **rien n'est estimé** ;
   - **l'IP du pouce** (23 plans exploitables sur 32 à G, 24 à D) et **l'IPP de l'auriculaire** (21 sur 32 à G, 16 à D) :
     leur pont est sur la commissure. **Borne basse** (révision 1), à la marge retenue : **IP du pouce ≥ 0,1992 cm**
     (D ≥ 0,2031), **IPP de l'auriculaire ≥ 0,3735 cm** (D ≥ 0,3757), au coin des joues. Elles **ne tiennent pas**,
     d'**au moins** ces valeurs. Sans marge : pouce ≥ −0,0108 (rien de prouvé), auriculaire ≥ 0,1635.
2. **Le contrôle d'orientation du pouce est en désaccord** (contrôle **retiré** en révision 2, § 10 : sans objet sur une section ronde) : `e_ws` (par l'axe principal de la section) fait **59,6°**
   (G ; D 58,3°) avec la direction de l'index (seuil 30°). La section du pouce est presque ronde (anisotropie 1,08 /
   1,04) : son axe principal ne désigne pas l'axe de flexion. C'est sans effet sur le tableau (l'IP du pouce n'y a pas
   d'excès), mais la borne basse du pouce dépend de cette orientation.
3. **Aucune charnière mesurée ne tient à la marge retenue** : les **sept** charnières mesurées de chaque côté (IPP et
   IPD des doigts longs, sauf l'IPP de l'auriculaire) dépassent de **0,19 à 0,56 cm**. Toutes coincent au **coin des
   joues** (diagonale, rayon 0,78 à 0,82 cm), aucune dans l'axe de la flexion.
4. **Pas d'autre anomalie** : aucun rayon ≤ 0 ; `excès = rayon + marge − peau` vérifié à 10⁻⁹ sur chaque ligne et pour
   chaque marge ; même dessin, même rayon à 10⁻⁶ cm (les MCP, les IPP et les IPD des quatre doigts longs, comparées
   entre elles) ; écarts G − D tous sous l'asymétrie miroir de Dummy 13 (§ 4.4).

### 4.2 Le rayon de section, lu sur les pièces montées

Toutes les charnières ont la même `Charniere` (axe 0,10 ; tenon 0,30 ; joues de rayon `distance_pont` 0,63 ; pont
0,28 cm). Lue sur les pièces : tranche **ξ = −0,9076 → +0,6287 cm** (pouce −0,9060 → +0,6298 : polygones tournés par la
pose de repos), 32 plans. Au plan de l'axe : **latéral 0,60** (bout de l'axe) ; **dans le plan de flexion 0,30** (le
tenon : la joue n'est pas sur cette droite) ; **à 45° 0,78**. Maximum **0,8203 cm** (pouce 0,8219), au coin des joues :
le coin théorique, √(0,55² + 0,63²) = 0,836, est coupé par les polygones à 32 côtés et le pas des plans. C'est ce coin
qui coince partout : dans sa section, la charnière est un **pavé de 1,1 × 1,26 cm**, logé dans une section de doigt
presque ronde (anisotropie 1,0 à 1,2).

### 4.3 Le tableau, par charnière (cm ; marge retenue 0,21)

`rayon` = bord de la charnière au point critique ; `peau` = peau disponible dans la même direction, au même plan ;
`excès` = rayon + marge − peau (« — » si ≤ 0) ; `sans marge` = l'excès à m = 0 (la charnière sort-elle de la peau
elle-même ?).

| charnière | rayon de section | peau disponible | marge | excès | où | sans marge | rayon inscrit de la peau |
|---|---:|---:|---:|---:|---|---:|---:|
| index MCP G | — | **sans peau exploitable** (0 / 32, avant la commissure) | 0,21 | non estimé | | | |
| index IPP G | 0,8203 | 0,7775 | 0,21 | **0,2528** | diagonal dorsal, ξ 0,03 | 0,0428 | 0,6974 |
| index IPD G | 0,8150 | 0,5919 | 0,21 | **0,4331** | diagonal palmaire, ξ 0,08 | 0,2231 | 0,5234 |
| majeur MCP G | — | **sans peau exploitable** (0 / 32) | 0,21 | non estimé | | | |
| majeur IPP G | 0,8203 | 0,8252 | 0,21 | **0,2051** | diagonal dorsal, ξ 0,03 | −0,0049 (tient) | 0,6998 |
| majeur IPD G | 0,8203 | 0,6292 | 0,21 | **0,4011** | diagonal dorsal, ξ 0,03 | 0,1911 | 0,5648 |
| annulaire MCP G | — | **sans peau exploitable** (0 / 32) | 0,21 | non estimé | | | |
| annulaire IPP G | 0,7778 | 0,7303 | 0,21 | **0,2575** | diagonal dorsal, ξ 0,28 | 0,0475 | 0,6413 |
| annulaire IPD G | 0,8203 | 0,5544 | 0,21 | **0,4760** | diagonal dorsal, ξ 0,03 | 0,2660 | 0,4997 |
| auriculaire MCP G | — | **sans peau exploitable** (0 / 32) | 0,21 | non estimé | | | |
| auriculaire IPP G | — | **sans peau exploitable** (21 / 32) | 0,21 | non estimé (≥ 0,3735) | | (≥ 0,1635) | |
| auriculaire IPD G | 0,8203 | 0,4853 | 0,21 | **0,5451** | diagonal dorsal, ξ 0,03 | 0,3351 | 0,4357 |
| pouce MCP G | — | **sans peau exploitable** (0 / 32) | 0,21 | non estimé | | | |
| pouce IP G | — | **sans peau exploitable** (23 / 32) | 0,21 | non estimé (≥ 0,1992) | | (≥ −0,0108) | |
| index MCP D | — | **sans peau exploitable** (0 / 32) | 0,21 | non estimé | | | |
| index IPP D | 0,8203 | 0,7714 | 0,21 | **0,2589** | diagonal dorsal, ξ 0,03 | 0,0489 | 0,7079 |
| index IPD D | 0,8203 | 0,6052 | 0,21 | **0,4252** | diagonal dorsal, ξ 0,03 | 0,2152 | 0,5084 |
| majeur MCP D | — | **sans peau exploitable** (0 / 32) | 0,21 | non estimé | | | |
| majeur IPP D | 0,8203 | 0,8367 | 0,21 | **0,1936** | diagonal dorsal, ξ 0,03 | −0,0164 (tient) | 0,7140 |
| majeur IPD D | 0,8203 | 0,6168 | 0,21 | **0,4136** | diagonal dorsal, ξ 0,03 | 0,2036 | 0,5580 |
| annulaire MCP D | — | **sans peau exploitable** (0 / 32) | 0,21 | non estimé | | | |
| annulaire IPP D | 0,8203 | 0,7929 | 0,21 | **0,2375** | diagonal dorsal, ξ 0,03 | 0,0275 | 0,6530 |
| annulaire IPD D | 0,8203 | 0,5555 | 0,21 | **0,4748** | diagonal dorsal, ξ 0,03 | 0,2648 | 0,5026 |
| auriculaire MCP D | — | **sans peau exploitable** (0 / 32) | 0,21 | non estimé | | | |
| auriculaire IPP D | — | **sans peau exploitable** (16 / 32) | 0,21 | non estimé (≥ 0,3757) | | (≥ 0,1657) | |
| auriculaire IPD D | 0,8196 | 0,4675 | 0,21 | **0,5621** | diagonal palmaire, ξ −0,02 | 0,3521 | 0,4322 |
| pouce MCP D | — | **sans peau exploitable** (0 / 32) | 0,21 | non estimé | | | |
| pouce IP D | — | **sans peau exploitable** (24 / 32) | 0,21 | non estimé (≥ 0,2031) | | (≥ −0,0069) | |

**Lecture.**
- **Ce qui tient** : à la marge retenue, **aucune** charnière mesurée. Sans marge, **l'IPP du majeur tient** (G −0,005,
  D −0,016 : dans le bruit de ± 0,04 cm) ; les IPP de l'index et de l'annulaire sortent de **0,03 à 0,05 cm**, à la
  limite du bruit. **Aux IPP, l'excès vient presque tout de la marge** ; **aux IPD, la charnière sort de la peau
  elle-même de 0,19 à 0,35 cm**, avant toute marge.
- **Rayon inscrit contre directionnel** : la peau la plus étroite (rayon inscrit 0,43 à 0,71 cm) n'est pas dans la
  direction du coin des joues ; mais le coin (0,78 à 0,82 cm) dépasse aussi la peau **dans sa propre direction** (0,47 à
  0,84 cm). La méthode de FR3DV2-29 ne se trompait pas sur le verdict ; elle ne disait ni où ni de combien.
- **Part des (plans × directions) en excès** à la marge retenue : 28 à 36 % aux IPP de l'index et du majeur, 56 % à
  l'IPP de l'annulaire, 63 à 71 % aux IPD (artefact, `part_en_exces`).

### 4.4 Robustesse

- **Orientation** (la charnière tournée autour de son axe, pas de 5°, marge retenue) : entre la meilleure et la pire
  orientation, l'excès varie de **0,04 à 0,07 cm** ; **aucun verdict ne change** (le meilleur cas reste en excès d'au
  moins 0,19 cm). Aux IPP du majeur et de l'annulaire, la section de peau est presque ronde (anisotropie 1,0–1,1) et son
  axe principal est quelconque (85–90° de la radio-cubitale) : c'est pourquoi on a pris la radio-cubitale (§ 1.5). Ce
  choix ne change aucun verdict.
- **Station ± 0,3 cm** : excès de **0,18 à 0,58 cm** ; **aucun verdict ne change**. Décalée de +0,3 cm vers la paume,
  l'IPP de l'index (G et D) et l'IPP de l'annulaire (D) perdent leurs plans les plus proximaux sur la commissure (28 / 32
  et 31 / 32 plans exploitables) : elles sont à **0,1 à 0,3 cm** de devenir « sans peau exploitable ».
- **Centre de la peau** : le centroïde de la section est à 0,06–0,20 cm du point de la ligne médiane (bandes
  géodésiques). C'est le centroïde qui sert de centre (§ 1.5).
- **Gauche / droite** (marge retenue) : écarts d'excès de **−0,017 à +0,020 cm**, tous **sous l'asymétrie miroir de
  Dummy 13 (0,0579 cm)**. B5 droit est le miroir exact du gauche (mêmes rayons à 10⁻⁹ près) : ces écarts viennent de la
  silhouette.

### 4.5 La marge : contrôle et alternatives

**Contrôle de l'élément** (§ 3.2) : la médiane des arêtes **de la peau locale des doigts** (triangles des cinq branches)
est de **0,161 cm** (G ; D 0,163), p95 0,286. C'est plus fin que la médiane de toute la main (0,21, FR3DV2-29 § 2.2) :
les doigts sont maillés plus finement que la paume. La marge reste **0,21** (fixée avant les chiffres) ; **avec
l'élément local, elle serait de 0,16 cm**, soit −0,05 cm sur chaque excès, et **aucun verdict ne change** (le plus petit
excès mesuré passerait de 0,19 à 0,14 cm).

| marge | index IPP G | index IPD G | majeur IPP G | majeur IPD G | annulaire IPP G | annulaire IPD G | auriculaire IPD G | tiennent (G / D) |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | 0,043 | 0,223 | **−0,005** | 0,191 | 0,048 | 0,266 | 0,335 | IPP du majeur / IPP du majeur |
| 0,10 | 0,143 | 0,323 | 0,095 | 0,291 | 0,148 | 0,366 | 0,435 | aucune |
| **0,21** | **0,253** | **0,433** | **0,205** | **0,401** | **0,258** | **0,476** | **0,545** | **aucune** |
| 0,31 | 0,353 | 0,533 | 0,305 | 0,501 | 0,358 | 0,576 | 0,645 | aucune |
| 0,35 | 0,393 | 0,573 | 0,345 | 0,541 | 0,398 | 0,616 | 0,685 | aucune |

(D : même lecture ; les chiffres sont dans l'artefact, clé `par_marge`.)

## 5. Ce qui attend la décision de Pepper

1. **La marge** : 0,21 cm retenue (un élément médian de la main) ; 0,16 cm si l'élément de référence est celui des
   doigts ; + `e_p` si une peau à épaisseur propre est voulue ; 0,10 si la sous-couche n'est qu'un décalage. Sous toutes
   ces valeurs, les sept charnières mesurées de chaque côté sont en excès ; seule l'IPP du majeur tiendrait, et
   seulement sans marge.
2. **Ce qui est à corriger, et où** : le **coin des joues** (diagonale, 0,82 cm), pas le rayon dans l'axe de flexion.
   Aux **IPD**, la charnière sort de la peau même sans marge (0,19 à 0,35 cm) ; aux **IPP**, l'excès est celui de la
   marge. Ce qu'il faut gagner sur le coin, à la marge retenue : **0,19 à 0,56 cm**.
3. **Les MCP (doigts longs et pouce) n'ont pas de peau de doigt** : leur section se juge **contre la paume**, qui n'a
   pas de branche de doigt. Il faut une autre définition de la peau locale (épaisseur de la paume, plan dorso-palmaire),
   à décider avant de la mesurer. Rien n'est estimé ici.
4. **L'IP du pouce et l'IPP de l'auriculaire** : en excès d'au moins 0,20 et 0,37 cm. Leur chiffre exact demande une
   règle pour la commissure (ou d'accepter la borne).
5. **L'orientation du pouce** : l'axe principal de sa section ne donne pas l'axe de flexion (59° de la direction de
   l'index). Une autre référence est à choisir (le plan de l'ongle, ou l'orientation du recalage) avant de mesurer le
   pouce.
6. **FR3DV2-27** (arche palmaire) reste bloqué derrière ce ticket. `enveloppes.json` sera à régénérer après la
   correction des sections (dette connue, FR3DV2-29 passe 2).

## 6. Révision 2 (décisions de Pepper du 10 décembre 2026) — les définitions, écrites avant leurs mesures

Pepper a tranché les cinq points du § 5 : la marge (0,21 cm, liée au maillage, § 9), le congé des joues (§ 8), la peau
locale des MCP (§ 6.1), la règle de la commissure (§ 6.2), l'orientation du pouce (§ 10). Les définitions des §§ 6.1 et
6.2 sont **committées chacune avant tout chiffre qu'elles produisent** ; leurs mesures sont au § 7.

### 6.1 La peau locale des MCP (doigts longs et pouce)

**Le problème** (§ 4.1, 1) : les cinq MCP tombent 2,5 à 3,7 cm avant la commissure, sous la paume (l'éminence thénar
pour le pouce). La branche du doigt de peau n'y existe pas : il n'y a pas de « peau du doigt ». Ce qui entoure une MCP, ce
sont **la peau dorsale et la peau palmaire de la main**, et, de chaque côté, **la MCP voisine** — un autre organe rigide,
pas de la peau.

**La station : l'axe du métacarpien prolongé depuis la base du doigt.**
- Dans B5, au repos, la MCP est à 0° (extension ; pouce : `ANGLES_REPOS_POUCE`) : le métacarpien (`<doigt>_mc` ;
  pouce : `pouce_mc`) et la première phalange sont **sur la même droite** (doigts longs : `u` ; pouce : `t`). L'axe du
  métacarpien est donc **le prolongement de l'axe de la première phalange**, vers la paume.
- Sur la peau, l'axe de la première phalange à la base du doigt est l'**axe local de la peau à la base de la branche**,
  `a_B` (§ 1.5 : SVD des centroïdes de la branche à moins de 0,75 cm curvilignes de son premier centroïde `B`, orienté
  vers le bout). **L'axe du métacarpien sur la peau est la droite `(B, a_B)`**.
- La charnière garde sa distance au bout (§ 1.4) : `σ_J` de la MCP (p1 + p2 + p3 ; pouce p1 + p2, lues sur les pièces
  montées). La ligne médiane de la branche a la longueur `L` (du bout à `B`) ; la MCP est au-delà, à `σ_J − L` de `B`
  **le long de l'axe du métacarpien** : un plan `ξ` de la tranche est à la station
  `P(ξ) = B − (σ_J − ξ − L) · a_B` (pour `σ_J − ξ > L` ; un plan qui serait encore sur la branche garde la règle du
  § 1.5 — aucun ne l'est attendu : 2,5 cm de marge).
- **Pourquoi cette station** : elle garde le repère commun du § 1.4 (le bout, calé par P1), elle ne demande aucun centre
  articulaire à la silhouette (elle n'en a pas, FR3DV2-29 § 2.2) et elle ne dépend pas du poignet (± 0,5 cm). Elle
  suppose le métacarpien dans le prolongement du doigt de peau : c'est le dessin de B5 au repos, pas une mesure
  anatomique. **Sensibilité publiée** : la station est décalée de ± 0,3 cm (comme au § 1.4) ; et l'axe `a_B` est
  remplacé par la direction du centre du poignet `W_c` à `B` (deuxième lecture de la direction du métacarpien, qui va
  du poignet à la base du doigt, indépendante des centroïdes de la commissure). Un verdict qui change est signalé.

**La tranche et la section de la main.**
- **Plan** : normal à `a_B` en `P(ξ)` (perpendiculaire à l'axe du métacarpien), un par plan `ξ` de la tranche (§ 1.3,
  inchangé). **Centre** : `P(ξ)` lui-même (l'axe prolongé) — il n'y a pas de section de doigt dont prendre le centroïde.
- **Peau de la main** : les triangles du maillage dont les trois sommets sont **dans la main** — les sommets atteints
  par la distance géodésique depuis l'anneau du poignet `W_c`, au-delà du plan du poignet, dans la même région que les
  branches (`recalage_main.lignes_mediane`, FR3DV2-26 § 8.2) : paume, commissures et doigts, **sans** la cuisse ni
  l'avant-bras. Leur section exacte par le plan est la **section complète de la main** à la station de la MCP, peau
  dorsale et peau palmaire.
- **Orientation** : comme au § 1.5 — doigts longs : `e_ℓ` = la radio-cubitale de la main de peau (`v` de B5) ; pouce :
  l'axe de la charnière défini par B5 (§ 10), porté sur la peau par le repère de la main (§ 6.2).

**Le dégagement, vers trois choses.**
1. **Vers la peau dorsale et la peau palmaire** : pour chaque direction θ, `s(ξ, θ)` = la **première** intersection de
   la demi-droite depuis `P(ξ)` avec la section de la main, à moins de 1,5 cm (§ 1.5) ; `e = h + m − s` (§ 2,
   inchangé). Une direction **sans peau à moins de 1,5 cm** est une direction qui traverse l'intérieur de la paume (vers
   le doigt voisin) : elle n'a pas de peau à respecter, elle relève du point 2. Une MCP est **sans peau exploitable** si
   le secteur dorsal (θ ∈ [225° ; 315°]) **ou** le secteur palmaire (θ ∈ [45° ; 135°]) n'a aucune direction avec de la
   peau : on ne mesure pas une MCP contre une seule face.
2. **Vers la MCP voisine** (doigts longs : la ou les deux voisines dans l'ordre index – majeur – annulaire –
   auriculaire ; pouce : l'index) : chaque MCP est **posée à sa station** (son `J` en `P(0)`, `a` sur `a_B`, `k` sur
   `e_ℓ`, `e_w = k × a`) ; dans chaque plan de la tranche de la MCP mesurée, on coupe **les deux charnières posées**
   et on prend la **plus petite distance** entre leurs deux sections (`g`, distance exacte entre segments du plan ;
   `g ≤ 0` = elles s'interpénètrent). **Exigence : `g ≥ m`** — entre deux organes rigides, la sous-couche souple doit
   contenir au moins un élément, comme sous la peau (§ 3.2). Excès vers la voisine : `m − g`. Le **jeu propre de B5**
   entre deux MCP voisines (entraxe 1,75 cm, charnières posées par B5 et non par la peau) est publié à côté, pour
   lecture.
3. **Pas vers le métacarpien ni la paume de B5** : ils appartiennent à la même pièce rigide que la MCP (os `main`),
   ce n'est pas un dégagement.

**Excès de la MCP** : `E = max(E_peau, E_voisine)`, les deux publiés ; `E_peau = max (h + m − s)` sur les plans et les
directions avec peau ; `E_voisine = max (m − g)` sur les plans et les voisines. Elle **tient** si `E ≤ 0`.

### 6.2 La règle à la commissure

**Quand elle s'applique** : à un plan d'une charnière **hors MCP** dont la peau de doigt est incomplète (§ 1.6 :
`peau_incomplete`, ou `avant_commissure` pour un plan dont la charnière a d'autres plans sur le doigt) — la tranche est
à cheval sur la commissure. Ce sont, au § 4.1, les plans proximaux de **l'IP du pouce** et de **l'IPP de
l'auriculaire** (ξ < −0,41 cm).

**Une borne basse suffit si elle est ≥ m.** La question posée est « la charnière tient-elle ? ». Une borne basse prouvée
(révision 1, 2) **≥ m** — c'est-à-dire un excès d'au moins une marge — y répond déjà : **non**, et l'ordre de grandeur
est connu. Une mesure exacte n'est demandée que si la borne est **sous m**. Conséquence, sans autre mesure :
- **IPP de l'auriculaire** : borne ≥ 0,3735 cm (G), ≥ 0,3757 (D), ≥ m : **elle ne tient pas** ; **elle n'est pas
  remesurée** (décision de Pepper : pas de mesure pour le plaisir). Le congé (§ 8) la relit avec la même borne, sur les
  mêmes plans exploitables, sans la règle de la commissure ;
- **IP du pouce** : borne ≥ 0,1992 (G), ≥ 0,2031 (D), **sous m** : la **mesure exacte** est faite, avec la règle
  ci-dessous.

**La règle, plan par plan, dans la zone de la commissure.**
- **Section** : la section complète de la main (les triangles de la main, § 6.1) par le plan normal à l'axe local du
  doigt de peau `a_s` à la station (§ 1.5 : la ligne médiane et son axe existent tant que la station est sur la
  branche ; un plan avant la commissure prend la station sur l'axe prolongé, comme au § 6.1).
- **Centre** : la charnière est rigide et droite ; elle est centrée sur son doigt là où le doigt existe. Son centre dans
  un plan de la commissure est **sur la droite des moindres carrés des centres des plans complets de la même tranche**
  (§ 1.5 : centroïdes de section), prolongée. Le centroïde de la section de la main n'est **pas** pris : il est tiré
  vers la palmure.
- **Côté libre et côté palmé, direction par direction** : la demi-droite depuis le centre dans la direction θ ; sa
  première intersection avec la section de la main, à moins de 1,5 cm :
  - sur un triangle **de la branche du doigt** : c'est le **côté libre**, la peau du doigt — `e = h + m − s`, comme au
    § 2 ;
  - sur un triangle **hors de la branche** (palmure, paume) : c'est le **côté palmé**, la **surface de la commissure** —
    `e = h + m − s`, avec `s` la distance à cette surface dans la direction θ ;
  - **aucune** intersection à moins de 1,5 cm : la direction file dans l'épaisseur de la palmure. Le point de la
    charnière dans cette direction, `X = c + h(θ) u_θ`, est dans la main ; son dégagement est sa **plus petite distance
    à la section de la main** `d(X)` (la surface de la commissure la plus proche, quelle que soit sa direction) :
    `e = m − d(X)`.
- **Excès de la charnière** : le maximum de `e` sur **tous** ses plans (complets : § 2 ; commissure : cette règle). Les
  deux côtés sont publiés à part (`E_libre`, `E_palmé`), avec le nombre de directions de chaque espèce.

**Orientation du pouce pour cette mesure** (conséquence du point 5, § 10) : `e_ℓ` n'est plus lu sur la section. C'est
**l'axe de la charnière de B5** (`k` des pièces montées, § 1.2) porté sur la peau par le **repère de la main** :
`(u, v, w)` de B5 ↦ `(u_s, v_s, w_s)` de la peau, avec `v_s` = la radio-cubitale de la peau (§ 1.5), `u_s` = la
direction de `W_c` au centroïde des bases des quatre doigts longs, rendue orthogonale à `v_s`, `w_s` complétant le
trièdre avec la même orientation que B5. `k` porté est projeté dans le plan de la section. Le balayage des orientations
(§ 1.5, pas de 5°) est publié comme avant.

## 7. Mesures des §§ 6.1 et 6.2 (écrites après les commits de définition `0c51cf5` et `be63a6f`)

B5 sans congé (celui de `3f93800`), marge 0,21 cm. Script `fr3d/blender/sections_charnieres.py --sans-conge`
(Blender 4.5.9, 32 s) ; artefact `sections_charnieres.json`, clé `revision2.<côté>.avant` (les clés du § 4 sont
recalculées **à l'identique**, vérifié clé par clé). Main de peau : 21 194 triangles (G ; D 21 202), sans la cuisse ni
l'avant-bras.

### 7.1 Les MCP (§ 6.1)

| MCP | côté | E peau | où | rayon / peau | plus petit jeu à la voisine | **excès E** | tient ? |
|---|---|---:|---|---|---|---:|---|
| index | G | **0,506** | diagonal dorsal, ξ −0,31 | 0,773 / 0,477 | majeur 1,109 | **0,506** | **non** |
| majeur | G | −0,138 | diagonal dorsal, ξ 0,03 | 0,820 / 1,168 | annulaire **0,341**, index 1,122 | −0,131 | oui |
| annulaire | G | −0,072 | diagonal dorsal, ξ 0,03 | 0,820 / 1,102 | majeur 0,337, auriculaire 0,802 | −0,072 | oui |
| auriculaire | G | −0,036 | diagonal dorsal, ξ 0,03 | 0,820 / 1,066 | annulaire 0,778 | −0,036 | oui (dans le bruit) |
| pouce | G | −0,085 | diagonal dorsal, ξ −0,01 | 0,819 / 1,115 | index : aucune section commune | −0,085 | oui |
| index | D | **0,453** | diagonal dorsal, ξ −0,31 | 0,773 / 0,530 | majeur 1,246 | **0,453** | **non** |
| majeur | D | −0,347 | diagonal palmaire, ξ −0,02 | 0,725 / 1,282 | annulaire **0 (interpénétration)** | **0,210** | **non** |
| annulaire | D | −0,015 | diagonal dorsal, ξ 0,03 | 0,820 / 1,046 | majeur **0 (interpénétration)** | **0,210** | **non** |
| auriculaire | D | **0,331** | diagonal dorsal, ξ 0,03 | 0,820 / 0,699 | annulaire 1,595 | **0,331** | **non** |
| pouce | D | −0,212 | diagonal dorsal, ξ 0,28 | 0,778 / 1,200 | index 3,472 | −0,212 | oui |

`E peau` = max (h + m − s) vers la peau dorsale / palmaire ; `jeu` = g (§ 6.1, 2), exigence g ≥ 0,21 ; jeu propre de
B5 (MCP posées par B5) : 0,55 cm index–majeur, 0,60 cm entre les autres, 3,92 cm pouce–index (`jeu_b5_mcp_cm`).

**Ce que ça dit, et l'anomalie.**
- La paume est épaisse : **contre la peau dorsale et palmaire**, les MCP du majeur, de l'annulaire et du pouce ont de
  la place (0,04 à 0,35 cm de réserve). Ce qui coince, c'est **le bord de la main** : l'index (bord radial, 0,45 à
  0,51 cm) et l'auriculaire droit (bord cubital, 0,33).
- **Les MCP posées sur la peau se rapprochent plus que dans B5** : prolongés de 2,5 à 3,7 cm vers la paume, les axes des
  doigts de peau **convergent** ; à droite, majeur et annulaire **s'interpénètrent** (g = 0), à gauche il reste 0,34 cm
  (B5 : 0,60).
- **Anomalie — la définition de la station n'est pas robuste aux MCP** (sensibilité, `sensibilites_avant`) : avec la
  deuxième lecture de l'axe du métacarpien (de `W_c` à la base du doigt), **les dix MCP tiennent** (−0,06 à −0,26 cm) ;
  avec l'axe de la base du doigt (la définition), quatre ne tiennent pas à droite, une à gauche. **Le verdict de
  l'index (G, D), de l'auriculaire D, du majeur D et de l'annulaire D change avec la lecture de l'axe.** La station
  ± 0,3 cm change aussi le majeur et l'annulaire D (−0,3 : 0,12 / 0,13 ; +0,3 : 0,21). L'écart G − D de l'auriculaire
  (0,37 cm) est six fois l'asymétrie miroir de Dummy 13 : c'est la lecture de l'axe, pas la silhouette. **Les chiffres
  MCP sont publiés, mais leur verdict dépend d'une hypothèse (la direction du métacarpien sous la paume) que la peau ne
  fixe pas** : à trancher par Pepper (§ 11).
- Orientation (0 à 175°, pas de 5°, `E peau` seul) : index 0,32 à 0,51 cm et auriculaire D 0,24 à 0,34, jamais tenus ; majeur et pouce tiennent toujours ;
  annulaire et auriculaire G basculent de −0,22 à +0,03 / +0,04 (dans le bruit).

### 7.2 La commissure (§ 6.2)

- **IPP de l'auriculaire** : non remesurée (borne ≥ 0,3735 G, ≥ 0,3757 D, ≥ m : **ne tient pas**). **→ § 14.1** :
  mesurée exactement pour le point 2 ; la borne basse était l'excès exact.
- **IP du pouce, mesure exacte** : **0,1988 cm (G), 0,2027 cm (D) : elle ne tient pas.** Le point critique n'est
  **pas** dans la commissure : c'est un plan complet, au coin des joues (diagonal dorsal, ξ −0,01, rayon 0,819 / peau
  0,830 G). Dans les 9 plans de la commissure (G ; D 8), le côté libre a au pire 0,026 cm d'excès (G ; D 0,006) et le
  côté palmé 0,026 (G ; D −0,008) ; aucune direction ne file dans la palmure sans toucher de peau à 1,5 cm. La borne de
  la révision 1 (≥ 0,1992 / 0,2031) était donc **presque l'excès exact** : les plans qui manquaient ne coinçaient pas.
- Orientations (axe de B5 tourné de 0 à 175°) : 0,172 à 0,273 cm (G), 0,173 à 0,284 (D) : **aucun verdict ne change**.
  L'axe porté de B5 fait 9,9° (G ; D 14,0°) avec l'axe de la peau à la base du pouce, et son `k` sort du plan de la
  section de 4,5° (G ; D 0,6°) : la projection est faible.

## 8. Le congé des joues (point 2) — la définition, avant les chiffres

### 8.1 Où, et quoi

Une joue est un disque d'axe `k` : rayon `distance_pont` = 0,63 cm, entre `|x_k| = j0` = 0,35 (sa **face intérieure**,
contre le tenon) et `|x_k| = j1` = 0,55 (sa **face extérieure**). Dans une section normale au doigt, elle est une
bande `x_k ∈ [0,35 ; 0,55]`, `|x_w| ≤ √(0,63² − ξ²)` ; son coin extérieur est **l'arête circulaire entre la face
cylindrique (r = 0,63) et la face extérieure (|x_k| = 0,55)** : c'est le coin diagonal du § 4.2 (0,82 cm de l'axe du
doigt), qui coince partout.

**Le congé** est un arrondi de rayon `f` de **cette arête seulement**, sur les deux joues de la charnière : dans le
demi-plan méridien de la joue `(r, |x_k|)`, le coin `(0,63 ; 0,55)` est remplacé par le quart de cercle de centre
`(0,63 − f ; 0,55 − f)` et de rayon `f`, tangent aux deux faces ; la joue est la révolution de ce profil autour de `k`
(`fr3d.mesh.primitives.revolution`, 32 segments comme les joues d'avant, 8 pas sur le quart de cercle). Paramètre :
`Parametres.conges_joues`, un rayon **par charnière** (nom `<doigt>_<articulation>`), le même à gauche et à droite (B5
droit est le miroir de B5 gauche : le rayon retenu couvre les deux côtés).

### 8.2 Le congé maximal

`f` va de 0 à **l'épaisseur de la joue, 0,20 cm**. À `f` = 0,20, le quart de cercle va de la face intérieure à
`r = 0,43` sur la face extérieure : il ne reste rien de la face cylindrique que son arête intérieure, **la section de la
joue est ronde à son coin**. Au-delà, l'arrondi mangerait la **face intérieure** — celle qui tient l'axe et guide le
tenon, et qui porte le rayon de la joue dans le plan de flexion (0,63) : ce ne serait plus un congé, ce serait
**réduire la section dans l'axe**, exclu par Pepper. **0,20 cm est donc le congé maximal.**

**Ce que le congé maximal ne fait pas** : rendre la section entière ronde. L'arête **intérieure** de la joue, `(r = 0,63 ;
|x_k| = 0,35)`, reste à √(0,35² + 0,63²) = **0,72 cm** de l'axe du doigt, et le quart de cercle au plus loin à
|(0,35 ; 0,43)| + 0,20 = **0,75 cm** (contre 0,84 avant). Une section **entièrement ronde** (chaque rayon `h(ξ, θ)`
ramené au plus grand de ses rayons dans les axes θ = 0, 90, 180, 270° au même plan) demanderait de réduire la joue dans
le plan de flexion. Elle **n'est pas appliquée** ; son excès est **publié pour lecture** (« limite ronde ») pour chaque
charnière qui ne tient pas avec le congé maximal : il dit si même une section ronde suffirait.

### 8.3 Ce qui ne bouge pas (vérifié par des tests)

- Le **rayon dans le plan de flexion** : `h(ξ, 90°)` et `h(ξ, 270°)` identiques avant / après à chaque plan (le plan
  `x_k = 0` ne contient aucune joue) ; le rayon de la joue sur sa face intérieure (0,63) ;
- le **rayon latéral** : `max_ξ h(ξ, 0°)` = 0,60 (le bout de l'axe), inchangé ;
- les **butées** (becs et pont ne sont pas touchés : `angle_bec`, `distance_pont`, `butee_flexion` inchangés), les
  **longueurs**, les **amplitudes**, la tranche `[ξ_min ; ξ_max]` (l'arête intérieure garde r = 0,63).

### 8.4 Le choix du rayon, charnière par charnière

Grille : `f` = 0,00 à 0,20 cm **au pas de 0,01 cm** (la résolution demandée). Pour chaque charnière et chaque côté :
l'excès de la charnière (§ 2 pour les IPP / IPD ; § 6.1 pour les MCP ; § 6.2 pour l'IP du pouce ; borne basse du § 6.2
pour l'IPP de l'auriculaire) avec les **deux joues** arrondies de `f`, la peau étant celle des §§ 2, 6.1, 6.2 (elle ne
dépend pas de `f`). **Critère** : le **plus petit** `f` de la grille où l'excès est **≤ 0 des deux côtés** — le plus petit
arrondi qui fait tenir, pour ne rien enlever de plus que nécessaire. Si aucun `f` ≤ 0,20 ne fait tenir la charnière
(d'un côté au moins), elle reçoit **le congé maximal, 0,20 cm**, et **s'arrête là** : elle est présentée avec son
excès au congé maximal et sa limite ronde, **sans réduire la section dans l'axe**. Une charnière jugée par une borne
basse ne peut pas « tenir » (une borne basse ≤ 0 ne prouve rien) : si sa borne reste > 0 au congé maximal, elle ne tient
pas ; sinon, c'est dit.

Pour une MCP, le jeu à la voisine est calculé avec la voisine arrondie du même `f` (le jeu est entre axes et joues
extérieures, presque pas touché par l'arrondi). Le tableau (§ 8.5) donne, par charnière et par côté : rayon diagonal
avant (max de `h` dans les secteurs diagonaux, ± 22,5° autour de 45 / 135 / 225 / 315°), rayon diagonal après, congé
appliqué, peau disponible au point critique après, excès restant, tient ou non.

### 8.5 Le congé appliqué : le tableau avant / après, les deux côtés (écrit après le commit de définition `dfd2fa1`)

Calcul : `fr3d/blender/sections_charnieres.py` (Blender 4.5.9, 118 s : la grille de 21 rayons × 14 charnières × 2
côtés, puis la mesure avec B5 tel que retenu) ; artefact `revision2.<côté>.grille_conge` (l'excès pour chaque rayon),
`revision2.selection` (rayon retenu, critère), `revision2.<côté>.apres` et `apres_section_ronde`. B5 porte la sélection
(`Parametres.conges_joues`, `b5_porte_la_selection` = vrai, test `test_conges_retenus`).

**Le résultat, en une ligne : le congé maximal ne fait tenir aucune charnière qui ne tenait pas.** Il gagne
**0,062 à 0,087 cm** d'excès (le coin passe de 0,820 à 0,752 cm) ; l'excès à résorber était de 0,19 à 0,56. **Treize charnières
reçoivent le congé maximal, 0,20 cm, et s'arrêtent là** ; la **MCP du pouce** tient sans congé (0,00 cm).

Colonnes (cm, marge 0,21) : `rayon diag.` = max de `h` dans les secteurs diagonaux sur la tranche ; `congé` = le rayon
retenu (§ 8.4) ; `peau` = peau disponible au point critique après (MCP : vers la peau, ou le jeu à la voisine quand c'est
lui qui décide) ; `limite ronde` = l'excès si la section était entièrement ronde (§ 8.2, non appliquée, pour lecture).

| charnière | rayon diag. avant | rayon diag. après | congé | peau (après) | excès avant | **excès restant** | tient ? | limite ronde |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| index MCP G | 0,820 | 0,752 | 0,20 | 0,398 | 0,506 | **0,419** | **non** | 0,370 |
| index IPP G | 0,820 | 0,752 | 0,20 | 0,754 | 0,253 | **0,190** | **non** | 0,054 |
| index IPD G | 0,820 | 0,752 | 0,20 | 0,592 | 0,433 | **0,366** | **non** | 0,257 |
| majeur MCP G | 0,820 | 0,752 | 0,20 | voisine, jeu 0,341 | −0,131 | **−0,131** | oui (D non) | −0,131 |
| majeur IPP G | 0,820 | 0,752 | 0,20 | 0,819 | 0,205 | **0,138** | **non** | 0,037 |
| majeur IPD G | 0,820 | 0,752 | 0,20 | 0,621 | 0,401 | **0,336** | **non** | 0,251 |
| annulaire MCP G | 0,820 | 0,752 | 0,20 | 1,038 | −0,072 | **−0,104** | oui (D non) | −0,127 |
| annulaire IPP G | 0,820 | 0,752 | 0,20 | 0,759 | 0,258 | **0,191** | **non** | 0,089 |
| annulaire IPD G | 0,820 | 0,752 | 0,20 | 0,548 | 0,476 | **0,409** | **non** | 0,316 |
| auriculaire MCP G | 0,820 | 0,752 | 0,20 | 1,041 | −0,036 | **−0,084** | oui (D non) | −0,213 |
| auriculaire IPP G | 0,820 | 0,752 | 0,20 | 0,641 | ≥ 0,373 | **≥ 0,316** | **non** | ≥ 0,181 |
| auriculaire IPD G | 0,820 | 0,752 | 0,20 | 0,477 | 0,545 | **0,478** | **non** | 0,364 |
| pouce MCP G | 0,822 | 0,822 | 0,00 | 1,115 | −0,085 | **−0,085** | oui | — |
| pouce IP G | 0,822 | 0,753 | 0,20 | 0,830 | 0,199 | **0,131** | **non** | 0,046 |
| index MCP D | 0,820 | 0,752 | 0,20 | 0,551 | 0,453 | **0,376** | **non** | 0,272 |
| index IPP D | 0,820 | 0,752 | 0,20 | 0,771 | 0,259 | **0,191** | **non** | 0,054 |
| index IPD D | 0,820 | 0,752 | 0,20 | 0,591 | 0,425 | **0,362** | **non** | 0,261 |
| majeur MCP D | 0,820 | 0,752 | 0,20 | voisine, jeu 0,000 | 0,210 | **0,210** | **non** | 0,210 |
| majeur IPP D | 0,820 | 0,752 | 0,20 | 0,817 | 0,194 | **0,127** | **non** | 0,039 |
| majeur IPD D | 0,820 | 0,752 | 0,20 | 0,611 | 0,414 | **0,347** | **non** | 0,257 |
| annulaire MCP D | 0,820 | 0,752 | 0,20 | voisine, jeu 0,000 | 0,210 | **0,210** | **non** | 0,210 |
| annulaire IPP D | 0,820 | 0,752 | 0,20 | 0,776 | 0,237 | **0,175** | **non** | 0,086 |
| annulaire IPD D | 0,820 | 0,752 | 0,20 | 0,550 | 0,475 | **0,408** | **non** | 0,316 |
| auriculaire MCP D | 0,820 | 0,752 | 0,20 | 0,696 | 0,331 | **0,264** | **non** | 0,123 |
| auriculaire IPP D | 0,820 | 0,752 | 0,20 | 0,640 | ≥ 0,376 | **≥ 0,315** | **non** | ≥ 0,178 |
| auriculaire IPD D | 0,820 | 0,752 | 0,20 | 0,465 | 0,562 | **0,495** | **non** | 0,376 |
| pouce MCP D | 0,822 | 0,822 | 0,00 | 1,200 | −0,212 | **−0,212** | oui | — |
| pouce IP D | 0,822 | 0,753 | 0,20 | 0,827 | 0,203 | **0,135** | **non** | 0,048 |

**Le rayon retenu, et pourquoi** (critère du § 8.4, `revision2.selection`) :
- **0,20 cm** (le congé maximal) pour index, majeur, annulaire, auriculaire — MCP, IPP, IPD — et l'IP du pouce : aucun
  rayon de 0,00 à 0,20 ne les fait tenir d'un côté au moins. Pour les MCP du majeur, de l'annulaire et de l'auriculaire,
  le côté gauche tient dès 0,00 mais le droit ne tient à aucun rayon (majeur et annulaire D : interpénétration des deux
  MCP posées sur la peau, que l'arrondi ne touche pas ; auriculaire D : bord cubital, 0,264 au maximum) : le rayon couvre
  les deux côtés, c'est donc le maximum ;
- **0,00 cm** pour la MCP du pouce : elle tient sans congé des deux côtés (réserve 0,085 G, 0,212 D).
- L'excès décroît régulièrement avec le rayon (0,006 à 0,020 cm par 0,05 cm de congé, `grille_conge`) : aucun
  « palier » n'aurait permis de s'arrêter avant le maximum.

**Où ça coince après le congé** : toujours en diagonale, mais plus au coin : sur le **quart de cercle** et l'**arête
intérieure** de la joue (rayon 0,73 à 0,75 cm). **Et même une section entièrement ronde ne suffirait pas** (colonne
`limite ronde`) : il resterait **0,04 à 0,09 cm aux IPP**, **0,25 à 0,38 aux IPD**, 0,05 à l'IP du pouce, 0,12 à 0,37 aux
MCP de bord — **dans les axes** cette fois : latéral (le bout de l'axe, 0,60) aux IPP, palmaire / dorsal (bec et pont,
0,62) aux IPD. C'est-à-dire : **ce qui reste est le rayon dans l'axe, que Pepper a exclu de toucher.** Sans marge, la
limite ronde tiendrait aux IPP et à l'IP du pouce (0,04 − 0,21 < 0), pas aux IPD (0,25 à 0,38 − 0,21 = 0,04 à 0,17 cm).

**Scène des mains rejouée** (`fr3d/blender/scene_mains.py` → `mesures_b5.json`, le build l'exige quand les paramètres
de B5 changent) : seuls bougent, en **hausse**, des jeux où l'arrondi retire de la matière — jeu main–cuisse au repos
4,9453 → **5,0191 cm** (G et D), dégagement de l'IPD de l'auriculaire à sa butée 0,90 → **0,9106 cm**, pouce MCP en
extension / corps 4,9608 → **5,0349 cm** ; trois paires critiques passent d'une joue à l'axe ou au pont voisins. Le
contact attendu et documenté du majeur contre la cuisse à sa butée MCP (FR3DV2-29 passe 4) est **inchangé** (le bout
du doigt n'est pas touché). Aucune butée, aucune amplitude ne change. `enveloppes.json` n'est pas régénéré (consigne).

## 9. La marge, liée au maillage (point 1)

**Décision de Pepper** : la valeur reste **0,21 cm** — l'argument est celui du § 3.2 (un élément du maillage de peau dans
l'épaisseur de la sous-couche) — mais elle **n'est plus écrite en dur** : c'est un **paramètre lié à la médiane des
arêtes de la main**, calculé depuis le maillage.

**Elle vient du maillage, pas de l'anatomie.** Aucune épaisseur de tissu n'est dans ce chiffre (§ 3.2 : aucune valeur
anatomique fiable n'a été trouvée, aucune n'est inventée). Si le maillage de la silhouette change (autre niveau de
multirésolution, autre silhouette, remaillage), **la marge suit** : c'est la propriété qui compte, pas le nombre 0,21.

**La règle, écrite à un seul endroit** : `fr3d.checks.sections_charnieres.marge_depuis_maillage(longueurs)` = la
**médiane des longueurs d'arêtes de la main de peau, arrondie au centième** (la résolution des rayons de ce ticket,
§ 8.4).
- **La main de peau** : les triangles dont les trois sommets sont dans la main (§ 6.1 : atteints depuis l'anneau du
  poignet, au-delà de son plan, composante des branches des doigts) ; les arêtes : chaque arête de ces triangles une
  fois.
- **Côté gauche** : la source (§ 2) ; le côté droit est publié pour contrôle.
- **Calcul** : `fr3d/blender/sections_charnieres.py` (il lit le maillage) appelle la règle et écrit
  `revision2.marge` dans l'artefact : `mediane_aretes_main_cm` (G et D), `marge_cm`, `regle`. Toutes les mesures des
  §§ 6 à 8 utilisent **cette** valeur.
- **Lu par le contrôle** : `tests/test_sections_charnieres.py`, `test_marge_du_maillage` — la marge de l'artefact est
  la règle appliquée à la médiane enregistrée, et c'est celle qu'ont utilisée les excès.
- **Lu par la doc** : ce paragraphe renvoie à la clé `revision2.marge` ; le chiffre ci-dessous en est la copie.

**Valeur sur la silhouette de référence** : médiane **0,2082 cm** (G, 31 839 arêtes ; D 0,2086), p95 0,330 →
**m = 0,21 cm**. Elle redonne la valeur de FR3DV2-29 § 2.2 (0,21, mesurée hors dépôt) : la marge ne change pas, sa
source est maintenant dans le code.

**Ce qui reste à 0,21 écrit** : le § 4 (passe 1) est un historique : sa marge (0,21, fixée avant les chiffres) et ses
marges alternatives (§ 3.3) restent ce qu'elles étaient (`MARGE_PASSE1_CM`, `MARGES_PASSE1_CM`), pour que l'artefact
de la passe 1 se relise à l'identique.

## 10. L'orientation du pouce : le seuil de 30° est retiré (point 5)

**Ce qui est retiré** : le contrôle « orientation du pouce en désaccord (> 30°) » des anomalies (§ 2, révision 1,
point 4). Il comparait la direction de flexion lue sur la **section de peau** (son axe principal) à la direction de
l'index ; il était en désaccord (59,6° / 58,3°, § 4.1, 2).

**Pourquoi, pour que personne ne le réintroduise** :
- **une section presque ronde ne contient pas d'orientation.** L'axe principal d'une section est la direction de sa
  plus grande étendue ; quand la section est ronde (anisotropie 1,04 à 1,08 au pouce, § 4.1), les deux étendues sont
  égales au bruit près, et l'axe principal est **n'importe quelle direction** : le lire, c'est lire le bruit du
  maillage. Un seuil sur cet angle ne mesure rien ;
- **la robustesse le montre** : tourner la charnière autour de son axe ne change **aucun** verdict (§ 4.4 ; § 7.2 pour
  l'IP du pouce : 0,17 à 0,28 cm d'excès sur tous les angles, jamais tenue) — l'orientation n'est pas ce qui décide ;
- **la référence existe ailleurs, et elle est contrôlée** : c'est **l'axe de la charnière défini par B5**, contrôlé par
  **la pince** (pulpes face à face : 86,83 / 84,64 / 82,56° aux trois longueurs de main, FR3DV2-29 § 10), déjà validée.
  C'est lui qui oriente le pouce dans les mesures des §§ 6 à 8 (§ 6.2 : porté sur la peau par le repère de la main).

**Règle générale** (écrite dans le code, `SEUIL_ORIENTATION_SECTION_DEG`, verrou `test_seuil_orientation_pouce_retire`) : un seuil d'orientation lu sur une section de
peau **n'est pas applicable à une section ronde** ; il est retiré pour le pouce. L'angle entre l'axe principal et la
direction de l'index reste **publié pour information** dans l'artefact (`orientation`), sans verdict. Les doigts longs
n'avaient pas ce contrôle (leur orientation est la radio-cubitale, § 1.5) : rien ne change pour eux.

## 11. Révision 2 : l'anomalie en tête, et ce qui attend la décision de Pepper

### 11.1 L'anomalie

1. **Le congé maximal ne fait tenir aucune charnière.** Sur 14 charnières par côté, **13 ne tiennent pas même avec le
   congé maximal** (0,20 cm, l'épaisseur de la joue) : les huit IPP / IPD, l'IP du pouce, les quatre MCP des doigts
   longs (au moins d'un côté). Le congé gagne 0,06 à 0,09 cm ; il reste **0,13 à 0,50 cm** d'excès (§ 8.5). Seule la
   **MCP du pouce** tient, sans congé. Elles **s'arrêtent là**, au congé maximal, sans réduction dans l'axe.
2. **Même une section entièrement ronde ne suffirait pas** (limite ronde, § 8.2 et § 8.5, non appliquée) : il reste
   0,04 à 0,09 cm aux IPP, **0,25 à 0,38 cm aux IPD**, 0,05 cm à l'IP du pouce — et ce reste est **dans les axes** : le
   bout de l'axe (latéral, 0,60 cm) aux IPP et à l'IP du pouce, le bec / le pont (plan de flexion, 0,62 cm) aux IPD.
   Pepper l'avait anticipé pour les IPD : **elles sortent de la peau même sans marge** (0,04 à 0,17 cm en section
   ronde). Aucune géométrie de joue ne les fait tenir : il faut toucher à ce qui est dans l'axe, ou à la marge.
3. **La station des MCP n'est pas robuste** (§ 7.1) : selon la lecture de l'axe du métacarpien sous la paume (axe de
   la base du doigt, la définition ; ou du poignet à la base du doigt), le verdict des MCP change pour l'index (G, D),
   le majeur, l'annulaire et l'auriculaire (D). Avec la définition, majeur et annulaire droits **s'interpénètrent**
   (jeu 0), l'index sort par le bord radial (0,38 à 0,42 cm après congé), l'auriculaire droit par le bord cubital
   (0,26). Avec la seconde lecture, les dix MCP tiennent. Les chiffres MCP sont publiés ; **leur verdict dépend d'une
   hypothèse que la peau ne fixe pas.**

### 11.2 Ce qui attend la décision de Pepper

1. **Les IPD, et plus largement toutes les charnières qui ne tiennent pas au congé maximal** : le dessin de la
   charnière doit changer **dans l'axe** (longueur de l'axe 1,20 cm, joues ± 0,55, rayon du pont / des becs dans le plan
   de flexion), ou la marge descendre (§ 3.3 : à 0,10 cm, les IPP tiendraient en section ronde, pas les IPD). C'est
   exactement ce que Pepper a exclu pour cette passe : **rien n'a été réduit dans l'axe**.
2. **Garder ou non le congé de 0,20 cm** sur les 13 charnières : il est appliqué (il réduit l'excès partout, ne touche
   ni l'axe ni les butées), mais il ne fait tenir aucune d'elles ; si le dessin change dans l'axe, il sera à rechoisir.
3. **La station des MCP** (§ 7.1, § 11.1, 3) : choisir la lecture de l'axe du métacarpien sous la paume, ou une autre
   référence (B5 posé par le recalage de la main, FR3DV2-26 § 8), avant de croire les verdicts MCP.
   **→ § 13 (point 1)** : la cause est la lecture de `a_B` sur les bandes géodésiques de la commissure ; avec l'axe de
   P1 lu sur des sections planes, l'écart G − D tombe sous 0,058 cm ; verdicts au § 13.5 (auriculaire non concluant).
4. **`enveloppes.json`** n'est pas régénéré (consigne) : B5 a changé (les joues), il sera à régénérer à part, à la fin.
   **FR3DV2-27** reste bloqué derrière ce ticket.

## 12. L'empreinte des charnières dans `enveloppes.json` (angle mort fermé)

`enveloppes.json` a été calculé avec d'autres paramètres de charnière que ceux de B5 aujourd'hui (le congé des joues,
§ 8.5), et rien ne le voyait. Chaque producteur de l'artefact y écrit maintenant, à l'écriture, l'**empreinte des
paramètres de charnière** (`empreintes_charnieres.<script>`), et un contrôle rapide la compare à celle du build.

- **Un seul calcul** : `fr3d.checks.enveloppes.empreinte_charnieres(params)` ; les producteurs l'écrivent par
  `tamponner` (`fr3d/blender/enveloppes.py`, et `fr3d/blender/enveloppes_surface.py` quand il publie des segments
  surfaciques), le contrôle `controle_empreinte_charnieres` la recalcule avec la même fonction.
- **Ce qu'elle couvre — version 2, générique** (étape 1 de la mise à l'échelle, § 15 ; la version 1 était une liste
  écrite à la main, `Charniere` + `conges_joues`, et **`reductions_axes` n'y était pas** : un `enveloppes.json` calculé
  sans la réduction aurait passé le contrôle). L'empreinte se construit **par introspection des champs de
  `b5_main.Parametres`** (`fr3d.checks.enveloppes.champs_de_charniere`) : tout champ **déclaré paramètre de charnière à
  sa définition** (`b5_main.champ_de_charniere`), et tout champ dont la valeur est une **structure** (dataclass, comme
  `Charniere`), parcourue récursivement. Une composante par champ, nommée comme lui : une structure donne tous ses
  champs déclarés ; une table par charnière donne un dictionnaire trié, sans les entrées qui valent le neutre déclaré
  du champ (congé 0, échelle 1 : même charnière qu'une entrée absente) ; un scalaire, sa valeur ; flottants à 1e-9.
  Aujourd'hui : `charniere`, `butee_flexion`, `butee_extension_deg`, `butee_pouce`, `conges_joues`,
  `echelles_charnieres` (le facteur d'échelle, § 15), `segments`. **Un champ de charnière ajouté demain entre sans
  toucher à l'empreinte.** Chaque composante a son SHA-256 (JSON canonique), ses valeurs sont gardées : le contrôle dit
  quelle composante et quel champ diffère.
- **Ce qui dit qu'un champ est un paramètre de charnière, sans la marque** : `champs_hors_empreinte` change chaque
  champ de `Parametres`, un à un (récursivement dans les structures ; une table vide reçoit une entrée), et regarde si
  la **forme d'une charnière dans son propre repère** change — chaque appel de `b5_main.charniere` rejoué avec `J` = 0
  et une base fixe (`signature_charnieres`) : une longueur ou un repère ne la change pas, une cote, une butée, un congé,
  une échelle oui. Si la forme change et que l'empreinte ne change pas, le champ est nommé. Le test
  `test_tout_champ_de_charniere_entre_dans_l_empreinte` exige la liste vide (et aucun champ que la sonde n'a pu
  changer).
- **Le test mord** (preuve) : `test_le_test_mord_sur_un_champ_non_declare` — un champ factice (sous-classe de
  `Parametres`, `jeu_factice`, qui décale les butées) **non déclaré** est nommé hors de l'empreinte ; **déclaré**, il y
  entre et la liste est vide. `test_l_empreinte_v1_avait_le_trou` : avec l'empreinte v1, le même contrôle nomme
  `butee_flexion`, `butee_extension_deg`, `butee_pouce`, `reductions_axes`, `segments` ; lancé tel quel avec la v1 à la
  place de la v2, `test_tout_champ_de_charniere_entre_dans_l_empreinte` **échoue** ; avec la v2, il passe.
  `test_structure_imbriquee_entre_d_office` : une structure imbriquée non marquée entre seule.
- **Ce qu'elle ne couvre pas** : les champs de `Parametres` qui ne changent la forme d'aucune charnière (longueur de la
  main, rayons des phalanges, paume, pouce, facteurs des doigts…), le code qui construit les pièces, la silhouette (son
  propre `bundle_sha256`), les autres modules.
- **Échec attendu, rattaché à FR3DV2-30** : le fichier publié n'a pas d'empreinte (et la forme de l'empreinte a changé,
  version 2 : un fichier tamponné en version 1 échouerait aussi). L'étape de build « FR3DV2-30 — 10 »
  écrit l'écart en ligne et n'échoue que si le contrôle **passe** ; le test
  `tests/test_empreinte_enveloppes.py::TestArtefactPublie` est `expectedFailure`, et `build.py` compte désormais un
  succès inattendu comme un échec. À la régénération d'`enveloppes.json`, retirer les deux marqueurs.
- **Le contrôle mord** : `TestControleMord` — un champ de `Charniere` faussé, les congés retirés (le cas réel), un hash
  altéré, une version différente, une passe surfacique périmée ou sans empreinte : chacun échoue ; l'empreinte juste
  passe.

## 13. La station des MCP : d'où vient l'écart gauche / droite (point 1, mesure seule)

**Constat de Pepper** (§ 7.1) : avec la définition du § 6.1, le côté gauche tient pour le majeur, l'annulaire et
l'auriculaire, le droit non, alors que B5 est symétrique et la silhouette l'est à 0,058 cm près (§ 2). Un écart de 0,2 à
0,4 cm entre les deux côtés vient de la mesure. **Aucune section n'a bougé pour ce point** : c'est une mesure (script
`fr3d/blender/sections_charnieres.py`, clé `station_mcp` de l'artefact ; test `TestStationMCP`).

### 13.1 Où tombe la station, et quel axe a servi

Les quatre lectures publiées, par MCP et par côté (`station_mcp.<côté>.mcp.<doigt>.<lecture>` : la station de `J`,
l'axe, l'angle avec les deux autres, le verdict avec B5 sans congé et avec B5 actuel) :
- **`base`** — la définition du § 6.1 : la droite `(B, a_B)`, `B` = premier centroïde de la branche, `a_B` = SVD des
  centroïdes de la branche à moins de 0,75 cm de `B` ;
- **`poignet_base`** — l'autre lecture du § 7.1 : `(B, W_c → B)` ;
- **`p1`** — la lecture corrigée (§ 13.3) ; **`p1_loin_ipp`** — sa variante, plans à plus de 0,5 cm de l'IPP.

| MCP | `B` G − D | séparation de la branche (géodésique G / D) | `σ_J − L` G / D | `a_B` : angle G / D | `a_B` contre l'axe de P1 (G / D) | `W_c → B` contre l'axe de P1 (G / D) |
|---|---:|---|---|---:|---|---|
| index | 0,070 | 11,50 / 11,50 | 3,61 / 3,45 | 0,84° | 7,7° / 6,6° | 6,2° / 6,4° |
| majeur | 0,056 | 11,50 / 11,50 | 2,98 / 2,91 | **7,09°** | 4,8° / 3,4° | 3,4° / 4,5° |
| annulaire | 0,040 | 11,25 / 11,25 | 3,35 / 3,39 | 2,83° | 7,8° / 9,7° | 4,9° / 4,6° |
| auriculaire | **0,272** | 10,00 / **10,25** | 3,38 / 3,70 | **8,02°** | P1 non lisible | P1 non lisible |

(cm ; la peau droite est le miroir de la gauche, dans le même repère : les différences G − D se lisent directement.)

### 13.2 La cause : l'axe `a_B`, lu sur les bandes géodésiques à la commissure, prolongé de 3 cm

Les suspects, un par un :
- **le sommet de base du doigt** (`B`) : symétrique à 0,04–0,07 cm pour l'index, le majeur et l'annulaire. Pour
  l'auriculaire, 0,27 cm : la branche droite se sépare **une bande géodésique plus loin** (10,25 contre 10,00 cm ; les
  bandes sont au pas de 0,25 cm, FR3DV2-26 § 8.2) ;
- **le recalage de la main** : `W_c` G − D 0,074 cm ; la radio-cubitale `e_v` 1,9° entre les côtés. Trop peu pour
  0,2 à 0,4 cm ;
- **la ligne médiane** et **la station choisie** : c'est là. `a_B` est la droite des 3–4 centroïdes des **bandes
  géodésiques depuis le poignet** (0,5 cm de large) des 0,75 premiers cm de la branche, c'est-à-dire à la commissure.
  Une bande géodésique n'y est pas une section du doigt : elle est coupée par la palmure. Cet axe s'écarte de **3,4 à
  9,7°** de l'axe de P1 lu sur la peau (§ 13.3), et **de 0,8 à 8,0° d'un côté à l'autre**. Prolongé de 2,9 à 3,7 cm sous
  la paume (`σ_J − L`), il déplace la station de **0,14 à 0,55 cm** entre G et D (tableau 13.4) : c'est l'écart.

### 13.3 La correction : l'axe de P1, lu sur des sections planes de la peau du doigt

La définition ne change pas (§ 6.1 : B5 au repos, l'axe du métacarpien est le prolongement de l'axe de P1). Ce qui
change, c'est **la lecture de l'axe de P1** sur la peau :
- aux stations `σ` de l'IPP (`σ_J` de l'IPP de B5) à la base de la branche, au pas de 0,10 cm, **section exacte** des
  triangles de la branche par le plan normal à l'axe courant ; on garde les **plans complets** (les 72 directions ont de
  la peau à 1,5 cm, § 1.6) et leur **centroïde d'aire** ; droite des moindres carrés des centroïdes ; on recommence avec
  cette droite (4 itérations depuis `a_B`) ;
- **station** : depuis le bout (§ 1.4), par le plan complet le plus proximal (`σ_ref`, son centroïde ramené sur la
  droite) : `P(ξ) = c_ref − (σ_J − ξ − σ_ref) · a_P1` ;
- **P1 est lisible** si ses plans complets couvrent au moins 0,75 cm (la fenêtre de l'ancienne lecture,
  `ETENDUE_MIN_P1_CM`) ; sinon c'est dit, et la MCP n'a pas de verdict dans cette lecture.

**Ce qu'elle donne** (`station_mcp.<côté>.axes_p1`) : la peau de P1 est droite (résidu des centroïdes à la droite
≤ 0,012 cm), la lecture converge (dernière itération ≤ 0,004°). Plans complets : index 1,0 / 1,1 cm (G / D), majeur
1,5 / 1,6, annulaire 1,2 / 1,1. **Auriculaire : 0,3 / 0,1 cm — P1 n'est pas lisible** : la branche de peau commence
0,66 cm (G) et 0,34 cm (D) avant l'IPP de B5, P1 est sous la palmure. (La peau des doigts est fléchie de 20 à 24° à
l'IPP : l'axe de P2 n'est pas celui de P1, il ne peut pas le remplacer.) La variante loin de l'IPP n'est lisible que pour
le majeur (1,0 / 1,1 cm) : son axe est à 1,0° de l'axe `p1` (G et D), et le majeur tient contre la peau (−0,26 /
−0,23) ; son jeu aux voisines dépend alors de la lecture qui pose l'index et l'annulaire (non lisibles dans cette
variante) : 0,28 / 0,19 cm à l'annulaire posé par `base` (D : 0,021 d'excès), 0,64 / 0,71 posé par `poignet_base`.

### 13.4 L'écart G − D, avant et après

| MCP | station G − D, `base` | dont radio-cubital | excès G − D, `base` | station G − D, `p1` | dont radio-cubital | excès G − D, `p1` | axes G / D, `p1` |
|---|---:|---:|---:|---:|---:|---:|---:|
| index | 0,143 | −0,003 | 0,043 | 0,121 | 0,039 | **−0,034** | 0,48° |
| majeur | **0,391** | −0,133 | **−0,341** | 0,081 | 0,074 | **−0,035** | 0,97° |
| annulaire | 0,195 | 0,173 | **−0,314** | 0,090 | 0,059 | **0,001** | 0,69° |
| auriculaire | **0,552** | −0,517 | **−0,348** | — | — | P1 non lisible | — |

(cm ; excès avec B5 actuel, congé compris ; `station_mcp.ecart_G_D`.) **Avec la lecture corrigée, l'écart d'excès G − D
tombe sous l'asymétrie miroir de la silhouette (0,058 cm) pour les trois MCP lisibles** ; la seconde lecture
(`poignet_base`) est symétrique elle aussi (0,009 à 0,074 cm), mais elle suppose un métacarpien qui pointe vers le
centre du poignet, à 3,4–6,4° de l'axe de P1 : ce n'est pas la définition.

### 13.5 Le verdict des huit MCP, avec la définition corrigée

Excès `E` (§ 6.1, marge 0,21), B5 actuel (congé de 0,20 cm) ; entre parenthèses, B5 sans congé (comparable au § 7.1).

| MCP | G | D | tient ? | où | jeu à la voisine (G / D) | station ± 0,3 cm (G ; D) |
|---|---:|---:|---|---|---|---|
| index | 0,012 (0,074) | 0,046 (0,110) | **non** (G dans le bruit) | diagonal dorsal, peau | majeur 0,93 / 0,86 | −0,018 / 0,048 ; 0,005 / 0,070 — **G change** |
| majeur | −0,331 (−0,302) | −0,296 (−0,272) | **oui** | diagonal dorsal, peau | annulaire 0,89 / 0,89 ; index 0,94 / 0,86 | −0,28 / −0,34 ; −0,28 / −0,27 |
| annulaire | 0,090 (0,128) | 0,089 (0,127) | **non** | diagonal dorsal, peau | majeur 0,90 / 0,90 | 0,100 / sans peau ; 0,088 / sans peau |
| auriculaire | — | — | **non concluant** : P1 non lisible | | | |

- **Majeur et annulaire ne s'interpénètrent plus** : jeu 0,89–0,90 cm des deux côtés (définition : 0,34 G, 0 D).
- **Index** : il ne tient pas, de peu (0,012 G, dans le bruit de 0,04 ; 0,046 D) — à 0,3 cm vers le bout, le gauche
  tient. Il ne coince plus par le bord radial à 0,4–0,5 cm comme avec la définition : **0,01 à 0,05 cm**.
- **Annulaire** : il ne tient pas, **à l'identique des deux côtés** (0,090 / 0,089) ; 0,3 cm plus profond dans la paume,
  une face (dorsale ou palmaire) n'a plus de peau à 1,5 cm (§ 6.1 : sans peau exploitable).
- **Auriculaire, non concluant**, avec les chiffres des deux lectures qui restent : `base` −0,084 (G) / **0,264** (D) ;
  `poignet_base` −0,198 / −0,124. La peau ne fixe pas l'axe de son P1 (§ 13.3) ; son `B` diffère d'une bande
  géodésique d'un côté à l'autre (§ 13.2). L'annulaire, sa voisine, est jugé avec l'auriculaire posé par chacune des
  deux lectures : même excès (le terme est la peau, jeu à l'auriculaire 0,18–0,82 cm).
- **Rien n'est réduit** pour les MCP, et pas l'index : ce résultat est celui qu'attendait sa réduction (décision de
  Pepper).

## 14. La réduction dans les axes des IPP et de l'IP du pouce (point 2)

**Décision de Pepper** : pour chaque IPP et l'IP du pouce, retirer sur `k` et sur `e_w` ce qui dépasse dans les axes —
la colonne « limite ronde » du § 8.5 —, **maximum des deux côtés, arrondi au 0,01 cm supérieur**, pour que gauche et
droite restent identiques. Ni l'axe de flexion, ni une butée, ni une longueur, ni une amplitude ne bougent ; ni une
MCP, ni une IPD.

### 14.1 L'IPP de l'auriculaire, mesurée exactement

Elle n'avait qu'une borne basse (§ 7.2 : ≥ 0,181 / ≥ 0,178 en section ronde). Mesure exacte par la règle de la
commissure (§ 6.2, orientation des doigts longs : la radio-cubitale), clé `reduction_axes.<côté>.auriculaire_ipp` :

| | G | D |
|---|---:|---:|
| excès, B5 au congé | **0,3161** | **0,3149** |
| limite ronde (la valeur de la règle) | **0,1807** | **0,1779** |
| point critique (ronde) | plan complet, θ 120°, rayon 0,600 / peau 0,629 | plan complet, θ 120°, rayon 0,600 / peau 0,632 |
| plans dans la commissure | 11 | 16 |
| pire côté libre / côté palmé (ronde) | 0,136 / 0,087 | 0,136 / 0,134 |

**La borne basse était l'excès exact** : le point critique est sur un plan complet, les plans de la commissure ne
coincent pas (comme pour l'IP du pouce, § 7.2). Le chiffre de la doc ne change donc pas : 0,181 / 0,178 (≥ devient =).

### 14.2 La règle, et les valeurs

Écrite une fois : `fr3d.checks.sections_charnieres.reduction_depuis_limite_ronde` ; portée par
`b5_main.Parametres.reductions_axes` (un paramètre par charnière, valeur, origine et règle d'arrondi écrites à côté) ;
relue par `test_reductions_retenues` contre l'artefact (`reduction_axes.selection`).

| charnière | limite ronde G | limite ronde D | **réduction** (règle) | lecture de Pepper | appliquée ? |
|---|---:|---:|---:|---:|---|
| index IPP | 0,0544 | 0,0540 | **0,06** | 0,06 | oui |
| majeur IPP | 0,0368 | 0,0388 | **0,04** | 0,04 | oui |
| annulaire IPP | 0,0890 | 0,0858 | **0,09** | 0,09 | oui |
| auriculaire IPP | 0,1807 | 0,1779 | **0,19** | (borne ≥ 0,181) | **non — § 14.4** |
| pouce IP | 0,0456 | 0,0479 | **0,05** | 0,05 | oui |

### 14.3 Ce que la réduction retire, et ce qu'elle ne touche pas

De la même valeur `v`, dans `b5_main.charniere` / `joue` :
- **sur `k`** : la face extérieure des joues passe de `j1` = 0,55 à 0,55 − `v` (la joue s'amincit de `v`, sa face
  intérieure contre le tenon ne bouge pas), le bout de l'axe de 0,60 à 0,60 − `v`, le pont s'arrête aux joues ;
- **sur `e_w`** : le rayon des joues et le bout des becs passent de `distance_pont` = 0,63 à 0,63 − `v` ;
- **le congé** des joues reste le congé maximal : plafonné à l'épaisseur de joue restante (`conge_effectif`, § 8.2) —
  0,14 (index), 0,16 (majeur), 0,11 (annulaire), 0,15 (pouce) ;
- **ne bougent pas** : l'axe de flexion (`J`, `k`), le pont (position `distance_pont`, rayon) — donc l'angle des becs
  et les **butées** —, le tenon, les jeux, les longueurs, les amplitudes, les MCP, les IPD (tests
  `TestReductionAxes`, `B5.controles_propres`).

**Ce que « sur `e_w` » ne peut pas faire tout à fait** : dans le plan `x_k = 0` (θ = 90 / 270°) il n'y a pas de joue,
seulement les becs, inclinés (37,6° et 137,6° depuis l'axe du doigt pour l'IPP) : raccourcir le bec de `v` ne retire
que `v · sin` de son étendue sur `e_w`. Retirer `v` exactement sur `e_w` demanderait de raccourcir les becs de
`v / sin φ` : pour l'annulaire (0,09 / 0,674 = 0,134 cm), le bout du bec tomberait à 0,496 cm, **sous le contact bec /
pont (0,5025 cm)** — la butée disparaîtrait. Ce n'est donc pas fait : la réduction sur `e_w` est celle du rayon (0,63 −
`v`), et la réduction effective est publiée (§ 14.5).

### 14.4 L'IPP de l'auriculaire : la règle donne 0,19 cm, qui supprime la butée — non appliquée

À 0,19 cm, le bout des becs passerait à 0,44 cm, **en deçà du contact bec / pont (0,5025 cm)** : le bec n'atteindrait
plus le pont, **l'IPP de l'auriculaire n'aurait plus de butée de flexion** ; et la joue ne garderait que 0,01 cm
d'épaisseur. Toucher une butée est exclu : **la réduction n'est pas appliquée**, l'IPP de l'auriculaire reste au congé
de 0,20 cm (excès 0,316 / 0,315). La plus grande réduction qui garde le bec sur le pont est 0,1275 cm (0,63 − 0,5025),
sous ce que demande la règle. **À la décision de Pepper** (le dessin de la butée, ou la marge, ou l'auriculaire
lui-même).

### 14.5 Après la réduction (B5 actuel)

Calcul : `fr3d/blender/sections_charnieres.py`, clé `reduction_axes.<côté>.<charnière>` (`avant` = B5 au congé, sans
réduction, le § 8.5 ; `apres` = B5 actuel ; `*_section_ronde` ; `rayons_axes_avant / apres` : plus grande étendue
sur `k`, sur `e_w` et en diagonale sur la tranche). Les clés des §§ 4 à 13 sont recalculées **à l'identique** (leur
B5 est celui d'avant la réduction : `params_sans_reduction`).

| charnière | `v` | sur `k` | sur `e_w` | diagonale | excès avant (G / D) | **excès après** (G / D) | limite ronde après (G / D) | tient ? |
|---|---:|---|---|---|---|---|---|---|
| index IPP | 0,06 | 0,60 → 0,54 | 0,483 → 0,438 | 0,753 → 0,693 | 0,190 / 0,191 | **0,127 / 0,132** | −0,006 / −0,006 | non |
| majeur IPP | 0,04 | 0,60 → 0,56 | 0,483 → 0,458 | 0,753 → 0,713 | 0,138 / 0,127 | **0,098 / 0,086** | −0,003 / −0,001 | non |
| annulaire IPP | 0,09 | 0,60 → 0,51 | 0,483 → 0,438 | 0,753 → 0,663 | 0,191 / 0,175 | **0,101 / 0,085** | −0,001 / −0,004 | non |
| auriculaire IPP | — (non appliquée) | 0,60 | 0,483 | 0,753 | 0,316 / 0,315 | **0,316 / 0,315** | 0,181 / 0,178 | non |
| pouce IP | 0,05 | 0,60 → 0,55 | 0,589 → 0,558 | 0,753 → 0,704 | 0,131 / 0,135 | **0,082 / 0,086** | **0,015 / 0,020** | non |

(cm, marge 0,21.) Ce que ça dit :
- **Sur `k`, la réduction est exacte** (0,60 → 0,60 − `v`) ; la tranche se termine à 0,63 − `v`.
- **La limite ronde est résorbée aux trois IPP réduites** (−0,001 à −0,006) : ce qui dépassait dans les axes est
  retiré. **Pas à l'IP du pouce** (0,015 / 0,020) : son point critique en section ronde est **palmaire** (θ 90°, sur
  `e_w`), là où les becs ne rendent que `v · sin φ` (0,031 sur 0,05 ; § 14.3).
- **Aucune ne tient pour autant** : il reste **0,085 à 0,132 cm**, en diagonale (θ 225–310°), sur le quart de cercle du
  congé et l'arête intérieure des joues (rayon 0,65 à 0,71) — c'est le coin de la section, plus l'axe. La réduction
  retire 0,04 à 0,09 cm d'excès (≈ `v`). Une section entièrement ronde tiendrait désormais, de justesse, aux trois IPP
  réduites (limite ronde ≤ 0) : ce qui reste à décider est le coin des joues (§ 8.2 : le rendre rond, c'est réduire la
  joue dans le plan de flexion).

**`mesures_b5.json`** rejoué (`fr3d/blender/scene_mains.py`, le build l'exige : les paramètres de B5 ont changé) et
`degagements.json` régénéré : **seuls bougent, en hausse**, des jeux où la réduction retire de la matière — jeu
main–cuisse au repos 5,0191 → **5,0691 cm** (G = D) ; dégagements aux butées : IPP index 0,85 → 0,89, majeur 0,85 →
0,91, auriculaire 0,9242 → 1,012 (flexion), 0,60 → 0,69 (extension) ; MCP index et majeur en extension 0,55 → 0,60,
annulaire 0,60 → 0,607, auriculaire 0,60 → 0,69 ; IPD auriculaire 0,9106 → 1,0003 ; IP du pouce 2,41 → 2,45 ; pouce
MCP en extension / corps 5,0349 → 5,0849 ; des paires critiques passent d'un axe d'IPP à une pièce d'IPD. **Aucun
angle de butée, aucune amplitude ne change** ; le contact attendu et documenté du majeur contre la cuisse à sa butée
MCP (FR3DV2-29 passe 4) est inchangé. `enveloppes.json` n'est pas régénéré (consigne) ; son contrôle d'empreinte
(§ 12) ne couvre pas `reductions_axes` (§ 14.7).

### 14.6 Le pincement, recontrôlé

Recalculé comme l'étape « B5 5. » du build (`fr3d.checks.main.resoudre_pince`, côté gauche, aux trois longueurs de
main), avant et après la réduction : **identique au bit près** — face à face **86,83 / 84,64 / 82,56°** (× 0,9 / 1,0 /
1,1), marge de la CMC en abduction **5,00°**, résidu ≤ 2·10⁻⁶ cm, bouts à 0,05 cm, dans les butées, **aucune
interpénétration** (relue sur les pièces réduites). La réduction ne fait pas sortir la pince du domaine.

### 14.7 Ce qui attend la décision de Pepper

1. **Les IPD** (non touchées, comme demandé) : 0,25 à 0,38 cm de limite ronde (§ 8.5), **dans le plan de flexion** (bec
   / pont, 0,62) — la même règle leur demanderait 0,26 à 0,38 cm, **au-delà des 0,1275 cm** qui gardent le bec sur le
   pont : la réduction dans les axes ne peut pas s'appliquer aux IPD sans redessiner la butée.
2. **L'IPP de l'auriculaire** (§ 14.4) : 0,19 cm demandés, 0,1275 cm possibles sans toucher la butée.
3. **Le coin des joues** : les quatre charnières réduites ne tiennent toujours pas (0,08 à 0,13 cm, en diagonale) ;
   en section ronde, les trois IPP tiendraient, pas l'IP du pouce (0,015 / 0,020).
4. **L'IP du pouce sur `e_w`** : 0,031 cm retirés sur 0,05 demandés (inclinaison des becs, § 14.3).
5. **L'empreinte d'`enveloppes.json`** (§ 12, autre session) ne couvre pas `Parametres.reductions_axes` : à y ajouter,
   sinon un `enveloppes.json` calculé sans la réduction passerait le contrôle. Non touché ici (consigne). — **Fermé**
   par l'empreinte générique (§ 12, version 2).

### 14.8 Voie abandonnée : la réduction est retirée (décision de Pepper)

**Le rabotage des axes ne marche pas**, et il est retiré de B5 (`Parametres.reductions_axes`, `reduction_axe`,
`conge_effectif`, l'argument `reduction` de `charniere` et de `joue`, son contrôle dans `controles_propres`). Les
commits `3c04730` et `bf5eb07` restent dans l'histoire ; ce paragraphe dit pourquoi la voie s'arrête.

- **Le coin de joue, qu'il ne règle pas** : après réduction, les quatre charnières dépassent encore de 0,085 à
  0,132 cm, **en diagonale** (θ 225–310°, quart de cercle du congé et arête intérieure des joues, § 14.5). Retirer
  dans les axes n'enlève presque rien au coin.
- **Le bec qui bute sur le pont** : le bec touche le pont à `distance_pont · cos(angle_bec)` = **0,5025 cm** de l'axe.
  Raccourcir les becs de plus de 0,1275 cm **supprime la butée** : l'IPP de l'auriculaire (0,19 demandés) ne pouvait
  pas être réduite (§ 14.4), les IPD (0,26 à 0,38) non plus (§ 14.7).
- **La butée qui disparaîtrait** : même raison, vue de la butée — toute réduction qui l'atteint est interdite.
- **`e_w` réduit partiellement** : sur `e_w`, les becs sont inclinés (37,6° et 137,6° depuis l'axe du doigt à l'IPP) ;
  les raccourcir de `v` ne retire que `v · sin φ` — à l'IP du pouce, 0,031 cm sur 0,05 (§ 14.3), d'où sa limite ronde
  qui reste positive (0,015 / 0,020).
- **Le fond** : un seul dessin de charnière pour des doigts qui ne sont pas les mêmes. On ne rogne pas une charnière,
  on la met **à l'échelle de son doigt** (§ 15).

**Ce qui est revenu** : les quatre charnières (IPP de l'index, du majeur, de l'annulaire, IP du pouce) ont leurs cotes
d'avant le point 2. Vérifié : les 126 pièces de B5 de chaque côté sont **identiques, sommet pour sommet**, à celles de
`ad4da02` (le commit qui précède `3c04730`) ; le pincement est relu (§ 15.4). Les chiffres du § 14 sont gardés dans
l'artefact (`reduction_axes`, **figés**, avec leur statut `SC.VOIE_ABANDONNEE_14`, relus par
`test_reduction_figee_relue`) : le script ne les recalcule plus.

## 15. Une charnière à l'échelle de son doigt (décision de Pepper)

**Décision** : le rabotage des axes (§ 14) ne marche pas — il bute sur le coin de joue, sur la butée des becs et sur les
becs inclinés du pouce ; le dessin de charnière est unique alors que les doigts ne le sont pas. Donc **une charnière à
l'échelle de son doigt, pas une charnière rognée**.

**Anomalies, en tête** : **cinq charnières passent sous le plancher de 0,10 cm** et ne sont **pas** mises à l'échelle —
les quatre IPD (`s` 0,51 / 0,53 / 0,45 / 0,33, paroi du tenon 0,087 / 0,090 / 0,077 / 0,056 cm, § 15.3) et l'IPP de
l'auriculaire (`s` 0,57, 0,097 cm, § 15.2). **Le pincement ne sort jamais du domaine** (86,83 / 84,64 / 82,56°, marge
5,00°, à chaque famille, § 15.5). Appliqués : IPP index 0,74, majeur 0,81, annulaire 0,74, IP du pouce 0,82, MCP
annulaire 0,87 et auriculaire 0,87 (provisoire).

**Le paramètre** : `b5_main.Parametres.echelles_charnieres` — un facteur `s` par charnière (`<doigt>_<articulation>`,
le même à gauche et à droite ; absent = 1), lu par `Parametres.echelle_charniere(nom)`. Déclaré paramètre de charnière
(`champ_de_charniere`, neutre 1) : il entre dans l'empreinte d'`enveloppes.json` par construction (§ 12).

### 15.1 La règle

- **Ce que `s` fait** (`b5_main.charniere(..., echelle=s)`, `Charniere.a_l_echelle`) : une **homothétie de rapport `s`
  centrée sur `J`** appliquée à **toutes** les pièces de la charnière — axe, jeux (radial, axial), tenon, joues, congé
  des joues, pont, becs (rayon, retrait sous le tenon). Les attaches des phalanges suivent : la phalange proximale
  s'arrête au centre du pont (`J − dp·s`), la distale entre dans le tenon (`J + (rayon_tenon − 0,02)·s`).
- **Ce qui ne bouge pas** : `J`, `k`, le plan de flexion (donc **l'axe de flexion**), les centres des articulations
  (donc **les longueurs des phalanges**), les rayons des phalanges, la paume ; les **angles des becs** (`butée +
  angle_bec` ; `angle_bec = asin((rayon_pont + rayon_bec) / distance_pont)` est un rapport de longueurs, invariant par
  homothétie) — donc **les butées** et **les amplitudes**, par construction ; et vérifiées à la mesure, butée par
  butée, des deux côtés (§ 15.4). Vérifié aussi : sommets de la charnière à l'échelle, ramenés par `1/s` autour de `J`,
  sur ceux de la charnière dessinée à 4·10⁻¹⁴ cm près (`TestEchelle`).
- **La valeur de `s`** (`fr3d/blender/echelle_charnieres.py`, clé `echelle.<famille>` de l'artefact) : le **plus grand
  `s`, le même des deux côtés, qui donne au moins la marge (0,21 cm) dans toutes les directions θ** — l'excès
  `E(s) ≤ 0` des deux côtés, avec la règle de mesure de la charnière (§ 2 ; MCP : § 6.1 avec la station du § 13 ;
  commissure : § 6.2). Estimation de départ publiée (`1 − E / rayon` au point critique) ; **le verdict est la mesure** :
  dichotomie sur `s` au 0,001 dans [0,30 ; 1], puis **arrondi au 0,01 inférieur** (règle écrite une fois :
  `SC.echelle_retenue`), puis `E(s retenu) ≤ 0` relu des deux côtés, et `E > 0` à chaque pas de 0,01 au-dessus
  (`grille_au_dessus`, `monotone_au_dessus`).
- **Garde-fou inchangé : aucune pièce sous 0,10 cm** (`B5.PLANCHER_EPAISSEUR_CM`, `B5.epaisseurs_pieces`) — joue,
  paroi du tenon, largeur du tenon, diamètres de l'axe, du pont, des becs. La plus mince est la **paroi du tenon**
  (0,30 − 0,10 − 0,03 = 0,17 cm à `s` = 1) : le plancher est atteint à **`s` = 0,10 / 0,17 = 0,588**. Une charnière qui
  demande moins est **publiée avec son chiffre et non appliquée**. Le diamètre d'axe qui en résulte (0,20·`s`) est
  publié. `B5.controles_propres` refuse aussi une phalange distale aussi large que l'écart des joues à l'échelle
  (`j0·s`).
- **Après chaque famille**, le pincement est recontrôlé (résolveur du build, trois longueurs) ; hors du domaine, on
  s'arrête, sans compenser sur une butée.

### 15.2 Famille IPP et IP du pouce (étape 3)

Clé `echelle.ipp` (B5 au départ : aucune échelle ; marge 0,21 ; 96 s). Excès en cm, G / D.

| charnière | estimation (G / D) | `s*` (0,001) | **`s` retenu** | excès à `s` = 1 | **excès à `s`** | où (à `s`) | épaisseur min. (pièce) | diamètre d'axe | tient ? |
|---|---|---:|---:|---|---|---|---:|---:|---|
| index IPP | 0,742 / 0,746 | 0,746 | **0,74** | 0,190 / 0,191 | **−0,006 / −0,005** | diagonal dorsal | 0,126 (paroi du tenon) | 0,148 | **oui** |
| majeur IPP | 0,816 / 0,828 | 0,817 | **0,81** | 0,138 / 0,127 | **−0,006 / −0,015** | diagonal dorsal | 0,138 | 0,162 | **oui** |
| annulaire IPP | 0,742 / 0,764 | 0,748 | **0,74** | 0,191 / 0,175 | **−0,006 / −0,025** | diagonal dorsal | 0,126 | 0,148 | **oui** |
| auriculaire IPP | 0,577 / 0,578 | 0,576 | (0,57) | 0,316 / 0,315 | (−0,005 / −0,006) | diagonal palmaire | **0,097 < 0,10** | (0,114) | **non appliquée : sous le plancher** |
| pouce IP | 0,825 / 0,820 | 0,820 | **0,82** | 0,131 / 0,135 | **−0,004 / −0,000** | diagonal dorsal | 0,139 | 0,164 | **oui** |

- **Vérification de la règle** : à chaque `s` retenu, l'excès est ≤ 0 des deux côtés, et il est > 0 à **chaque** pas
  de 0,01 au-dessus jusqu'à 1 (`monotone_au_dessus` vrai pour les cinq) : `s` est bien le plus grand au 0,01.
  L'excès à `s` = 1 relu par ce script est celui du § 8.5 au 1e-4 près (même règle, même peau).
- **L'IP du pouce** tient à 0,0003 cm du côté droit : la règle d'arrondi le garantit (0,82 = `s*`), la mesure le
  confirme ; à 0,83, 0,007 d'excès.
- **L'IPP de l'auriculaire** (anomalie) : il lui faudrait `s` = 0,57 (`s*` 0,576) ; la paroi du tenon tomberait à
  **0,097 cm**, sous le plancher de 0,10 (atteint à 0,588). **Non appliquée** ; elle garde la charnière dessinée
  (excès 0,316 / 0,315). Présentée à Pepper (§ 15.6).
- **Ce qui serre ailleurs** (publié, pas un critère de Pepper) : la phalange distale passe entre les joues depuis le
  tenon ; à 0,74, l'écart des joues (`j0·s` = 0,259) ne laisse que **0,009 cm** à P2 (rayon 0,25) — la paroi
  intérieure des joues est à 0,009 cm de la phalange, sans contact (contrôle `controles_propres`, butées mesurées).
- **Butées, à la mesure** (`fr3d.checks.main.mesurer_butee`, comme l'étape « B5 3. » du build, L et R, flexion et
  extension) : les **56 butées identiques** à celles de l'étape 2, et les **mêmes paires au contact** (bec / pont) —
  l'invariance par construction est confirmée butée par butée. Poing identique ; interpénétrations (repos, coins de la
  CMC, poing, pince) : aucune ; `controles_propres` L / R : vides.
- **Pincement** après la famille : **86,83 / 84,64 / 82,56°** (× 0,9 / 1,0 / 1,1), marge CMC **5,00°**, résidu
  ≤ 2·10⁻⁶ cm, dans les butées : **dans le domaine**, inchangé.

### 15.3 Les quatre IPD (étape 4) — toutes sous le plancher : arrêt, rien n'est appliqué

Clé `echelle.ipd` (B5 au départ : la famille IPP du § 15.2 ; 126 s). **Les quatre IPD demandent un `s` qui fait passer
la paroi du tenon sous 0,10 cm** : conformément à la consigne, **aucune n'est mise à l'échelle**, pas même
partiellement ; elles gardent la charnière dessinée.

| charnière | `s*` (0,001) | `s` (règle) | excès à `s` = 1 (G / D) | excès à `s` (G / D) | où | **épaisseur min. à `s`** (paroi du tenon) | diamètre d'axe à `s` | excès au plancher, `s` = 0,59 (pire côté) |
|---|---:|---:|---|---|---|---:|---:|---:|
| index IPD | 0,510 | 0,51 | 0,366 / 0,362 | −0,000 / −0,005 | diagonal palmaire | **0,087** | 0,102 | 0,060 |
| majeur IPD | 0,538 | 0,53 | 0,336 / 0,347 | −0,017 / −0,006 | diagonal dorsal | **0,090** | 0,106 | 0,039 |
| annulaire IPD | 0,455 | 0,45 | 0,409 / 0,408 | −0,004 / −0,006 | diagonal dorsal | **0,077** | 0,090 | 0,101 |
| auriculaire IPD | 0,339 | 0,33 | 0,478 / 0,495 | −0,022 / −0,007 | diagonal palmaire | **0,056** | 0,066 | 0,188 |

(cm, marge 0,21 ; plancher atteint à `s` = 0,588.) Ce que ça dit :
- **Aucune IPD ne tient sans casser le plancher**, et il ne s'en faut pas de peu : au plancher (`s` = 0,59), il reste
  0,04 (majeur) à 0,19 cm (auriculaire) d'excès. L'auriculaire demanderait une charnière au tiers.
- **Autre limite, au-delà du plancher** : P3 (rayon 0,22) passe entre les joues depuis le tenon ; l'écart des joues
  (`j0·s` = 0,35·`s`) lui serait inférieur pour tout `s` < 0,63 — aux `s` demandés (0,33 à 0,53), la phalange
  traverserait les joues. Une IPD à l'échelle demanderait donc aussi une phalange plus fine près de l'articulation.
- **Pincement** : B5 n'a pas bougé à cette étape (252 pièces identiques à l'étape 3) : il reste **86,83 / 84,64 /
  82,56°**, marge 5,00°.
- **À la décision de Pepper** (§ 15.6) : la marge des IPD, ou un plancher plus bas, ou un autre dessin de charnière pour
  les IPD (la paroi du tenon est la pièce qui limite).

### 15.4 MCP : l'annulaire, et l'auriculaire par provision (étape 5)

Clé `echelle.mcp` (B5 au départ : la famille IPP ; 41 s). Règle de mesure : § 6.1 avec la station lue sur l'axe de P1
(§ 13) ; la voisine dont P1 n'est pas lisible (l'auriculaire) est posée par les deux autres lectures (`base`,
`poignet_base`) et l'excès retenu est **le pire des deux** ; l'auriculaire reçoit le même `s` pendant la recherche
(`lies`), puisqu'il le recevra.

| MCP | décision | `s` | excès à `s` = 1 (G / D) | excès à `s` (G / D) | terme / où | jeu à l'auriculaire (G / D, pire lecture) | épaisseur min. | diamètre d'axe |
|---|---|---:|---|---|---|---|---:|---:|
| index | **tient à 0,012 cm, accepté par Pepper comme dans le bruit** — non touchée | 1 | 0,012 / 0,046 | — | peau, diagonal dorsal | — | 0,17 | 0,20 |
| majeur | tient — rien à faire | 1 | −0,331 / −0,296 | — | peau | — | 0,17 | 0,20 |
| annulaire | même règle d'échelle : `s*` 0,876 | **0,87** | 0,0895 / 0,0886 | **−0,0045 / −0,0054** | peau, diagonal dorsal (θ 300°) | 0,393 / 0,832 (à `s` = 1 : 0,204 / 0,648) | 0,148 | 0,174 |
| auriculaire | **PROVISOIRE : le facteur de l'annulaire** | **0,87** | non lisible | non lisible | — | — | 0,148 | 0,174 |

- **Annulaire** : 0,87 tient des deux côtés, et 0,88 ne tient plus (0,003) ; la grille au-dessus est monotone. Son
  terme de voisine à l'auriculaire, qui frôlait la marge à gauche avec la lecture `base` (jeu 0,204 < 0,21, excès
  0,006), passe à **0,393** avec les deux MCP à 0,87.
- **Auriculaire, provisoire, et pourquoi** : sa peau n'est **pas lisible sous la commissure** (P1 sous la palmure,
  0,3 / 0,1 cm de plans complets, § 13.3) : aucun excès ne peut être mesuré, donc aucun `s` propre. Il reçoit **le
  facteur de son voisin**, l'annulaire : **un doigt plus fin ne peut pas exiger une charnière plus grande**. Ce n'est
  pas une mesure ; à remplacer par la sienne quand la peau de son P1 sera lisible.
- **Index** : non réduit (consigne), son excès de 0,012 cm est accepté comme dans le bruit (0,04, § 1.3) ; documenté.
- **Butées, à la mesure**, avec les deux MCP à 0,87 : les 56 butées (L + R, flexion et extension) **identiques** à
  celles de l'étape 2, mêmes paires au contact (bec / pont) ; poing identique ; aucune interpénétration ;
  `controles_propres` vides (P1, rayon 0,28, contre l'écart des joues 0,35 × 0,87 = 0,3045 : 0,025 cm de jeu).

### 15.5 Le pincement, famille par famille

Résolveur du build (`fr3d.checks.main.resoudre_pince`, côté gauche, longueur × 0,9 / 1,0 / 1,1), relu après chaque
étape, avec la mise en butée et les interpénétrations de la pose :

| après | face à face (× 0,9 / 1,0 / 1,1) | marge CMC min. | résidu max. | butées (56) | erreurs |
|---|---|---:|---:|---|---:|
| étape 2 (rabotage annulé) | 86,83 / 84,64 / 82,56° | 5,00° | 2·10⁻⁶ cm | référence | 0 |
| étape 3 (IPP, IP du pouce) | 86,83 / 84,64 / 82,56° | 5,00° | 2·10⁻⁶ cm | identiques | 0 |
| étape 4 (IPD : rien appliqué) | inchangé (B5 identique) | 5,00° | — | — | — |
| étape 5 (MCP annulaire, auriculaire) | 86,83 / 84,64 / 82,56° | 5,00° | 2·10⁻⁶ cm | identiques | 0 |

**Le pincement reste dans le domaine à chaque famille** ; aucune butée n'a bougé (et aucune n'a été touchée pour le
garder).

### 15.6 Ce qui reste pour Pepper

1. **Les quatre IPD** (§ 15.3) : `s` 0,51 / 0,53 / 0,45 / 0,33, toutes sous le plancher (paroi du tenon 0,056 à
   0,090 cm) ; au plancher, il reste 0,04 à 0,19 cm d'excès. À décider : la marge aux IPD, un plancher plus bas, ou un
   autre dessin pour les IPD (paroi du tenon, et P3 qui traverserait les joues pour `s` < 0,63).
2. **L'IPP de l'auriculaire** (§ 15.2) : `s` 0,57, juste sous le plancher (0,097 cm ; le plancher est à 0,588, où il
   reste 0,010 cm d'excès). Elle garde la charnière dessinée (0,316 / 0,315 d'excès).

   **Suite (§§ 16 et 17) : les points 1 et 2 sont réglés par la charnière compacte** (un autre dessin, pas une
   échelle) — les cinq charnières tiennent la marge, pièces au plancher.
3. **L'auriculaire MCP** est **provisoire** (§ 15.4) : le facteur de l'annulaire, faute de peau lisible.
4. **`enveloppes.json`** : à régénérer, en dernier, en session séparée (consigne) ; son contrôle d'empreinte est
   générique (§ 12) et reste en échec attendu jusque-là — retirer alors les deux marqueurs.
5. **Les jeux serrés que l'échelle crée** (pas des critères, publiés) : P2 à 0,009 cm des joues aux IPP de l'index et
   de l'annulaire (0,74). Réponse au § 15.7 : point surveillé, accepté. **Réglé au § 18** (jeu minimal 0,03 cm,
   méplat latéral de 0,021 cm sur P2).

### 15.7 Point surveillé : le jeu de 0,009 cm entre P2 et les joues (IPP de l'index et de l'annulaire, point 4)

**Ce qu'il est.** P2 (la phalange moyenne, cylindre de rayon 0,25 cm, os distal de l'IPP) part du tenon et passe
**entre les deux joues** de l'IPP (pièces de P1). Le jeu est la distance, le long de l'axe de flexion, entre la surface
de P2 et la face intérieure de chaque joue (`|z| = j0`). Il ne dépend pas de l'angle : P2 tourne autour de l'axe,
parallèle aux faces des joues.

**Mesuré, pas raisonné** (distance des maillages, `fr3d.checks.distances.distance_min`, des deux côtés, les deux joues,
`test_jeu_p2_joues_point_surveille`) :

| charnière | à taille pleine (`s` = 1) | après échelle (`s` = 0,74) |
|---|---:|---:|
| index IPP | 0,1000 cm | **0,0090 cm** |
| annulaire IPP | 0,1000 cm | **0,0090 cm** |

(identique à gauche et à droite, à la joue `c` et à la joue `r` ; = `j0·s − 0,25` : 0,35 − 0,25 et 0,259 − 0,25.)
**Le jeu existait à taille pleine (0,10 cm) ; l'échelle l'a réduit (× 0,09), elle ne l'a pas créé** : le rayon de P2
ne suit pas l'homothétie (c'est une phalange, pas une pièce de la charnière), l'écart des joues la suit.

**Y a-t-il un jeu minimal défini dans le projet ?** Non. Ce qui existe :
- `fr3d.checks.main.PLANCHER_CM` = 0,001 cm : le seuil sous lequel une distance **compte comme un contact** (précision
  float32 de Blender) — un seuil de détection, pas un jeu de conception. 0,009 cm est au-dessus (× 9) ;
- `B5.controles_propres` : `jeu_radial` de la charnière > 2 × la flèche de corde (l'axe et son alésage sont des
  polygones) — une règle propre à l'axe ; ici la face de la joue est plane, la flèche ne s'applique pas ;
- les jeux de la charnière (`jeu_radial` 0,03, `jeu_axial` 0,05) sont des **cotes**, homothétiques avec elle (0,022 /
  0,037 à 0,74, acceptés avec l'échelle), pas des minimums.

**Décision : rien à changer, `s` reste 0,74.** Le jeu est inscrit ici comme **point surveillé** : il est accepté
parce qu'il est positif à la mesure (aucun contact, ni au repos ni aux butées — les 56 butées et leurs paires bec /
pont sont inchangées, § 15.2), au-dessus du seuil de contact, et qu'aucune règle du projet n'en fixe un minimum. Il
ne suffirait pas si l'on imposait un jeu fonctionnel (impression, frottement de la sous-couche) : un jeu de 0,02 cm
demanderait `s` ≥ 0,772 (index et annulaire IPP ne tiendraient plus la marge : 0,746 / 0,748 au mieux). Ce serait une
décision de Pepper (un jeu minimal à définir), pas une conséquence de la règle actuelle. Le test le surveille : si
une cote le fait bouger, il échoue.

**Suite (§ 18) : Pepper fixe le jeu minimal à 0,03 cm ; ce point n'est plus accepté, il est réglé par un méplat
latéral de 0,021 cm sur P2 (0,009 → 0,030), `s` inchangé.**

## 16. La charnière distale compacte (décision de Pepper) — le dessin et la méthode, avant les chiffres

**La famille** (`SC.FAMILLE_COMPACTE`) : les **quatre IPD** et **l'IPP de l'auriculaire** — les cinq charnières que
l'échelle ne sauve pas (§ 15.2, § 15.3 : il reste de l'excès au plancher, `s` = 0,59). Ce n'est **pas une échelle** :
c'est un **autre dessin**, propre à ces cinq articulations, le même pour les cinq et des deux côtés.

**Pourquoi un autre dessin.** Dans le dessin de `charniere`, la phalange distale **passe entre les joues** depuis le
tenon : la largeur du tenon est liée au rayon de la phalange (P3 0,22, P2 0,25), donc la demi-largeur de la charnière
ne peut pas descendre sous ~0,34 cm, et les joues sont des disques de rayon `distance_pont` (le pont doit être hors de
portée du tenon). C'est ce coin (demi-largeur × rayon des joues) qui déborde en diagonale. Une homothétie écrase tout
uniformément et touche d'abord le plancher (paroi du tenon). Les deux leviers de la consigne :

- **dimensionner les épaisseurs une à une au plancher** dans ce même dessin (variante « tenon au plancher ») ;
- **supprimer le tenon** au profit d'une **chape à axe traversant** (la charnière compacte ci-dessous).

Les deux sont mesurées (§ 17), avec l'homothétie au plancher pour référence (§ 15.3).

### 16.1 Le dessin (`b5_main.CharniereCompacte`, `b5_main.charniere_compacte`)

Repère du plan de flexion : `e1 = −a`, `e2 = −n` (le dos), `k` l'axe ; `(e1, e2, k)` est direct.

| pièce (nom inchangé) | os | forme | cote |
|---|---|---|---|
| `axe` | proximal | cylindre traversant, affleurant (`depassement_axe` 0) | Ø 0,10 (plancher) |
| `joue_c`, `joue_r` | proximal | prisme sur l'**enveloppe convexe** du cercle de la joue autour de l'axe, du cercle du pont et du cercle où s'arrête la phalange proximale | épaisseur 0,10 (plancher) ; `rayon_joue` = rayon de l'axe + `paroi_joue` 0,10 (plancher) = 0,15 |
| `pont` | proximal | cylindre parallèle à l'axe, entre les faces extérieures des joues, à `distance_pont` de J, tourné de `angle_pont_deg` de −a vers le dos | Ø 0,10 (plancher) |
| `tenon` (la **lame**) | distal | disque percé autour de l'axe | largeur 0,10 (plancher) ; rayon `rayon_tenon` |
| `bec_flexion`, `bec_extension` | distal | barres radiales dans la lame, de `rayon_tenon − 0,05` à `distance_pont`, posées à `angle_pont ∓ (butée + angle_bec)` | Ø 0,10 (plancher) |

Les cotes qui en découlent (`CharniereCompacte`, propriétés) :
- `j0 = largeur_lame / 2 + jeu_axial`, `j1 = j0 + epaisseur_joue` (la demi-largeur) ;
- `rayon_tenon = rayon_joue + jeu_phalange + entree_phalange` : **la phalange distale n'entre plus entre les joues** —
  elle s'attache à la lame AU-DELÀ du disque des joues (`rayon_joue + jeu_phalange` depuis J), où elle peut être plus
  large que la lame ; la lame, elle, tient l'axe avec une paroi de `rayon_tenon − rayon_axe − jeu_radial` ;
- `distance_pont = rayon_tenon + jeu_axial + rayon_pont` (comme `Charniere`) ; `angle_bec = asin((rayon_pont +
  rayon_bec) / distance_pont)` (comme `Charniere`) : le bec touche le pont **exactement à la butée** ;
- `fin_proximale = portee_becs + jeu_axial`, `portee_becs = hypot(distance_pont, rayon_bec)` : la phalange proximale
  (un cylindre plein, plus large que la fente entre les joues) s'arrête **hors de portée des becs**, et les joues se
  prolongent jusqu'à elle. *Trouvé à la mesure pendant la mise au point* : avec la phalange arrêtée au centre du pont
  (la règle de `charniere`) et le pont tourné, le bec de flexion passe par −a en balayant et heurte la phalange
  proximale à 19,7° (IPD) / 49,7° (IPP) — avant le pont. La règle `fin_proximale` le supprime (vérifié aux butées) ;
  `controles_propres` refuse un dessin où la phalange proximale serait à portée des becs.

### 16.2 Ce qui ne bouge pas, et comment c'est vérifié

- **L'axe de flexion** (J, k, le plan de flexion) et **les longueurs** (les centres des articulations) : la compacte
  est construite autour du même J, avec les mêmes a, n, k (`TestCompacte.test_ce_qui_ne_bouge_pas`) ;
- **les butées et les amplitudes** : les becs sont posés à `butée + angle_bec` du pont, comme dans `charniere` ; la
  butée est relative au pont, l'angle du pont ne la change pas. Vérifié à la mesure (fonction du build,
  `fr3d.checks.main.mesurer_butee`, paires au contact = bec / pont) — `test_butees_a_la_mesure` ;
- **le plancher** : chaque pièce au plancher, rien dessous (`epaisseurs_pieces`, avec la paroi de la joue autour de
  l'axe) ; `controles_propres` le vérifie, refuse un congé sur une compacte, une valeur non booléenne, un nom inconnu ;
- **gauche = droite** : un seul jeu de cotes ; la main droite est le miroir de la gauche (pièce par pièce, testé) ;
- **la marge (0,21 cm) et le plancher (0,10 cm)** ne sont pas des paramètres de ce dessin : ils sont lus, jamais
  ajustés.
- **Les autres charnières** : à l'identique (pièces hors famille comparées une à une).

### 16.3 Les paramètres, et l'empreinte

`Parametres.charniere_compacte` (la structure, déclarée paramètre de charnière) et `Parametres.charnieres_compactes`
(la table `(nom, True)`, neutre False). Les deux entrent dans l'empreinte d'`enveloppes.json` **par construction**
(introspection, § 12) ; la compacte est construite PAR `b5_main.charniere` (argument `compacte=`), donc la signature
des charnières (`signature_charnieres`, qui espionne `charniere`) la voit : c'est
`test_tout_champ_de_charniere_entre_dans_l_empreinte`, **non modifié**, qui le prouve (rien hors de l'empreinte, rien
de non sondé). Au commit du dessin, la table est vide : aucune charnière ne change.

### 16.4 Ce qui reste à choisir : les jeux et l'angle du pont — la règle (`SC.compacte_retenue`)

Toutes les pièces sont au plancher ; il reste les **jeux** et l'**angle du pont**.
- **Les jeux, dans cet ordre** (`SC.JEUX_COMPACTE`) : d'abord **ceux de B5** (radial 0,03 ; axial 0,05 ; phalange au
  disque des joues 0,03) ; seulement si aucun angle ne fait tenir la famille avec eux, **un jeu unique de 0,03 cm** —
  le plus petit jeu *dessiné* de B5 (son jeu radial). Rien en dessous : si aucun ne tient, **arrêt**, chiffres
  présentés. (Il n'y a pas de jeu minimal dans le projet, § 15.7 ; ce plancher de jeu est le choix de ce dessin.)
- **L'angle du pont** : de 0 à 45° au pas de 5° (`SC.ANGLES_PONT_DEG`) ; on garde celui dont la **plus petite marge**
  sur la famille (cinq charnières, deux côtés) est la plus grande ; à égalité, le plus petit.
- **Le verdict est la mesure** (`fr3d/blender/charniere_compacte.py`, clé `compacte` de l'artefact) : la règle de
  mesure de chaque charnière, inchangée — § 2 (IPD), § 6.2 exacte à la commissure (IPP de l'auriculaire), marge du
  maillage (§ 9). Chaque essai publie, par charnière et par côté, l'excès, la direction θ et le plan ξ où il est
  atteint, et les épaisseurs des pièces.

## 17. La charnière compacte appliquée aux cinq charnières (écrit après le commit du dessin `37a053f`)

Clé `compacte` de l'artefact (`fr3d/blender/charniere_compacte.py`, 52 s ; B5 au départ : le dessin de `charniere`
sur les cinq, congé 0,20 ; marge du maillage 0,21 cm). Excès en cm, G / D ; θ depuis k vers e_w (palmaire 90°, dorsal
270°) ; ξ le long du doigt depuis l'axe (négatif : vers la phalange proximale).

### 17.1 Anomalies, en tête

- **Aucune charnière de la famille ne déborde** avec le dessin retenu, **IPD de l'auriculaire comprise** (−0,0105 /
  −0,0085). **Aucun invariant cassé** : axe de flexion, longueurs, butées dessinées, plancher (toutes les pièces à
  0,10, la lame à 0,12), marge 0,21, gauche = droite.
- **Les jeux de B5 ne suffisent pas** : avec eux (axial 0,05), aucun angle de pont ne fait tenir l'IPD de
  l'auriculaire (au mieux **+0,0014 / +0,0035** à 35°). La règle (§ 16.4) passe au **jeu unique de 0,03 cm** (le plus
  petit jeu dessiné de B5) : le jeu axial de la compacte (lame / joues, lame / pont) est donc 0,03 au lieu de 0,05.
  Ce n'est pas un invariant, mais c'est un choix à connaître (il n'y a pas de jeu minimal dans le projet, § 15.7).
- **La marge de l'IPD de l'auriculaire est mince** : 0,0085 cm du côté droit (comme l'IP du pouce, § 15.2).
- **La charnière compacte est plus étroite que ses phalanges** (demi-largeur 0,18 contre P3 0,22 et P2 0,25) : ce
  sont les phalanges, pas des pièces de la charnière ; la règle de mesure (§ 1.2) ne lit que les pièces de la
  charnière, comme avant.

### 17.2 La sélection (règle `SC.compacte_retenue`)

| jeux | angle du pont : 0 | 5 | 10 | 15 | 20 | 25 | 30 | **35** | 40 | 45 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| de B5 (0,03 / 0,05) — E max | +0,0395 | +0,0369 | +0,0390 | +0,0293 | +0,0317 | +0,0157 | +0,0160 | +0,0035 | +0,0316 | +0,0419 |
| unique 0,03 — E max | +0,0186 | +0,0254 | +0,0179 | +0,0170 | +0,0096 | +0,0009 | −0,0013 | **−0,0085** | +0,0029 | +0,0212 |

(E max : le pire des cinq charnières et des deux côtés ; c'est toujours l'IPD de l'auriculaire.) **Retenu : jeu unique
0,03 cm, pont à 35°** (marge minimale 0,0085 cm ; 30° tient aussi, à 0,0013). Ce que le pont tourné fait : à 0°, le
bec de flexion à sa position de repos est palmaire, à `distance_pont` de l'axe, là où la peau est la plus proche
(palmaire 0,27 cm de rayon disponible à l'IPD de l'auriculaire) ; en tournant le pont vers le dos, le bec recule vers
la phalange proximale, et c'est le pont (diagonal dorsal) qui devient la limite au-delà de 35°.

### 17.3 Le dessin retenu, par charnière

Cotes (cm) : axe Ø **0,10** ; lame (tenon) largeur 0,10, rayon 0,20, paroi **0,12** ; joues épaisseur **0,10**, rayon
autour de l'axe 0,15 (paroi 0,10) ; pont Ø 0,10 à 0,28 de l'axe, tourné de 35° ; becs Ø 0,10 ; `angle_bec` 20,92° ;
demi-largeur 0,18 (contre 0,55 pour le dessin de `charniere`) ; jeux 0,03. **Épaisseur minimale : 0,10** (axe, lame,
joue, paroi de joue, pont, becs). Pince intacte (§ 17.5).

| charnière | excès avant (G / D) | **excès compacte (G / D)** | où (θ, ξ) | épaisseur min. | Ø d'axe |
|---|---|---|---|---:|---:|
| index IPD | 0,366 / 0,362 | **−0,1144 / −0,1089** | palmaire 90°, ξ −0,115 | 0,10 | 0,10 |
| majeur IPD | 0,336 / 0,347 | **−0,1103 / −0,1068** | palmaire 90°, ξ −0,115 | 0,10 | 0,10 |
| annulaire IPD | 0,409 / 0,408 | **−0,0459 / −0,0460** | palmaire 90°, ξ −0,115 | 0,10 | 0,10 |
| auriculaire IPD | 0,478 / 0,495 | **−0,0105 / −0,0085** | diagonal dorsal 310°, ξ −0,214 (le pont) | 0,10 | 0,10 |
| auriculaire IPP | 0,316 / 0,315 | **−0,1571 / −0,1651** | palmaire 100°, ξ −0,016 (le bec de flexion) | 0,10 | 0,10 |

(« avant » : la charnière dessinée, congé 0,20, sans échelle — l'échelle n'y avait pas été appliquée, § 15.2,
§ 15.3.) L'IPP de l'auriculaire est mesurée exactement (règle de la commissure, § 6.2), les IPD par le § 2.

### 17.4 Les variantes écartées, avec leurs chiffres

**Tenon au plancher** (le dessin de `charniere`, chaque cote au plancher : axe Ø 0,10, paroi du tenon 0,10, joue 0,10,
pont et becs Ø 0,10, axe affleurant ; la phalange distale passant entre les joues, le tenon a la largeur
`2·(rayon de la phalange + 0,01 − jeu axial)`) :

| charnière | jeux de B5 : E (G / D), θ | tenon / demi-largeur | jeu unique 0,03 : E (G / D), θ | tenon / demi-largeur |
|---|---|---|---|---|
| index IPD | +0,0308 / +0,0279, diag. palmaire 40° | 0,36 / 0,33 | +0,0029 / −0,0023, diag. dorsal 215° | 0,40 / 0,33 |
| majeur IPD | +0,0016 / +0,0142, diag. dorsal 320° | 0,36 / 0,33 | −0,0236 / −0,0163 | 0,40 / 0,33 |
| annulaire IPD | +0,0687 / +0,0676, diag. dorsal 320° | 0,36 / 0,33 | +0,0392 / +0,0384, diag. dorsal 320° | 0,40 / 0,33 |
| **auriculaire IPD** | **+0,1510 / +0,1583**, diag. dorsal 320° | 0,36 / 0,33 | **+0,1219 / +0,1289**, diag. 320° / 140° | 0,40 / 0,33 |
| auriculaire IPP | +0,0133 / +0,0079, diag. dorsal 215° | 0,42 / 0,36 | +0,0116 / +0,0035, diag. dorsal 215° | 0,46 / 0,36 |

Épaisseur minimale 0,10 (joue), Ø d'axe 0,10. **Écartée** : la phalange distale passe entre les joues, la
demi-largeur ne descend pas sous 0,33 ; le coin diagonal (demi-largeur × rayon des joues) reste trop grand — de
0,12 à 0,16 cm à l'IPD de l'auriculaire. Dimensionner les épaisseurs une à une ne suffit pas : c'est la topologie
(phalange entre les joues) qui limite.

**Homothétie au plancher** (§ 15.3, `s` = 0,59, rappel) : excès 0,060 / 0,039 / 0,101 / **0,188** (IPD index / majeur
/ annulaire / auriculaire) et 0,010 (IPP de l'auriculaire). Écartée (consigne : aucun réglage de paramètre ne les sauve).

**Compacte avec les jeux de B5** : le meilleur angle (35°) laisse +0,0014 / +0,0035 à l'IPD de l'auriculaire ; les
quatre autres tiennent. Écartée par la règle (§ 16.4), au profit du jeu unique.

### 17.5 Butées, poing, pincement — à la mesure (fonctions du build, L et R)

- **Butées** (`fr3d.checks.main.mesurer_butee`, 26 charnières × flexion / extension × 2 côtés = 104 mesures,
  comparées à B5 sans la compacte) : `controle_butees` vide des deux côtés ; **la paire au contact est bec / pont
  partout**. 94 mesures identiques ; **10 changent, toutes de la même façon** : la flexion des quatre IPD passe de
  **70,688° à 70,5°**, celle de l'IPP de l'auriculaire de **100,688° à 100,5°** (G et D). La butée **dessinée** n'a pas
  bougé (70,5 / 100,5°, cible + 0,5°) ; ce qui change, c'est la lecture sur des cylindres polygonaux (16 côtés) : le
  bec et le pont plus petits, dans une autre orientation, touchent plus près de l'angle exact (dichotomie au 0,1° :
  [70,5 ; 70,56]). Les deux lectures sont dans la tolérance [cible ; cible + 1°]. Extension : 0,5° partout, inchangée.
- **Poing** : identique (fin de course aux butées, `t` = 100,5° pour les quatre doigts, des deux côtés) ;
  **aucune interpénétration** au repos ni au poing.
- **Pincement** (`resoudre_pince`, × 0,9 / 1,0 / 1,1) : **86,83 / 84,64 / 82,56°**, distance des bouts 0,05 cm,
  résidu ≤ 2·10⁻⁶ cm, marge CMC minimale **5,00°** (abduction), dans les butées, aucune interpénétration —
  **inchangé** (les centres des articulations et les butées ne bougent pas).
- `controles_propres` L / R : vides.

### 17.6 La scène des mains rejouée (`scene_mains.py`, `mesures_b5.json`) et les points surveillés

Seule erreur de scène : le contact attendu et documenté du majeur à sa butée MCP (FR3DV2-29 passe 4),
`controle_contacts_attendus` vide. Paramètres de l'artefact à jour. `degagements.json` et sa vue régénérés.
Écarts à la base 73a3f24 (522 feuilles, dont 40 de paramètres) — **ce qui baisse** :
- les **10 butées de flexion** de la famille (§ 17.5 : 70,688 -> 70,5°, 100,688 -> 100,5°), et avec elles la fin du
  poing de l'auriculaire (100,688 -> 100,5°) ;
- le **dégagement au segment voisin** (la phalange qui précède, `segment_cm`) aux charnières de la famille : IPD
  flexion 0,5223 -> 0,1671, IPD extension 0,9081 -> 0,4925, IPP de l'auriculaire extension 0,756 -> 0,4922 et
  **IPP de l'auriculaire flexion 0,3171 -> 0,0081 cm** (G et D) ;
- le reste (dégagements à la main et au corps) est **en hausse** (ex. IPD flexion, main : 0,90 -> 1,29).

**Point surveillé (comme le § 15.7) : 0,0081 cm entre P2 et P1 à la butée de flexion de l'IPP de l'auriculaire.**
Ce sont les deux phalanges (cylindres de rayon 0,25 et 0,28), pas des pièces de la charnière : la compacte les
rapproche de l'axe (P2 part à 0,18 de J au lieu de 0,28 ; P1 s'arrête à 0,31 au lieu de 0,63), et à 100,5° de flexion
leurs bords palmaires se frôlent. Positif, au-dessus du seuil de contact (0,001 cm), aucune interpénétration (poing,
butées). Accepté pour la même raison que le § 15.7 (aucun jeu minimal dans le projet) ; à revoir si Pepper en fixe un
— l'agrandir demanderait d'écarter P2 de l'axe (`jeu_phalange`), donc d'agrandir la lame et le pont.

**Suite (§ 18) : Pepper fixe un jeu minimal ; les §§ 15.7 et 17.6 ne sont plus des points surveillés acceptés.**

## 18. Le jeu minimal : 0,03 cm entre deux pièces en mouvement relatif (règle de Pepper)

### 18.1 La règle

- **Jeu minimal = 0,03 cm** (`fr3d.checks.jeux.JEU_MINIMAL_CM`) : le plus petit jeu
  déjà dessiné dans B5 (son jeu radial) et le jeu unique de la charnière compacte (§ 17).
- Il s'applique **entre deux pièces en mouvement relatif** l'une par rapport à l'autre, **sur toute l'amplitude** de
  la charnière (de la butée d'extension à la butée de flexion), pas seulement au repos.
- Le seuil est **inclusif** : 0,03 passe (les jeux de la compacte sont pile au seuil). Seule tolérance : l'arrondi des
  flottants (`TOLERANCE_FLOTTANTE_CM` = 1e-9 cm).
- **Le seuil de 0,001 cm (`fr3d.checks.main.PLANCHER_CM`) reste ce qu'il est : un détecteur de contact** (une
  distance lue sous lui compte comme un contact, précision float32), **pas un jeu**. Les deux ne se confondent pas :
  0,009 cm n'est pas un contact (> 0,001) et il est sous le jeu minimal (< 0,03).

### 18.2 Le contrôle, écrit depuis la définition (`fr3d.checks.jeux`, `tests/test_jeu_minimal.py`)

Comme l'empreinte (§ 12), aucune liste de cas :
- **les charnières** sont celles que `b5_main.charniere` construit en montant la main (espion, comme
  `signature_charnieres`) — une charnière ajoutée demain est balayée sans qu'on touche au contrôle
  (`test_charnieres_lues_sur_leur_construction` en ajoute une et la voit) ;
- **leurs pièces et leur amplitude** sont les arguments de cet appel : os proximal, os distal, butées dessinées ;
  l'amplitude balayée est [−extension ; +flexion], grille de 5° bornes comprises, puis affinage (section dorée, 0,05°)
  autour du minimum de chaque paire ;
- **les paires** : une pièce portée par l'os distal ou un os qu'il porte, l'autre non — toutes les pièces de la main
  entrent (phalanges, paume, autres doigts), pas seulement la charnière ;
- **une seule exclusion, par construction** : les surfaces de butée de la charnière balayée (ses becs contre son
  pont), qui se touchent à la butée — c'est la définition de la butée (`controle_butees`), pas un jeu ;
- **la distance** est celle des maillages (`fr3d.checks.distances.distance_min`), la même que les mesures publiées
  (§ 15.7, § 17.6) ; **à l'axe**, le jeu radial est lu sur les pièces, par les rayons de leurs sommets autour de l'axe
  (plus petit rayon de l'alésage − plus grand rayon de l'axe) : sur l'alésage (concave), la lecture de maillage varie
  avec la phase des deux polygones entre le jeu dessiné et ce jeu moins la flèche de corde ; la flèche reste couverte
  par la règle de l'axe de `controles_propres` (jeu radial > 2 × flèche) ;
- **le message** nomme la charnière, le côté, les deux pièces et l'angle (« à tout angle » pour l'axe, qui tourne
  sur lui-même).

`test_le_controle_mord` : un jeu axial de 0,02 cm (tenon / joues) est vu et nommé, et les becs / pont ne le sont pas.

### 18.3 Le test sur l'état de départ (`c8734a4`), avant toute correction

`python -m unittest tests.test_jeu_minimal` — 4 tests, 83 s, **1 échec** : `test_jeu_minimal_sur_toute_l_amplitude`,
**30 paires sous 0,03 cm** (15 par côté, gauche = droite au chiffre près). **Il trouve d'autres cas que les deux
attendus** (ils sont dans le périmètre) :

| # | charnière | pièce mobile / pièce fixe | jeu (G = D) | angle | attendu ? |
|---|---|---|---:|---:|---|
| 1 | index IPP (`s` 0,74) | P2 / joue c, P2 / joue r | **0,0090** | toute l'amplitude (lu à −0,5°) | **oui** (§ 15.7) |
| 2 | annulaire IPP (`s` 0,74) | P2 / joue c, P2 / joue r | **0,0090** | idem | **oui** (§ 15.7) |
| 3 | auriculaire IPP (compacte) | P2 / P1 | **0,0081** | 100,5° (butée de flexion) | **oui** (§ 17.6) |
| 4 | annulaire MCP (`s` 0,87) | P1 / joue c, P1 / joue r | 0,0245 | toute l'amplitude | **non** |
| 5 | auriculaire MCP (`s` 0,87, provisoire) | P1 / joue c, P1 / joue r | 0,0245 | toute l'amplitude | **non** |
| 6 | index IPP, annulaire IPP (0,74) | tenon / axe (jeu radial) | 0,0222 | à tout angle | **non** |
| 7 | majeur IPP (0,81) | tenon / axe | 0,0243 | à tout angle | **non** |
| 8 | IP du pouce (0,82) | tenon / axe | 0,0246 | à tout angle | **non** |
| 9 | annulaire MCP, auriculaire MCP (0,87) | tenon / axe | 0,0261 | à tout angle | **non** |

Les cas 4 à 9 viennent tous de l'échelle (§ 15) : l'homothétie réduit l'écart des joues (`j0·s`) et le jeu radial
(0,03·s), pas le rayon des phalanges ni le jeu minimal. Le cas 4/5 est celui du § 15.7 à la MCP (P1, rayon 0,28,
contre `j0·s` = 0,3045) ; le jeu radial réduit était écrit au § 15.7 (« 0,022 à 0,74, acceptés avec l'échelle ») —
accepté tant qu'aucun jeu minimal n'existait. La compacte passe partout, à 0,0300 pile (lame / joues, phalange
distale / joues, becs / joues et phalanges), comme Pepper l'a posé ; le tenon / pont de la compacte : 0,03006.

Sortie du test (extrait ; la liste entière a la même forme) :

```
AssertionError: 30 paire(s) sous le jeu minimal de 0.03 cm :
  index_ipp (L) : jeu 0.0090 cm < 0.03 entre index_p2 et index_ipp_joue_c, à -0.50°
  index_ipp (L) : jeu 0.0090 cm < 0.03 entre index_p2 et index_ipp_joue_r, à -0.50°
  annulaire_mcp (L) : jeu 0.0245 cm < 0.03 entre annulaire_p1 et annulaire_mcp_joue_c, à -0.50°
  annulaire_ipp (L) : jeu 0.0090 cm < 0.03 entre annulaire_p2 et annulaire_ipp_joue_c, à -0.50°
  auriculaire_mcp (L) : jeu 0.0245 cm < 0.03 entre auriculaire_p1 et auriculaire_mcp_joue_c, à -0.50°
  auriculaire_ipp (L) : jeu 0.0081 cm < 0.03 entre auriculaire_p2 et auriculaire_p1, à 100.50°
  index_ipp (L) : jeu radial 0.0222 cm < 0.03 entre index_ipp_tenon et index_ipp_axe, à tout angle (rotation autour de l'axe)
  majeur_ipp (L) : jeu radial 0.0243 cm < 0.03 entre majeur_ipp_tenon et majeur_ipp_axe, à tout angle (rotation autour de l'axe)
  pouce_ip (L) : jeu radial 0.0246 cm < 0.03 entre pouce_ip_tenon et pouce_ip_axe, à tout angle (rotation autour de l'axe)
  … (et les mêmes, côté R)
```

(Les jeux P2 / joues et P1 / joues ne dépendent pas de l'angle — la phalange tourne autour de l'axe, parallèle aux
faces des joues ; le premier angle de la grille, −0,5°, est rapporté.)

### 18.4 Les retraits locaux sur la pièce mobile (étape 2)

Un seul principe pour les neuf cas : **on retire de la matière sur la pièce mobile** (la phalange distale, ou
l'alésage de la pièce qui tourne autour de l'axe). **Ni `s`, ni l'axe de flexion, ni les butées, ni les longueurs, ni
les dehors des charnières ne bougent** (vérifié : § 18.5).

**Retraits sur les phalanges** (`Parametres.retraits_phalanges`, table de paires « `<charnière>/<face>` »,
profondeur — au format des autres tables, que l'oracle de l'empreinte sonde ; construits par
`b5_main._barre_retraits`) : un
**méplat** — la section ronde de la phalange est tronquée à (rayon − profondeur) sur la face dite, depuis le début de
la phalange jusqu'à la portée de la pièce fixe + 0,03 cm (`portee_retrait`), puis un chanfrein à 45° rend la section
ronde. Au-delà de cette portée, la phalange est à plus de 0,03 cm de la pièce fixe quel que soit l'angle.

| charnière | pièce (rayon) | face | matière retirée | méplat (distance à J) | épaisseur restante de la pièce au méplat | jeu avant → après |
|---|---|---|---:|---|---:|---:|
| index IPP | P2 (0,25) | **latérales** (les deux, vers joue c et joue r) | **0,021** par face | du début de P2 (0,207) à 0,496 ; chanfrein jusqu'à 0,517 | **0,458** entre faces latérales (0,50 dans le plan de flexion, inchangé) | 0,0090 → **0,0300** |
| annulaire IPP | P2 (0,25) | latérales | **0,021** par face | idem | **0,458** | 0,0090 → **0,0300** |
| auriculaire IPP (compacte) | P2 (0,25) | **palmaire** (celle que la flexion amène contre P1) | **0,0219** | du début de P2 (0,18) à 0,451 ; chanfrein jusqu'à 0,473 | **0,478** palmaire–dorsale (0,50 entre faces latérales, inchangé) | 0,0081 → **0,0300** (0,03004, à 100,5°) |
| annulaire MCP | P1 (0,28) | latérales | **0,0055** par face | du début de P1 (0,244) à 0,578 ; chanfrein jusqu'à 0,584 | **0,549** | 0,0245 → **0,0300** |
| auriculaire MCP | P1 (0,28) | latérales | **0,0055** par face | idem | **0,549** | 0,0245 → **0,0300** |

Profondeurs : latérales = rayon − (`j0·s` − 0,03), **exactes** (les faces des joues sont planes) : 0,25 − (0,259 −
0,03) = 0,021 ; 0,28 − (0,3045 − 0,03) = 0,0055. Palmaire (auriculaire IPP) : le bord de P1 n'est pas plan, la
profondeur est **lue à la mesure** — la plus petite au pas de 0,0001 cm qui ramène le jeu à 0,03 : **0,0219 → 0,03004 ;
0,0218 → 0,02994** (ne suffit pas) — `test_retraits_phalanges` refait les deux mesures. Le méplat palmaire est là où
le bord de l'extrémité de P1 (à 0,421 cm de J) passe contre P2 à la butée de flexion.

**Retrait dans l'alésage** (`b5_main.rayon_alesage`) : le jeu radial n'y descend plus sous 0,03 cm — l'alésage de la
pièce mobile (tenon) est agrandi, l'axe et les dehors ne bougent pas. Ne touche que les six charnières mises à l'échelle
(les autres ont déjà 0,03) :

| charnière (`s`) | rayon de l'axe | alésage avant → après | matière retirée (rayon) | paroi du tenon avant → après |
|---|---:|---:|---:|---:|
| index IPP, annulaire IPP (0,74) | 0,074 | 0,0962 → 0,104 | **0,0078** | 0,1258 → **0,118** |
| majeur IPP (0,81) | 0,081 | 0,1053 → 0,111 | **0,0057** | 0,1377 → **0,132** |
| IP du pouce (0,82) | 0,082 | 0,1066 → 0,112 | **0,0054** | 0,1394 → **0,134** |
| annulaire MCP, auriculaire MCP (0,87) | 0,087 | 0,1131 → 0,117 | **0,0039** | 0,1479 → **0,144** |

La paroi du tenon reste la pièce la plus mince de ces charnières, **au-dessus du plancher de 0,10** partout (0,118 au
plus bas). Conséquence pour une échelle future (aucune n'est posée sous 0,74) : la paroi vaut désormais 0,20·s − 0,03,
le plancher est atteint à `s` = 0,65 (0,588 au § 15.1, avant le jeu minimal) — `test_plancher_et_phalange`.

**Ce que ce retrait-là touche, dit en clair** : la consigne fige « les six charnières mises à l'échelle ». Leur jeu
radial (cas 6 à 9) est pourtant sous la règle, et la règle dit que les autres cas sont dans le périmètre et se
traitent de la même façon. Le retrait est fait **dans l'alésage seulement** : `s`, l'axe, les butées, les dehors des
pièces (donc la marge, § 18.5) sont inchangés ; la forme du tenon change (l'empreinte des charnières d'`enveloppes.json`
avec elle — elle est de toute façon en échec attendu jusqu'à la régénération). Il tient dans une seule fonction
(`rayon_alesage`) : si Pepper le refuse, on la remet à `rayon_axe + jeu_radial` et le test nomme à nouveau les six.

### 18.5 Remesuré après les retraits

**Les jeux, par charnière touchée** (`fr3d.checks.jeux`, G = D) : tous à **0,0300** (P2 / P1 de l'auriculaire IPP :
0,03004 à 100,5°) ; le jeu radial lu sur les pièces est **0,0300 aux quatorze axes**. Le test complet passe : **0 paire
sous 0,03 cm** sur les deux côtés.

**La marge**, remesurée contre la peau (`fr3d/blender/jeu_minimal.py`, clé `jeu_minimal` de l'artefact, 22 s ; marge du
maillage 0,21 cm ; « avant » = B5 sans les retraits et avec l'alésage d'avant, sur la même peau) — **identique au
chiffre près** sur chaque charnière touchée, les deux côtés :

| charnière | excès avant (G / D) | **excès après (G / D)** | où |
|---|---:|---:|---|
| index IPP | −0,0056 / −0,0051 | **−0,0056 / −0,0051** | diagonal dorsal, ξ 0,084 |
| annulaire IPP | −0,0064 / −0,0252 | **−0,0064 / −0,0252** | diagonal dorsal, ξ 0,084 |
| majeur IPP | −0,0061 / −0,0154 | **−0,0061 / −0,0154** | diagonal dorsal, ξ 0,034 |
| IP du pouce | −0,0042 / −0,0003 | **−0,0042 / −0,0003** | diagonal dorsal, ξ −0,014 (commissure, § 6.2) |
| annulaire MCP | −0,0045 / −0,0054 | **−0,0045 / −0,0054** | § 6.1 / § 13 |
| auriculaire IPP | −0,1621 / −0,1698 | **−0,1621 / −0,1698** | palmaire, ξ 0,012 (commissure, § 6.2) |
| auriculaire MCP | non mesurable | non mesurable | P1 illisible sous la commissure (§ 13.3) — limite connue, inchangée |

C'est attendu : la règle de mesure ne lit que les pièces de la charnière (§ 1.2), dont les dehors n'ont pas bougé ;
les méplats sont sur les phalanges, l'alésage est intérieur. (L'IPP de l'auriculaire se lit ici à −0,1621 / −0,1698 ;
le § 17.3 publiait −0,1571 / −0,1651, mesuré par `charniere_compacte.py` ; l'écart de 0,005 n'est pas élucidé dans
cette passe — il ne change aucun verdict, et les deux lectures « avant » et « après » de ce paragraphe sont faites par
le même outil, sur la même peau.)

### 18.6 Butées, poing, pince, scène — à la mesure (fonctions du build, L et R, avant / après)

- **Butées** (`fr3d.checks.main.mesurer_butee`, 14 charnières × flexion / extension × 2 côtés = 56 mesures) :
  **aucune ne bouge**, et les **paires au contact** à 0,3° au-delà sont identiques (bec / pont).
- **Poing** : identique (fin de course aux butées, `t` = 100,5°, les quatre doigts, des deux côtés).
- **Pince** (`resoudre_pince`, × 0,9 / 1,0 / 1,1) : **identique** — face à face 86,83 / 84,64 / 82,56°, bouts à
  0,05 cm, résidu ≤ 2·10⁻⁶ cm, marge CMC minimale 5,00°, dans les butées.
- **Interpénétration** : aucune, au repos, aux quatre coins de la CMC et au poing, des deux côtés.
- `controles_propres` L / R : vides (il vérifie aussi les retraits : charnière et face connues, épaisseur restante
  au-dessus du plancher, pas de méplat latéral sur une compacte).
- **Scène des mains rejouée** (`scene_mains.py`) : seule erreur, le contact attendu et documenté du majeur à sa butée
  MCP. `mesures_b5.json`, `degagements.json` et sa vue régénérés : le dégagement au segment voisin de l'IPP de
  l'auriculaire en flexion passe de **0,0081 à 0,03 cm** (G et D, P2 / P1) ; ailleurs, des dégagements en hausse aux
  charnières touchées. La ligne de base de `mesures_b5.json` suit dans le commit suivant.

### 18.7 Ce qui reste

- `enveloppes.json` : à régénérer en session séparée ; son contrôle d'empreinte reste en échec attendu (la forme des
  tenons des six charnières à l'échelle a changé, en plus du reste) — retirer alors les deux marqueurs.
- La MCP de l'auriculaire (`s` 0,87 provisoire) : limite connue, inchangée, reprise avec FR3DV2-27.
- La CMC du pouce n'est pas une charnière construite par `charniere` (axe + manchon, cardan, dette § 10.6) : le
  contrôle ne la balaie pas.

### 18.8 Les neuf cas, un par un (remesurés avant la régénération d'`enveloppes.json`)

Condition posée par Pepper : aucune régénération sur une pièce retouchée dont l'épaisseur restante passerait sous
0,10 cm. Chaque chiffre ci-dessous est **remesuré** dans cette passe, pas recopié :

- **jeu avant / angle** : `fr3d.checks.jeux.balayer` (le contrôle de `f7f6332`, inchangé depuis) sur la géométrie de
  `c8734a4` ; **jeu après** : le même balayage sur `2ba6dbf` ; les deux côtés, G = D au chiffre près partout ;
- **jeu radial** : lu sur les pièces (plus petit rayon des sommets de l'alésage − plus grand rayon de l'axe) ;
- **épaisseur restante** : lue **sur le maillage** de la pièce retouchée (étendue des sommets du méplat le long de la
  normale à la face retouchée ; pour le tenon, rayon du tenon − alésage lu sur les sommets) — égale à la formule
  du § 18.4 partout (palmaire : 0,4783 lu, 0,4781 formule) ;
- **marge** : l'excès contre la peau, `fr3d/blender/jeu_minimal.py` rejoué sur une copie de l'artefact (20 s), avant
  = après au chiffre près.

Le tableau du § 18.3 a **neuf lignes** ; deux d'entre elles (6 et 9) portent chacune **deux charnières** au même
chiffre (même échelle) : onze charnières-cas en tout, chacune des deux côtés.

| # | charnière | côté | pièce retouchée / pièce en regard | jeu avant | angle du minimum | face retouchée | matière retirée | épaisseur restante | jeu après | marge (excès, G / D) |
|---|---|---|---|---:|---|---|---:|---:|---:|---:|
| 1 | index IPP (`s` 0,74) | G et D | P2 / joue c, P2 / joue r | 0,0090 | aucun (constant sur l'amplitude, lu à −0,5°) | P2, les deux latérales | 0,021 par face | **0,458** (P2 entre méplats) | 0,0300 | −0,0056 / −0,0051 |
| 2 | annulaire IPP (`s` 0,74) | G et D | P2 / joue c, P2 / joue r | 0,0090 | idem | P2, les deux latérales | 0,021 par face | **0,458** | 0,0300 | −0,0064 / −0,0252 |
| 3 | auriculaire IPP (compacte) | G et D | P2 / P1 | 0,0081 (0,00814) | 100,5° (butée de flexion) | P2, palmaire | 0,0219 | **0,478** (palmaire–dorsale) | 0,0300 (0,03004 à 100,5°) | −0,1621 / −0,1698 |
| 4 | annulaire MCP (`s` 0,87) | G et D | P1 / joue c, P1 / joue r | 0,0245 | aucun (constant, lu à −0,5°) | P1, les deux latérales | 0,0055 par face | **0,549** | 0,0300 | −0,0045 / −0,0054 |
| 5 | auriculaire MCP (`s` 0,87, provisoire) | G et D | P1 / joue c, P1 / joue r | 0,0245 | idem | P1, les deux latérales | 0,0055 par face | **0,549** | 0,0300 | non mesurable (P1 illisible sous la commissure, § 13.3 — limite connue) |
| 6a | index IPP (`s` 0,74) | G et D | tenon / axe (jeu radial) | 0,0222 | à tout angle (rotation autour de l'axe) | tenon, alésage | 0,0078 (rayon 0,0962 → 0,104) | **0,118** (paroi du tenon) | 0,0300 | −0,0056 / −0,0051 |
| 6b | annulaire IPP (`s` 0,74) | G et D | tenon / axe | 0,0222 | à tout angle | tenon, alésage | 0,0078 | **0,118** | 0,0300 | −0,0064 / −0,0252 |
| 7 | majeur IPP (`s` 0,81) | G et D | tenon / axe | 0,0243 | à tout angle | tenon, alésage | 0,0057 (0,1053 → 0,111) | **0,132** | 0,0300 | −0,0061 / −0,0154 |
| 8 | IP du pouce (`s` 0,82) | G et D | tenon / axe | 0,0246 | à tout angle | tenon, alésage | 0,0054 (0,1066 → 0,112) | **0,134** | 0,0300 | −0,0042 / −0,0003 |
| 9a | annulaire MCP (`s` 0,87) | G et D | tenon / axe | 0,0261 | à tout angle | tenon, alésage | 0,0039 (0,1131 → 0,117) | **0,144** | 0,0300 | −0,0045 / −0,0054 |
| 9b | auriculaire MCP (`s` 0,87, provisoire) | G et D | tenon / axe | 0,0261 | à tout angle | tenon, alésage | 0,0039 | **0,144** | 0,0300 | non mesurable (§ 13.3) |

**Épaisseur restante la plus faible : 0,118 cm** (paroi du tenon, index et annulaire IPP) — **au-dessus du plancher
de 0,10** ; aucune pièce hors plancher : la régénération d'`enveloppes.json` peut se faire (§ 19).

Deux remarques lues au passage :
- le majeur IPP (`s` 0,81) a un jeu P2 / joues de **0,0335**, au-dessus de 0,03 : ce n'est pas un cas, rien n'y a été
  retiré (seul son alésage, cas 7) ;
- au voisinage de l'IPP de l'auriculaire (compacte), d'autres paires sont **pile à 0,0300** (becs / joues, becs / P1
  à 76,3°, tenon / joues, P2 / joues) et le tenon / pont à 0,03006 : c'est le jeu dessiné de la compacte (§ 17),
  identique avant et après.

## 19. `enveloppes.json` régénéré, une fois, sur la géométrie de `2ba6dbf`

### 19.1 La passe

Une seule régénération, cache neuf (hors dépôt), géométrie de `2ba6dbf` (chape à axe traversant, six échelles, MCP
documentées, neuf retraits) : `python fr3d/blender/enveloppes_lancer.py --refs … --bundle … --mesures
fr3d/articulations/enveloppes.json --cache <neuf> --processus 14` (Blender 4.5.9, **5 447 s** : prep 190 s ; niveaux
1 428 s, 525 tâches ; plan **42 paires retenues, niveau 3 pour 30** (identique) ; niveau 3 1 067 s, 421 tâches ; essai
de la règle d'arrêt 2 642 s, 1 030 tâches ; assemblage), puis `python -m fr3d.checks.enveloppes --vue`. Rien n'est
retouché à la main.

Preuve que l'artefact porte bien la géométrie retouchée : le site `doigts.L` y compte **7 804 sommets**, exactement ceux
des pièces de doigts de `2ba6dbf` (7 644 sans les méplats des phalanges).

### 19.2 L'empreinte, avant / après

| | empreinte des charnières dans le fichier | empreinte du build (`2ba6dbf`) |
|---|---|---|
| avant (`dba5345`) | **aucune** (fichier d'avant l'empreinte, v2 inconnue) | `73ccf4a58b93…` |
| après | `73ccf4a58b9355e0105c5a94ac78e1ebba804a6a42be5f64f40f6ad8621d0d3c` (producteur `fr3d/blender/enveloppes.py`) | `73ccf4a58b93…` — **identique**, les neuf composantes |

Composantes (12 premiers caractères, fichier = build) : `butee_extension_deg d2cbad71ff33`, `butee_flexion
6535493c9c3d`, `butee_pouce 6cefb29625b6`, `charniere 8d66ff88e2fb`, `charniere_compacte 318857bd634b`,
`charnieres_compactes 2fe4eea1109c`, `conges_joues 4f5487064792`, `echelles_charnieres e2c0bd95ed6f`, `segments
b17ef6d19c7a`.

Conséquence voulue : l'étape de build « FR3DV2-30 — 10 » et `TestArtefactPublie` deviennent des **succès inattendus**
d'échecs attendus — les marqueurs restent en place dans cette passe ; on les retire dans la session finale.

**Anomalie de l'empreinte** (constatée, non corrigée ici) : elle **ne voit pas les retraits du § 18**. Retirer
`retraits_phalanges` change cinq phalanges (`index_p2`, `annulaire_p1/p2`, `auriculaire_p1/p2`) et laisse l'empreinte
identique ; mettre `JEU_MINIMAL_CM` à 0 change six tenons et les mêmes phalanges, empreinte identique. Raison : les
méplats sont sur des phalanges (pas des pièces que `charniere` construit, donc hors de `signature_charnieres`), et la
règle de l'alésage lit un global de module, pas un champ de `Parametres`. L'artefact d'avant (`dba5345`) n'avait pas
d'empreinte du tout, donc rien n'a été masqué cette fois, mais une retouche future des retraits ou du jeu minimal ne
rendrait pas `enveloppes.json` périmé aux yeux du contrôle.

### 19.3 Ce qui a bougé, par charnière

L'artefact volumique ne range pas par charnière : les pièces des charnières entrent dans deux sites, `main` (ce que
porte l'os de la main : axe, joues, pont des MCP) et `doigts` (tout le reste, phalanges comprises). La main et les
doigts ont leur propre passe surfacique (`main.L` « reporté », FR3DV2-26) : ce que la passe volumique en dit, c'est
**leur volume de site** et **leur effet sur les voisins**. Forme de chaque charnière dans son repère (hachage des
pièces, méthode de `signature_charnieres`), géométrie de `dba5345` (celle de l'ancien artefact) → `2ba6dbf` :

| charnière | forme | pièces changées | site(s) | ce qui l'a changée |
|---|---|---|---|---|
| index MCP, majeur MCP | changée | joues c / r | `main` | congé des joues (§ 8) |
| annulaire MCP, auriculaire MCP | changée | les 7 | `main` (axe, joues, pont) + `doigts` (tenon, becs) ; P1 à méplats | échelle 0,87 ; alésage ; méplats P1 |
| index IPP, annulaire IPP | changée | les 7 | `doigts` ; P2 à méplats | échelle 0,74 ; alésage ; méplats P2 |
| majeur IPP | changée | les 7 | `doigts` | échelle 0,81 ; alésage |
| IP du pouce | changée | les 7 | `doigts` | échelle 0,82 ; alésage |
| les quatre IPD | changée | les 7 | `doigts` | charnière compacte (§ 16-17) |
| auriculaire IPP | changée | les 7 | `doigts` ; P2 à méplat palmaire | compacte ; méplat P2 |
| **MCP du pouce** | **identique** | — | `doigts` | rien |

Ce que l'artefact en montre (avant `dba5345` → après) :

| ce qui est lu | avant | après |
|---|---:|---:|
| site `doigts.L` / `.R` : sommets | 5 952 | **7 804** |
| site `doigts.L` / `.R` : somme des pièces / nœuds dedans (cm³) | 18,49 / 18,75 | **12,26 / 11,00** (−34 % : compactes et échelles) |
| site `main.L` / `.R` : sommets | 1 614 | **3 406** |
| site `main.L` / `.R` : somme des pièces / nœuds dedans (cm³) | 33,95 / 32,62 | **33,23 / 31,25** |
| ossature de `doigts` / `main` (points) | 48 / 33 | 44 / 32 |
| enveloppe `main.L` (reportée) | 0,12 cm³ | 0,00 cm³ |
| enveloppe `cuisse.L` (voisine des doigts et de la main) | 682,12 cm³ | **696,25 cm³** (+2,1 %) ; épaisseur min/max 0,00 / 5,55 → 0,03 / 5,55 |
| paire cuisse.L / doigts.L : marge de criblage | −7,0699 | −7,1833 |
| paire cuisse.L / main.L : marge de criblage | −2,7406 | −2,7597 |
| vérification exacte | 264 mesures, min 0,3804 cm | 260 mesures, min 0,3804 cm |
| recoupement | 231 unités, 0 contradiction | 231 unités, 0 contradiction (entrée 32 : épaisseur 0,25 → 0,40) |
| erreurs | [] | [] |

Tous les autres segments (avant-bras, bassin, bras, cou, pied, tête, thorax, tibia) sont **inchangés au chiffre près**
(seules leurs durées de calcul bougent).

**À signaler — ce qui ne bouge pas alors que les charnières ont changé** : les marges de criblage des paires
bassin / doigts (1,9705), bassin / main (1,1789), carpe / main (−0,7243), doigts / main (−0,2126) et main / radius
(−0,5378) sont **identiques**, à charnières pourtant toutes changées sauf la MCP du pouce : leur minimum est tenu par
des parties que les retouches n'ont pas touchées (les dehors des charnières n'ont pas bougé, § 18.4 ; la plaque de la
paume suit la charnière dessinée). Et la passe volumique ne publie **aucune enveloppe propre** à la main ni aux doigts
(main.L reportée, segments surfaciques vides) : par charnière, le mouvement n'est visible que par les sites et par la
cuisse.

### 19.4 Contrôles

`build.controles_enveloppes` seul (pas le build complet) : FR3DV2-24 1 à 8, FR3DV2-26 9, vue, scène du balayage :
**OK** ; « FR3DV2-30 — 10 » : **succès inattendu** de l'échec attendu (le marqueur reste, session finale).
Tests rapides : `test_*enveloppe*.py` 123 tests, **un seul écart, le succès inattendu de `TestArtefactPublie`** ;
`test_jeu_minimal.py` 5 tests OK.

## 20. L'empreinte voit les plats et l'alésage (v3), puis `enveloppes.json` régénéré, puis les marqueurs retirés

Ordre de Pepper : le correctif de l'empreinte d'abord, les marqueurs ensuite — retirer un marqueur sur une empreinte
qu'on sait aveugle (§ 19.2, anomalie) déclarerait vert un contrôle qui ne voit pas une partie de ce qu'il garde.

### 20.1 L'empreinte v3 : les deux paramètres entrent par construction

- **Le jeu minimal devient un paramètre** : `Parametres.jeu_minimal_cm = 0,03`, déclaré `champ_de_charniere`. La
  constante de module `b5_main.JEU_MINIMAL_CM` est **supprimée** ; la géométrie lit le champ, explicitement :
  `rayon_alesage(ch, jeu_minimal)`, `portee_retrait(portee, jeu_minimal)`, `charniere(…, jeu_minimal=…)` et
  `charniere_compacte(…, jeu_minimal=…)` (argument nommé **obligatoire**, aucune valeur par défaut cachée),
  `epaisseurs_pieces(…, jeu_minimal)`. Le contrôle du jeu (`fr3d.checks.jeux`) garde **la règle** comme seuil
  (`jeux.JEU_MINIMAL_CM = 0,03`) et ne lit pas le paramètre : un paramètre mis à 0 ne rend pas le contrôle aveugle ;
  `test_le_parametre_est_la_regle` exige l'égalité des deux et l'absence de constante dans B5.
- **Les plats sur les phalanges** : `retraits_phalanges` est déclaré `champ_de_charniere`. Et l'oracle
  (`signature_charnieres`) **les voit** : chaque phalange construite avec des méplats (`_barre_retraits` non vide) est
  rejouée dans un repère canonique (départ en 0, axe de flexion z, longueur fixe 10 cm) et hachée sous
  « `<charnière>/phalange` ». Sa longueur et sa position n'y entrent pas ; son rayon, la face, la profondeur et la
  portée de chaque méplat (jeu minimal compris) oui.
- **Conséquence que l'oracle impose, dite** : `rayons` (rayon des phalanges) devient aussi un paramètre de charnière.
  Le méplat est taillé dans ce rayon, et la portée du méplat palmaire dépend du rayon de la phalange proximale :
  l'oracle le nomme hors de l'empreinte tant qu'il n'est pas déclaré. Déclaré, donc (aucune géométrie touchée).
- Empreinte **v3** (`VERSION_EMPREINTE = 3`), 12 composantes : `butee_extension_deg`, `butee_flexion`, `butee_pouce`,
  `charniere`, `charniere_compacte`, `charnieres_compactes`, `conges_joues`, `echelles_charnieres`, `jeu_minimal_cm`,
  `rayons`, `retraits_phalanges`, `segments`. Aucune liste écrite : `champs_de_charniere` lit les déclarations.

**Géométrie inchangée, au bit près** : les 252 pièces de B5 (L et R), sommets en `repr` et faces, ont le même SHA-256
à `112041f` et après le correctif (`c2954c90562d…`) ; `controles_propres` vide des deux côtés.

**La preuve qu'elle mord** (même protocole que § 19.2 ; script `preuve_empreinte.py`, hors dépôt) :

| | `112041f` (v2) | après (v3) |
|---|---|---|
| base | `73ccf4a58b93…` | `565537738967b9aa5bff0dd15d55acc881886ecb0287eb1fe076559509900d7c` |
| sans `retraits_phalanges` | `73ccf4a58b93…` — **identique** (aveugle) | `191894588311a8216ef51a8a96468ef8311d1e3f555465cda99e4c860115eac0` — bouge, par `retraits_phalanges` seule |
| jeu minimal à 0 | `73ccf4a58b93…` — **identique** (aveugle) | `2b3fc0593e06552f9851d8b2ea27c33e0e9c275cadc5f8bebb1333aaddc9d72c` — bouge, par `jeu_minimal_cm` seule |

**Le test générique couvre les deux cas** : `champs_hors_empreinte()` rend `([], [])` (aucun champ hors, aucun non
sondé) ; avec l'empreinte v2 reproduite (`empreinte_v2` du test : la v3 sans ces trois composantes), il nomme
`['rayons', 'retraits_phalanges', 'jeu_minimal_cm']` — `test_l_empreinte_v2_avait_le_trou_des_plats_et_de_l_alesage`.
Un champ qui change une charnière ou un méplat sans entrer dans l'empreinte fait échouer
`test_tout_champ_de_charniere_entre_dans_l_empreinte`, quel qu'il soit. `test_plats_et_alesage_font_bouger_l_empreinte`
rejoue le protocole (et vérifie que la forme a vraiment bougé, pas l'empreinte seule).

**Limite, dite** : une phalange **sans** méplat n'entre pas dans la signature (sinon `rayons` serait un paramètre de
charnière même sans méplat — vrai, mais hors du sujet de l'empreinte). Un méplat posé demain sur une phalange y entre
d'office.

`mesures_b5.json` consigne `asdict(PARAMS)` : le nouveau champ le rend périmé. Scène des mains rejouée par la voie
normale (`scene_mains.py`) — résultat au § 20.2.

### 20.2 La scène des mains rejouée : aucune mesure ne bouge

`blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/scene_mains.py -- --refs … --bundle …
--mesures fr3d/articulations/mesures_b5.json` : 308 s, sortie 1 = le contact documenté du majeur à sa butée MCP contre
la cuisse (L et R, `CONTACTS_ATTENDUS`, inchangé). Comparaison feuille à feuille avec `mesures_b5.json` de `112041f`
(= la copie de base `0abc217`) : 2 785 feuilles avant, 2 786 après, **une seule différente : `parametres/B5/jeu_minimal_cm`
absente → 0,03**. Aucune mesure ne bouge. La vue des dégagements (`degagement.ecrire`) est régénérée identique.

Le champ est donc **déclaré comme ajout** (`ossature.AJOUTS_PAR_ARTEFACT["fr3d/articulations/mesures_b5.json"]`), pas
une bascule de la ligne de base : la base `0abc217` reste. `tests/test_etape8*.py` : 90 tests OK.

### 20.3 `enveloppes.json` régénéré par la voie normale : contenu identique à `112041f`, à l'empreinte près

La géométrie n'a pas bougé (§ 20.1) ; régénéré quand même, une fois, cache neuf, géométrie de `08aa471` :
`python fr3d/blender/enveloppes_lancer.py --refs … --bundle … --mesures fr3d/articulations/enveloppes.json --cache <neuf>
--processus 14` (**5 230 s** : prep 196 s ; niveaux 1 397 s, 525 tâches ; plan **42 paires retenues, niveau 3 pour 30**,
identique ; niveau 3 1 018 s, 421 tâches ; essai de la règle d'arrêt 2 498 s, 1 030 tâches), puis
`python -m fr3d.checks.enveloppes --vue` (vue `epaisseurs_vue.md` **identique**). Rien retouché à la main.

**Comparaison explicite, valeur par valeur** (toutes les feuilles du JSON, script `comparer_enveloppes.py`, hors dépôt) :
hors `empreintes_charnieres`, **280 987 feuilles avant, 280 987 après ; 134 différentes, et les 134 sont des durées de
calcul** (`durees/*_s` : 5, `paires/<paire>/niveaux/<n>/duree_s` : 129). **Aucune enveloppe ne bouge** : pas un
volume, une épaisseur, une marge de criblage, un nœud, un statut, une mesure de vérification ou de recoupement. Le
site `doigts.L` compte toujours **7 804 sommets** (= les pièces de doigts de B5).

L'empreinte, seule à changer : `fr3d/blender/enveloppes.py` v2 `73ccf4a58b93…` → **v3
`565537738967b9aa5bff0dd15d55acc881886ecb0287eb1fe076559509900d7c`**, identique à celle du build, les 12 composantes
(nouvelles : `jeu_minimal_cm 773a15ec53a8`, `rayons 1d3fa23c1b96`, `retraits_phalanges d4a86a379c0e` ; les neuf
autres inchangées depuis § 19.2).

`build.controles_enveloppes` seul : FR3DV2-24 1 à 8, FR3DV2-26 9, vue, scène du balayage **OK** ; « FR3DV2-30 — 10 » :
**succès inattendu** de l'échec attendu — le marqueur est retiré au § 20.4.

### 20.4 Marqueurs d'échec attendu retirés (FR3DV2-30)

Les deux marqueurs de FR3DV2-30, retirés **parce que le contrôle passe** (pas avant) :

- `build.py`, étape « FR3DV2-30 — 10 » : redevient un contrôle ordinaire (`controle_empreinte_charnieres`, un écart =
  une erreur) ;
- `tests/test_empreinte_enveloppes.py::TestArtefactPublie` : `@unittest.expectedFailure` retiré.

Vérifié : `build.controles_enveloppes` seul, **12 étapes OK, 0 échec** (dont « FR3DV2-30 — 10 ») ;
`test_*enveloppe*.py` **125 tests OK**, aucun échec attendu, aucun succès inattendu. Il n'y avait aucun autre marqueur
lié à FR3DV2-30 dans `build.py` ni `tests/`.

**Restent marqués, inchangés** : les deux oppositions de **FR3DV2-27** (`tests/test_main.py`, deux
`expectedFailure` ; étape du build § 10.11 qui exige leur échec) — elles appartiennent au ticket suivant.
`test_main.py` : 59 tests, OK (2 échecs attendus).

### 20.5 Ce qui reste

- Le **build complet**, une fois, dans la session finale : attendu vert avec seulement les deux échecs attendus de
  FR3DV2-27 ; puis la fusion (Pepper).
- Rien touché à la géométrie (ni `s`, ni l'axe, ni les butées, ni les longueurs, ni le plancher 0,10, ni la marge
  0,21) ; la MCP de l'auriculaire reste à 0,87 provisoire (FR3DV2-27).
