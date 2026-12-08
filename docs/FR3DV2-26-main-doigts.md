# FR3DV2-26 — enveloppes de `main.L` et des doigts : échantillonnage de surface, grille par segment

Branche `fr3dv2-26-main-doigts`, partie de `origin/main = 7d2c8c0` (phase 1 de FR3DV2-24 fusionnée : 8 segments publiés,
`main.L` `reporté`). Méthode de référence : `docs/FR3DV2-24-enveloppes.md` (§§ 1 à 3.9, révision 5). Ce qui n'est pas
redit ici est inchangé : pose de référence, silhouette, zones de compression (révision 3), poses admissibles (§ 2.2,
τ = 0,3 cm), **seuil fixe** `2 m = 0,35 cm` avec **m = 0,175 cm**, sans dépendance à Δt ni à Δ_grille, plafond 4,5 cm.

**Ordre d'écriture.** Les §§ 1 à 4 sont écrits et committés **avant tout chiffre** ; les résultats (§ 5 et suivants)
viennent dans un commit séparé. Code : `fr3d/blender/enveloppes_surface.py` (calcul, Blender), règle exécutable
`fr3d/checks/enveloppes.REGLE_SURFACE`, contrôle 9 (`fr3d/checks/enveloppes.controle_surfacique`).

## 1. Pourquoi pas le balayage volumique

Le balayage de FR3DV2-24 pose une grille de pas `h = 0,5 cm` dans le repère de l'os et lit l'ossature du segment par
son champ de distance à ce pas. Les cotes de B5 (`fr3d/articulations/b5_main.py`) : rayon des phalanges **0,28 / 0,25 /
0,22 cm** (diamètre 0,44 à 0,56 cm), bec de butée **0,10 cm**, jeu axial 0,05 cm, entraxe des doigts 1,75 cm. Un
doigt fait donc **une maille** de diamètre : le champ trilinéaire à 0,5 cm ne sait pas où est sa surface (`d_A` y est
faux de l'ordre de la demi-maille), et la carte des épaisseurs, faite d'un axe poignet → MCP et de rayons
perpendiculaires, ne suit pas cinq doigts qui divergent. C'est pour cela que `main.L` était sorti de la passe.

## 2. La règle — écrite avant de mesurer

### 2.1 Un point de surface devient un nœud

- **Échantillons de peau.** Sur chaque pièce du site (maillage fermé, repère de l'os au repos), des points tirés
  uniformément par aire (graine fixe 26), puis **un seul par case** d'un pavage de pas `δ_s` (le plus proche du centre de
  la case) : la densité est fixée par `δ_s`, pas par le maillage. Chaque point porte la **normale sortante** de sa
  facette.
- **Peau, pas soudure.** Un point qui tombe **dans une autre pièce** du même site (à 0,02 cm le long de sa normale)
  n'est pas de la peau : il est écarté (les pièces se recouvrent aux charnières).
- **Nœuds radiaux.** Sur la normale de l'échantillon `p`, les nœuds `x_k = p + t_k n`, `t_k = k · δ_r`, `δ_r = 0,05 cm`
  (le pas de rayon de la carte, `pas_rayon_cm`), de `t = 0` jusqu'au plafond **4,5 cm**. C'est le seul endroit où le
  calcul lit l'espace : **il n'y a pas de volume autour du maillage**.
- **Distance à sa propre ossature, exacte.** `d_A(x)` est lue sur l'arbre BVH du site (plus proche point du maillage,
  signe par la normale), pas sur un champ : c'est ce qu'un doigt d'une maille exige.

### 2.2 Ce que « libre » veut dire le long de la normale

Un nœud `x` est **libre** si, comme un nœud de gabarit de FR3DV2-24 :
1. il est hors de l'ossature du segment : `d_A(x) ≥ 0` ;
2. il est dans le corps : la silhouette, lue à la pose de référence, est ≥ 0 en `x` ;
3. pour toute paire `(A, B)` de la zone de compression et toute pose échantillonnée `q` :
   `s(x) = min d_B(T_AB(q) x) − d_A(x) ≥ 2 m = 0,35 cm`.

La **longueur libre** `ℓ(p)` est la distance de `p` au **premier nœud non libre** de sa normale, moins `δ_r`
(arrondie au pas : `ℓ = t_{k₁ − 1}`, `k₁` le premier nœud qui échoue ; `ℓ = 0` si le premier nœud au-delà de la peau
échoue). Un nœud au-delà d'un nœud non libre **ne compte pas**, même s'il redevient libre : la coque est d'un seul
tenant le long de la normale. Si tout est libre jusqu'au plafond, la cause est « portée ».

