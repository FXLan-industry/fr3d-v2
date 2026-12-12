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
| `main.L` (paume, métacarpiens, support du pouce) | ~~0,5 cm~~ **0,1 cm (révision 1, § 2.8)** | *passe 1 :* plaque de 1,2 cm d'épaisseur, barres de rayon 0,28 cm : le pas des autres segments (`h`) donne déjà ≥ 2 nœuds par épaisseur de plaque |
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

## Révision 1 (décisions de Pepper, 2026-12-09) — écrite et commitée avant tout chiffre d'enveloppe

Après la première passe (§ 5, arrêtée), Pepper a tranché deux points de méthode. Les §§ 2.8 à 2.10 ci-dessous **remplacent**
la lecture du corps du § 2.2 (condition 2), la ligne `main.L` du tableau du § 2.4, et la règle d'arrêt du § 2.5. **Le
reste des §§ 2.1 à 2.7 est inchangé.** Les chiffres de la passe refaite viennent dans un commit séparé (§ 7).

### 2.8 La silhouette lue sur son maillage, par BVH, au pas des doigts

**Ce qui change, exactement.** Seule la **condition 2** du § 2.2 (« le nœud est dans le corps ») change de lecture :

| | avant (§ 5) | révision 1 |
|---|---|---|
| source | champ de distance signée de la silhouette, **pas 0,5 cm** (cache FR3DV2-24), lu en trilinéaire | **maillage de la silhouette** (arbre BVH de `site_scene`, le même maillage que celui dont le champ était tiré) |
| signe au point de peau `p` | celui du champ interpolé | **parité** de trois rayons parallèles aux axes, vote à 2 sur 3 (la règle de `dedans_vote`, qui fait le champ lui-même) |
| le long de la normale | valeur du champ à chaque nœud | **croisements exacts** du maillage par le rayon `p + t n`, de `t = 0` au plafond + 0,1 cm ; `p + t n` est dans le corps si `dedans(p)` XOR (nombre de croisements dans `]0 ; t]` impair) |
| erreur sur la position de la peau | de l'ordre de la demi-maille (≤ 0,25 cm), **plus que le rayon d'une phalange** | aucune hors l'arrondi au pas radial : ≤ `δ_r = 0,05 cm` |

**Pas.** `δ_s = 0,1 cm` et `δ_r = 0,05 cm`, **pour `main.L` comme pour `doigts.L`** : la paume passe de 0,5 à 0,1 cm (12 236
échantillons au lieu de 430), le tableau du § 2.4 est révisé en ce sens. La lecture BVH ne vaudrait rien sur une peau de
paume échantillonnée à 0,5 cm, plus grossière que l'écart à mesurer.

**Ce qui ne change pas** : la condition 1 (ossature propre, `d_A` par BVH, déjà exacte) ; la condition 3 (voisins : champs
du cache à 0,5 cm, sauf `main.L / doigts.L` en BVH exact, § 2.3) ; les poses et les niveaux (§§ 2.3, 2.5) ; **le seuil
fixe `2 m = 0,35 cm`, la marge `m = 0,175 cm`** ; la **règle prudente** (§ 2.6 : min de la marge admissible observée et
de la borne réelle ; pas de borne réelle → « non prouvé ») ; **les trois statuts** (`contact mesuré`, `non prouvée,
retirée par prudence`, `retirée sur mesure, pose de la table hors balayage`) ; statut de grille et `prudence_appliquee`
séparés ; le **plancher de −1 cm de la révision 5 bis** (le champ `s` est lu dans `[−1 ; plafond]`) ; les critères de
`ℓ` (0,25 cm) et du champ (p99 0,25 cm) ; le traitement de la table (§ 2.7).

**Le critère qui dit si la lecture est assez fine — posé ici, avant le chiffre** (`fr3d/checks/enveloppes.critere_lecture`).
La lecture BVH est retenue pour un segment si les trois tiennent :
- **(a) accord avec le champ là où le champ est sûr** : sur tous les nœuds radiaux évalués où le champ à 0,5 cm vaut
  `|corps| ≥ h = 0,5 cm` (au-delà de l'erreur d'interpolation, ≤ h·√3/2 = 0,43 cm), le statut dedans/dehors BVH est le
  même que le signe du champ : **0 désaccord admis** (un désaccord serait une faute de parité, pas une finesse) ;
- **(b) stabilité au demi-pas radial** : la longueur libre des conditions fixes (1 et 2, indépendantes de la pose)
  `ℓ_fixe` recalculée avec `δ_r / 2 = 0,025 cm` ne s'écarte, **sur aucun échantillon**, de plus d'un pas radial
  (`0,05 cm`) de celle à `δ_r`. Au-delà, une peau ou une ossature plus fine que `δ_r` passe entre deux nœuds ;
- **(c) parité nette** : le vote de parité au point de peau est **unanime (3 sur 3) sur ≥ 99 %** des échantillons.

Un segment dont la lecture ne tient pas le critère **s'arrête** (artefact d'arrêt, motif « § 2.8 »), rien n'est publié.

**Diagnostic publié avec la lecture** (pour lecture, ne juge rien) : nombre d'échantillons de peau **hors du corps** à
`t = 0` (l'ossature B5 dépasse la peau de référence) et de combien (distance exacte à la silhouette, moyenne / médiane /
max). **Si `ℓ` reste nul après cette révision**, rien n'est ajusté : c'est la question du **dimensionnement de B5 face à
la peau de référence** qui s'ouvre (rayon des phalanges contre doigts de la silhouette), posée dans le rapport — pas avant.

**La main pendante contre la cuisse (cause secondaire du § 5.2) reste telle quelle** : si la main se vide encore, on le
mesure (voisin qui arrête `ℓ`, par niveau) ; la pose n'est pas déplacée pour faire passer un contrôle.

### 2.9 Juge du volume : 1 % relatif, et un plancher absolu

1 % d'un volume de 0,3 cm³ est sous ce que la grille sait résoudre. On **garde** le 1 % relatif et on ajoute un
**plancher absolu**, fixé ici avant les chiffres : **plancher = surface de peau du segment × δ_s / 10**.

**Surface de peau** : Σ sur les pièces du site de (aire de la pièce × part des tirages uniformes par aire qui sont de la
peau, § 2.1 « peau, pas soudure »), graine 26. Calcul sur la seule géométrie B5 (ni silhouette, ni poses, ni cache) :
`enveloppes_surface.py --surface` → `out/surface/surfaces.json`.

| segment | aire brute des pièces | tirages (dont peau) | **surface de peau** | δ_s | **plancher = S × δ_s / 10** |
|---|---:|---:|---:|---:|---:|
| `doigts.L` | 202,79 cm² | 81 174 (70 374) | **175,81 cm²** | 0,1 cm | **1,758 cm³** |
| `main.L` | 143,08 cm² | 57 250 (48 015) | **120,00 cm²** | 0,1 cm | **1,200 cm³** |

**Le volume converge entre n et n+1 si l'écart passe sous l'UN des deux** : `|ΔV| / V_n ≤ 1 %` **ou** `|ΔV| ≤ plancher`.
Sinon la règle d'arrêt du § 2.5 joue (le segment s'arrête et se discute, rien n'est publié).

**Le plancher ne dispense de rien** : `ℓ` (max |Δℓ| ≤ 0,25 cm) et le champ (p99 ≤ 0,25 cm) restent **obligatoires tous les
deux**, chacun avec son critère ; ils seuls décident `convergé` / `non convergé` (§ 2.5) et les poches (§ 2.6). Le volume
ne fait qu'arrêter.

*Constat écrit avant les chiffres* : le plancher des doigts (1,758 cm³) dépasse le volume entier mesuré au niveau 0 lors de
la passe 1 (1,114 cm³, § 5.1, silhouette au champ). Si la passe refaite donne des volumes du même ordre, **le volume ne
pourra plus arrêter `doigts.L`** et ce sont `ℓ` et le champ seuls qui jugeront. C'est l'effet voulu de la décision
(« 1 % de 0,3 cm³ est sous la résolution »), pas un contournement.

### 2.10 Contrôle 9, ce qui s'ajoute

