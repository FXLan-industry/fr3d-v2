# FR3DV2-30 — sections des charnières des doigts : peau locale, rayon de section, marge

Branche `fr3dv2-30-sections-charnieres`, partie de `origin/main = 3f93800` (merge de la PR #30). **SHA de référence de
la passe : `3f93800`** (`longueur_main` = 18,1831 cm, auriculaire × 1,078172). Passe de **méthode et de mesure** :
**aucun rayon, aucune section, aucune butée, aucune longueur n'est modifié** ; `enveloppes.json` et les lignes de base
ne sont pas régénérés ; l'arche palmaire (FR3DV2-27) n'est pas traitée. Le tableau est soumis à Pepper.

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
  d'orientation du pouce en désaccord (> 30°).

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
4. **Contrôle d'orientation du pouce** (§ 2, anomalies, > 30°) : l'angle publié est celui entre `e_ws` (côté de la
   flexion, par l'axe principal) et la direction de l'index ; il est publié pour chaque charnière du pouce **même sans
   peau exploitable**.