**Ce qui remplace la carte des épaisseurs : le champ `ℓ` sur la peau**, une valeur par échantillon, avec sa cause
(silhouette, ossature propre, voisin nommé, portée). Pour la lecture : statistiques par **zone de la main** (paume,
dos, bords, chaque doigt par sa phalange), lues sur la pièce qui porte l'échantillon. Pas de stations ni de secteurs.

### 2.3 Paires et poses — rien de neuf, rien de retiré

Les paires sont celles des zones de compression (révision 3) qui touchent `main.L` ou `doigts.L` :
- **poignet** (B4 balayé) : avant-bras, radius, carpe, main, doigts (toutes les paires) ;
- **bras contre la hanche** (A1 seule, bras pendant) : main et doigts contre bassin, lombaires 1 à 3, cuisse.L ;
- `main.L / doigts.L` : 0 DDL entre elles (B5 au repos, § 2.1 de FR3DV2-24) — **une pose**, le repos (et la référence) ;
  le voisin y est lu **exactement** (BVH), pas sur son champ à 0,5 cm.

**Poses.** Ce sont les poses déjà **évaluées** du balayage FR3DV2-24 (admissibilité, projection en 6 bissections),
relues dans ses résultats, niveau par niveau. Pour une paire `doigts.L / X` que FR3DV2-24 n'a pas calculée (X n'est pas
un segment calculé : radius, carpe, lombaires), on prend les poses évaluées de `main.L / X` : mêmes DDL (les doigts
sont solidaires de la paume), et l'ensemble admissible de `main.L / X` **contient** celui de `doigts.L / X` (les tests
de `main.L` sont un sous-ensemble). Sens prudent : une pose gardée à tort entame plus, jamais moins.

**Champs des voisins.** Ceux du cache FR3DV2-24 (pas 0,5 cm), sauf pour `main.L / doigts.L` (BVH exact). Les voisins
balayés (bassin, cuisse, lombaires, avant-bras, radius, carpe) ont des pièces de plusieurs centimètres : le pas 0,5 cm
les résout ; ce qu'il ne résolvait pas, c'était la main elle-même, côté `A`.

### 2.4 Grille par segment : un pas pour la paume, un pas pour les doigts