Pour chaque segment publié : la lecture est celle de la règle et tient le critère du § 2.8 ; `surface_cm2` et
`plancher_volume_cm3` sont publiés et `plancher = surface × δ_s / 10` ; aucun pas jugé n'a un volume qui bouge au-dessus
des deux seuils (sinon la règle d'arrêt aurait dû jouer). Pour un segment arrêté : l'arrêt est justifié par un pas dont le
volume dépasse **les deux** seuils (plancher recalculé depuis la surface publiée), **ou** par une lecture qui ne tient pas
le critère. Chaque vérification a son test rouge (`tests/test_enveloppes_surface.py`).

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

## 5. Résultats de la passe 1 (avant la révision 1) — la règle d'arrêt a joué pour les deux segments

*Écrit après le commit de la méthode (`4f88a38`).* Calcul : `fr3d/blender/enveloppes_surface.py`, un processus Blender
par segment, sur le cache et les résultats de FR3DV2-24 (aucun balayage neuf) : **58 s** (`main.L`) et **75 s**
(`doigts.L`). Assemblage en Python pur (`--assembler`), quelques secondes. Chiffres bruts :
`fr3d/articulations/enveloppes_main_doigts_arret.json`.

**Une correction de mon code, pas de la règle.** Le premier assemblage lisait le champ `s` sans le plancher de −1 cm de la
révision 5 bis (« ce qui n'est pas redit est inchangé », § 0) : des nœuds figés sous −1 cm comptaient pour leur valeur de
gel, arbitraire. Corrigé avant toute conclusion ; le verdict ne change pas (c'est le volume qui arrête, ci-dessous).

### 5.1 Les chiffres

| segment | échantillons de peau | nœuds radiaux | volume ℓ·δ² aux niveaux 0 / 1 / 2 / 3 (cm³) | pas 1 → 2 : volume / ℓ max / p99 champ | pas 2 → 3 : volume / ℓ max / p99 champ |
|---|---:|---:|---|---|---|
| `doigts.L` (δ_s 0,1 cm, 103 pièces) | 16 950 | 70 938 | 1,114 / 0,574 / 0,444 / 0,346 | **−22,6 %** / 0,20 cm / 0,148 cm | −22,1 % / 0,15 cm / 0,358 cm |
| `main.L` (δ_s 0,5 cm, 30 pièces) | 430 | 11 187 | 4,425 / 2,150 / **0,000** / 0,000 | **−100 %** / 1,00 cm / 1,005 cm | 0 % / 0,00 cm / 0,344 cm |

**Verdict (§ 2.5, écrit avant) : les deux segments bougent de plus de 1 % au pas 1 → 2 ; ils s'arrêtent et se
discutent. Rien n'est publié dans `enveloppes.json`** ; `main.L` y reste `reporté` (le contrôle 9 le vérifie), et
`doigts.L` n'y entre pas. Le statut de grille et la prudence ne sont donc pas attribués : il n'y a pas d'enveloppe à
qualifier. Pour `doigts.L`, `ℓ` tient le critère (0,20 cm ≤ 0,25) et le champ aussi au pas 1 → 2 (0,148 cm) : **c'est
le volume seul qui l'arrête**, sur un volume minuscule.

### 5.2 Ce qui arrête `ℓ`, échantillon par échantillon

| segment, niveau | `ℓ > 0` | cause « silhouette » | « ossature propre » | « voisin » (qui) |
|---|---:|---:|---:|---|
| doigts.L, 0 | 673 | 14 134 | 1 012 | 1 804 (main.L 1 059, cuisse.L 745) |
| doigts.L, 2 | 337 | 14 104 | 1 012 | 1 834 (cuisse.L 1 115, main.L 719) |
| doigts.L, 3 | 283 | 14 099 | 1 012 | 1 839 (cuisse.L 1 168, main.L 671) |
| main.L, 0 | 52 | 207 | 1 | 222 (cuisse.L 145, carpe 34, radius 29, doigts 14) |
| main.L, 2 | **0** | 196 | 0 | 234 (cuisse.L 195, carpe 19, radius 12, doigts 8) |

**Lecture.**
1. **La silhouette, pas les voisins, est la première cause** : 83 % des échantillons de doigts (14 104 / 16 950) et 46 %
   de ceux de la paume ont `ℓ = 0` parce que le **premier nœud** (0,05 cm au-dessus de l'ossature) est **hors du corps**.
   L'ossature B5 touche ou dépasse la peau de référence de la main. Et la silhouette est lue sur **son champ à 0,5 cm**
   (cache FR3DV2-24) : la grille fine de la peau des doigts mesure son propre côté au 1/10 mm, mais elle lit le corps à
   la même maille d'un demi-centimètre qui avait fait sortir `main.L` du volumique. *Ce n'était pas écrit dans la méthode
   (§ 2.2 dit « la silhouette, lue à la pose de référence ») et c'est le point faible.*
2. **Le reste est la main pendante contre la cuisse** (A1 seule) : chaque niveau de la grille de A1 rapproche des poses
   de contact, la cuisse grignote les derniers échantillons libres, et sur un volume de 0,3 à 1 cm³ chaque pas en retire
   un cinquième. Le **même mécanisme** qu'avant_bras.L et cuisse.L (§ 7.2–7.5 de FR3DV2-24), vu de la main.
3. **`main.L` à 0** au niveau 2 : aucune peau de paume n'est libre de 0,35 cm (seuil) à la fois du corps et de la cuisse
   dans toutes les poses balayées. Ce n'est pas un défaut de convergence de `ℓ` (il est nul et stable de 2 à 3), c'est
   l'absence d'enveloppe.

### 5.3 La dette rejouée : « main en bec, bras écarté »

`A1_lombaire/centre/inclinaison_gauche/FR2_sq_main_index_ipd_bec_flexion.L / D13_thigh.L`, côté `doigts.L`, paire
`cuisse.L / doigts.L`, pose A1 inclinaison 37° + B2.L abduction 13° : **cas 2** (admissible, B2.L.abduction hors des
DDL balayés de la zone « bras contre la hanche »). Marge observée sur la grille fine : **30 999 nœuds radiaux sous le
seuil**, marge minimale **−4,61 cm** (les doigts dans la cuisse). **Aucun n'est dans l'enveloppe du niveau 2** :
les échantillons qu'elle touche sont déjà à `ℓ = 0`. Elle ne retire donc rien de plus ; elle aurait retiré au statut
`retirée sur mesure, pose de la table hors balayage` si une enveloppe existait là.

Les **31 unités** de la table qui touchent la main sont classées par `classer_recoupement`, une entrée à la fois
(artefact d'arrêt, `classement_table` et `marge_observee_table`) : `doigts.L` 14 (12 cas 2, 2 cas 0), `main.L` 17
(10 cas 2, 7 cas 0) ; **aucun cas 1**, **aucun cas 0 ne retire de nœud**, et **aucune unité ne retire un nœud de
l'enveloppe du niveau 2** (elle est vide là où elles portent). Décompte des nœuds retirés par plusieurs poses : 0.

### 5.4 `main.L` n'est pas un segment comme les autres

**L'échantillonnage surfacique a rendu possible ce que le volumique ne rendait pas : mesurer l'espace libre au-dessus
de chaque phalange (pas 0,1 cm, d_A exact) au lieu d'une maille de 0,5 cm plus grosse que le doigt — et c'est ce qui
montre qu'il n'y a presque rien à mesurer : à cette résolution, la peau de référence colle à l'ossature B5, et le corps
lu à 0,5 cm suffit à vider l'enveloppe.**

## 6. Ce qui reste, et ce qui est à trancher (pas tranché ici)

1. **La silhouette de la main au pas des doigts.** Lire le corps par son maillage (BVH exact), comme `d_A`, au lieu du
   champ à 0,5 cm. C'est une révision de méthode (§ 2.2), à écrire avant calcul ; coût : quelques secondes de plus
   par segment (70 938 nœuds). Si l'ossature B5 dépasse réellement la peau, `ℓ` restera nul : ce sera alors une
   question de **dimensionnement de B5** (rayon des phalanges contre épaisseur des doigts de la silhouette), pas
   d'enveloppe.
2. **La règle d'arrêt « 1 % du volume »** juge mal un volume de 0,3 à 1 cm³ : pour `doigts.L`, `ℓ` et le champ tiennent
   au pas 1 → 2, et le volume perd 0,13 cm³. À discuter : garder le volume comme juge (il a arrêté), ou revenir à
   `ℓ` + champ (révision 5) avec le volume publié seulement, comme pour les autres segments.
3. **Main pendante contre la cuisse** : même nature que les poches d'avant_bras.L et de cuisse.L — zone de compression,
   place de la sous-couche souple de la phase 2.
4. **Phase 2, inchangé** : les poses admissibles hors table (§ 7.6 de FR3DV2-24) ne rouvrent pas le balayage ; la
   flexion des doigts (B5) n'est toujours pas balayée.

## 7. Passe 2, après la révision 1 (chiffres) — la lecture ne tient pas le critère du § 2.8 : les deux segments s'arrêtent

*Écrit après le commit de la révision (`ba1773c`).* Mêmes entrées que la passe 1 (cache et poses de FR3DV2-24, aucun
balayage neuf), δ_s = 0,1 cm et δ_r = 0,05 cm pour les deux segments, silhouette lue par BVH. Chiffres bruts :
`fr3d/articulations/enveloppes_main_doigts_arret.json` (remplacé). Diagnostic de la lecture (script hors dépôt, nœud par
nœud) : décrit ci-dessous.

### 7.1 Une correction de mon code, pas de la règle — attrapée par le critère (a)

Première exécution : le critère (a) a donné **621** (doigts) et **1 286** (paume) désaccords avec le champ là où celui-ci
est sûr. Diagnostic nœud par nœud : **dans 100 % des cas, le vote de parité à 3 axes fait AU nœud donne raison au champ,
pas au rayon**. Les nœuds sont loin de la peau (médiane 1,1 cm, max 3,2 cm), et ils se concentrent sur **15** (doigts) et
**31** (paume) échantillons. Le rayon le long de la normale avait **manqué un croisement** en passant par une arête ou un
sommet, et toute la suite du rayon était lue à l'envers. Correction, qui reste dans la méthode du § 2.8 : au bout du
rayon, la parité prédite par les croisements doit être celle du vote à 3 axes. Sinon le rayon est relancé, décalé de
1e-4 cm perpendiculairement (la convention de `DECALAGE_RAYON`) ; sans accord après 3 décalages, l'échantillon est lu par
vote nœud par nœud. Les deux nombres sont publiés (`rayons_relances_decales`, `echantillons_lus_par_vote_au_noeud`). Après
correction : **0 désaccord** sur les deux segments. Le critère n'a pas été touché ; c'est lui qui a trouvé la faute.

### 7.2 Le critère (b) ne tient pas : `ℓ` n'est pas stable au demi-pas radial sur une frange d'échantillons

| segment | (a) désaccords / nœuds sûrs | (b) écart max de `ℓ_fixe` à δ_r/2 (p99) | échantillons au-delà de δ_r | (c) vote unanime | **lecture** |
|---|---:|---:|---:|---:|---|
| `doigts.L` | 0 / 50 796 *(passe 1 : 621)* | **3,55 cm** (0,025) | **42 / 16 950** (0,25 %) | 0,99994 | **non tenue** |
| `main.L` | 0 / 230 335 *(passe 1 : 1 286)* | **4,5 cm** (0,025) | **93 / 12 236** (0,76 %) | 0,99992 | **non tenue** |

*(les colonnes (b) et (c) sont celles de l'exécution corrigée ; les écarts max sont identiques avant et après la correction)*

**Ce qu'ils sont.** Doigts : 24 cas « silhouette » aux deux pas, 13 où la cause change (silhouette ↔ ossature propre),
5 « ossature propre » ou « portée » → « ossature propre ». Paume : 29 « ossature propre » aux deux pas, 35 où la cause
change, 16 « silhouette » aux deux pas, 13 « portée » → autre chose. Le cas type (doigts, `pouce_mc`) : `ℓ = 2,30 cm` au
pas 0,05 et `ℓ = 0` au pas 0,025. Le point de peau est **à moins d'un pas radial hors de la peau de référence** : à
0,025 cm le premier nœud est encore dehors (`ℓ = 0`), à 0,05 cm il est déjà rentré (`ℓ = 2,3`). Le même mécanisme
vaut pour l'ossature propre, quand une pièce voisine du segment passe à moins de 0,05 cm le long de la normale.
**`ℓ` est discontinu en ces points : un seul nœud décide entre 0 et plusieurs centimètres.** Le critère (b) a été
écrit pour cela, et il dit que **0,05 cm ne résout pas la lecture sur ces échantillons**.

**Verdict (§ 2.8, écrit avant) : la lecture ne tient pas le critère pour les deux segments ; ils s'arrêtent, rien n'est
publié.** Le point d'arrêt est nommé dans l'artefact : `regle` = « § 2.8 : critère de finesse de la lecture non tenu ».
Le critère n'est ni assoupli ni retouché après coup ; δ_r n'est pas changé pour le faire passer.

### 7.3 Les chiffres de la passe, quand même (pour lecture : ils ne publient rien)

Durées : `doigts.L` environ 80 s (71 831 nœuds radiaux), `main.L` environ 6 min (329 094 nœuds ; cuisse 79 s, bassin
114 s, avant-bras 77 s), les deux en parallèle. Le plancher (§ 2.9) vient de la surface publiée dans l'artefact.

| segment | volume niveaux 0 / 1 / 2 / 3 (cm³) | `ℓ` moyen / max / nul au niveau 2 | pas 1 → 2 : ΔV (rel. / abs.) ; ℓ max ; champ p99 / max | pas 2 → 3 : ΔV ; ℓ max ; champ p99 / max | plancher | volume converge ? |
|---|---|---|---|---|---:|---|
| `doigts.L` | 1,161 / 0,605 / 0,470 / 0,371 | 0,0028 / 0,40 / **16 598 sur 16 950** | −22,3 % / **−0,135** ; 0,20 ; 0,148 / 0,467 | −21,1 % / −0,099 ; 0,15 ; 0,352 / 0,605 | 1,758 | **oui** au pas 1 → 2 (sous le plancher) |
| `main.L` | 4,820 / 2,620 / **0,004** / 0,002 | 0,0000 / 0,05 / **12 229 sur 12 236** | −99,8 % / **−2,616** ; **2,00** ; **1,034** / 1,505 | −50 % / −0,002 ; 0,05 ; 0,306 / 0,679 | 1,200 | **non** au pas 1 → 2 (au-dessus des deux seuils) |

**Statut de convergence et prudence, séparés** (ce qu'ils seraient si la lecture tenait ; non attribués, rien n'est publié) :
- `doigts.L` : `ℓ` (0,20 ≤ 0,25) et champ (p99 0,148 ≤ 0,25) **tiennent au pas 1 → 2** et le volume passe sous le
  plancher → **`convergé` au niveau 2**, `prudence_appliquee` = **`aucune`** (0 échantillon qui bouge) ; aucune unité
  de la table ne retire de nœud. **Ce qui l'arrête est le seul critère de lecture (b).**
- `main.L` : arrêtée **deux fois**. La lecture ne tient pas, et la règle d'arrêt du volume joue au pas 1 → 2
  (−2,616 cm³ > plancher 1,200 et > 1 %). Indépendamment, `ℓ` (2,0 cm) et le champ (p99 1,03 cm) ne convergent pas au
  pas 1 → 2, et au pas 2 → 3 le champ reste au-dessus du critère (p99 0,306 > 0,25). Il n'y aurait **aucun statut admis**
  (non convergé avec un champ instable).

**Ce qui arrête `ℓ` (cause au premier nœud non libre, niveau 2).** Doigts : silhouette 14 068, ossature propre 1 012,
voisin 1 870 (cuisse.L 1 147, main.L 723). Paume : silhouette 5 044, ossature propre 1, voisin 7 191 (**cuisse.L 5 670**,
doigts.L 602, carpe.L 567, radius.L 352).

### 7.4 Ce que la BVH a changé, et ce qu'elle n'a pas changé

- **Doigts : presque rien.** La cause « silhouette » passe de 14 104 à **14 068** échantillons au niveau 2. **14 910 des
  16 950 points de peau des doigts sont hors de la peau de référence**, de **1,13 cm en moyenne** (médiane 0,92 cm,
  max 4,51 cm, distance exacte au maillage). C'est quatre fois le rayon d'une phalange (0,22 à 0,28 cm). Le champ à
  0,5 cm n'était donc pas la cause première : **l'ossature B5 des doigts est en dehors de la silhouette**. `ℓ` reste nul
  sur 98 % de la peau des doigts (16 598 / 16 950).
- **Paume : la lecture BVH a libéré de la peau** (au niveau 0, 1 420 échantillons à `ℓ > 0`, 4,82 cm³ ; à δ_s 0,5 cm
  avant, 52 et 4,4 cm³). 4 965 points de peau de la paume sur 12 236 restent hors du corps (0,39 cm en moyenne, max
  1,32 cm). **C'est la cuisse qui vide la paume** entre les niveaux 1 et 2 : `cuisse.L` arrête 5 670 échantillons au
  niveau 2. C'est la main pendante de la décision 3, **mesurée, pas déplacée**.

### 7.5 La dette « main en bec, bras écarté », et la table

`A1_lombaire/centre/inclinaison_gauche/FR2_sq_main_index_ipd_bec_flexion.L / D13_thigh.L` (A1 inclinaison 37° + B2.L
abduction 13°, `cuisse.L / doigts.L`), côté doigts : **cas 2**, 31 201 nœuds radiaux sous le seuil, marge minimale
**−4,61 cm**, **0 dans l'enveloppe du niveau 2** (les échantillons qu'elle touche sont déjà à `ℓ = 0`). Table :
`doigts.L` 14 unités (12 cas 2, 2 cas 0), `main.L` 17 (10 cas 2, 7 cas 0) ; aucun cas 1 ; **aucune unité ne retire de
nœud de l'enveloppe du niveau 2** et aucun cas 0 ne retire. Comme rien n'est publié, **le contrôle 8 n'a pas de paire
de ces segments à vérifier** ; la dette reste ouverte telle quelle et sera rejouée avec la première enveloppe publiée.

### 7.6 Ce qui s'ouvre (pas tranché ici)

1. **Dimensionnement et placement de B5 face à la peau de référence** (doigts). La décision la conditionne à « `ℓ`
   reste nul après la BVH ». Formellement, la passe s'arrête avant, au critère (b) de la lecture. Mais l'ordre de
   grandeur rend la question indépendante de ce critère : la frange qu'il signale fait 0,25 % des échantillons et des
   écarts de 0,05 cm, alors que 88 % de la peau des doigts sort de la silhouette de 1,13 cm en moyenne. Un écart de
   cette taille n'est pas un rayon de phalange : il dit que **les doigts B5 et les doigts de la silhouette ne sont pas
   au même endroit** (posture ou longueur). C'est à mesurer, pas à corriger ici.
2. **La frange du critère (b)** : `ℓ` défini par le premier nœud est discontinu quand la peau (ou une pièce propre)
   passe à moins de δ_r du point de peau. Il y a trois issues, à arbitrer par Pepper (aucune n'est prise ici) :
   réduire δ_r pour ces échantillons seulement ; compter ces échantillons comme `ℓ = 0` par prudence ; ou réécrire (b)
   avec une tolérance en nombre d'échantillons.
3. **La paume contre la cuisse** (A1 seule, bras pendant) : mesurée, 5 670 échantillons arrêtés au niveau 2. Même
   nature que les poches d'avant_bras.L et de cuisse.L : c'est la zone de la sous-couche souple de la phase 2.

## 8. Recalage diagnostic de B5 sur la main de la silhouette — méthode et seuils (écrits avant tout chiffre)

*Passe de mesure seule.* Rien ne bouge dans le dépôt : ni la pose de référence, ni les longueurs ni les angles de B5, ni la
silhouette, ni un contrôle. Le critère (b) du § 2.8 n'est pas repris. La question : les 14 910 points de peau des doigts
hors de la peau de référence (§ 7.4) viennent-ils d'un **placement** (la main B5 n'est pas dans la pose de la main de la
silhouette) ou d'une **dimension** (phalanges ou paume pas aux longueurs de la main de 1,60 m) ? Côté de référence : le
**gauche**. Code : `fr3d/blender/recalage_main.py` (hors build, comme les autres calculs Blender). Artefact :
`fr3d/articulations/recalage_main_b5.json`.

### 8.1 Les points mesurés et la métrique

- **Points** : les points de peau de `doigts.L` de la passe 2 (§ 7), **les mêmes** : δ_s = 0,1 cm, graine 26, « peau, pas
  soudure » (§ 2.1), soit 16 950 points relus de la sortie de la passe (`P`, `N`, pièce porteuse). Chaque point est
  rattaché à l'**os** de sa pièce (`b5_main._pieces_gauche`) : doigt (pouce, index, majeur, annulaire, auriculaire) et
  phalange (p1, p2, p3 ; pouce : mc, p1, p2). Les pièces femelles d'une charnière (axe, joues, pont) suivent l'os proximal,
  les mâles (tenon, becs) l'os distal, comme dans B5.
- **Distance** : du point de peau au **maillage de la silhouette** (plus proche point exact, arbre BVH), **signée** :
  **positive hors du corps**, négative dans le corps ; le signe est la parité de trois rayons parallèles aux axes, vote à
  2 sur 3 (`enveloppes.point_dedans`, la règle du champ et du § 2.8). Jamais une valeur absolue.
- **Statistiques publiées**, par doigt et par phalange, à chaque état : **moyenne, médiane, p95, max** de la distance
  signée, **nombre de points**, et nombre de points hors du corps. États : **avant** (pose de référence telle quelle,
  B5 au repos : l'état du § 7.4), **après rigide** (§ 8.2), **après angles** (§ 8.3).
- **Pendant les optimisations** (et seulement là), le signe est celui de la normale du plus proche point, plus rapide ; tous
  les chiffres publiés sont recalculés avec la parité.

### 8.2 Étape 1 — le repère rigide du poignet

**Ce qui le définit** : le centre du poignet **W** et la direction de chacun des quatre rayons de la main (W → MCP de
l'index, du majeur, de l'annulaire, de l'auriculaire). Le pouce n'y entre pas (sa CMC est mobile : opposition).

- **Côté B5** (pose de référence, os `doigts.L` au repos) : W = centre du poignet de B4 (`b4_poignet.repere_gauche()["W"]`),
  MCP = centres des charnières MCP (`b5_main.centres_doigt`), portés par la transformation de la pose de référence.
- **Côté silhouette** (le maillage n'a pas de squelette, tout est estimé sur sa géométrie) :
  - **W_s** = `poignet_apose_xyz` de `fr3d/exploration/mesures_silhouette.json` (centre de la section au pli du poignet,
    le point déjà utilisé par la pose de référence) ;
  - **la main** = les sommets du maillage, côté gauche (x > 0), au-delà du plan du poignet (plan par W_s, normal à l'axe
    coude → poignet de la même mesure), et leur graphe d'arêtes ;
  - **lignes médianes** : distance géodésique (Dijkstra sur les arêtes) depuis l'anneau du poignet (sommets à moins de
    0,3 cm du plan) ; bandes de 0,2 cm de distance géodésique ; dans chaque bande, composantes connexes ; le
    **centroïde** de chaque composante est un point de ligne médiane. Les composantes se suivent d'une bande à l'autre par
    adjacence : la paume est une composante, qui se divise en cinq branches (les doigts). Chaque branche va jusqu'à son
    **bout** (le sommet de distance géodésique maximale de la branche).
  - **nommage** : le pouce est la branche qui se sépare la première de la paume (plus petite distance géodésique de
    séparation) ; les quatre autres sont ordonnées du côté du pouce vers l'autre (index, majeur, annulaire,
    auriculaire) par leur position le long de l'axe index → auriculaire de B5 après la pose de référence ;
  - **axe proximal du doigt** `L_f` : droite des moindres carrés (ACP) des points de ligne médiane des **2,0 premiers
    centimètres** de la branche après la séparation ;
  - **MCP_s(f)** = le point de `L_f`, prolongée vers la paume, à la distance `|W − MCP_f|` de **W_s** (la distance de B5) :
    intersection sphère-droite, solution distale. Le point fixe la **direction** W → MCP sur la silhouette ; la longueur de
    la paume est celle de B5 (une paume de longueur différente ne se lit donc pas à cette étape, mais au § 8.4, sur toutes
    les phalanges du doigt à la fois).
- **Transformation** : **rotation et translation (sans échelle)**, estimation aux **moindres carrés sur les 5 points
  appariés** (W ↔ W_s, MCP_f ↔ MCP_s(f) pour les quatre doigts longs), poids égaux, **méthode de Kabsch** (SVD de la
  matrice de covariance centrée, correction du déterminant pour exclure une symétrie). Elle s'applique à toute la main B5
  (paume et doigts) autour de la pose de référence. Publiés : la matrice, la translation, l'angle et l'axe de la rotation,
  le résidu de chaque point apparié. Cette rotation n'est **pas** bornée par les butées de B4 : elle dit de combien la
  main est tournée ; l'angle équivalent en flexion / inclinaison / pronation de B4 est publié pour lecture, avec les
  butées de B4, et s'il en sort c'est noté.

### 8.3 Étape 2 — les angles des doigts, dans les butées admissibles

- **Articulations et domaine** (les butées dessinées de B5, `b5_main.Parametres`, rien d'autre) :

  | articulation | domaine admissible (°) | ce qui le fixe |
  |---|---|---|
  | MCP (index … auriculaire) | [−0,5 ; 90,5] | butée d'extension 0,5°, butée de flexion 90,5° |
  | IPP | [−0,5 ; 100,5] | idem, 100,5° |
  | IPD | [−0,5 ; 70,5] | idem, 70,5° |
  | MCP du pouce | [−0,5 ; 60,5] | idem, 60,5° |
  | IP du pouce | [−0,5 ; 80,5] | idem, 80,5° |
  | opposition du pouce | [0 ; 120] | pas de butée dédiée (dette de B5) : le domaine sans interpénétration de `docs/modules/B5-main.md` |

  **Les angles sont libres l'un de l'autre** (pas le couplage IPD = 0,70 IPP, MCP = 0,90 IPP) : on mesure la posture de
  la silhouette, pas le DDL de B5 ; l'écart au couplage est publié. **L'écartement des doigts (abduction MCP) n'est pas
  un DDL de B5** : il n'est pas ajusté, il n'a pas de butée admissible. S'il manque, il reste dans le résidu.
- **Ordre** : doigt par doigt (pouce, index, majeur, annulaire, auriculaire), **du proximal au distal** (pouce :
  opposition, MCP, IP ; doigts : MCP, IPP, IPD), puis **une seconde passe** dans le même ordre (descente par coordonnées,
  deux cycles). Chaque articulation est ajustée sur les points de peau des os qu'elle porte (son os distal et ceux qui
  suivent).
- **Critère ajusté** : la **moyenne de la distance signée** des points de peau portés (plus petite = la phalange plus au
  fond de la silhouette, donc centrée dans le doigt). Recherche : grille de 2° sur le domaine, puis 0,25° autour du
  meilleur.
- **Hors butée** : le même critère est cherché aussi sur un domaine élargi **[−45 ; 135]°** (opposition : [−60 ; 180]°).
  Si son meilleur angle est hors du domaine admissible, **l'angle retenu est la butée** (le meilleur dans le domaine), et
  l'articulation est notée `hors butée` avec le meilleur angle élargi. Les angles élargis ne servent à aucun chiffre du
  tableau.
- Publiés : par articulation, l'angle avant (0, le repos) / après, le domaine, la note `hors butée` ; la liste des
  articulations qui ont bougé de plus de 0,5° (le pas de la butée).

### 8.4 La règle de lecture du résidu (Pepper), et ce qui la déclenche

- **Résidu d'une phalange** = **p95 de la distance signée** de ses points de peau après les angles (p95 et pas max : un point
  isolé sur une arête de joue ne fait pas le verdict ; le max est publié à côté). **Résidu de la main** = le plus grand
  des résidus de phalange.
- **Branches** :
  - **résidu de la main < 0,22 cm** (rayon de la phalange distale) → **placement** : on corrigera la pose de référence
    de la main dans l'ossature ; les longueurs ne changent pas ;
  - **sinon → dimension** : les phalanges à résidu ≥ 0,22 cm sont nommées ; pour chacune, l'**écart de longueur** se lit
    sur le résidu par phalange : où, le long de son axe, sont ses points hors du corps (tiers proximal / milieu / distal),
    et pour la dernière phalange, de combien son bout dépasse (distance signée du bout B5 au maillage). Publiés aussi, pour
    lecture : la longueur MCP_s → bout de chaque doigt de la silhouette (le long de sa ligne médiane) contre celle de
    B5. Le redimensionnement se fera segment par segment avec les rapports anatomiques de la main (Buchholz), pas ici ;
  - **les deux à la fois** : c'est le cas si le résidu de la main est ≥ 0,22 cm **et** que le recalage (étapes 1 + 2) a
    fait baisser ce résidu d'au moins 0,22 cm **et** qu'une articulation a bougé de plus de 5° ou la rotation rigide est
    d'au moins 5° ou sa translation d'au moins 0,22 cm. Alors **on corrige le placement d'abord, et on remesure** avant
    de conclure sur les longueurs.
- La branche est donnée par ces chiffres seuls ; elle est écrite dans l'artefact (`verdict`) et dans le § 9.

## 9. Recalage diagnostic — les chiffres (verdict : **les deux**)

*Écrit après le commit de la méthode (`12ac17f`).* Calcul : `fr3d/blender/recalage_main.py` (un processus Blender, 46 s),
sur les points de peau de la passe 2 (`out/surface/r1_doigts_L`, `r1_main_L`) et la pose de référence du cache FR3DV2-24.
Chiffres bruts : `fr3d/articulations/recalage_main_b5.json`. **Rien n'a bougé dans le dépôt** : ni pose, ni B5, ni
silhouette, ni contrôle.

**Contrôle de reproduction** : l'état « avant » redonne exactement le § 7.4 : **14 910 points hors du corps sur 16 950**,
max 4,51 cm.

### 9.1 La main de la silhouette, lue sur son maillage

11 422 sommets au-delà du plan du poignet, distance géodésique max 19,2 cm. Six branches brutes, une de longueur nulle
écartée (seuil 2,5 cm), **cinq doigts** : pouce (séparé à 7,0 cm géodésiques du poignet, les quatre autres entre 10,5 et
11,75 cm).

| doigt | `|W − MCP|` (B5) | MCP → bout, silhouette (ligne médiane) | MCP → bout, B5 | résidu Kabsch du point |
|---|---:|---:|---:|---:|
| index | 8,12 | 9,88 | 8,70 | 0,38 |
| majeur | 7,72 | 11,10 | 9,56 | 0,32 |
| annulaire | 7,09 | 10,90 | 9,15 | 0,18 |
| auriculaire | 6,85 | 9,27 | 7,17 | 0,10 |
| (W) | | | | 0,05 |

*Pour lecture seulement* (§ 8.4) : la longueur de la silhouette est une longueur d'**arc** sur des centroïdes, doigts un
peu fléchis ; elle surestime la corde. Elle n'entre pas dans le verdict.

### 9.2 Étape 1 — repère rigide du poignet

Kabsch sur W + 4 MCP : **rotation 6,52°**, presque toute autour de **u** (axe de la main, ≈ pronation) : −6,24° ; autour de
v (≈ flexion) −1,59°, de w (≈ inclinaison) +1,01°. Tout est dans les butées de B4 (pronation ±81,9°, flexion
[−72 ; 81,9]°, inclinaison [−32,1 ; 22,1]°). **Translation de W : 1,12 cm** (c'est l'écart du poignet de la pose de
référence au centre du poignet de la silhouette, résidu de l'ajustement du § 1.2 de FR3DV2-24).

**La paume dit que le repère est bon** : points de peau de `main.L` hors du corps **4 965 → 871** sur 12 236, p95
**0,80 → 0,08 cm**, max 1,32 → 0,61 cm. **Les doigts, eux, bougent peu** : 14 910 → 12 503 hors du corps, moyenne 0,96 →
0,70 cm, mais le p95 monte (3,03 → 3,30 cm) parce que le pouce, qui n'est pas dans les points appariés, s'éloigne.

### 9.3 Étape 2 — les angles, dans les butées

Deux cycles, 43 s. Angles retenus (avant : 0 partout, le repos) :

| articulation | domaine | retenu | meilleur sur le domaine élargi | note |
|---|---|---:|---:|---|
| pouce opposition | [0 ; 120] | 8,5 | 8,5 | |
| pouce MCP | [−0,5 ; 60,5] | **60,5** | 135 (bord du domaine élargi) | **hors butée → ramené à la butée** |
| pouce IP | [−0,5 ; 80,5] | **80,5** | 135 (bord) | **hors butée → ramené à la butée** |
| index MCP / IPP / IPD | | 12,0 / **−0,5** / 13,0 | IPP : −1,75 | IPP hors butée (extension, 1,25° au-delà) |
| majeur MCP / IPP / IPD | | 9,75 / 5,75 / 19,25 | | |
| annulaire MCP / IPP / IPD | | 12,0 / 3,25 / 16,0 | | |
| auriculaire MCP / IPP / IPD | | 17,25 / **−0,5** / **−0,5** | IPP : 135 (bord) ; IPD : −45 (bord) | **IPP et IPD hors butée** |

Articulations qui ont bougé de plus de 0,5° : toutes sauf index IPP, auriculaire IPP et IPD (restées à la butée
d'extension). Couplage de B5 (IPD = 0,70 IPP, MCP = 0,90 IPP) : **non observé** (majeur IPD / IPP 3,3 ; annulaire 4,9) :
la silhouette a les IPD plus fléchies que les IPP.

**Ce que les butées atteintes disent — à lire avec prudence.** Le critère (moyenne de la distance signée) récompense
toute profondeur dans le corps, pas seulement dans le doigt correspondant de la silhouette. Pour le pouce et l'IPP de
l'auriculaire, le meilleur angle élargi est au **bord** du domaine élargi (135°) : la phalange s'enroule dans la paume, ce
n'est pas une posture du doigt. Ces trois articulations ne sont donc pas lisibles comme une pose de la silhouette ; elles
disent seulement que **le pouce et l'auriculaire B5 ne sont pas dans les doigts de la silhouette dans les butées
admissibles**. (Critère restreint au doigt correspondant : une révision de méthode, pas faite ici, § 9.6.)

### 9.4 Les distances, par doigt, aux trois états (cm, + hors du corps)

| doigt | état | n | hors du corps | moyenne | médiane | p95 | max |
|---|---|---:|---:|---:|---:|---:|---:|
| pouce | avant | 3997 | 3842 | 1,84 | 1,71 | 3,83 | 4,51 |
| pouce | après rigide | 3997 | 3376 | 1,84 | 1,74 | 4,12 | 4,89 |
| pouce | après angles | 3997 | 2654 | 0,38 | 0,26 | 1,57 | 1,94 |
| index | avant | 3228 | 2534 | 0,48 | 0,58 | 1,21 | 1,53 |
| index | après rigide | 3228 | 2542 | 0,44 | 0,55 | 1,36 | 1,67 |
| index | après angles | 3228 | 2149 | 0,08 | 0,19 | 0,77 | 0,95 |
| majeur | avant | 3391 | 2498 | 0,50 | 0,49 | 1,60 | 2,08 |
| majeur | après rigide | 3391 | 2067 | 0,24 | 0,21 | 1,56 | 2,09 |
| majeur | après angles | 3391 | 1211 | −0,24 | −0,22 | 0,59 | 0,81 |
| annulaire | avant | 3333 | 3035 | 0,70 | 0,69 | 1,59 | 2,11 |
| annulaire | après rigide | 3333 | 2143 | 0,27 | 0,24 | 1,46 | 2,02 |
| annulaire | après angles | 3333 | 576 | −0,35 | −0,35 | 0,25 | 0,44 |
| auriculaire | avant | 3001 | 3001 | 1,11 | 1,12 | 1,81 | 2,23 |
| auriculaire | après rigide | 3001 | 2375 | 0,47 | 0,54 | 1,22 | 1,59 |
| auriculaire | après angles | 3001 | 1637 | 0,11 | 0,08 | 0,90 | 1,18 |
| **tous** | avant | 16950 | 14910 | 0,96 | 0,82 | 3,03 | 4,51 |
| **tous** | après rigide | 16950 | 12503 | 0,70 | 0,54 | 3,30 | 4,89 |
| **tous** | après angles | 16950 | 8227 | 0,01 | −0,02 | 1,05 | 1,94 |

### 9.5 Tableau final, par doigt et par phalange, après les angles (cm)

| doigt | phalange | n | hors du corps | moyenne | médiane | **p95 = résidu** | max | p95 avant → après rigide |
|---|---|---:|---:|---:|---:|---:|---:|---|
| pouce | mc | 1907 | 1229 | 0,47 | 0,37 | **1,73** | 1,94 | 1,87 → 1,89 |
| pouce | p1 | 1459 | 1066 | 0,35 | 0,28 | **1,38** | 1,87 | 3,50 → 3,75 |
| pouce | p2 | 631 | 359 | 0,20 | 0,07 | **1,23** | 1,42 | 4,33 → 4,71 |
| index | p1 | 1658 | 834 | −0,18 | 0,00 | **0,52** | 0,64 | 0,97 → 0,86 |
| index | p2 | 1161 | 929 | 0,38 | 0,45 | **0,87** | 0,95 | 1,30 → 1,44 |
| index | p3 | 409 | 386 | 0,28 | 0,29 | **0,60** | 0,65 | 1,36 → 1,54 |
| majeur | p1 | 1680 | 310 | −0,55 | −0,63 | **0,24** | 0,39 | 0,83 → 0,46 |
| majeur | p2 | 1263 | 516 | 0,02 | −0,09 | **0,71** | 0,81 | 1,55 → 1,50 |
| majeur | p3 | 448 | 385 | 0,20 | 0,21 | **0,46** | 0,51 | 1,95 → 1,95 |
| annulaire | p1 | 1645 | 232 | −0,52 | −0,58 | **0,17** | 0,31 | 1,14 → 0,58 |
| annulaire | p2 | 1245 | 303 | −0,17 | −0,20 | **0,31** | 0,44 | 1,58 → 1,43 |
| annulaire | p3 | 443 | 41 | −0,23 | −0,22 | **0,02** | 0,10 | 1,98 → 1,89 |
| auriculaire | p1 | 1470 | 225 | −0,33 | −0,33 | **0,14** | 0,33 | 1,56 → 0,93 |
| auriculaire | p2 | 1130 | 1011 | 0,43 | 0,47 | **0,83** | 0,98 | 2,02 → 1,40 |
| auriculaire | p3 | 401 | 401 | 0,84 | 0,83 | **1,10** | 1,18 | 1,68 → 1,08 |

Bout des doigts B5 après les angles (distance signée au maillage) : pouce +1,42, index +0,11, majeur +0,32, annulaire
−0,34, auriculaire +0,90 cm.

**Où sont les points hors du corps, par tiers de l'os** (artefact, `tiers_par_os_apres_angles`) : pour index p1, majeur
p1, annulaire p1 et p2, auriculaire p1, les points dehors sont **dans le tiers distal** (tous pour majeur p1 et annulaire
p1 / p2 ; index p1 : 813 sur 834, auriculaire p1 : 210 sur 225), là où l'os porte la chape de
la charnière suivante (joues de rayon 0,63 cm, largeur 1,1 cm) ; le corps de la phalange est dedans. Index p2 / p3,
majeur p3 et auriculaire p2 / p3 sont dehors dans les trois tiers (auriculaire p3 : 401 points sur 401) (le doigt entier est à côté de celui de la
silhouette).

### 9.6 Verdict (§ 8.4) : **les deux** — corriger le placement d'abord, et remesurer

- **Résidu de la main : 4,33 cm avant → 4,71 après rigide → 1,73 cm après les angles** (phalange du résidu : pouce mc).
  **1,73 ≥ 0,22 cm** : ce n'est **pas un placement seul**.
- **Le placement est présent** : le recalage a fait baisser le résidu de **2,60 cm** (≥ 0,22), la rotation rigide est de
  6,5° (≥ 5°), sa translation 1,12 cm (≥ 0,22), et 12 articulations ont bougé, dont 11 de plus de 5°.
- Branche de la règle : **« les deux »**. On corrige le placement d'abord (pose de référence de la main : la pronation
  de ~6° et le poignet à 1,1 cm ; la flexion des doigts de la silhouette, 10 à 20° aux MCP et aux IPD), **et on remesure
  avant de conclure sur les longueurs.**
- **Robustesse au pouce** : sans le pouce, le résidu des quatre doigts longs vaut 2,02 → 1,95 → **1,10 cm**
  (auriculaire p3) ; baisse 0,92 cm. Même branche.
- **12 phalanges sur 15 restent au-dessus de 0,22 cm** (toutes sauf annulaire p1, annulaire p3, auriculaire p1). Ce
  n'est pas encore un écart de longueur : la règle interdit de le lire comme tel avant la remesure.

**Ce que la remesure devra regarder (observations, rien n'est tranché ici)** :
1. **L'écartement des doigts** n'est pas un DDL de B5 (§ 8.3) : l'index et l'auriculaire, les doigts extérieurs, sont
   ceux qui restent dehors sur toute leur longueur et dont les angles butent ; c'est la signature d'un écart latéral, que
   des angles de flexion ne peuvent pas rattraper.
2. **Le pouce** : la CMC, l'angle au repos (60°) et le plan de flexion (45°) de B5 ont été choisis pour la pince (§ B5) ;
   le pouce de la silhouette est ailleurs, et dans les butées admissibles le critère ne le retrouve pas.
3. **Le diamètre de la chape**, pas la longueur : sur les phalanges proximales recalées, ce qui sort est la chape de la
   charnière suivante, pas le corps de la phalange.
4. **Une révision possible de la méthode** (à Pepper) : critère d'angle restreint au doigt correspondant de la silhouette
   (distance à la ligne médiane de sa branche), pour que le pouce et l'auriculaire ne s'enroulent pas dans la paume.

## 10. Écartement à la MCP et CMC du pouce en selle à deux axes — méthode (écrite avant tout chiffre du recalage)

*Décision de méthode, commitée avant la remesure du § 11.* Elle répond aux observations 1 et 2 du § 9.6 : l'écartement des
doigts n'était pas un degré de liberté de B5, et le pouce n'avait qu'un axe (l'opposition), choisi pour la pince. Rien
d'autre ne change dans B5 : ni longueurs, ni rayons, ni butées de flexion, ni pièces, ni pose de référence, ni contrôle
existant. Code : `fr3d/articulations/b5_main.py`, `fr3d/checks/main.py`, `fr3d/blender/recalage_main.py`, `build.py`
(contrôles B5 2, 5, 6), `tests/test_main.py`.

### 10.1 La décision

- **Écartement à la MCP** (abduction / adduction) pour l'index, le majeur, l'annulaire et l'auriculaire : une rotation
  autour d'un axe **fixe dans la paume**, ±w (normale à la paume), par le centre de la MCP, appliquée **avant** la
  flexion (la flexion tourne ensuite autour de l'axe v emporté). Abduction > 0 = s'éloigner de l'axe du majeur ; pour le
  majeur, abduction = vers l'index (`b5_main.sens_ecartement`). Mouvements `<doigt>_ecartement`, pose
  `{"doigts": {d: {..., "ecart": e}}}`.
- **CMC du pouce en selle, deux axes** concourants en C (le centre de la CMC, inchangé) : **flexion-extension** autour
  d'un axe fixe dans la paume (−w ; flexion > 0 amène le métacarpien à travers la paume, côté cubital) et
  **abduction-adduction** autour d'un axe porté par le métacarpien (t_neutre × w ; abduction > 0 = abduction palmaire,
  le métacarpien quitte le plan de la paume). L'abduction est appliquée d'abord, puis la flexion-extension (axe FE dans le
  trapèze, axe AA dans la base du métacarpien, Hollister et al. 1992 ; simplifiés ici en deux axes orthogonaux
  concourants). Mouvements `pouce_cmc_flexion`, `pouce_cmc_abduction` ; pose `{"pouce": {"cmc_flexion": φ,
  "cmc_abduction": α, ...}}`, angles **depuis la position neutre**.
- **L'axe d'opposition est supprimé** : l'opposition est la combinaison des deux axes. Une pose qui donne encore
  `"opposition"` lève `ValueError` (test rouge `test_rouge_opposition_refusee`). La rotation axiale propre du métacarpien
  (pronation du pouce) n'est pas un degré de liberté : c'est une **loi de couplage** des deux axes (§ 10.7, décision
  du 2026-12-09).

### 10.2 Les valeurs et leurs sources

| degré de liberté | butées (depuis le neutre) | source |
|---|---|---|
| CMC flexion-extension | ±26,5° (arc 53°) | Cooney et al. 1981 (arc FE moyen du trapézo-métacarpien), partagé également de part et d'autre du neutre |
| CMC abduction-adduction | ±21,0° (arc 42°) | Cooney et al. 1981 (arc AA moyen), partagé également |
| écartement index | ±20° | Pepper |
| écartement majeur | ±10° | Pepper |
| écartement annulaire | ±15° | Pepper |
| écartement auriculaire | ±20° | Pepper |

Le partage symétrique des arcs de Cooney autour du neutre est un **choix de conception** (Cooney donne des arcs, pas leur
répartition). Ces butées sont des **domaines admissibles** (`b5_main.bornes_pouce`, `fr3d.checks.main.domaines`) : aucune
pièce ne les matérialise encore (§ 10.6).

### 10.3 La position neutre, et pourquoi le repos n'est plus la pose de construction des pièces

- **Neutre** (le repos du pouce) : le métacarpien à **15° d'abduction radiale** (dans le plan de la paume, vers −v) et
  **30° d'abduction palmaire** (vers +w) depuis u, l'axe du 2ᵉ métacarpien (`pouce_neutre_radial_deg`,
  `pouce_neutre_palmaire_deg`). Ces deux valeurs sont un choix de conception (pouce de repos hors du plan de la paume),
  pas une mesure sourcée. **Remplacé au § 10.8** (2026-12-09) par le neutre mesuré dans le maillage, 37,6° / 23,8° ;
  les chiffres des § 10.4 à § 11.4 restent ceux de l'ancien neutre.
- **Pose de construction** des pièces du pouce (inchangée, « bind pose ») : le métacarpien à 60° de u vers −v **dans** le
  plan de la paume (`angle_pouce_repos_deg`), soit, en angles de CMC depuis le neutre, **(flexion −45°, abduction −30°)**
  (`b5_main.cmc_de_construction`). C'est **hors des butées** de Cooney (−45 < −26,5 ; −30 < −21) : la pose de construction
  n'est pas une pose admissible. Le repos ne peut donc plus être la pose de construction : **la pose vide de
  `transformations` met le pouce au neutre** (`rigide_pouce` = CMC(φ, α) ∘ CMC(construction)⁻¹ ; à φ, α = construction,
  c'est l'identité, test `test_repos_pouce_au_neutre`).
- Conséquence pour les mesures de butée et le poing (`fr3d/checks/main.py`) : le reste de la main est **posé au repos**
  (pouce au neutre), plus pris dans la pose de construction.
- Conséquence pour le recalage : l'état « **avant** » reste la pose de référence telle quelle, pièces dans leur pose de
  construction — c'est l'état du § 7.4, et les points de peau y ont été échantillonnés ; il doit redonner **14 910 points
  hors du corps sur 16 950, max 4,51 cm** (contrôle de reproduction). Le « déplacement » d'une articulation (§ 8.4, seuil
  de 5°) se compte **depuis l'état avant** : pour la CMC, depuis (−45°, −30°).

### 10.4 Preuve exigée : la pince pouce-index reste atteignable dans ces butées

**État au 2026-12-09, avant la pronation (CMC à deux axes seuls) : la preuve n'est PAS faite.** Ce paragraphe est la
référence « avant » ; la décision qui en sort est au § 10.7, les chiffres « après » au § 11.

- `resoudre_pince` (Gauss-Newton, 4 inconnues bornées) trouve une pince **exacte dans les butées** aux trois longueurs
  (× 1,0 : résidu 1·10⁻⁶ cm, index t 64,3°, CMC flexion −20,7° / abduction −1,4°, flexion du pouce 52,3° ; × 0,9 et
  × 1,1 : résidu 0) ; `controle_pince_dans_butees` est vide ; aucune interpénétration.
- **Mais le contrôle existant « bout à bout » échoue** (build B5 5, `test_pince_survit_aux_longueurs`) : le face à face
  vaut **108,4°** (× 1,0), 110,2° (× 0,9), 106,5° (× 1,1), pour un seuil < 90° (ancienne pince à l'opposition : 17,4°).
  Le pouce touche le bout de l'index par le côté, pas pulpe en face.
- **Ce n'est pas le choix du solveur** : 300 départs répartis sur tout le domaine (t, CMC FE, CMC AA, flexion) donnent
  299 pinces exactes ; leur face à face va de **102,6°** à 114,4°. Aucune n'est sous 90°.
- **Pourquoi** (explorations de diagnostic, butées élargies **pour lecture seulement**, rien n'est changé dans B5) :
  - CMC élargie à ±70° (FE) / ±60° (AA) : 225 pinces exactes, face à face minimal **toujours 102,6°**, à la borne
    flexion du pouce = 0 ;
  - CMC élargie à ±90° autour de l'ancienne pince : face à face **51,5°**, mais à CMC **flexion −90°** (extension, la
    borne de l'exploration), abduction +44,5°, flexion du pouce 59,4°.
  - L'ancienne pince (opposition 101,2°) mettait le métacarpien presque perpendiculaire à la paume (composante sur w :
    0,999), soit ≈ (flexion −74°, abduction +57°) depuis le neutre en direction du métacarpien.
  Une pince en face n'existe donc, avec ces deux axes et ce neutre, qu'à **70–90° d'extension de CMC**, trois fois l'arc
  de Cooney (26,5°). Ce n'est pas la largeur des butées qui manque d'abord, c'est la géométrie (neutre et orientation
  des axes, absence de rotation axiale du métacarpien qui oriente le plan de flexion MCP / IP du pouce).
- **Le test rouge `test_rouge_pouce_sans_flexion` ne rougit plus** : avec la MCP et l'IP du pouce bloquées à 2°, la
  pince est encore trouvée exacte (`ok` vrai). Les deux axes de CMC suffisent à poser le bout du pouce devant le bout de
  l'index, par le côté : le résidu seul (position) ne distingue plus une pince d'un contact latéral ; il faut le face à
  face dans le critère de réussite de la pince.
- Rien n'a été ajusté (ni butée, ni neutre, ni longueur) pour faire passer le contrôle. Ce qui peut lever le blocage
  (décision Pepper, pas prise ici) : la **position neutre** (choix de conception, § 10.3) ou la **répartition** des arcs
  de Cooney autour du neutre ; la **rotation axiale** du métacarpien (non modélisée) ; ou la définition du critère
  « face à face < 90° » pour une CMC à deux axes.

### 10.5 Le recalage avec les nouveaux degrés de liberté (`recalage_main.py`)

- **Degrés de liberté ajustés à l'étape 2** (§ 8.3), en plus des flexions : `pouce_cmc_flexion`, `pouce_cmc_abduction`
  (ils portent pouce_mc, p1, p2), et `<doigt>_ecart` pour les quatre doigts longs (il porte p1, p2, p3). Ce sont des
  degrés de liberté de **placement** : ils sont ajustés, jamais figés à zéro.
- **Ordre** : pouce (CMC flexion, CMC abduction, MCP, IP), puis chaque doigt (écartement, MCP, IPP, IPD) — du proximal au
  distal, deux cycles. **Départ** : la pose vide de B5 (pouce au neutre, doigts à 0).
- **Domaines admissibles** : la table unique `fr3d.checks.main.domaines` (flexions du § 8.3 inchangées ; écartement et CMC
  du § 10.2) — la même que celle de `controle_pince_dans_butees`.
- **Domaine élargi** (note `hors butée`, § 8.3) : flexions inchangées ([−45 ; 135]°) ; CMC et écartement : **domaine
  admissible ± 45°** (CMC FE [−71,5 ; 71,5], AA [−66 ; 66] ; écartement index [−65 ; 65], etc.). L'ancien domaine
  élargi de l'opposition ([−60 ; 180]°) disparaît avec elle. Comme avant, le meilleur angle élargi ne sert qu'à la note ;
  l'angle retenu est le meilleur **dans** le domaine admissible.
- **Contrôle sur la pose rendue** : après les deux cycles, chaque angle de la pose est relu (`angles_de_pose`) et comparé
  à son domaine ; un seul angle hors butée **arrête le calcul** (rien n'est écrit). La liste (vide) est dans l'artefact.
- **Lecture du résidu** : le § 9.6 avait conclu « les deux : corriger le placement d'abord, et remesurer ». Cette passe
  **est** la remesure. Lecture au seuil **0,22 cm** (Pepper) : résidu de la main ≤ 0,22 cm → **placement** ; > 0,22 cm →
  et seulement alors, on regarde les **longueurs phalange par phalange**. La branche du § 8.4 est aussi recalculée et
  écrite (`verdict.branche`) ; la lecture de la remesure est `verdict.lecture_de_la_remesure`.
- **Reportés, pas traités ici** : le critère (b) (frange sous 0,05 cm, § 7.2) et la paume vidée par la cuisse (§ 7.4).

### 10.6 Dette assumée

- **Les pièces de la CMC** (`pouce_cmc_axe`, `pouce_cmc_bras` sur la paume ; `pouce_cmc_manchon` sur pouce_mc) restent
  dans leur axe de construction (`AXE_PIECES_CMC`, l'ancien axe d'opposition). Le manchon suit le métacarpien et n'est
  plus coaxial à l'axe dès que la CMC bouge ; la paire paume / pouce_mc étant exclue du contrôle d'interpénétration (elles
  partagent l'articulation), ce désalignement n'est pas vu. **Leur réalisation mécanique en cardan (deux axes) reste une
  dette.**
  *Mise à jour FR3DV2-27 § 21 (2026-12-11)* : la paire `main` / `pouce_mc` est désormais contrôlée par le cœur de B5
  (`cm.interpenetrations`), pièce à pièce ; seules l'axe et le bras de CMC restent exclus contre `pouce_mc` — c'est
  cette dette-ci, chiffrée : le centre du manchon s'écarte de son axe de **0,24 à 0,46 cm** selon la pose, même à pivot
  fixe (axes de Crisco hors de C, FR3DV2-27 § 20.0) ; contacts mesurés aux poses du cœur : axe / manchon 0,12 à 0,17 cm,
  axe / barre du 1ᵉʳ métacarpien **0,058 cm dès le repos** et jusqu'à 0,255 cm (coin CMC +26,5 / −17), bras / barre
  jusqu'à 0,268 cm (coin +26,5 / +25). **Non traitée** : le pivot mobile garde la translation du repère entier (FR3DV2-27
  § 20.2), **aucune nouvelle mécanique**.
- **L'écartement n'a pas de pièce** : les chapes MCP (joues, tenon) sont dessinées pour la flexion seule ; les butées
  d'écartement sont des domaines, pas des contacts bec / pont mesurés.
- **La position neutre** (15°, 30°) est un choix de conception, pas une mesure sourcée.
- **La pronation n'a pas de pièce** : elle tourne le métacarpien autour de son axe propre, que le manchon de la CMC
  (axe de construction) ne porte pas. Mécaniquement, un cardan à deux axes ne la donne pas : il faut une troisième
  liaison (rotule à deux butées et un doigt de guidage, ou une came qui impose ψ(φ, α)). **Dette mécanique des pièces.**
- **La loi de couplage (§ 10.7) est géométrique, pas mesurée** : son signe en flexion est l'opposé de celui des mesures
  in vivo, et sa borne (24°) n'est pas une valeur de la littérature.
- **Le contact bras / cuisse en inclinaison du tronc, bras pendant : 12,49° pour 17,57° attendus.** Limite notée, non
  bloquante ; chiffres, cause présumée et reprise au § 11.11.

### 10.7 La pronation du pouce, loi de couplage de la CMC (décision du 2026-12-09, écrite avant les chiffres du § 11)

*Décision de Tony (2026-12-09, 12:41) : « On ajoute la pronation ». Précision de Pepper (12:47), contraignante : la
pronation est une fonction de la flexion et de l'abduction de la CMC, nulle au neutre, jamais choisie par le solveur ; la
loi et ses bornes s'écrivent ici, avec les chiffres.* Code : `b5_main.pronation_cmc`, `rigide_cmc`, `pronation_max` ;
`fr3d/checks/main.py` (`resoudre_pince`) ; tests `TestPronation`, `TestReferenceOpposition`.

**Ce qu'est la pronation dans le modèle.** Une rotation d'angle ψ du métacarpien du pouce **autour de son axe propre**
(`t_neutre`, par C), appliquée **avant** l'abduction et la flexion-extension :
`CMC(φ, α) = FE(φ) ∘ AA(α) ∘ AX(ψ(φ, α))`. **ψ > 0 = pronation** : elle tourne la pulpe du pouce (la direction de flexion
MCP / IP, `n`) vers les doigts (au neutre, ψ = +20° fait passer la composante de `n` sur v de 0,775 à 0,930 et sur u de
−0,158 à +0,030 : la pulpe se tourne vers la pulpe de l'index fléchi). La pose de construction des pièces reste définie
par les deux axes seuls (`rigide_cmc(..., pronation=False)`), si bien qu'**au neutre le pouce est exactement celui de la
CMC à deux axes** (test `test_nulle_au_neutre`).

**La loi retenue : linéaire, sans terme constant.**

> ψ(φ, α) = k_f · φ + k_a · α, avec **k_f = −0,5** et **k_a = +0,5**, soit **ψ = 0,5 · (α − φ)** (degrés)

- **Nulle au neutre** : ψ(0, 0) = 0, sans décalage (pas de terme constant).
- **Fonction des deux axes**, pas un degré de liberté : aucune pose ne la donne (`"pronation"` dans une pose lève
  `ValueError`), le solveur de la pince garde **4 inconnues** (t de l'index, φ, α, flexion du pouce), aucun mouvement
  `pouce_pronation` n'existe (test `test_pas_un_degre_de_liberte`).
- **Pourquoi linéaire** : c'est le premier ordre d'un couplage autour du neutre, et la seule forme qui ne demande aucun
  paramètre de plus que les deux pentes ; les données in vivo disponibles (Crisco et al. 2015, ci-dessous) décrivent la
  rotation couplée comme **proportionnelle** à l'amplitude de la rotation du métacarpien (rotation axiale = θ · sin(ele),
  ele fonction de la seule direction du mouvement) — c'est-à-dire linéaire dans chaque direction.
- **Pourquoi ces signes — la géométrie, pas la littérature, et c'est une dette.** Les mesures in vivo couplent la
  rotation interne (pronation) à la **flexion et** à l'**abduction** (Crisco et al. 2015, J Biomech Eng 137(10):101002 :
  « the flexion (90 deg) and abduction (180 deg) screw axes were both positive, … coupled with internal rotation » ; leur
  harmonique, amplitude 36,6°, déphasage −2,347 rad, donne ele ≈ +26° en flexion pure et en abduction pure, soit environ
  **0,44° de rotation interne par degré** — c'est mon calcul sur leur tableau 1, pas un chiffre du texte). **La loi
  anatomique (k_f = k_a = +0,44) a été essayée dans ce modèle : la pince exacte la plus face à face vaut 102,6° à × 1,0
  (106,1° à × 0,9, 99,6° à × 1,1), à CMC (+22,6°, +7,3°)** — elle échoue au seuil de 90°, comme sans pronation. La raison
  est géométrique : avec le neutre de B5 (15° radial, 30° palmaire, § 10.3, choix de conception non sourcé) et ses deux
  axes orthogonaux, la direction de la CMC qui amène la pulpe du pouce vers la pulpe de l'index est **l'extension avec
  l'abduction palmaire** (la pince à deux axes est déjà à φ ≈ −21°, § 10.4) ; c'est donc là que la pronation doit
  croître. La loi retenue garde le signe anatomique sur l'abduction (k_a > 0) et prend sur la flexion le signe que la
  géométrie impose (k_f < 0). Ce désaccord de signe avec les mesures in vivo dit que **le neutre et l'orientation des
  axes de B5 ne sont pas anatomiques** ; le corriger (axes de Hollister non orthogonaux, neutre mesuré) est une dette, pas
  traitée ici.
- **Pourquoi 0,5** : la plus petite pente « ronde », égale en valeur absolue sur les deux axes, qui passe le contrôle du
  face à face aux trois tirages de longueur avec une marge d'environ 10°. Lois balayées (face à face de la pince
  exacte la plus en face trouvée, × 0,9 / 1,0 / 1,1, exploration pour lecture ; † = premier solveur, sans la descente
  `_affiner_face`, donc une borne haute) : (k_f, k_a) = (0, 0) → 110,2 / 108,4 / 106,5° ; (+0,44, +0,44) → 106,1 /
  102,6 / 99,6° ; (0, +0,44) → 106,8 / 109,0 / 99,6° ; (0, +1)† → 97,5 / 104,9 / 108,4° ; (−0,3, +0,6)† → 86,8 /
  88,7 / 86,9° ; (−0,4, +0,4) → 86,4 / 86,0 / 85,5° (marge < 5°) ; **(−0,5, +0,5) → 80,6 / 80,4 / 80,0°** ; (−1, 0) →
  75,2 / 74,3 / 73,4°, mais ne dépend que d'un axe (refusé : Pepper demande une fonction des deux). La pente n'est pas
  une mesure : c'est le choix de conception le plus petit, au pas de 0,1, qui tient le contrat avec 10° de marge.

**Les bornes, avec les chiffres.**

| grandeur | valeur | où |
|---|---|---|
| domaine de la CMC (inchangé, § 10.2) | φ ∈ [−26,5 ; +26,5]°, α ∈ [−21 ; +21]° | Cooney et al. 1981 |
| **pronation maximale** atteinte par la loi | **+23,75°** | au coin **(φ = −26,5° extension, α = +21° abduction)** |
| supination maximale (ψ minimal) | −23,75° | au coin (φ = +26,5° flexion, α = −21° adduction) |
| au neutre | 0° | (0, 0) |
| **borne retenue** `butee_pronation_deg` | **24°** (|ψ| ≤ 24° sur tout le domaine) | contrôlée par `test_borne_atteinte_dans_les_butees` |

**Source de la borne — il n'y en a pas de fiable pour ce modèle, je le dis.** Cooney et al. 1981 (J Bone Joint Surg Am
63(9):1371-1381) donnent un **arc de rotation axiale de 17°** au trapézo-métacarpien (chiffre lu dans les résumés, le
texte complet n'a pas pu être relu, lien mort) : notre ±23,75° le dépasse (arc 47,5°). Crisco et al. 2015 donnent une
enveloppe in vivo où la rotation du métacarpien atteint θ = 77° et ele ≈ 36,6° vers l'opposition, soit une rotation
interne de l'ordre de 77 × sin(36,6°) ≈ 46° (mon calcul) : notre borne est dedans. Les deux sources ne mesurent pas la
même chose (in vitro / in vivo, axes différents) et aucune ne donne une butée de pronation pour une CMC à deux axes
orthogonaux. **La borne de 24° est donc la borne de la loi elle-même (son maximum sur les butées de Cooney, arrondi),
pas une butée de la littérature — dette documentée.** Une valeur « prudente » plus petite (l'arc de Cooney partagé,
±8,5°) a été regardée : à pronation constante de 8,5°, la pince la plus face à face vaut encore 93,7° (échec) ; il faut
≈ 15° de pronation à la pince pour passer sous 90° (exploration à pronation imposée, pour lecture seulement).

**Ce que la pronation ne peut pas faire — le test rouge du pouce sans flexion.** Pouce droit (MCP = IP = 0) : son bout
est **sur l'axe propre du métacarpien**, la pronation tourne le pouce autour de cet axe et **ne déplace pas son bout**
(test `test_le_bout_du_pouce_droit_ne_depend_pas_de_la_pronation`). Le résidu de position de `test_rouge_pouce_sans_flexion`
(MCP et IP bloquées à 2°) est donc **indépendant de toute loi de pronation** : il vaut 1·10⁻⁶ cm avec ou sans elle. Ce
que la pronation change, c'est l'orientation ; et un pouce droit, quelle que soit la loi, touche par le côté (face à face
≥ 102,6°). Le contrat demandait « résidu ≥ 0,001 cm et `ok` faux » : **la moitié « résidu ≥ 0,001 » n'est pas tenable
par une pronation, par construction.** Ce qui rend le test rouge, sans le toucher, est la définition de la pince :

**La pince est bout à bout : `ok` = exacte ET face à face < 90°.** `resoudre_pince` renvoie `ok` vrai seulement si le
résidu est < 1·10⁻³ cm **et** le face à face < 90° (le seuil du build B5 5 et de `test_pince_survit_aux_longueurs`,
inchangé, `FACE_A_FACE_MAX_DEG`) ; `exacte` garde la position seule. Rien n'est relâché : c'est le critère déjà exigé par
le build, mis dans la définition de la réussite (§ 10.4 l'avait demandé : « il faut le face à face dans le critère de
réussite de la pince »). Le solveur, lui, cherche mieux : après les départs, la meilleure pince exacte est descendue
**le long de la famille des pinces exactes** (4 inconnues, 3 équations) vers le face à face le plus petit
(`_affiner_face` : pas dans le noyau du jacobien, reprojection de Gauss-Newton, bornes respectées), pour qu'un échec
dise « le modèle ne le permet pas » et pas « le solveur ne l'a pas trouvé ».

**Ce qui est vérifié (§ 11, chiffres) :** les quatre points du contrat — face à face < 90° aux trois longueurs ; position
inchangée (résidu ~0, bouts à 0,05 cm ± 0,0005) ; aucun angle hors bornes (`controle_pince_dans_butees`, avec ψ ≤ 24°) ;
`test_rouge_pouce_sans_flexion` rouge, tel quel — et l'ancien modèle `opposition` (commit `21c6769`, relu par
`git archive`, test `test_opposition_21c6769`) qui doit reproduire 17,38° ± 0,1 à × 1,0. Puis le recalage B5 (§ 10.5)
refait avec la pronation couplée, comparé à **1,73 cm** (§ 9.6).

### 10.8 Le neutre de la CMC recentré sur la pose de construction du maillage (méthode, écrite avant les chiffres du § 11.5)

*Diagnostic de Pepper (2026-12-09), après le § 11 : trois symptômes vont ensemble — CMC collée à sa butée d'extension
(−26,5°) aux trois tirages, signe de la loi de pronation opposé à la littérature sur la flexion, pose de construction des
pièces hors du domaine. Ce n'est pas la loi de pronation qui est en cause, c'est le neutre de B5 (15° radial / 30°
palmaire, non sourcé), qui ne correspond pas à l'orientation du métacarpien du pouce dans le maillage. Le solveur compense
par l'extension et par un signe inversé.* Code : `fr3d/checks/neutre_cmc.py` (la mesure), `b5_main.Parametres`
(`pouce_neutre_radial_deg`, `pouce_neutre_palmaire_deg`), `fr3d/checks/mesure_pince_neutre.py` (les deux signes),
`fr3d/blender/recalage_main.py` (`--pronation-par-flexion`, comparaison), tests `TestNeutreCMC`. *Transparence : comme
au § 10.7, des explorations de lecture (pince aux deux signes) ont tourné pendant l'écriture ; la mesure du neutre, le
partage des plages, la pente et la règle de choix du signe ci-dessous sont ceux que Pepper a fixés, ils n'ont pas été
ajustés à ces résultats.*

**La mesure : le premier métacarpien du pouce dans le maillage, exprimé dans les axes de la CMC.** Python pur, sur des
artefacts déjà commités (`python -m fr3d.checks.neutre_cmc`) :

1. **l'axe proximal du pouce de la silhouette** : `recalage_main_b5.json`, `silhouette.doigts.pouce.axe_proximal` — la
   droite d'ajustement (SVD) des 2 premiers cm de la ligne médiane géodésique de la branche du pouce (§ 8.2) ;
2. **le centre de la CMC** : celui de B5 (`Parametres.cmc`), porté dans le monde par la pose de référence (cinématique de
   FR3DV2-24, `pose_de_reference.q`) puis par le repère rigide du poignet de l'étape 1 (`etape1_rigide`, Kabsch sur W + 4
   MCP). La peau ne montre pas le trapèze : le centre de la CMC ne se lit pas sur le maillage, il se place par la main
   recalée ;
3. **la MCP du pouce de la silhouette** : le point de l'axe proximal à la distance « longueur du métacarpien »
   (Buchholz, 0,251 × 17,23 = 4,33 cm) du centre de la CMC, solution distale — **la même construction que les MCP des
   doigts longs** du § 8.2 (`sphere_droite`, depuis W) ;
4. **la direction du métacarpien** = CMC → MCP, ramenée dans le repère (u, v, w) de la main de B5 posée et recalée ;
5. **les deux angles du neutre**, définis comme `b5_main.axes_cmc` les relit : abduction radiale ρ = atan2(−v, u) (dans
   le plan de la paume, vers −v), abduction palmaire π = asin(w) (vers +w). Le neutre retenu est la mesure arrondie au
   dixième de degré ; `test_neutre_mesure` refait la mesure et exige l'écart < 0,05°.

**Pourquoi CMC → MCP et pas la direction de l'axe proximal seule.** La branche du pouce commence là où elle se sépare
de la paume (la commissure, 7,0 cm de géodésique depuis le poignet) : ses 2 premiers cm sont la tête du métacarpien et la
1ʳᵉ phalange, pas le métacarpien. Prendre leur direction comme celle du métacarpien supposerait la MCP du pouce droite
dans le maillage, ce qu'on ne sait pas. La droite CMC → MCP est le métacarpien lui-même, construit comme les doigts longs
l'ont été. La direction de l'axe proximal seule est donnée pour lecture (elle dit de combien la MCP du maillage est
fléchie). Contrôle de vraisemblance écrit avant le chiffre : la MCP ainsi placée doit tomber près du début de la branche
(abscisse négative et petite sur l'axe, l'axe étant centré sur ses 2 premiers cm), et la droite doit passer près du
centre de la CMC (sinon le métacarpien ne serait pas sur la branche).

**Partage des plages autour du nouveau neutre.** Les arcs restent ceux de Cooney et al. 1981 — **53° en
flexion-extension, 42° en abduction-adduction** — qui sont dans les plages données par Pepper (50–60° et 40–45°) ; ils
sont partagés **également** : ±26,5° et ±21,0° autour du neutre mesuré. Justification : Cooney donne des arcs, pas leur
répartition ; le neutre est maintenant la posture d'une main **au repos** (le maillage est sculpté main ouverte,
détendue), et sans source sur l'asymétrie, la posture de repos mesurée est prise comme le milieu de la course (hypothèse
minimale, `test_neutre_au_centre_des_butees`). On ne choisit pas une autre valeur dans les plages de Pepper (±25–30°,
±20–22,5°) : ce serait déplacer une butée sans source, et ce serait la tentation de la régler pour faire passer un
critère.

**Ce qui change de référence, et ce qui ne change pas.**
- **La pose vide de `transformations` reste le repos** (pouce au neutre, désormais le neutre mesuré) ; **le passage
  construction → neutre reste une transformation explicite** (`rigide_pouce` = CMC(φ, α) ∘ CMC(construction)⁻¹, deux axes
  seuls, `test_repos_pouce_au_neutre`). Les pièces ne bougent pas.
- **La pose de construction des pièces n'est toujours pas le repos** : depuis le nouveau neutre, elle est à
  `cmc_de_construction` = (37,6 − 60 ; −23,8) = **(flexion −22,4°, abduction −23,8°)** — flexion dans le domaine
  (marge 4,1°), abduction **hors** du domaine (−23,8 < −21) : elle reste une pose non admissible (le métacarpien y est
  dans le plan de la paume, le maillage l'a à 23,8° au-dessus).
- **Les angles « depuis le neutre » changent d'origine.** Pour la direction du métacarpien, la conversion est exacte
  (abduction autour de t_neutre × w dans le plan (t_neutre, w), puis flexion autour de w) : φ_nouveau = φ_ancien − 22,6°,
  α_nouveau = α_ancien − 6,2°. L'orientation axiale (la pulpe) ne se convertit pas ainsi : la pronation est nulle au
  neutre, et le neutre a bougé. Les chiffres des § 10.4 à § 11.4 restent dans l'ancienne origine.
- **Le recalage** : l'état « avant » (pièces dans leur pose de construction) est inchangé et doit redonner 14 910 points
  hors du corps sur 16 950, max 4,51 cm. Le « déplacement » de la CMC se compte depuis (−22,4°, −23,8°).

**L'essai des deux signes de la loi de pronation.** Même forme qu'au § 10.7 (ψ = k_f · φ + k_a · α, nulle au neutre,
jamais choisie par le solveur), **même pente 0,5 sur les deux axes**, seul le signe de k_f change :
- **signe de Crisco** (pronation associée à la flexion et à l'abduction, Crisco et al. 2015) : k_f = +0,5, k_a = +0,5 —
  le candidat ;
- **signe inversé** (celui du § 10.7) : k_f = −0,5, k_a = +0,5.

**Règle, fixée avant les chiffres** : le signe de Crisco est retenu s'il tient le critère 1 ci-dessous (face à face
< 90°) aux trois longueurs. Le signe inversé n'est gardé, **documenté comme choix de modèle**, que si le signe de Crisco
échoue encore au critère 1 avec le neutre mesuré et que le signe inversé le tient. Pour chaque signe, le même tableau :
face à face aux trois longueurs, résidu, écart entre les bouts, angles de CMC et **marge à chaque butée**, pronation
atteinte, verdict ; et le recalage B5 refait (`recalage_main.py --pronation-par-flexion 0.5` pour Crisco).

**La borne de la pronation.** Le domaine de la CMC reste symétrique (±26,5°, ±21°) : le maximum de |ψ| sur ses coins est
0,5 × 26,5 + 0,5 × 21 = **23,75° pour les deux signes** (au coin extension-abduction pour le signe inversé,
flexion-abduction pour Crisco). La borne `butee_pronation_deg` reste **24°, provisoire et non sourcée** ; l'écart à
Cooney 1981 (arc de rotation axiale de 17°, contre 47,5° pour notre loi) reste une **dette**. Le recentrage ne change pas
cette borne (elle ne dépend que des butées et des pentes) ; si la pince obtenue garde |ψ| sous 8,5° (la moitié de l'arc
de Cooney), on le dira : une borne sourcée deviendrait possible.

**Les critères de la passe (Pepper), à tenir tous, aux trois longueurs (× 0,9 / × 1,0 / × 1,1).**
1. face à face < 90° ;
2. résidu de position et écart entre les bouts inchangés (1·10⁻⁶ à 3·10⁻⁵ cm ; 0,05 cm ± 0,0005) ;
3. CMC dans ses plages avec **au moins 5° de marge sur chaque butée** — lue sur la pince que rend `resoudre_pince` (la plus
   face à face du modèle). **Pour lecture seulement**, la même pince est cherchée dans le domaine réduit de 5° sur chaque
   butée (`mesure_pince_neutre.domaine_reduit`) : elle dit s'il existe une pince face à face qui garde la marge, sans
   rien changer aux butées ni au solveur ;
4. `test_rouge_pouce_sans_flexion` reste rouge (`ok` faux), non modifié ;
5. recalage B5 : résidu du **pouce** ≤ 1,73 cm, et les doigts longs ne perdent pas leurs gains (2 309 points hors du corps
   au plus, 0,27 cm, phalanges au-dessus de 0,22 cm) ; le résidu du pouce et celui des quatre doigts longs se donnent
   séparément.

Un critère non tenu se dit avec son chiffre ; aucun seuil n'est déplacé.

**Hors de cette passe** : `degagements.json` et la référence de FR3DV2-24 ne sont pas touchés (les 126 écarts à la ligne
de base `5c91e7a` viennent du repos du pouce, qui bouge encore ; la référence ne changera qu'une fois le modèle de CMC
stabilisé, dans un commit à part, écarts déclarés, après validation de Pepper) ; les phalanges encore au-dessus de 0,22 cm
ne sont pas traitées.

### 10.9 Les axes de la CMC obliques et décalés, d'après Hollister (méthode, écrite avant les chiffres du § 11.6)

*Lecture de Pepper (2026-12-09), après le § 11.5 : le signe de Crisco qui échoue (100,78°) et l'abduction de CMC collée à
sa butée (0° de marge) sont un même défaut — deux axes **orthogonaux et concourants** en C, alors que les axes réels du
trapézo-métacarpien sont **obliques et décalés** (Hollister et al. 1992). On ne règle pas cela en déplaçant une butée.*
Code : `b5_main.Parametres` (`cmc_torsion_deg`, `cmc_decalage_rel`, `cmc_aa_depuis_base_rel`,
`pouce_orientation_axiale_deg`), `axes_cmc`, `rigide_cmc`, `passage_construction_neutre`, `cmc_de_construction_lue` ;
`fr3d/blender/pulpe_pouce.py` (la pulpe lue sur le maillage, artefact `pulpe_pouce_silhouette.json`),
`fr3d/checks/orientation_axiale_cmc.py` (l'estimation), `fr3d/checks/mesure_pince_hollister.py` (les deux signes, les
sensibilités) ; tests `TestAxesHollister`. *Transparence : comme aux § 10.7 et § 10.8, un contrôle de reproduction (les
axes du § 10.8 redonnent 79,94° / 100,78°, au centième) a tourné pendant l'écriture ; les valeurs des axes, l'estimation de
l'orientation axiale, la règle de choix du signe et les critères ci-dessous ne sont pas ajustés aux chiffres de la pince.*

**Intégrité de la source — ce qui est lu, où, et ce qui ne l'est pas.**

- **Le texte de Hollister et al. 1992 n'a pas pu être lu.** Référence : Hollister A, Buford WL, Myers LM, Giurintano DJ,
  Novick A, « The axes of rotation of the thumb carpometacarpal joint », *J Orthop Res* 1992, 10(3):454-460,
  doi 10.1002/jor.1100100319. Wiley répond 403, PubMed (1569508) une page de cookies : ni le résumé ni le texte. Ce qui
  suit n'est **pas** lu dans Hollister.
- **Source secondaire lue, texte ouvert** : Santos VJ, Valero-Cuevas FJ, « Reported anatomical variability naturally
  leads to multimodal distributions of Denavit-Hartenberg parameters for the human thumb », *IEEE Trans Biomed Eng* 2006,
  53(2):155-163 (PDF de l'auteur, valerolab.org). Leur référence [2] est Hollister 1992, [3] Hollister et al. 1995
  (MCP et IP). Leurs tableaux sont des images dans le PDF ; je les ai décodées et lues.
- **Lu, tableau I de Santos** (« Published axis of rotation parameters [2], [3] (angles in degrees) », moyenne ± écart
  type) : CMC FE β = 13,6 ± 16,5°, b/B = 0,36 ± 0,136 ; CMC AA α = 83,6 ± 14,2°, β = 78,3 ± 12,9°, t/T = 0,595 ± 0,143,
  l/L = 0,125 ± 0,062. Même tableau, longueurs (leurs mesures, n = 11) : trapèze 1,36 ± 0,28 cm, 1ᵉʳ métacarpien
  5,29 ± 0,90 cm. Ce sont les projections 2-D de Hollister (angles par rapport à des lignes anatomiques, positions en
  fraction des dimensions de l'os) ; **leurs définitions exactes (quelle ligne, quelle vue) sont dans Hollister et ne
  sont pas lisibles chez Santos** (les symboles des équations sont des images que je n'ai pas décodées). Texte de Santos,
  lu : « The CMC FE axis is located in the trapezium … The CMC AA axis is located in the proximal head of the first
  metacarpal » ; axes « nonintersecting, nonorthogonal ».
- **Lu, tableau II de Santos** (leurs distributions de paramètres de Denavit-Hartenberg, standard, de z1 = axe FE de la
  CMC à z2 = axe AA de la CMC ; angles en degrés, a et d en cm ; quatre « types » de modèles, 36,0 / 2,2 / 32,6 / 29,2 %) :
  torsion α — type 1 B(1,95 ; 1,59) × 32,79 − 98,37, type 2 N(−80,38 ; 6,78), type 3 B(2,48 ; 1,92) × 35,05 − 99,60,
  type 4 B(2,22 ; 1,70) × 34,29 − 99,46 ; normale commune a — type 1 N(1,26 ; 0,22), type 2 N(1,30 ; 0,20), type 3
  NM(0,55 ; 1,12 ; 0,16 ; 0,45 ; 1,42 ; 0,17), type 4 B(2,94 ; 3,32) × 1,20 + 0,70. Tableau III (un modèle représentatif
  par type) : α = −76,60 / −69,59 / −75,03 / −86,86°, a = 1,13 / 1,51 / 1,47 / 1,31 cm. **Ces chiffres ne sont pas de
  Hollister** : Santos les reconstruit (Monte-Carlo) à partir des projections de Hollister et de leurs propres dimensions
  d'os.
- **Reconstruit par moi (calcul, à refaire par quiconque)** : moyenne d'une loi bêta B(A ; B) mise à l'échelle × s + c
  = A / (A + B) × s + c. Torsion : type 1 0,5508 × 32,79 − 98,37 = **−80,31°** ; type 3 0,5636 × 35,05 − 99,60 =
  **−79,84°** ; type 4 0,5663 × 34,29 − 99,46 = **−80,04°** ; type 2 −80,38° → **α ≈ −80°**, les quatre types d'accord
  à 0,5° près (dispersion d'un type : ≈ 7°). Normale commune : type 1 1,26 ; type 2 1,30 ; type 3 0,55 × 1,12 + 0,45 ×
  1,42 = 1,255 ; type 4 0,4696 × 1,20 + 0,70 = 1,264 → **a ≈ 1,26 cm** pour un métacarpien de 5,29 cm, soit
  **a / L_mc = 0,238** ; à l'échelle de B5 (L_mc = 0,251 × 17,23 = 4,33 cm) : **1,03 cm**.

**Conversion de la torsion dans la convention de B5.** Santos : pouce **droit**, rotations positives = flexion et
**adduction** (fig. 1), x₁ (normale commune) du trapèze vers le métacarpien ; z₂ = R(x₁, −80°) z₁. B5 : main **gauche**,
abduction > 0. Le miroir S (droite → gauche) change le sens des rotations : les axes orientés par « rotation positive »
sont des pseudo-vecteurs, z₁' = −S z₁ (flexion > 0 dans les deux modèles), z₂' = −S z₂, x₁' = S x₁ (direction
distale, vrai vecteur). Comme S R(x, θ) S = R(S x, −θ) : z₂' = −S z₂ = −(S R(x₁, −80°) S)(S z₁) =
−R(x₁', +80°)(−z₁'), soit **z₂' = R(x₁', +80°) z₁'**. Dans B5, z₁' = fe (flexion > 0 des deux côtés), x₁' = n, et
l'axe AA est orienté abduction > 0 : aa = −z₂' = −R(n, 80°) fe = **R(n, −100°) fe** (pour v ⊥ k : −R(k, 80°) v =
R(k, −100°) v). D'où `cmc_torsion_deg` = **−100°** (les deux droites
à 80° l'une de l'autre) ; le § 10 avait −90°. Cette conversion suppose que le sens « flexion > 0 » de Santos est celui de
B5 et que leur x₁ va vers le distal ; **le signe opposé (−80°) est essayé en variante**.

**Les deux axes retenus (au neutre, × 1,0).**

| | valeur | origine |
|---|---|---|
| axe FE : direction | −w (normale à la paume, fixe dans la paume, inchangée) | **dette** : β = 13,6 ± 16,5° de Hollister (lu chez Santos) non utilisé, sa ligne de référence n'est pas lisible |
| axe AA : direction | fe tourné de **−100°** autour de la normale commune n | Santos tableau II (≈ −80°, ma moyenne), converti ci-dessus |
| normale commune n | composante de t_neutre perpendiculaire à fe, vers le distal | **choix de modèle** : la normale commune suit le métacarpien (fig. 1 de Santos), sa direction exacte n'est pas donnée |
| position de l'axe AA | sur l'axe du métacarpien, à **l/L = 0,125** × L_mc = **0,54 cm** de la base C | Hollister l/L (lu chez Santos, tableau I) ; mesurée depuis la base : **hypothèse** (le sens de l n'est pas lisible) ; t/T = 0,595 (≈ milieu de l'épaisseur) arrondi à l'axe : **dette** ≤ 0,1 × épaisseur |
| distance entre les axes (normale commune) | **0,238** × L_mc = **1,03 cm** ; axe FE à 1,03 cm de l'axe AA, côté proximal (dans le trapèze, à 0,49 cm de C) | Santos tableau II (1,26 cm / 5,29 cm, ma moyenne), mis à l'échelle de la longueur du métacarpien : **choix de modèle** |

**Composition et position du métacarpien.** `CMC(φ, α) = FE(φ ; par P_fe) ∘ AA(α ; par P_aa) ∘ AX(ψ(φ, α) ; par C)` : la
pronation couplée (§ 10.7, loi inchangée, ψ = k_f φ + 0,5 α) autour de l'axe propre du métacarpien, puis l'abduction
autour de l'axe AA porté par le métacarpien, puis la flexion-extension autour de l'axe FE fixe. Les axes ne se coupant
plus, **la base du métacarpien se déplace** quand la CMC tourne (test `test_la_base_bouge_avec_des_axes_decales`).
Torsion −90°, décalages nuls et orientation axiale nulle redonnent le § 10.8 exactement (`test_reduit_aux_axes_du_10_8`).

**Pose de construction, repos, invariant.** La pose vide de `transformations` reste **le repos** (le pouce au neutre
mesuré, § 10.8, inchangé : 37,6° / 23,8°). Le passage **construction → neutre** est une transformation explicite,
`passage_construction_neutre` : les deux rotations du § 10.8 par C (`cmc_de_construction`, inchangées, (−22,4° ;
−23,8°)), puis l'orientation axiale estimée autour de t_neutre ; il garde la base en C et amène le métacarpien de
construction sur t_neutre (`test_repos_pouce_au_neutre`). Ce passage **place les pièces au repos ; il n'est pas la
cinématique de la CMC**. En angles des axes obliques, la pose de construction se lit par `cmc_de_construction_lue`
(direction du métacarpien seulement : avec des axes décalés, la base ne revient pas en C) — c'est elle que le recalage
prend comme état « avant » pour compter les déplacements ; l'état « avant » des points de peau reste la pose de référence
telle quelle (14 910 / 16 950, max 4,51 cm).

**L'orientation axiale du métacarpien, estimée par la pulpe.** Le neutre du § 10.8 fixe la direction du métacarpien,
pas sa rotation propre : elle venait implicitement du plan de flexion de construction (45°) et du chemin à deux axes.
Elle est maintenant **estimée sur le maillage** :
1. `fr3d/blender/pulpe_pouce.py` (Blender 4.5.9, même lecture des branches que le recalage, § 8.2) : axe distal du pouce
   (SVD des centroïdes des 2 derniers cm de la ligne médiane) ; sommets à moins de 1,3 cm de cet axe, entre 0,5 et 2,0
   cm derrière le bout (la calotte exclue), projetés perpendiculairement à l'axe ; le **petit axe** de leur covariance
   est la direction ongle ↔ pulpe (la phalange distale est aplatie : demi-axes 0,47 / 0,56 cm). Trois autres fenêtres
   (0,5–1,5 ; 1,0–2,5 ; 0,3–1,2 cm) pour l'incertitude ;
2. `fr3d/checks/orientation_axiale_cmc.py` (Python pur) : le signe — la pulpe est le bout du petit axe tourné vers les
   doigts (+v) **et** vers la paume (+w), sinon l'estimation est refusée ; transport sur le métacarpien (rotation
   minimale de l'axe distal vers t, la direction CMC → MCP du § 10.8) ; **azimut autour de t** depuis la normale à la
   paume, dans le sens de la pronation ; la même lecture pour la pulpe du modèle au neutre (la direction de flexion
   MCP / IP) ; **orientation axiale = azimut maillage − azimut modèle**.
3. **Résultat (entrée du modèle, pas un chiffre de la pince)** : azimut de la pulpe du maillage **64,0°** (63,9 / 62,9 /
   62,8 / 66,5° selon la fenêtre), du modèle **45,0°** → **orientation axiale estimée +19,06°** (pronation), retenue
   **19,1°** (`test_orientation_axiale_estimee`, écart < 0,05°). **Incertitude de lecture ±2,5°** (dispersion des
   fenêtres et des deux lectures, transport / projection). Ce n'est pas toute l'incertitude : l'hypothèse « petit axe de
   la section = normale de la pulpe », et l'identification de la pulpe du maillage à la direction de flexion MCP / IP de
   B5, ne sont pas chiffrées — d'où la sensibilité à ±10° exigée par Pepper, donnée au § 11.6.
- C'est **un terme de la loi de couplage**, pas un degré de liberté : la rotation axiale totale du métacarpien est
  orientation axiale + ψ(φ, α) ; aucune pose ne la donne, le solveur garde ses quatre inconnues
  (`test_orientation_axiale_pas_un_degre_de_liberte`). La borne de 24° porte sur ψ, comme avant.

**Les deux signes, la règle (celle du § 10.8, inchangée).** Signe de Crisco k_f = +0,5, signe inversé k_f = −0,5, k_a =
+0,5 dans les deux cas. **Si le signe de Crisco tient le critère 1 aux trois longueurs, il est retenu et le signe inversé
disparaît du modèle.** Sinon le signe inversé est gardé, documenté comme choix de modèle, avec les deux colonnes. Pour
chaque signe : face à face aux trois longueurs, résidu, écart des bouts, CMC (flexion, abduction) et marge à chaque
butée, pronation atteinte ; test rouge ; lecture à domaine réduit de 5°.

**Les critères de la passe (Pepper), aux trois longueurs (× 0,9 / × 1,0 / × 1,1).**
1. face à face < 90° ;
2. résidu de position et écart des bouts inchangés (≤ 3·10⁻⁵ cm ; 0,05 cm ± 0,0005) ;
3. au moins **5° de marge sur chaque butée de CMC**, flexion **et** abduction (sur la pince de `resoudre_pince`) ;
4. `test_rouge_pouce_sans_flexion` rouge (`ok` faux), ni modifié ni relâché ;
5. recalage B5 refait : **métacarpien du pouce ≤ 0,10 cm** (0,04 au § 11.5) et **doigts longs ≤ 0,27 cm**, sans
   régression (2 309 points hors du corps au plus, 4 phalanges au plus au-dessus de 0,22 cm). Le résidu du pouce
   **entier** (sa p2, MCP et IP en butée) est donné à part, pour information : ce n'est pas un critère de cette passe.

Aucun seuil n'est déplacé, aucune butée élargie. **Sensibilités** (chacune change une seule valeur, les deux signes, les
trois longueurs) : torsion ±10° (−90°, −110°) et signe opposé (−80°) ; normale commune ±0,2 cm ; position de l'axe AA
±0,2 cm ; orientation axiale ±10° (et 0, l'orientation implicite du § 10.8) ; et, pour référence, les axes du § 10.8
avec l'orientation estimée — pour que Pepper sépare ce qui tient à la source de ce qui tient au modèle.

**Dette, écrite.** (a) Hollister non lu : valeurs de seconde main (Santos), dont la torsion et la normale commune sont
des reconstructions de Santos avec ses propres dimensions d'os ; (b) l'orientation de l'axe FE (β = 13,6°) et la
position t/T de l'axe AA ne sont pas reproduites ; (c) la mise à l'échelle par la longueur du métacarpien est un choix ;
(d) la borne de pronation reste **24°, provisoire et non sourcée** — écart à Cooney 1981 (arc de rotation axiale 17°,
contre 47,5° pour la loi) ; (e) les pièces de la CMC restent dans leur axe de construction (cardan : dette du § 10.6),
la pronation et l'orientation axiale n'ont pas de pièce.

**Hors de cette passe** : `degagements.json` intouché, ligne de base `5c91e7a` conservée, `mesures_b5.json` reste le
fichier suivi (pas la version régénérée) ; rien n'est déclaré ni régénéré pour FR3DV2-24 (le commit de ligne de base se
fera à part, après validation de Pepper, une fois la CMC stabilisée). Pas de merge.

### 10.10 La loi de couplage sous condition, les oppositions, le partage de l'arc d'abduction (méthode, écrite avant les chiffres du § 11.7)

*Décisions de Pepper (2026-12-09), après le § 11.6, appliquées telles quelles.* Code : `fr3d/checks/main.py`
(`resoudre_opposition`, `controle_opposition`, `DOIGTS_OPPOSITION` ; `bouts`, `resoudre_pince` et leurs auxiliaires
prennent le doigt opposé en argument, l'index par défaut), `fr3d/checks/mesure_oppositions.py` (artefact
`fr3d/articulations/mesures_oppositions.json`), `build.py` (B5 5 bis), tests `TestOppositions`. *Transparence : comme
aux § 10.7 à § 10.9, des lectures ont tourné pendant l'écriture (pince sans loi reproduite, 84,60 / 81,98 / 79,68° ;
oppositions sans loi et avec les deux signes, dans les butées et à flexion de CMC élargie ; pince en fonction de la
butée d'abduction). Les règles ci-dessous sont celles de Pepper ; la seule qui m'appartient — le partage exact de l'arc
— est écrite comme une règle, et ses chiffres viennent au § 11.7.*

**1. La loi de couplage : supprimée sous condition.** Sans la loi, la pince pouce-index est plus en face qu'avec
(81,98° contre 83,39° à × 1,0, § 11.6) : l'orientation axiale estimée (+19,1° ± 2,5°, constante) suffit à tourner la
pulpe vers l'index. Mais en anatomie la pronation sert surtout à l'opposition vers les doigts **éloignés**. D'où la
condition, qui décide :

- **les contrôles** : opposition **pouce → annulaire** et **pouce → auriculaire**, pulpe à pulpe, **face à face < 90°**,
  aux trois longueurs (× 0,9 / × 1,0 / × 1,1), **sans loi de couplage** (k_f = k_a = 0 : pronation nulle, l'orientation
  axiale gardée), **rapportés à part** de la pince pouce-index ;
- **si les deux passent** aux trois longueurs : la loi est **supprimée** — pronation nulle, `pronation_par_flexion` =
  `pronation_par_abduction` = 0, l'orientation axiale reste la seule constante (§ 10.9 : +19,1° ± 2,5°, lecture) ;
- **si elles échouent** : la loi **revient**, et ce sont **les oppositions qui fixent son signe** — pas la pince
  pouce-index (Crisco à 90,03° à × 0,9 ne décide de rien). Règle écrite ici : le signe retenu est celui (Crisco
  k_f = +0,5, ou inversé k_f = −0,5 ; k_a = +0,5) sous lequel **les deux oppositions passent** aux trois longueurs, dans
  les butées. **Si aucun signe ne les fait passer, le signe n'est pas fixé par cette passe** : le code garde la loi de
  `c9bd35b` (signe inversé) sans la changer, et la lecture des deux signes (face à face à l'atteinte la plus proche, et
  à flexion de CMC élargie, ci-dessous) est donnée pour que Pepper tranche.

**Le contrôle d'opposition, à part entière** (`resoudre_opposition`, `controle_opposition`). C'est le contrôle de la
pince appliqué à un autre doigt, rien de plus, rien de moins : **mêmes 4 inconnues** (t du doigt opposé, sous le même
couplage MCP / IPP / IPD et les mêmes butées dessinées ; flexion et abduction de CMC ; flexion du pouce), **même
résidu** (le centre du bout du pouce sur l'axe du bout du doigt, à r + r + 0,05 cm devant lui), **même lecture des
bouts** (`bouts(..., doigt=)`, la sphère du bout de la phalange distale et sa direction), **même métrique face à face**
(angle entre la direction du bout du pouce et l'opposée de celle du bout du doigt), **même seuil** (< 90°,
`FACE_A_FACE_MAX_DEG`), **mêmes départs** et même descente le long des solutions exactes (`_affiner_face`). L'écartement
du doigt opposé n'est pas une inconnue (0, comme pour l'index) : l'ajouter rendrait le contrôle plus facile que celui
de la pince. Conforme = **exacte** (résidu < 10⁻³ cm), **face à face < 90°**, **dans les butées**
(`controle_pince_dans_butees`, inchangé), **sans interpénétration**. Une opposition non atteinte se dit avec son résidu.
Pour lecture seulement (aucune butée de B5 ne change) : la même opposition avec la **flexion de CMC portée à 90°** (la
flexion que l'opposition demanderait, et le face à face qu'elle aurait si la CMC y allait), jugée sur les vraies butées.

**2. Le partage de l'arc d'abduction autour du neutre mesuré.** La cible reste la pince. Le partage symétrique du § 10.8
(±21°) était l'hypothèse minimale ; Pepper demande plus d'amplitude côté **abduction palmaire**, **45° au plus** au
total. Règle :

1. **arc total : 45°**, la borne haute de la plage de Pepper (40–45°) ; l'arc moyen de Cooney (42°) y est contenu, la
   différence (3°) est un **choix**, pas une mesure ;
2. **butée d'abduction A = A₀ + 5°**, où A₀ est la plus petite butée d'abduction entière (pas de 1°, grille 16–26°,
   adduction et flexion-extension inchangées) pour laquelle la pince de `resoudre_pince` est **face à face < 90° aux
   trois longueurs**, avec la loi du code (point 1). C'est la part de l'arc qu'exige la pince avec 5° de marge ;
3. **butée d'adduction = 45° − A** ; elle doit rester ≥ **7,5°** (le recalage place la CMC à −2,5° d'abduction, § 11.6,
   plus 5° de marge). Si A > 37,5°, le partage est **impossible dans 45°** : l'arc qu'il faudrait (A + 7,5°) est donné
   et on s'arrête là, sans élargir ;
4. la flexion-extension reste **±26,5°** (Cooney, partagée également) ; la borne de pronation reste **le maximum de la
   loi sur les butées, arrondi au degré supérieur** (règle du § 10.7, dette inchangée).

**Pourquoi ce partage, et ce qu'il ne fait pas.** Cooney et al. 1981 donnent des arcs, pas leur répartition ; aucune
source lue ne place le repos du trapézo-métacarpien au milieu de sa course en abduction. La seule donnée chiffrée que le
modèle a sur ce partage est fonctionnelle : la pince pulpe à pulpe, qui demande de l'abduction palmaire (§ 11.6 : sur sa
butée dans toutes les variantes). Le côté adduction n'a pas de besoin fonctionnel dans B5 au-delà du recalage
(−2,5°) ; la pose de construction (métacarpien dans le plan de la paume, −24,2° d'abduction lue) était déjà hors du
domaine et le reste — elle n'est pas une pose admissible (§ 10.3). **Ce que la règle ne garantit pas** : la pince que
rend `resoudre_pince` est **la plus face à face** que le modèle permet, et le face à face baisse quand l'abduction monte
(lecture : butée 30° → 72,97°, 40° → 63,3° à × 0,9) ; elle reste donc **sur la butée d'abduction, quelle qu'elle soit**.
Le critère 4 (≥ 5° de marge **sur la pince rendue**) n'est pas tenu par un partage : la règle donne une pince en face qui
**garde** 5° de marge (lue à domaine réduit de 5°), pas une pince rendue loin de la butée. Le critère est appliqué tel
qu'écrit et son chiffre donné.

**3. Sensibilité à l'orientation axiale.** Tout repose sur l'orientation axiale estimée (+19,1° ± 2,5°). Le face à face
de la pince est redonné pour **−10, −5, −2,5, +2,5, +5, +10°** autour de 19,1°, aux trois longueurs, avec le modèle
retenu (loi et partage) ; on dit si le critère 1 tient sur **±2,5°** (l'incertitude de lecture) et sur ±10°.

**4. Ce qui ne change pas.** `_affiner_face` : **pas de reprojection** (si le résidu rendu dépasse 3·10⁻⁵ cm, le
critère 3 échoue et se dit avec son chiffre). Hollister **non bloquant** : Santos & Valero-Cuevas 2006 suffit ; la dette
(β = 13,6° de l'axe FE, t/T) reste au § 10.9 (b). `test_rouge_pince_par_le_cote_sans_pronation` (« sans aucune rotation
axiale, par le côté ») et `test_rouge_pouce_sans_flexion` restent **tels quels**.

**Les critères de la passe (Pepper), aux trois longueurs.**
1. pince pouce-index **face à face < 90°** ;
2. oppositions **pouce → annulaire** et **pouce → auriculaire**, pulpe à pulpe, **face à face < 90°**, rapportées à part ;
3. position et écart entre les bouts inchangés (**résidu ≤ 3·10⁻⁵ cm ; 0,05 cm ± 0,0005**) ;
4. **au moins 5° de marge** sur les butées de flexion **et** d'abduction de la CMC (sur la pince rendue) ;
5. `test_rouge_pouce_sans_flexion` **rouge** (`ok` faux) ;
6. recalage B5 : **métacarpien ≤ 0,10 cm, doigts longs ≤ 0,27 cm**, sans régression (2 305 points hors du corps, 4
   phalanges au-dessus de 0,22 cm, au plus). Le pouce **entier** et sa phalange distale sont donnés à part, pour
   information.

Un critère non tenu se dit avec son chiffre. **Aucun seuil déplacé**, aucune butée élargie hors de la règle du point 2.
`degagements.json` intouché, ligne de base `5c91e7a` conservée, `mesures_b5.json` reste le fichier suivi,
`diagnostic_pince_cmc.json` reste non suivi. PR #29 en brouillon.

### 10.11 Signe de Crisco, pince cherchée dans le domaine réduit de 5°, oppositions rattachées à FR3DV2-27 (méthode, écrite avant les chiffres du § 11.8)

*Décisions de Pepper (2026-12-09), après le § 11.7, appliquées telles quelles.* Code : `fr3d/articulations/b5_main.py`
(`pronation_par_flexion`), `fr3d/checks/main.py` (`MARGE_BUTEES_CMC_DEG`, `bornes_pince(p, marge_cmc_deg)`,
`resoudre_pince(..., marge_cmc_deg=)`, `marges_cmc`, `trajectoire_opposition`, `controle_trajectoire_opposition`),
`build.py` (B5 5, B5 5 bis), tests `TestSigneDeCrisco`, `TestOppositions`. *Transparence : comme aux § 10.7 à § 10.10,
des lectures ont tourné pendant l'écriture ; elles sont données ici quand elles ont façonné la règle, et leurs chiffres
complets viennent au § 11.8.*

**1. Signe de la loi : celui de Crisco.** k_f = **+0,5**, k_a = +0,5 : ψ = 0,5 (φ + α). Le signe inversé de `c9bd35b`
(k_f = −0,5) est quitté. Raison (Pepper) : anatomiquement le pouce **prone pendant l'opposition**, en même temps qu'il
fléchit et se met en abduction palmaire — c'est la logique du mouvement, pas une question de 0,03° de face à face. La
borne de pronation ne change pas : max de la loi sur les butées 25,25° (coin flexion 26,5° / abduction 24°) → 26°.

**Le verrou du signe : la trajectoire d'opposition** (`trajectoire_opposition`, `controle_trajectoire_opposition`,
`test_trajectoire_d_opposition_signe_de_crisco`). La trajectoire : du pouce au **neutre** (CMC 0 / 0, pouce droit) à la
**pince retenue** (× 1,0), les trois angles du pouce (flexion et abduction de CMC, flexion MCP / IP) menés ensemble,
linéairement, en **10 pas** ; l'index tenu à sa flexion de pince (la cible ne bouge pas). Sur chaque pas (s > 0), trois
affirmations **mesurées** :
1. **la pronation croît** strictement (ψ de la loi) ;
2. **le face à face s'améliore par la pronation** : le gain *face sans pronation − face avec la loi* (même pose, même
   orientation axiale, k_f = k_a = 0) est positif et croît strictement — la pulpe se tourne de plus en plus vers
   l'index ;
3. **la loi tourne la pulpe mieux que le signe contraire** : face avec la loi < face avec −k_f, même pose.

Pourquoi le gain et pas le face à face brut : le long de cette trajectoire, le face à face brut (angle entre les
directions des deux bouts) **n'est pas monotone** — au neutre, l'index fléchi à sa pose de pince et le pouce droit
donnent déjà 77,6° (lecture, × 1,0), sans que les pulpes soient en regard (les bouts sont à plusieurs centimètres) ; il
monte à 84,5° à mi-course puis redescend à la pince. Il mesure l'alignement des deux directions, pas la rotation de la
pulpe ; c'est la part qu'y apporte la pronation qui dit si la pulpe se tourne vers l'index. Une lecture de l'angle entre
la normale de la pulpe et la direction bout à bout n'est pas monotone non plus (elle diverge quand les bouts se
rapprochent) : écartée. Le point 1 seul ne verrouille pas le signe — avec k_f = −0,5, ψ croît aussi sur les
trajectoires de pince (l'abduction y domine) ; c'est le point 3 qui le verrouille : **rouge** écrit
(`test_rouge_signe_contraire_a_la_litterature`, k_f = −0,5 sur sa propre trajectoire), et `test_rouge_trajectoire_sans_pronation`
(sans loi, le point 1 échoue).

**2. Portée : les oppositions sortent de FR3DV2-26.** 54 à 84° de flexion de CMC n'est pas un pouce humain. Dans une
vraie main, le pouce atteint l'auriculaire parce que **la paume se creuse** (4ᵉ et 5ᵉ métacarpiens fléchis à leur base,
le 5ᵉ plus que le 4ᵉ) et que le doigt visé fléchit vers le pouce. Ticket **FR3DV2-27 « Arche palmaire et mobilité des
métacarpiens 4 et 5 »** (déjà créé, sans session ; non touché ici). Les deux contrôles **restent écrits**, un par doigt
(`test_opposition_pouce_annulaire_aux_trois_longueurs`, `..._auriculaire_...`), marqués `expectedFailure` avec la
référence FR3DV2-27 dans leur docstring et leur message ; un succès inattendu fait échouer la suite (unittest). Au
build, B5 5 bis écrit chaque manquement en ligne (« échec attendu (FR3DV2-27) ») et lève une **erreur si une opposition
passe**. Aucun n'est désactivé ni supprimé.