| segment | `δ_s` (pas de peau) | raison |
|---|---:|---|
| `main.L` (paume, métacarpiens, support du pouce) | **0,5 cm** | plaque de 1,2 cm d'épaisseur, barres de rayon 0,28 cm : le pas des autres segments (`h`) donne déjà ≥ 2 nœuds par épaisseur de plaque |
| `doigts.L` (phalanges, charnières, pouce) | **0,1 cm** | **5 fois plus fin**. Il doit résoudre : la phalange distale (rayon 0,22 cm, circonférence 1,38 cm → ≈ 14 échantillons par tour) ; le **bec** de butée (rayon 0,10 cm : un échantillon au moins sur son arrondi) ; les joues de charnière (0,20 cm) ; et le seuil lui-même (`2 m = 0,35 cm` : le pas doit être ≤ m = 0,175 cm pour qu'une poche de la taille du seuil ne passe pas entre deux échantillons) |

Le pas radial `δ_r = 0,05 cm` est le même pour les deux (≤ m / 3).

### 2.5 Convergence n → n+1, au seuil fixe

Niveaux : ceux de FR3DV2-24, emboîtés ; le niveau `n` d'une paire est l'ensemble de ses poses des niveaux ≤ n ; une
paire qui n'a pas de niveau `n` (criblée au niveau 0) garde son dernier niveau calculé. Production : niveau 2 ; si le
critère n'est pas tenu au pas 1 → 2, il est jugé au pas 2 → 3 (dernier niveau calculé, pas de balayage neuf).

La grandeur qui remplace la carte : **la longueur libre `ℓ(p)` de chaque échantillon**, parce que c'est l'épaisseur que la
coque utilisera à cet endroit de la peau, mesurée sur la normale — exactement ce qu'était une case de la carte, sans
l'axe. Critère (les chiffres de la révision 5) :
- **`ℓ`** : `max_p |ℓ_{n+1}(p) − ℓ_n(p)| ≤ 0,25 cm` ;
- **champ** : sur les nœuds radiaux dont `s` est sous le plafond à l'un des deux niveaux, **p99** de
  `|s_{n+1} − s_n| ≤ 0,25 cm` (maximum publié).

Les deux : `convergé`. Le volume (Σ `ℓ · δ_s²`, publié pour lecture) **ne juge pas**. **Un segment dont le volume bouge
de plus de 1 % entre n et n+1 s'arrête et se discute** (demande du ticket) : le chiffre est publié et la passe ne va
pas plus loin pour lui.

### 2.6 Règle prudente à trois statuts, sans marge ajoutée

Valeur prudente d'un nœud = **min(plus petite marge admissible observée, plus petite borne basse réelle)** ; sans borne
réelle, **« non prouvé »**. Aucune preuve de complétude n'est calculée dans cette passe : aucun nœud n'a de borne réelle.

- **Poches** : les échantillons dont `ℓ` bouge de plus de 0,25 cm au dernier pas. Leurs nœuds (de la peau jusqu'à
  `ℓ_n`) sortent ; `ℓ` publié = 0. Statut de chaque poche, **un des trois, jamais deux** :
  - **`contact mesuré`** : `ℓ = 0` au dernier niveau, la pose témoin est admissible et entame jusqu'à la peau ;
  - **`non prouvée, retirée par prudence`** : tout autre échantillon qui bouge (pas de borne réelle) ;
- **Poses de la table hors balayage** : statut **`retirée sur mesure, pose de la table hors balayage`** (§ 2.7).
- Le statut de grille (`convergé` / `non convergé`) et la prudence (`aucune` / `poches retirées` / `retraits hors
  balayage`) sont **deux champs séparés**, comme pour les autres segments. `non convergé` n'est admis qu'avec
  `poches retirées` **et** un champ qui tient (p99 ≤ 0,25 cm).

### 2.7 La dette rejouée, et toutes les entrées de la table qui touchent la main

Les unités de la table des dégagements dont un témoin est sur `main.L` ou `doigts.L` sont classées par
`classer_recoupement` comme le reste (§ 7.6–7.7 de FR3DV2-24), une entrée à la fois :
- **cas 1** (inadmissible) : sort ;
- **cas 0** (admissible, couverte par le balayage) : sa marge est calculée sur les nœuds radiaux ; **le calcul
  s'arrête** si elle retire un seul nœud du gabarit publié ;
- **cas 2** (admissible, non couverte) : la marge observée à la pose fait sortir les nœuds sous le seuil ; statut
  `retirée sur mesure, pose de la table hors balayage`.

**La pose « main en bec, bras écarté »** (`A1_lombaire/centre/inclinaison_gauche/FR2_sq_main_index_ipd_bec_flexion.L /
D13_thigh.L` : A1 inclinaison gauche 37° + B2.L abduction 13°), sortie du contrôle 8 au motif qu'elle relève de
`main.L`, revient ici côté **doigts** : `doigts.L / cuisse.L` à cette pose, sur la grille fine.

**Traçabilité** (identique au reste) : par entrée, la liste de ses nœuds (échantillon, rang radial), la **zone** de
chaque nœud (qui remplace la case : pièce porteuse et zone de la main), le statut ; par nœud, les entrées qui le
retirent ; le décompte des nœuds retirés par plusieurs poses.

**La dette de phase 2 ne se rouvre pas** : les poses admissibles hors table (§ 7.6 de FR3DV2-24) restent en phase 2 ;
on ne retourne pas au balayage pour elles.

## 3. Contrôle 9 (build, Python pur, sur l'artefact)

Pour chaque segment surfacique : pas `δ_s`, `δ_r`, marge et seuil = ceux de la règle ; statut de grille redonné par le
critère du § 2.5 depuis les chiffres publiés ; poches = exactement les échantillons qui bougent de plus de 0,25 cm, `ℓ`
publié nul sur chacune, statut ∈ {contact mesuré si `ℓ_n = 0`, non prouvée sinon} ; `prudence_appliquee` redonnée ;
chaque nœud retiré par une pose de la table a un rang radial ≤ `ℓ` d'avant et ≥ `ℓ` publié de son échantillon ; aucun
cas 0 ne retire de nœud ; `ℓ` publié ≥ 0 et ≤ plafond. Chaque vérification a son test rouge.

## 4. Ce que ce calcul ne fait pas

Aucune coque dessinée, aucune pièce déplacée. Les doigts restent au repos (B5 non balayé : les poses de flexion des
doigts sont une dette nommée, elles ne sont pas inventées ici). Pas de preuve de complétude. Pas de nouveau balayage :
seules les poses déjà évaluées sont relues ; le budget de temps (§ 5) en dépend.