**3. La marge se lit sur la pince retenue.** La marge sert à ce que la pince ne repose jamais sur une butée ; elle
n'impose pas 60° d'abduction. Donc :
- le solveur (`resoudre_pince`, et `resoudre_opposition` qui l'appelle) cherche **la pince la plus face à face dans le
  domaine des butées de CMC réduit de 5° de chaque côté** (`MARGE_BUTEES_CMC_DEG = 5`) : flexion [−21,5 ; +21,5]°,
  abduction [−16 ; +19]° ; t de l'index et flexion du pouce gardent leurs butées ;
- les **butées anatomiques ne bougent pas** : arc de 45°, **24° palmaire / 21° en adduction**, ±26,5° ; c'est sur elles
  que `controle_pince_dans_butees`, `domaines` et B5 6 jugent, et sur elles que la marge est lue (`marges_cmc`) ;
- `marge_cmc_deg = 0` rend le solveur des passes précédentes (lectures, `test_signe_de_crisco_par_le_cote` historique,
  `test_rouge_solveur_sans_marge_sur_la_butee`).

La solution annoncée dans ce domaine (89,04 / 86,72 / 84,59°) **est retrouvée par le solveur, mais avec le signe
inversé** (lecture : CMC +9,3 / +8,7 / +8,2° ; +19,0°, résidu 10⁻⁶ cm) — c'est le chiffre du § 11.7, calculé avec la
loi du code d'alors. Avec le signe de Crisco, la lecture préalable donne autre chose (§ 11.8) ; **la règle écrite ici** :
la pince retenue est ce que rend le solveur dans le domaine réduit, avec le signe de Crisco ; si elle n'est pas exacte
ou pas en face, **le critère 1 échoue avec son chiffre** — aucune butée n'est élargie, aucun seuil déplacé, le signe
n'est pas changé pour faire passer la pince. Pour lecture seulement : la butée d'abduction qu'il faudrait (grille 25 à
30°, solveur à marge 5°) est donnée.

**4. Précision : reprojection finale.** Au § 11.7 (point 4), `_affiner_face` laissait 5 à 10·10⁻⁴ cm de résidu avec le
signe de Crisco (il garde un pas dès que le résidu est < 10⁻³ cm) : le critère 3 (≤ 3·10⁻⁵ cm) aurait échoué par la
précision du solveur, pas par le modèle. `resoudre_pince` reprojette maintenant la pince affinée (`_projeter`, mêmes
bornes, 10⁻⁶ cm), gardée seulement si le résidu baisse. Ni le critère, ni les bornes, ni le seuil d'exactitude (10⁻³ cm,
celui de `ok`) ne changent ; le test rouge du pouce sans flexion n'est pas exact (résidu en cm), la reprojection ne le
touche pas.

**5. Ce qui ne change pas.** `test_rouge_pouce_sans_flexion` et `test_rouge_pince_par_le_cote_sans_pronation` **tels
quels** (ils appellent `resoudre_pince` par défaut, donc maintenant à marge 5° : leur affirmation n'est pas relâchée) ;
`FACE_A_FACE_MAX_DEG` = 90° ; jeu des bouts 0,05 cm ; seuils du recalage. `degagements.json` intouché, ligne de base
`5c91e7a` conservée, `mesures_b5.json` reste le fichier suivi (périmé depuis `13bca90`, B5 7, non régénéré),
`diagnostic_pince_cmc.json` non suivi.

**Les critères de la passe (Pepper), aux trois longueurs (× 0,9 / × 1,0 / × 1,1).**
1. pince pouce-index **face à face < 90°**, avec **5° de marge sur toutes les butées de la CMC** (flexion et abduction),
   lue sur la posture retenue ;
2. **signe de Crisco** en place, avec son test de trajectoire ;
3. position et écart entre les bouts inchangés (**≤ 3·10⁻⁵ cm ; 0,05 cm ± 0,0005**) ;
4. `test_rouge_pouce_sans_flexion` rouge (`ok` faux) et `test_rouge_pince_par_le_cote_sans_pronation` intact ;
5. recalage B5 : **métacarpien ≤ 0,10 cm, doigts longs ≤ 0,27 cm**, sans régression (2 305 points hors du corps, 4
   phalanges au-dessus du seuil) ; pouce entier et phalange distale à part, pour information ;
6. oppositions pouce-annulaire et pouce-auriculaire **en échec attendu**, rattachées à FR3DV2-27.

Un critère non tenu se dit avec son chiffre. **Aucun seuil déplacé, aucune butée élargie.**

### 10.12 Partage de l'arc d'abduction 27° palmaire / 18° en adduction, avec le signe de Crisco (méthode, écrite avant les chiffres du § 11.9)

*Décisions de Pepper (2026-12-09), après le § 11.8, appliquées telles quelles.* Code : `fr3d/articulations/b5_main.py`
(`butees_cmc`, `butee_pronation_deg`), `tests/test_main.py` (`test_marge_lue_sur_la_pince_retenue` : épinglage des
butées), `fr3d/checks/mesure_arc_27_18.py` (artefact `fr3d/articulations/mesures_arc_27_18.json`). *Transparence : les
chiffres de ce partage ont déjà été lus au § 11.8 (grille d'abduction, 87,89 / 85,77 / 83,74°) ; le § 11.9 les mesure sur
le modèle du code, avec tous les critères.*

**1. Le partage : 27° d'abduction palmaire, 18° en adduction, arc de 45° inchangé.** C'est **la règle du § 10.10,
recalculée avec le bon signe** : A₀ = 22° (la plus petite butée d'abduction entière où la pince sans marge est en face
aux trois longueurs avec la loi de Crisco ; 21° donne 90,03° à × 0,9, § 11.6), A = A₀ + 5° = **27°**, adduction
45 − 27 = **18°** (≥ 7,5° : tenu). La flexion-extension reste ±26,5°. Le sens est anatomique : depuis le neutre, le
pouce a plus de course vers la paume qu'en adduction.

> **Le partage 24 / 21° ne doit pas être réutilisé.** Il a été calculé au § 11.7 (A₀ = 19°) avec la loi du code d'alors,
> **le signe inversé** (k_f = −0,5, `c9bd35b` à `49ad259`). Le § 10.11 l'a gardé en changeant de signe : l'erreur de
> propagation venait des chiffres de ce signe-là (89,04 / 86,72 / 84,59°), et avec le signe de Crisco ce partage ne
> laisse **aucune pince** dans le domaine réduit de 5° (§ 11.8 : 0,037 / 0,057 / 0,071 cm). Toute règle qui dépend de
> la loi (A₀, le partage, la borne de pronation) **se recalcule quand la loi change**.

**2. La borne de pronation suit la règle du § 10.7**, sans autre changement : maximum de la loi sur les butées, arrondi
au degré supérieur — 0,5 × 26,5 + 0,5 × 27 = 26,75° au coin (flexion 26,5°, abduction 27°) → **27°** (26° avant).
`test_partage_des_arcs_autour_du_neutre` l'affirme déjà (`ceil(pronation_max)`), il n'est pas modifié.

**3. Options écartées.** Garder 24 / 21° en lisant la marge à 0° sur l'abduction (la pince reviendrait sur sa butée) :
**exclue**. Revenir au signe inversé : **refusée** par le test de trajectoire, qui reste le verrou.

**4. Deux validations de Pepper.**
- **La reprojection finale du solveur** (`resoudre_pince`, § 10.11 point 4) est **validée** : elle est utilisée dans la
  recherche de la pince.
- **Le test de trajectoire porte sur l'apport de la pronation**, pas sur le face à face brut, qui n'est pas monotone
  (§ 10.11). C'est le verrou du signe : il doit échouer si la loi reprend un signe contraire à la littérature
  (`test_rouge_signe_contraire_a_la_litterature`, inchangé). Formulation gardée telle quelle.

**5. Ce qui ne change pas.** Le solveur à 5° de marge (`MARGE_BUTEES_CMC_DEG`, domaine réduit maintenant flexion
[−21,5 ; +21,5]°, abduction [−13 ; +22]°), la loi (k_f = k_a = +0,5), l'orientation axiale, les axes de Hollister,
`FACE_A_FACE_MAX_DEG` = 90°, le jeu des bouts 0,05 cm, les seuils du recalage. `test_rouge_pouce_sans_flexion` et
`test_rouge_pince_par_le_cote_sans_pronation` **tels quels** ; les deux oppositions restent `expectedFailure`
(FR3DV2-27), un succès inattendu fait échouer la suite. `degagements.json` intouché, ligne de base `5c91e7a` conservée,
`mesures_b5.json` reste le fichier suivi (non régénéré), `diagnostic_pince_cmc.json` non suivi. PR #29 en brouillon.

**Les critères de la passe (Pepper), aux trois longueurs (× 0,9 / × 1,0 / × 1,1).**
1. pince pouce-index **exacte, face à face < 90°**, avec **5° de marge sur toutes les butées de la CMC** (flexion et
   abduction), marge lue sur la posture retenue ;
2. position et écart entre les bouts inchangés (**≤ 3·10⁻⁵ cm ; 0,05 cm ± 0,0005**) ;
3. **test de trajectoire de Crisco vert** ;
4. les deux tests rouges **tenus et non modifiés** : le pouce sans flexion (`ok` faux) et « sans aucune rotation axiale,
   contact par le côté » ;
5. recalage B5 : **métacarpien ≤ 0,10 cm, doigts longs ≤ 0,27 cm**, sans régression (2 305 points hors du corps, 4
   phalanges au-dessus du seuil) ; le pouce entier et sa phalange distale à part, pour information ;
6. oppositions pouce-annulaire et pouce-auriculaire **en échec attendu** sous FR3DV2-27, **sans succès inattendu**.

Un critère non tenu se dit avec son chiffre ; rien n'est poussé de plus, **aucun seuil ni aucune butée n'est ajusté**
pour le faire tenir.

## 11. Pronation couplée — les chiffres (écrits après le commit de la méthode, `0c86d4c`)

Calculs : `python -m fr3d.checks.mesure_pince_pronation` (chiffres bruts :
`fr3d/articulations/mesures_pince_pronation.json`) ; recalage : `fr3d/blender/recalage_main.py` (Blender 4.5.9, 68 s,
artefact `fr3d/articulations/recalage_main_b5_pronation.json` ; l'artefact du § 9, `recalage_main_b5.json`, est
gardé tel quel). Référence « avant » : le diagnostic du 09/12 (`diagnostic_pince_cmc.json`, non commité, § 10.4) —
le même solveur, relancé à pronation nulle, le reproduit au centième de degré.

### 11.1 Le contrat de la pince, avant / après

| contrôle (seuil inchangé) | × 0,9 avant → après | × 1,0 avant → après | × 1,1 avant → après |
|---|---|---|---|
| **face à face < 90°** | 110,18 → **80,64°** | 108,36 → **80,39°** | 106,50 → **79,97°** |
| résidu (< 1·10⁻³ cm) | 0 → 2,9·10⁻⁵ cm | 0 → 1,8·10⁻⁵ cm | 0 → 1·10⁻⁶ cm |
| écart des bouts (0,05 ± 0,0005 cm) | 0,05 → 0,05 | 0,05 → 0,05 | 0,05 → 0,05 |
| angles hors bornes (`controle_pince_dans_butees`, ψ compris) | aucun → aucun | aucun → aucun | aucun → aucun |
| interpénétrations à la pince | aucune → aucune | aucune → aucune | aucune → aucune |
| `ok` (exacte ET face à face < 90°) | faux → **vrai** | faux → **vrai** | faux → **vrai** |

La pince après (× 1,0) : CMC **flexion −26,5°** (extension, **sur la butée** de Cooney), abduction +13,9°, **pronation
couplée +20,2°** (sous la borne de 24°), flexion du pouce 42,7° (MCP 42,7°, IP 56,9°), index t 58,3°. × 0,9 : (−26,5°,
+15,3°, ψ 20,9°) ; × 1,1 : (−26,5°, +12,8°, ψ 19,7°). **À lire** : le diagnostic disait « aucun angle en butée » ;
maintenant la CMC est à sa butée d'extension aux trois longueurs. C'est dans le domaine (le contrôle passe), mais c'est
le signe que la pince utilise tout l'arc d'extension de Cooney : le neutre de B5 (§ 10.3, non sourcé) est la variable à
regarder si la pince doit avoir de la marge.

### 11.2 Le test rouge du pouce sans flexion (MCP et IP bloquées à 2°), tel quel

| | avant (deux axes) | après (pronation couplée) |
|---|---|---|
| résidu | 1·10⁻⁶ cm | **1·10⁻⁶ cm** |
| face à face de la pince exacte la plus en face | 102,57° | 102,57° |
| `ok` | vrai (test **vert = échec du rouge**) | **faux (test rouge, il passe)** |

**Un point du contrat n'est pas tenu, et ne peut pas l'être par une pronation : « résidu ≥ 0,001 cm ».** Le résidu reste
1·10⁻⁶ cm parce que le bout d'un pouce droit est sur l'axe de la pronation (§ 10.7, test
`test_le_bout_du_pouce_droit_ne_depend_pas_de_la_pronation`) : la solution (CMC +22,6°, +7,3°) est la même avec ou sans
loi, seule ψ change (−7,7° contre 0). Le test est rouge — `ok` faux — parce que la pince est maintenant définie bout à
bout : le pouce droit touche par le côté (102,6° ≥ 90°). Le test n'a pas été modifié ; aucun seuil n'a bougé. Pour que le
résidu lui-même dépasse 0,001 cm, il faudrait réduire le domaine de la CMC (ce que la pronation ne fait pas) — non fait,
ce n'est pas ce qui a été décidé.

### 11.3 La référence `opposition` (commit `21c6769`)

Relue par `git archive 21c6769` dans un dossier temporaire et lancée dans un processus séparé (test
`test_opposition_21c6769`) : face à face **14,42 / 17,38 / 21,31°** (× 0,9 / 1,0 / 1,1), opposition 103,7 / 101,2 /
99,0°, résidu ≤ 1·10⁻⁶ cm — **17,38° à × 1,0**, la référence est reproduite à 0,00° près.

### 11.4 Le recalage B5 refait (CMC à trois axes : deux libres + pronation couplée, écartement à la MCP)

| | § 9 (opposition, sans écartement) | deux axes seuls (comparaison, `--sans-pronation`) | **CMC + pronation couplée** |
|---|---:|---:|---:|
| **résidu de la main** (p95 max par phalange) | **1,73 cm** (pouce mc) | 1,906 cm (pouce p2) | **1,903 cm (pouce p2)** |
| points de peau hors du corps (sur 16 950) | 8 227 | 2 310 | **2 309** |
| résidu des quatre doigts longs | 1,10 cm (auriculaire p3) | 0,27 cm (index p1) | **0,27 cm (index p1)** |
| phalanges ≥ 0,22 cm | 12 sur 15 | 4 | **4** (pouce p1 0,31, pouce p2 1,90, index p1 0,27, index p2 0,23) |
| pouce mc / p1 / p2 (p95) | 1,73 / 1,38 / 1,23 | 0,04 / 0,31 / 1,91 | 0,04 / 0,31 / 1,90 |

États « avant » et « après rigide » identiques au § 9 (contrôle de reproduction : 14 910 points hors du corps, max
4,51 cm ; rotation 6,52°). Angles retenus : CMC (−23,5° ; −8,5°) depuis le neutre, **ψ = +7,5°** ; pouce MCP −0,5°
(butée d'extension) et IP 80,5° (butée de flexion), tous deux « hors butée » avec le meilleur élargi au **bord** du
domaine élargi (135°) — la même signature qu'au § 9.3 : le critère enroule la phalange dans la paume ; écartements
index −11,25°, majeur +6°, annulaire +3°, auriculaire −17,25° ; aucun angle rendu hors des butées.

**Le résidu monte : 1,73 → 1,90 cm (+0,17 cm). Pourquoi.**
- **Pas à cause de la pronation** : à loi annulée, le résidu vaut 1,906 cm ; la pronation le baisse de **0,002 cm**
  (ψ = 7,5° à la CMC retenue). Elle ne fait presque rien au recalage, ce qui est attendu : elle tourne le pouce autour de
  son axe, et le pouce recalé est presque droit en MCP.
- **À cause des butées de la CMC** : au § 9, l'opposition n'avait pas de butée dédiée ([0 ; 120]°) et le pouce partait
  de la pose de construction ; maintenant la CMC est bornée par Cooney autour du neutre, et la pose de construction en
  est **hors** (§ 10.3). Le pouce recalé ne peut pas retourner où il était : le métacarpien se place mieux (pouce mc
  1,73 → 0,04 cm) mais le bout du pouce, au bout de la chaîne, sort davantage (pouce p2 1,23 → 1,90 cm ; bout du pouce
  +1,42 → +2,11 cm hors du corps).
- **Le reste de la main s'améliore fortement**, par l'écartement : 8 227 → 2 309 points hors du corps, résidu des quatre
  doigts 1,10 → 0,27 cm, 12 → 4 phalanges au-dessus du seuil.
- Lecture de la remesure (§ 10.5) : 1,90 > 0,22 cm → **« longueurs, phalange par phalange »** ; branche du § 8.4 :
  « les deux ». Mais la phalange qui fait le résidu est le pouce p2, dont les deux charnières sont à leurs butées avec le
  meilleur élargi au bord : comme au § 9.3, ce n'est pas lisible comme une longueur. Sans le pouce, le résidu (0,27 cm,
  index p1, dont 335 des 360 points dehors sont dans le tiers distal, là où est la chape de l'IPP) est à 0,05 cm du
  seuil. Pouce p2 : tous ses points des tiers milieu et distal sont dehors (157 / 157, 149 / 149).

### 11.5 Neutre recentré — les chiffres (écrits après le commit de la méthode, `419af30`)

Calculs : `python -m fr3d.checks.neutre_cmc` (le neutre), `python -m fr3d.checks.mesure_pince_neutre` (les deux signes,
artefact `fr3d/articulations/mesures_pince_neutre.json`), recalage `fr3d/blender/recalage_main.py` (Blender 4.5.9,
artefacts `recalage_main_b5_neutre.json` — signe inversé, celui du code — et `recalage_main_b5_neutre_crisco.json` —
`--pronation-par-flexion 0.5`). Les artefacts du § 9 et du § 11.4 sont gardés tels quels.

**Le neutre mesuré.** Direction CMC → MCP du pouce de la silhouette dans (u, v, w) : (0,725 ; −0,559 ; 0,403), soit
**37,65° d'abduction radiale et 23,79° d'abduction palmaire** ; retenu **37,6° / 23,8°** (ancien : 15° / 30°). Contrôles
de vraisemblance : la MCP tombe à −0,84 cm sur l'axe proximal (au début de la branche, comme attendu), l'axe passe à
0,56 cm du centre de la CMC. Lecture de l'axe proximal seul : 39,0° / 16,5° (la 1ʳᵉ phalange du maillage est un peu plus
radiale et 7,3° plus près de la paume que le métacarpien). Pose de construction des pièces depuis le nouveau neutre :
(−22,4° ; −23,8°), toujours hors du domaine en adduction.

**Confirmation indépendante par le recalage.** Le recalage B5, qui ajuste la CMC librement dans ses butées sur la peau
de la silhouette, la place à **(−0,5° ; −2,25°) du neutre mesuré** (les deux signes). Au § 11.4, avec l'ancien neutre,
il l'avait placée à (−23,5° ; −8,5°), soit — converti (§ 10.8) — à (−0,9° ; −2,3°) du neutre mesuré. Deux lectures
différentes du même maillage (ligne médiane d'une part, distance de la peau d'autre part) donnent le même métacarpien à
2,3° près.

**L'essai des deux signes — pince (Gauss-Newton + descente le long des pinces exactes, `resoudre_pince`).** Marges en
degrés jusqu'à chaque butée (butées ±26,5° en FE, ±21° en AA) ; ψ = pronation couplée.

| | Crisco × 0,9 | Crisco × 1,0 | Crisco × 1,1 | inversé × 0,9 | inversé × 1,0 | inversé × 1,1 |
|---|---:|---:|---:|---:|---:|---:|
| **face à face** (< 90°) | **101,67°** | **100,78°** | **99,45°** | 82,50° | 79,94° | 77,79° |
| résidu (cm) | 0 | 0 | 0 | 1·10⁻⁶ | 0 | 1·10⁻⁶ |
| écart des bouts (cm) | 0,05 | 0,05 | 0,05 | 0,05 | 0,05 | 0,05 |
| CMC flexion / abduction | +1,3 / +9,7 | +4,4 / +8,1 | +6,3 / +7,5 | −9,0 / **+21,0** | −10,5 / **+21,0** | −11,7 / **+21,0** |
| marge flexion / extension | 25,2 / 27,8 | 22,1 / 30,9 | 20,2 / 32,8 | 35,5 / 17,5 | 37,0 / 16,0 | 38,2 / 14,8 |
| marge abduction / adduction | 11,3 / 30,7 | 12,9 / 29,1 | 13,5 / 28,5 | **0,0** / 42,0 | **0,0** / 42,0 | **0,0** / 42,0 |
| ψ atteinte (borne 24°) | +5,5° | +6,2° | +6,9° | +15,0° | +15,8° | +16,4° |
| flexion du pouce / index t | 48,4 / 60,3 | 44,0 / 59,0 | 40,8 / 58,4 | 48,8 / 60,5 | 48,5 / 61,8 | 48,3 / 63,0 |
| hors butées / interpénétrations | aucun / aucune | aucun / aucune | aucun / aucune | aucun / aucune | aucun / aucune | aucun / aucune |
| `ok` | faux | faux | faux | vrai | vrai | vrai |

- **Crisco échoue au critère 1 avec le bon neutre**, et ce n'est pas le solveur : 225 départs répartis sur tout le domaine
  (t, FE, AA, flexion du pouce) donnent 225 pinces exactes qui finissent **toutes** à 100,78° (× 1,0), au milieu du
  domaine (aucune butée active). Le minimum est intérieur : avec ce signe, aucune direction de la CMC ne tourne la pulpe
  vers l'index.
- **Le signe inversé tient le critère 1, mais l'abduction de CMC est sur sa butée (+21°) aux trois longueurs** : la marge
  est 0°. Le symptôme a changé d'axe : la flexion-extension n'est plus en butée (15–17° de marge en extension, contre 0
  avant le recentrage), c'est l'abduction palmaire qui l'est.
- **Lecture, domaine réduit de 5° sur chaque butée** (existe-t-il une pince en face qui garde la marge ?) : signe inversé
  **91,01°** (× 0,9, échec), 88,17° (× 1,0), 85,76° (× 1,1), abduction à +16° (marge 5,0°) ; Crisco inchangé (101,67 /
  100,78 / 99,45°). **Il n'existe donc pas, à × 0,9, de pince en face qui garde 5° de marge**, quel que soit le signe.

**Le test rouge du pouce sans flexion (MCP et IP bloquées à 2°), non modifié** : `ok` faux pour les deux signes. Il est
maintenant rouge **par la position aussi** : la pince n'est plus atteinte (résidu **2,39 cm** Crisco, **2,52 cm**
inversé, contre 1·10⁻⁶ avec l'ancien neutre) — avec le métacarpien recentré, un pouce droit ne rejoint plus le bout de
l'index dans les butées. La moitié « résidu ≥ 0,001 cm » du contrat d'origine, que la pronation ne pouvait pas tenir
(§ 11.2), est tenue par le neutre.

**Le recalage B5** (référence § 9.6 : 1,73 cm ; § 11.4 : 1,90 cm). État avant reproduit (14 910 / 16 950, max 4,51 cm),
rigide inchangé (6,52°).

| | § 11.4 (ancien neutre) | **neutre mesuré, inversé** | neutre mesuré, Crisco |
|---|---:|---:|---:|
| **résidu du pouce** (p95 max, mc / p1 / p2) | 1,903 (0,04 / 0,31 / 1,90) | **1,942** (0,04 / 0,29 / 1,94) | 1,942 (0,04 / 0,28 / 1,94) |
| **résidu des quatre doigts longs** | 0,269 (index p1) | **0,269 (index p1)** | 0,269 (index p1) |
| points hors du corps (sur 16 950) | 2 309 | **2 305** | 2 307 |
| dont doigts longs / pouce | 1 351 / 958 | 1 351 / 954 | 1 351 / 956 |
| phalanges ≥ 0,22 cm | 4 | 4 (pouce p1 0,29, pouce p2 1,94, index p1 0,27, index p2 0,23) | 4 |
| CMC retenue (depuis le neutre) / ψ | (−23,5 ; −8,5) ancien / +7,5° | (−0,5 ; −2,25) / −0,9° | (−0,5 ; −2,25) / −1,4° |
| bout du pouce (cm hors du corps) | +2,11 | +2,14 | +2,14 |

- Les doigts longs gardent tout ce qu'ils avaient gagné (les écartements et flexions retenus sont identiques).
- **Le pouce ne revient pas à 1,73 cm** : 1,94 cm. Ce n'est plus la CMC (pouce mc 0,04 cm, CMC au neutre mesuré) : c'est
  le pouce p2, avec la MCP du pouce à sa butée d'extension (−0,5°) et l'IP à sa butée de flexion (80,5°), le meilleur
  élargi au **bord** du domaine élargi (135°) pour les deux — la signature du § 9.3 (le critère de profondeur moyenne
  enroule la phalange dans la paume). Tous les points des tiers milieu et distal du pouce p2 sont dehors (157 / 157,
  149 / 149).

**Les critères de Pepper.**

| critère | signe inversé (retenu) | signe de Crisco |
|---|---|---|
| 1. face à face < 90° | **tenu** (82,50 / 79,94 / 77,79°) | **échec** (101,67 / 100,78 / 99,45°) |
| 2. résidu et écart des bouts inchangés | **tenu** (0 à 1·10⁻⁶ cm ; 0,05 cm) | **tenu** (0 ; 0,05 cm) |
| 3. CMC avec ≥ 5° de marge sur chaque butée | **échec** : abduction à 0,0° de sa butée (+21°) aux trois longueurs ; à marge 5°, × 0,9 = 91,01° | tenu (marge min 11,3°) — mais pince par le côté |
| 4. test rouge du pouce sans flexion rouge | **tenu** (`ok` faux, résidu 2,52 cm) | tenu (`ok` faux, résidu 2,39 cm) |
| 5. B5 pouce ≤ 1,73 cm, doigts longs gardés | **échec pour le pouce** (1,942 cm) ; doigts longs **tenus** (0,269 cm, 2 305 points, mêmes phalanges) | échec pour le pouce (1,942 cm) ; doigts longs tenus |

**Le signe gardé dans le code.** Par la règle du § 10.8 : Crisco échoue au critère 1 avec le neutre mesuré (chiffres
ci-dessus, `test_signe_de_crisco_par_le_cote`), le signe inversé le tient → **k_f = −0,5 reste, documenté comme choix de
modèle** (dette : signe opposé à Crisco et al. 2015, que le recentrage du neutre n'a pas levé).

**La borne de pronation.** ψ à la pince : 15,0 à 16,4° (signe gardé), au-dessus de l'arc de Cooney partagé (±8,5°) :
le recentrage **ne permet pas** une borne sourcée plus petite. La borne reste **24°, provisoire, non sourcée** ; écart à
Cooney 1981 (17° d'arc, contre 47,5° pour la loi) : **dette**.

**Ce qui change ailleurs — et ce qui n'est volontairement pas commité.** `mesures_b5.json` est périmé depuis `0c86d4c`
(il porte encore l'axe d'opposition ; contrôle de build B5 7). Il a été régénéré pour lecture (`fr3d/blender/scene_mains.py`,
aucune erreur de scène) : pouce au neutre mesuré, jeu main–cuisse au repos 7,93 → **4,91 cm** (paire pouce IP / cuisse),
jeu main–corps 19,05 → 15,14 cm. **Mais il n'est pas commité** : régénéré, il fait apparaître la dérive vis-à-vis de la
ligne de base FR3DV2-24 (`5c91e7a`) — **116 chiffres non déclarés** (`test_rien_ne_bouge_sans_declaration`,
`test_rouge_chiffre_non_declare`) et `degagements.json` plus à jour (`test_table_a_jour`) ; avec le fichier suivi, ces
trois tests passent (vérifié à `13bca90` et ici). Pepper avait compté 126 écarts avec l'ancien neutre ; ils sont 116 avec
le neutre mesuré : ils bougent avec le neutre, comme prévu. Selon le § 10.8, rien n'est déclaré et `degagements.json`
n'est **pas** touché : `mesures_b5.json`, la table et la déclaration des écarts iront ensemble dans le commit à part, une
fois la CMC stabilisée et validée par Pepper.

**Build** (`python build.py --sans-blender`, 1 174 s) : 582 tests OK (1 ignoré) ; B5 1 à B5 6 OK (B5 5 : la pince du
tableau ci-dessus ; B5 6 : aucune interpénétration au repos ni aux quatre coins des butées de la CMC autour du neutre
mesuré) ; **une erreur, B5 7** (`mesures_b5.json` périmé), **déjà présente à `13bca90`** et laissée telle quelle pour la
raison ci-dessus. Avec `mesures_b5.json` régénéré, B5 7 passerait mais les trois tests de la ligne de base FR3DV2-24
échoueraient (premier build de cette passe : 581 tests, 3 échecs).

**Ce que je lis, pour Pepper (pas tranché ici).** Le recentrage règle ce qu'il devait régler — le neutre est mesuré et
confirmé deux fois, la flexion-extension n'est plus en butée, la pose de construction est plus proche du domaine — mais
pas le signe : la pince en face, dans ce modèle, demande toujours la pronation avec l'extension et l'abduction
palmaire au maximum. Ce qui reste comme variables, et que la mesure du maillage ne donne pas : **l'orientation axiale du
métacarpien au neutre** (la direction de la pulpe ; elle vient aujourd'hui implicitement du plan de flexion de
construction à 45° et du chemin construction → neutre à deux axes), l'**orthogonalité des deux axes** (Hollister les
donne non orthogonaux et non concourants), et le **partage de l'arc d'abduction** (le critère 3 tient à × 1,0 et × 1,1
avec 5° de marge, pas à × 0,9 : il y manque 1,0° de face à face). Le résidu du pouce dans B5
(1,94 cm) est lui une affaire de MCP / IP et du critère de profondeur (§ 9.3), pas de la CMC.

### 11.6 Axes obliques et décalés (Hollister) — les chiffres (écrits après le commit de la méthode, `8c90330`)

Calculs : `python -m fr3d.checks.orientation_axiale_cmc` (l'orientation axiale, sur `pulpe_pouce_silhouette.json` écrit par
`fr3d/blender/pulpe_pouce.py`, Blender 4.5.9) ; `python -m fr3d.checks.mesure_pince_hollister --partie <signe> <base|i>`
(24 morceaux en parallèle), puis `--assembler` → artefact `fr3d/articulations/mesures_pince_hollister.json` ; recalage
`fr3d/blender/recalage_main.py` (Blender 4.5.9) → `recalage_main_b5_hollister.json` (signe inversé, celui du code) et
`recalage_main_b5_hollister_crisco.json` (`--pronation-par-flexion 0.5`). Les artefacts des § 9 à § 11.5 sont gardés.

**Les deux axes retenus (lus dans l'artefact, × 1,0 ; × 0,9 / × 1,1 à l'échelle).** Torsion de FE à AA **−100°** (les
droites à **80°**) ; normale commune **1,030 cm** (0,927 / 1,132) — c'est aussi la distance mesurée entre les deux
droites ; axe AA à **0,541 cm** de la base du métacarpien (0,487 / 0,595) ; axe AA à 86,0° du métacarpien (Hollister,
lu chez Santos : projections 83,6° et 78,3°) ; axe FE (−w) à 66,2° du métacarpien. Source : Santos & Valero-Cuevas 2006
(Hollister 1992 non lu), § 10.9. Pose de construction relue avec ces axes (`cmc_de_construction_lue`) : **(−26,48° ;
−24,19°)** du neutre — la flexion à 0,02° de la butée d'extension, l'abduction **hors** du domaine (−24,19 < −21) : la
pose de construction reste non admissible (elle l'était déjà au § 10.8 : (−22,4 ; −23,8)).

**L'orientation axiale.** Estimation **+19,06°** (lecture ±2,5° ; quatre fenêtres 63,9 / 62,9 / 62,8 / 66,5° d'azimut de
la pulpe, modèle 45,0°), retenue 19,1°. La pulpe du maillage, dans (u, v, w) : (0,40 ; 0,82 ; 0,40) — vers les doigts et
la paume, signe lisible sur les quatre fenêtres ; aplatissement de la section 0,78 à 0,86.

**Les deux signes, côte à côte** (`resoudre_pince` ; marges en degrés jusqu'à chaque butée, ±26,5° FE, ±21° AA ; ψ =
pronation couplée, hors orientation axiale).

| | Crisco × 0,9 | Crisco × 1,0 | Crisco × 1,1 | inversé × 0,9 | inversé × 1,0 | inversé × 1,1 |
|---|---:|---:|---:|---:|---:|---:|
| **face à face** (< 90°) | **90,03°** | 88,05° | 86,15° | **85,75°** | **83,39°** | **81,23°** |
| résidu (cm) | 8,9·10⁻⁴ | 9,9·10⁻⁴ | 8,7·10⁻⁴ | 1·10⁻⁶ | 1·10⁻⁶ | 1·10⁻⁶ |
| écart des bouts (cm) | 0,0491 | 0,0490 | 0,0491 | 0,0500 | 0,0500 | 0,0500 |
| CMC flexion / abduction | +18,55 / **+21,0** | +18,34 / **+21,0** | +18,04 / **+21,0** | +7,91 / **+21,0** | +7,24 / **+21,0** | +6,64 / **+21,0** |
| marge flexion / extension | 7,9 / 45,1 | 8,2 / 44,8 | 8,5 / 44,5 | 18,6 / 34,4 | 19,3 / 33,7 | 19,9 / 33,1 |
| marge abduction / adduction | **0,0** / 42,0 | **0,0** / 42,0 | **0,0** / 42,0 | **0,0** / 42,0 | **0,0** / 42,0 | **0,0** / 42,0 |
| ψ atteinte (borne 24°) | +19,8° | +19,7° | +19,5° | +6,5° | +6,9° | +7,2° |
| MCP / IP du pouce ; index t | 26,4 / 35,2 ; 48,0 | 25,5 / 34,0 ; 49,3 | 24,9 / 33,2 ; 50,4 | 36,3 / 48,5 ; 53,2 | 35,7 / 47,6 ; 54,5 | 35,3 / 47,0 ; 55,5 |
| hors butées / interpénétrations | aucun / aucune | aucun / aucune | aucun / aucune | aucun / aucune | aucun / aucune | aucun / aucune |
| `ok` | faux | vrai | vrai | vrai | vrai | vrai |

- **Crisco échoue au critère 1 à × 0,9, de 0,03°** (90,03°). Ce n'est pas le solveur : reprojetée (Gauss-Newton seul,
  pour lecture), la même pince est exacte (9·10⁻⁷ cm) à **90,05°** (88,07 / 86,17° à × 1,0 / × 1,1). Il échoue aussi au
  critère 2 tel que rendu par `resoudre_pince` (résidu ≈ 9·10⁻⁴ cm, bouts à 0,049 cm : la descente le long des pinces
  s'arrête sous la tolérance de 10⁻³ cm du solveur, pas à 10⁻⁶) — un défaut de précision de `_affiner_face`, pas de la
  géométrie (reprojeté : exact). Non corrigé ici.
- **Le signe inversé tient les critères 1 et 2** (85,75 / 83,39 / 81,23° ; 10⁻⁶ cm ; 0,0500 cm).
- **L'abduction de CMC est sur sa butée (+21°) pour les deux signes, aux trois longueurs : le critère 3 échoue toujours
  (marge 0,0°).** Les axes obliques ne l'ont pas levé.
- **Lecture, domaine réduit de 5° sur chaque butée** : inversé 94,16 / 91,95 / **89,89°** ; Crisco 96,39 / 94,57 /
  92,33°. Avec 5° de marge sur chaque butée, seule la pince inversée à × 1,1 reste en face (au § 11.5 : inversé 91,01 /
  88,17 / 85,76°).

**Le test rouge du pouce sans flexion (MCP et IP bloquées à 2°), non modifié** : `ok` faux pour les deux signes, rouge
par la position (résidu **2,544 cm** inversé, 2,553 cm Crisco ; face à face de la meilleure 105,4° / 108,7°).

**Sensibilités du face à face** (une valeur changée à la fois ; × 0,9 / × 1,0 / × 1,1 ; ✗ = critère 1 non tenu). Dans
toutes les variantes sauf « orientation axiale 0 » pour Crisco, l'abduction de CMC est sur sa butée (+21°).

| variante | Crisco | inversé |
|---|---|---|
| **retenue** (−100°, 1,03 cm, 0,54 cm, 19,1°) | 90,03 ✗ / 88,05 / 86,15 | 85,75 / 83,39 / 81,23 |
| torsion −90° (orthogonaux, mêmes décalages) | 88,62 / 86,48 / 84,42 | 85,65 / 83,33 / 81,19 |
| torsion −110° | 93,04 ✗ / 91,31 ✗ / 89,63 | 86,97 / 84,59 / 82,42 |
| torsion −80° (signe opposé de la conversion) | 88,82 / 86,63 / 84,52 | 86,72 / 84,45 / 82,35 |
| normale commune −0,2 cm | 89,97 / 87,97 / 86,06 | 85,70 / 83,33 / 81,17 |
| normale commune +0,2 cm | 90,08 ✗ / 88,13 / 86,24 | 85,79 / 83,44 / 81,29 |
| axe AA −0,2 cm (vers la base) | 88,48 / 86,43 / 84,46 | 84,64 / 82,28 / 80,12 |
| axe AA +0,2 cm (vers le distal) | 91,56 ✗ / 89,65 / 87,81 | 86,86 / 84,50 / 82,34 |
| **orientation axiale −10°** (9,1°) | 84,87 / 82,08 / 79,69 | 84,61 / 82,00 / 79,71 |
| **orientation axiale +10°** (29,1°) | 92,76 ✗ / 90,66 ✗ / 88,76 (ψ sur sa borne, FE sur la butée de flexion) | 87,98 / 85,88 / 83,92 |
| orientation axiale 0 (celle du § 10.8) | 97,45 ✗ / 98,25 ✗ / 97,62 ✗ (marge 6,3 / 10,4 / 11,8°) | 86,07 / 83,50 / 81,39 |
| axes du § 10.8 (orthogonaux, concourants) + orientation estimée | 84,23 / 81,84 / 79,56 | 82,50 / 80,17 / 78,05 |

Lecture :
- **Ce qui tient à la source (les axes de Hollister lus chez Santos)** : ±10° sur la torsion, ±0,2 cm sur chaque
  décalage déplacent le face à face de **±1,5° au plus** pour le signe inversé, de **−1,6 à +3,3°** pour Crisco. Ils ne
  changent pas le verdict du signe inversé ; pour Crisco, ils le font basculer de part et d'autre de 90° à × 0,9 (il est
  à 0,03° du seuil).
- **Ce qui tient au modèle : l'orientation axiale.** Sans elle (0), Crisco revient à ~98° ; avec elle (19,1°), 88° à
  × 1,0. C'est elle, pas l'obliquité des axes, qui retourne la pulpe vers l'index : les axes du § 10.8 avec l'orientation
  estimée font passer Crisco aux trois longueurs (84,2 / 81,8 / 79,6°), et les axes de Hollister le dégradent d'environ
  6°. Pour le signe inversé, ils coûtent environ 3° (82,5 → 85,75° à × 0,9).
- ±10° d'orientation axiale (au-delà de la lecture ±2,5°) : inversé 84,6–88,0° à × 0,9, tient toujours ; Crisco
  84,9–92,8°, ne tient que du côté −10°.
- **Trouvé par le build (`test_rouge_pince_par_le_cote_sans_pronation`)** : **sans la loi de couplage** (k_f = k_a = 0),
  avec les axes de Hollister et l'orientation axiale estimée, la pince est **en face : 84,60 / 81,98 / 79,68°**
  (exacte, abduction sur sa butée) — mieux que les deux signes de la loi. Sans loi **et** sans orientation axiale :
  109,39 / 107,75 / 106,02° (par le côté). La rotation axiale dont la pince a besoin est donc portée par l'orientation
  mesurée sur le maillage, pas par la loi. Le test affirmait « sans pronation couplée, par le côté » (§ 10.7) : ce n'est
  plus vrai ; il affirme maintenant « sans aucune rotation axiale, par le côté » (107,75°), et le chiffre sans loi est
  écrit ici. La loi n'est **pas** changée (consigne de la passe) ; c'est une question pour Pepper (point 5 ci-dessous).

**Le recalage B5** (référence § 9.6 : 1,73 cm ; § 11.5 : 1,942 cm). État avant reproduit (**14 910 / 16 950, max
4,51 cm**), rigide inchangé (6,52°).

| | § 11.5 (orthogonaux, inversé) | **Hollister, inversé (retenu)** | Hollister, Crisco |
|---|---:|---:|---:|
| **métacarpien du pouce** (p95) | 0,04 | **0,024** | 0,019 |
| **résidu des quatre doigts longs** | 0,269 (index p1) | **0,269 (index p1)** | 0,269 (index p1) |
| points hors du corps (sur 16 950) | 2 305 | **2 286** | 2 288 |
| dont doigts longs / pouce | 1 351 / 954 | 1 351 / 935 | 1 351 / 937 |
| phalanges ≥ 0,22 cm | 4 | 4 (pouce p1 0,27, pouce p2 2,00, index p1 0,27, index p2 0,23) | 4 (pouce p1 0,30, p2 1,91, index p1, p2) |
| pouce entier, p95 max (mc / p1 / p2), **pour information** | 1,942 (0,04 / 0,29 / 1,94) | 1,999 (0,02 / 0,27 / 2,00) | 1,912 (0,02 / 0,30 / 1,91) |
| CMC retenue (depuis le neutre) / ψ | (−0,5 ; −2,25) / −0,9° | (−0,25 ; −2,25) / −1,0° | (−1,0 ; −2,5) / −1,75° |
| MCP / IP du pouce | −0,5 / 80,5 (butées) | −0,5 / 80,5 (butées, meilleur élargi au bord) | idem |

Le recalage place encore la CMC à ~2° du neutre mesuré (troisième lecture concordante du neutre). Le pouce p2 reste fait
par la MCP et l'IP en butée (la signature du § 9.3) : hors de cette passe, en revue avec les autres phalanges.

**Les critères de Pepper.**

| critère | signe inversé (retenu) | signe de Crisco |
|---|---|---|
| 1. face à face < 90° (× 0,9 / 1,0 / 1,1) | **tenu** (85,75 / 83,39 / 81,23°) | **échec à × 0,9** (90,03° ; reprojeté 90,05°) ; tenu à × 1,0 / 1,1 |
| 2. résidu ≤ 3·10⁻⁵ cm, bouts 0,05 ± 0,0005 cm | **tenu** (1·10⁻⁶ ; 0,0500) | **échec tel que rendu** (≈ 9·10⁻⁴ cm ; 0,0490–0,0491 cm) — précision du solveur, exact une fois reprojeté |
| 3. ≥ 5° de marge sur chaque butée de CMC | **échec** : abduction à **0,0°** de sa butée (+21°) aux trois longueurs ; flexion 18,6–19,9°, extension 33–34° | **échec** : abduction 0,0° ; flexion 7,9–8,5° |
| 4. test rouge du pouce sans flexion rouge | **tenu** (`ok` faux, résidu 2,544 cm) | **tenu** (`ok` faux, 2,553 cm) |
| 5. métacarpien ≤ 0,10 cm, doigts longs ≤ 0,27 cm | **tenu** (0,024 cm ; 0,269 cm, 1 351 points, mêmes phalanges) | **tenu** (0,019 ; 0,269 cm) |

**Le signe gardé dans le code.** Par la règle du § 10.8 / § 10.9 : Crisco ne tient pas le critère 1 aux trois longueurs
(90,03° à × 0,9) → **k_f = −0,5 reste, documenté comme choix de modèle**, avec les deux colonnes. Le test
`test_signe_de_crisco_par_le_cote` fixe ce chiffre (à × 0,9 désormais). **À lire : l'échec de Crisco tient à 0,03°, et
les sensibilités le font basculer.** La règle est appliquée telle qu'écrite ; le basculement est une décision pour Pepper.

**La borne de pronation.** ψ à la pince : 6,5–7,2° (signe gardé), sous la moitié de l'arc de Cooney (±8,5°) ; Crisco
19,5–19,8°. La borne reste **24°, provisoire, non sourcée** ; écart à Cooney 1981 (17° d'arc, contre 47,5° pour la loi) :
**dette**. Avec l'orientation axiale, la rotation axiale du métacarpien à la pince, comptée depuis l'orientation du
§ 10.8, est 19,1 + ψ ≈ 26° (inversé), 39° (Crisco) : la borne porte sur ψ, mais c'est cette grandeur qu'il faudrait
comparer à Cooney pour une borne sourcée.

**Ce qui n'a pas bougé.** `degagements.json` et `mesures_b5.json` non touchés, ligne de base `5c91e7a` conservée ; B5 7
reste en erreur comme depuis `13bca90` (`mesures_b5.json` périmé, laissé tel quel, § 11.5).

**Build** (`python build.py --sans-blender`, 1 142 s) : **587 tests OK** (2 ignorés) ; B5 1 à B5 6 et B5 8 à B5 11 OK
(B5 5 : la pince du tableau ci-dessus ; B5 6 : aucune interpénétration aux quatre coins des butées de la CMC avec les axes
décalés) ; **une erreur, B5 7** (`mesures_b5.json` périmé), déjà présente depuis `13bca90`, laissée telle quelle. Un
premier build de cette passe avait 1 échec de plus : `test_rouge_pince_par_le_cote_sans_pronation` dans son ancienne
forme (voir la lecture des sensibilités ci-dessus).

**Ce qui attend une décision de Pepper.**
1. **Le critère 3 n'est pas levé par les axes obliques** : l'abduction palmaire de CMC est sur sa butée dans toutes les
   variantes (sauf Crisco sans orientation axiale, qui pince par le côté). ±10° de torsion n'y changent rien. Ce qui
   reste : le **partage de l'arc d'abduction** autour du neutre (symétrique, § 10.8, hypothèse minimale), ou la cible de
   la pince (une pince pulpe à pulpe hors des arcs moyens de Cooney).
2. **Crisco à 0,03° du seuil** : garder l'inversé (règle appliquée) ou trancher autrement, sachant que c'est
   l'orientation axiale (estimée sur le maillage, pas sourcée) qui décide.
3. **La précision de `_affiner_face`** (résidu ≈ 9·10⁻⁴ cm rendu pour Crisco) : une reprojection finale serrée rendrait
   le critère 2 lisible pour tous les signes ; non faite (changement du solveur, hors périmètre).
4. **Hollister non lu** : si le texte devient accessible, vérifier la torsion (≈ 80°) et la normale commune (Santos les
   reconstruit avec ses propres dimensions d'os), et lire β de l'axe FE (13,6°, non utilisé).
5. **La loi de couplage est-elle encore nécessaire ?** Avec l'orientation axiale estimée, la pince sans loi (84,60 /
   81,98 / 79,68°) est plus en face que celle des deux signes ; la loi n'apporte plus le critère 1, elle le dégrade
   (inversé +1,2°, Crisco +5,4° à × 0,9). Garder la loi (et quel signe), la réduire, ou la retirer : décision de modèle.

### 11.7 La loi sous condition, les oppositions, le partage de l'arc — les chiffres (écrits après le commit de la méthode, `81cb838`)

Calculs : `python -m fr3d.checks.mesure_oppositions --processus 15` (103 calculs en parallèle, 182 s) → artefact
`fr3d/articulations/mesures_oppositions.json` ; recalage `fr3d/blender/recalage_main.py` (Blender 4.5.9, 117 s) →
`recalage_main_b5_partage.json`. Les artefacts des § 9 à § 11.6 sont gardés. Partout : orientation axiale 19,1°, axes
de Hollister (§ 10.9), arc d'abduction **24 / 21°** (ci-dessous) sauf mention.

**1. Les oppositions, sans loi — et la loi : elle n'est PAS supprimée.** Le pouce **n'atteint ni l'annulaire ni
l'auriculaire** dans les butées de la CMC : la flexion de CMC est sur sa butée (+26,5°), le résidu reste en
centimètres. Ce n'est pas une question d'orientation de la pulpe, c'est la **portée**.

| opposition (rapportée à part) | × 0,9 | × 1,0 | × 1,1 |
|---|---|---|---|
| pouce → annulaire, **sans loi** : résidu ; face à face | **1,35 cm** ; 108,6° | **0,95 cm** ; 115,8° | **0,60 cm** ; 111,5° |
| pouce → auriculaire, **sans loi** : résidu ; face à face | **2,95 cm** ; 110,8° | **2,55 cm** ; 111,7° | **2,17 cm** ; 113,4° |
| pouce → annulaire, signe inversé (le code) | 1,30 cm ; 113,9° | 0,91 cm ; 114,7° | 0,57 cm ; 115,8° |
| pouce → auriculaire, signe inversé | 3,02 cm ; 116,6° | 2,65 cm ; 119,7° | 2,25 cm ; 119,8° |
| pouce → annulaire, signe de Crisco | 2,09 cm ; 83,8° | 1,95 cm ; 83,5° | 1,84 cm ; 84,8° |
| pouce → auriculaire, signe de Crisco | 3,05 cm ; 79,0° | 2,74 cm ; 80,1° | 2,44 cm ; 81,8° |

(Face à face d'une opposition non atteinte : celui de la pose la plus proche, pour lecture ; CMC flexion +26,5° partout
sauf inversé × 1,0 auriculaire, 26,2°.) Les deux oppositions **échouent sans loi** → par la décision de Pepper, **la loi
revient**. Elles **échouent aussi avec chacun des deux signes** → par la règle du § 10.10, **le signe n'est pas fixé par
cette passe** : le code garde la loi de `c9bd35b` (ψ = 0,5 (α − φ), signe inversé), inchangée.

**Lecture pour Pepper (rien n'est changé dans B5) — la flexion de CMC portée à 90°.** Les oppositions deviennent
exactes, mais demandent **54 à 84° de flexion de CMC** (deux à trois fois la butée) :

| flexion de CMC élargie à 90° (lecture) | × 0,9 | × 1,0 | × 1,1 |
|---|---|---|---|
| annulaire, sans loi ou inversé : face à face (CMC flexion) | 103,2° (76,0°) | 102,6° (72,0°) | 101,8° (68,8°) |
| auriculaire, sans loi ou inversé | 107,6° (83,5°) | 111,0° (77,5°) | 113,3° (73,0°) |
| annulaire, Crisco | 98,7° (64,6°, ψ 44°) | 98,1° (60,3°, ψ 42°) | 97,4° (56,9°, ψ 40°) |
| auriculaire, Crisco | 91,1° (69,9°, ψ 47°) | **89,4°** (61,1°, ψ 43°) | **88,4°** (54,3°, ψ 39°) |

Sans loi et avec le signe inversé, les oppositions élargies sont identiques : elles se font **pouce droit** (MCP = IP =
0), dont le bout est sur l'axe propre du métacarpien (la pronation ne le bouge pas, § 10.7). Lecture : **le signe de
Crisco est le seul qui tourne la pulpe vers les doigts éloignés** (79–85° à l'atteinte la plus proche, contre 114–120°
pour l'inversé) ; mais même avec 90° de flexion de CMC et ψ jusqu'à 47° (borne 26°), seul l'auriculaire à × 1,0 / × 1,1
passe, l'annulaire reste par le côté (97–99°). Ce qui manque aux oppositions n'est donc pas d'abord la loi : c'est la
**portée** (arc de flexion de Cooney, 26,5°, et une paume plate — B5 n'a ni arche palmaire ni mobilité des 4ᵉ et 5ᵉ
métacarpiens), puis l'orientation.

**2. Le partage de l'arc d'abduction : 24° d'abduction palmaire, 21° d'adduction (45°).** La grille (pince de
`resoudre_pince`, loi du code, adduction et flexion-extension inchangées) :

| butée d'abduction | 16° | 17° | 18° | **19°** | 20° | 21° | 22° | 23° | **24°** | 25° | 26° |
|---|---|---|---|---|---|---|---|---|---|---|---|
| face à face × 0,9 | 94,16 | 92,42 | 90,72 | **89,04** | 87,38 | 85,75 | 84,14 | 82,54 | **80,96** | 79,40 | 77,86 |
| × 1,0 | 91,95 | 90,17 | 88,43 | 86,72 | 85,04 | 83,39 | 81,76 | 80,15 | 78,56 | 76,99 | 75,43 |
| × 1,1 | 89,89 | 88,08 | 86,32 | 84,59 | 82,89 | 81,23 | 79,59 | 77,97 | 76,38 | 74,80 | 73,25 |

A₀ = **19°** (la plus petite butée où la pince est en face aux trois longueurs) → butée d'abduction **A = 24°**,
adduction **45 − 24 = 21°** (≥ 7,5° : tenu). Le partage tient dans 45°. Justification (§ 10.10) : l'arc total prend la
borne haute de la plage de Pepper ; la part d'abduction palmaire est celle qu'exige la pince **avec 5° de marge**, la
seule donnée chiffrée sur ce partage ; l'adduction garde la moitié de l'arc de Cooney (21°), largement au-delà de ce
qu'utilise le recalage (−2,25°). Code : `butees_cmc` = (26,5 ; 26,5 ; **24** ; 21) ; borne de pronation, maximum de la loi
sur les nouvelles butées 25,25° → **26°** (règle du § 10.7, dette inchangée). La lecture à domaine réduit de 5° sur
chaque butée (abduction 19°, adduction 16°, flexion-extension ±21,5°) donne une pince **en face qui garde 5° de marge
partout** : **89,04 / 86,72 / 84,59°**, exacte (10⁻⁶ cm), CMC (+9,3 ; +19,0°) à × 0,9.

**Mais le critère 4, lu sur la pince rendue, n'est pas tenu — et aucun partage ne le tient.** `resoudre_pince` rend la
pince **la plus face à face**, et le face à face baisse tant que l'abduction monte : la pince rendue est **sur la butée
d'abduction (+24°), marge 0,0°**. Lecture (sans loi) : butée d'abduction 30° → pince à 30° (72,97°) ; 40° → à 40°
(63,3°) ; 60° → l'abduction quitte enfin sa butée (48,0 / 45,5 / 43,4°), **mais la CMC passe sur sa butée d'extension**
(−26,5°). Pour 5° de marge sur la pince rendue, il faudrait **au moins 53° d'abduction palmaire** (48 + 5) — soit, avec
7,5° d'adduction, un arc d'au moins **60,5°** — **et** plus de 26,5° d'extension : impossible dans 45°, et pas par le
seul partage. Ce chiffre est donné, rien n'est élargi.

**3. Sensibilité du face à face à l'orientation axiale** (pince, × 0,9 / × 1,0 / × 1,1 ; retenue 19,1°).

| orientation axiale | loi du code (inversé) | sans loi (lecture) |
|---|---|---|
| 9,1° (−10) | 80,10 / 77,56 / 75,33 | 87,74 / 88,93 / 89,46 (à × 1,0 / × 1,1 l'abduction quitte sa butée : 22,3 / 17,7°) |
| 14,1° (−5) | 80,32 / 77,83 / 75,60 | 82,10 / 80,44 / 79,56 |
| 16,6° (−2,5) | 80,60 / 78,15 / 75,94 | 80,87 / 78,70 / 77,07 |
| **19,1°** | **80,96 / 78,56 / 76,38** | 80,26 / 77,83 / 75,81 |
| 21,6° (+2,5) | 81,39 / 79,04 / 76,89 | 80,10 / 77,55 / 75,35 |
| 24,1° (+5) | 81,87 / 79,56 / 77,45 | 80,26 / 77,68 / 75,40 |
| 29,1° (+10) | 82,91 / 80,71 / 78,67 | 81,19 / 78,71 / 76,45 |

Lecture : **le critère 1 tient sur toute la plage ±10°, aux trois longueurs, avec et sans loi** ; il tient donc largement sur l'incertitude de lecture (±2,5° : 80,6–81,4° à × 0,9 avec la loi, 80,1–80,9° sans). Avec la loi du code, ±10° ne déplacent le face à face que de −0,9 à +2,0° (la CMC compense en flexion : +6,0° → −0,1° / +11,8°). Sans loi, le côté −10° est le seul qui s'approche du seuil (87,7–89,5°, à 0,5° de 90° à × 1,1) : la pince sans loi tient sur ±5°, et tient encore à −10° mais sans marge. Le résultat **tient avec la marge d'incertitude** dans les deux cas. Chiffres bruts : `mesures_oppositions.json`, clés `orientation_axiale` et `orientation_axiale_sans_loi` (cette dernière ajoutée par `--seulement orientation_axiale_sans_loi`, 3 min).

**4. Les critères de Pepper** (modèle du code : loi inversée, arc 24 / 21°).

| critère | résultat |
|---|---|
| 1. pince pouce-index face à face < 90° | **tenu** : 80,96 / 78,56 / 76,38° (sans loi, lecture : 80,26 / 77,83 / 75,81°) |
| 2. oppositions annulaire et auriculaire < 90°, à part | **échec** : non atteintes (annulaire 0,57–1,30 cm, auriculaire 2,25–3,02 cm ; sans loi 0,60–1,35 / 2,17–2,95 cm), par le côté (108–120°) |
| 3. résidu ≤ 3·10⁻⁵ cm ; bouts 0,05 ± 0,0005 cm | **tenu** : 1·10⁻⁶ cm ; 0,0500 cm (sans loi, lecture : **échec** tel que rendu, 2,3·10⁻⁴ à 7,9·10⁻⁴ cm, bouts 0,0494–0,0498 — précision de `_affiner_face`, non reprojeté, décision du § 10.10) |
| 4. ≥ 5° de marge, flexion et abduction de CMC | **échec** : abduction **0,0°** (sur la butée de 24°) ; flexion 20,5 / 21,3 / 21,9°, extension 31–33° ; 5° partout seulement à domaine réduit (lecture, 89,04 / 86,72 / 84,59°) |
| 5. test rouge du pouce sans flexion rouge | **tenu** : `ok` faux, résidu 2,545 cm, face à face 105,8° (test inchangé) |
| 6. métacarpien ≤ 0,10 cm, doigts longs ≤ 0,27 cm, sans régression | **tenu** : 0,024 cm ; 0,269 cm (index p1) ; 2 286 points hors du corps (≤ 2 305) ; 4 phalanges ≥ 0,22 cm (pouce p1 0,27, pouce p2 2,00, index p1 0,27, index p2 0,23). Pouce entier, pour information : 1,999 cm (mc 0,02 / p1 0,27 / p2 2,00). Recalage identique au § 11.6 (CMC −0,25 / −2,25°, dans le nouveau domaine) : seuls le domaine d'abduction et ψ max changent dans l'artefact |

**Pour lecture, la pince selon la loi** (arc 24 / 21°) : inversé 80,96 / 78,56 / 76,38° (10⁻⁶ cm) ; **Crisco 83,74 /
81,40 / 79,16°** (tient maintenant le critère 1 aux trois longueurs, mais résidu rendu 5–10·10⁻⁴ cm) ; sans loi 80,26 /
77,83 / 75,81°. `test_signe_de_crisco_par_le_cote` est épinglé sur l'arc du § 11.6 (±21°), où il garde son chiffre
(90,03°).

**Build** (`python build.py --sans-blender`, 1 165 s) : **591 tests OK** (1 ignoré ; 1 échec attendu,
`test_oppositions_pulpe_a_pulpe_aux_trois_longueurs`, le contrat écrit tel quel et marqué `expectedFailure`) ; B5 1 à
B5 6 et B5 8 à B5 11 OK (B5 5 : la pince du tableau ; B5 6 : aucune interpénétration aux quatre coins des nouvelles
butées) ; **13 erreurs** : les 12 lignes de **B5 5 bis** (les deux oppositions, non atteintes et par le côté, aux trois
longueurs — le critère 2, attendu) et **B5 7** (`mesures_b5.json` périmé, présent depuis `13bca90`, laissé tel quel).
`degagements.json` et `mesures_b5.json` non touchés, ligne de base `5c91e7a` conservée.

**Ce qui attend une décision de Pepper.**
1. **Le signe de la loi n'est pas fixé** : les oppositions échouent pour tous les signes, par la portée. L'orientation
   (lecture) désigne Crisco ; le code garde l'inversé de `c9bd35b`. Trancher le signe, ou d'abord rendre les oppositions
   atteignables.
2. **La portée des oppositions** : 54–84° de flexion de CMC demandés contre 26,5° ; ou une arche palmaire / mobilité des
   4ᵉ et 5ᵉ métacarpiens (absente de B5). Hors de cette passe.
3. **Le critère 4 tel qu'écrit n'est tenable par aucun partage** (la pince rendue est la plus face à face, donc sur une
   butée) ; seule la lecture à domaine réduit garde 5° de marge. Lire le critère sur cette pince-là, ou demander au
   solveur la pince de marge maximale parmi les pinces en face : décision de critère, pas prise ici.
4. **`_affiner_face`** : sans reprojection, le critère 3 échoue sans loi et avec Crisco (≈ 10⁻⁴ cm) ; il ne tient que
   pour l'inversé. Si la loi change de signe ou disparaît, la reprojection devient nécessaire.

### 11.8 Signe de Crisco, pince à 5° de marge — les chiffres (écrits après le commit de la méthode, `b87f06d`)

Calculs : `python -m fr3d.checks.mesure_crisco_marge --processus 12` (35 calculs en parallèle, 174,5 s) → artefact
`fr3d/articulations/mesures_crisco_marge.json` ; recalage `fr3d/blender/recalage_main.py` (Blender 4.5.9, signe de
Crisco, arc 24 / 21°) → `recalage_main_b5_crisco.json`. Les artefacts des § 9 à § 11.7 sont gardés. Modèle du code :
k_f = k_a = +0,5, orientation axiale 19,1°, axes de Hollister, butées de CMC ±26,5° / +24 −21°, solveur à 5° de marge.

**1. La pince retenue : PAS de pince — le critère 1 échoue.** Avec le signe de Crisco, dans le domaine réduit de 5°
(flexion [−21,5 ; +21,5]°, abduction [−16 ; +19]°), le pouce n'atteint pas l'index :

| pince retenue (Crisco, marge 5°) | × 0,9 | × 1,0 | × 1,1 |
|---|---|---|---|
| résidu (exacte < 10⁻³ cm) | **0,0373 cm** | **0,0567 cm** | **0,0712 cm** |
| face à face | 93,74° | 91,70° | 89,82° |
| écart entre les bouts (0,05 visé) | 0,0189 cm | 0,0011 cm | −0,0129 cm (sphères qui se recouvrent) |
| CMC flexion / abduction (depuis le neutre) | +21,5 / +19,0° | +21,5 / +19,0° | +21,5 / +19,0° |
| marge : flexion / extension / abduction / adduction | 5,0 / 48,0 / 5,0 / 40,0° | idem | idem |
| ψ (loi) ; t de l'index ; flexion du pouce | 20,25° ; 46,8° ; 23,5° | 20,25° ; 48,0° ; 22,4° | 20,25° ; 49,1° ; 21,6° |

La meilleure pose est **au coin** du domaine réduit (flexion et abduction à 5,0° de leurs butées) et reste à 0,04–0,07 cm
de la pince. Ce n'est pas le solveur : avec **300 départs** (grille 4 × 5 × 5 × 3 sur les quatre inconnues, lecture),
même coin, résidus 0,0373 / 0,0505 / 0,0654 cm. Le signe de Crisco amène la pince en **fléchissant** la CMC (c'est la
flexion qui prone) ; à 21,5° de flexion et 19° d'abduction il manque de portée.

**La solution annoncée (89,04 / 86,72 / 84,59°) est celle du signe inversé.** Le solveur la retrouve exactement dans
le même domaine avec k_f = −0,5 (lecture) : CMC +9,32 / +8,74 / +8,22° de flexion, +19,0° d'abduction, résidu 10⁻⁶ cm,
bouts 0,0500 cm ; marges flexion 17,2 / 17,8 / 18,3°, extension 35,8 / 35,2 / 34,7°, abduction 5,0°, adduction 40,0°.
C'était le chiffre du § 11.7, calculé avec la loi du code d'alors — il n'existe pas avec le signe de Crisco.

**Lecture (rien n'est élargi) : la butée d'abduction qu'il faudrait avec Crisco et 5° de marge.** Grille, butée
d'abduction seule changée, solveur à marge 5° :

| butée d'abduction | 25° | 26° | **27°** | 28° | 29° | 30° |
|---|---|---|---|---|---|---|
| × 0,9 | 92,28 | 90,05 | **87,89** | 85,79 | 83,76 | 81,79 |
| × 1,0 | 90,47 | 88,07 | **85,77** | 83,55 | 81,41 | 79,35 |
| × 1,1 | 88,71 | 86,17 | **83,74** | 81,41 | 79,18 | 77,04 |

(toutes exactes, 10⁻⁶ à 1,1·10⁻⁵ cm ; abduction de la pince à 5,0° de sa butée partout.) Il faut **27°** d'abduction
palmaire. C'est exactement ce que donne **la règle du partage du § 10.10 réappliquée avec la loi de Crisco** :
A₀ = 22° (la plus petite butée où la pince sans marge est en face aux trois longueurs ; 21° donne 90,03° à × 0,9,
§ 11.6), A = A₀ + 5 = **27°**, adduction 45 − 27 = **18°** (≥ 7,5° : tenu), arc **inchangé à 45°**. Le partage 24 / 21°
avait été calculé avec le signe inversé. Pincée à 27 / 18° : 87,89 / 85,77 / 83,74°, CMC +16,9 / +16,4 / +15,9° ;
+22,0° (marges flexion 9,6 / 10,1 / 10,6°, abduction 5,0°). **Non appliqué** : Pepper a fixé 24 / 21° ; décision à elle.

**2. Le verrou du signe : tenu.** Trajectoire neutre → pince retenue (sur la pose rendue, même non exacte), 10 pas :

| × 1,0, s | 0 | 0,2 | 0,4 | 0,6 | 0,8 | 1 |
|---|---|---|---|---|---|---|
| ψ (loi) | 0 | 4,05 | 8,10 | 12,15 | 16,20 | 20,25° |
| face à face, loi | 85,25 | 88,31 | 90,67 | 92,12 | 92,50 | 91,70° |
| face à face, sans pronation | 85,25 | 89,04 | 93,55 | 98,43 | 103,28 | 107,64° |
| face à face, signe contraire (−k_f) | 85,25 | 89,08 | 93,72 | 98,82 | 103,94 | 108,63° |
| gain de la pronation | 0 | 0,73 | 2,88 | 6,31 | 10,78 | 15,94° |

`controle_trajectoire_opposition` : **aucun manquement** aux trois longueurs (gain final 16,4 / 15,9 / 15,6°). Le face à
face brut n'est pas monotone (85,3 → 92,5 → 91,7°, § 10.11). **Rouge** : avec k_f = −0,5, sur sa propre trajectoire (la
pince à 89,04 / 86,72 / 84,59°), **10 manquements sur 10 pas** à chaque longueur, tous du point 3 — le signe de Crisco
y tourne mieux la pulpe (× 1,0 à la pince : 86,72° avec l'inversé, 78,09° avec −k_f). `test_rouge_signe_contraire_a_la_litterature`
et `test_rouge_trajectoire_sans_pronation` : verts.

**3. Position et écart des bouts : échec sur la pince retenue** (elle n'est pas exacte : 0,037–0,071 cm, bouts
0,0189 / 0,0011 / −0,0129 cm). La précision du solveur, elle, est réglée : sans marge, la pince Crisco est rendue à
**10⁻⁶ cm, bouts 0,0500 cm** (83,76 / 81,41 / 79,18°, lecture ; 5–10·10⁻⁴ cm au § 11.7) — la reprojection finale fait
son travail ; c'est la portée qui manque, pas la précision.

**4. Tests rouges, tels quels : tenus.** `test_rouge_pouce_sans_flexion` : `ok` faux (résidu 3,265 cm, 102,4°).
`test_rouge_pince_par_le_cote_sans_pronation` : exacte (0 cm), **107,75°** par le côté, `ok` faux (CMC +2,5 / +5,5°,
loin des butées réduites).

**5. Recalage B5 (signe de Crisco, arc 24 / 21°) : tenu.** Métacarpien du pouce p95 **0,019 cm** (≤ 0,10) ; doigts
longs **0,269 cm** (index p1, ≤ 0,27 — inchangé : les doigts longs ne dépendent pas de la loi) ; **2 288 points** hors du
corps (≤ 2 305 ; 2 286 au § 11.7, +2) ; **4 phalanges** au-dessus de 0,22 cm (pouce p1 0,297, pouce p2 1,912, index p1
0,269, index p2 0,229). Pouce entier, pour information : p95 0,940 cm (0,024 / 0,271 / 1,999 → 0,019 / 0,297 / 1,912 cm
pour mc / p1 / p2) ; résidu de la main 1,912 cm (pouce p2). CMC recalée −1,0 / −2,5° (−0,25 / −2,25° avant), dans le
domaine.

**6. Oppositions : échec attendu, rattachées à FR3DV2-27 — tenu.** Non atteintes, CMC au coin du domaine réduit
(+21,5 / +19,0°) : annulaire **2,54 / 2,47 / 2,40 cm** (84,3 / 85,7 / 84,9°), auriculaire **3,42 / 3,13 / 2,93 cm**
(81,1 / 82,9 / 84,6°). Plus loin qu'au § 11.7 (0,57–3,05 cm) : le domaine de recherche a perdu 5° de flexion. Les deux
`expectedFailure` échouent comme attendu ; B5 5 bis : 6 lignes « échec attendu (FR3DV2-27) », aucune erreur.

**Les critères de Pepper** (modèle du code : Crisco, 24 / 21°, solveur à marge 5°).

| critère | résultat |
|---|---|
| 1. pince < 90° avec 5° de marge sur les butées de CMC | **échec** : pas de pince (0,037 / 0,057 / 0,071 cm ; 93,74 / 91,70 / 89,82°), posture au coin du domaine réduit, marges 5,0° (flexion, abduction) — 27° d'abduction palmaire nécessaires (lecture) |
| 2. signe de Crisco et son test de trajectoire | **tenu** : k_f = +0,5 ; verrou vert aux trois longueurs, rouge avec l'inversé (10 / 10 pas) |
| 3. résidu ≤ 3·10⁻⁵ cm ; bouts 0,05 ± 0,0005 cm | **échec** sur la pince retenue (non exacte) ; précision du solveur réglée (10⁻⁶ cm, 0,0500 cm sans marge, lecture) |
| 4. test rouge sans flexion rouge ; « sans rotation axiale, par le côté » intact | **tenu** : `ok` faux (3,265 cm) ; 107,75°, exacte, tests non modifiés |
| 5. métacarpien ≤ 0,10, doigts longs ≤ 0,27, sans régression | **tenu** : 0,019 ; 0,269 cm ; 2 288 points ; 4 phalanges |
| 6. oppositions en échec attendu, FR3DV2-27 | **tenu** : 2,40–2,54 / 2,93–3,42 cm, `expectedFailure` |

**Build** (`python build.py --sans-blender`, 1 442,5 s) : **597 tests**, **2 échecs** — `test_pince_survit_aux_longueurs`
et `test_pince_dans_les_butees` (le critère 1 : pas de pince ; tests non modifiés) —, 2 échecs attendus (les deux
oppositions, FR3DV2-27), 0 succès inattendu, 1 ignoré ; tout `TestSigneDeCrisco` vert. **11 erreurs** : les 2 tests ;
**B5 5** (8 lignes : pas de pince aux trois longueurs, par le côté à × 0,9 / × 1,0 ; à × 1,1 la pose la plus proche
fait se recouvrir les bouts — `index_bout / pouce_bout` et `index_bout / pouce_p2` en interpénétration, écart −0,0129 cm) ;
**B5 7** (`mesures_b5.json` périmé depuis `13bca90`, laissé tel quel). B5 5 bis : **OK** (6 lignes « échec attendu »),
B5 6 : OK (aucune interpénétration aux quatre coins des butées anatomiques). `degagements.json` et `mesures_b5.json`
non touchés, ligne de base `5c91e7a` conservée.

**Ce qui attend une décision de Pepper.** Les trois décisions du § 10.11 ne tiennent pas ensemble : le signe de
Crisco, la marge de 5° et le partage 24 / 21° ne laissent **aucune pince**. Options fermées, aucune n'est appliquée :
1. **Partage 27 / 18°** (arc 45° inchangé, règle du § 10.10 réappliquée avec la loi de Crisco) : pince 87,89 / 85,77 /
   83,74°, exacte, 5° de marge partout — le critère 1 tient, et avec lui le critère 3 ;
2. garder 24 / 21° et lire la marge autrement (ex. 0° sur l'abduction) : la pince Crisco à 83,76 / 81,41 / 79,18° repose
   sur sa butée d'abduction (§ 11.7, critère 4) ;
3. revenir au signe inversé : contraire à la décision 1 de Pepper, et le verrou de trajectoire le refuse.

*Pepper a retenu l'option 1 : § 10.12, chiffres au § 11.9.*

### 11.9 Partage 27 / 18° avec le signe de Crisco — les chiffres (écrits après le commit de la méthode, `cccbcaf`)

Calculs : `python -m fr3d.checks.mesure_arc_27_18 --processus 12` (68,1 s) → `fr3d/articulations/mesures_arc_27_18.json` ;
recalage `fr3d/blender/recalage_main.py` (Blender 4.5.9, 71,1 s) → `recalage_main_b5_arc_27_18.json`. Les artefacts des
§ 9 à § 11.8 sont gardés. Modèle du code : k_f = k_a = +0,5, orientation axiale 19,1°, axes de Hollister, butées de CMC
±26,5° / **+27 −18°**, borne de pronation **27°**, solveur à 5° de marge (domaine réduit : flexion [−21,5 ; +21,5]°,
abduction [−13 ; +22]°).

**1. La pince retenue : exacte, en face, 5° de marge partout — tenu.**

| pince retenue (Crisco, 27 / 18°, marge 5°) | × 0,9 | × 1,0 | × 1,1 |
|---|---|---|---|
| résidu (exacte < 10⁻³ cm) | 1·10⁻⁶ cm | 1·10⁻⁶ cm | 1·10⁻⁶ cm |
| face à face (< 90°) | **87,89°** | **85,77°** | **83,74°** |
| écart entre les bouts (0,05 visé) | 0,0500 cm | 0,0500 cm | 0,0500 cm |
| CMC flexion / abduction (depuis le neutre) | +16,89 / +22,00° | +16,41 / +22,00° | +15,87 / +22,00° |
| marge : flexion / extension / abduction / adduction | 9,61 / 43,39 / **5,00** / 40,00° | 10,09 / 42,91 / **5,00** / 40,00° | 10,63 / 42,37 / **5,00** / 40,00° |
| ψ (loi) ; t de l'index ; flexion du pouce | 19,45° ; 48,76° ; 27,90° | 19,21° ; 50,10° ; 27,25° | 18,94° ; 51,26° ; 26,87° |
| `controle_opposition` (butées, interpénétration) | aucun manquement | aucun manquement | aucun manquement |

Ce sont exactement les chiffres lus au § 11.8 (grille, butée 27°) : la lecture est confirmée sur le modèle du code. La
marge d'abduction est **5,00°, pas plus** : la pince la plus face à face reste au bord du domaine réduit (§ 10.10 :
le face à face baisse quand l'abduction monte) — elle **garde** les 5° de marge, comme la règle le veut ; la marge de
flexion est de 9,6 à 10,6°. Pour lecture, sans marge : 78,01 / 75,42 / 73,01°, abduction sur sa butée (27°).

**2. Position et écart des bouts : tenu.** Résidu 1·10⁻⁶ cm (≤ 3·10⁻⁵), bouts 0,0500 cm (0,05 ± 0,0005) aux trois
longueurs — la reprojection finale (validée par Pepper) fait son travail.

**3. Le verrou du signe : tenu.** Trajectoire neutre → pince retenue, 10 pas : `controle_trajectoire_opposition`
**aucun manquement** aux trois longueurs. Gain de la pronation à la pince (face sans pronation − face avec la loi) :
**17,40 / 17,07 / 16,76°** (105,29 → 87,89°, 102,84 → 85,77°, 100,50 → 83,74°) ; signe contraire (−k_f) à la pince :
102,98 / 100,35 / 97,78°, plus mauvais que la loi. **Rouge** : avec k_f = −0,5 sur sa propre trajectoire (pince à
84,14 / 81,76 / 79,59°), **10 manquements sur 10 pas** à chaque longueur, tous « le signe contraire tourne mieux la
pulpe » (dès s = 0,1, à × 0,9 : 75,007° avec la loi inversée ≥ 74,899° avec son contraire, le signe de Crisco).

**4. Tests rouges, tels quels : tenus.** `test_rouge_pouce_sans_flexion` : `ok` faux (résidu 3,298 cm, 106,49°).
`test_rouge_pince_par_le_cote_sans_pronation` : exacte (0 cm), **107,75°** par le côté, `ok` faux (CMC +2,5 / +5,5°).

**5. Recalage B5 (Crisco, 27 / 18°) : tenu, sans régression.** Métacarpien du pouce p95 **0,019 cm** (≤ 0,10) ; doigts
longs **0,269 cm** (index p1, ≤ 0,27) ; **2 288 points** hors du corps (≤ 2 305) ; **4 phalanges** au-dessus de 0,22 cm
(pouce p1 0,297, pouce p2 1,912, index p1 0,269, index p2 0,229). Pouce entier, pour information : p95 0,940 cm ;
phalange distale (p2) **1,912 cm**, le résidu de la main. Chiffres identiques au § 11.8 : la CMC recalée (−1,0 / −2,5°)
est dans les deux domaines, le partage ne la touche pas.

**6. Oppositions : échec attendu (FR3DV2-27), aucun succès inattendu — tenu.** Non atteintes, CMC au coin du domaine
réduit (+21,5 / +22,0°) : annulaire **2,45 / 2,34 / 2,27 cm** (83,47 / 83,33 / 83,17°), auriculaire **3,43 / 3,10 /
2,81 cm** (80,04 / 80,50 / 80,89°).

**Les critères de Pepper** (modèle du code : Crisco, 27 / 18°, solveur à marge 5°).

| critère | résultat |
|---|---|
| 1. pince exacte < 90°, 5° de marge sur les butées de CMC | **tenu** : 87,89 / 85,77 / 83,74°, 10⁻⁶ cm ; marges min 5,00° (abduction), flexion 9,6–10,6° |
| 2. résidu ≤ 3·10⁻⁵ cm ; bouts 0,05 ± 0,0005 cm | **tenu** : 1·10⁻⁶ cm ; 0,0500 cm |
| 3. test de trajectoire de Crisco vert | **tenu** : aucun manquement ; gain 17,40 / 17,07 / 16,76° ; rouge avec −k_f (10 / 10 pas) |
| 4. deux tests rouges tenus, non modifiés | **tenu** : `ok` faux (3,298 cm) ; 107,75° exacte par le côté |
| 5. métacarpien ≤ 0,10, doigts longs ≤ 0,27, sans régression | **tenu** : 0,019 ; 0,269 cm ; 2 288 points ; 4 phalanges (pouce p2 1,912 cm, info) |
| 6. oppositions en échec attendu, sans succès inattendu | **tenu** : 2,27–2,45 / 2,81–3,43 cm, `expectedFailure` |

**Build** (`python build.py --sans-blender`, 2 302,9 s) : **597 tests OK** (tests en 1 360,1 s), 2 échecs attendus (les
deux oppositions, FR3DV2-27), **0 succès inattendu**, 1 ignoré ; `test_pince_survit_aux_longueurs` et
`test_pince_dans_les_butees` repassent au vert (tests non modifiés). B5 5 : **OK** ; B5 5 bis : **OK** (échec attendu en
ligne) ; B5 6 : **OK** (aucune interpénétration aux coins des butées anatomiques, abduction 27° comprise). **1 erreur** :
**B5 7**, `mesures_b5.json` périmé (« paramètres changés, relancer la scène ») — déjà périmé depuis `13bca90`, laissé tel
quel par consigne (fichier suivi, non régénéré) ; 11 erreurs au § 11.8. `degagements.json` et `mesures_b5.json` non
touchés, ligne de base `5c91e7a` conservée.

### 11.10 Angle mort du banc de mesure : le pouce monté en pose de construction (décision de Pepper, 2026-12-09)

**Le défaut.** Depuis la CMC en selle (§ 10.3), le pouce au repos n'est plus la pose de construction de ses pièces : la
main au repos est `B5.transformations(None)` (passage construction → neutre mesuré pour `pouce_mc`, `pouce_p1`,
`pouce_p2` ; identité pour le reste). Le constructeur commun `scene_colonne_cou.elements_b5` montait `B5.pieces` avec des
bases identité : **colonne-cou (A1–A4), jambes (C1–C3), orteils (C4), enveloppes et planches** ont été mesurés avec le
pouce en pose de construction. La scène épaule-poignet avait le même défaut, corrigé par une copie locale (`3dbff94`).

**Une source, pas une copie.**
- `B5.ANGLES_REPOS_POUCE` : les angles du pouce au repos (CMC flexion / abduction 0°, donc pronation couplée 0° ; MCP 0°,
  IP 0°), une constante lue par `B5.transformations` (angle non donné = celui du repos) et par le test.
- `B5.transformations_repos(cote)` : la main au repos, seule fonction qui la donne.
- `scene_epaule_poignet.pieces_b5(cote, au_repos=True)` : seul endroit des scènes où `B5.pieces` est pris ; la base de
  chaque pièce est la transformation de repos de son os. Le constructeur commun (`scc.elements_b5`) et la scène
  épaule-poignet (`sep.elements_b5`, la copie de `3dbff94` retirée, bases identiques) y passent. La scène des mains garde
  des bases identité (`au_repos=False`) et applique toute la pose de main par-dessus ; sa pose vide est
  `transformations_repos` (`scene_mains.matrices_mains`).

**Le test qui ferme l'angle mort** (`tests/test_pose_repos_pouce.py`). Sans Blender (bpy, bmesh, mathutils remplacés par
des simulacres le temps de l'import), il lit pour chaque scène qui monte B5 — colonne-cou, jambes, orteils, enveloppes,
les trois planches, épaule-poignet, mains — les transformations appliquées aux pièces du pouce, en tire les angles
(`B5.angles_pouce_lus` : CMC flexion et abduction par la direction du métacarpien, rotation axiale résiduelle, MCP, IP)
et les compare à `ANGLES_REPOS_POUCE` à 0,01° près ; le message dit la scène, le côté, l'angle et l'écart. Un second test
refuse tout module de `fr3d/blender` qui monterait B5 sans être dans la liste. **Rouge sur l'ancien constructeur**
(bases identité remises le temps du test) : 42 écarts, les 7 scènes du constructeur commun, deux côtés — CMC flexion
**−26,4804°**, abduction **−24,1875°**, rotation axiale **+7,0942°** ; MCP et IP à 0 (la pose de construction n'a pas
de flexion) ; épaule-poignet et mains au vert.

### 11.11 Limite connue : contact bras / cuisse en inclinaison du tronc à 12,49° pour 17,57° attendus (décision de Pepper, 2026-12-09)

**Le chiffre.** Après le rejeu de la scène colonne-cou avec le pouce au repos (`5d5ea98`), l'inclinaison du tronc
disponible bras pendant (A1, `mesures_a1_a4.json`, `inclinaison_gauche` / `inclinaison_droite` → `bras`) vaut
**12,49°** des deux côtés, pour **17,57°** attendus : la valeur mesurée avec le pouce en pose de construction (étape 8
PR B, `FR3DV2-4-etape8-pr-b.md`, et encore dans `mesures_a1_a4.json` à `3dbff94`, avant le rejeu).

**Cause présumée.** Le pouce de la nouvelle CMC, au repos, ne descend pas assez. L'abduction du bras n'est pas le
facteur : l'abduction nécessaire est **12,25°** pour **13,0°** posée (`abduction_necessaire_deg` /
`abduction_posee_deg`), donc la pose a la marge. Cause **présumée**, pas isolée par une mesure dédiée.

**Pourquoi elle est acceptable en l'état.**
- Le contact **n'est pas nouveau** : il existait avant B5 (9,71° dans `avant_apres`, `mesures_a1_a4.json`).
- La correction **rapproche** de la cible : **9,71° → 12,49°**, contre **17,57°** attendus (`part_main` +2,78°).
- La marge index / cuisse à la butée d'inclinaison est **intacte** : **0,8116 cm**
  (`FR2_sq_main_index_ipd_bec_flexion.L / D13_thigh.L`, et `.R`, `haut_du_corps_bas_du_corps`), identique avant
  (`3dbff94`) et après le rejeu.

**Reprise.** À l'étape de la **sous-couche souple**, ou dans **FR3DV2-27** (« Arche palmaire et mobilité des
métacarpiens 4 et 5 »). Pas de correction dans cette PR.
