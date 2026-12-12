# FR3DV2-27 — arche palmaire et oppositions du pouce : la méthode, avant tout chiffre

Branche `fr3dv2-27-arche-palmaire`, partie de `origin/main = 484dd3d` (fusion de la PR #31, FR3DV2-30). **SHA de
référence de la passe : `484dd3d`** (`longueur_main` = 18,1831 cm, auriculaire × 1,078172, charnières de FR3DV2-30,
empreinte v3, `enveloppes.json` régénéré sur `08aa471`).

> **Clôture (§ 34, 2026-12-12)** : la main est jugée bonne (Tony) ; les valeurs retenues, leurs sources, les voies
> abandonnées et la limite connue (pose 1) sont au **§ 34.6**. Les deux oppositions ci-dessous (482 / 491) restent en
> échec attendu comme dette du solveur de B5 seul (§ 34.4) ; les gestes retenus sont verts sur le modèle à arche.

**Passe de méthode, sans code.** Ce document est le seul livrable de ce commit : **aucune géométrie, aucun paramètre,
aucun seuil, aucun test n'est modifié**, aucun artefact n'est régénéré. **Aucun chiffre de mesure nouveau** : les
valeurs citées sont celles déjà commitées, avec leur section d'origine. Les chiffres que ce document demande viennent
dans des commits ultérieurs, **après** lui.

**Ce que le ticket doit obtenir.** Les deux oppositions pouce → annulaire et pouce → auriculaire
(`tests/test_main.py`, lignes 482 et 491, aujourd'hui `expectedFailure`) **passent à la fin du ticket**, sans qu'un
seuil, une butée du pouce ou un contrat ne soit affaibli. Le moyen est anatomique (FR3DV2-26 § 10.11, point 2) : dans
une vraie main, le pouce atteint l'auriculaire parce que **la paume se creuse** — 4ᵉ et 5ᵉ métacarpiens fléchis à leur
base, le 5ᵉ plus que le 4ᵉ — et que le doigt visé fléchit vers le pouce. B5 n'a ni arche palmaire ni métacarpien
mobile.

---

## 0. L'état de départ — ce qui est déjà commité

### 0.1 Les chiffres d'opposition publiés, et le modèle qui les a produits

Tous ont été mesurés **avant P1** (`longueur_main` = 17,2333 cm), avec le contrat du § 1.3 ci-dessous. Résidu en cm,
aux longueurs × 0,9 / × 1,0 / × 1,1 (le résidu baisse quand la main s'allonge).

| source | modèle du pouce | annulaire (cm) | auriculaire (cm) |
|---|---|---|---|
| FR3DV2-26 § 11.7, **sans loi** (lecture) | k_f = k_a = 0, arc 24 / 21°, solveur sans marge | **1,35 / 0,95 / 0,60** | **2,95 / 2,55 / 2,17** |
| FR3DV2-26 § 11.7, signe inversé (le code d'alors) | k_f = −0,5, arc 24 / 21°, sans marge | 1,30 / 0,91 / 0,57 | 3,02 / 2,65 / 2,25 |
| FR3DV2-26 § 11.7, signe de Crisco (lecture) | k_f = +0,5, arc 24 / 21°, sans marge | 2,09 / 1,95 / 1,84 | 3,05 / 2,74 / 2,44 |
| FR3DV2-26 § 11.8 | Crisco, arc 24 / 21°, **marge 5°** | 2,54 / 2,47 / 2,40 | 3,42 / 3,13 / 2,93 |
| FR3DV2-26 § 11.9 = **le modèle du code** | Crisco, arc **27 / 18°**, marge 5° | **2,45 / 2,34 / 2,27** | **3,43 / 3,10 / 2,81** |
| FR3DV2-29 § 6 (ligne de base rejouée, avant P1) | idem § 11.9 | 2,45 / 2,34 / 2,27 (identiques) | 3,43 / 3,10 / 2,81 (identiques) |
| FR3DV2-29 § 7.1 (proposition P1 à 18,47 cm, lecture) | idem | 2,38 / 2,30 / 2,21 | 3,21 / 2,89 / 2,69 |

Dans tous les cas, la flexion de CMC est **sur sa butée** (+26,5° sans marge, ou au coin du domaine réduit de 5° :
+21,5 / +22,0° au § 11.9) : **c'est la portée qui manque**, pas la précision du solveur ni l'orientation seule.

**Ce que dit la lecture « CMC à 90° » (FR3DV2-26 § 11.7, rien n'a été élargi dans B5).** Avec une flexion de CMC
autorisée jusqu'à 90°, les oppositions deviennent exactes mais demandent **54 à 84°** de flexion de CMC, et même
alors, avec le signe de Crisco, **l'annulaire reste par le côté (97–99°)**, seul l'auriculaire à × 1,0 / × 1,1 passe
(89,4 / 88,4°). C'est la donnée qui oriente la géométrie (§ 2.3) : **donner de la portée ne suffit pas, il faut aussi
tourner le doigt visé vers le pouce.**

### 0.2 Aucun chiffre d'opposition n'est publié sur B5 tel qu'il est à `484dd3d`

Depuis le § 11.9, trois changements ont touché la main sans qu'aucune opposition ne soit republiée en chiffres :
P1 (`longueur_main` 17,2333 → 18,1831 cm, FR3DV2-29 § 10.2) ; l'auriculaire corrigé au doigt entier (λ = 1,078172 sur
p1, p2, p3, FR3DV2-29 § 10.3 — il allonge le doigt visé, mais ne déplace ni sa MCP ni son métacarpien) ; les charnières
de FR3DV2-30 (échelles, congés, charnière compacte, méplats). FR3DV2-29 § 10.7 / § 11 et FR3DV2-30 § 20.4 disent
seulement que les deux oppositions **restent en échec attendu**. La pince, elle, est publiée sur B5 actuel :
**86,83 / 84,64 / 82,56°**, marge CMC 5,00°, bouts à 0,05 cm (FR3DV2-29 § 10.4, FR3DV2-30 § 17.5 et § 18.6).

Conséquence : **la ligne de base de FR3DV2-27 n'est aucune des lignes du tableau 0.1**. C'est la mesure M0 (§ 2.6),
faite sur `484dd3d` avant tout dessin. Les valeurs 0,60–1,35 / 2,17–2,95 cm citées dans le ticket sont celles d'un
modèle du pouce **qui n'est plus celui du code** (sans loi, arc 24 / 21°, sans marge) : elles restent vraies pour ce
modèle, elles ne sont pas contredites, mais elles ne servent pas de référence.

### 0.3 Les docstrings des deux tests citent des chiffres périmés (signalé, pas corrigé)

- `test_opposition_pouce_annulaire_aux_trois_longueurs` : « § 11.7 : 0,57 à 2,09 cm » — c'est l'enveloppe des deux
  signes du § 11.7 (inversé 0,57 … Crisco 2,09) ; le modèle du code donne 2,27–2,45 (§ 11.9).
- `test_opposition_pouce_auriculaire_aux_trois_longueurs` : « § 11.7 : 1,97 à 3,05 cm » — **1,97 n'apparaît dans
  aucun tableau commité** (le plus petit résidu d'auriculaire au § 11.7 est 2,17, sans loi) ; 3,05 est le Crisco × 0,9.

Les tests ne sont pas touchés dans cette passe (consigne). La correction des docstrings se fait au moment où leurs
marqueurs tombent (§ 1.4).

---

## 1. Comment on mesure les oppositions du pouce vers chaque doigt

### 1.1 La grandeur mesurée

**Ce qui est gardé tel quel — le contrat de FR3DV2-26 § 10.10, déjà dans le code** (`fr3d/checks/main.py`,
`bouts`, `_residu`, `_face`, `resoudre_opposition`, `controle_opposition`) :

- **Pas la peau.** Les deux pulpes sont représentées par les **sphères de bout de la dernière phalange** des pièces de
  B5 : pour le doigt visé, la sphère de rayon `rayons[2]` (p3) au bout de `<doigt>_p3` ; pour le pouce, celle de rayon
  `rayons[1]` au bout de `pouce_p2`. La silhouette (la peau de référence) n'entre pas dans le contrat.
- **Le résidu (une distance entre deux points, pas entre deux surfaces).** Le centre de la sphère du pouce doit être
  sur l'axe du bout du doigt visé, **devant lui**, à `r_doigt + r_pouce + 0,05 cm` de son centre (`ECART_PINCE_CM` :
  jeu visé, ni contact dur ni interpénétration). Le résidu est la norme de l'écart entre le centre du pouce et ce
  point-cible. Résidu nul ⇔ les deux sphères sont à 0,05 cm l'une de l'autre, **le long de l'axe du doigt visé**.
- **Le face à face** : l'angle entre la direction du bout du pouce et l'opposée de la direction du bout du doigt
  (directions des deux dernières phalanges). Bout à bout < 90° ; par le côté ≥ 90°.
- **L'interpénétration** : binaire, sur **toutes les pièces de B5** posées (`interpenetrations(poser(...))`), avec les
  exclusions des paires d'os qui partagent un axe.

**Vers chaque doigt.**

| doigt visé | statut | où |
|---|---|---|
| index | **contrat** : la pince (B5 5, `test_pince_survit_aux_longueurs`, `test_pince_dans_les_butees`) | inchangée, invariant de FR3DV2-27 (§ 2.4) |
| majeur | **lecture seulement**, nouvelle : même solveur, même contrat, publié, sans test | M1 (§ 2.6) |
| annulaire | **contrat** : `test_opposition_pouce_annulaire_aux_trois_longueurs` (ligne 482), B5 5 bis | la cible |
| auriculaire | **contrat** : `test_opposition_pouce_auriculaire_aux_trois_longueurs` (ligne 491), B5 5 bis | la cible |

Le majeur n'a jamais été mesuré. Il est ajouté **pour lecture** parce que l'arche le laisse fixe (§ 2.2) : il dit si
un trou s'ouvre entre l'index (qui passe) et l'annulaire (qui passera). **Décidé (§ 4, point 3) : lecture seulement,
pas de contrat.**

**Ce qui est ajouté, pour diagnostic (hors contrat)** : le résidu publié aussi **en vecteur**, dans le repère de la
paume (u vers les doigts, v côté cubital, w palmaire), et la liste des bornes actives de la pose rendue. C'est ce qui
dit **dans quelle direction** le bout du doigt visé doit aller (vers w, vers −v) et donc quel axe d'arche sert.

### 1.2 Le balayage

**Le solveur, inchangé** (`resoudre_pince(..., doigt=d)`, FR3DV2-26 § 10.10 et § 10.11) :

- **Ce qui bouge** : 4 inconnues — `t` du doigt visé (une seule variable : MCP = 0,90 t, IPP = t, IPD = 0,70 t, sous
  ses butées dessinées), flexion et abduction de CMC du pouce, flexion du pouce (MCP, IP = 80/60 de la MCP). La
  pronation du pouce n'est pas une inconnue : elle suit la loi de Crisco (k_f = k_a = +0,5). L'écartement du doigt visé
  reste à 0 (l'ajouter rendrait le contrôle plus facile que celui de la pince, § 10.10).
- **Ce qui reste où** : les trois autres doigts longs au repos (t = 0) ; le poignet et la main dans le repère de B4.
- **Amplitude** : `t` ∈ [0 ; `t_max_couplage`] ; CMC dans le domaine de ses butées **réduit de 5° de chaque côté**
  (`MARGE_BUTEES_CMC_DEG`, flexion [−21,5 ; +21,5]°, abduction [−13 ; +22]°) ; flexion du pouce sous ses butées.
- **Ordre et pas** : 24 départs (`t` ∈ {40, 60, 80}°, CMC à 50 / 90 % de chaque domaine, flexion du pouce 20 / 40°),
  Gauss-Newton amorti à norme minimale, itérés ramenés dans les bornes ; la meilleure solution exacte est descendue le
  long de la famille des solutions exactes vers le plus petit face à face (`_affiner_face`), puis reprojetée à 10⁻⁶ cm.
- **Choix de la pose** : parmi les poses exactes, **la plus face à face** ; à défaut d'exacte, la plus proche.
- **Longueurs** : × 0,9 / × 1,0 / × 1,1 de `longueur_main` (`B5.avec_longueur`).

**Ce qui change : l'angle d'arche dans la pose.** L'arche (§ 2.2) ajoute un degré de liberté au doigt visé. Le
solveur doit dire comment il le pose. Trois options ; **décidé (§ 4, point 1) : (A)** :

- **(A) couplé au `t` du doigt visé** (recommandée) : l'angle d'arche est une fonction fixe de `t`, écrite comme les
  couplages existants (choix de conception, borné par sa butée) — le doigt visé « fléchit vers le pouce » en une seule
  variable. **4 inconnues gardées** : `test_memes_inconnues_et_meme_residu` et
  `test_orientation_axiale_pas_un_degre_de_liberte` (`len(bornes_pince()) == 4`) restent vrais sans être touchés ; la
  pince n'est pas affectée (l'index n'a pas d'arche). Le rapport de couplage est un paramètre de conception, pas une
  mesure.
- **(B) une 5ᵉ inconnue**, propre aux oppositions : plus de liberté que la pince (l'argument du § 10.10 contre
  l'écartement s'applique), et les deux tests cités en (A) devraient changer. Non recommandée.
- **(C) couplé au pouce** (CMC du pouce) : aucune base anatomique dans les sources lues. Écartée.

**Le balayage de lecture (hors contrat, publié avec M2).** L'angle d'arche fixé sur une grille de 0 à sa butée, au
pas de 1° (le pas de la grille A₀ de FR3DV2-26 § 10.10), le problème à 4 inconnues résolu à chaque angle : la courbe
résidu(arche) et face à face(arche), aux trois longueurs, pour l'annulaire et l'auriculaire. Elle donne **le plus petit
angle d'arche** qui rend chaque opposition conforme, et donc la butée qu'il faut, avant que (A) n'en fixe la loi.

### 1.3 Le verdict

**Conforme** = `controle_opposition(s, p)` **vide**, à chacune des trois longueurs. Chaque terme, avec son origine :

| terme | valeur | origine |
|---|---|---|
| exacte | résidu < 10⁻³ cm | **numérique** : seuil d'exactitude du solveur (`ok` de `resoudre_pince`) |
| écart entre les bouts | 0,05 cm, le long de l'axe du doigt | **choix de conception** (`ECART_PINCE_CM`, FR3DV2-26) : ni contact dur, ni interpénétration |
| face à face | < 90° (`FACE_A_FACE_MAX_DEG`) | **définition** du contact bout à bout (FR3DV2-26 § 10.7 ; le critère du build B5 5) |
| dans les butées | chaque angle de la pose rendue dans `domaines(p)` | **mécanique** : les butées dessinées de B5 (et celles de Cooney pour la CMC du pouce) |
| marge CMC | recherche dans le domaine réduit de 5° | **règle de Pepper** (FR3DV2-26 § 10.11, point 3) |
| interpénétration | aucune, sur les pièces posées | **mécanique** |

**Aucun terme ne vient de la silhouette.** Rien n'est déplacé : 10⁻³ cm, 0,05 cm, 90°, 5°, les butées actuelles.

**Ce qui doit être étendu pour que le verdict ne soit pas aveugle** : `angles_de_pose` et `domaines` doivent porter
**les angles d'arche** (déroulés du couplage, comme l'IPD l'est de `t`), avec leurs butées. Sans cela, une pose qui
sort de la butée de l'arche passerait `controle_pince_dans_butees`. Un test rouge l'exige (une pose d'arche hors
butée fait échouer le contrôle), écrit **avant** la géométrie.

**Décidé (§ 4, point 2)** : la marge de 5° du § 10.11 s'applique aussi à la butée de l'arche — l'opposition est
cherchée dans un domaine d'arche réduit de 5°, comme pour la CMC du pouce.

### 1.4 Les deux tests de `test_main.py` (lignes 482 et 491) — ce qu'ils vérifient, pourquoi ils échouent, quand ils passent

**Ce qu'ils vérifient aujourd'hui** (`TestOppositions._contrat`, lignes 498–503). Pour `d` = `"annulaire"` (ligne 482)
puis `"auriculaire"` (ligne 491), pour chaque `k` ∈ {0,9 ; 1,0 ; 1,1} :
`p = B5.avec_longueur(B5.PARAMS.longueur_main * k)`, `s = cm.resoudre_opposition(d, "L", p)` (marge CMC 5° par
défaut), puis `assertEqual(cm.controle_opposition(s, p), [])`. Côté gauche seulement. Les deux sont marqués
`@unittest.expectedFailure` ; un succès inattendu fait échouer la suite (`build.py` le compte comme un échec), et
l'étape de build **B5 5 bis** lève une erreur si une opposition **passe**. État vérifié à `484dd3d`, à l'écriture de
ce document : `python -m unittest tests.test_main.TestOppositions -v` → 5 tests, `OK (expected failures=2)` — les
deux de FR3DV2-27, et eux seuls (aucun chiffre d'opposition n'est relevé ici).

**Pourquoi ils échouent.** Le premier manquement est `non atteinte (résidu … cm)` : le pouce n'atteint pas le bout du
doigt visé, la flexion de CMC est au coin du domaine réduit (§ 0.1). Comme la solution n'est pas exacte, `controle_opposition`
n'examine ni les butées ni l'interpénétration (elles ne sont lues que pour une pose exacte), et le face à face
s'ajoute s'il est ≥ 90°. Avec le modèle du code avant P1, la pose la plus proche est à 83–84° (annulaire) et 80–81°
(auriculaire) de face à face (§ 11.9) : **seule la portée manque à ce modèle-là**. Sur B5 actuel, M0 le redira.

**À quelle condition ils passent, à la fin du ticket.** Les deux à la fois, à chacune des trois longueurs, côté
gauche, avec `resoudre_opposition` à ses valeurs par défaut :

1. la pose rendue est **exacte** (résidu < 10⁻³ cm) ;
2. son face à face est **< 90°** ;
3. tous ses angles — y compris **ceux de l'arche**, déroulés — sont dans `domaines(p)` ;
4. aucune paire de pièces posées ne s'interpénètre (pièces de l'arche comprises, avec les exclusions de leurs axes).

Rien d'autre ne change dans ces tests : **le corps de `_contrat` et ses assertions restent mot pour mot**. Le jour où
ils passent, **dans le même commit** que la géométrie qui les fait passer (sinon la suite casse sur un succès
inattendu) : les deux décorateurs `@unittest.expectedFailure` sont retirés ; la phrase « ÉCHEC ATTENDU … » de leurs
docstrings et les chiffres périmés (§ 0.3) sont remplacés par la référence au document de FR3DV2-27 ; **B5 5 bis**
redevient un contrôle ordinaire (un manquement = une erreur), comme l'a fait FR3DV2-30 § 20.4 pour ses propres
marqueurs. Vérifié par `python -m unittest tests.test_main` (aucun échec attendu, aucun succès inattendu) puis le build
complet.

S'ils ne passent pas avec la géométrie retenue, **ils restent marqués**, le manquement est publié avec son chiffre, et
rien n'est affaibli pour les faire passer (ni le seuil de 90°, ni la marge, ni les butées du pouce).

### 1.5 Ce que la nouvelle mesure garde, ce qu'elle change

| | gardé | changé |
|---|---|---|
| grandeur | sphères de bout, résidu à 0,05 cm le long de l'axe du doigt, face à face, interpénétration | résidu aussi publié en vecteur (diagnostic) |
| inconnues | 4 (option A) | l'angle d'arche entre dans la pose, par couplage |
| domaine | butées du pouce (±26,5°, 27 / 18°, pronation 27°), marge 5°, butées des doigts | + la butée d'arche |
| longueurs | × 0,9 / 1,0 / 1,1 | — |
| doigts | index (contrat pince), annulaire, auriculaire (contrats) | + majeur, pour lecture |
| référence chiffrée | — | **M0 sur `484dd3d`**, pas les chiffres d'avant P1 |

**Contradiction avec des chiffres commités : aucune.** Les chiffres du tableau 0.1 décrivent des modèles antérieurs
(longueur 17,2333, d'autres lois et d'autres arcs) ; la nouvelle mesure ne les recalcule pas, elle mesure un autre
modèle. La seule chose que ce document **retire** aux chiffres commités est leur rôle de référence pour FR3DV2-27.

---

## 2. La géométrie d'arche proposée

### 2.1 B5 aujourd'hui : une paume plate et rigide

`fr3d/articulations/b5_main.py`, `_pieces_gauche` : l'os `main` porte **une plaque** (`paume`, de `debut_paume` = 2,7 cm
au pont MCP le plus proche, largeur des quatre chapes, épaisseur `epaisseur_paume`), **une barre par métacarpien**
(`<doigt>_mc`, rayon `rayon_mc` = 0,28, de la fin de la plaque à la MCP) et les **pièces femelles de chaque MCP**
(axe, joues, pont). Les quatre MCP sont dans le plan de la paume (w = 0), à `u_mcp` (Buchholz, le majeur finit à
`longueur_main`) et à `v_doigt` (entraxe). **Rien n'est mobile dans la paume** : la flexion de chaque doigt tourne
autour de +v, dans des plans parallèles (c'est pourquoi le face à face est le même pour tous les doigts à `t` égal,
`test_memes_inconnues_et_meme_residu`).

### 2.2 La proposition : deux rayons mobiles, un axe chacun, à la base du métacarpien

- **Deux os nouveaux**, `annulaire_mc` et `auriculaire_mc` (noms selon `docs/CONVENTIONS.md` § 3), chacun en
  **rotation autour d'un axe fixe dans la paume**, passant par la base du métacarpien (articulation
  carpo-métacarpienne, CMC 4 et CMC 5 : u = `u_mcp(d)` − longueur du métacarpien de Buchholz, v = `v_doigt(d)`, w = 0).
- **Chaque os porte** : la barre `<doigt>_mc`, les pièces femelles de la MCP du doigt (axe, joues, pont), et par la
  chaîne, tout le doigt. Le doigt garde ses charnières, ses longueurs et ses butées **dans son propre repère**.
- **Ce qui reste fixe** : l'os `main` avec les rayons 2 et 3 (index, majeur) — la voûte fixe de la main —, la CMC du
  pouce et ses pièces.
- **La plaque de paume** : elle couvre aujourd'hui les quatre rayons d'un tenant ; elle doit être **coupée** entre
  le rayon 3 et le rayon 4 (partie radiale fixe sur `main` ; partie cubitale portée par les métacarpiens mobiles, ou
  supprimée). Le dessin exact sort de M3 (§ 2.6).
- **L'axe** : la flexion de la CMC amène la tête du métacarpien vers la paume (+w) ; un axe **oblique** (incliné dans
  le plan de la paume par rapport à v) ajoute une composante vers le pouce (−v) et **incline le plan de flexion du doigt
  vers le pouce**. L'obliquité de chaque axe est un **paramètre**, pris d'une source anatomique à lire et citer avant
  l'écriture des butées (aucune n'est lue dans cette passe : ce document ne cite aucune amplitude de CMC 4 / 5), et
  contrôlé par la lecture M2.
- **Un degré de liberté d'arche**, CMC 5 plus que CMC 4 (FR3DV2-26 § 10.11, point 2) : un angle d'arche `a`,
  CMC 5 = `a`, CMC 4 = `r · a` avec `r` < 1 (choix de conception, comme MCP = 0,90 t). Au repos, **`a` = 0** : la main
  au repos est exactement celle d'aujourd'hui.
- **Une charnière CMC par rayon**, du même dessin que les autres (femelle sur `main`, mâle sur le métacarpien), avec
  ses butées sur des surfaces dédiées et le **jeu minimal de 0,03 cm** entre pièces en mouvement relatif (FR3DV2-30
  § 18) — y compris entre les deux métacarpiens mobiles, qui ne tournent pas du même angle.

### 2.3 Ce que ça change pour les oppositions

- **Le pouce ne gagne rien** : ses axes, ses butées (±26,5°, 27 / 18°), sa loi et son orientation axiale ne bougent
  pas. Tout le gain est **du côté du doigt visé**.
- **Portée** : la flexion de CMC 4 / 5 amène la MCP — donc tout le doigt — vers la paume et, par l'obliquité, vers le
  pouce : c'est le terme qui manque au § 0.1 (2,27–3,43 cm dans le dernier modèle mesuré).
- **Orientation** : l'axe oblique incline le plan de flexion du doigt visé vers le pouce, ce qui baisse le face à face.
  La lecture « CMC à 90° » (§ 0.1) dit que ce terme est **nécessaire** pour l'annulaire : de la portée seule laisse
  l'annulaire par le côté.
- **De combien** : ce document ne le chiffre pas. M2 (§ 2.6) donne, par doigt et par longueur, le plus petit angle
  d'arche qui rend l'opposition conforme, en fonction de l'obliquité de l'axe.
- **Effets de bord attendus, à mesurer et à dire** : le **poing** (`cm.poing`) si l'arche est couplée à `t` (option A)
  — les rayons 4 et 5 se creusent quand les doigts se ferment ; le dégagement des doigts contre la cuisse
  (`CONTACTS_ATTENDUS`, majeur) n'est pas concerné à `a` = 0.

### 2.4 Les invariants, et comment chacun se vérifie

À **`a` = 0**, la main doit être celle de `484dd3d`. Chaque invariant a sa vérification, écrite avant la géométrie :

| invariant | valeur commitée | vérification |
|---|---|---|
| longueurs des phalanges et des métacarpiens | Buchholz × `longueur_main` ; auriculaire × 1,078172 | `test_doigt_entier_ne_deplace_ni_mcp_ni_proportions`, `test_facteur_doigt_entier_mesure`, inchangés |
| butées des doigts longs | les 56 butées L + R (FR3DV2-30 § 15.4, § 17.5) | `mesurer_butee` / `mesurer_amplitudes`, identiques à `484dd3d`, mêmes paires au contact |
| pince pouce-index | **86,83 / 84,64 / 82,56°**, marge CMC 5,00°, bouts 0,05 cm | identique (l'index n'a pas d'arche ; aucun os de la pince ne change) |
| marge de sous-couche | **0,21 cm** | aucune section de charnière existante ne change |
| jeu minimal | **0,03 cm** | `fr3d.checks.jeux` / `tests/test_jeu_minimal.py`, étendus aux paires nouvelles (CMC 4, CMC 5, mc 4 / mc 5) |
| plancher de paroi | **0,10 cm** | s'applique aux charnières CMC nouvelles comme aux autres |
| axe de flexion des doigts | +v à chaque charnière, au repos | **dans le repère de son os**, inchangé ; à `a` = 0, +v dans la paume, comme aujourd'hui ; à `a` ≠ 0, il tourne avec le métacarpien — c'est le but, pas une violation |
| main au repos | `transformations_repos` | `a` = 0 dans `ANGLES_REPOS` ; `tests/test_pose_repos_pouce.py` et sa liste de scènes |
| recalage B5 sur la silhouette | dernier artefact publié | rejoué à `a` = 0 : identique |

Ce qui **n'est pas** un invariant, et se dit : le poing (option A), et l'ensemble des pièces de B5 (la plaque coupée,
les pièces de CMC nouvelles, l'os porteur des pièces des rayons 4 et 5) — leur SHA change ; c'est la **géométrie posée
au repos** des pièces existantes qui doit rester identique, hors de la plaque.

### 2.5 La contrainte nouvelle : toucher un rayon périme `enveloppes.json`

**Règle, écrite noir sur blanc** : toucher un rayon de phalange (`Parametres.rayons`) **périme `enveloppes.json`** ;
toute modification de rayon s'accompagne d'une **régénération des enveloppes dans le même commit**.

**L'arche touche-t-elle un rayon ?** Telle que proposée, **non** : ni `rayons`, ni `rayon_mc`, ni une section de
charnière existante. **Mais elle périme quand même `enveloppes.json`**, et l'empreinte ne le verrait pas :

- elle change **l'os porteur** des pièces des rayons 4 et 5 (barre `_mc`, femelles de la MCP : `main` → nouvel os),
  **la plaque** `paume`, et **ajoute des pièces** (charnières CMC) ; les enveloppes sont calculées par segment
  (`main.L`, `doigts.L`, …) à partir des pièces de B5 ;
- l'empreinte v3 (FR3DV2-30 § 12, § 20.1) couvre les **champs de charnière** de `Parametres` ; elle **ne couvre pas**
  « `rayon_mc`, paume, le code qui construit les pièces » (`fr3d/checks/enveloppes.py`, commentaire de l'empreinte).
  Un `enveloppes.json` calculé sans l'arche passerait le contrôle « FR3DV2-30 — 10 ».

D'où, pour FR3DV2-27 :

1. **La règle est étendue** : tout commit qui change une pièce de B5 au repos, son os porteur, un rayon ou une échelle
   de charnière **porte dans le même commit** `enveloppes.json` régénéré par la voie normale
   (`fr3d/blender/enveloppes_lancer.py`, cache neuf — 5 230 s au dernier passage, FR3DV2-30 § 20.3), la vue
   (`python -m fr3d.checks.enveloppes --vue`), et le contrôle « FR3DV2-30 — 10 » vert.
2. **L'angle mort est fermé avant la géométrie** (proposition, à Pepper) : une composante d'empreinte v4,
   `ossature_main` — la liste triée (pièce, os) de B5 et le SHA de la géométrie de ses pièces au repos —, avec la
   preuve qu'elle mord sur le protocole de FR3DV2-30 § 20.1 (la v3 ne bouge pas quand la plaque est coupée, la v4
   bouge). Commit séparé, **avant** celui de l'arche, avec sa propre régénération (empreinte seule, contenu identique,
   comme § 20.3).
3. **Une seule régénération pour la géométrie** : l'arche et l'échelle de la MCP de l'auriculaire (§ 3, si elle
   change) entrent dans **le même commit de géométrie**, régénération comprise — pas deux régénérations de 1 h 30.
   Les états intermédiaires de dessin ne sont **pas** commités : ils vivent dans les lectures (M2, M3) qui posent l'arche
   **virtuellement**, dans le script de mesure, sans toucher B5.
4. **Le balayage des enveloppes et l'arche** : les poses des enveloppes (FR3DV2-26 § 2.3, « rien de neuf, rien de
   retiré ») n'ont pas d'angle d'arche. Deux options, à Pepper : `a` = 0 dans toutes les poses d'enveloppe (l'enveloppe
   ne couvre pas le creusement de la paume : dette dite), ou l'arche balayée comme une articulation de plus (le plan des
   paires change, le coût aussi). Et l'affectation des nouveaux os aux segments (`main.L` ou `doigts.L`).

### 2.6 L'ordre des travaux, et ce qui se mesure avant de dessiner

**Mesurable sur B5 actuel sans rien toucher** (scripts de mesure et artefacts nouveaux, dans des commits après
celui-ci ; aucun paramètre de B5 ne change) :

- **M0 — la ligne de base.** Les deux oppositions sur `484dd3d`, aux trois longueurs, avec le diagnostic du § 1.1
  (résidu en vecteur dans le repère de la paume, bornes actives, face à face, pose). Remplace le tableau 0.1 comme
  référence.
- **M1 — le majeur et l'index**, même solveur, pour lecture : le gradient de portée d'un rayon à l'autre.
- **M2 — l'arche virtuelle.** Dans le script de mesure seulement : une rotation rigide autour d'un axe candidat passant
  par la base du métacarpien est appliquée aux transformations de la chaîne du doigt visé (`<d>_p1` … `<d>_p3`,
  et ses femelles de MCP) ; grille d'obliquité de l'axe × angle d'arche ; à chaque point, le problème à 4 inconnues
  résolu. Résultat : par doigt et par longueur, **le plus petit angle d'arche conforme** (sans l'interpénétration,
  rapportée à part — les pièces ne sont pas encore coupées), et sa sensibilité à la position du centre de CMC (base
  du métacarpien de Buchholz ou début de la barre `_mc`).
- **M3 — la carte des collisions** de M2 : quelles pièces actuelles la rotation virtuelle traverse (la plaque, la barre
  et les joues du rayon voisin, la MCP du majeur). C'est ce qui dit où couper la plaque et quel jeu donner.
- **M4 — la peau** : le recalage de FR3DV2-26 § 8 rejoué **en lecture** avec l'arche comme articulation de plus à
  l'étape 2 (domaine élargi, comme les autres) : la paume de la silhouette est-elle creusée au repos ? Il donne aussi
  une lecture de l'axe du 5ᵉ métacarpien (§ 3.2).
- **M5 — la source** : les amplitudes et les axes des CMC 4 et 5, lus et cités (une source, ses tableaux), avant
  qu'une butée ne soit écrite.

**L'ordre.**

1. Ce document (seul).
2. M0 à M5, et la lecture de la MCP de l'auriculaire (§ 3), **mesures seules**, chiffres publiés dans une section
   ajoutée à ce document.
3. Décisions de Pepper (§ 4) — sept points décidés le 2026-12-11 ; axes et rapport CMC 4 / 5 après les mesures.
4. La méthode de la géométrie retenue (axes, couplage, butées, coupe de la plaque, tests rouges de la butée d'arche et
   de l'extension de `domaines`), commitée **avant** son code.
5. Empreinte v4 (§ 2.5, si retenue), avec sa régénération.
6. **Le commit de géométrie** : B5, tests, invariants du § 2.4 vérifiés, `enveloppes.json` régénéré, scène des mains
   rejouée (`mesures_b5.json`) ; et, si les deux oppositions passent, les marqueurs retirés dans ce même commit (§ 1.4).
7. Le build complet, une fois.

---

## 3. L'échelle provisoire de la MCP de l'auriculaire (0,87)

### 3.1 Rappel

FR3DV2-30 § 15.4 : la MCP de l'auriculaire reçoit **`s` = 0,87, provisoire**, le facteur de sa voisine l'annulaire, par
la règle « un doigt plus fin ne peut pas exiger une charnière plus grande » — **ce n'est pas une mesure**. Parce que
**P1 n'est pas lisible sur la peau sous la palmure** (§ 13.3 : 0,3 / 0,1 cm de plans complets, G / D, pour 0,75 cm
exigés ; la branche de peau commence 0,66 / 0,34 cm avant l'IPP de B5 ; l'axe de P2, fléchi de 20 à 24°, ne peut pas
le remplacer). Les deux autres lectures de la station ne concluent pas : **`base` −0,084 (G) / 0,264 (D)**,
**`poignet_base` −0,198 / −0,124** (§ 13.5) ; et `base` diffère d'une bande géodésique entre les deux côtés (§ 13.2).
Les cas de jeu 5 et 9b de l'auriculaire sont « non mesurables » (§ 18.8).

### 3.2 La méthode pour la reprendre

La définition ne change pas (FR3DV2-30 § 6.1 : B5 au repos, l'axe du métacarpien est le prolongement de l'axe de P1 ;
la station sur cet axe). Ce qui manque, c'est **une lecture de l'axe** qui ne passe pas par la peau de P1. Deux
lectures, **indépendantes l'une de l'autre** :

- **(a) L'axe du 5ᵉ métacarpien lu sous la paume, sur la peau de la main.** Le 5ᵉ métacarpien porte le bord cubital
  de la main. Sur des **sections planes de la peau de la paume** (même outil qu'au § 13.3 : section exacte des
  triangles par le plan normal à l'axe courant, plans complets seulement), du plan du poignet à la commissure
  annulaire-auriculaire, au pas de 0,10 cm : dans chaque section, le point du **bord cubital** (le point extrême de la
  section dans une direction fixée par la méthode révisée, entre +v et le dos de la main — le dos, où le métacarpien est
  sous la peau, plutôt que l'éminence hypothénar) ; droite des moindres carrés de ces points ; itération sur l'axe
  courant comme au § 13.3. L'axe de P1 de l'auriculaire est **pris parallèle à cet axe et passant par `B`**, la base de
  la branche (§ 13.1) — c'est l'hypothèse de la définition (le métacarpien prolonge P1 au repos), appliquée dans
  l'autre sens.
- **(b) B5 posé par le recalage de la main** (FR3DV2-26 § 8). L'axe du métacarpien de l'auriculaire de B5, après le
  repère rigide (Kabsch sur W et les quatre MCP) et, avec M4, l'angle d'arche lu. **Limite à dire** : la MCP de
  l'auriculaire de la silhouette (`MCP_s`) y est tirée de l'axe proximal `L_f`, lu sur **les 2,0 premiers cm de la
  branche après la séparation** (§ 8.2) — pour l'auriculaire, la branche commence 0,66 / 0,34 cm avant l'IPP de B5 :
  `L_f` mélange P1 et P2. Le recalage pose donc l'auriculaire **par le modèle** (Kabsch répartit l'écart sur cinq
  points) plus que par sa peau : c'est une lecture de B5, pas de la silhouette.

### 3.3 Comment on prouve que la lecture est bonne (critères écrits avant les chiffres)

Aucun seuil nouveau : ce sont ceux de FR3DV2-30 § 13.

1. **Convergence** : la lecture (a) converge (dernière itération et résidu des points à la droite publiés, comme au
   § 13.3).
2. **Symétrie** : avec la lecture, l'écart d'excès G − D de la MCP de l'auriculaire est **sous l'asymétrie miroir de la
   silhouette, 0,058 cm** — le critère qui a validé la lecture `p1` des trois autres MCP (§ 13.4).
3. **Stabilité** : le verdict (tient / ne tient pas) ne change pas quand la station bouge de **± 0,3 cm** (la colonne
   du § 13.5).
4. **Accord** : (a) et (b) donnent **le même verdict des deux côtés**. Si elles divergent, aucune n'est retenue — c'est
   le cas « illisible » du § 3.4.

### 3.4 Ce qui arrive selon le résultat

- **Lisible (1 à 4 tenus)** : `s` de l'auriculaire par **la règle d'échelle du § 15.4** (grille `s*` au pas de 0,01,
  monotonie vérifiée, plancher de paroi 0,10 cm, jeu à la voisine, marge 0,21) ; les cas de jeu 5 et 9b deviennent
  mesurables. `echelles_charnieres` change → l'empreinte change → **régénération** dans le commit de géométrie de
  l'arche (§ 2.5, point 3), pas à part.
- **Illisible** : deux issues, **la décision est à Pepper** :
  - (α) **reste provisoire et documentée**, comme aujourd'hui, limite connue, avec la raison (et la lecture qui a
    échoué) ;
  - (β) **se tranche comme règle de conception** : « l'auriculaire reçoit l'échelle de l'annulaire » devient une règle
    écrite (pas une mesure), épinglée par un test d'égalité des deux facteurs ; le mot « provisoire » disparaît, la
    raison reste.
  **Ce qui décide** : si l'arche change la MCP de l'auriculaire (M4 : une paume creusée au repos déplace la station ;
  ou la coupe de la plaque touche ses joues), la question se repose sur la nouvelle géométrie et (α) s'impose jusqu'à
  la remesure ; sinon, (β) est possible.
- **Dans l'ordre des travaux** : la lecture se fait à l'étape 2 (§ 2.6), **avant** le dessin, pour que le commit de
  géométrie porte la valeur finale de `s` et une seule régénération.

---

## 4. Les décisions de Pepper (2026-12-11), et ce qui reste ouvert

Les sept points ci-dessous étaient des questions ouvertes ; ils sont **décidés**. Chacun avec sa conséquence sur la
suite du ticket. Les sections qui posaient la question (§ 1.1, § 1.2, § 1.3, § 2.5, § 3.4) se lisent désormais à la
lumière de cette liste : là où elles disent « le choix est à Pepper », c'est ici qu'il est fait.

1. **Couplage — option (A) retenue** (§ 1.2) : l'arche est **couplée à la flexion du doigt visé** ; le solveur garde
   **4 inconnues**. Raison : c'est la logique du corps — le métacarpien cubital suit la flexion du doigt quand il va
   vers le pouce. *Conséquences* : `test_memes_inconnues_et_meme_residu` et `test_orientation_axiale_pas_un_degre_de_liberte`
   (`len(bornes_pince()) == 4`) restent vrais sans être touchés ; la pince n'est pas affectée ; le rapport de couplage
   (angle d'arche en fonction de `t`) est un paramètre de conception, fixé au commit de méthode de la géométrie, après
   les mesures. Les lectures M2 / M3 posent l'arche **à angle fixé** (grille), ce qui n'est pas le couplage : elles
   disent quel angle il faut, le couplage dira comment on y arrive.
2. **Marge de 5° sur la butée d'arche** (§ 1.3) : même règle que la CMC du pouce — l'opposition se cherche dans le
   domaine d'arche **réduit de 5°**. *Conséquence* : la butée d'arche à écrire est **au moins** le plus petit angle
   conforme de M2 + 5° ; `bornes_pince` / la recherche portent la réduction, `domaines` garde la butée anatomique.
3. **Majeur en lecture seule, pas de contrat** (§ 1.1) : le **rayon 3 reste fixe avec l'index** — c'est la voûte de la
   main. *Conséquence* : M1 est publié sans test ; aucune pièce du majeur ne change d'os ; la coupe de la plaque est
   entre le rayon 3 et le rayon 4.
4. **Axes et rapport CMC 4 / 5** : décidés **après les mesures M2 à M5**, sur **source anatomique citée** (auteur,
   tableau ou page). Contrainte posée dès maintenant : **la CMC 5 est plus mobile que la CMC 4, jamais l'inverse**
   (`r` ≤ 1 dans `CMC 4 = r · a`, § 2.2). *Conséquence* : aucune obliquité, aucun rapport, aucune butée n'est écrite
   avant que le tableau M2–M5 ne soit publié ; M2 balaie l'obliquité, elle ne la choisit pas.
5. **Empreinte v4** `ossature_main` (§ 2.5, point 2) : **validée, et déjà faite** (§ 6 : `d2ed6d1`, `599db57`,
   `1e605ff`).
6. **Enveloppes** (§ 2.5, points 1 et 3) : **une régénération dans chaque commit de géométrie d'arche** (la
   régénération « sur main tel quel » est faite, § 6.3). *Conséquence* : les mesures M0–M5, qui ne touchent pas B5, ne
   régénèrent rien. *Ce que la décision ne tranche pas* : le point 4 du § 2.5 (dans les poses d'enveloppe, `a` = 0 —
   dette dite — ou l'arche balayée comme une articulation de plus ; segment des os nouveaux) reste à fixer avec la
   méthode de la géométrie.
7. **MCP de l'auriculaire** (§ 3.4) : reste **provisoire à 0,87** pendant tout le ticket ; promue en **règle de
   conception (β) seulement à la fin**, si les poses d'arche gardent le jeu de **0,03 cm** et **aucune pièce sous
   0,10 cm**. *Conséquence* : la lecture du § 3 est faite et publiée (étape 2) mais elle **ne change pas** `s` dans ce
   ticket ; le test d'égalité des deux facteurs (β) s'écrit au dernier commit, si la condition tient.

**Reste ouvert** (pas dans les sept) : **le poing** sous l'option (A) — accepter qu'il change (et le republier), ou
découpler l'arche dans le poing (§ 2.3).

### 4.1 Règle du comparateur : les durées n'entrent jamais dans une comparaison de contenu

Toute comparaison « contenu identique » d'un artefact régénéré (`enveloppes.json`, `mesures_*.json`, …) avec sa version
précédente **exclut explicitement** les durées de calcul (`duree_s`, `durees/*`, toute feuille `*_s` qui mesure un
temps d'horloge) **dans le comparateur lui-même** : liste d'exclusion écrite dans le code, publiée avec son résultat
(« n feuilles exclues : durées »), et le verdict calculé sur le reste. On ne trie pas les écarts à la main après coup.
Origine : la régénération du § 6.3 a produit **137 écarts, tous des durées** — triés à la main ; une durée n'est pas
un contenu (elle varie d'un passage à l'autre sans que rien ne change), et un tri à la main peut laisser passer un écart
de contenu au milieu de cent durées. Le comparateur de la prochaine régénération (commit de géométrie) est versionné
dans le dépôt avec cette exclusion.

## 5. Ce que ce document ne fait pas

- Il ne modifie ni B5, ni un test, ni un seuil, ni un artefact ; il ne régénère rien et ne lance pas de build.
- Il ne calcule aucun chiffre : ni la portée qu'il faut, ni un angle d'arche, ni une échelle.
- Il ne lit aucune source anatomique sur les CMC 4 et 5 (M5) et n'écrit aucune amplitude.
- Il ne traite pas les limites connues hors de la portée des oppositions : le contact bras / cuisse à 12,49° pour
  17,57° (FR3DV2-26 § 11.11, qui cite FR3DV2-27 comme une reprise possible — à revoir après M4, pas avant), le
  `mesures_b5.json` et les lignes de base.

---

## 6. L'empreinte v4 (§ 2.5, point 2) — fermée avant toute géométrie d'arche

Trois commits, dans cet ordre : le test rouge, le code, la régénération. **Aucune géométrie d'arche**, aucun
paramètre de B5 touché (MCP de l'auriculaire 0,87, pince, marges, jeu 0,03 cm, plancher 0,10 cm : inchangés ; les deux
échecs attendus de `test_main.py` et la docstring à 1,97 cm : inchangés).

### 6.1 Le rouge : la v3 est aveugle aux trois cas

`tests/test_empreinte_enveloppes.py::TestEmpreinteOssature` simule les trois changements que l'arche fera sans toucher
un champ de charnière, sur les pièces que B5 construit (`b5_main._pieces_gauche`, **parcourues telles qu'elles sont**,
aucune pièce nommée dans le test) :

1. **os porteur changé** : chaque pièce, l'une après l'autre, passe sur l'os suivant (126 cas) ;
2. **plaque de paume coupée** : plan normal à `v` entre le rayon 3 et le rayon 4 ; la pièce de l'os fixe que le plan
   traverse est trouvée par le plan (aujourd'hui `paume`, et elle seule), sa partie cubitale est retirée ;
3. **pièce ajoutée** : copie de chaque pièce sous un nom nouveau (126 cas) ; et une pièce retirée (126 cas).

Sur la v3 (commit du test seul) : **3 échecs, 19 OK**. Les trois empreintes sont **identiques** à la base,
`sha256_total = 565537738967b9aa5bff0dd15d55acc881886ecb0287eb1fe076559509900d7c` (celle d'`enveloppes.json`) : la base,
`paume` passée de `main` à `majeur_p1`, la plaque coupée, `paume_ajoutee` — aucune composante ne bouge.

### 6.2 La v4 : la composante `ossature_main`

`fr3d.checks.enveloppes.ossature_main(params)`, ajoutée à `empreinte_charnieres` (`VERSION_EMPREINTE = 4`) : pour
**chaque pièce que B5 construit au repos** (côté gauche ; le droit en est le miroir),
`{pièce : {"os" : l'os porteur, "geometrie" : Maillage.empreinte()}}` (forme canonique au micron, celle de toute la
chaîne). Par construction, sans liste : la **liste des pièces** (ajout, retrait, renommage), **l'os porteur** de
chacune et sa **géométrie au repos** — la plaque de paume comprise, et tout ce qui déplace ou change une pièce
(`longueur_main`, `rayon_mc`, paume, pouce, et le code qui construit les pièces, par son résultat). Deux pièces de même
nom : erreur.

Le contrôle dit ce qui a changé, par nature : `ossature_main : pièces ajoutées au build (n) / pièces absentes du build
(n) / os porteur changé (n) : <pièce> : <os fichier> -> <os build> / géométrie changée (n)`.

**Pourquoi chacun des trois cas mord** (`test_chaque_cas_mord_pour_la_bonne_raison`, et la sortie de la preuve) : seule
la composante `ossature_main` change — aucun champ — et dans la bonne catégorie :

| cas | `sha256_total` v4 | ce qui change |
|---|---|---|
| base | `31775cb83dd011a69d4e0d3b51ecad7b3775bfccbdfd38cfc6921d0e576b42db` | — |
| 1. os porteur | `e0050acfa3f1b470237c74a01147d196696dc780061757c0db2b4df16fb3ef61` | `os porteur changé (1) : paume : main -> majeur_p1` |
| 2. plaque coupée | `30b5927c61c83ac4672d746e7c02fbfba2181ba5c8e8c5f46d4e2dc121fc1389` | `géométrie changée (1) : paume` |
| 3. pièce ajoutée | `9e5b1d8f2f54d007c1b5bc716ec2d552e9add286b8ac1138e940e976fff6919e` | `pièces ajoutées au build (1) : paume_ajoutee` |

Ce que ça change ailleurs : un champ de charnière modifié change désormais **deux** composantes (la sienne, et
`ossature_main` par la géométrie) ; le contrôle écrit les deux. `champs_hors_empreinte` (« tout champ de charnière est
nommé ») juge les composantes **des champs seules** (`empreinte_charnieres(p, ossature=False)`) : sans cela, la
géométrie couvrirait tout champ non déclaré, et le contrôle ne saurait plus dire **quel champ** a bougé.

Ce que la v4 ne couvre toujours pas : la silhouette (son `bundle_sha256`), les autres modules d'articulation, les
champs de B5 qui ne changent aucune pièce au repos (amplitudes, cibles : lus par la cinématique).

Marqueurs d'échec attendu (comme FR3DV2-30) jusqu'à la régénération : `build.py` « FR3DV2-30 — 10 » et
`TestArtefactPublie` (`expectedFailure`) — `enveloppes.json` portait la v3, le build calculait la v4 (commit
`599db57`). Retirés au § 6.3, **parce que le contrôle passe**.

### 6.3 Une régénération unique sur la géométrie de `main` : contenu identique, seule l'empreinte change

Une fois, cache neuf (hors dépôt), géométrie de `599db57` = celle de `main` (`484dd3d` : B5 inchangé depuis) :
`python fr3d/blender/enveloppes_lancer.py --refs … --bundle … --mesures <hors dépôt>/enveloppes.json --cache <neuf>
--processus 14` (Blender 4.5.9, **5 202 s** : prep 201 s ; niveaux 1 357 s, 525 tâches ; plan **42 paires retenues,
niveau 3 pour 30** (identique) ; niveau 3 1 002 s, 421 tâches ; essai de la règle d'arrêt 2 504 s, 1 030 tâches ;
assemblage), puis copié tel quel et `python -m fr3d.checks.enveloppes --vue` (vue `epaisseurs_vue.md` **identique**).
Rien retouché à la main.

**Comparaison valeur par valeur** avec l'`enveloppes.json` de `main` (blob `67c486c`, toutes les feuilles du JSON hors
`empreintes_charnieres`, script `comparer_enveloppes.py` hors dépôt) : **281 399 feuilles avant, 281 399 après,
281 399 comparées ; 137 différentes, et les 137 sont des durées de calcul** (`durees/*_s` : 5,
`paires/<paire>/niveaux/<n>/duree_s` : 132) ; **0 différence de contenu**, aucune feuille ajoutée ni retirée.

L'empreinte, seule à changer : `fr3d/blender/enveloppes.py` v3 `565537738967…` → **v4
`31775cb83dd011a69d4e0d3b51ecad7b3775bfccbdfd38cfc6921d0e576b42db`**, 13 composantes (les 12 de la v3, inchangées, et
`ossature_main 7f6a97b5ca1b`, 126 pièces) — calculée dans Blender, **identique** à celle que le build recalcule en
Python : la forme canonique au micron est stable d'un interpréteur à l'autre.

Marqueurs retirés : `build.py` « FR3DV2-30 — 10 » redevient un contrôle ordinaire ; `TestArtefactPublie` sans
`expectedFailure`.

---

## 7. Les mesures M0 à M5 (chiffres) — mesures seules

Script : `fr3d/checks/mesure_arche.py` (M0 à M3 ; M4 par `fr3d/blender/recalage_main.py --arche-obliquite`).
**Rien n'est modifié dans B5** : ni pièce, ni paramètre, ni butée, ni marqueur ; aucune enveloppe régénérée. Le
solveur est celui du code, appelé tel quel (`cm.resoudre_opposition`, marge CMC 5°, 24 départs, `_affiner_face`,
reprojection). B5 et `fr3d/checks/main.py` sont **identiques à `484dd3d`** (`git diff --stat 484dd3d HEAD --
fr3d/articulations/b5_main.py fr3d/checks/main.py fr3d/mesh` : vide) ; l'empreinte est la v4 (§ 6).

**Repère de la paume** (§ 1.1) : u vers les doigts, v côté cubital, w palmaire. **Résidu en vecteur** = centre du
pouce − point-cible (devant le bout du doigt visé) : c'est **le déplacement qui manque au point-cible**, donc au bout
du doigt visé, pour que l'opposition soit exacte. Composante v < 0 : le bout doit aller vers le pouce ; w < 0 : vers
le dos de la main.

### 7.1 M0 — la ligne de base sur `484dd3d` + v4 (remplace le tableau 0.1 comme référence)

`python -m fr3d.checks.mesure_arche m0 --processus 2` → `fr3d/articulations/mesures_arche_m0.json` (40,7 s). Côté
gauche, `longueur_main` = 18,1831 cm × 0,9 / 1,0 / 1,1, auriculaire × 1,078172, loi de Crisco, arc 27 / 18°, marge
CMC 5°.

| doigt | × | résidu (cm) | vecteur (u ; v ; w) cm | face à face | t (°) | CMC fl. / abd. (°) | flex. pouce (°) | bornes actives |
|---|---|---|---|---|---|---|---|---|
| annulaire | 0,9 | **2,394** | −0,060 ; −1,920 ; −1,428 | 83,43° | 48,27 | 21,5 / 22,0 | 38,28 | CMC flexion, CMC abduction (bornes hautes) |
| annulaire | 1,0 | **2,293** | +0,007 ; −1,731 ; −1,504 | 83,19° | 49,36 | 21,5 / 22,0 | 36,77 | idem |
| annulaire | 1,1 | **2,223** | +0,227 ; −1,671 ; −1,448 | 82,81° | 50,53 | 21,5 / 22,0 | 34,42 | idem |
| auriculaire | 0,9 | **3,417** | −0,591 ; −3,236 ; −0,925 | 80,58° | 42,85 | 21,5 / 22,0 | 45,54 | idem |
| auriculaire | 1,0 | **3,152** | +0,831 ; −2,805 ; −1,173 | 80,68° | 52,47 | 21,5 / 22,0 | 46,84 | idem |
| auriculaire | 1,1 | **2,895** | +0,855 ; −2,451 ; −1,283 | 80,80° | 53,33 | 21,5 / 22,0 | 46,39 | idem |

- **Aucune des six n'est exacte** ; le seul manquement de `controle_opposition` est `non atteinte (résidu …)` ; le face
  à face est sous 90° partout (80,6–83,4°) ; butées et interpénétration ne sont pas lues (pose non exacte, § 1.4).
- **Bornes actives** : flexion et abduction de CMC du pouce, toutes deux **sur leur borne haute du domaine réduit**
  (21,5° et 22,0°), aux six cas ; marges anatomiques CMC 5,00° (flexion) et 5,00° (abduction). `t` et la flexion du
  pouce sont libres (intérieurs).
- **Le vecteur** : la plus grande composante est **v négative** (−1,67 à −3,24 cm), puis **w négative** (−0,92 à
  −1,50 cm) ; u est petit (−0,59 à +0,86 cm).
- **Comparaison au tableau 0.1** (lecture, pas un recalcul) : le dernier modèle mesuré avant P1 (§ 11.9) donnait
  2,45 / 2,34 / 2,27 (annulaire) et 3,43 / 3,10 / 2,81 (auriculaire) ; M0 donne 2,39 / 2,29 / 2,22 et 3,42 / 3,15 /
  2,90. Écart −0,06 à +0,09 cm.

### 7.2 M1 — le majeur et l'index, même solveur, pour lecture

`python -m fr3d.checks.mesure_arche m1 --processus 2` → `fr3d/articulations/mesures_arche_m1.json` (173,3 s). Index :
`cm.resoudre_pince` (la pince) ; majeur : `cm.resoudre_opposition("majeur")`. Même diagnostic qu'en M0.

| doigt | × | résidu (cm) | vecteur (u ; v ; w) cm | face à face | t (°) | CMC fl. / abd. (°) | flex. pouce (°) | bornes actives | `controle_opposition` |
|---|---|---|---|---|---|---|---|---|---|
| index | 0,9 | 1·10⁻⁶ | 0 ; 0 ; 0 | **86,83°** | 49,45 | 16,66 / 22,0 | 27,54 | CMC abduction (haute) | vide (conforme) |
| index | 1,0 | 1·10⁻⁶ | 0 ; 0 ; 0 | **84,64°** | 50,76 | 16,12 / 22,0 | 27,01 | idem | vide |
| index | 1,1 | 2·10⁻⁶ | 0 ; 0 ; 0 | **82,56°** | 51,90 | 15,52 / 22,0 | 26,74 | idem | vide |
| majeur | 0,9 | **1,360** | +0,255 ; −0,723 ; −1,124 | 82,19° | 51,57 | 21,5 / 22,0 | 31,96 | CMC flexion, CMC abduction (hautes) | non atteinte |
| majeur | 1,0 | **1,386** | +0,511 ; −0,736 ; −1,058 | 80,24° | 53,23 | 21,5 / 22,0 | 29,62 | idem | non atteinte |
| majeur | 1,1 | **1,390** | +0,547 ; −0,583 ; −1,137 | 78,94° | 54,11 | 21,5 / 22,0 | 29,06 | idem | non atteinte |

- **Index** : la pince publiée est retrouvée à l'identique (86,83 / 84,64 / 82,56°, bouts à 0,05 cm, marge CMC
  5,00° sur l'abduction) — contrôle du banc de mesure.
- **Majeur : non atteint aux trois longueurs**, résidu 1,36–1,39 cm, CMC du pouce sur ses deux bornes hautes ; le
  résidu **ne baisse pas** quand la main s'allonge (1,360 → 1,386 → 1,390), contrairement à l'annulaire et à
  l'auriculaire. Son vecteur est dominé par **w** (−1,06 à −1,14 cm), v vient après (−0,58 à −0,74 cm).
- **Gradient de portée** (résidu à × 1,0) : index 0 → majeur 1,39 → annulaire 2,29 → auriculaire 3,15 cm.

### 7.3 M5 — la source : amplitudes et axes des CMC 4 et 5, lus et cités

Artefact : `fr3d/articulations/sources_cmc4_cmc5.json` (citations, protocole, tableaux recopiés, sources écartées et
pourquoi). **Aucune butée n'est écrite** : c'est la lecture qui doit précéder.

**Source retenue — une seule** : Buffi JH, Crisco JJ, Murray WM, « A method for defining carpometacarpal joint
kinematics from three-dimensional rotations of the metacarpal bones captured in vivo using computed tomography »,
*J Biomech* 2013 ; 46(12) : 2104–2108, doi:10.1016/j.jbiomech.2013.05.019 (PMC3788642, texte intégral, manuscrit
d'auteur NIH ; lu deux fois, indépendamment, valeurs identiques). **In vivo, scanner, un seul sujet** (homme, 51 ans),
7 postures statiques dont 2 prises, référence « Extended » ; rotations autour des axes principaux de chaque
métacarpien (Fig. 2 : axe 1 = flexion-extension, axe 2 = abduction-adduction, axe 3 = pronation-supination) ;
l'écart-type est la dispersion sur les 6 ordres de rotation (pas une variabilité entre sujets).

| grandeur | CMC 4 | CMC 5 | CMC 5 / CMC 4 | source (lieu exact) |
|---|---|---|---|---|
| flexion-extension, étendue sur les 7 postures | **7,65° ± 0,04** | **14,67° ± 1,69** | 1,92 | Buffi 2013, **Table 1** |
| pronation-supination, étendue | 8,44° ± 0,02 | 27,30° ± 0,50 | 3,23 | Buffi 2013, **Table 1** |
| abduction-adduction, étendue | 3,07° ± 0,02 | 11,37° ± 1,62 | 3,70 | Buffi 2013, **Table 1** |
| « Extended » → prise « Jar Top Grasp » : flex.-ext. / pron.-sup. / abd.-add. | 3,19 / 3,60 / 2,37° | 5,34 / 23,77 / 8,58° | — | Buffi 2013, **Table 2** |
| angle équivalent (axe unique) | 11,64° | 31,67° | 2,72 | Buffi 2013, **Results** |
| **orientation de l'axe** (obliquité dans le plan de la paume) | **non chiffrée** | **non chiffrée** | — | Buffi 2013, Results : « Both equivalent axes were oriented obliquely to the principal axes of the fourth and fifth metacarpals (Fig. 3) » — **Fig. 3 graphique seulement** |
| centre (base du métacarpien) | non chiffré | non chiffré | — | aucune source lue, citable |

**Ce que la source dit de la contrainte « CMC 5 plus mobile que CMC 4 »** (§ 4, point 4) : vérifiée dans **les trois
degrés de liberté** du tableau 1 (rapports 1,92 / 3,23 / 3,70) et pour l'angle équivalent (2,72).

**Sources écartées** (détail dans l'artefact) : El-Shennawy et al., *J Hand Surg Am* 2001 ; 26(6) : 1030–1035 —
résumé seulement (texte intégral refusé, 403), l'attribution des valeurs aux articulations n'y est pas lisible, une
seconde lecture n'a pas pu l'obtenir : **aucune page ni tableau citable** ; Batmanabane & Malathi 1985, Bade et al.
1993 — résumés seulement ; McRae 2019, Qi 2021 — morphologie des facettes de l'hamatum, pas des axes de rotation ; les
citations secondaires (Aljasim 2025, Yang 2015, Qi 2021) — discordantes entre elles et non vérifiables à la source.

### 7.4 M4 — la peau : le recalage rejoué avec l'arche comme articulation de plus (lecture)

`fr3d/blender/recalage_main.py` reçoit une option de lecture `--arche-obliquite β [--arche-centre buchholz|barre]` : à
l'étape 2, l'angle d'arche de l'annulaire et de l'auriculaire (l'arche virtuelle de `mesure_arche.py`) est cherché
**comme les autres articulations**, juste avant leur écartement, dans un domaine « admissible » de lecture **[0 ; 45°]**
(la grille de M2 ; il n'y a pas de butée) et un domaine élargi [−45 ; 90°] (± 45°, comme la CMC et l'écartement,
§ 10.5 de FR3DV2-26). **Sans l'option, le script est inchangé.** Mêmes entrées que FR3DV2-26 (peau de la passe 2
`r1_doigts_L` / `r1_main_L`, cache de FR3DV2-24, silhouette du bundle), Blender 4.5.9, ~2 min par passage. Artefacts :
`fr3d/articulations/recalage_main_b5_m4_{temoin,beta0_buchholz,beta30_buchholz,beta60_buchholz,beta90_buchholz,beta0_barre}.json`.

**Témoin.** Le même script sans arche, sur B5 d'aujourd'hui. **Aucun artefact de recalage commité n'est sur ce B5** :
comparés feuille à feuille au témoin (les durées exclues explicitement du comparateur, § 4.1), les neuf
`recalage_main_b5*.json` diffèrent de 491 à 502 feuilles (ils datent d'avant P1, FR3DV2-29, et des charnières de
FR3DV2-30). Le témoin est donc la référence de M4 ; il redonne le verdict « les deux », résidu 4,331 → 4,704 → **1,716
cm** (pouce p2), comme toutes les passes ci-dessous (l'arche ne touche ni le pouce ni le repère rigide).

| passage | arche retenue annulaire / auriculaire | p95 annulaire / auriculaire (cm, tout le doigt) | points hors du corps ann. / aur. | MCP retenue ann. / aur. | axe du 5ᵉ mc. vers w / vers −v |
|---|---|---|---|---|---|
| témoin (sans arche) | — | 0,064 / 0,090 | 300 / 3 333 ; 298 / 3 001 | 12,5° / 9,75° | 0 / 0 |
| β = 0°, centre Buchholz | **4,5° / 5,25°** | 0,052 / 0,045 | 278 ; 222 | 1,0° / −0,5° | 5,25° / 0,00° |
| β = 30°, Buchholz | **5,0° / 6,5°** | 0,051 / 0,050 | 271 ; 228 | 1,25° / −0,5° | 5,63° / 0,16° |
| β = 60°, Buchholz | **8,5° / 13,25°** | 0,052 / 0,043 | 263 ; 215 | 1,0° / −0,5° | 6,58° / 0,66° |
| β = 90°, Buchholz (rotation axiale) | **40,5° / 1,0°** | 0,062 / 0,099 | 295 ; 304 | 6,0° / 10,0° | 0 / 0 |
| β = 0°, centre « barre » | **8,75° / 14,25°** | 0,053 / 0,051 | 273 ; 250 | −0,5° / 1,0° | 14,25° / 0,00° |

**La peau de la paume du rayon** (points de `r1_main_L` portés par `<d>_mc` et `<d>_mcp_*`, après le repère rigide) :
au repos (a = 0), l'annulaire est tout entier dans le corps (0 / 871 dehors, moyenne −0,82 cm) ; l'auriculaire a
**97 / 713 points dehors** (moyenne −0,40, p95 +0,16 cm). À l'arche retenue : auriculaire 0 / 713 dehors (β = 0, 30,
60°, Buchholz), 41 (« barre »), 98 (β = 90°) ; annulaire 0 partout.

- **Aucun angle d'arche retenu n'est au bord** de son domaine, ni hors de [0 ; 45°] ; aucune articulation des quatre
  rendue hors butée.
- **La flexion de MCP retenue baisse quand l'arche est là** : avec l'arche (β 0–60°, Buchholz), la MCP retenue passe
  de 12,5° à 1,0–1,25° (annulaire) et de 9,75° à −0,5° (auriculaire) ; à β = 90° (rotation axiale, qui ne fléchit pas
  le métacarpien), elle reste à 6,0° / 10,0°.
- **Limite connue du critère** (FR3DV2-26 § 9.3) : la moyenne de la distance signée récompense toute profondeur dans
  le corps ; un angle d'arche > 0 enfonce aussi la peau de la paume du rayon (moyenne auriculaire −0,40 → −0,75 cm à
  β = 0). Les angles retenus ne sont donc **pas** lisibles seuls comme le creusement de la paume de la silhouette.

### 7.5 La MCP de l'auriculaire (§ 3) : les deux lectures, et leur verdict

Script `fr3d/blender/lecture_mcp_auriculaire.py` (Blender ; réutilise tel quel le contexte de peau, `preparer_mcp` et
`evaluer_mcp` de `fr3d/blender/sections_charnieres.py`) → `fr3d/articulations/lecture_mcp_auriculaire.json` (40,6 s).
**L'échelle reste 0,87** (décision 7) : le verdict est celui de la charnière **actuelle** (rayon 0,65 cm), marge du
maillage 0,21 cm, voisine annulaire posée par sa lecture `p1` (§ 13.3 de FR3DV2-30).

- **(a)** axe du 5ᵉ métacarpien sur la peau de la paume : sections exactes de la peau de la main normales à l'axe
  courant, de 0,3 cm après la commissure (`B`) à 0,3 cm avant le plan du poignet, au pas de 0,10 cm ; point extrême de
  chaque section dans la direction φ entre +v (φ = 0) et le dos (φ = 90°) ; **φ = 45° retenu** (fixé avant les
  chiffres), 0° et 90° publiés pour lecture ; droite des moindres carrés, 4 itérations depuis `a_B`. L'axe de P1 est
  pris parallèle, par `B`.
- **(b)** l'axe du métacarpien de B5 (u) porté par la pose de référence et le repère rigide du recalage, sans et avec
  l'arche retenue par M4. **Côté gauche seulement** : le recalage n'existe que pour la main gauche.
- **Contrôle du banc** : les lectures `base` et `poignet_base` de FR3DV2-30 rejouées par ce script redonnent la peau
  publiée au point de l'excès (`peau_cm`) : 1,0409 / 1,1551 (G), 0,6961 (D) **identiques** ; `poignet_base` D 1,0720
  contre 1,0678 publié — le plan de l'excès maximal a changé parce que le rayon de la charnière n'est plus le même
  (0,87 appliqué depuis). Avec la charnière actuelle : `base` −0,170 (G, tient) / **+0,166** (D, ne tient pas) ;
  `poignet_base` −0,295 / −0,221 (tient).

| lecture | côté | excès E (cm) | tient ? | station −0,3 / +0,3 | angle avec `a_B` | angle avec (a) φ 45° | convergence (dernière itération) | résidu des points à la droite (max / moyen) |
|---|---|---|---|---|---|---|---|---|
| **(a) φ = 45°** | G | **+0,417** | non | +0,380 / +0,437 (non / non) | 16,2° | — | 0,0008° | 0,41 / 0,17 cm |
| **(a) φ = 45°** | D | **+0,608** | non | +0,581 / +0,620 (non / non) | 8,9° | — | 0,001° | 0,49 / 0,20 cm |
| (a) φ = 0° | G / D | +0,374 / +0,567 | non / non | non / non | 17,9° / 10,7° | 4,4° / 3,4° | 0,008° / 0,04° | 0,50 / 0,87 cm (max) |
| (a) φ = 90° | G / D | +0,356 / sans peau exploitable | non / — | non / (−0,3 : +0,333) | 33,6° / 23,3° | 17,5° / 14,4° | 0,14° / 0,015° | 0,55 / 0,76 cm (max) |
| (b) B5 sans arche (témoin) | G | +0,717 | non | non / non | 26,3° | 12,5° | — | — |
| (b) arche β 0°, 5,25° | G | +0,809 | non | non / non | 24,6° | 8,9° | — | — |
| (b) arche β 30°, 6,5° | G | +0,827 | non | non / non | 24,6° | 8,9° | — | — |
| (b) arche β 60°, 13,25° | G | +0,862 | non | non / non | 24,9° | 8,9° | — | — |
| (b) arche « barre » β 0°, 14,25° | G | +0,795 | non | non / non | 23,9° | 8,7° | — | — |

(β = 90° donne l'axe du témoin : une rotation axiale ne déplace pas l'axe du métacarpien.)

**Les critères du § 3.3, un par un, pour la lecture retenue (a) φ = 45° :**

1. **Convergence** : oui — dernière itération 0,0008° (G), 0,001° (D) ; 99 / 102 sections.
2. **Symétrie** : **non** — écart d'excès G − D **−0,192 cm**, au-dessus de l'asymétrie miroir 0,058 cm (les axes G et
   D sont à 0,43° l'un de l'autre).
3. **Stabilité ± 0,3 cm** : oui — le verdict (ne tient pas) ne change pas, des deux côtés.
4. **Accord (a) / (b)** : même verdict à gauche (ne tient pas, toutes variantes de (b)) ; **à droite, (b) n'existe
   pas**.

**Verdict de la lecture : illisible** (critère 2 manqué ; critère 4 vérifiable à gauche seulement). Conformément au
§ 3.4 et à la décision 7, l'échelle **reste 0,87, provisoire**, et rien n'est changé. Les chiffres disent aussi, sans
que ce soit un verdict, que les deux lectures nouvelles placent la MCP de l'auriculaire **plus haut dans l'excès**
(+0,36 à +0,86 cm) que les deux lectures de FR3DV2-30 (−0,30 à +0,17 cm).

### 7.6 M2 — l'arche virtuelle : le plus petit angle conforme, axe par axe, contre la source

`python -m fr3d.checks.mesure_arche m2 --processus 15 --parts <hors dépôt>` →
`fr3d/articulations/mesures_arche_m2.json`. **Calcul reprenable** (option `--parts`, ajoutée au script pour cette
mesure) : chaque série (doigt, longueur, centre, β) est écrite dans son propre fichier dès qu'elle finit ; une relance
saute les fichiers écrits ; l'artefact est assemblé quand les 132 y sont. 43 séries ont été calculées par la session
coupée à 165 min (relues et validées : clé = nom du fichier, 46 angles), les 89 autres par la reprise (~80 min, 15
processus ; 380 à 1 722 s par série). B5 et `fr3d/checks/main.py` identiques à `484dd3d` pendant tout le calcul.

Grille : 2 doigts × 3 longueurs × 2 centres de CMC (`buchholz` : base du métacarpien de Buchholz, u = 1,309 cm ;
`barre` : début de la barre `_mc`, u = 5,743 cm ; v = v du doigt, w = 0) × 11 obliquités β (−10 à 90°, pas 10°) ×
angle d'arche `a` de 0 à 45° au pas de 1° ; à chaque point le solveur du code, tel quel. Axe d'arche `cos β · v − sin β
· u` : **β = 0 → flexion-extension** du métacarpien (axe des charnières des doigts), **β = 90° → rotation autour du
métacarpien** (pronation-supination). Contrôle du sens (dans l'artefact) : MCP de l'auriculaire à 20°, β = 0 :
(u ; v ; w) = (−0,32 ; 0,00 ; **+1,83**) cm (vers la paume) ; β = 30° : (−0,24 ; **−0,14** ; +1,59) (vers le pouce).

**Contrôles du banc.** (1) À `a` = 0, les 132 séries redonnent M0 au chiffre près (2,394 / 2,293 / 2,223 et 3,417 /
3,152 / 2,895 cm). (2) À β = 90°, les deux centres donnent des séries identiques (l'axe −u passe par les deux) :
attendu. (3) Aucune série n'a de trou : dès le plus petit angle conforme, tout angle jusqu'à 45° l'est aussi.

**« Conforme »** = `controle_opposition` moins l'interpénétration (rapportée en M3) : exacte, face à face < 90°, chaque
angle du pouce et du doigt (pronation de la loi comprise) dans `domaines`. **L'angle d'arche n'a pas de butée dans
`domaines`** (§ 1.3) : c'est lui qu'on lit, et on le confronte ci-dessous à la source.

**Plus petit angle d'arche conforme (°)** — `—` : aucun dans [0 ; 45°].

| doigt | × | centre | β −10 à 40° | β 50° | β 60° | β 70° | β 80° | β 90° |
|---|---|---|---|---|---|---|---|---|
| annulaire | 0,9 | buchholz | — | — | — | **40** | **28** | **24** |
| annulaire | 0,9 | barre | — | — | **37** | **30** | **26** | **24** |
| annulaire | 1,0 | buchholz | — | — | — | **40** | **27** | **22** |
| annulaire | 1,0 | barre | — | — | **37** | **28** | **24** | **22** |
| annulaire | 1,1 | buchholz | — | — | — | **40** | **26** | **20** |
| annulaire | 1,1 | barre | — | — | **36** | **27** | **23** | **20** |
| auriculaire | 0,9 | buchholz | — | — | — | **41** | **35** | **32** |
| auriculaire | 0,9 | barre | — | — | **42** | **36** | **34** | **32** |
| auriculaire | 1,0 | buchholz | — | — | — | **36** | **30** | **28** |
| auriculaire | 1,0 | barre | — | **45** | **36** | **31** | **29** | **28** |
| auriculaire | 1,1 | buchholz | — | — | — | **33** | **27** | **24** |
| auriculaire | 1,1 | barre | — | **40** | **32** | **28** | **25** | **24** |

**Axe par axe : l'angle qu'il faut, contre ce que la source donne.** Butée à écrire (décision 2) = la plus petite
butée dont le **domaine de recherche** (`cm.bornes_arche` : `domaines` réduit de la marge de 5°) contient un angle
conforme, aux trois longueurs — **lue par `python -m fr3d.checks.mesure_arche butees`** →
`fr3d/articulations/mesures_arche_butees.json` (§ 9 ; elle remplace l'ancien « plus grand des trois plus petits
angles + 5° » ajouté à la main : mêmes chiffres, tous). Source : Buffi, Crisco & Murray 2013 (§ 7.3, `sources_cmc4_cmc5.json`), **Table 1**
(étendue sur 7 postures, un sujet) et **Table 2** (« Extended » → « Jar Top Grasp », une prise réelle).

| axe (β) | grandeur de la source | annulaire (CMC 4) : il faut | source CMC 4 (T1 / T2) | auriculaire (CMC 5) : il faut | source CMC 5 (T1 / T2) | verdict |
|---|---|---|---|---|---|---|
| 0° (flexion-extension) | flexion-extension, axe 1 | **aucun angle ≤ 45°** | 7,65 / 3,19° | **aucun angle ≤ 45°** | 14,67 / 5,34° | l'axe de flexion **ne rend aucune opposition conforme**, à aucun angle |
| −10°, 10 à 40° | — | aucun angle ≤ 45° | **pas de source** | aucun angle ≤ 45° | **pas de source** | idem |
| 50° | — | aucun | **pas de source** | barre : × 0,9 aucun (non conforme) | **pas de source** | pas aux trois longueurs |
| 60° | — | barre : 37 / 37 / 36 → **42°** ; Buchholz : aucun | **pas de source** | barre : 42 / 36 / 32 → **47°** ; Buchholz : aucun | **pas de source** | **pas de source** |
| 70° | — | 40 / 40 / 40 → 45° (B.) ; 30 / 28 / 27 → 35° (barre) | **pas de source** | 41 / 36 / 33 → 46° ; 36 / 31 / 28 → 41° | **pas de source** | **pas de source** |
| 80° | — | 28 / 27 / 26 → 33° ; 26 / 24 / 23 → 31° | **pas de source** | 35 / 30 / 27 → 40° ; 34 / 29 / 25 → 39° | **pas de source** | **pas de source** |
| 90° (rotation axiale) | pronation-supination, axe 3 | 24 / 22 / 20 → **29°** | **8,44** / 3,60° | 32 / 28 / 24 → **37°** | **27,30** / 23,77° | **hors de la source pour les deux** : CMC 4 il manque **20,6°** (T1), CMC 5 il manque **9,7°** (T1) |
| abduction-adduction (axe 2, autour de w) | 3,07 / 2,37° (CMC 4) ; 11,37 / 8,58° (CMC 5) | — | — | — | — | **non mesuré** : l'axe w n'est pas dans la grille (β tourne dans le plan de la paume) |
| angle équivalent (axe unique, Results) | 11,64° (CMC 4) ; 31,67° (CMC 5) | — | — | — | — | orientation **non chiffrée** par la source (Fig. 3 graphique) : ne peut être rattaché à aucun β |

Les trois longueurs sont dans l'ordre × 0,9 / 1,0 / 1,1. La comparaison porte sur des **étendues** (Table 1 : de
l'extrême à l'extrême sur 7 postures) ; **le signe** de la rotation de la source (pronation ou supination à `a` > 0)
n'est pas rapproché de celui du script : la source n'est lue ici qu'en amplitude.

**Le modèle du pouce à la pose du plus petit angle conforme** (les 44 cas du tableau, détail dans l'artefact,
`serie[a]`) : **l'abduction de CMC du pouce est sur la borne haute du domaine réduit, 22,00°, dans les 44 cas**
(marge anatomique 5,00° à la butée de 27°) ; la flexion de CMC est intérieure (7,99 à 21,45° pour une borne de
21,5°) ; flexion du pouce 17,8 à 45,3° ; `t` du doigt 25,8 à 47,1°. Face à face : annulaire 74,3 à 89,7°, auriculaire
50,9 à 74,0°. Toutes ces poses sont **dans les butées du pouce et du doigt** (c'est le critère) : c'est l'angle
d'arche, et lui seul, qui sort de la source.

**Les séries sans angle conforme** (détail dans l'artefact) : aux petites obliquités (annulaire β ≤ 30° au centre Buchholz — et β = 40° à × 1,0 / 1,1 —,
β ≤ 20° au centre « barre » ; auriculaire β ≤ 10° au centre Buchholz — 20° à × 1,0 / 1,1 —, β ≤ 0° au centre
« barre »), **le meilleur point est `a` = 0** — l'arche en flexion **augmente** le résidu (annulaire
× 1,0, β = 0 : 2,29 → 5,24 cm à 45°). Raison lisible dans le vecteur de M0 : il manque au bout du doigt un
déplacement **vers le pouce (−v) et vers le dos (−w)** ; la flexion du métacarpien le pousse **vers la paume (+w)**.
Les meilleurs résidus non conformes s'approchent de zéro vers β = 40–60° et 44–45° d'arche (0,03 à 1,03 cm), souvent par
le côté (face à face > 90°).

**Ce que M2 dit, sans décider** : (1) avec un seul degré de liberté d'arche dans le plan de la paume, le modèle actuel
du pouce n'atteint l'annulaire et l'auriculaire **que par une rotation proche de l'axe du métacarpien** (β ≥ 60°) ;
(2) à l'axe pur (β = 90°, le seul axe oblique de la grille qui ait une source), l'angle qu'il faut est **au-delà de
l'étendue de Buffi 2013** pour les deux CMC — de beaucoup pour la CMC 4 (29° contre 8,44°), de peu pour la CMC 5 (37°
contre 27,30°) ; (3) entre 60 et 80°, **aucune source** ne dit quel angle est permis ; (4) le rapport CMC 4 / CMC 5 des
angles requis à β = 90° (22 / 28 à × 1,0 = 0,79) respecte « CMC 5 plus mobile que CMC 4 » (décision 4), mais la
source donne 0,31 (8,44 / 27,30).

### 7.7 M3 — les collisions de l'arche virtuelle

`python -m fr3d.checks.mesure_arche m3 --processus 15 --parts <hors dépôt>` → `fr3d/articulations/mesures_arche_m3.json`
(reprenable comme M2 ; ~2 min). Deux lectures, sur les **pièces actuelles** de B5 : la chaîne du doigt visé **et** les
pièces de l'os `main` de son rayon (`<d>_mc`, `<d>_mcp_axe`, `_joue_c`, `_joue_r`, `_pont`) emportées par la même
rotation sur un os virtuel `<d>_mc_arche` ; contrôle `cm.collision` (arêtes qui traversent + point contenu), exclusions
des os qui partagent un axe, plus (os virtuel, p1 du doigt). Seules les paires où entre une pièce emportée par l'arche
sont retenues.

1. **Balayage au repos** (`t` = 0, pouce au neutre, × 1,0), `a` de 0 à 45° au pas de 1°, 2 doigts × 2 centres × 11 β :
   pour chaque paire, **les angles où elle s'interpénètre** (champ `angles_en_interpenetration_deg`, ajouté par
   cette reprise : le script d'origine ne gardait que la première apparition).
2. **À la pose d'opposition du plus petit angle conforme de M2** (les 44 cas), toutes les paires posées.

**Résultat, en une ligne : la seule pièce que l'arche rencontre est la plaque `paume`.** Aucune paire avec le rayon
voisin (barre, joues, pont de l'annulaire ou de l'auriculaire), aucune avec la MCP du majeur, aucune avec le pouce ou
ses pièces de CMC, ni au repos ni aux 44 poses d'opposition (à ces poses, le nombre total de paires — arche ou non — est
égal au nombre de paires avec la plaque).

**Balayage au repos — angles (°) où chaque pièce emportée traverse la plaque** (à `a` = 0, `<d>_mc / paume` — et pour
l'auriculaire `auriculaire_mcp_pont / paume` — se chevauchent déjà : ce sont aujourd'hui des pièces du même os).

| doigt | centre | β −10 à 10° | β 20° | β 30° | β 40° | β 50° | β 60° | β 70° | β 80–90° |
|---|---|---|---|---|---|---|---|---|---|
| annulaire | Buchholz | `mc` 0–11 | 0–12 | 0–13 | 0–14 | 0–17 | 0–23 | 0–34 | 0–45 |
| annulaire | barre | `mc` 0–45 | 0–45 | 0–45 | 0–45 | 0–45 | 0–45 | 0–45 | 0–45 |
| auriculaire | Buchholz | `mc` 0–11 ; `pont` 0–10 | 0–12 ; 0–11 | 0–13 ; 0–12 | 0–14 ; 0–14 | 0–17 ; 0–17 | 0–23 ; 0–24 | 0–34 ; 0–41 | 0–45 ; 0–45 |
| auriculaire | barre | `mc`, `pont` 0–45 ; + `joue_c` dès 26 / 25 / 25°, `joue_r` dès 25 / 25 / 26° (β −10 / 0 / 10°) | + `joue_c` dès 25, `joue_r` dès 28 | + 26, 32 | + 29, 39 | + `joue_c` dès 33 | + `joue_c` dès 40 | `mc`, `pont` 0–45 seuls | `mc`, `pont` 0–45 seuls |

(« 0–11 » : la pièce est dans la plaque de 0 à 11°, puis en sort ; « 0–45 » : elle y reste sur toute la grille ;
« dès 25 » : de 25 à 45°. Les joues de la MCP de l'auriculaire n'entrent dans la plaque qu'avec le centre « barre ».)

**Aux poses d'opposition** : annulaire — `annulaire_mc / paume` dans 19 cas sur 21, **aucune paire** dans 2 (β = 70°,
Buchholz, × 1,0 et × 1,1, à 40°) ; auriculaire — `auriculaire_mcp_pont / paume` dans les 23 cas, plus
`auriculaire_mc / paume` dans 20, plus `auriculaire_mcp_joue_c / paume` dans 3 (centre « barre », β 50° et 60°).

**Ce que M3 ne mesure pas — ce qui manque pour le mesurer** (dit, pas approché) :

- **Les charnières CMC 4 et 5 n'existent pas** (aucune pièce) : leurs collisions, leurs butées et leur jeu ne peuvent
  pas être lus. La coupe de la plaque non plus : M3 dit **que** la plaque est traversée et **par quelles pièces**, pas
  la forme de la coupe.
- **Le jeu minimal de 0,03 cm** (§ 2.4) n'est pas lu : `cm.collision` est binaire (interpénétration oui / non) ;
  « aucune paire avec le rayon voisin » ne dit pas que le jeu y est tenu.
- **Les deux rayons ne bougent jamais ensemble** : M2 et M3 posent l'arche sur le doigt visé seul, le voisin reste à
  `a` = 0. Le couplage CMC 4 = `r · a` (§ 2.2) n'est pas mesurable tant que `r` n'est pas décidé (décision 4) ; le
  contact `annulaire_mc` / `auriculaire_mc` quand ils tournent d'angles différents **n'est donc pas mesuré**.
- Le balayage au repos est à × 1,0 seulement ; les poses d'opposition sont aux trois longueurs.

### 7.8 Écarts entre la méthode écrite et le code (signalés, pas corrigés), et ce qui reste

1. **§ 2.6 M2** dit que la rotation s'applique « à la chaîne du doigt visé … **et ses femelles de MCP** ». Le code de M2
   (`tache_m2` → `_transformations_arche`) ne tourne que les transformations de `<d>_p1 … <d>_p3` ; les femelles de la
   MCP (pièces de l'os `main`) ne sont emportées qu'en M3 (`_pieces_posees_arche`). Sans effet sur les chiffres de M2
   (les pièces n'entrent ni dans le résidu ni dans `domaines`), mais l'écart existe.
2. ~~**§ 1.3 / décision 2** : `domaines` et `bornes_pince` ne portent **pas** l'angle d'arche ; la « marge de 5° »
   est appliquée ici à la main (plus petit angle + 5°), pas par le solveur.~~ **Corrigé (§ 9)** : `domaines` porte
   l'angle d'arche, `bornes_arche` sa marge, le contrôle des butées le lit, et le chiffre « il faut » du § 7.6 vient du
   domaine. Les points 1, 3, 4, 5 et 6 restent **signalés, pas corrigés**.
3. **Grille d'angle `a` ∈ [0 ; 45°]** : les angles négatifs (extension du métacarpien, vers le dos) ne sont pas
   balayés ; or le vecteur de M0 demande du **−w** (vers le dos). β = −10° ne contrôle que l'inclinaison de l'axe,
   pas le signe de l'angle. La grille est celle de la méthode ; elle n'est pas étendue ici.
4. **Axe d'abduction-adduction** des CMC 4 / 5 (Buffi, axe 2, autour de w) : hors de la grille (β tourne dans le
   plan de la paume) ; ni M2 ni M3 ne le lisent.
5. **M3, script d'origine** : il ne gardait que la première apparition de chaque paire ; la reprise ajoute les angles
   où elle est présente (une paire présente à 0° peut disparaître — c'est le cas de toutes les paires `mc` / plaque au
   centre Buchholz).
6. 43 des 132 séries de M2 ont été calculées par la session coupée (son commit n'est pas écrit dans les fichiers de
   série ; sa branche de travail était à `6e69e0c`), les 89 autres sur `6e69e0c` ; B5 et le solveur sont identiques
   depuis `484dd3d` (`git diff --stat 484dd3d HEAD -- fr3d/articulations/b5_main.py
   fr3d/checks/main.py fr3d/mesh` : vide). L'en-tête de l'artefact porte le commit de l'assemblage.

**Ce qui reste pour Pepper** (aucun n'est tranché ici) :

- **L'axe.** Les mesures excluent l'axe de flexion pur (β ≤ 40–50°) : il n'atteint rien. Les axes qui marchent
  (β 60–90°) sont des rotations **surtout axiales** du métacarpien. Pour β 60–80° **il n'y a pas de source** ; pour
  β = 90° la source (Buffi 2013, T1) est **dépassée** : CMC 4 29° contre 8,44°, CMC 5 37° contre 27,30°. Trois voies :
  accepter une butée au-delà de la source (dette dite) ; chercher une seconde source sur l'axe oblique de Buffi Fig. 3
  ou sur les amplitudes de pronation de CMC 4 / 5 ; ou reconsidérer ce que l'arche seule peut faire (le pouce est sur
  sa borne d'abduction dans les 44 poses : la limite est aussi de son côté).
- **Le signe de l'angle** : faut-il balayer `a` < 0 (point 3) avant de conclure sur la flexion ?
- **Le centre** : « barre » donne des angles plus petits que Buchholz à β 60–80° (jusqu'à 13° de moins), mais fait
  entrer les joues de la MCP de l'auriculaire dans la plaque à partir de 25° ; aucune source ne situe le centre.
- **La coupe de la plaque** : nécessaire dans tous les cas (seule pièce traversée), entre le rayon 3 et le rayon 4
  (décision 3) ; M3 ne trouve aucun conflit avec la MCP du majeur.
- **Le couplage des deux rayons (`r`)** et le jeu de 0,03 cm entre `annulaire_mc` et `auriculaire_mc` : à mesurer une
  fois `r` décidé.

---

## 8. Les trois conventions de M2, prouvées sur un cas lisible

**Le doute (Pepper)** : dans une vraie main, la flexion des métacarpiens 4 et 5 **aide** l'opposition vers l'annulaire
et l'auriculaire, elle ne l'aggrave jamais. M2 dit qu'à β = 0 l'arche augmente le résidu (§ 7.6). Avant d'admettre cette
conclusion, les trois conventions dont elle dépend sont vérifiées **sur le code**, pas sur sa documentation.

`python -m fr3d.checks.conventions_arche` → `fr3d/articulations/conventions_arche.json` (< 1 s ; lecture seule, B5
inchangé ; l'arche virtuelle est celle de `mesure_arche`, même `installer_arche`).

**Anomalie : aucune.** Les trois conventions sont justes ; les chiffres de M2 se lisent tels qu'ils sont publiés.

### 8.1 Le signe du résidu : « pouce − cible »

`cm._residu` (`fr3d/checks/main.py`, ligne 437) rend `sub(q["pouce"], cible)`. Vérifié sur la pose de M0 de
l'auriculaire × 1,0 (t = 52,473°, CMC 21,5 / 22,0°, flexion du pouce 46,841°), en recalculant les deux différences à
partir de `cm.bouts` :

| | u | v | w (cm) |
|---|---|---|---|
| centre du pouce | 8,3217 | −0,1804 | 5,5161 |
| cible (devant le bout de l'auriculaire) | 7,4911 | 2,6250 | 6,6888 |
| **résidu rendu par le code** | **+0,8307** | **−2,8054** | **−1,1727** |
| pouce − cible | +0,8307 | −2,8054 | −1,1727 |
| cible − pouce | −0,8307 | +2,8054 | +1,1727 |

Écart du résidu rendu à « pouce − cible » : **0** ; à « cible − pouce » : 6,30 cm (deux fois sa norme). Cible avancée
du résidu, même pose : distance au pouce **0**. **Le résidu est le déplacement qui manque à la cible**, donc au bout
du doigt : v < 0 = vers le pouce, w < 0 = vers le dos. C'est ce que disent le § 7 et le tableau de M0.

### 8.2 Le sens de +w : palmaire

Trois ancrages indépendants de M2 :

- **(a) le repère de B4** (`b4_poignet.repere_gauche`) : w = (−0,966 ; 0 ; −0,259). La main gauche est à x = +19,75 cm ;
  w pointe vers le plan médian du corps (x = 0), c'est-à-dire vers la cuisse : le côté de la **paume**, main pendante
  en position neutre (la paume contre la cuisse, FR3DV2-26). Le repère (u, v, w) est indirect : (u × v) · w = −1
  (déjà écrit dans `mesure_arche`).
- **(b) la flexion d'un doigt** : t = +30° (le côté des butées dessinées : MCP jusqu'à 90,5°, extension −0,5°)
  déplace le bout de l'auriculaire de (u ; v ; w) = (−2,929 ; 0 ; **+5,541**) cm. Un doigt se fléchit vers la paume.
- **(c) le neutre du pouce**, mesuré sur la peau (FR3DV2-26 § 10.8, `pouce_neutre_palmaire_deg` = +23,8°) : le
  métacarpien du pouce au repos a la direction (0,725 ; −0,558 ; **+0,404**) — le pouce est devant le plan de la paume.

**+w = palmaire.** Le texte des § 1.1 et § 7 (« w palmaire ») est juste.

### 8.3 Le sens de rotation : un angle d'arche positif fléchit le métacarpien vers la paume

- `B5.rotation` est **directe** (règle de la main droite) : +90° autour de z amène x sur +y (0 ; 1 ; 0).
- À β = 0, l'axe d'arche est **+v**, le même vecteur que l'axe de flexion des doigts (`B5.transformations`, `k =
  r["v"]`), et le même signe : un angle d'arche positif tourne le métacarpien **dans le sens de la flexion des
  doigts** — la tête va vers +w (paume). Avec un repère indirect, une rotation directe d'angle +a autour de +v envoie u
  vers v × u = +w : le calcul à la main et le code disent la même chose.
- À β = 90°, l'axe est −u ; à a = +10°, la normale palmaire w devient (0 ; **−0,174** ; 0,985) : la face palmaire du
  rayon tourne **vers le pouce** (−v), et le bout de l'auriculaire fléchi à t = 60° gagne −1,06 cm en v. Le signe des
  angles de M2 à β = 90° est donc le sens qui sert l'opposition. Son nom anatomique (pronation ou supination de la
  source) n'est pas rapproché ici : la source n'est lue qu'en amplitude (§ 7.6).

### 8.4 Le cas de contrôle : la CMC 5 seule, 10° de flexion

β = 0, a = +10°, l'auriculaire au repos (t = 0), le pouce au neutre, rien d'autre ne bouge. Déplacement du **centre
du bout de l'auriculaire** (cm), et le même calcul à la main (rotation de 10° autour d'un axe ∥ v passant par le
centre de CMC ; L = distance du centre au bout le long de u : Δu = L (cos 10° − 1), Δv = 0, Δw = L sin 10°) :

| centre de CMC | L (cm) | Δu | Δv | Δw | à la main (Δu ; Δv ; Δw) |
|---|---|---|---|---|---|
| **Buchholz** (u = 1,309) | 13,5195 | **−0,205** | **0** | **+2,348** | −0,205 ; 0 ; +2,348 |
| barre (u = 5,743) | 9,0855 | −0,138 | 0 | +1,578 | −0,138 ; 0 ; +1,578 |

**Lecture** : 10° de flexion de la CMC 5 portent le bout de l'auriculaire de **2,35 cm vers la paume**, de 0,21 cm
vers le poignet, et de **rien vers le pouce**. Code et calcul à la main identiques au 1/1000 de cm.

**La même flexion posée sur l'opposition de M0** (× 1,0, Buchholz ; angles du pouce et du doigt de M0 gardés) : le
résidu (pouce − cible) passe de (+0,831 ; −2,805 ; −1,173) à (+2,086 ; −2,805 ; −2,145), soit **3,15 → 4,10 cm**. La
composante v ne bouge pas (l'axe de flexion n'a pas de composante qui mène vers le pouce) ; w s'aggrave parce que la
cible est **déjà plus palmaire que le pouce** (w 6,69 contre 5,52 cm) et que la flexion l'y enfonce davantage.

### 8.5 Ce que la vérification dit de M2

**Les trois conventions sont justes : la conclusion de M2 (« l'arche seule ne suffit pas ») est admise.** Aucun chiffre
de M2 n'est à redire. Les angles négatifs ne sont **pas** balayés : la vérification ne laisse pas de doute qui le
demande (consigne : diagnostic seulement, et seulement en cas de doute).

Ce qui réconcilie M2 et l'anatomie, en lecture : le manque principal de M0 est **en v** (−2,81 cm : le pouce n'arrive
pas au bord cubital), et une flexion autour d'un axe parallèle à v **ne produit aucun déplacement en v** (8.4). Elle
ne peut aider que par l'obliquité de l'axe (β > 0, la composante vers le pouce) — ce que M2 trouve (β ≥ 60°). Quant à
w, le manque est **du côté du pouce** : la cible est plus palmaire que lui, et l'abduction de CMC du pouce (celle qui
le porte devant la paume) est sur la borne haute de son domaine réduit (22,0°) dans les six cas de M0 et dans les
44 poses conformes de M2.

**La suite (pas dans cette session)** : l'audit des butées de la CMC du pouce contre leur source — les arcs du code
(flexion ±26,5°, abduction 27 / 18°, pronation 27°) comparés aux arcs publiés, **sans rien changer**.

---

## 9. `domaines` porte l'angle d'arche, avec sa marge (écart § 7.8, point 2)

**Le rouge d'abord** (commit `aba7717`) : `tests/test_main.py`, `TestDomaineArche`, quatre tests, écrits sur l'état
de `7c3e079` + § 8 et lancés avant tout code — `python -m unittest tests.test_main.TestDomaineArche` → **4 erreurs**
(`domaines() takes from 0 to 1 positional arguments but 2 were given` ; `module 'fr3d.checks.main' has no attribute
'MARGE_BUTEES_ARCHE_DEG'` ; `controle_pince_dans_butees() got an unexpected keyword argument 'butees_arche'` ; et
`mesure_arche.butees_requises` absent).

| test | ce qu'il exige |
|---|---|
| `test_domaines_porte_l_angle_d_arche` | `domaines(p, {"annulaire": 29, "auriculaire": 37})` porte `annulaire_arche` = (0 ; 29) et `auriculaire_arche` = (0 ; 37) ; sans butée d'arche, `domaines(p)` est **exactement** celui d'avant (aucune clé d'arche) |
| `test_marge_d_arche_appliquee_par_le_domaine` | `MARGE_BUTEES_ARCHE_DEG` = `MARGE_BUTEES_CMC_DEG` = 5° ; `bornes_arche` rend (5 ; 24) et (5 ; 32) — le domaine réduit de 5° de chaque côté, comme `bornes_pince` pour la CMC du pouce |
| `test_rouge_pose_d_arche_hors_butee` | une pose (`sol["arche_deg"]`) à 30° pour une butée de 37° passe ; à 38° elle échoue (`auriculaire_arche = 38.000° hors de [0.0 ; 37.0]° (butée haute)`) ; **sans butée d'arche, elle échoue aussi** (« aucune butée d'arche dans domaines ») — une arche ne passe jamais le contrôle en silence (§ 1.3) |
| `test_butee_requise_de_m2_vient_du_domaine` | sur `mesures_arche_m2.json` : β = 90°, il faut **29°** (CMC 4) et **37°** (CMC 5) ; par longueur (auriculaire) 37 / 33 / 29 ; à chaque longueur, le domaine réduit de la butée requise contient le plus petit angle conforme, celui de la butée − 1° n'en contient aucun ; β = 0 : aucune |

**Puis le code** (commit `84dedfe`, le vert : `python -m unittest tests.test_main.TestDomaineArche` → `Ran 4 tests …
OK`) :

- `fr3d/checks/main.py` : `domaines(p, butees_arche=None)` — l'angle d'arche `<d>_arche` de 0 (la main au repos, pas
  d'extension du métacarpien) à sa butée ; `MARGE_BUTEES_ARCHE_DEG` (= la marge de la CMC, décision 2) ;
  `bornes_arche(butees_arche, marge)` — le domaine de recherche réduit ; `angles_de_pose` déroule `pose["arche"]` ;
  `pose_pince` porte `sol["arche_deg"]` ; `controle_pince_dans_butees(..., butees_arche=None)` contrôle l'angle d'arche
  et nomme un angle d'arche sans butée. **Sans arche dans la pose et sans butée d'arche, tout est identique à
  avant** (les appelants actuels — `build.py`, `recalage_main.py`, `mesure_pince_*` — ne changent pas).
- `fr3d/checks/mesure_arche.py` : `butee_requise` / `butees_requises` et la commande `butees`. **La marge ajoutée à la
  main disparaît** : la butée requise est la plus petite butée (pas de 1°) dont `bornes_arche` contient un angle
  conforme de la série — le + 5° n'est écrit nulle part ailleurs que dans `MARGE_BUTEES_ARCHE_DEG`.

`python -m fr3d.checks.mesure_arche butees` → `fr3d/articulations/mesures_arche_butees.json` (< 1 s, lit M2, ne
résout rien). Butée requise aux trois longueurs (°), `—` : aucune :

| doigt | centre | β −10 à 50° | 60° | 70° | 80° | 90° |
|---|---|---|---|---|---|---|
| annulaire | Buchholz | — | — | 45 | 33 | **29** |
| annulaire | barre | — | 42 | 35 | 31 | **29** |
| auriculaire | Buchholz | — | — | 46 | 40 | **37** |
| auriculaire | barre | — | 47 | 41 | 39 | **37** |

**Les mêmes chiffres** que la colonne « il faut » du § 7.6, tous (la lecture à la main était juste ; elle est
maintenant un calcul du domaine). Rien d'autre ne change : la grille de M2, ses angles, ses artefacts, B5, ses
butées, les marqueurs.

**Contrôle d'ensemble** sur `84dedfe` + `a810b8b` : `python build.py --sans-blender` → **`SUCCÈS en 2219.7 s : 0
erreur(s)`**, `Ran 706 tests … OK (skipped=1, expected failures=2)` — les deux échecs attendus sont ceux des lignes 482
et 491 (B5 5 bis : « échec attendu, rattaché à FR3DV2-27 »), marqueurs inchangés.

**Ce que ce point ne fait pas** : il n'écrit **aucune butée d'arche** dans B5 (aucune n'a de source qui la justifie,
§ 7.6 et § 10) ; le domaine **accepte** une butée, il n'en choisit pas. `bornes_pince` garde ses 4 entrées (décision 1 :
l'arche couplée à `t`, pas une inconnue de plus) ; `resoudre_opposition` est inchangé.

---

## 10. La seconde source des CMC 4 et 5 : pas de source

**Ce qui était cherché** : l'orientation de l'**axe oblique** des CMC 4 et 5 (Buffi 2013, Fig. 3 — graphique, non
chiffrée, § 7.3) et des **amplitudes de pronation-supination** des CMC 4 et 5 autres que Buffi 2013 Table 1, pour
savoir si les β 60–90° de M2 ont un fondement publié. Détail dans `fr3d/articulations/sources_cmc4_cmc5.json`,
rubrique `seconde_source`.

**Réponse : pas de source.** Aucune valeur citable (auteur, année, tableau ou page) ne s'ajoute à Buffi 2013.

| candidat | ce qu'il mesure | lu | valeur citable |
|---|---|---|---|
| Shimawaki S, Koya D, Nakabayashi M, Yoshida K, Sugimoto H, Toishi M, « Influence of the Diameter of Grasped Spheres on the Rotation Angle and Axis of the Second to Fifth Carpometacarpal Joints », *J Med Biol Eng* 2019 ; 39(5) : 646–652, doi:10.1007/s40846-018-0448-0 | **l'axe** (hélicoïdal fini, CT, prises de sphères) des CMC 2 à 5 — exactement l'objet cherché | **référence seulement** (Crossref) : texte intégral refusé (Springer, page de connexion), aucun résumé dans Crossref, Europe PMC : 0 résultat | **aucune** |
| El-Shennawy et al., *J Hand Surg Am* 2001 ; 26(6) : 1030–1035 | les trois rotations des CMC 2 à 5 (cadavre) | résumé seulement (déjà écarté en M5) : l'axe de pronation-supination passe par la base du métacarpien (sauf CMC 3) ; ses amplitudes ne sont pas attribuables articulation par articulation | **aucune** |

Les chiffres de Shimawaki 2019 qui circulent dans les moteurs de recherche ne sont **pas recopiés** : ils n'ont pas
été lus à la source. Si le texte intégral devient lisible (accès institutionnel), c'est la lecture à faire en premier.

**Conséquence** : rien ne change. β 60–80° **reste sans source** ; β = 90° **reste au-delà de Buffi 2013 Table 1**
(CMC 4 : 29° requis contre 8,44° ; CMC 5 : 37° contre 27,30°). **Aucune butée d'arche n'est écrite**, ni dans B5, ni
en dette (refusé par Pepper).

---

## 11. Audit des butées de la CMC du pouce contre leur source (lecture seule, rien n'est corrigé)

**Ce qui est lu** : les butées du code, dans le code ; les arcs publiés, dans la source que le code cite. **Aucune butée,
aucune géométrie, aucun paramètre n'est modifié** : un écart se constate ; une correction demanderait la source et la
décision de Pepper.

**L'arc du code — où.** `fr3d/articulations/b5_main.py`, classe `Parametres` :

- `butees_cmc = (("flexion", 26.5), ("extension", 26.5), ("abduction", 27.0), ("adduction", 18.0))` (ligne 325) —
  **quatre bornes distinctes** depuis le neutre mesuré (`pouce_neutre_radial_deg` 37,6°, `pouce_neutre_palmaire_deg`
  23,8°), lues par `butee_cmc` et assemblées par `bornes_pouce` (ligne 1155) en deux domaines : flexion-extension
  **[−26,5 ; +26,5]°** (symétrique), abduction-adduction **[−18 ; +27]°** (asymétrique) ;
- `butee_pronation_deg = 27.0` (ligne 338) — la pronation **n'est pas un degré de liberté** : elle suit la loi
  `pronation_cmc` ψ = 0,5 φ + 0,5 α (`pronation_par_flexion`, `pronation_par_abduction`, lignes 331-332) ; `domaines`
  (`fr3d/checks/main.py`, ligne 653) la borne **symétriquement**, [−27 ; +27]° ; sur le domaine de la CMC la loi atteint
  **[−22,25 ; +26,75]°** (coins (−26,5 ; −18) et (+26,5 ; +27)) ;
- le solveur des oppositions cherche dans ces domaines **réduits de 5° de chaque côté** (`cm.bornes_pince`,
  `MARGE_BUTEES_CMC_DEG`) : flexion [−21,5 ; +21,5]°, abduction [−13 ; +22]° ; la pronation n'y est pas une inconnue.

**L'arc publié — la référence.** Le code et FR3DV2-26 § 10.2 / § 10.7 citent **Cooney WP, Lucca MJ, Chao EYS,
Linscheid RL, « The kinesiology of the thumb trapeziometacarpal joint », *J Bone Joint Surg Am* 1981 ; 63(9) :
1371–1381, doi:10.2106/00004623-198163090-00002, PMID 7320028**. Lu cette fois **dans le résumé** (Europe PMC, notice
PMID 7320028 ; le texte intégral n'a pas été lu) : les mouvements totaux moyens « were 53 degrees of flexion-extension,
42 degrees of abduction-adduction, and 17 degrees of axial rotation (pronation-supination) ». *Correction de
référence* : FR3DV2-26 § 10.7 disait « lien mort » ; la notice existe, sous le PMID 7320028 (le 7320027 voisin est un
autre article).

| degré de liberté | arc du code | arc publié | référence exacte | écart (code − source) |
|---|---|---|---|---|
| **flexion-extension** | **53°** = +26,5 / −26,5° (deux bornes, symétriques ; `butees_cmc` « flexion », « extension ») | **53°** (arc total moyen) | Cooney et al. 1981, *JBJS Am* 63(9):1371–1381, résumé, doi:10.2106/00004623-198163090-00002 | **0°** sur l'arc. Le partage 26,5 / 26,5 : **pas de source** (Cooney donne l'arc, pas sa répartition ; FR3DV2-26 § 10.2 : « choix de conception ») |
| **abduction-adduction** | **45°** = +27 / −18° (deux bornes distinctes ; « abduction », « adduction ») | **42°** (arc total moyen) | Cooney et al. 1981, même résumé | **+3°, le code est plus permissif**. La part 27 / 18 : **pas de source** (voir ci-dessous) |
| **pronation (rotation axiale)** | **54°** de domaine (±27°, `butee_pronation_deg`, une butée symétrique) ; **49°** atteints par la loi sur le domaine (−22,25 à +26,75°) | **17°** (arc total moyen, « axial rotation (pronation-supination) ») | Cooney et al. 1981, même résumé | **+37° sur le domaine, +32° sur ce que la loi atteint : le code est beaucoup plus permissif**. La borne 27° : **pas de source** — c'est le maximum de la loi sur les butées, arrondi (règle de FR3DV2-26 § 10.7, dette déjà nommée) |

**La répartition 27 / 18 — d'où elle vient.** **Elle n'est pas dans la source.** Cooney 1981 donne un arc total
(42°), pas sa répartition autour d'un repos ; le résumé ne contient aucune paire « abduction X / adduction Y ». Ce que
le résumé dit d'autre ne s'y rapporte pas : les axes de référence du trapèze sont alignés, par rapport au 3ᵉ
métacarpien, à des angles médians de « 48 degrees of flexion, 38 degrees of abduction, and 80 degrees of pronation »
(une orientation d'axes, pas une course). La répartition vient du **code**, par une règle fonctionnelle (FR3DV2-26
§ 10.10, recalculée au § 10.12) :

1. **arc 45°** = la borne haute de la plage **donnée par Pepper** (40–45°), pas Cooney (42°) — d'où les +3° ;
2. **27° = A₀ + 5°**, A₀ = 22° = la plus petite butée d'abduction entière où **la pince pouce-index** est face à face
   < 90° aux trois longueurs avec la loi de Crisco (21° donne 90,03° à × 0,9) ; + 5° = la marge de § 10.11 ;
3. **18° = 45 − 27**.

C'est donc un partage **calibré sur la pince de B5**, pas une mesure. FR3DV2-26 § 10.10 le disait déjà : « aucune
source lue ne place le repos du trapézo-métacarpien au milieu de sa course en abduction ».

**Ce que dit l'autre source citée par le code** (pour le signe de la loi, pas pour les butées) : Crisco JJ, Patel T,
Halilaj E, Moore DC, « The Envelope of Physiological Motion of the First Carpometacarpal Joint », *J Biomech Eng*
2015 ; 137(10) : 101002, doi:10.1115/1.4031117, PMID 26201612, PMC4574857. Son résumé ne donne **aucune amplitude en
degrés** (texte intégral non relu : Europe PMC répond 500). Il ne peut donc ni confirmer ni contredire un arc.

**Anomalie, en tête** : **la pronation est le seul degré de liberté où le code est très au-delà de la source** — 54°
de domaine (49° atteints) contre **17°** chez Cooney 1981, soit environ **3 fois** l'arc publié. L'abduction-adduction
dépasse de 3° (45 contre 42, la plage de Pepper) ; sa répartition 27 / 18 n'a **pas de source**. La flexion-extension
est **à l'arc publié**, partagée sans source.

---

## 12. La mesure combinée : l'arche à son maximum légitime, puis ce qui manque au pouce

### 12.1 Le cadre anatomique (Pepper, 2026-12-11)

La composante utile de la CMC 5 **n'est pas la flexion pure** : c'est **la rotation du métacarpien autour de son grand
axe**, qui tourne le plan de flexion de l'auriculaire **vers le pouce**. Dans la grille de M2, c'est le cas **β = 90°**
(axe d'arche −u, le long du métacarpien ; § 8.3 : à a > 0, la face palmaire du rayon tourne vers −v, le pouce). Le
§ 8 l'a démontré : une rotation autour d'un axe parallèle à v ne déplace rien en v, donc **l'arche en flexion seule ne
peut pas fournir** le manque principal, qui est en v.

**La source.** **Buffi JH, Crisco JJ, Murray WM, *J Biomech* 2013 ; 46(12) : 2104–2108,
doi:10.1016/j.jbiomech.2013.05.019, Table 1** (étendue de pronation-supination sur 7 postures, un sujet, in vivo) :
**8,44° pour la CMC 4, 27,30° pour la CMC 5**. **Buffi 2013 est la seule source pour les CMC 4 et 5** — aucune seconde
source n'a pu être lue à la source (§ 10 : Shimawaki 2019 derrière une connexion, El-Shennawy 2001 résumé seulement),
et aucune n'est cherchée ici. **L'arche reste utile, mais bornée à la source** : 8,44° et 27,30° sont ses butées, et
la marge de 5° (décision 2) est **comprise** dans ces chiffres — appliquée par le domaine (`cm.bornes_arche`), donc
par le solveur, pas ajoutée à la main.

### 12.2 La mesure

`python -m fr3d.checks.mesure_arche combinee --processus 12` → `fr3d/articulations/mesures_arche_combinee.json`
(≈ 5 min ; lecture seule, B5 inchangé ; même arche virtuelle et même solveur que M2, `cm.resoudre_opposition` tel
quel, marge CMC 5°). Pour chaque opposition (annulaire = CMC 4, auriculaire = CMC 5, l'arche posée sur le rayon du
doigt visé), aux trois longueurs :

- **angle d'arche posé** = la borne haute du domaine de recherche, `cm.bornes_arche({d: butée})` : **CMC 4 : 8,44 − 5 =
  3,44°** ; **CMC 5 : 27,30 − 5 = 22,30°** (centre Buchholz ; à β = 90° les deux centres donnent la même chose, § 7.6) ;
- **le résidu restant** (norme et vecteur pouce − cible dans le repère de la paume, § 8.1) et le face à face ;
- **le degré de liberté du pouce qui bloque** : à la pose rendue, chaque inconnue sur une borne de recherche, et la
  dérivée de la norme du résidu par rapport à elle (différence finie 10⁻³°, `lecture_kkt`). Une borne **bloque** si la
  pousser vers l'extérieur **baisse** le résidu — lecture au premier ordre, **aucune borne n'est déplacée** ;
- la pronation (couplée, pas une inconnue) : sa valeur et sa marge à ±27° ;
- **l'interpénétration, à part** (pièces posées avec l'arche, comme M3) : elle ne s'ajoute pas au résidu.

Contrôle du banc : les résidus tombent entre les points entiers de M2 à β = 90° (annulaire × 0,9 : M2 2,095 à 3°,
1,994 à 4° → **2,050** à 3,44° ; auriculaire × 1,0 : 0,601 à 22° → **0,595** à 22,30°). Deux passes, chiffres
identiques.

**Anomalie de domaine (constatée, pas corrigée).** Pour la CMC 4, la marge « de chaque côté » rend le domaine de
recherche **vide** : `bornes_arche({"annulaire": 8.44})` = **(5 ; 3,44)**, borne basse > borne haute. La borne basse
(0 + 5°) vient de ce que `domaines` met l'arche au repos à 0 et que `bornes_arche` réduit les deux côtés, comme pour la
CMC du pouce. Ici l'angle posé est la **borne haute** (le maximum, ce que la mesure demande) ; un solveur qui
chercherait l'arche dans ce domaine n'y trouverait **aucun angle**. Toute butée d'arche < 10° est dans ce cas. À
trancher par Pepper (marge du seul côté de la butée pour l'arche ?) — non touché.

### 12.3 Résultat : le résidu restant, l'arche à son maximum légitime

| doigt (CMC) | × | arche | **résidu restant** (cm) | vecteur (u ; v ; w) cm | face à face | rappel M0 (arche 0) | gain de l'arche |
|---|---|---|---|---|---|---|---|
| annulaire (CMC 4) | 0,9 | 3,44° | **2,050** | (−0,04 ; **−1,58** ; −1,30) | 81,7° | 2,394 | 0,34 |
| annulaire (CMC 4) | 1,0 | 3,44° | **1,948** | (+0,17 ; **−1,48** ; −1,25) | 81,8° | 2,293 | 0,34 |
| annulaire (CMC 4) | 1,1 | 3,44° | **1,847** | (+0,21 ; **−1,27** ; −1,32) | 81,3° | 2,223 | 0,38 |
| auriculaire (CMC 5) | 0,9 | 22,30° | **1,032** | (+0,03 ; **−0,94** ; −0,43) | 61,5° | 3,417 | 2,39 |
| auriculaire (CMC 5) | 1,0 | 22,30° | **0,595** | (+0,09 ; **−0,56** ; −0,17) | 64,1° | 3,152 | 2,56 |
| auriculaire (CMC 5) | 1,1 | 22,30° | **0,163** | (+0,09 ; −0,12 ; −0,06) | 65,5° | 2,895 | 2,73 |

**Aucune des six oppositions n'est atteinte.** Le face à face serait tenu (< 90° partout) : ce qui manque est la
**position**, surtout **en v (vers le bord cubital)** et en **−w** (vers le dos, côté annulaire).

**Le degré de liberté du pouce qui bloque — le même dans les six cas.** À la pose rendue :

| degré de liberté | valeur | borne de recherche | sur la borne | d‖résidu‖ / d° (cm / °) | bloque ? |
|---|---|---|---|---|---|
| **CMC flexion** | **21,5°** | [−21,5 ; +21,5]° (butée 26,5° − 5) | **haute** | **−0,064 à −0,099** | **oui** — le premier bloquant (pente la plus forte, dans les six cas) |
| **CMC abduction** | **22,0°** | [−13 ; +22]° (butée 27° − 5) | **haute** | **−0,015 à −0,059** | **oui** — le second |
| CMC pronation (couplée) | 21,75° (= 0,5 × 21,5 + 0,5 × 22) | domaine ±27° (pas une inconnue) | non (marge 5,25°) | — | **non** : elle n'est jamais sur sa borne ; elle suit φ et α |
| flexion du pouce (MCP + IP) | 33,3 à 44,7° | [0 ; 60,5]° | non | — | non |
| t du doigt visé | 45,9 à 50,1° | sous ses butées | non | — | non |

Détail par cas (pentes, valeurs) dans l'artefact, `resultats.<doigt>.<×>.maximum_legitime_marge_5.bornes_pouce`.
**Les deux bornes qui bloquent sont celles du domaine réduit de 5°** (21,5 et 22°) ; les butées anatomiques du code
(26,5 et 27°) sont 5° au-delà. Le pouce est **en flexion de CMC maximale (vers +v, à travers la paume) et en abduction
palmaire maximale** : il va le plus loin qu'il peut vers le bord cubital et devant la paume, et la cible est encore
plus loin.

**Interpénétration, à part** (ne corrige pas le résidu) : la seule pièce traversée reste la **plaque `paume`** —
`annulaire_mc / paume` (CMC 4) ; `auriculaire_mc / paume` et `auriculaire_mcp_pont / paume` (CMC 5), dans les six cas,
comme en M3. Aucune paire avec le pouce, le rayon voisin ou la MCP du majeur.

### 12.4 Lecture secondaire : l'arche à la butée source elle-même, sans la marge

Pour situer la marge (pas une proposition : la marge est une décision de Pepper) — arche à **8,44°** (CMC 4) et
**27,30°** (CMC 5) :

| doigt | × 0,9 | × 1,0 | × 1,1 |
|---|---|---|---|
| annulaire, 8,44° | 1,558 cm (flexion et abduction de CMC sur leurs bornes hautes) | 1,412 cm (idem) | 1,348 cm (idem) |
| auriculaire, 27,30° | 0,518 cm (idem) | **atteinte** (face 59,1° ; CMC 21,14 / 22,0°) | **atteinte** (face 58,4° ; CMC 14,98 / 22,0°) |

Même sans marge d'arche, **l'annulaire reste à 1,35–1,56 cm** : la CMC 4 de la source (8,44°) est loin des 29° que
M2 demande. L'auriculaire passerait à × 1,0 et × 1,1, pas à × 0,9.

### 12.5 Ce que ça chiffre, pour la décision de Pepper

- **Ce qui manque une fois l'arche à son maximum légitime** : **1,85 à 2,05 cm** pour l'annulaire, **0,16 à 1,03 cm**
  pour l'auriculaire. Le résidu ne tombe pas à zéro ; c'est le résultat.
- **Le pouce bloque sur deux bornes** : **flexion de CMC, borne haute** (21,5° = Cooney 26,5° − 5) d'abord, **abduction
  de CMC, borne haute** (22° = 27° − 5) ensuite. **Pas la pronation.**
- **Ce que l'audit (§ 11) dit de ces deux bornes** : la flexion-extension est **à l'arc de Cooney 1981** (53°), seule
  sa répartition symétrique est sans source ; l'abduction-adduction est **déjà 3° au-delà** de Cooney (45 contre 42) et
  sa part palmaire (27°) est **calibrée sur la pince**, pas sourcée. Le seul degré de liberté nettement plus permissif
  que la source — la **pronation** (54° contre 17°) — **n'est pas celui qui bloque**.
- Donc : **aucune révision de butée du pouce n'est justifiée par la source lue**. Élargir la flexion dépasserait l'arc
  publié ; élargir l'abduction creuserait un écart déjà existant. La seule voie sourcée qui reste ouverte est une
  **répartition** différente de l'arc de flexion-extension autour du neutre (plus de flexion, moins d'extension) — mais
  Cooney ne donne pas de répartition, donc elle n'a pas de source non plus.

### 12.6 Commits et tests

- `3ae1faa` (§ 11, l'audit) ; `3eac799` (§ 12 : `mesure_arche combinee`, l'artefact, `TestMesureCombinee`).
- `git diff --stat 3f15db9 HEAD -- fr3d/articulations/b5_main.py fr3d/checks/main.py fr3d/mesh` : **vide**. B5, ses
  butées, la MCP de l'auriculaire (0,87) et les marqueurs ne changent pas.
- `python -m unittest tests.test_main` → `Ran 66 tests in 703.111s — OK (expected failures=2)`. Les deux échecs attendus
  sont ceux des lignes 482 et 491, inchangés. `TestMesureCombinee` (3 tests) passe.
- `python -m unittest tests.test_empreinte_enveloppes` → `Ran 24 tests in 63.170s — OK`.
- Pas de build complet (consigne).

---

## 13. Correctifs : le domaine d'arche, les butées du pouce ramenées à la source, la répartition, la mesure refaite

### 13.1 Le domaine d'arche de la CMC 4 n'est plus vide

**Le défaut** (§ 12.2) : `bornes_arche` retirait la marge de 5° **des deux côtés** du domaine d'arche (0 ; butée). La
marge protège **la butée qu'on approche** ; le côté zéro est la main au repos (métacarpien sans arche), il n'a **pas de
butée à protéger**. Toute butée < 10° donnait un domaine inversé.

**Rouge** (`tests/test_main.py`, `TestDomaineArche.test_marge_du_seul_cote_de_la_butee`, générique : un rayon nommé
`"rayon"`, aucun doigt) avant le correctif :

```
>       self.assertEqual(cm.bornes_arche({"rayon": 8.44})["rayon"], (0.0, 8.44 - cm.MARGE_BUTEES_ARCHE_DEG))
E       AssertionError: Tuples differ: (5.0, 3.4399999999999995) != (0.0, 3.4399999999999995)
```

La borne réelle avant correction : **(5,0 ; 3,44)** — borne basse au-dessus de la borne haute.
`test_rouge_butee_sous_la_marge_refusee` : `AssertionError: ValueError not raised` (une butée de 4° rendait (5 ; −1)
en silence).

**Correctif** (`fr3d/checks/main.py`, `bornes_arche`) : la marge n'est retirée **que du côté de la butée** ; le côté
zéro reste à 0. **Vert** : CMC 4 (8,44°) → **(0 ; 3,44)** ; CMC 5 (27,30°) → **(0 ; 22,30)**, aucun domaine négatif ;
butée = marge (5°) → (0 ; 0), un seul angle, pas inversé. **Butée sous la marge** (< 5°) : le code **lève
`ValueError`** (« butée d'arche … sous la marge de 5° : domaine de recherche vide ») au lieu de rendre un domaine
inversé. `mesure_arche.butee_requise` commence donc sa grille à la marge (5°) ; l'artefact
`mesures_arche_butees.json` régénéré est **identique** (seul `b5_au_commit` change) : 29° / 37° à β = 90°, inchangé.

Tests mis à jour en conséquence (ils épinglaient le défaut) : `test_marge_d_arche_appliquee_par_le_domaine` attend
(0 ; 24) et (0 ; 32) ; `TestMesureCombinee.test_angles_poses_viennent_du_domaine_borne_a_la_source` attend (0 ; 3,44)
au lieu de « borne basse > borne haute ». **La borne haute ne change pas** : les angles posés de la mesure combinée
(3,44° et 22,30°) restent les mêmes.

### 13.2 Pronation et abduction ramenées à Cooney 1981

**Référence** (les deux valeurs) : Cooney WP, Lucca MJ, Chao EYS, Linscheid RL, « The kinesiology of the thumb
trapeziometacarpal joint », *J Bone Joint Surg Am* 1981 ; 63(9) : 1371-1381, doi:10.2106/00004623-198163090-00002,
PMID 7320028, résumé : « 53 degrees of flexion-extension, 42 degrees of abduction-adduction, and 17 degrees of axial
rotation (pronation-supination) ».

| valeur | avant | après | ce qui change dans `b5_main.Parametres` |
|---|---|---|---|
| arc d'abduction-adduction | 45° (27 / 18) | **42°** (27 / 15) | `butees_cmc` « adduction » 18 -> **15** ; abduction 27 inchangée (la règle de partage n'est pas touchée : 27 = A₀ + 5, l'adduction = l'arc − 27) |
| arc de pronation | 54° (±27) | **17°** (±8,5) | `butee_pronation_deg` 27 -> **8,5** (domaine symétrique de `domaines`, répartition sans source, § 13.3) |

**Tests rouges, un par valeur** (`TestButeesPouceCooney`) — sortie sur les valeurs d'avant (b5_main.py remis à
`e9c20ca` le temps du rouge) :

```
E       AssertionError: 45.0 != 42.0      test_arc_d_abduction_adduction_de_cooney
E       AssertionError: 54.0 != 17.0      test_arc_de_pronation_de_cooney
2 failed, 1 passed                         (test_arc_de_flexion_extension_de_cooney : 53°, verrou, déjà vert)
```

Verts sur les valeurs sourcées. Tests qui épinglaient les anciennes valeurs, mis à jour : `test_marge_lue_sur_la_pince_retenue`
(27 / 15), `test_partage_des_arcs_autour_du_neutre` (la règle « borne = max de la loi arrondi » du § 10.7 est
remplacée par l'arc de Cooney), `TestMesureCombinee.test_b5_inchange` (27 / 15, 8,5).

**Le coût, mesuré** : `python -m fr3d.checks.mesure_butees_source --processus 12` ->
`fr3d/articulations/mesures_butees_source.json` (68 s). Pince (index) et oppositions sans arche, trois longueurs,
solveur du code tel quel, « avant » (27 / 18, ±27) et « après » (B5.PARAMS) :

| pose | × | résidu avant -> après (cm) | CMC flexion / abduction | ψ (loi) | marge à la borne de ψ avant -> après | butées actives (domaine réduit) |
|---|---|---|---|---|---|---|
| pince (index) | 0,9 | 1e-6 -> 1e-6 | 16,664 / 22,0 (identiques) | **19,33°** | 7,67 -> **−10,83°** | abduction haute 22 (inchangé) |
| pince (index) | 1,0 | 1e-6 -> 1e-6 | 16,123 / 22,0 (identiques) | **19,06°** | 7,94 -> **−10,56°** | idem |
| pince (index) | 1,1 | 2e-6 -> 2e-6 | 15,523 / 22,0 (identiques) | **18,76°** | 8,24 -> **−10,26°** | idem |
| annulaire | 0,9 | 2,3937 -> 2,3945 | 21,5 / 22,0 | **21,75°** | 5,25 -> **−13,25°** | flexion haute 21,5, abduction haute 22 (inchangé) |
| annulaire | 1,0 | 2,2928 -> 2,2932 | 21,5 / 22,0 | **21,75°** | 5,25 -> **−13,25°** | idem |
| annulaire | 1,1 | 2,2227 -> 2,2103 | 21,5 / 22,0 | **21,75°** | 5,25 -> **−13,25°** | idem |
| auriculaire | 0,9 | 3,4169 -> 3,4158 | 21,5 / 22,0 | **21,75°** | 5,25 -> **−13,25°** | idem |
| auriculaire | 1,0 | 3,1521 -> 3,1543 | 21,5 / 22,0 | **21,75°** | 5,25 -> **−13,25°** | idem |
| auriculaire | 1,1 | 2,8953 -> 2,8973 | 21,5 / 22,0 | **21,75°** | 5,25 -> **−13,25°** | idem |

- **Abduction 42°** : **coût nul**. La pince est identique au millième (face 86,83 / 84,64 / 82,56°, marges CMC
  inchangées, 5,00° sur l'abduction) ; aucune pose n'approche l'adduction (marge 40 -> 37°). Les oppositions bougent de
  −0,012 à +0,002 cm : la borne basse d'abduction de recherche passe de −13 à −10°, ce qui déplace les **départs** du
  solveur (milieux des bornes) ; les CMC restent sur les mêmes bornes hautes. Aucune butée active nouvelle.
- **Pronation 17° : la pose ne bouge pas** (la pronation n'est pas une inconnue du solveur : ψ suit la loi), **mais
  les neuf poses sont hors de la butée sourcée**, de 10,3 à 13,3°. **ANOMALIE** : le coût n'est pas nul. La loi de
  couplage (ψ = 0,5 φ + 0,5 α, coefficients **sans source**, FR3DV2-26 § 10.7 / § 10.11) atteint 26,75° sur le domaine
  de la CMC et **18,8 à 21,8° aux poses** ; l'arc publié est 17° au total. « Jamais sur sa butée » était vrai à ±27°
  (marge 5,25 à 8,24°), plus à ±8,5°. Le contrôle `controle_pince_dans_butees` signale désormais
  `pouce_cmc_pronation = 19.332° hors de [-8.5 ; 8.5]° (butée haute)` **pour la pince elle-même**. Rien n'est absorbé :
  ni la loi, ni la borne, ni les tests qui le voient ne sont modifiés (§ 13.5).

### 13.3 La répartition des arcs autour du neutre : pas de source

**Cherché** : la position neutre du trapézo-métacarpien, ou la répartition flexion / extension, abduction / adduction,
pronation / supination autour d'elle.

- **Cooney et al. 1981** (*J Bone Joint Surg Am* 63(9) : 1371-1381, doi:10.2106/00004623-198163090-00002, PMID
  7320028) : **résumé lu** (Europe PMC). Il ne donne que les arcs totaux (53°, 42°, 17°). Les angles « 48° de flexion,
  38° d'abduction, 80° de pronation » sont l'**alignement des axes du trapèze par rapport au 3ᵉ métacarpien** (10
  cadavres), pas un point de départ des courses — la page ISB (isbweb.org/standards/wrist.html) l'appelle « neutral
  position », au sens du repère, pas de la course. Le texte intégral (et sa table des six positions fonctionnelles :
  repos, flexion, extension, abduction, pince, prise) **n'a pas pu être lu** : JBJS répond 402 (paywall), Semantic
  Scholar 403, la copie universitaire citée (uvic.ca) 404. **Si une répartition existe chez Cooney, elle est dans cette
  table, non lue.**
- **Halilaj et al. 2013** (*J Biomech* 46(5) : 1031-1034, PMC3594374) et **Wu et al. 2005** (recommandation ISB,
  *J Biomech* 38 : 981-992) : le neutre est **défini** comme la posture où les deux repères coïncident ; Halilaj ne
  reprend que les totaux de Cooney.
- **Crisco et al. 2015** (*J Hand Surg Am* 40(2) : 289-296, PMC4306611, texte lu) : arcs totaux seulement
  (flexion-extension 45°, abduction-adduction 42°), aucune position neutre. **Crisco et al. 2015** « Envelope »
  (*J Biomech Eng* 137(10) : 101002, PMC4574857, texte lu) : neutre standardisé par attelle, **sans angles**.
- **Goto, Cooney et al. 2014** (*Clin Orthop Relat Res* 472(4) : 1106-1113, PMC3940763) : incréments mesurés depuis la
  pince clé, pas des butées.
- **White et al. 2018** (*J Hand Ther* 31(3) : 390-397, doi:10.1016/j.jht.2017.02.011, résumé) : goniométrie passive,
  « 21.7 ± 6.8 degrees of flexion, 19.5 ± 5.7 degrees of extension » — **zéro non défini dans le résumé**, arc total
  41° (≠ 53° de Cooney), pas d'adduction ni de rotation. **Pas retenu** : on ne peut pas reporter sa répartition sur le
  neutre mesuré de B5 sans savoir d'où il compte.

**Réponse : pas de source**, pour les trois répartitions. Rien n'est déplacé :

| degré de liberté | arc (source) | répartition dans le code | statut de la répartition |
|---|---|---|---|
| flexion-extension | 53° (Cooney) | ±26,5° (symétrique) | **pas de source** — inchangée |
| abduction-adduction | 42° (Cooney, § 13.2) | 27° / 15° (27 = A₀ + 5, calibré sur la pince ; 15 = le reste) | **pas de source** — règle inchangée |
| pronation-supination | 17° (Cooney, § 13.2) | ±8,5° (symétrique, le domaine du code est symétrique) | **pas de source** |

### 13.4 La mesure combinée refaite (après § 13.1 à § 13.3 seulement)

`python -m fr3d.checks.mesure_arche combinee --processus 12` -> `fr3d/articulations/mesures_arche_combinee.json`
(49 s, au commit `2d98864`) : même script, même solveur, β = 90°, arche à la source **marge comprise** — domaine de
recherche CMC 4 **(0 ; 3,44)**, CMC 5 **(0 ; 22,30)** (§ 13.1 ; la borne haute, l'angle posé, n'a pas changé) ; pouce :
butées du § 13.2 (abduction [−10 ; +22]° de recherche au lieu de [−13 ; +22]°, pronation ±8,5°).

| doigt (CMC) | × | arche | **résidu restant** (cm) | § 12.3 | vecteur (u ; v ; w) cm | face à face | **DDL qui bloque** (borne, pente cm/°) |
|---|---|---|---|---|---|---|---|
| annulaire (CMC 4) | 0,9 | 3,44° | **2,052** | 2,050 | (+0,03 ; −1,61 ; −1,27) | 81,7° | **flexion de CMC, borne haute 21,5°** (−0,066) ; puis abduction, borne haute 22° (−0,033) |
| annulaire (CMC 4) | 1,0 | 3,44° | **1,935** | 1,948 | (+0,08 ; −1,40 ; −1,33) | 81,5° | **flexion de CMC, 21,5°** (−0,067) ; puis abduction, 22° (−0,044) |
| annulaire (CMC 4) | 1,1 | 3,44° | **1,842** | 1,847 | (+0,12 ; −1,20 ; −1,39) | 81,3° | **flexion de CMC, 21,5°** (−0,064) ; puis abduction, 22° (−0,057) |
| auriculaire (CMC 5) | 0,9 | 22,30° | **1,031** | 1,032 | (+0,02 ; −0,92 ; −0,46) | 61,3° | **flexion de CMC, 21,5°** (−0,071) ; puis abduction, 22° (−0,015) |
| auriculaire (CMC 5) | 1,0 | 22,30° | **0,594** | 0,595 | (+0,10 ; −0,56 ; −0,17) | 64,1° | **flexion de CMC, 21,5°** (−0,098) ; puis abduction, 22° (−0,020) |
| auriculaire (CMC 5) | 1,1 | 22,30° | **0,163** | 0,163 | (+0,09 ; −0,12 ; −0,06) | 65,5° | **flexion de CMC, 21,5°** (−0,092) ; puis abduction, 22° (−0,047) |

- **Annulaire : 1,84 à 2,05 cm restent**, bloqué d'abord par la **flexion de CMC sur sa borne haute de recherche
  (21,5° = 26,5 − 5)**, ensuite par l'abduction (22° = 27 − 5). Le manque est en **−v et −w** (position) ; le face à
  face (81°) est tenu.
- **Auriculaire : rien n'a régressé** (écarts ≤ 0,013 cm, venus des départs du solveur, § 13.2) : 0,16 à 1,03 cm, mêmes
  bornes bloquantes.
- **Pronation** : ψ = 21,75° dans les six cas, **13,25° au-delà** de la borne sourcée ±8,5° ; elle n'est pas une
  inconnue, donc pas un bloquant au sens de `lecture_kkt` — mais la pose est hors butée.
- Lecture secondaire (arche à la butée source, sans marge) : annulaire 1,546 / 1,409 / 1,306 cm ; auriculaire 0,515 cm
  à × 0,9, **exacte** à × 1,0 et × 1,1 (face 59,1° / 58,4°) — **mais ces deux poses exactes ont ψ = 21,57° et 18,49°,
  hors de ±8,5°** : elles ne passent plus le contrôle des butées (`manquements_hors_interpenetration`).
- Interpénétration, à part : inchangée (la plaque `paume` seule).

Pas de conclusion sur l'annulaire ici (consigne) : le chiffre est publié.

### 13.5 Ce que la pronation sourcée casse dans les tests (constaté, pas absorbé)

`python -m pytest -q tests/test_main.py` au commit `2d98864` -> **`2 failed, 67 passed, 2 xfailed in 584.94s`**. Les
deux échecs attendus (lignes 482 et 491) restent en échec attendu ; **deux échecs nouveaux**, tous deux la pronation :

- `TestPoingPince.test_pince_dans_les_butees` (ligne 239) : `['pouce_cmc_pronation = 19.332° hors de [-8.5 ; 8.5]°
  (butée haute)'] != []` à × 0,9 — **la pince n'est plus dans ses butées**. (L'assertion d'interpénétration qui suit,
  ligne 240, n'est plus atteinte ; la pose étant identique au millième, elle n'a pas de raison de changer.)
- `TestPronation.test_borne_atteinte_dans_les_butees` (ligne 267) : `26.75 not less than or equal to 8.500000001` —
  **la loi de couplage sort de sa borne** sur le domaine de la CMC.

**Non modifiés, volontairement** : ni la loi (kf, ka), ni la borne, ni ces deux tests, ni aucun marqueur. Ils
montrent l'incompatibilité : avec les coefficients actuels (non sourcés), ψ = 17° est atteint dès φ + α = 34°, et la
pince elle-même demande φ + α ≈ 37-39°. Même effet attendu au build : `build.py` (B5 5) signale `pronation max 26.75° >
borne 8.5°` (non lancé : consigne « pas de build complet »).

### 13.6 Commits et tests

- `e9c20ca` (§ 13.1) ; `2d98864` (§ 13.2-13.3, `mesure_butees_source`) ; le commit de ce paragraphe (§ 13.4-13.6,
  `mesures_arche_combinee.json` refait).
- `python -m pytest -q tests/test_main.py` -> `2 failed, 67 passed, 2 xfailed` (§ 13.5) ; après la mesure combinée
  refaite, `-k "TestMesureCombinee or TestDomaineArche or TestButeesPouceCooney or test_partage or test_marge_lue"` ->
  `14 passed`.
- `python -m pytest -q tests/test_empreinte_enveloppes.py` -> `24 passed in 63.19s`.
- Non touchés : géométrie d'arche, enveloppes, `mesures_b5.json`, MCP de l'auriculaire (0,87), pince, marge 0,21 cm,
  jeu 0,03 cm, plancher 0,10 cm, marqueurs 482 / 491. Pas de build complet.

---

## 14. Les axes de la CMC du pouce : ceux du code, ceux de Hollister, et la loi de couplage

*Cadre (Pepper, 2026-12-11) : la loi de couplage ψ = 0,5 φ + 0,5 α est **inventée** ; l'arc de 17° (Cooney 1981) est
**publié** et reste. Sur une vraie trapézo-métacarpienne, la pronation pendant l'opposition vient en grande partie de
l'obliquité des axes de flexion et d'abduction. Ni la loi ni la borne ne sont touchées ici ; les deux tests qui la
voient (`test_pince_dans_les_butees`, `test_borne_atteinte_dans_les_butees`) restent rouges, marqués « échec
attendu », sauf si la règle du § 14.5 les fait passer au vert.*

### 14.1 Les trois axes du code, dans le repère de la main

**Anomalie, en tête : l'axe de flexion-extension du code EST l'axe du repère de la paume** — `fe = −w`, la normale à
la paume, exactement (`fe_egal_moins_w` = vrai). L'axe d'abduction-adduction n'est oblique que de 10° : il est
construit à partir de `fe` (tourné de −100° au lieu de −90° autour de la normale commune), donc dans le plan
perpendiculaire à cette normale, qui est elle-même **dans le plan de la paume**. Ce ne sont **pas** des axes obliques
lus dans la source : c'est le couple orthogonal du § 10.8 de FR3DV2-26, dont seule la torsion relative (80° entre les
deux droites) et le décalage (1,03 cm) viennent de Santos & Valero-Cuevas 2006 (lecture de Hollister). L'orientation
de l'axe FE dans la main était déjà notée **dette** (FR3DV2-26 § 10.9, tableau « Les deux axes retenus » : « β = 13,6 ±
16,5° de Hollister (lu chez Santos) non utilisé, sa ligne de référence n'est pas lisible »).

Lecture : `python -m fr3d.checks.axes_cmc_pouce` (nouveau, lecture seule). Repère de la main gauche de B5 : u vers le
bout des doigts, v côté cubital (radial = −v), w palmaire. **Axe du 2ᵉ métacarpien** : la barre `index_mc`, le long
de u, en v = −2,625 cm, w = 0. Valeurs à × 1,0 (les directions ne dépendent pas de la longueur ; les positions la
suivent, × 0,9 et × 1,1 dans la sortie).

| axe | direction (u ; v ; w) | angle avec le 2ᵉ métacarpien | position relative au 2ᵉ métacarpien | construction dans le code |
|---|---|---|---|---|
| **flexion-extension** (fixe, « dans le trapèze ») | **(0 ; 0 ; −1)** | **90,0°** (perpendiculaire) ; 0° avec la normale à la paume | passe par P_fe = (2,15 ; −3,36 ; 1,23) cm : **0,73 cm radial**, parallèle à w (l'axe traverse la paume du dos vers la face palmaire) | `axes_cmc` : `fe = −w`, **posé**, sans source (dette FR3DV2-26 § 10.9) ; P_fe = P_aa − 0,238 L_mc · n |
| **abduction-adduction** (au neutre, « dans la base du métacarpien ») | **(0,601 ; 0,780 ; 0,174)** | **53,1°** ; inclinée de **10,0°** hors du plan de la paume (vers +w) ; sa projection dans la paume pointe distal-cubital (52,4° de u vers +v) | passe par P_aa = (3,01 ; −4,02 ; 1,23) cm : **1,39 cm radial, 1,23 cm palmaire** | `aa = R(n, −100°) fe`, n = composante de t_neutre ⟂ fe (dans le plan de la paume, (0,792 ; −0,610 ; 0)) ; −100° = Santos 2006 tableau II (≈ −80°, converti, FR3DV2-26 § 10.9) ; P_aa sur l'axe du métacarpien à 0,125 L_mc de C |
| **pronation** (axe propre du métacarpien au neutre) | **(0,725 ; −0,558 ; 0,404)** | **43,5°** ; 23,8° hors du plan de la paume (abduction palmaire du neutre), 37,6° de u vers −v dans la paume (abduction radiale du neutre) | passe par C = (2,6 ; −3,7 ; 1,0) cm : **1,08 cm radial, 1,00 cm palmaire** | `t_neutre` : le neutre mesuré sur la silhouette (37,6° / 23,8°, FR3DV2-26 § 10.8) ; la loi `pronation_cmc` tourne autour de cet axe par C |

Entre les axes : FE / AA **100°** (80° entre les droites) ; AA / métacarpien **86,0°** ; FE / métacarpien **66,2°** ;
distance entre les droites FE et AA **1,09 cm** (0,98 / 1,19 cm à × 0,9 / × 1,1).

**Réponse à la question centrale.** Les axes du code sont **ceux du repère de la paume**, à 10° près pour l'AA :
FE est la normale à la paume ; AA est l'axe « radio-cubital » de la paume tourné de 10° autour de la projection du
métacarpien. Ils **ne sont pas orthogonaux entre eux** (100°) et **ne se coupent pas** (1,09 cm) — ce qui vient de
Santos — mais **leur orientation dans la main n'est lue nulle part**. Conséquence mesurée au § 14.3 : ils ne produisent
presque **aucune rotation conjointe** (−1,0° au plus, et dans le sens de la supination).

### 14.2 La comparaison à la source

**Ce qui a été lu** (pages ouvertes le 2026-12-11, citations vérifiées une seconde fois sur la page) :

- **Hollister A, Buford WL, Myers LM, Giurintano DJ, Novick A, « The axes of rotation of the thumb carpometacarpal
  joint », *J Orthop Res* 1992 ; 10(3) : 454-460, doi:10.1002/jor.1100100319, PMID 1569508 — résumé seulement**
  (Europe PMC) : « The flexion-extension axis is located in the trapezium and the abduction-adduction axis is in the
  first metacarpal. These axes are fixed, are not perpendicular to each other or to the bones, and do not intersect. »
  **Aucun angle dans le résumé.** Texte intégral : Wiley 403. Santos & Valero-Cuevas 2006 (tableaux I et II, lus au
  § 10.9 de FR3DV2-26) donne des **projections 2-D** de Hollister (FE β = 13,6 ± 16,5° ; AA α = 83,6 ± 14,2°, β = 78,3
  ± 12,9°) dont **la ligne et la vue de référence ne sont pas lisibles** ; Giurintano 1995 : 404.
- **Crisco JJ et al., *J Hand Surg Am* 2015 ; 40(2) : 289-296, doi:10.1016/j.jhsa.2014.10.062, PMC4306611 — texte lu**,
  Discussion : « Hollister et al. reported an angle of 73 (or 107°) ± 8 ° between the axes ». Ses propres axes in vivo
  (pas ceux de Hollister), repère **du trapèze** (« the positive x-axis was volar, the positive y-axis was proximal,
  and the positive z-axis was radial ») : FE « oriented 63° (SD: 13°, CI: 4°) radial to the dorsal (-X) coordinate axis
  and elevated a mean of 21° … in the proximal direction » ; AA « oriented a mean of 4° (SD: 11°, CI: 3°) from the
  volar (X) coordinate axis in the ulnar direction, and … elevated a mean of 25° … from the trapezial articular plane in
  a distal direction » ; angle entre les axes 124° (SD 19°).
- **Cooney et al. 1981** (*J Bone Joint Surg Am* 63(9) : 1371-1381, doi:10.2106/00004623-198163090-00002, PMID
  7320028 — résumé seulement) : « the reference axes of the trapezium were aligned at median angles of 48 degrees of
  flexion, 38 degrees of abduction, and 80 degrees of pronation » par rapport au 3ᵉ métacarpien. **La séquence des
  angles n'est pas dans le résumé** (texte intégral : 402).

**Ce qui manque pour placer un axe publié dans le repère de la main** : Hollister donne ses axes par rapport au trapèze
et au 1ᵉʳ métacarpien, dans des vues non lisibles ; Crisco par rapport au trapèze ; le passage trapèze -> main
(Cooney 48 / 38 / 80°) n'a pas de séquence lisible. **Aucune des trois directions ne peut être écrite en (u ; v ; w)
sans inventer une convention.** Elle n'est donc pas écrite.

| axe | code (repère de la main) | valeur publiée | référence exacte | écart (code − source), sens |
|---|---|---|---|---|
| **flexion-extension** : direction | −w (normale à la paume) ; 90° du 2ᵉ métacarpien | **pas de source** dans le repère de la main. Hollister : « not perpendicular … to the bones », sans angle lisible ; Crisco (pas Hollister) : 63° radial à −X, 21° proximal, repère du trapèze | Hollister 1992, résumé ; Crisco 2015 *JHSA*, Results | **non chiffrable** (pas de passage trapèze -> main) |
| **abduction-adduction** : direction | (0,601 ; 0,780 ; 0,174) ; 53,1° du 2ᵉ métacarpien | **pas de source** dans le repère de la main. Crisco (pas Hollister) : 4° cubital de +X, 25° distal, repère du trapèze | idem | **non chiffrable** |
| angle entre FE et AA | **100°** (80° entre les droites) | **73° (ou 107°) ± 8°** | Hollister 1992, lu chez Crisco 2015 *JHSA*, Discussion | **+7° / −27°** selon l'orientation (100 − 107 = −7° : le code est 7° plus près de l'orthogonal que Hollister ; entre droites 80 contre 73 : +7°). Le −80° de Santos (tableau II) est une reconstruction, pas Hollister |
| distance entre les axes | 1,09 cm (× 1,0 ; 0,238 L_mc) | **pas de source lue chez Hollister** ; Santos 2006 tableau II : ≈ 1,26 cm pour L_mc 5,29 cm (reconstruction de Santos) | Santos & Valero-Cuevas 2006 | 0 en relatif (mis à l'échelle) |
| **pronation** : axe | axe propre du métacarpien (t_neutre) | axe propre du 1ᵉʳ métacarpien (rotation axiale de Cooney) — **arc 17°** | Cooney 1981, résumé | axe : même définition ; arc : la loi en atteint 26,75° (§ 13.2) |

### 14.3 La rotation conjointe des neuf poses, et les 17° de Cooney

**Les axes de Hollister 1992 seuls : pas de source** — ils ne peuvent pas être posés dans la main (§ 14.2). Ce qui est
mesuré, faute de mieux : **les axes du code seuls** (torsion et décalage de Santos/Hollister, FE posé sur −w), loi de
couplage coupée. Lecture : `fr3d.checks.axes_cmc_pouce.rotation_conjointe` — la pose est relue avec les axes du repère
de la paume (FR3DV2-26 § 10.8, orthogonaux et concourants) qui amènent le métacarpien sur la même direction ; le reste
est une rotation autour de l'axe propre du métacarpien, signée comme la pronation du code (> 0 : pulpe vers les
doigts). Dans le modèle orthogonal, cette lecture redonne exactement ψ : **c'est la quantité que la loi remplace**.
Colonne « swing-twist » : la torsion d'une décomposition « balancement minimal puis torsion », sans repère de
référence (pour information : elle vaut déjà −9 à −13° pour des axes orthogonaux, effet de Codman, pas une obliquité).

| pose | × | CMC φ / α (§ 13.2) | **conjointe des axes du code** (Cardan) | swing-twist (axes du code) | swing-twist (axes orthogonaux) | ψ de la loi |
|---|---|---|---|---|---|---|
| pince (index) | 0,9 | 16,664 / 22,0 | **−1,02°** | −8,10° | −9,73° | 19,33° |
| pince (index) | 1,0 | 16,123 / 22,0 | **−1,02°** | −7,78° | −9,42° | 19,06° |
| pince (index) | 1,1 | 15,523 / 22,0 | **−1,02°** | −7,43° | −9,06° | 18,76° |
| annulaire | 0,9 / 1,0 / 1,1 | 21,5 / 22,0 | **−1,02°** | −10,93° | −12,60° | 21,75° |
| auriculaire | 0,9 / 1,0 / 1,1 | 21,5 / 22,0 | **−1,02°** | −10,93° | −12,60° | 21,75° |

Sans la loi, les poses sont re-résolues (§ 14.4) : pince φ = −0,34 / −2,08 / −3,67°, α = 22° -> conjointe **−1,02°** ;
oppositions −1,02° (cas 1), −0,16 à −1,02° (cas 3). **Elle ne dépend que de α** (FE est l'axe de Cardan lui-même) :
−0,18° à α = 10°, −1,02° à α = 22°.

**Comparaison aux 17° de Cooney : l'ordre de grandeur ne tombe pas.** Les axes du code produisent **−1°** (6 % de
l'arc, et dans le sens de la supination), là où la loi met +19 à +22°. L'ordre de grandeur publié d'une rotation
conjointe existe, mais pas chez Hollister : **Crisco 2015 *JHSA*** (Results) — « the 45° of Ex-Fl range of motion was
associated with approximately 16° of internal rotation » et « the 42° of Ab-Ad range of motion was associated with
approximately 18° of external rotation » ; c'est le même ordre que les 17° de Cooney, et **le signe est opposé entre
flexion et abduction** (la loi du code les met tous deux en pronation). « Internal rotation » n'est pas défini comme
pronation dans la page : l'identification n'est pas écrite ici.

**Comment Cooney mesure ses 17°** (résumé, seule partie lisible) : radiographies biplanes, marqueurs métalliques en T,
porte-cassette spécial ; in vivo, les mouvements sont « determined as motions of the first metacarpal with reference
to the third metacarpal » — **repère : le 3ᵉ métacarpien**, pas le trapèze ; « average total motions » : **un arc
total**. **Rotation propre ou rotation conjointe : pas de source** (le résumé ne le dit pas ; la séquence d'angles non
plus ; texte intégral 402). Pour situer (pas une réponse) : Cheema et al. 2006 (*J Hand Surg Am* 31(1) : 76-79,
PMID 16443108, résumé), rotation du 1ᵉʳ métacarpien mesurée au scanner contre une ligne des 2ᵉ et 3ᵉ métacarpiens :
repos 74 ± 10°, opposition à l'index 100 ± 7°, à l'auriculaire 110 ± 7° — 26 à 36° depuis le repos, deux fois l'arc de
Cooney : ce qui laisse penser que les 17° ne sont pas la rotation totale dans le repère de la main, sans le prouver.

### 14.4 Les trois cas, sur les deux oppositions

`python -m fr3d.checks.mesure_axes_publies --processus 6` (cas 2 ; le cas 1 et le cas 3 exigent des axes publiés,
`AXES_PUBLIES` est vide : **pas de source**, rien n'est inventé) -> `fr3d/articulations/mesures_axes_publies.json`.
Lecture de contrôle à la place des cas 1 et 3 : `--axes-du-code` (les axes **du code**, loi coupée) ->
`fr3d/articulations/mesures_axes_du_code_loi_coupee.json` (49 s). Solveur du code tel quel (marge CMC 5°), lecture des
bornes `mesure_arche.lecture_kkt`. Arche : β = 90°, borne haute du domaine (Buffi 2013, marge comprise) : CMC 4
3,44°, CMC 5 22,30°.

| cas | doigt | × | **résidu** (cm) | face à face | DDL du pouce qui bloque (borne, pente cm/°) | rotation axiale (axes + loi) |
|---|---|---|---|---|---|---|
| **1. axes publiés seuls** | annulaire, auriculaire | — | **pas de source** (axes non plaçables dans la main, § 14.2) | — | — | — |
| 1′. axes **du code**, loi coupée, sans arche | annulaire | 0,9 | **1,557** | 103,3° | flexion CMC haute 21,5° (−0,078) ; abduction haute 22° (−0,042) | −1,02° |
| | annulaire | 1,0 | **1,254** | 102,0° | flexion 21,5° (−0,090) ; abduction 22° (−0,053) | −1,02° |
| | annulaire | 1,1 | **0,969** | 100,6° | flexion 21,5° (−0,101) ; abduction 22° (−0,065) | −1,02° |
| | auriculaire | 0,9 | **3,079** | 104,2° | flexion 21,5° (−0,071) ; abduction 22° (−0,018) | −1,02° |
| | auriculaire | 1,0 | **2,705** | 106,4° | flexion 21,5° (−0,081) ; abduction 22° (−0,023) | −1,02° |
| | auriculaire | 1,1 | **2,343** | 116,8° | flexion 21,5° (−0,071) ; abduction 22° (−0,022) | −1,02° |
| **2. arche seule** (axes et loi actuels) | annulaire (CMC 4, 3,44°) | 0,9 | **2,052** | 81,7° | flexion 21,5° (−0,066) ; abduction 22° (−0,033) | +20,73° (**hors ±8,5**) |
| | annulaire | 1,0 | **1,935** | 81,5° | flexion 21,5° (−0,067) ; abduction 22° (−0,044) | +20,73° (hors) |
| | annulaire | 1,1 | **1,842** | 81,3° | flexion 21,5° (−0,064) ; abduction 22° (−0,057) | +20,73° (hors) |
| | auriculaire (CMC 5, 22,30°) | 0,9 | **1,031** | 61,3° | flexion 21,5° (−0,071) ; abduction 22° (−0,015) | +20,73° (hors) |
| | auriculaire | 1,0 | **0,594** | 64,1° | flexion 21,5° (−0,098) ; abduction 22° (−0,020) | +20,73° (hors) |
| | auriculaire | 1,1 | **0,163** | 65,5° | flexion 21,5° (−0,092) ; abduction 22° (−0,047) | +20,73° (hors) |
| **3. les deux** | annulaire, auriculaire | — | **pas de source** (cas 1) | — | — | — |
| 3′. axes du code, loi coupée, avec arche | annulaire (3,44°) | 0,9 | **1,206** | 100,8° | flexion 21,5° (−0,078) ; abduction 22° (−0,045) | −1,02° |
| | annulaire | 1,0 | **0,885** | 99,6° | flexion 21,5° (−0,086) ; abduction 22° (−0,055) | −1,02° |
| | annulaire | 1,1 | **0,592** | 98,4° | flexion 21,5° (−0,092) ; abduction 22° (−0,072) | −1,02° |
| | auriculaire (22,30°) | 0,9 | **0,876** | 91,6° | flexion 21,5° (−0,074) seule (abduction 16,2°, libre) | −0,51° |
| | auriculaire | 1,0 | **0,298** | 95,2° | flexion 21,5° (−0,074) seule (abduction 17,9°) | −0,63° |
| | auriculaire | 1,1 | **0,000 (exacte)** | 88,4° | aucun (φ 21,08°, α 9,57°) | −0,16° |

Le cas 2 reproduit le § 13.4 au millième (même banc). La « rotation axiale » est la conjointe des axes (−1,02°) plus ψ.
Lecture : couper la loi **rapproche** le pouce de la cible en position (annulaire 0,97-1,56 cm contre 2,21-2,39 cm sans
arche au § 13.2) mais le met **de côté** (face à face 98-117°, au-delà de 90°) : sans pronation, la pulpe ne se tourne
pas vers l'annulaire ni l'auriculaire. Le DDL qui bloque reste **la flexion de CMC sur sa borne haute de recherche
(21,5° = 26,5 − 5)**, puis l'abduction (22° = 27 − 5).

### 14.5 La règle de décision

**La pince (index), lecture de contrôle (axes du code, loi coupée)** : exacte aux trois longueurs (résidu 1e-6 cm),
face à face **81,8 / 79,3 / 77,1°**, CMC φ = −0,34 / −2,08 / −3,67°, α = 22,0° (marge 5,00° à l'abduction), rotation
conjointe **−1,02°** (dans ±8,5°), `controle_pince_dans_butees` vide. Elle tient **parce que l'orientation axiale
estimée du métacarpien (19,1°, lue sur la pulpe du maillage, FR3DV2-26 § 10.9) tourne déjà la pulpe vers l'index** —
pas parce que les axes produisent une pronation (ils n'en produisent pas : −1°).

**Application de la règle : la condition n'est pas remplie, et je ne décide pas.** La règle demande « la pince tient
avec **les axes publiés** » : les axes publiés **ne peuvent pas être posés** dans la main (§ 14.2 : orientation de FE et
de AA par rapport à la main = pas de source ; seul l'angle entre eux, 73 / 107 ± 8°, est lu). Les axes du code ne sont
pas les axes publiés (FE = la normale à la paume, posée). Donc :

- **la loi reste** (non touchée), **la borne reste** (8,5°) ;
- **les deux tests restent rouges, marqués « échec attendu »** — « loi de couplage sans source, remplacée par les axes
  publiés » (`test_pince_dans_les_butees`, `test_borne_atteinte_dans_les_butees`) ; ils n'étaient pas marqués au
  § 13.5 (2 failed), ils le sont maintenant (2 xfailed) ;
- on ne revient pas à la loi.

**L'écart et le DDL qui bloque** : pour la pince, **rien ne bloque** une fois la loi coupée (lecture de contrôle) ;
l'écart à la règle est **de source**, pas de mesure — l'orientation des axes de Hollister dans la main. Pour les
oppositions : 0,59 à 3,08 cm (cas 1′ / 3′), bloquées par la **flexion de CMC, borne haute 21,5°**, et toutes de côté
(face 88-117°) sauf l'auriculaire × 1,1 avec arche.

### 14.6 Ce que Pepper doit trancher

1. **Les axes du code ne sont pas ceux de Hollister dans la main** (FE = −w, posé). Aucune source lisible ne donne
   leur orientation dans la main ; la seule orientation publiée lisible est celle de **Crisco 2015** (repère du
   trapèze), qui demanderait un passage trapèze -> main (Cooney 48 / 38 / 80°, séquence non lisible). Chercher le texte
   de Hollister 1992 (ou de Cooney 1981) par un autre accès, ou accepter Crisco 2015 comme source des axes ?
2. **La pince tient sans la loi, avec les axes du code** (lecture de contrôle, § 14.5) : grâce à l'orientation axiale
   estimée (19,1°, mesurée sur le maillage, pas publiée). Est-ce suffisant pour retirer la loi, alors que la règle
   exigeait des axes publiés ?
3. **Le signe de la loi contre Crisco 2015** : flexion -> « internal rotation » (≈ 16° pour 45°), abduction -> « external
   rotation » (≈ 18° pour 42°) ; la loi met les deux en pronation. Pas de changement ici (on ne revient pas à la loi) —
   signalé seulement.
4. **Les oppositions sans la loi sont de côté** (98-117°) : la pronation qui manque pour elles n'est fournie ni par les
   axes du code, ni par l'orientation axiale constante.

Sensibilité, pour situer (pas un choix : aucun axe n'est déplacé) : incliner FE de −w de 30 à 45° vers le distal (+u)
donnerait +9 à +20° de conjointe (φ / α = 16,1 / 22° et 21,5 / 22° ;
`python -m fr3d.checks.axes_cmc_pouce --sensibilite`, même lecture Cardan, AA gardé tel que le code le construit) — l'ordre de grandeur de
Cooney est **atteignable** par l'obliquité seule ; la direction, elle, doit venir de la source.

### 14.7 Commits et tests

- `ba0d181` (§ 14.1, `axes_cmc_pouce`) ; `96dd327` (les deux marqueurs « échec attendu ») ; `642bd6b` (§ 14.2-14.6,
  `mesure_axes_publies`, les deux artefacts, `tests/test_axes_cmc_pouce.py`) ; le commit de ce paragraphe.
- `python -m pytest -q tests/test_main.py tests/test_empreinte_enveloppes.py tests/test_axes_cmc_pouce.py` ->
  **`98 passed, 4 xfailed in 649.81s`** : les 4 échecs attendus sont les lignes 482 / 491 (inchangés) et les deux
  marqués ici. Plus aucun échec non marqué (§ 13.5 : 2 failed).
- Non touchés : `b5_main.py` (loi, borne, axes, butées), enveloppes, `mesures_b5.json`, tests 482 / 491. Pas de build
  complet.

---

## 15. Les axes de Crisco 2015 dans le repère de la main, et la loi de couplage remplacée

*Cadre (Pepper, 2026-12-11) : la référence des axes devient le groupe de Crisco (Crisco 2015 *JHSA*, Halilaj 2013,
Envelope 2015), trois sources en libre accès, lues le 2026-12-11 sur PMC. Une hypothèse de pose du trapèze, si elle est
nécessaire, est la plus simple et marquée « hypothèse ».*

### 15.0 Anomalies, en tête

1. **Le signe de l'abduction n'est pas faux.** La source dit **flexion ET abduction -> rotation interne**, extension et
   adduction -> externe : Envelope 2015 (*J Biomech Eng* 137(10) : 101002, PMC4574857), Results : « The ele of the
   flexion (90 deg) and abduction (180 deg) screw axes were both positive, indicating that the screw axes were directed
   proximally and coupled with internal rotation » ; « The ele of both extension (−90 deg) and adduction (0 deg) was
   negative ». Crisco 2015 *JHSA* le dit aussi, Discussion : « the first metacarpal rotated externally with
   **adduction** ». Le « 42° of Ab-Ad range of motion was associated with approximately 18° of external rotation »
   (Results), lu au § 14.3 comme « abduction -> externe », est la course **de l'abduction vers l'adduction** (l'axe
   moyen est orienté pour l'adduction : azimut −4° de +X, et +X = adduction dans l'Envelope). **La lecture du § 14.3 et
   du § 14.6 point 3 était fausse** : la loi d'avant avait le bon sens pour les deux, et un module sans source (0,5).
   **Aucun test rouge ne peut fixer un « signe corrigé » de l'abduction sans contredire la source.** Le test rouge
   (§ 15.3) fixe le sens publié (interne pour les deux) et la quantité publiée : il est rouge par la quantité.
2. **La conversion repose sur une hypothèse de pose du trapèze (H1-H4, § 15.2).** Aucune des trois sources ne place
   le repère du trapèze par rapport au 2ᵉ métacarpien ou à la paume. Halilaj 2013 dit « clinical neutral position »,
   sans angle ; l'Envelope décrit une attelle et une plaque « angled at 30 deg to the dorsum of the hand », sans angle
   du trapèze. La torsion autour de l'axe du métacarpien (H2) est la plus incertaine : ±30° de torsion placent l'axe FE
   entre 45 et 71° de −w (§ 15.2, sensibilité).
3. **Avec les axes de Crisco, la rotation axiale est bien au-delà de la borne de ±8,5°.** Aux poses d'opposition
   (φ 21,5°, α 22°), elle vaut 18,2° de rotation interne dans le repère de Halilaj et 35,2° dans la lecture de Cardan du
   § 14.3. La loi publiée (θ sin ele), avec les axes du code, en met 17,0° à la même pose. La borne ±8,5° (l'arc de
   17° de Cooney 1981, partagé symétriquement sans source, § 13.3) ne contient **aucune** des neuf poses, quelle que
   soit la variante. Cooney mesure par rapport au **3ᵉ métacarpien**, Crisco par rapport au **trapèze** : ce ne sont
   pas les mêmes quantités, et rien ne dit que l'arc de 17° borne le couplage de Crisco.

### 15.1 Les axes publiés (Crisco et al. 2015 *JHSA*)

Crisco JJ, Halilaj E, Moore DC, Patel T, Weiss AP, Ladd AL, *J Hand Surg Am* 2015 ; 40(2) : 289-296,
doi:10.1016/j.jhsa.2014.10.062, PMC4306611 (manuscrit auteur). **Le papier n'a pas de tableau** : les valeurs sont dans
les Results et la légende de la figure 3 ; les pages du manuscrit PMC ne sont pas numérotées. 44 sujets ; mouvements
calculés entre positions extrêmes.

| grandeur | valeur telle qu'écrite | où |
|---|---|---|
| repère | « the positive x-axis was volar, the positive y-axis was proximal, and the positive z-axis was radial » ; « the inflection point of the saddle-shaped surface defined the origin » ; « The X-Z plane was referred to as the trapezial articular plane » | Methods, *Imaging and Image Processing* ; légende fig. 2 |
| azimut, élévation | « the azimuth angle within the X-Z plane (0° azimuth aligned with the positive x-axis) and the elevation angle out of the X-Z plane » | légende fig. 2 |
| **FE, orientation** | « oriented 63° (SD: 13°, CI: 4°) radial to the dorsal (-X) coordinate axis and elevated a mean of 21° (SD: 13°, CI: 34°) in the proximal direction from the trapezial articular plane (X-Z) » | Results |
| **FE, position** | « located in the distal trapezium, intersecting the dorsal volar (X-Y) plane 3.1 mm (SD: 1.9 mm, CI: 0.6 mm) proximal and 2.1 mm (SD: 1.6 mm, CI: 0.5 mm) dorsal to the origin » | Results ; légende fig. 3 |
| **AA, orientation** | « oriented a mean of 4° (SD: 11°, CI: 3°) from the volar (X) coordinate axis in the ulnar direction, and … elevated a mean of 25° (SD: 14°, CI: 4.°) from the trapezial articular plane in a distal direction » | Results |
| **AA, position** | « located in the proximal MC1, intersecting the radial-ulnar (Y-Z) plane 9.2 mm (SD: 2.0 mm, CI: 0.6 mm) distal and 0.6 mm (SD: 1.5 mm, CI: 0.4 mm) ulnar from the origin » | Results ; légende fig. 3 |
| angle entre les axes | « 124° (SD: 19°, CI: 6°) » | Results ; légende fig. 4 |
| distance entre les axes | « 9.2 mm (SD: 2.5 mm, CI: 0.7 mm) » | Results |
| couplage | « the 45° of Ex-Fl range of motion was associated with approximately 16° of internal rotation » ; « the 42° of Ab-Ad range of motion was associated with approximately 18° of external rotation » | Results |

(« CI: 34° » pour l'élévation FE, tel qu'écrit, plus grand que son SD : probablement une coquille de la source.)

Azimut dans la convention de l'Envelope (Methods : flexion, adduction, extension, abduction « directed along the Z
(azi = 90 deg), X (azi = 0), −Z (azi = −90 deg), and –X (azi = 180 deg) axes », règle de la main droite) : **FE = 180
− 63 = 117°**, élévation **+21°** — l'Envelope donne pour « neutral-to-flexion » un azimut moyen de « 117 deg (31
deg) », le même chiffre ; **AA = −4°**, élévation **−25°**, axe orienté pour l'**adduction**.

### 15.2 La conversion trapèze -> main, et le tableau

**Chaîne** : (azimut, élévation) -> direction dans le repère du trapèze (X volaire, Y proximal, Z radial ; Halilaj
2013 § 2.2 : Z = direction principale cubito-radiale, Y = Z × k « distal-to-proximal », X = Y × Z « dorsal-to-volar »,
origine au point de selle) -> repère du trapèze posé dans B5 (hypothèses ci-dessous) -> (u ; v ; w). Positions : mm
dans le repère du trapèze -> cm dans la main. `python -m fr3d.checks.axes_crisco` -> `fr3d/articulations/axes_crisco.json`.

**Pose du trapèze dans B5 — hypothèses** (aucune source ne la donne) :

- **H1 (hypothèse)** : au neutre de B5, le repère du trapèze coïncide avec celui du 1ᵉʳ métacarpien — c'est la
  **définition** du neutre chez Halilaj 2013 (§ 2.3 : « the position where the axes of the two segment coordinate
  systems are aligned ») — et **Y (proximal) = −t_neutre**, l'opposé de l'axe propre du métacarpien au neutre mesuré de
  B5 (37,6° / 23,8°, FR3DV2-26 § 10.8). Ce qui est supposé : le neutre de B5 est celui de Halilaj, et l'axe Y du repère
  articulaire est l'axe long du métacarpien.
- **H2 (hypothèse)** : la torsion autour de Y. **Z (« radial » du trapèze) est dans le plan (t_neutre, w), du côté
  +w** : chez Crisco l'abduction (autour de −X) amène le métacarpien vers +Z, celle de B5 vers +w (palmaire) ; X
  (« volaire ») est alors du côté où la flexion amène le métacarpien (+v). C'est la plus simple qui garde les noms des
  mouvements de B5, et c'est celle qui pèse le plus (sensibilité ci-dessous).
- **H3 (hypothèse)** : l'origine du repère du trapèze (point de selle) est C, le centre de la CMC de B5.
- **H4 (hypothèse)** : les positions en mm valent à × 1,0 (main de 18,18 cm) et suivent l'échelle de la main (Crisco
  normalise par la racine cubique du volume du trapèze, sans donner la taille de référence).
- B5 est une main **gauche**, les sujets de Crisco ont été imagés sur la main dominante. Les directions sont posées par
  l'anatomie (volaire, proximal, radial) : le repère posé est indirect dans B5 (`repere_trapeze_main_droite` = faux),
  et le signe de chaque axe est choisi pour que +φ soit la flexion et +α l'abduction de B5.

Repère du trapèze posé (u ; v ; w) : **X = (0,610 ; 0,792 ; 0)**, **Y = (−0,725 ; 0,558 ; −0,404)**, **Z = (−0,320 ;
0,246 ; 0,915)**.

| axe | publié (Crisco 2015 *JHSA*, Results) | **direction (u ; v ; w)**, signée B5 | position | angle avec le 2ᵉ métacarpien | **écart avec −w** (FE du code) | **écart avec l'axe à 10°** (AA du code) |
|---|---|---|---|---|---|---|
| **flexion-extension** | azi 117°, ele +21° ; 3,1 mm proximal, 2,1 mm dorsal | **(0,784 ; −0,069 ; −0,617)** ; 38,1° hors du plan de la paume | depuis le trapèze (C) : (−0,353 ; +0,007 ; −0,125) cm ; au 2ᵉ métacarpien (points les plus proches) : **1,15 cm radial, 0,13 cm palmaire** | **38,3°** | **51,9°** | 71,9° |
| **abduction-adduction** | azi −4°, ele −25° ; 9,2 mm distal, 0,6 mm cubital | **(0,878 ; 0,465 ; 0,113)** ; 6,5° hors du plan de la paume | depuis le trapèze (C) : (+0,686 ; −0,528 ; +0,316) cm ; au 2ᵉ métacarpien : **0,39 cm radial, 1,61 cm palmaire** | **28,6°** | 83,5° | **24,5°** |

Entre les axes : droites moyennes à **125,96°** (Crisco publie la moyenne des angles, **124° ± 19°** ; l'écart de 2°
est celui entre l'angle des moyennes et la moyenne des angles) ; distance **1,006 cm** à × 1,0 (0,905 / 1,107 cm à
× 0,9 / × 1,1) contre **9,2 mm** publiés. Les directions ne dépendent pas de la longueur.

**Ce que dit le tableau** : notre FE (−w) est à **52° de l'axe de Crisco**, incliné vers le distal (composante u de
0,78) — le sens que la sensibilité du § 14.6 donnait pour produire de la pronation. Notre AA (à 10° de la paume) est à
**24,5°** de celui de Crisco, qui est presque dans le plan de la paume (6,5°) et plus proche de l'axe du 2ᵉ métacarpien
(28,6° contre 53,1°).

**Sensibilité à H2** (torsion ajoutée autour de Y ; pour situer, pas un choix) :

| torsion | FE : écart avec −w | FE : angle avec le 2ᵉ MC | AA : écart avec l'axe à 10° | AA : angle avec le 2ᵉ MC |
|---|---|---|---|---|
| −30° | 44,9° | 58,1° | 46,5° | 22,1° |
| −15° | 46,3° | 47,9° | 34,2° | 22,6° |
| **0 (H2)** | **51,9°** | **38,3°** | **24,5°** | **28,6°** |
| +15° | 60,7° | 30,4° | 21,1° | 37,5° |
| +30° | 71,3° | 25,8° | 26,5° | 47,4° |

Dans ±30° de torsion, **FE reste à 45-71° de −w** : l'ordre de grandeur de l'écart ne dépend pas de l'hypothèse, le
chiffre en dépend.

**Ce qui rendrait la pose du trapèze sûre** : une mesure, dans un même examen, du repère du trapèze de Halilaj **et**
du 2ᵉ métacarpien (ou du 3ᵉ, la référence de Cooney 1981). Par exemple les scanners du groupe de Crisco (sujets imagés
« in a clinical neutral position », Halilaj 2013 § 2.1), ou le texte intégral de Cooney 1981 avec la séquence de ses
angles 48° / 38° / 80° (trapèze par rapport au 3ᵉ métacarpien ; résumé seulement, texte en 402). Pas cherché plus loin
ici.

### 15.3 La loi de couplage remplacée par le couplage publié

**Ce qui était faux dans la loi** : le **module** (0,5° de pronation par degré, sans source), pas le sens. Le sens de la
loi d'avant (flexion et abduction -> pronation) est celui de la source (§ 15.0, point 1).

**Ce qui la remplace** : ψ = kf · φ + ka · α avec

| coefficient | valeur | sens | source du sens | source de la quantité |
|---|---|---|---|---|
| kf (flexion) | **sin 21° = 0,35837** | flexion -> **interne** ; extension -> externe | Crisco 2015 *JHSA*, Discussion : « as the first metacarpal moved from extension to flexion it also rotated internally » ; Envelope 2015, Results (citation § 15.0) | élévation de l'axe FE, 21° (Crisco 2015 *JHSA*, Results) × la règle de l'Envelope, Discussion : « The amount of internal–external rotations varies with θ and can be computed as the product of θ and sin(ele) » |
| ka (abduction) | **sin 25° = 0,42262** | abduction -> **interne** ; adduction -> externe | **Envelope 2015 (Halilaj co-autrice), Results** : « The ele of the flexion (90 deg) and abduction (180 deg) screw axes were both positive, … coupled with internal rotation » ; Crisco 2015 *JHSA*, Discussion : « rotated externally with adduction » | élévation de l'axe AA, 25° (Crisco 2015 *JHSA*, Results), même règle |

Contrôle de cohérence : 45° × sin 21° = 16,1° et 42° × sin 25° = 17,7° — les « approximately 16° » et « 18° » de
Crisco 2015 *JHSA* (Results). Rotation interne = pronation du code (ψ > 0 : pulpe vers les doigts) : étalonné dans
`axes_crisco.rotation_interne_jcs` (une rotation pure de +10° autour de t_neutre se lit +10,000° de rotation interne
dans le repère de Halilaj).

**Le rouge d'abord** — `tests/test_axes_crisco.py`, `TestCouplagePublie`, sur la loi 0,5 / 0,5 (`b26589b`) :

```
E       AssertionError: 5.0 != 3.5836794954530027 within 9 places   test_flexion_rotation_interne_publiee
E       AssertionError: 5.0 != 4.226182617406994 within 9 places    test_abduction_rotation_interne_publiee
2 failed, 3 passed in 0.07s
```

Les assertions de **sens** (flexion > 0, extension < 0, abduction > 0, adduction < 0) passaient déjà : le rouge est
celui de la quantité. **Un test rouge sur le sens de l'abduction n'a pas été écrit** : il contredirait la source.
**Vert** après `349e0ce` (`b5_main.Parametres.pronation_par_flexion = sin 21°`, `pronation_par_abduction = sin 25°`) :
`tests/test_axes_crisco.py tests/test_axes_cmc_pouce.py` -> `12 passed`.

Les mêmes sens sortent des **axes de Crisco seuls** (posés dans B5, loi coupée, lus dans le repère de Halilaj) : flexion
20° -> **+8,27°** (interne), extension 20° -> −5,81°, abduction 20° -> **+8,51°** (interne), adduction 15° -> −6,17°
(`test_axes_convertis_donnent_le_sens_publie`) ; 20 sin 21° = 7,17° et 20 sin 25° = 8,45° (swing-twist : 7,23° et
8,52°).

**Double compte évité** : avec les axes de Crisco, la loi est **coupée** — le couplage publié est porté par l'élévation
des axes eux-mêmes (c'est ce que mesure « θ sin(ele) »). La loi sin 21° / sin 25° est celle de **B5 tel quel**, dont
les axes (FE = −w) n'en produisent presque pas (−1,02° de Cardan, § 14.3).

### 15.4 Les neuf poses, avec les axes publiés et le couplage publié

`python -m fr3d.checks.mesure_axes_publies --processus 8` -> `fr3d/articulations/mesures_axes_publies.json`
(`b5_au_commit` = `758a0cb`). Solveur du code tel quel (marge CMC 5° : abduction cherchée jusqu'à 22°, flexion
jusqu'à 21,5°). Arche : β = 90°, borne haute du domaine (Buffi 2013, marge comprise) : CMC 4 3,44°, CMC 5 22,30°.

- **A** = axes de Crisco (H1-H4), loi coupée (le couplage est dans les axes) ;
- **B** = B5 tel quel : axes du code, couplage publié en loi (sin 21° / sin 25°).

Rotation axiale : **interne (Halilaj)** = l'angle Y de la séquence ZYX de Halilaj 2013 (§ 2.3), repères alignés au
neutre (H1-H2), > 0 interne ; **Cardan (§ 14.3)** = la lecture contre les axes orthogonaux de la paume, plus ψ.

**La pince (index)** — exacte aux trois longueurs dans les deux variantes :

| variante | × | CMC φ / α | marge à la butée d'abduction (27°) | **face à face** (marge à 90°) | rotation interne (Halilaj) | Cardan + ψ | dans ±8,5° ? |
|---|---|---|---|---|---|---|---|
| A (axes de Crisco) | 0,9 | 8,786 / 22,0 | 5,0° | **86,97°** (3,03°) | **+12,69°** | +20,67° | non (contrôle du code : vide, il ne lit que ψ = 0) |
| A | 1,0 | 8,413 / 22,0 | 5,0° | **84,88°** (5,12°) | **+12,54°** | +20,27° | non |
| A | 1,1 | 8,028 / 22,0 | 5,0° | **82,95°** (7,05°) | **+12,39°** | +19,85° | non |
| B (B5, loi publiée) | 0,9 | 12,205 / 22,0 | 5,0° | **84,89°** (5,11°) | +8,62° | ψ 13,67 (Cardan −1,02 + ψ = 12,65°) | **non : ψ 13,67° > 8,5°** |
| B | 1,0 | 11,288 / 22,0 | 5,0° | **82,48°** (7,52°) | +8,69° | ψ 13,34 (12,33°) | non : 13,34° |
| B | 1,1 | 10,358 / 22,0 | 5,0° | **80,23°** (9,77°) | +8,76° | ψ 13,01 (11,99°) | non : 13,01° |

**Les oppositions (annulaire, auriculaire), sans et avec arche** :

| doigt | × | **A sans arche** : résidu (cm) / face | **A avec arche** : résidu / face | **B avec arche** : résidu / face | rotation interne (Halilaj) A avec arche ; B (A sans arche : +18,19° partout) | DDL qui bloque |
|---|---|---|---|---|---|---|
| annulaire | 0,9 | **1,771** / 85,0° | **1,445** / 84,1° | **1,878** / 86,0° | +18,19° ; +7,98° | flexion CMC 21,5° puis abduction 22° (les trois variantes) |
| annulaire | 1,0 | **1,630** / 84,7° | **1,324** / 84,4° | **1,736** / 85,7° | idem | idem |
| annulaire | 1,1 | **1,523** / 84,5° | **1,291** / 84,5° | **1,592** / 85,1° | idem | idem |
| auriculaire | 0,9 | **2,606** / 81,2° | **0,320** / 63,9° | **0,896** / 66,4° | +18,19° ; +7,98° | flexion 21,5°, abduction 22° |
| auriculaire | 1,0 | **2,292** / 83,0° | **exacte** (1e-6) / 65,6° (φ 19,08°) | **0,411** / 68,0° | +17,09° ; +7,98° | A : aucun ; B : flexion 21,5°, abduction 22° |
| auriculaire | 1,1 | **2,001** / 84,3° | **exacte** / 65,6° (φ 14,00°) | **exacte** / 68,2° (φ 20,28°) | +14,86° ; +8,06° | aucun |

« B sans arche » n'est pas recalculé ici : avec l'ancienne loi, § 13.2 (2,21-3,42 cm).

**Lecture** :
- **Avec les axes de Crisco, les oppositions sont en face** (81-85° sans arche, 64-85° avec), là où les axes du code
  sans loi les mettaient de côté (98-117°, § 14.4) : l'obliquité publiée fournit la pronation qui manquait.
- **Annulaire** : 1,29 à 1,77 cm restent dans toutes les variantes, bloqué par la **flexion de CMC (21,5° = 26,5 − 5)**
  puis l'abduction (22° = 27 − 5) ; le manque est en −v et −w (position). Les axes de Crisco gagnent 0,1 à 0,4 cm sur B.
- **Auriculaire** : exact à × 1,0 et × 1,1 avec arche et axes de Crisco (0,32 cm à × 0,9) ; avec B5 tel quel et arche,
  0,90 / 0,41 cm / exact.
- **Rotation conjointe** : avec les axes de Crisco, **12,4 à 12,7° interne** à la pince et **14,9 à 18,2°** aux
  oppositions (Halilaj) ; avec B5 et la loi publiée, **8,0 à 8,8°** dans la même lecture, mais ψ = 13,0 à 17,0° dans la
  convention du code. **Toutes les poses sont hors de ±8,5°**, dans les deux variantes et les deux lectures, sauf la
  lecture « Halilaj » de B, à 0,1-0,3° de la borne pour la pince — ce n'est pas la quantité que la borne contrôle (ψ).
- **Le contrôle des butées du code ne voit pas la rotation des axes** : `controle_pince_dans_butees` lit ψ (la loi) ;
  avec les axes de Crisco et la loi coupée, il est vide alors que la rotation est de 12-18°. Si les axes de Crisco
  entrent dans B5, ce contrôle devra lire la rotation de la pose, pas la loi (dette, signalée).

### 15.5 Le sort des deux tests « échec attendu »

**Ni l'un ni l'autre n'est mérité vert** : ils restent marqués, raison à jour dans leur docstring.

| test | DDL bloquant | borne | valeur | écart |
|---|---|---|---|---|
| `test_pince_dans_les_butees` | pronation couplée (pas un DDL du solveur) | ±8,5° (Cooney 1981, arc 17°, partage symétrique sans source) | ψ = 13,67 / 13,34 / 13,01° (× 0,9 / 1,0 / 1,1) | **5,17 / 4,84 / 4,51°** |
| `test_borne_atteinte_dans_les_butees` | pronation couplée, au coin (flexion 26,5°, abduction 27°) | 8,5° | 20,91° (`B5.pronation_max()`) | **12,41°** |

Avant (loi 0,5 / 0,5) : 18,8-19,3° et 26,75°. Le couplage publié rapproche, il ne fait pas entrer.

### 15.6 Ce que Pepper doit trancher

1. **Le signe de l'abduction** : la source dit interne (Envelope 2015, Results ; Crisco 2015 *JHSA*, Discussion). Le
   brief demandait de le corriger : **il n'a pas été changé**. Confirmer la lecture du § 15.0.
2. **La borne ±8,5° contre le couplage de Crisco** : Cooney (arc de 17°, contre le 3ᵉ métacarpien) et Crisco (16° +
   18° de couplage, contre le trapèze) ne mesurent pas la même chose ; aucune des neuf poses n'entre dans ±8,5° avec
   le couplage publié. Garder la borne (et les deux tests en échec attendu), ou la remplacer par l'enveloppe de
   l'Envelope 2015 (rotation = θ sin(ele), ele de −30° à +45° selon la direction ; pics lus sur le texte, la moyenne
   de l'harmonique n'est pas publiée) ?
3. **Les axes de Crisco dans B5** (variante A) : la pince est en face (83-87°) avec 12,4-12,7° de rotation interne,
   l'auriculaire est exact avec arche à × 1,0 et × 1,1. Mais ils reposent sur **H1-H4**, H2 surtout (±30° de torsion
   = FE entre 45 et 71° de −w). Les installer (et changer de pose, donc `mesures_b5.json`, les enveloppes et le
   contrôle des butées), ou chercher d'abord la pose du trapèze (§ 15.2, « ce qui la rendrait sûre ») ?
4. **`mesures_b5.json` n'est pas régénéré** alors que la pince de B5 change (φ 16,12 -> 11,29° à × 1,0) : il est
   produit par `build.py` (build complet, hors consigne) et il était déjà en retard (il porte encore
   `butee_pronation_deg` 27 et la loi 0,5). Dette, signalée. Même chose pour `mesures_arche_combinee.json` (§ 13.4,
   calculé avec la loi 0,5) : ses tests lisent l'artefact et passent, mais le cas B du § 15.4 le remplace pour B5.

### 15.7 Commits et tests

- `b26589b` (§ 15.1-15.2, `axes_crisco`, `axes_crisco.json`) ; `349e0ce` (§ 15.3, la loi publiée, `test_axes_crisco`) ;
  `758a0cb` (§ 15.4, `mesure_axes_publies` sur les axes de Crisco) ; `03d25a9` (doc, artefact, raisons des deux
  marqueurs) ; `3d0f167` (`test_signe_de_crisco_par_le_cote` épinglé sur ka = 0,5) ; le commit de ce paragraphe.
- `python -m pytest -q tests/test_main.py` (lancé au `349e0ce`, avant `3d0f167`) -> `1 failed, 66 passed, 4 xfailed in
  513.01s` : l'échec est `test_signe_de_crisco_par_le_cote` — test historique qui épinglait kf = 0,5 mais héritait ka
  de B5 (sin 25°, face 89,21° au lieu de ≥ 90°) ; épinglé sur ka = 0,5, la loi de son modèle (`3d0f167`), il passe
  seul (`1 passed in 59.50s`). Les 4 échecs attendus : lignes 482 / 491 (inchangés) et les deux du § 15.5.
- `python -m pytest -q tests/test_axes_crisco.py tests/test_axes_cmc_pouce.py tests/test_empreinte_enveloppes.py` ->
  `36 passed in 62.09s` (l'empreinte des enveloppes ne voit pas la loi).
- Non touchés : axes et butées de B5, borne de pronation, enveloppes, `mesures_b5.json` (dette, § 15.6 point 4), tests
  482 / 491, MCP de l'auriculaire (0,87), marge 0,21 cm, jeu 0,03 cm, plancher 0,10 cm. Pas de build complet.

---

## 16. Les axes publiés dans B5, le contrôle de la rotation totale, la borne, la régénération

*Cadre (Pepper, 2026-12-11) : signe confirmé — rotation interne couplée à la flexion ET à l'abduction, élévation
positive pour les deux axes (Crisco 2015, Envelope 2015). Les axes de Crisco entrent dans B5 sous H1-H4 ; la loi de
couplage disparaît ; la borne de rotation vient de l'Envelope, dans le repère du trapèze, ou « pas de source ».*

### 16.0 Anomalies, en tête

1. **H2 vacille.** À −30° de vrillage du trapèze (FE à 44,9° de −w), **la pince est perdue** aux trois longueurs
   (0,738 / 0,893 / 0,907 cm ; abduction de CMC sur sa borne, et à × 1,1 la flexion sur sa borne basse) ; à +30° (FE à
   71,3° de −w) elle tient, plus en face (72-75°). L'annulaire et l'auriculaire s'aggravent dans les deux sens (§ 16.4).
   Les chiffres « pince exacte, annulaire 1,29-1,44 cm, auriculaire exact à × 1,0 / × 1,1 » sont ceux de **H2
   exactement** ; ils ne sont pas robustes à l'incertitude de la pose du trapèze.
2. **L'empreinte v4 ne voit pas les axes de la CMC, et c'est cohérent.** L'empreinte de `enveloppes.json` est
   **identique** après l'installation (`31775cb83dd011a69d4e0d3b51ecad7b3775bfccbdfd38cfc6921d0e576b42db`, 13 composantes
   inchangées, `ossature_main 7f6a97b5ca1b`) : les enveloppes ne balaient aucun degré de liberté de B5 (la main y est un
   site rigide posé par le poignet ; DDL lus dans les artefacts A1-A4, B2-B4, C) et la géométrie au repos ne change pas
   (rigide de CMC à (0, 0) = identité, quels que soient les axes). Le brief attendait un changement d'empreinte : il n'y
   en a pas, donc **pas de régénération** selon la règle v4 (§ 16.6).
3. **Le sens de la torsion compte plus que l'écart à −w.** C'est à −30°, où l'axe FE est le plus proche de l'ancien
   axe du code (−w), que la pince est perdue : l'axe AA y passe à 46,5° de l'ancien et sous le plan de la paume
   (w = −0,29). La décision « axes publiés » porte sur deux axes et un repère, pas sur l'axe FE seul.
4. **La butée d'abduction 27° (A0 = 22°) avait été calibrée avec la loi** (§ 10.12, retirée) ; avec les axes de Crisco
   la pince est toujours à l'abduction 22° (bord du domaine réduit). Non refait (dette, § 16.8).

### 16.1 L'angle mort du contrôle : le rouge, puis le vert

`controle_pince_dans_butees` lisait la pronation par la loi (`B5.pronation_cmc`), jamais sur la pose : avec les axes de
Crisco et la loi coupée, ψ = 0 et le contrôle était **vide** alors que la rotation axiale totale est de 12 à 18°.

**Rouge** (`4eee395`, `tests/test_axes_crisco.py::TestAngleMortDuControle`, poses de `mesures_axes_publies.json` à
`758a0cb`, axes de Crisco posés dans B5, loi coupée, borne ±8,5°) :

| pose | ψ (loi) | **rotation totale (repère du trapèze)** | contrôle |
|---|---|---|---|
| index × 0,9 | 0,000° | **12,693°** | `[]` |
| index × 1,0 | 0,000° | **12,543°** | `[]` |
| index × 1,1 | 0,000° | **12,389°** | `[]` |
| auriculaire × 1,0 (arche) | 0,000° | **17,093°** | `[]` |
| auriculaire × 1,1 (arche) | 0,000° | **14,862°** | `[]` |
| annulaire × 1,0 (arche) | 0,000° | **18,194°** | `[]` |

`AssertionError: [] == [] : index x0.9 : rotation totale 12.69° invisible au contrôle` — `1 failed`.

**Vert** (`6a06645`) : `angles_de_pose` lit la rotation axiale **totale** sur le rigide de la CMC (axes, et loi tant
qu'il y en avait une), dans le repère articulaire de Halilaj 2013 (séquence ZYX, Y flottant = interne-externe) ; les six
poses sont signalées (`pouce_cmc_pronation = 12.693° hors de [-8.5 ; 8.5]°`, …) — `1 passed`. Depuis le § 16.3 la
lecture est `B5.rotation_axiale_cmc`, la clé `pouce_cmc_rotation_axiale` ; le test garde une borne **d'essai** de 8,5°
posée dans le test (pas dans B5) pour exercer le contrôle, et un second test vérifie qu'avec la borne de B5 (None) rien
n'est signalé.

### 16.2 La borne de rotation : l'Envelope 2015 — **pas de source**

Crisco JJ, Patel T, Halilaj E, Moore DC, « The Envelope of Physiological Motion of the First Carpometacarpal Joint »,
*J Biomech Eng* 2015 ; 137(10) : 101002, **doi:10.1115/1.4031117**, PMC4574857 (lu le 2026-12-11). Ce qu'il publie, dans
le repère du trapèze :

| grandeur | valeur telle qu'écrite | où |
|---|---|---|
| θ (rotation autour de l'axe hélicoïdal) | « MC1 rotation (θ) ranged from 1.5 deg to 77 deg (Fig. 4) » | Results ; fig. 4 |
| ele (élévation de l'axe) | « The peak negative fitted ele was approximately −30 deg … azi angle of −45 deg » ; « the peak positive fitted value was approximately 45 deg, which occurred at an azi angle of 130 deg » | Results ; fig. 5 |
| ele, harmonique | amplitude 36,566°, déphasage −2,347 rad (RMSE 14,5°) | tableau 1 ; Abstract |
| rotation interne-externe | « can be computed as the product of θ and sin(ele) » | Discussion |

**Aucun maximum, aucun arc, aucune moyenne ± écart-type de rotation interne-externe n'est publié**, ni en tableau ni en
figure. Le produit des pics (77° × sin 45° ≈ 54°) n'est pas un chiffre du papier : les pics de θ et de ele ne sont pas
donnés à la même pose. **Pas de source : pas de butée** — `Parametres.butee_rotation_axiale_deg = None`, `domaines` ne
porte plus de clé de rotation, le contrôle lit et rapporte la rotation sans la borner.

**Cooney 1981** (« 17 degrees of axial rotation », résumé ; doi:10.2106/00004623-198163090-00002) **reste cité**, avec sa
note : l'arc est mesuré par rapport au **3ᵉ métacarpien** ; soustraire ±8,5° d'une rotation exprimée par rapport au
**trapèze** n'a pas de sens. Il n'est plus une butée (`butee_pronation_deg` retiré).

### 16.3 Les axes de Crisco dans B5, sous H1-H4 ; la loi retirée

`B5.axes_cmc` **porte les axes de Crisco 2015** (doi:10.1016/j.jhsa.2014.10.062, Results) : paramètres
`axe_crisco_fe = (117°, +21°, (−2,1 ; 3,1 ; 0) mm)`, `axe_crisco_aa = (−4°, −25°, (0 ; −9,2 ; −0,6) mm)` (azimut,
élévation, point dans le repère du trapèze) ; `B5.repere_trapeze` pose le repère du trapèze ; `B5.rotation_axiale_trapeze`
lit la rotation interne. Directions (u ; v ; w) : FE (0,784 ; −0,069 ; −0,617), AA (0,878 ; 0,465 ; 0,113) — celles du
§ 15.2. Les axes de Hollister (B5 de FR3DV2-26 § 10.9 à FR3DV2-27 § 15) restent en `B5.axes_cmc_hollister`, marqués
**historique**, pour les lectures comparatives (`axes_cmc_pouce`, `axes_crisco`). La pince de B5 à × 1,0 est celle de la
variante A du § 15.4 à l'identique (φ 8,413°, α 22,0°, face 84,88°, rotation interne 12,543°).

**Les hypothèses, écrites dans `Parametres` (commentaires « H… (hypothèse) ») et ici, avec ce qui les remplacerait** :

| | hypothèse | ce qui la remplacerait |
|---|---|---|
| **H1** (hypothèse) | au neutre, le repère du trapèze coïncide avec celui du 1ᵉʳ métacarpien (neutre de Halilaj 2013) et Y_TPM = −t_neutre | une mesure du repère du trapèze et de l'axe du 1ᵉʳ métacarpien au neutre clinique, dans un même examen (scanners du groupe de Crisco) |
| **H2** (hypothèse) | Z_TPM dans le plan (t_neutre, w), côté +w ; `trapeze_torsion_deg = 0` | la pose du trapèze par rapport à la paume (2ᵉ ou 3ᵉ métacarpien) — **ticket à part** ; si une source la donne, H2 est remplacée |
| **H3** (hypothèse) | l'origine du repère du trapèze (point de selle) = C (`cmc`) | la position du point de selle par rapport à la base du 1ᵉʳ métacarpien |
| **H4** (hypothèse) | positions en mm valables pour une main de `longueur_main_axes_crisco` = 18,1831 cm, à l'échelle de la main | la taille de référence de la normalisation de Crisco (racine cubique du volume du trapèze) |

Test : `test_hypotheses_ecrites` (chaque « # H… (hypothèse) » du code est suivi de « Remplacée par »).

**La loi disparaît du code** : plus de `pronation_par_flexion`, `pronation_par_abduction`, `pronation_cmc`,
`pronation_max`, `butee_pronation_deg` (`test_plus_de_loi_de_couplage`) ; `rigide_cmc` = abduction autour de AA puis
flexion autour de FE, sans rotation propre ; la rotation axiale est conjointe aux axes. Les scripts de mesure de la loi
(`mesure_oppositions`, `mesure_pince_neutre`, `mesure_pince_hollister`, `mesure_pince_pronation`, `mesure_arc_27_18`,
`mesure_butees_source`, `mesure_crisco_marge`) restent pour l'historique ; leur `main()` refuse de tourner (rejouer au
`6a06645`) ; `recalage_main` refuse ses options de la loi. `test_signe_de_crisco_par_le_cote` (historique, épinglé sur
la loi 0,5 / 0,5) est rejoué sur le code de `6a06645` (comme `test_opposition_21c6769`). Le verrou du signe
(`controle_trajectoire_opposition`) compare désormais les axes publiés aux mêmes axes **sans élévation**
(`cm.sans_couplage`) et **à élévations contraires** (`cm.couplage_contraire`).

### 16.4 Sensibilité au vrillage du trapèze (H2) : ±30°

`python -m fr3d.checks.mesure_axes_publies --processus 8` -> `mesures_axes_publies.json` (`b5_au_commit` = `0717394`,
94 s). Arche : β = 90° à la borne haute du domaine de recherche (Buffi 2013, marge comprise). Résidu en cm (« exacte » =
1e-6), face à face entre parenthèses pour la pince.

| torsion | axe FE / −w | **pince** × 0,9 / 1,0 / 1,1 | **annulaire avec arche** | **auriculaire avec arche** | annulaire sans arche | auriculaire sans arche |
|---|---|---|---|---|---|---|
| **−30°** | 44,9° | **0,738 (93,4°) / 0,893 (87,2°) / 0,907 (96,7°) — perdue** | 2,467 / 2,400 / 2,712 | 1,063 / 0,830 / 0,644 | 2,478 / 2,390 / 3,074 | 3,132 / 2,886 / 2,720 |
| **0 (H2)** | 51,9° | exacte (86,97°) / exacte (84,88°) / exacte (82,95°) | **1,445 / 1,324 / 1,291** | **0,320 / exacte / exacte** | 1,771 / 1,630 / 1,523 | 2,606 / 2,292 / 2,001 |
| **+30°** | 71,3° | exacte (75,19°) / exacte (73,74°) / exacte (72,43°) | 1,653 / 1,378 / 1,141 | 0,977 / 0,411 / exacte | 2,011 / 1,768 / 1,545 | 3,348 / 2,993 / 2,661 |

À −30°, plusieurs poses sont sur des bornes inhabituelles (t du doigt à 100,5°, flexion du pouce à 60,4°, face à face
> 90°) : le solveur y trouve un pouce qui passe par le côté. Rotation interne à la pince : 12,39-12,69° (H2), 12,61-13,21°
(+30°), 1,35-9,64° (−30°). **Verdict : H2 vacille** — dans ±30°, la pince tient d'un côté et tombe de l'autre, et
l'auriculaire n'est plus exact qu'à × 1,1 (+30°).

### 16.5 Le sort des deux tests « échec attendu »

| test | sort | raison |
|---|---|---|
| `test_pince_dans_les_butees` | **vert, marqueur retiré** (`8c2b700`) | pince exacte, en face, chaque angle dans son domaine (CMC de Cooney, MCP / IP, index), sans interpénétration, aux trois longueurs ; la rotation axiale (12,4-12,7°) est lue et vérifiée entre 12 et 13°, **sans butée** (pas de source). Il échouait sur ψ contre ±8,5° : borne quittée faute de source, pas affaiblie — **à confirmer par Pepper** (§ 16.8 point 2) |
| `test_borne_atteinte_dans_les_butees` | **reste marqué** | DDL bloquant : la rotation axiale conjointe des axes de Crisco, max **22,50°** au coin flexion 26,5° / abduction 27° (−12,68° au coin extension / adduction) ; **borne : pas de source** (Envelope 2015, § 16.2) |

Lignes 482 / 491 (oppositions annulaire / auriculaire) : inchangées, toujours en échec attendu.

### 16.6 La régénération

- **`mesures_b5.json`** : scène des mains rejouée (`blender … scene_mains.py`, sortie 1 = le contact documenté du majeur
  à sa butée MCP contre la cuisse, L et R, inchangé), commit `15adb47`. Feuille à feuille contre l'artefact d'avant (=
  base `0abc217` + `jeu_minimal_cm`) : 2 786 -> 2 796 feuilles, **41 différentes, toutes dans `parametres/B5` et la
  pince** : les champs des axes et la borne None, la loi retirée, `butees_cmc` adduction 18 -> 15 (le § 13.2, en retard
  dans l'artefact) ; pince L et R : flexion de CMC **16,123 -> 8,413°**, flexion du pouce 27,01 -> 25,363°, index
  50,756 -> 50,984°, face à face 84,64 -> 84,88°. **Aucune butée, aucun dégagement, aucun contact, aucun jeu ne
  bouge.** Ligne de base de `mesures_b5.json` -> **`15adb47`**, `0abc217` historique (copie contrôlée) ;
  `test_rouge_b5_contre_0abc217` épingle que seuls paramètres et pince bougent (`bdf70a1`).
- **`mesures_arche_combinee.json`** (`python -m fr3d.checks.mesure_arche combinee`) : annulaire **1,445 / 1,324 /
  1,291 cm** (flexion et abduction de CMC sur les bornes hautes du domaine réduit), auriculaire **0,320 cm / exacte /
  exacte** ; à la butée source sans marge : annulaire 1,034 / 0,987 / 0,893 cm, auriculaire exact aux trois.
- **`enveloppes.json`** : **pas régénéré.** Règle v4 : l'empreinte du build est identique à celle de l'artefact
  (`controle_empreinte_charnieres` : « empreinte identique à celle du build ») — § 16.0 point 2. Rien n'a bougé, et rien
  ne pouvait bouger : aucune pose des enveloppes n'implique la CMC du pouce hors de son neutre. Régénérer coûterait
  ~5 200 s pour un contenu identique (§ 6.3 ; FR3DV2-30 § 20.3). La sonde de l'empreinte (`champs_hors_empreinte`) a été
  étendue aux champs None et aux n-uplets imbriqués (les nouveaux champs) : aucun n'est un paramètre de charnière.

### 16.7 Build

`python build.py` au `3b69805` (Blender 4.5.9) : **SUCCÈS en 1 839,4 s, 0 erreur** — tests : `Ran 732 tests …
OK (skipped=1, expected failures=3)` (les deux oppositions 482 / 491 et `test_borne_atteinte_dans_les_butees`) ; « B5 5.
pince … (CMC à deux axes de Crisco) » OK ; « B5 5 bis » oppositions : échec attendu, inchangé. Un premier build (au
`abfe94d`) s'était arrêté sur une `AttributeError` de `build.py` (la borne nommée `b` masquait l'objet `Build`),
corrigée au `3b69805`.

### 16.8 Ce que Pepper doit trancher

1. **H2 vacille** (§ 16.4) : garder les axes de Crisco sous H2 en attendant le ticket « pose du trapèze », ou revenir
   aux axes de Hollister tant que la pose du trapèze n'est pas sourcée ?
2. **`test_pince_dans_les_butees` est vert parce qu'il n'y a plus de borne de rotation** (pas de source dans
   l'Envelope). Accepter « pas de borne » comme état stable, ou chercher une autre source de borne dans le repère du
   trapèze ?
3. **La butée d'abduction 27° (A0 = 22°)** a été calibrée avec la loi retirée : refaire la règle de partage avec les
   axes de Crisco ?
4. **L'empreinte v4 ne voit pas les axes de la CMC** : cohérent (les enveloppes ne posent pas la CMC) ; si une
   enveloppe future balaie le pouce, il faudra une composante « cinématique » dans l'empreinte.

## 17. Le partage de l'abduction sans la loi, le test de pince réécrit, la planche des trois oppositions

### 17.0 Anomalie en tête

**Le réglage actuel était déjà 27 / 15** (`butees_cmc`, depuis le § 13.2) : un test qui « fixe 27 / 15 » ne pouvait pas
échouer sur les butées. Ce qui n'allait pas était sa **justification** : A₀ = 22° avait été mesuré avec la loi
ψ = 0,5·φ + 0,5·α et les axes de Hollister. **La règle refaite sans loi, sur les axes de Crisco (H2 = 0°, hypothèse),
donne A₀ = 20°** : la règle stricte (A = A₀ + 5) donnerait **25 / 17**, pas 27 / 15. Le partage 27 / 15 est gardé
(consigne ; le changer déplacerait la pose de pince, donc `mesures_b5.json`, hors du périmètre) : il **satisfait** la règle
(A₀ + 5 = 25 ≤ 27, adduction 15 ≥ 7,5) sans en être le minimum — 2° d'abduction de plus que le minimum. **À trancher par Pepper.**

### 17.1 Le partage 27 / 15 sans la loi : rouge, puis vert

`python -m fr3d.checks.mesure_partage_abduction --processus 14` -> `mesures_partage_abduction.json` (135 résolutions,
243,6 s ; grille 16-30°, solveur sans marge, trois longueurs, trois torsions du trapèze). Pince en face = exacte ET face à
face < 90° aux trois longueurs.

| torsion du trapèze | A₀ | règle stricte (A₀ + 5 / 42 − A) |
|---|---|---|
| **−30°** | aucune (pince perdue de 16 à 30°, résidu 0,30-1,16 cm) | impossible |
| **0° (H2, hypothèse)** | **20°** (19° : 90,46° à × 0,9) | **25 / 17** |
| **+30°** | 16° (bas de la grille) | 21 / 21 |

- **Rouge** (`6942c4b`) : `test_partage_abduction_27_15_sans_loi` — `FileNotFoundError` (aucune mesure du partage sans
  loi), `1 failed`.
- **Vert** (`bf04db2`) : la mesure ; le test exige 27 / 15, arc 42, artefact sans loi sur les axes de B5, A₀ + 5 ≤ 27,
  la pince à 22° (bord du domaine réduit) en face aux trois longueurs, adduction ≥ 7,5 — `1 passed`.
- **Écart au réglage actuel : 0°** sur les butées (27 / 15 avant et après), **aucune pose ne bouge**. Écart à la règle
  stricte : abduction +2°, adduction −2° (25 / 17 -> 27 / 15) ; si on appliquait 25 / 17, la pince descendrait de
  α = 22° à 20° (face à face 86,97 / 84,88 / 82,95° -> 89,25 / 87,20 / 85,30°) et `mesures_b5.json` serait à refaire.
- Traces de la loi : aucune dans le code actif (`test_plus_de_loi_de_couplage`) ; le commentaire de `butees_cmc` ne
  justifie plus 27° par A₀ = 22 (loi). Restent, marqués historiques, les scripts de mesure de la loi (main() refuse) et
  `test_signe_de_crisco_par_le_cote` (rejoué sur `6a06645`).

### 17.2 Le test de pince : ce qui est sourcé, ce qui ne l'est pas (`889a3c5`)

`test_pince_dans_les_butees` :
- **contrôle** les butées **sourcées** (`BUTEES_SOURCEES_PINCE`) : flexion-extension et abduction-adduction de la CMC
  (Cooney 1981) — l'angle de la pince dans son domaine, ET le contrôle doit **mordre** : chaque angle porté 1° au-delà de
  chacune des quatre butées est signalé ; plus le reste du contrat (exacte, MCP / IP, index, sans interpénétration) ;
- **mesure et rapporte** la rotation totale du 1ᵉʳ métacarpien (stderr, à chaque longueur : 12,693 / 12,543 / 12,389°),
  **sans borne — « pas de source »** écrit dans le test (`ROTATION_AXIALE_PAS_DE_SOURCE`) ; l'ancienne fourchette
  12-13° (non sourcée) est retirée ;
- **ne peut pas passer en ne vérifiant rien** : si une grandeur sourcée n'a plus de domaine fini, il échoue
  (`test_rouge_pince_sans_grandeur_sourcee`).

`test_borne_atteinte_dans_les_butees` reste en échec attendu, marqueur `@echec_attendu("borne de rotation sans source")`
(la raison est dans le marqueur, `test_raison_dans_le_marqueur`).

### 17.3 La planche des trois oppositions

`docs/FR3DV2-27-planche-oppositions/planche_trois_oppositions.png` (brutes et JSON dans `brutes/`) — voir le `LISEZMOI.md`
du dossier. H2 = 0° (hypothèse), arche engagée sur les rayons 4 et 5 (3,44° / 22,30°), × 1,0 : **index : touche ;
annulaire : 1,32 cm ; auriculaire : touche.** Sensibilité ±30° (−30 / +30) : index 0,89 cm / touche ; annulaire 2,40 /
1,38 cm ; auriculaire 0,83 / 0,41 cm.

**Ce qui n'a pas pu suivre son os** (rien n'est touché, décision à Pepper) : la **paume** est un bloc rigide unique de
B5 (`FR2_sq_main_paume`, 8 sommets) — la faire suivre MC4 / MC5 demande de la découper ou de la déformer ; l'**éminence
thénar n'existe pas** dans B5. Constat de la vue en bout de doigts : l'arche β = 90° est une rotation axiale de chaque
métacarpien, **les têtes ne descendent pas vers la paume, il n'y a pas de creux** à voir.

### 17.4 Ce que Pepper doit trancher

1. **27 / 15 ou 25 / 17** : la règle sans loi donne A₀ = 20° ; garder 27 (2° au-dessus du minimum, aucune pose ne bouge)
   ou appliquer 25 / 17 (pince à α = 20°, `mesures_b5.json` à refaire) ?
2. **La paume** : la découper par rayon (CMC 4 / 5) ou garder un bloc rigide ? Et **ajouter une éminence thénar** portée
   par le 1ᵉʳ métacarpien ? Les deux touchent la géométrie de B5.
3. **L'arche β = 90°** ne creuse pas la paume ; une arche qui creuse demande un autre axe (β < 90°), sans source à ce
   jour.

## 19. Le pivot du pouce bouge pendant l'opposition (paume rigide)

Consigne (2026-12-11) : pouce ouvert, le pivot est où il est aujourd'hui (bord extérieur de la paume) ; en opposition vers
l'annulaire et l'auriculaire, il a glissé d'environ 1 cm vers l'intérieur, par-dessus la paume, dans l'alignement de la
base du 2ᵉ métacarpien ; continu entre les deux. Paume RIGIDE (le découpage en trois zones reste sur
`wip-fr3dv2-27-paume-trois-zones`), arche engagée du § 18.2 (ligne de base `306772b`), H2 = 0°, butées, marges et jeux
inchangés. Code : `fr3d.checks.pivot_mobile` (installé dans le processus, B5 non modifié), mesure
`python -m fr3d.checks.mesure_pivot_mobile --processus 12` -> `mesures_pivot_mobile.json` (36 résolutions, 105 s).

### 19.0 Anomalies, en tête

1. **La base du pouce est sur le bord PROXIMAL de la plaque de paume, pas seulement hors du bord radial.** C est à
   u = 2,6, la plaque commence à u = 2,7 (`debut_paume`, reculée pour le poignet) ; en opposition la base est à
   u = 2,697 / 2,708 / 2,718 (× 0,9 / 1,0 / 1,1). Le pivot mobile (le long de +v) fait passer le bord radial
   (0,566 cm dehors -> 0,31 cm dedans) mais **ne change pas u** : le test du contour reste rouge à × 0,9 de **0,003 cm**,
   vert de 0,008 / 0,018 cm à × 1,0 / 1,1. Le verdict « dans le contour » tient donc au bord proximal, à 0,01 cm près,
   pas au pivot. Rien n'est déplacé (ni C ni la plaque) : le test est marqué `echec_attendu` avec cette raison.
2. **Le manchon de la CMC (`pouce_cmc_manchon`, os `pouce_mc`) traverse la plaque de paume** — déjà avec le pivot fixe
   en opposition vers l'annulaire, et aussi dans la pince dès que le pivot bouge (aux 4 configurations, × 3 longueurs).
   La paire `main` / `pouce_mc` est exclue du contrôle d'interpénétration (elle partage l'axe de la CMC) : **aucun
   contrôle ne le voyait**. Lu par un script ponctuel (`cm.collision` pièce par pièce), pas corrigé.
3. **Le pivot mobile sépare le manchon de son axe** : l'axe et le bras de CMC sont sur l'os `main` (fixes), le manchon
   suit le 1ᵉʳ métacarpien translaté (jusqu'à 0,87 cm en opposition). La réalisation mécanique d'un centre qui glisse
   (coulisse) est une dette de plus sur celle du cardan (§ 10.6).
4. **B5 n'a pas d'éminence thénar** : la translation s'applique aux trois os du pouce, tout ce que porte le 1ᵉʳ
   métacarpien suit ; une éminence portée par `pouce_mc` suivrait d'elle-même — il n'y en a pas à faire suivre.

### 19.1 Étape 1 — les axes de Crisco glissent-ils déjà ? Peu : 0,13 à 0,16 cm sur ~1 cm

Base du 1ᵉʳ métacarpien = C (`Parametres.cmc`) emporté par l'os `pouce_mc`, (u, v, w) en cm dans le repère de la paume
(+v = vers l'intérieur, côté cubital ; +w = palmaire) ; pivot fixe, × 1,0. Distance au contour : > 0 dehors.

| pose | (φ, α) CMC | base (u, v, w) | distance au contour |
|---|---|---|---|
| neutre (repos) | (0, 0) | (2,600, −3,700, 1,000) | 0,534 |
| ouverte, butées (extension + abduction) | (−26,5, 25) | (2,672, −3,905, 0,641) | 0,731 |
| ouverte, coin du domaine du solveur | (−21,5, 20) | (2,661, −3,869, 0,716) | 0,696 |
| opposition index (pince) | (11,24, 20) | (2,702, −3,776, 0,758) | 0,601 |
| opposition annulaire | (21,5, 20) | (2,708, −3,741, 0,762) | **0,566** |
| opposition auriculaire | (21,5, 20) | (2,708, −3,741, 0,762) | 0,566 |

Déplacement de la base, pose ouverte (butées) -> opposition : index (+0,029, +0,129, +0,117) ; annulaire et auriculaire
(+0,035, **+0,164**, +0,121), norme 0,206 cm. Depuis le coin du domaine : (+0,047, +0,128, +0,045). **Ce que les axes
de Crisco produisent déjà : 0,13 à 0,16 cm vers l'intérieur**, soit 13 à 16 % du centimètre demandé ; depuis le neutre,
la base part même un peu vers l'extérieur (v −3,700 -> −3,741). Elle descend vers la paume (w 1,0 -> 0,76) : c'est la
part « légèrement en avant du plan de la paume » (face palmaire de la plaque à w = 0,6). **Ce qui manque : ~0,85 cm le
long de +v** — d'où l'étape 2. Aux trois longueurs, mêmes chiffres à ±0,01 cm (les positions des axes suivent l'échelle,
H4).

### 19.2 Étape 2 — la translation du centre, HYPOTHÈSE

- **Pas de source** : aucune source lue ne donne en cm le déplacement du centre de rotation de la trapézo-métacarpienne
  pendant l'opposition (les déplacements publiés repérés en recherche sont ceux du centre de CONTACT, quelques mm, non lus
  en entier ; pas cités comme source).
- Degré d'opposition **s(φ) = min(1, max(0, φ / 26,5°))** (butée anatomique de flexion de CMC) : 0 pour toute pose en
  extension et au neutre (le repos ne bouge pas), 1 à la butée de flexion, linéaire, continu. Il ne dépend que de φ :
  deux oppositions à la même flexion ont la même translation (annulaire et auriculaire sont toutes deux à φ = 21,5°,
  bord du domaine réduit, s = 0,811).
- Translation = **s · 1,075 cm le long de +v** (1,075 = v de l'index − v de C : à l'opposition complète le centre est
  dans l'alignement du 2ᵉ métacarpien). Aux oppositions annulaire / auriculaire : **0,872 cm** ; à la pince : 0,34 cm.
  Pas de composante w (les axes de Crisco abaissent déjà la base de 0,24 cm, § 19.1) ni u (la base du 2ᵉ métacarpien de
  Buchholz est à u = 1,31, hors de la plaque).
- Appliquée aux os `pouce_mc`, `pouce_p1`, `pouce_p2` ; **aucune butée ajoutée ni déplacée** (pas de degré de liberté).
- Sensibilité ±5 mm sur la position finale : amplitudes 0,575 et 1,575 cm (§ 19.4).

### 19.3 Étape 3 — le test du contour : rouge, puis ce qu'il reste

Contour = enveloppe convexe dans le plan (u, v) des pièces `paume*` de l'os `main` (la plaque : u 2,7 – 6,043,
v ±3,175). Test générique `test_base_du_pouce_dans_le_contour` : les oppositions vers un doigt cubital (v > v du majeur)
lues dans l'artefact doivent avoir la base dedans ; les poses ouvertes (φ < 0, lues des butées) doivent avoir la base
inchangée (pivot fixe) et pas dedans.

- **Rouge** (`e02abf6`, pivot fixe) : `opposition annulaire x0.9 / x1.0 / x1.1 : base hors du contour de 0.562 /
  0.566 / 0.570 cm` (idem auriculaire) — par le bord radial (v −3,741 contre −3,175). `1 failed, 4 passed`.
- **Avec le pivot mobile** : base à v = −2,869 (0,31 cm en dedans du bord radial) ; poses ouvertes inchangées
  (écart 0) et au bord (0,70 / 0,73 cm dehors, comme aujourd'hui). **Mais** bord proximal : × 0,9 dehors de 0,003 cm
  (§ 19.0, point 1) -> `echec_attendu` avec sa raison ; `test_seul_le_bord_proximal_retient_la_base` (vert) vérifie
  que c'est la seule raison : base ramenée au u minimal du contour = dedans avec le pivot engagé, dehors avec le pivot
  fixe.

### 19.4 Étape 4 — les trois oppositions avec le pivot mobile, paume rigide

Résidus en cm (× 0,9 / × 1,0 / × 1,1), arche engagée ; « exacte » = pince en position (< 1e-3 cm).

| pivot | index (face à face, °) | annulaire | auriculaire |
|---|---|---|---|
| fixe (= `306772b`) | exacte (89,25 / 87,20 / 85,30) | 2,134 / 2,063 / 2,093 | 1,176 / 0,926 / 0,620 |
| **mobile 1,075 (hypothèse)** | exacte (89,16 / 87,07 / 85,15) | **1,583 / 1,585 / 1,524** | 0,550 / 0,321 / 0,100 |
| −5 mm (0,575) | exacte (89,19 / 87,12 / 85,21) | 1,808 / 1,804 / 1,776 | 0,829 / 0,552 / 0,362 |
| +5 mm (1,575) | exacte (89,14 / 87,04 / 85,11) | 1,396 / 1,320 / 1,401 | 0,315 / 0,074 / exacte |

- **Part du pivot dans l'écart à l'annulaire : 0,55 / 0,48 / 0,57 cm** (2,13 / 2,06 / 2,09 -> 1,58 / 1,59 / 1,52) ; aux
  bornes ±5 mm : 0,33 / 0,26 / 0,32 cm et 0,74 / 0,74 / 0,69 cm. Auriculaire : 0,63 / 0,61 / 0,52 cm.
- Annulaire et auriculaire restent au coin du domaine (φ = 21,5°, α = 20°) ; résidu de l'annulaire en vecteur (× 1,0) :
  (−0,43, −1,12, −1,03) cm. Face à face de l'annulaire 96,7 / 97,6 / 94,9°.
- La pince reste exacte et en face à toutes les configurations ; elle demande moins de flexion de CMC
  (φ 11,24° -> 8,56° à × 1,0).
- Interpénétrations contrôlées : les 3 mêmes paires qu'au § 18.2 (barres MC4 / MC5 et pont MCP5 contre la plaque), à
  toutes les poses ; aucune nouvelle. Hors contrôle : le manchon de CMC (§ 19.0, point 2).
- **Aucune conclusion sur l'annulaire** : publié pour lecture.

### 19.5 Ce que Pepper doit trancher

1. **Le bord proximal** : la base du pouce (C, u = 2,6) est sous le début de la plaque (2,7). Avancer C, reculer la
   plaque côté radial, ou lire le contour sur une autre forme de paume (découpage du WIP, peau) ? Tant que rien ne bouge,
   « dans le contour » se joue à 0,01 cm.
2. **L'amplitude et la loi** (hypothèse) : 1,075 cm à la butée de flexion (0,87 cm aux oppositions, qui sont au bord du
   domaine réduit, φ = 21,5°), linéaire en φ seul. Faut-il viser ~1 cm à φ = 21,5° (amplitude 1,325 cm à la butée) ?
   Faut-il une composante w (« un peu vers la paume ») ?
3. **Le manchon de CMC dans la plaque** et **le manchon qui quitte son axe** : la paire `main` / `pouce_mc` doit-elle
   entrer dans le contrôle (au moins pour la plaque) ? Quelle mécanique pour un centre qui glisse ?

## 20. Le manchon, la translation du repère complet, la planche à deux pivots

Consigne (Tony, 2026-12-11, session 20). Paume RIGIDE (le découpage reste sur `wip-fr3dv2-27-paume-trois-zones`), arche
engagée du § 18.2, H2 = 0°, butées 25 / 17, marges et jeux inchangés. Pas de build, `enveloppes.json` non touché.
Mesure : `python -m fr3d.checks.mesure_pivot_mobile --processus 12` -> `mesures_pivot_mobile.json` (36 résolutions +
36 poses ouvertes, 94 s ; le champ `b5_au_commit` vaut `525f215` : la mesure a tourné sur le code non commité qui est
devenu le commit suivant, § 20.2).

### 20.0 Anomalies, en tête

1. **Les axes de Crisco ne passent pas par C** : même à pivot FIXE, le centre du manchon (C emporté par `pouce_mc`)
   s'écarte du centre de son axe de 0,24 à 0,46 cm selon la pose (0,265 cm à l'annulaire × 1,0 ; 0,42 cm en pose ouverte
   aux butées). C'est le cardan (dette § 10.6), pas le pivot : la translation du repère complet ramène l'écart DU PIVOT
   à zéro (§ 20.2), pas cet écart-là.
2. **Le manchon de CMC traverse la plaque rigide dès le pivot fixe** (0,031 / 0,033 / 0,037 cm à l'annulaire et à
   l'auriculaire) ; le pivot mobile le fait traverser aussi à la pince (jusqu'à 0,083 cm, 0,126 cm à +5 mm).
3. **La composante w est lue « vers la paume » = +w (palmaire)**, le sens du « légèrement en avant du plan de la
   paume » du § 19 ; le sens −w enfoncerait la base dans la plaque (w 0,96 -> 0,56 contre la face palmaire à 0,6).
   À confirmer (§ 20.6).
4. **Le contrôle du manchon vit dans la couche FR3DV2-27** (`pivot_mobile.exclusions`) : `cm.exclusions` (B5, build,
   `mesures_b5.json`) exclut toujours la paire `main` / `pouce_mc` ; l'y changer, c'est régénérer les artefacts du build.

### 20.1 Étape 1 — la paire `main` / `pouce_mc` entre dans le contrôle, rouge d'abord

`pivot_mobile.interpenetrations` balaie toutes les paires de pièces d'os différents non exclus, avec la PÉNÉTRATION en
cm (`collisions.profondeur` : plus grande distance à la surface de l'autre solide d'un sommet, ou d'un point d'arête,
qui est dedans). `pivot_mobile.exclusions` = celles du § 18.2 moins `main` / `pouce_mc`. Test générique
`test_manchon_de_cmc_controle` : toutes les poses de l'artefact (4 configurations × 3 oppositions × 3 longueurs) et les
poses ouvertes, toutes les paires de pièces des deux os.

ROUGE (`525f215`, axe et bras de CMC encore sur l'os `main`), maximum par paire et la pose où il est atteint :

| paire | pénétration | pose |
|---|---|---|
| `paume` / `pouce_cmc_manchon` | **0,235 cm** | +5 mm, opposition annulaire × 1,1 |
| `pouce_cmc_axe` / `pouce_cmc_manchon` | 0,173 cm | pivot mobile, pince × 1,0 |
| `pouce_cmc_axe` / `pouce_mc` | 0,234 cm | −5 mm, pince × 1,0 |
| `pouce_cmc_bras` / `pouce_mc` | 0,269 cm | +5 mm, pince × 1,0 |

(Ces chiffres sont ceux de l'ancienne loi, § 19.2.) Après le § 20.2 il reste **`paume` / `pouce_cmc_manchon`** : le test
est marqué `echec_attendu` avec la raison et les chiffres (plaque rigide ; forme de paume à venir).

### 20.2 Étape 2 — la translation déplace TOUT le repère de la CMC (HYPOTHÈSE)

- **Pas de source** : les déplacements publiés repérés portent sur le centre de CONTACT, pas sur le centre de rotation —
  pas cités.
- **Loi** : s(φ) = min(1, max(0, φ / 21,5°)), **21,5° = butée de flexion − marge CMC** (le bord du domaine du solveur,
  où sont les oppositions vers l'annulaire et l'auriculaire) ; **plafond** de 21,5° à la butée (26,5°) ; 0 en
  extension et au neutre. Translation = **s · (1,0 cm le long de +v + 0,2 cm le long de +w)** ; norme au plafond
  1,020 cm. Aucune butée ajoutée ni déplacée, aucun degré de liberté.
- **Ce qui bouge ensemble** : l'origine et les deux axes de Crisco (la translation est appliquée après les rotations de
  CMC aux trois os du pouce : rotation autour des axes translatés) ET l'axe matériel + le bras de CMC, passés sur l'os
  virtuel `pouce_cmc_repere` (exclusions : repère / `pouce_mc` partagent l'axe ; repère / `main` : le bras glisse dans
  la plaque, la coulisse reste une dette).
- **L'écart du manchon à son axe** (centre du manchon − centre de l'axe, cm ; × 1,0) :

| pose | pivot fixe | axe laissé sur `main` (§ 19) | repère entier translaté (§ 20) |
|---|---|---|---|
| opposition annulaire / auriculaire (φ 21,5°) | 0,265 | **0,966** | **0,265** |
| pince (φ 7,46°) | 0,278 | 0,328 | 0,278 |
| poses ouvertes | 0,336 / 0,420 | idem | idem (s = 0) |

  À toutes les poses de l'artefact (4 configurations × 3 longueurs, oppositions et poses ouvertes) l'écart « repère »
  est celui du pivot fixe à 1e-9 près (`test_repere_entier_translate`) : **la part due au pivot (0,70 cm à l'annulaire,
  jusqu'à 1,20 cm à +5 mm) a disparu** ; il reste le cardan (§ 20.0, point 1).
- **Résidus** (cm, × 0,9 / × 1,0 / × 1,1) :

| pivot | index (pince) | annulaire | auriculaire |
|---|---|---|---|
| fixe (= `306772b`) | exacte | 2,134 / 2,063 / 2,093 | 1,176 / 0,926 / 0,620 |
| **mobile 1,0 cm + 0,2 w (hypothèse)** | exacte | **1,389 / 1,341 / 1,391** | 0,361 / 0,077 / exacte |
| −5 mm (0,5 cm) | exacte | 1,668 / 1,630 / 1,629 | 0,667 / 0,413 / 0,133 |
| +5 mm (1,5 cm) | exacte | 1,016 / 1,098 / 1,152 | exacte |

  Part du pivot à l'annulaire : **0,745 / 0,722 / 0,702 cm** (−5 mm : 0,466 / 0,433 / 0,464 ; +5 mm : 1,118 / 0,966 /
  0,941). La pince reste exacte et demande moins de flexion de CMC (φ 11,24° -> 7,46° à × 1,0). Annulaire au coin du
  domaine (φ = 21,5°, α = 20°). Face à face de l'annulaire 95,3 / 93,2 / 91,7°.

### 20.3 Étape 3 — le test du contour, avec la marge de 0,2 cm

Ni C ni la plaque ne sont déplacés. `test_base_du_pouce_dans_le_contour` exige la base à **au moins 0,2 cm dans le
contour** en opposition vers un doigt cubital : **ROUGE**, `echec_attendu` (contour = plaque RIGIDE, pas la forme de
paume à venir). Base de l'annulaire : u 2,697 / 2,708 / 2,718 contre le bord proximal à 2,7 -> à −0,003 / +0,008 /
+0,018 cm dans le contour, **déficit 0,203 / 0,192 / 0,182 cm** (auriculaire × 1,1 : 0,183). Le bord radial n'est plus
en cause (v −2,74, 0,43 cm en dedans). `test_seul_le_bord_proximal_retient_la_base` (vert) : base ramenée à u minimal +
0,2 -> à 0,2 cm dedans avec le pivot engagé, pas avec le pivot fixe. **Poses ouvertes** : `test_pose_ouverte_base_au_bord`
(vert, séparé pour rester vu) : base inchangée (écart nul) et hors du contour, 0,68 à 0,75 cm, comme aujourd'hui.

### 20.4 Étape 4 — interpénétrations de la main entière, refaites

Toutes les paires de pièces de la main (B5, 6 512 paires contrôlées par pose), manchon inclus, arche engagée.
Pénétration en cm (× 0,9 / × 1,0 / × 1,1) ; mêmes valeurs aux trois oppositions pour les trois premières lignes (elles
ne dépendent que de l'arche) :

| paire en défaut | pivot fixe | pivot mobile | −5 mm | +5 mm |
|---|---|---|---|---|
| `annulaire_mc` / `paume` (os `annulaire_mc_arche` / `main`) | 0,309 / 0,309 / 0,308 | idem | idem | idem |
| `auriculaire_mc` / `paume` | 0,221 / 0,131 / 0,041 | idem | idem | idem |
| `auriculaire_mcp_pont` / `paume` | 0,157 / 0,124 / 0,071 | idem | idem | idem |
| `paume` / `pouce_cmc_manchon`, pince | — | 0,057 / 0,071 / 0,083 | 0,014 / 0,032 / 0,046 | 0,080 / 0,104 / 0,126 |
| `paume` / `pouce_cmc_manchon`, annulaire | 0,031 / 0,033 / 0,037 | 0,009 / 0,033 / 0,057 | 0,009 / 0,031 / 0,053 | 0,009 / 0,033 / 0,057 |
| `paume` / `pouce_cmc_manchon`, auriculaire | 0,031 / 0,033 / 0,037 | 0,009 / 0,033 / 0,074 | 0,009 / 0,031 / 0,053 | 0,010 / 0,054 / 0,083 |

Poses ouvertes (neutre, butées, coin du domaine) : les trois paires d'arche seules, pas de manchon. Les paires
axe / manchon, axe / `pouce_mc`, bras / `pouce_mc` du rouge du § 20.1 sont celles du repère et du 1ᵉʳ métacarpien qui
partagent l'axe (exclues, comme l'était `main` / `pouce_mc`).

### 20.5 Étape 5 — la planche pour Tony

`docs/FR3DV2-27-planche-pivot-mobile/planche_pivot_fixe_mobile.png` (LISEZMOI à côté) : pivot fixe / pivot mobile, trois
oppositions, de face et de trois-quarts, main entière avec poignet et début d'avant-bras, barre de 2 cm, base du pouce
entourée sur les douze images, étiquettes dans la marge grise ; légende : résidus de l'annulaire dans les deux colonnes
et sensibilité ± 5 mm, lus dans l'artefact. Poses relues (base à ≤ 4,8·10⁻⁵ cm de l'artefact). **Aucune conclusion sur
l'annulaire** : publié, Tony regarde.

### 20.6 Étape 6 et ce que Pepper doit trancher

- `test_pose_repos_pouce::test_toute_scene_qui_monte_b5_est_couverte` : **laissé rouge**, ce n'est pas une déclaration
  oubliée. Il échoue sur `pieces == {"scene_epaule_poignet"}` (`planche_oppositions_arche` appelle `B5.pieces(` ; seul
  `scene_epaule_poignet` y a droit), et l'ajouter à `SCENES` ferait échouer `test_chaque_scene_monte_le_pouce_au_repos`
  (cette planche pose le pouce en opposition, pas au repos). La nouvelle planche passe par `pivot_mobile.pieces_posees`
  (module de contrôle) et n'ajoute pas de cas — même situation de fond : une planche d'oppositions n'entre pas dans le
  modèle de ce test (il faudrait une liste des scènes « pouce posé » à part).

À trancher :
1. **Le sens de la composante w** (+w palmaire retenu, § 20.0 point 3) et son chiffre (0,2 cm).
2. **Le manchon dans la plaque rigide** : 0,03 cm à pivot fixe, jusqu'à 0,08 cm (0,13 à +5 mm) avec le pivot mobile —
   accepté jusqu'à la paume en trois zones, ou à corriger avant ?
3. **Le cardan** : le centre du manchon s'écarte de son axe de 0,24 à 0,46 cm même à pivot fixe (axes de Crisco hors
   de C) ; et la coulisse du repère (bras qui glisse dans la plaque) : quelle mécanique ?
4. **Le bord proximal** (§ 19.5, point 1) : déficit ~0,2 cm sur la marge, à relire sur la vraie forme de paume.
5. **La paire `main` / `pouce_mc` dans `cm.exclusions`** (B5, build) : à ouvrir au moment de la régénération unique.
   → traité au § 21 (contrôle du cœur, pièce à pièce, sans régénération).

## 21. La paire `main` / `pouce_mc` dans le cœur de B5, les deux dettes, la suite complète

Consigne (Tony / Pepper, 2026-12-11, session 21). Paume RIGIDE (découpage parqué sur `wip-fr3dv2-27-paume-trois-zones`,
`e89bd2b`), pas de build, pas d'enveloppes, pas de régénération ; C, la plaque, la marge 0,21, le jeu 0,03, le plancher
0,10, les butées 25 / 17, la MCP de l'auriculaire (0,87), les tests 482 / 491 : non touchés.

### 21.0 Anomalies, en tête

1. **Le trou du garde-fou était dans le cœur, pas dans la couche FR3DV2-27** : `cm.interpenetrations` (build « B5 4 /
   5 / 6 », `test_main`, `mesure_pince_*`) sautait la paire d'os `main` / `pouce_mc` EN BLOC ; seul `pivot_mobile`
   (§ 20.1) la regardait, de loin, sur ses propres poses.
2. **Au cœur, la paire touche aussi par les pièces de l'articulation**, pas seulement par la plaque : axe de CMC /
   barre du 1ᵉʳ métacarpien **0,058 cm dès le REPOS**, jusqu'à 0,255 cm (coin CMC +26,5 / −17) ; bras de CMC / barre
   jusqu'à 0,268 cm (coin +26,5 / +25) ; axe / manchon 0,12 à 0,17 cm partout. Ce sont les pièces qui restent dans leur
   axe de construction (cardan, dette FR3DV2-26 § 10.6) ; elles sont exclues **par pièce**, écrites et chiffrées (§ 21.1).
3. **Le SHA de la consigne (`ff6677`) n'existe pas** dans le dépôt : la tête de `fr3dv2-27-arche-palmaire` était
   `13a8a92` (§ 20.4-20.6) ; c'est d'elle qu'on part.
4. **Ce qu'on appelait « le 40ᵉ test qui bloque »** : voir § 21.3.

### 21.1 Étape 1 — la paire dans le contrôle du cœur, rouge puis vert

`fr3d/checks/main.py` : la paire d'os reste dans `exclusions()` (os qui partagent un axe ; c'est la liste écrite dans
`mesures_b5.json` et comparée par le build « B5 7 » — elle ne change qu'à la régénération unique), mais
`interpenetrations` ne la saute plus : elle la contrôle **pièce à pièce**, au même niveau que les autres paires.
Exclues : `PIECES_CMC_SUR_MAIN` = (`pouce_cmc_axe`, `pouce_cmc_bras`) contre l'os `pouce_mc` (l'articulation elle-même,
comme le repère dans `pivot_mobile.exclusions`). Tolérée : `paume` / `pouce_cmc_manchon` jusqu'à
`SEUIL_MANCHON_PLAQUE_CM` = **0,08 cm** ; au-delà, la ligne sort avec sa pénétration en cm. Tout le reste de l'os `main`
est contrôlé contre tout `pouce_mc`.

Test : `tests/test_main.py::TestCollisions::test_main_pouce_mc_dans_le_coeur` — poses du cœur (repos, poing, quatre coins
de la CMC, pince et oppositions annulaire / auriculaire × 0,9 / 1,0 / 1,1), toutes les paires de pièces des deux os
mesurées indépendamment (`collisions.profondeur`) ; chaque traversée doit être vue par `cm.interpenetrations`, sauf la
tolérance écrite (le seuil est écrit dans le test, dans sa docstring et dans `cm` ; les deux doivent être égaux).

**Pénétration `paume` / `pouce_cmc_manchon` au cœur (pivot fixe, sans arche), cm** — la seule paire hors articulation :

| pose | × 0,9 | × 1,0 | × 1,1 |
|---|---|---|---|
| opposition annulaire | 0,031 | 0,033 | **0,037** |
| opposition auriculaire | 0,031 | 0,033 | **0,037** |
| coin CMC +26,5 / +25 | 0,024 (× 1,0) | | |
| repos, poing, pince, trois autres coins | 0 | 0 | 0 |

ROUGE (`729027d`, `main.py` d'origine) puis VERT : chiffres et commandes au § 21.4.

### 21.2 Étape 2 — les deux dettes, et le déficit annoté

- **Manchon / plaque de paume : 0,03 à 0,08 cm TOLÉRÉS**, dette connue, en attendant la paume en trois zones.
  Chiffres par pose : au cœur, le tableau ci-dessus (max 0,037 cm) ; couche du pivot mobile, tableau du § 20.4
  (pivot mobile : pince 0,057 / 0,071 / **0,083**, annulaire 0,009 / 0,033 / 0,057, auriculaire 0,009 / 0,033 / 0,074 ;
  +5 mm jusqu'à 0,126). Le test du pivot mobile (`test_manchon_de_cmc_controle`) reste en échec attendu : son maximum
  (0,083) passe le seuil de 0,003 cm. **CONDITION DE SORTIE : après le découpage, cette traversée doit être NULLE** ;
  on retire alors la tolérance (`cm.SEUIL_MANCHON_PLAQUE_CM`, `PAIRE_TOLEREE`, et le seuil du test), et le test du cœur
  doit rester vert sans elle ; l'échec attendu du pivot mobile doit passer (marqueur retiré).
- **Écart du cardan : 0,24 à 0,46 cm** entre le centre du manchon et les axes de Crisco → **dette FR3DV2-26 § 10.6**
  (mise à jour là-bas avec les contacts mesurés au § 21.0, point 2). **Non traité ici. Pour le bras glissant, on garde
  la translation du repère entier (§ 20.2) : aucune nouvelle mécanique.**
- **Le déficit de 0,2 cm au bord proximal** (`test_base_du_pouce_dans_le_contour`, 0,203 / 0,192 / 0,182 cm) **reste
  ROUGE et honnête** : il se relira sur **le contour de la zone thénar après le découpage**, **sans toucher à C ni à la
  plaque**. Écrit à côté du test (`tests/test_pivot_mobile.py`) : personne ne « corrige » le chiffre en attendant.

### 21.3 Étape 3 — la suite complète, jusqu'à la dernière ligne

- **Délai par test** : `pytest-timeout` n'est pas installé (Python 3.12 de la machine ; ni `xdist`, ni `httpx`).
  `tests/conftest.py` : un minuteur injecte `DelaiDepasse` dans le fil principal (`PyThreadState_SetAsyncExc`) ; le
  test coupé ÉCHOUE avec son nom et la suite CONTINUE. `FR3D_DELAI_TEST` (s, défaut 1800, 0 = sans) ; s'efface si
  `pytest-timeout` est présent. La CI (`build.py --sans-blender`, unittest) ne lit pas ce fichier : rien n'y change.
  Contrôlé sur un test jetable (`while True`, délai 2 s) : coupé à 2,04 s, le test suivant passe.
- **Le « 40ᵉ test qui bloque »** : `tests/test_colonne_cou.py::TestPlusieursSegments::test_colonne_et_cou_repartis`
  (41ᵉ dans l'ordre de collecte, index 40). **151 s**, le plus long de la suite ; il **ne bloque pas**, il calcule :
  `colonne.butees_par_rotule` balaie la butée de chaque rotule × chaque mouvement de A1 et A4 par collisions en Python
  pur (mis en cache au premier appel : c'est lui qui paie). Ni attente réseau, ni verrou, ni boucle sans fin ; **pas
  `httpx`** (aucun test de ce dépôt ne l'importe ; FRDY-248 n'est pas concerné). Les « 15 min » de la session 20 ne
  sont pas reproduits (151 s ici, même machine) ; leur cause n'est pas établie (la commande exacte de ce lancement
  n'est pas dans l'archive) — une charge concurrente sur la machine est l'hypothèse la plus simple, non vérifiée.
- **Suite de base allée au bout** (`13a8a92` + le test rouge collecté avant, sans délai ;
  `python -m pytest tests -v --durations=0 -o faulthandler_timeout=180`) : **1 failed, 741 passed, 1 skipped,
  5 xfailed en 1 218 s (20 min 17 s)**. Le seul échec est le rouge connu du § 20.6
  (`test_pose_repos_pouce::TestCouvertureDesScenes::test_toute_scene_qui_monte_b5_est_couverte`). Plus longs : colonne
  151 s, `test_pince_dans_les_butees` 135 s, `test_marge_lue_sur_la_pince_retenue` 134 s, `test_pince_survit_aux_longueurs`
  132 s, `test_jeu_minimal_sur_toute_l_amplitude` 92 s.
- **Suite finale allée au bout** (`749435e`, délai par test actif, même commande) : **1 failed, 743 passed, 1 skipped,
  5 xfailed en 1 398 s (23 min 18 s)** ; aucun test coupé par le délai ; seul échec : le même rouge connu du § 20.6.
  Les deux tests de plus sont ceux du § 21.1 ; `test_main_pouce_mc_dans_le_coeur` coûte **175 s** (il résout la pince
  et les oppositions aux trois longueurs) : c'est désormais le plus long de la suite.

### 21.4 Rouge, vert, commandes

- **Rouge** (`729027d`, test seul sur le `main.py` d'origine, worktree détaché) :
  `python -m pytest tests/test_main.py::TestCollisions::test_main_pouce_mc_dans_le_coeur` → **1 failed** :
  7 traversées `paume` / `pouce_cmc_manchon` non vues par `cm.interpenetrations`, de 0,024 cm (coin CMC +26,5 / +25)
  à **0,037 cm (opposition auriculaire × 1,1)** — le maximum et sa pose sont dans le message.
- **Vert** (`e8facf0`) : `tests/test_main.py::TestCollisions` → 5 passed (puis 6 avec
  `test_rouge_seuil_du_manchon_mord` : seuil abaissé à 0,01 → la ligne sort avec « 0.024 cm > 0.01 cm »).
  `TestPoingPince` + `tests/test_pivot_mobile.py` → 15 passed, 2 xfailed (le contour et le manchon du pivot mobile,
  échecs attendus inchangés).
- Ce qui reste à trancher : (1) le maximum du pivot mobile (0,083 cm à la pince × 1,1) dépasse de 0,003 cm le haut de
  la plage tolérée de 0,08 cm — on laisse l'échec attendu, ou on lit la plage comme « 0,03 à 0,08 au cœur » (ce qui
  est fait ici) ? (2) La liste `exclusions` de `mesures_b5.json` garde la paire d'os `main` / `pouce_mc` : à remplacer
  par la règle par pièce au moment de la régénération unique (et le contrôle Blender de `scene_mains.py`, qui lit
  `cm.exclusions` directement, à aligner à ce moment-là). (3) Le coût de 175 s du nouveau test, si la CI (60 min,
  suite à 1 519 s sur le runner) devient juste.

## 22. Le pivot va jusqu'à l'axe de l'index ; le recouvrement de l'auriculaire

Consigne (Tony, 2026-12-11, session 22) : le glissement va dans le bon sens mais pas assez loin ; le pivot doit arriver
sur la ligne de l'axe du 2ᵉ métacarpien ; et en opposition vers l'auriculaire il faut un RECOUVREMENT (l'auriculaire
replié glisse sous presque toute la longueur du pouce), pas un simple contact. Paume RIGIDE (découpage parqué sur
`wip-fr3dv2-27-paume-trois-zones`), pas de build, pas d'enveloppes, pas de régénération unique ; C, la plaque, la marge
0,21, le jeu 0,03, le plancher 0,10, les butées 25 / 17, la MCP de l'auriculaire (0,87), les tests 482 / 491, H2 = 0° :
non touchés. Départ : tête réelle `193471a` (§ 21.3-21.4). Mesure :
`python -m fr3d.checks.mesure_pivot_mobile --processus 15` -> `mesures_pivot_mobile.json` (5 configurations × 3
oppositions × 3 longueurs + poses ouvertes).

### 22.0 Anomalies, en tête

1. **Dans B5, l'axe du 2ᵉ métacarpien est la colonne de l'index (v = −2,625, parallèle à u) et le pivot à 1 cm en
   était déjà à 0,12 cm** : C en opposition vers l'annulaire est à 0,112 / 0,116 / 0,121 cm de la droite (× 0,9 / 1,0 /
   1,1), pas « loin ». La distance mesurée C ↔ axe (1,116 cm à × 1,0) ne dépasse le 1 cm que de **0,116 cm** : la
   nouvelle amplitude déplace la base de 1,2 mm de plus, ce qui ne se voit presque pas sur la planche. Ce que Tony voit
   « nettement à gauche » n'est donc pas la base par rapport à l'axe MC2 de B5 (la base est au coin proximal-radial de la
   plaque, u = 2,71 contre 2,7, et le 1ᵉʳ métacarpien part vers la gauche) — voir la planche du § 22.6, où l'axe est
   tracé. **Si l'axe visé est l'axe anatomique du 2ᵉ métacarpien** (oblique, vers le carpe), il n'existe pas dans B5
   (métacarpiens parallèles à u) : c'est à trancher (§ 22.7).
2. **Le « 0,872 cm de course » de la consigne date du § 19** (ancienne loi, s = 0,811 à φ = 21,5°). Depuis le § 20.2,
   la base va jusqu'au bout de son 1 cm aux oppositions vers l'annulaire et l'auriculaire (s = 1 à φ = 21,5°).
3. **Le recouvrement est NUL dans toutes les configurations** (§ 22.4) : dans B5, l'auriculaire replié à sa MCP est un
   poteau qui monte jusqu'à w ≈ 8 cm, le pouce opposé passe à w 4 à 7 cm, et là où les deux se superposent (MCP à 60°)
   le pouce est SOUS le doigt, pas dessus.
4. **Piège de mesure (corrigé dans la mesure, pas dans le code de contrôle)** : `arche_flexion.pieces_posees` réinstalle
   l'arche puis la DÉSINSTALLE (`installer(None)`) ; tout ce qui est lu après elle dans le même processus est lu SANS
   l'arche (le pivot reste). Le recouvrement est donc calculé avant les interpénétrations dans
   `mesure_pivot_mobile.tache`. Les lectures existantes du pouce ne sont pas touchées (l'arche ne porte que les rayons
   4-5).

### 22.1 Étape 1 — la distance qui devient l'amplitude, HYPOTHÈSE (consigne Tony, alignement index)

- **Axe du 2ᵉ métacarpien** (`pivot_mobile.axe_mc2`) : LU dans B5, la barre `index_mc` de l'os `main` (de `fin − 0,3`
  au centre de la MCP de l'index), prolongée : la droite v = −2,625 (= −1,5 entraxe), w = 0, parallèle à u
  (`test_axe_mc2_lu_dans_b5` : tous les sommets de la barre à ≤ son rayon de la droite).
- **C en opposition vers l'annulaire, pivot fixe** : le solveur la pose au coin du domaine (φ = 21,5°, α = 20°) aux trois
  longueurs (`pose_plafond`, vérifié dans l'artefact par `test_amplitude_lue_sur_l_annulaire_a_pivot_fixe`) ; C =
  (2,708, −3,741, 0,762) à × 1,0.
- **Distance dans le plan de la paume, C ↔ axe MC2 = amplitude** (`amplitude_alignee`, la course le long de +v qui
  amène C sur la droite) : **1,112 / 1,116 / 1,120 cm** (× 0,9 / 1,0 / 1,1), soit **+0,112 / +0,116 / +0,120 cm**
  sur le 1 cm du § 20.2. Statut : **« hypothèse (consigne Tony, alignement index) »** (`STATUT_ALIGNEMENT`).
- **Sensibilité ±5 mm** sur l'amplitude : 0,612 / 0,616 / 0,620 cm et 1,612 / 1,616 / 1,620 cm. Résidus (cm,
  × 0,9 / 1,0 / 1,1) :

| pivot | amplitude (× 1,0) | index (pince) | annulaire | auriculaire |
|---|---|---|---|---|
| fixe (= `306772b`) | 0 | exacte | 2,134 / 2,063 / 2,093 | 1,176 / 0,926 / 0,620 |
| 1 cm (§ 20.2) | 1,000 | exacte | 1,389 / 1,341 / 1,391 | 0,361 / 0,077 / exacte |
| **aligné sur l'index** | **1,116** | exacte | **1,301 / 1,259 / 1,350** | **0,250 / exacte / exacte** |
| aligné −5 mm | 0,616 | exacte | 1,593 / 1,627 / 1,553 | 0,606 / 0,333 / 0,064 |
| aligné +5 mm | 1,616 | exacte | 0,946 / 1,025 / 1,073 | exacte / exacte / exacte |

  La pince reste exacte et en face (face à face 88,3 / 86,3 / 84,4°), avec moins de flexion de CMC (φ 7,13 / 7,26 /
  7,33°). Annulaire au coin du domaine (φ = 21,5°, α = 20°), face à face 95,5 / 93,4 / 89,5°. Auriculaire : touche à
  × 1,0 (φ = 21,30°) et × 1,1 (φ = 19,14°), il manque 0,250 cm à × 0,9. **Aucune conclusion sur l'annulaire.**

### 22.2 Étape 2 — la loi ne change pas

s(φ) = min(1, max(0, φ / 21,5°)) (démarre tôt, plafond à l'opposition vers l'annulaire), translation
s · (A · v + 0,2 · w), repère ENTIER (origine, axes de Crisco, axe + bras + manchon) — seul A change (1,0 -> 1,116 cm à
× 1,0). Aucune butée ajoutée ni déplacée, aucune articulation libre. **Par-dessus la paume** :
`test_composante_w_par_dessus_la_paume` (vert) — la composante w de la translation est ≥ 0 (palmaire) à toute flexion
de −30 à +30° ; à chaque opposition de l'artefact la base est montée de exactement s · 0,2 cm par rapport au pivot fixe
et reste au-dessus de la face palmaire de la plaque (w 0,94 à 0,99 contre 0,6). Le manchon, lui, entame la plaque (§ 22.5)
— c'est la plaque rigide, pas la composante w.

### 22.3 Étape 3 — le test de l'alignement, rouge puis vert

`tests/test_pivot_aligne.py::test_c_sur_l_axe_du_2e_metacarpien` (générique : oppositions vers un doigt cubital lues
dans l'artefact, C calculé par le code, axe lu dans B5 ; tolérance 0,2 cm, `TOLERANCE_AXE_CM`).

- **Distance hors axe avant** (cm, × 0,9 / 1,0 / 1,1) — pivot fixe : annulaire et auriculaire **1,112 / 1,116 / 1,120** ;
  pivot à 1 cm : annulaire 0,112 / 0,116 / 0,121, auriculaire 0,112 / 0,116 / **0,209**.
- **ROUGE** (`2083e96`, pivot engagé à 1 cm) : `opposition auriculaire x1.1 : C à 0.209 cm de l'axe du 2e métacarpien
  (tolérance 0.2 cm)` — 1 failed, 2 passed. (L'auriculaire × 1,1 touche avant le plafond, φ = 19,74°, s = 0,92 : la base
  n'a pas fini sa course.)
- **VERT** (pivot aligné) : annulaire **0,000 / 0,000 / 0,000**, auriculaire **0,000 / 0,011 / 0,132** (× 1,1 touche à
  φ = 19,14°, s = 0,89). Aux bornes ±5 mm : 0,500 partout, sauf l'auriculaire à +5 mm (0,442 / 0,282 / 0,146 : il touche
  avant le plafond).

### 22.4 Étape 4 — le recouvrement de l'auriculaire, mesuré, sans cible

**Critère** (`pivot_mobile.recouvrement_auriculaire`, indicateur de forme, pas un critère de réussite) : la longueur
(cm) de l'axe du pouce (ligne brisée C -> MCP -> IP -> bout, centres de B5 emportés par les os du pouce, échantillonnée
tous les 0,01 cm) qui passe AU-DESSUS de l'auriculaire replié : vu de la paume (projection le long de w), le point
tombe dans l'empreinte du doigt (distance dans (u, v) à l'axe d'une phalange ≤ son rayon) ET il est du côté palmaire
(w du pouce > w de l'axe du doigt en dessous). **Pose de référence = celle des photos** (`pose_photos`) : le pouce de
l'opposition vers l'auriculaire (artefact, chaque configuration), l'auriculaire **replié à sa MCP** (90°, la cible de
flexion ; IPP et IPD droites), les autres doigts tendus, pivot et arche installés. Balayage de la MCP à 30 / 45 / 60 /
75° pour la forme.

Rapporté à côté des distances (cm, × 0,9 / 1,0 / 1,1 ; « superposé » = vu de la paume, dessus ou dessous) :

| pivot | résidu annulaire | résidu auriculaire | pince (face à face, °) | **recouvrement, MCP 90° (réf.)** | superposé, MCP 60° (pouce − doigt en w) |
|---|---|---|---|---|---|
| fixe | 2,134 / 2,063 / 2,093 | 1,176 / 0,926 / 0,620 | 89,2 / 87,2 / 85,3 | **0 / 0 / 0** | 0 / 0 / 0,09 (−0,95) |
| 1 cm | 1,389 / 1,341 / 1,391 | 0,361 / 0,077 / exacte | 88,2 / 86,3 / 84,4 | **0 / 0 / 0** | 0 / 0,39 / 0,47 (−0,82 à −0,60) |
| aligné | 1,301 / 1,259 / 1,350 | 0,250 / exacte / exacte | 88,3 / 86,3 / 84,4 | **0 / 0 / 0** | 0 / 0,43 / 0,47 (−0,84 à −0,60) |
| aligné −5 mm | 1,593 / 1,627 / 1,553 | 0,606 / 0,333 / 0,064 | 88,2 / 86,2 / 84,4 | 0 / 0 / 0 | 0 / 0,09 / 0,48 |
| aligné +5 mm | 0,946 / 1,025 / 1,073 | exacte | 88,3 / 86,3 / 84,5 | 0 / 0 / 0 | 0 / 0,43 / 0,48 |

**Le recouvrement est nul partout, à toutes les MCP balayées (30 à 90°).** À 90° (référence), l'auriculaire replié est
un poteau palmaire de ~7,4 cm (bout à w ≈ 8,3 cm, × 1,0) ; le pouce opposé passe à w 4 à 7 cm à côté, sans se
superposer. La seule superposition est à MCP 60° (0,4 à 0,5 cm) — et le pouce y est **sous** le doigt (0,6 à 0,95 cm plus
près de la paume), l'inverse des photos. Le pivot aligné ne change pas ce tableau (au plus +0,04 cm de superposition
à 60°). Indicateur de forme, aucune cible : il dit que la géométrie de B5 ne produit pas le geste des photos.

### 22.5 Étape 5 — les pénétrations, rapportées, pas corrigées

Toutes les paires de pièces de la main (6 512 paires contrôlées par pose), arche engagée, pénétration en cm
(× 0,9 / × 1,0 / × 1,1). **Aucune paire nouvelle.** Aucune marge, aucun jeu, aucun seuil n'a bougé ; c'est le découpage
de la paume qui les traitera.

| paire en défaut | pose | fixe | 1 cm (avant) | **aligné (après)** | −5 mm | +5 mm |
|---|---|---|---|---|---|---|
| `annulaire_mc` / `paume` | toutes | 0,309 / 0,308 / 0,308 | idem | idem | idem | idem |
| `auriculaire_mc` / `paume` | toutes | 0,221 / 0,131 / 0,041 | idem | idem | idem | idem |
| `auriculaire_mcp_pont` / `paume` | toutes | 0,157 / 0,123 / 0,071 | idem | idem | idem | idem |
| `paume` / `pouce_cmc_manchon` | pince | — | 0,057 / 0,071 / 0,083 | **0,073 / 0,089 / 0,089** | 0,018 / 0,039 / 0,057 | 0,088 / 0,105 / 0,128 |
| `paume` / `pouce_cmc_manchon` | annulaire | 0,031 / 0,033 / 0,037 | 0,009 / 0,033 / 0,057 | **0,009 / 0,033 / 0,057** | 0,016 / 0,041 / 0,066 | 0,009 / 0,033 / 0,057 |
| `paume` / `pouce_cmc_manchon` | auriculaire | 0,031 / 0,033 / 0,037 | 0,009 / 0,033 / 0,073 | **0,009 / 0,035 / 0,079** | 0,016 / 0,041 / 0,066 | 0,016 / 0,059 / 0,084 |

Poses ouvertes (neutre, butées, coin du domaine) : les trois paires d'arche seules, mêmes valeurs, pas de manchon.
Le maximum manchon / plaque passe de 0,083 à **0,089 cm** (pince × 1,0 et × 1,1) : `test_manchon_de_cmc_controle` reste
en **échec attendu, tel quel** (raison mise à jour avec les chiffres ; la tolérance de 0,08 cm n'a pas bougé). Au cœur
de B5 (pivot fixe, `test_main_pouce_mc_dans_le_coeur`), rien ne change (max 0,037 cm).

### 22.6 Étape 6 — la planche à trois colonnes

`docs/FR3DV2-27-planche-pivot-aligne/planche_pivot_aligne.png` (LISEZMOI à côté ; rendu
`planche_pivot_mobile.py --configs pivot_fixe,pivot_1cm,pivot_mobile`, 18 images en 38,9 s ; légendes
`legendes_pivot_aligne.py`) : **trois colonnes** (pivot fixe, pivot à 1 cm, pivot aligné sur l'index), les trois
oppositions, de face et de trois-quarts, main entière avec poignet B4 et début d'avant-bras, barre de 2 cm, base du
pouce entourée sur les dix-huit images (même cercle), **axe du 2ᵉ métacarpien en trait fin sur les vues de face**
(droite de `axe_mc2` projetée par la caméra du rendu), étiquettes dans la marge grise. Légende (tout lu dans l'artefact) :
amplitude retenue et sensibilité ±5 mm, résidus de l'annulaire et de l'auriculaire dans les trois colonnes, distance de
C à l'axe, recouvrement en cm. Poses relues : base à ≤ 4,8·10⁻⁵ cm de l'artefact. Sur la planche, le trait de l'axe
passe sur la colonne de l'index ; le cercle de la base est dessus dès la colonne 1 cm (0,12 cm) et exactement dessus
dans la colonne alignée. L'artefact porte `b5_au_commit` = `2083e96` : la mesure a tourné sur le code non commité qui
est devenu `60cba28`. **Aucune conclusion sur l'annulaire.**

### 22.7 Ce que Pepper doit trancher

1. **Quel axe du 2ᵉ métacarpien ?** Celui de B5 (colonne de l'index, parallèle à u) est déjà atteint à 0,12 cm près
   par le pivot à 1 cm ; l'amplitude alignée n'ajoute que 1,2 mm. Si Tony vise l'axe ANATOMIQUE (oblique, base du MC2
   plus proche du carpe et du trapèze), il faut d'abord le définir dans B5 (aujourd'hui les métacarpiens sont
   parallèles), et l'amplitude serait autre.
2. **Le recouvrement est nul** : la géométrie de B5 (auriculaire replié à sa MCP = poteau palmaire de ~7 cm ; pouce
   opposé haut au-dessus de la paume) ne produit pas le geste des photos. Faut-il une autre pose de référence
   (auriculaire replié en entier, MCP + IPP + IPD), une autre définition (le long du pouce, distance au doigt < seuil),
   ou est-ce le signe qu'il manque un degré de forme (arche plus creuse, MCP de l'auriculaire qui converge) ?
3. **Le maximum manchon / plaque à 0,089 cm** (pince) : il reste au-dessus de la tolérance de 0,08 cm ; l'échec attendu
   reste, conformément à la note du § 21.4.
4. **L'auriculaire à × 0,9 ne touche pas** (0,250 cm) avec le pivot aligné ; il touche à × 1,0 et × 1,1.

## 23. L'éventail k, MC1 au repos réorienté, la planche à deux modèles

Décisions de Pepper appliquées telles quelles : une seule variable k, pivot sur la colonne de MC3 ; k balayé de 0 à 45°,
41° central (± 3,7°), 34,4° borne basse ; MC1 au repos à 48° / 39° (± 7° / ± 9°) ; point de convergence NON implanté.
Code : `fr3d/checks/eventail.py` (installé dans le processus, comme l'arche et le pivot : B5 n'est pas modifiée),
mesure : `python -m fr3d.checks.mesure_eventail --jeu balayage|fin|coins|longueurs [--k 10]` ->
`fr3d/articulations/mesures_eventail.json`. Statut de l'éventail : **« hypothèse calée sur Moore et Crisco 2007,
moignons proximaux »** (HYP-ÉVENTAIL-1). Aucune butée, aucun seuil, aucune marge, aucun jeu touché ; ni `C`, ni la
plaque, ni la MCP de l'auriculaire (0,87), ni les tests 482 / 491.

### 23.0 Anomalies, en tête

1. **L'éventail autour d'un pivot commun à la base de MC3 ÉLOIGNE les doigts 4-5 du pouce.** Le pivot (base de MC3 de
   Buchholz) est à u = 1,31 cm, EN AMONT de la plaque de paume (début 2,7 cm). Une rotation rigide de chaque rayon
   autour de ce point déplace les têtes : à k = 41°, MCP de l'index −2,27 cm en v (vers le pouce) et −1,04 en u, MCP de
   l'auriculaire +1,66 cm en v et −1,57 en u ; la largeur aux MCP passe de 5,25 à 9,18 cm, et les barres de l'index et de
   l'auriculaire SORTENT de la plaque. Les résidus annulaire et auriculaire montent de façon MONOTONE avec k (tableau
   § 23.2). **Aucune valeur de la plage mesurée (34,4-44,7°) ne garde l'auriculaire** : 1,44 à 2,19 cm (MC1 48 / 39).
   Le jeu de Brown mesure des segments PROXIMAUX convergents (têtes à peu près fixes, bases qui se rapprochent) ; un
   éventail qui garde les têtes (pivot à la MCP) ne serait pas celui décidé. À trancher (§ 23.7).
2. **Le recouvrement à la MCP de référence (90°, § 22.4) est nul pour TOUT k de 0 à 45° et pour les deux MC1.** Le
   seul recouvrement > 0 est à **MCP 60°** (pas à 55 ni à 65°), avec MC1 48 / 39°, à × 1,0 seulement (0 à × 0,9 et
   × 1,1), et à deux coins de sensibilité MC1 sur huit. Le k retenu (10°) l'est donc sur une lecture à MCP 60°, pas
   sur la référence ; le test du recouvrement reste en échec, sa définition n'a pas bougé.
3. **48° / 39° ne sont pas les moyennes SANS les sujets exclus.** 48,1 ± 6,9° / 39,1 ± 8,7° sont les moyennes à SIX
   sujets (22985 et 28528 compris, estimateur A, `synthese_6sujets.json`). Sans eux (13586, 14931, 33508, 39870) :
   **50,4 ± 5,4° / 41,9 ± 3,2°** (estimateur B : 51,7 ± 14,5° / 46,2 ± 1,6°). Appliqué tel que décidé (48 / 39), noté ;
   les quatre-sujets tombent dans la boîte de sensibilité ± 7 / ± 9.
4. **L'écartement mesuré de MC1 est pris par rapport à MC2, pas à MC3.** Le passage décidé (x, y, palmaire) ->
   (u, −v, w) met 48° depuis u (= MC3). Avec l'éventail, MC2 est lui-même à +k/2 de u : lu par rapport à MC2 comme dans
   le jeu, MC1 serait à 48 + k/2 de u (53° à k = 10). Non appliqué ; à trancher.
5. **« 41 + 3,7 » vaut 44,7°, pas 45,1°** (légende demandée « 34,4° / 45,1° ») : la borne haute rejouée est 44,7° ;
   45° est aussi dans le balayage.
6. **Pince « par le côté » avec le MC1 actuel dès k = 10°** : face à face 90,5° à 107,7° (k 10 à 45, MC1 37,6 / 23,8),
   au-delà du seuil de 90° du build — la position reste exacte. Avec MC1 48 / 39 : 66 à 92,7° (> 90 dès 44,7°).
   Au coin MC1 41 / 48° (k 10) : 94,8°.

### 23.1 Étape 1 — le test rouge (`tests/test_eventail.py`)

Générique : il installe LE MODÈLE RETENU du code (`eventail.modele_retenu()`), lit les axes des métacarpiens sur la
géométrie posée (`axes_metacarpiens` : barre début -> MCP emportée par p1) et résout l'opposition vers l'auriculaire
pour lire le recouvrement (`pivot_mobile.recouvrement_auriculaire`, × 1,0). **Rouge à `ae07ddd`** (k 0, MC1 37,6 /
23,8) : axes lus **0,000°** (index, annulaire, auriculaire) ; recouvrement **0,0 cm, superposé 0,0 cm** (opposition
exacte, résidu 1·10⁻⁶ cm) ; artefact absent.

**Après** (`f443710`, k 10°, MC1 48 / 39°) : `test_eventail_non_nul` **vert** (index +5,0°, annulaire −2,5°,
auriculaire −5,0° lus) ; `test_modele_retenu_ne_casse_rien` **vert** (pince exacte, 0 angle hors butées, butées
25 / 17 et 26,5 / 26,5 inchangées) ; `test_recouvrement_auriculaire_positif` **toujours rouge** — recouvrement 0,0 cm
à MCP 90° — marqué `echec_attendu` avec ses chiffres (vérifié : il échoue sur l'assertion du recouvrement).

### 23.2 Étape 2 — le balayage de k, la valeur retenue

Arche engagée, pivot mobile engagé à l'amplitude du modèle ACTUEL (1,112 / 1,116 / 1,120 cm, figée : le pivot n'est
pas retouché), marge CMC 5°, × 1,0. Écart pouce / doigt en cm (« exacte » = < 1·10⁻³) ; recouvrement de l'auriculaire
replié (cm) à MCP 90° (référence) et 60° ; angles hors butées.

| k (°) | MC1 37,6 / 23,8 : pince (face) | annulaire | auriculaire | MC1 48 / 39 : pince (face) | annulaire | auriculaire | recouvr. MCP 90 / 60 (48 / 39) |
|---|---|---|---|---|---|---|---|
| 0 | exacte (86,3°) | 1,259 | exacte | exacte (66,0°) | 0,742 | exacte | 0 / 0,06 |
| 5 | exacte (88,3°) | 1,392 | 0,227 | exacte (68,7°) | 0,823 | exacte | 0 / 0,15 |
| 10 | exacte (90,5°) | 1,532 | 0,442 | exacte (71,3°) | 0,925 | exacte | **0 / 0,26** |
| 15 | exacte (92,8°) | 1,622 | 0,679 | exacte (73,8°) | 1,100 | 0,339 | 0 / 0 |
| 20 | exacte (95,1°) | 1,731 | 0,940 | exacte (76,3°) | 1,249 | 0,568 | 0 / 0 |
| 30 | exacte (99,9°) | 1,924 | 1,477 | exacte (81,0°) | 1,475 | 1,136 | 0 / 0 |
| **34,4** (borne basse) | exacte (102,1°) | 2,031 | 1,722 | exacte (83,4°) | 1,562 | 1,439 | 0 / 0 |
| **41** (central) | exacte (105,5°) | 2,199 | 2,113 | exacte (89,2°) | 1,731 | 1,901 | 0 / 0 |
| **44,7** (borne haute) | exacte (107,5°) | 2,296 | 2,323 | exacte (92,4°) | 1,845 | 2,190 | 0 / 0 |
| 45 | exacte (107,7°) | 2,304 | 2,343 | exacte (92,7°) | 1,854 | 2,214 | 0 / 0 |

Avec le MC1 actuel, le recouvrement est 0 à toutes les MCP balayées (45 à 90°) pour tout k. Pas de 1° de 0 à 15°
(MC1 48 / 39) : recouvrement à MCP 60° = 0,06 / 0,08 / 0,09 / 0,11 / 0,13 / 0,15 / 0,17 / 0,19 / 0,21 / 0,23 / **0,26**
(k 0 à 10), puis 0,23 / 0,18 / 0,14 / 0,09 / 0 (k 11 à 15) ; l'auriculaire ne touche plus dès k = 11° (0,052 cm). La
variante « replié en entier » (MCP 90 / IPP 100 / IPD 70, lecture seulement) : 0 partout.

**Valeur retenue : k = 10°**, parce que c'est le plus grand recouvrement de l'auriculaire replié sous le pouce
(0,26 cm, lu à MCP 60°) avec la pince et l'opposition vers l'auriculaire exactes et aucun angle hors butées — au-delà,
l'auriculaire ne touche plus. **Hors de la plage mesurée** (34,4-44,7°), et pas sur la référence MCP 90° (anomalies 1
et 2). `eventail.K_RETENU_DEG`, `MC1_RETENU_DEG`.

**Sensibilité aux bornes** (MC1 48 / 39°) — 34,4° : annulaire 1,562, auriculaire 1,439, pince exacte (83,4°) ;
44,7° : annulaire 1,845, auriculaire 2,190, pince exacte (92,4°, par le côté) ; recouvrement 0 / 0 aux deux.

**Longueurs** (k 10°, MC1 48 / 39°, × 0,9 / × 1,1) : pince exacte (71,5° / 71,9°), annulaire 1,072 / 0,814,
auriculaire 0,445 / exacte, recouvrement MCP 60° **0 / 0** (modèle actuel : annulaire 1,301 / 1,350, auriculaire
0,250 / exacte).

### 23.3 Étape 3 — MC1 au repos sur la mesure osseuse

B5 : 37,6° d'écartement, 23,8° d'élévation (neutre cutané, FR3DV2-26 § 10.8). Appliqué : **48° / 39°**
(`Parametres.pouce_neutre_radial_deg` / `pouce_neutre_palmaire_deg` passés par `eventail.parametres_mc1`, pas écrits
dans B5) — **écart appliqué +10,4° d'écartement, +15,2° d'élévation**. Passage (x, y, palmaire) -> (u, −v, w).
**Sujets 22985 et 28528 exclus** (pouce non tenu en neutre : 22985 élévation 22° ; 28528 asymétrie R/L de 24-33°) —
les chiffres 48 / 39 et ± 7 / ± 9 sont pourtant ceux à six sujets (anomalie 3 : sans eux 50,4 ± 5,4° / 41,9 ± 3,2°).
L'orientation axiale de MC1 (19,1°, estimée sur la pulpe cutanée) et les hypothèses H1-H4 du trapèze ne sont pas
touchées : les axes de Crisco suivent t_neutre (H1). Pivot mobile inchangé (translation du repère entier, +0,2 cm w,
plafond à 21,5°).

MC1 seul (k 0) : annulaire 1,259 -> **0,742 cm**, auriculaire exacte, pince exacte (face 86,3 -> 66,0°).

**Sensibilité ± 7° / ± 9°, k = 10°** (écart pouce / doigt en cm ; recouvrement MCP 60°) :

| écartement / élévation | pince (face) | annulaire | auriculaire | recouvr. MCP 90 / 60 |
|---|---|---|---|---|
| 41 / 30 | exacte (80,8°) | 1,144 | 0,228 | 0 / 0 |
| 41 / 39 | exacte (79,5°) | 0,312 | exacte | 0 / 0 |
| 41 / 48 | exacte (94,8°, par le côté) | exacte | exacte | 0 / 0 |
| 48 / 30 | exacte (77,5°) | 1,771 | 0,843 | 0 / 0 |
| **48 / 39** (retenu) | exacte (71,3°) | 0,925 | exacte | 0 / **0,26** |
| 48 / 48 | exacte (84,3°) | 0,010 | exacte | 0 / 0 |
| 55 / 30 | exacte (74,8°) | 2,392 | 1,563 | 0 / 0 |
| 55 / 39 | exacte (64,7°) | 1,562 | 0,727 | 0 / 0 |
| 55 / 48 | exacte (74,3°) | 0,847 | exacte | 0 / 0,04 |

L'élévation domine le résidu de l'annulaire. **Aucune conclusion sur l'annulaire** (consigne).

### 23.4 Étape 4 — les pénétrations, rapportées, jamais corrigées

Pénétration en cm, × 1,0, pose par pose (pince / annulaire / auriculaire). L'index tourné passe sur l'os virtuel
`index_mc_arche` (comme les rayons 4-5) : 6 672 paires contrôlées au lieu de 6 512, d'où les paires `index_mc` /
`paume` NOUVELLES. Aucune tolérance, marge, jeu ni seuil n'a bougé ; le découpage de la paume les traitera.

| paire | actuel (k 0, 37,6 / 23,8) | MC1 seul (k 0, 48 / 39) | **retenu (k 10, 48 / 39)** | k 41, 48 / 39 (information) |
|---|---|---|---|---|
| `annulaire_mc` / `paume` | 0,308 ×3 | 0,308 ×3 | **0,396 ×3** | 0,595 ×3 |
| `auriculaire_mc` / `paume` | 0,131 ×3 | 0,131 ×3 | 0,131 ×3 | — (barre sortie de la plaque) |
| `auriculaire_mcp_pont` / `paume` | 0,123 ×3 | 0,123 ×3 | **0,196 ×3** | — |
| `auriculaire_mcp_joue_r` / `paume` | — | — | **0,147 ×3 (nouvelle)** | — |
| `index_mc` / `paume` | — (même os) | — | **0,445 ×3 (nouvelle)** | — (barre sortie de la plaque) |
| `paume` / `pouce_cmc_manchon` | 0,089 / 0,033 / 0,035 | — / 0,000* / 0,041 | **— / 0,000* / 0,001** | — / 0,000* / 0,000* |

\* contact détecté, profondeur < 0,0005 cm. Le manchon / plaque (tolérance 0,08 cm) BAISSE avec MC1 48 / 39 : max
0,041 cm (k 0), 0,001 cm (k 10), contre 0,089 aujourd'hui. Les pénétrations des barres sur la plaque augmentent (jusqu'à
0,445 cm) : la plaque rigide ne suit pas l'éventail.

### 23.5 Étape 5 — la planche à deux modèles

`docs/FR3DV2-27-planche-eventail/planche_eventail.png` (LISEZMOI à côté ; `planche_eventail.py --k 10`, 20 rendus ;
`legendes_eventail.py`) : deux colonnes, **modèle actuel** (éventail 0, MC1 37,6 / 23,8°) et **modèle avec éventail**
(k 10°, MC1 48 / 39°) ; lignes : les trois oppositions, puis **la pose des photos** (auriculaire replié sous le pouce) à
MCP 90° et à MCP 60° ; de face et de trois-quarts ; main entière, poignet B4, début d'avant-bras ; barre de 2 cm ; base
du pouce entourée sur chaque image ; étiquettes dans la marge grise. Légende : k retenu et sa raison, écart MC1
(+10,4 / +15,2°), recouvrement des deux colonnes (MCP 90° : 0 / 0 ; MCP 60° : 0 / 0,26 cm), sensibilités (k 34,4 /
44,7° ; MC1 ± 7 / ± 9°). Poses relues avant rendu (résidu relu ≤ 2·10⁻⁴ cm), aucune refusée.

### 23.6 Commandes, tests

- `python -m fr3d.checks.mesure_eventail --processus 14 --jeu balayage` (146 s), `--jeu fin` (89 s), `--jeu coins --k
  10` (91 s), `--jeu longueurs --k 10` (42 s). `commits` dans l'artefact : `balayage` lancé sur `b3340c9` + l'arbre de
  `ae07ddd` non encore commité, les trois autres sur `ae07ddd` + l'arbre devenu `f443710`.
- `python -m pytest tests/test_eventail.py tests/test_pivot_mobile.py tests/test_pivot_aligne.py
  tests/test_arche_flexion.py -q` : **16 passed, 3 xfailed** (le recouvrement, le contour, le manchon).

### 23.7 Ce que Pepper doit trancher

1. **Le pivot de l'éventail** : à la base de MC3 (décidé), il écarte les têtes (anomalie 1) et ne garde l'auriculaire
   que jusqu'à 10°. Garder ce pivot et k = 10° (hors mesure), ou faire tourner chaque métacarpien autour de SA tête
   (têtes de la silhouette fixes, bases convergentes — ce que décrit le jeu de Brown) et rebalayer 34,4-44,7° ?
2. **Le critère du recouvrement** : nul à la MCP 90° de référence pour tout k ; > 0 seulement à MCP 60°, à × 1,0, et
   à 2 coins MC1 sur 8 — une lecture fragile. Changer la pose de référence (MCP 60° ? replié en entier : 0 aussi), ou
   la pose du POUCE (celle de l'opposition n'est pas celle des photos) ?
3. **MC1 : 48 / 39 (six sujets) ou 50,4 / 41,9 (quatre sujets, exclusion appliquée)** ; et l'écartement compté depuis
   MC3 (appliqué) ou depuis MC2 éventé (48 + k/2) ?
4. **La pince par le côté** (face > 90°) avec le MC1 actuel dès k = 10° et au coin 41 / 48° : signe que MC1 et k ne
   sont pas indépendants.

## 24. La longueur du pouce, l'éventail mesuré sur la photo, l'auriculaire enroulé, la planche avant / après

Tête de branche au départ : `dd315a6`. Commits : `ca05975` (rouge), `3053e61` (vert), `4078bbf` (artefact),
`b58b9eb` (planche). Rien n'est modifié dans B5 (longueurs, butées, marge 0,21, jeu 0,03, plancher 0,10, seuil 0,08,
MCP de l'auriculaire, H2) ; pas de build, pas d'enveloppes, pas de découpage de la paume.
Artefact : `fr3d/articulations/mesures_pouce_enroule.json` (`python -m fr3d.checks.mesure_pouce_enroule`, 61,8 s).

### 24.0 Anomalie, en tête

**Le pouce de B5 n'est pas trop court : il est trop LONG par rapport à l'index.** P1 + P2 du pouce = **6,437 cm**,
P2 + P3 de l'index = **4,364 cm**, rapport **1,475** contre **1,235** chez Tony (5,25 / 4,25), soit **+19,4 %** ; la
différence pouce − index vaut 2,07 cm dans B5 contre ~1 cm chez Tony. L'index de B5 est dans la fourchette de Tony
(4-4,5 cm) ; c'est le pouce qui dépasse (5-5,5 cm chez Tony). Les pièces rendues ont bien ces longueurs (pouce : pièces
de p1 et p2 de −0,56 à 6,43 cm depuis la MCP, bout à 6,437 ; index : de −0,42 à 4,36 cm depuis l'IPP). Même projetées
dans la vue de face des planches, le pouce reste plus long (5,07-5,73 cm contre 2,81-4,36 cm pour l'index). **L'inverse
que Tony voit sur les planches n'est pas reproduit par les chiffres** : il faut savoir sur quelle image et quel segment
il le lit (hypothèse non vérifiée : dans la pince vue de face, P1 et P2 se replient et la MCP du pouce est hors de la
plaque de paume, son métacarpien de 4,56 cm est visible et se lit comme une partie du doigt).

### 24.1 Étape 1 — les longueurs

| | B5 | Tony | écart |
|---|---|---|---|
| pouce P1 + P2 | 3,564 + 2,873 = **6,437 cm** | 5 à 5,5 cm | +1,19 cm sur 5,25 |
| index P2 + P3 | 2,600 + 1,764 = **4,364 cm** | 4 à 4,5 cm | +0,11 cm sur 4,25 |
| rapport | **1,475** | 1,235 | **+19,4 %** |

Source en place : `b5_main.SEGMENTS_BUCHHOLZ` (Buchholz, Armstrong & Goldstein 1992, Ergonomics 35(3):261-273,
coefficients de longueur centre à centre, phalange distale jusqu'au bout du doigt : pouce 0,196 / 0,158, index 0,143 /
0,097) × `Parametres.longueur_main` = 18,1831 cm (`longueur_main_p1.json`) ; facteur du doigt entier 1 pour le pouce
et l'index. Le rapport 1,475 est celui de Buchholz lui-même (indépendant de la longueur de main).

**Correction : aucune.** La consigne autorise un allongement si le pouce est trop court ; il est trop long. Le
raccourcir serait l'inverse de ce que Tony décrit voir — à trancher (§ 24.7). Test : `test_rapport_pouce_index_tony`
(± 5 % sur 1,235), **échec attendu** marqué avec sa raison ; `test_longueurs_inchangees` vérifie que rien n'a bougé.
Ce qu'un raccourcissement déplacerait (non fait) : le bout du pouce de ~1,2 cm vers la base, donc la pince (aujourd'hui
exacte) et les oppositions annulaire / auriculaire seraient à résoudre de nouveau.

### 24.2 Étape 2 — l'éventail sur la photo, confronté au jeu

Montage découpé sur ses bandes grises (panneaux de ~478 × 1032 px, `eventail_photo.PANNEAUX`) ; mesure sur le panneau 1
(main droite ouverte, paume face caméra, doigts écartés activement), pixels du panneau d'origine, repères relevés sur un
quadrillage de 10 px agrandi × 3. **Unité : la largeur de paume aux têtes MCP** (bord radial de la MCP de l'index ->
bord cubital de la MCP de l'auriculaire, au pli palmaire distal) = 203,2 px. Les photos ne sont pas versées au dépôt
(public) ; seuls les relevés le sont (`fr3d/checks/eventail_photo.py`).

| | estimateur 1 : ligne médiane (milieux de 3 coupes transversales sur P1-P3) | estimateur 2 : pulpe -> milieu de la base (entre commissures) |
|---|---|---|
| index / majeur | 13,4° | 11,0° |
| majeur / annulaire | 12,1° | 11,8° |
| annulaire / auriculaire | 2,0° | 7,7° |
| **écart 2-5** | **27,45°** | **30,51°** |
| convergence (moindres carrés des 4 axes), sous la ligne MCP | 1,41 largeur de paume | 1,28 |
| convergence index / auriculaire | 1,65 | 1,32 |
| proportions de k (index / annulaire / auriculaire) | 0,49 / −0,44 / −0,51 | 0,36 / −0,39 / −0,64 |

Sur la photo, les axes des doigts convergent **au poignet** (1,3-1,65 largeur de paume sous les MCP ; le pli du poignet
est à ~1,1), pas au coude. Le jeu (Moore et Crisco 2007, méthode A) donne **41 ± 3,7°** ; la méthode B (diaphyse) 34,4°.

**Explication de l'écart (géométrie, pas contournement).** Deux droites écartées de s à la ligne MCP et qui se
rejoignent à une distance D sous cette ligne font un angle 2·atan(s / 2D). Avec s ≈ 0,74-0,81 largeur de paume (photo ;
B5 : 5,25 / 6,35 = 0,83) : D = 1,3-1,65 donne 27-31° (les doigts de la photo) ; 41° demande D ≈ 1,0, la ligne
carpo-métacarpienne — c'est là que convergent les moignons proximaux de 2-4 cm du jeu, parce que les bases des
métacarpiens se serrent sur la carpe ; la diaphyse (B, 34,4°) converge un peu plus loin. Un point au coude (D ≈ 4-5)
donnerait ~10°. Le même éventail donne donc mécaniquement un angle plus faible quand on le mesure plus loin de la carpe.
Dans B5, les rayons sont décalés (entraxe 1,75 cm) et tournent autour de la base de MC3 : à k = 31° les axes 2 et 5 se
rejoignent à ~16,6 cm sous la ligne MCP (2,6 largeurs de paume de B5) ; à k = 10°, à ~37 cm (le coude).

**Retenu (hypothèse HYP-ÉVENTAIL-2) : k = 31°** (`eventail.K_RETENU_DEG` ; l'ancien 10° gardé en `K_AVANT_DEG`) : 31 ±
3,7° (27,3-34,7°) couvre les deux estimateurs de la photo **et** l'estimateur B du jeu (34,4°, la corde de la diaphyse,
ce que représente la barre droite `<d>_mc` de B5) ; A (41°) est expliqué ci-dessus. Test
`test_eventail_photo_et_k_retenu` (rouge à 10°, vert à 31°). Réserves : la photo montre des doigts **activement
écartés** (abduction MCP comprise) ; l'annulaire et l'auriculaire y sont presque parallèles (2,0° / 7,7°) alors que B5
met k/4 entre eux.

Sensibilité (× 1,0, MC1 48 / 39°) — écart pouce / doigt :

| k | index | annulaire | auriculaire |
|---|---|---|---|
| 10° (avant) | touche | 0,925 cm | touche |
| 27,3° | touche | 1,385 cm | 0,976 cm |
| **31°** | touche | 1,509 cm | **1,202 cm** |
| 34,7° | touche | 1,572 cm | 1,461 cm |

**Prix : l'opposition vers l'auriculaire n'est plus exacte dès k > 10°** (déjà vu au balayage du § 23) ; à 31° il
manque 1,20 cm. Aucun angle hors butées.

### 24.3 Étape 3 — l'auriculaire enroulé, le poing, le recouvrement

Poing (panneaux 2 à 4) : index, majeur, annulaire repliés en entier (90 / 100 / 70), pouce au repos ; l'auriculaire à
sa MCP seule (90 / 0 / 0) ou enroulé (90 / 100 / 70, butées AMA en place). Croisement annulaire / auriculaire (cm) :

| | MCP seule | enroulé |
|---|---|---|
| avant, k 10° | **0,149** (annulaire_p2 / auriculaire_p2) ; 0,047 (annulaire_p2 / joue de l'IPP) | **0,051** (annulaire_p2 / auriculaire_p2) ; 0,047 ; 0,000 (annulaire_p3 / auriculaire_p2) |
| après, k 31° (et 27,3 / 34,7°) | 0 | **0** |

Test `test_poing_sans_croisement_annulaire_auriculaire` (modèle retenu, auriculaire enroulé, 0 cm sans tolérance) :
**rouge** à `ca05975` (0,0509 cm), **vert** à `3053e61`. **L'enroulement seul ne suffit pas** (0,149 -> 0,051 cm à
k 10°) ; c'est l'éventail qui écarte les rayons 4 et 5 et supprime le croisement.

Recouvrement de l'auriculaire (longueur du pouce au-dessus de l'auriculaire, `recouvrement_auriculaire`) sur la plage
**IPP 0-100° × IPD 0-70°** (pas de 10°, 88 poses), MCP 90°, pouce de l'opposition vers l'auriculaire : **0,00 cm sur
les 88 poses, avant comme après** (superposé : 0 aussi) ; min = max = 0. Aux bornes 27,3 / 34,7° : 0 partout. Le pouce
de la pose d'opposition ne passe jamais au-dessus de l'auriculaire, quel que soit son enroulement (au § 23, seul
MCP 60° / IPP 0 donnait 0,26 cm, à k 10°).

### 24.4 Étape 4 — les oppositions et les pénétrations, sans correction

Écart pouce / doigt (cm ; « touche » = résidu ≤ 10⁻⁶) :

| | × 0,9 | × 1,0 | × 1,1 |
|---|---|---|---|
| avant — index / annulaire / auriculaire | touche / 1,072 / 0,445 | touche / 0,925 / touche | touche / 0,814 / touche |
| après — index / annulaire / auriculaire | touche / 1,593 / 1,664 | touche / 1,509 / 1,202 | touche / 1,408 / 0,854 |

Recouvrement (× 1,0, MCP 90°, et sur toute la plage IPP × IPD) : 0 avant, 0 après.

Pénétrations en cm, paire par paire (× 1,0) — aucune entre doigts dans les oppositions ; toutes contre la plaque de
paume (le découpage de la paume les traitera) :

| paire | avant : index | avant : annul. | avant : auric. | avant : photos (MCP) | après : index | après : annul. | après : auric. | après : photos (enroulé) |
|---|---|---|---|---|---|---|---|---|
| annulaire_mc / paume | 0,396 | 0,396 | 0,396 | 0,396 | **0,593** | 0,593 | 0,593 | 0,593 |
| index_mc / paume | 0,445 | 0,445 | 0,445 | 0,445 | — | — | — | — |
| auriculaire_mc / paume | 0,131 | 0,131 | 0,131 | 0,131 | — | — | — | — |
| auriculaire_mcp_joue_r / paume | 0,147 | 0,147 | 0,147 | 0,147 | — | — | — | — |
| auriculaire_mcp_pont / paume | 0,196 | 0,196 | 0,196 | 0,196 | — | — | — | — |
| paume / pouce_cmc_manchon | — | 0,000 | 0,0009 | 0,0009 | — | 0,000 | 0,000 | 0,000 |

× 0,9 : avant 0,396 / 0,446 / 0,221 / 0,183 / 0,279 (mêmes paires, même ordre), après annulaire_mc 0,595 +
auriculaire_mcp_pont 0,050. × 1,1 : avant 0,397 / 0,402 / 0,041 / 0,112 / 0,106 + manchon 0,020-0,049 ; après
annulaire_mc 0,597 + manchon 0,020. Aux bornes : 27,3° annulaire_mc 0,561 + auriculaire_mcp_pont 0,003 ; 34,7°
annulaire_mc 0,595. Poing : § 24.3. Détail par pose dans l'artefact (`resultats.<modèle>.x<l>.<doigt>.interpenetrations`,
`pose_photos`, `poing`).

### 24.5 Étape 5 — la planche

`docs/FR3DV2-27-planche-pouce-enroule/planche_pouce_enroule.png` (LISEZMOI à côté ; 16 rendus, 37 s ; écart de
relecture max 6,3·10⁻⁵ cm, aucune vue refusée) : **avant** (k 10°, auriculaire replié à la MCP) / **après** (k 31°,
auriculaire enroulé), trois oppositions + la pose des photos, de face et de trois-quarts, main entière, poignet,
avant-bras, barre de 2 cm, base du pouce entourée, **P1 + P2 du pouce et son rapport à P2 + P3 de l'index dans la
marge de chaque ligne** ; étiquettes dans la marge grise. Le pouce n'est pas rallongé (§ 24.1) : il est identique dans
les deux colonnes.

### 24.6 Commandes, tests

- `python -m fr3d.checks.mesure_pouce_enroule --processus 9` (61,8 s, lancé sur `3053e61`) ;
  `python -m fr3d.checks.mesure_eventail --processus 9 --jeu retenu` (27,6 s) ; `python -m fr3d.checks.eventail_photo`.
- `python -m pytest tests/test_pouce_enroule.py tests/test_eventail.py tests/test_pivot_mobile.py
  tests/test_pivot_aligne.py tests/test_arche_flexion.py -q` : **19 passed, 4 xfailed** (le rapport du pouce, le
  recouvrement, le contour, le manchon).

### 24.7 Ce que Pepper doit trancher

1. **Le pouce** : Buchholz donne 1,475 ; Tony mesure 1,235 sur sa main. Raccourcir P1 + P2 du pouce (~1,2 cm à main
   égale, sur un rapport publié calé sur Tony) — l'inverse de ce que Tony dit voir sur les planches — ou garder
   Buchholz ? Et sur quelle image, quel segment, Tony lit-il un pouce plus court ?
2. **k = 31° casse l'opposition vers l'auriculaire** (1,20 cm). Garder 31° (photo + jeu) et chercher l'opposition
   ailleurs (MC1, pivot de l'éventail sur la tête de chaque métacarpien, découpage de la paume), ou revenir à 10° ?
3. **Le recouvrement** est nul sur toute la plage IPP × IPD, avant et après : la pose du pouce (celle de l'opposition)
   n'est pas celle des photos. Faut-il une pose du pouce « des photos » distincte de l'opposition ?
4. **Les proportions de k** : la photo met l'annulaire presque avec l'auriculaire (−0,39 à −0,44 k), B5 à −0,25 k.

---

## 25. Le pouce couché en travers de la paume (Kapandji 10) — en lecture seule

**Cadre** (Tony, 2026-12-11) : ce n'est **pas** une question de longueur (le pouce de B5 est déjà plutôt trop long,
§ 24.1 : on n'y touche pas), c'est une question d'**amplitude**. Le pouce de Tony se couche **à plat en travers de la
paume** : **P1 parallèle au plan palmaire**, **la pulpe sous la base de l'auriculaire** — un **Kapandji 10**.
**LECTURE SEULE** : aucune butée, aucune longueur, aucun seuil, aucune pièce de B5 n'est modifié ; les butées
« relâchées » et la plaque « retirée » ne le sont que dans le processus de mesure. Les pénétrations sont rapportées,
pas corrigées. Outil : `python -m fr3d.checks.mesure_kapandji10` -> `fr3d/articulations/mesures_kapandji10.json`.

**Anomalie, en tête** : **dans ses butées, B5 ne couche pas le pouce : il manque 2,52 cm, et ce ne sont pas les
volumes.** La pulpe reste **2,27 cm au-dessus** de la face palmaire (aucune pièce ne la touche ; la plus proche, hors
CMC, à 2,45 cm) : la pose s'arrête sur **trois butées articulaires** — **la flexion de la CMC (26,5°), atteinte la
première**, puis la MCP (60,5°), puis l'abduction de la CMC (25°). Pour que la pulpe touche, il faut porter la flexion
de la CMC à **≈ 66° depuis le neutre de B5** (adduction à sa butée −17°, MCP 47°, IP 76°) : **plus que l'arc total
flexion-extension publié** (53° chez Cooney 1981, 45° chez Crisco 2015). Le blocage est **articulaire**, mais ce qu'il
faudrait dépasse les sources : la cause est probablement **dans la géométrie** (neutre de MC1, axes, cible) **autant
que dans la butée** (§ 25.5).

### 25.1 Point 1 — B5 permet-il ce geste ? (butées actuelles, aucune changée)

**Cible.** La face palmaire de la main **à la base de l'auriculaire** : le centre de la MCP de l'auriculaire (emporté
par sa phalange au repos, éventail compris s'il est installé), décalé à la face palmaire de la plaque (w + 0,6 cm) —
(u, v, w) depuis W = **(6,673 ; 2,625 ; 0,600) cm** dans B5 commité. Le pli palmaire distal est cutané, B5 n'a pas de
peau : la cible est son équivalent sous la tête de MC5. **Pulpe** : le sommet le plus proche de la cible parmi les
pièces `pouce_p2` et `pouce_bout`. **Angle P1 / plan palmaire** : asin(e · w), e = direction centre MCP -> centre IP
de P1 posé ; > 0 = P1 relevé côté palmaire.

**Ce que donne la photo** (`82c3784c…`, deux panneaux découpés aux bandes grises x 956-965 / y 0-59 ; repères lus à
l'œil sur grille de 50 / 100 px, ±15 px ; la photo n'est **pas** commitée — dépôt public —, les repères sont dans
`PHOTO` du module) :

- **panneau 2 (face)** : largeur de paume aux têtes MC2-MC5 **632 px** ; le bout du pouce est à **0,11 largeur de
  paume** de l'axe de l'auriculaire à sa base, **0,14** de son bord radial : la pulpe est **sous la base de
  l'auriculaire** ; le pli palmaire distal est caché par le pouce, qui traverse toute la paume ;
- **panneau 1 (profil)** : la vue est **dorso-radiale**, P1 y traverse la paume **presque dans la ligne de visée** :
  **son angle hors du plan palmaire ne se mesure pas sur ce panneau**. Il y est **compatible avec 0°** (le pouce
  affleure le contour de la paume, aucun jour entre P1 et la paume). **Cible retenue : 0°**, sur la parole de Tony
  (« P1 parallèle au plan palmaire »), pas sur une mesure.

**Balayage.** Les quatre angles du pouce **dans leurs butées actuelles** — CMC flexion [−26,5 ; +26,5]°, CMC abduction
[−17 ; +25]°, MCP [−0,5 ; +60,5]°, IP [−0,5 ; +80,5]° — sur une **grille de 13 valeurs par angle, 28 561 poses** (pas
4,42 / 3,5 / 5,08 / 6,75°) ; **critère : distance minimale pulpe -> cible** ; puis recherche par motifs (pas ÷ 2, six
fois) depuis les 8 meilleures (toutes convergent sur la même pose). Grille, dix meilleures et raffinées :
`modeles.<m>.balayage`.

| modèle | pose la plus proche (CMC flexion / abduction ; MCP ; IP) | distance pulpe -> cible | écart (u, v, w) cm | angle P1 / plan palmaire | butées atteintes |
|---|---|---|---|---|---|
| **B5 commité** (MC1 37,6 / 23,8°) | **26,5° / 25,0° ; 60,5° ; 71,75°** | **2,523 cm** | −0,32 ; −1,05 ; **+2,27** | **+10,9°** (cible 0°) | CMC flexion, CMC abduction, MCP |
| § 24 installé (k 31°, MC1 48 / 39°, arche engagée, pivot mobile, thénar) | 26,5° / 25,0° ; 60,5° ; 75,23° | 2,475 cm | +1,14 ; −1,64 ; +1,46 | +7,5° | les mêmes trois |

Au repos : 11,63 cm, P1 à 23,8° (commité) ; 13,26 cm, 39,0° (§ 24). **L'écart à la cible est la distance** (la cible
est le contact). **Aucune pose dans les butées ne met P1 à plat près de la cible** : sous |angle P1| ≤ 10°, la
meilleure pose de la grille est à **10,2 cm** (commité) ; ≤ 5° : 11,4 cm. La pulpe s'approche le plus de l'auriculaire
**pouce relevé** (+10,9°).

### 25.2 Point 2 — qu'est-ce qui bloque ?

**Dans la pose la plus proche, aucun volume.** Paires pénétrantes qui touchent un os du pouce (règles de
`cm.interpenetrations`, **sans** la tolérance) : **une seule, paume / pouce_cmc_manchon 0,024 cm** (0,025 cm au § 24)
— la dette tolérée jusqu'à 0,08 cm (§ 21), qui n'arrête pas le pouce. **Paume / plaque** sous la pulpe : **2,27 cm** de
jour. Pièce fixe la plus proche du pouce, hors CMC : **2,45 cm** (`auriculaire_mcp_joue_r` / `pouce_bout`, sommet à
sommet). **Éminence thénar** (modèle § 24, le seul qui la porte) : **0 cm**, jamais touchée. **Axe / bras de CMC** :
exclus contre `pouce_mc` (cardan, dette § 10.6).

**Ordre d'atteinte des butées** (descente gloutonne au pas de 1° depuis le repos, butées actives) :

| ordre | butée (B5 commité) | au pas | distance alors | modèle § 24 |
|---|---|---|---|---|
| **1** | **CMC flexion 26,5°** | 27 | 9,14 cm | 1ʳᵉ aussi (pas 27, 9,92 cm) |
| 2 | MCP 60,5° | 88 | 5,58 cm | 3ᵉ (pas 113) |
| 3 | CMC abduction 25° | 149 | 3,31 cm | 2ᵉ (pas 112) |
| — | IP 80,5° | jamais (71,75°) | — | jamais (75°) |

**La preuve — chaque butée relâchée seule** (en mémoire ; recherche par motifs depuis la pose la plus proche ; B5
commité ; gain = distance gagnée) :

| butée relâchée | +10° | +20° | +40° |
|---|---|---|---|
| **CMC flexion** (26,5°) | **0,80 cm** (P1 3,4°) | 1,22 cm | **2,52 cm : la pulpe touche** (0,003 cm, P1 −3,2°) |
| MCP (60,5°) | 0,45 cm | 0,78 cm | 1,06 cm (P1 −20°) |
| CMC abduction (25°) | 0,34 cm | 0,67 cm | 1,24 cm |
| IP (80,5°) | 0 | 0 | 0 |
| CMC adduction (−17°) | 0 | 0 | 0 |

**La flexion de la CMC est la seule butée qui, relâchée seule, amène la pulpe au contact** ; aucune pénétration
bloquante en chemin. Toutes les butées relâchées du même δ : 1,76 cm à +5°, 1,40 à +10°, 0,84 à +30° — la flexion de
CMC seule fait mieux que tout relâcher. Modèle § 24 : +10° de flexion de CMC gagne 1,04 cm, MCP 0,51, abduction 0,48.

**La flexion de la CMC poussée** (26,5 -> 66,5°, pas de 2°, pose re-cherchée à chaque pas) — **le premier volume
atteint** :

- **B5 commité** : plaque / manchon de CMC dépasse **pour la première fois** la tolérance à **50,5°** (**0,089 cm** >
  0,08), puis redescend (0,050 à 54,5°) ; **la pulpe touche à 66,3°** (CMC abduction −17°, sa butée d'adduction ; MCP
  47,2° ; IP 76,3° ; P1 **−3,9°** ; manchon / plaque 0,068 cm, toléré). **Aucune autre paire** sur tout le trajet ;
- **modèle § 24** : plaque / manchon dépasse la tolérance dès **34,5°** (**0,083 cm**), 0,096 à 36,5°, **0,206 cm**
  à 53,5° ; la distance plafonne à **0,72 cm** (abduction 25° et IP 80,5° de nouveau en butée) ;
- **plaque retirée** (mêmes poses, pièce `paume` ôtée) : **aucune pénétration à aucun pas**, dans les deux modèles.
  **Le premier volume atteint est la plaque de paume rigide contre le manchon de CMC** — la dette du § 21, dont le
  découpage de la paume (hors de cette session) est la sortie.

**Dans l'ordre** : (1) **butée de flexion de la CMC, 26,5°** — premier obstacle ; preuve : relâchée seule elle suffit ;
(2) MCP 60,5° et abduction CMC 25° — secondaires ; (3) au-delà de la butée, **plaque / manchon de CMC** (0,089 cm à
50,5° commité ; 0,083 cm à 34,5° au § 24) ; (4) **paume sous la pulpe, éminence thénar : jamais atteintes**.

### 25.3 Point 3 — les amplitudes du pouce, sourcées

Tout ce qui est cité a été **ouvert** ; « résumé » = seul le résumé a été lu (texte intégral fermé ou introuvable ;
Europe PMC en 503, résumés lus par NCBI E-utilities). Les résumés n'ont pas de page : la référence est la notice ;
pour les textes intégraux HTML (PMC), la **section** (pas de pagination disponible).

| articulation | source | ce qu'elle mesure | valeur | B5 | écart |
|---|---|---|---|---|---|
| **CMC, flexion** | Cooney WP, Lucca MJ, Chao EY, Linscheid RL, *JBJS Am* 1981 ; 63(9) : 1371-1381, PMID 7320028 — **résumé** | **in vivo**, main dominante de 9 hommes et 10 femmes, marqueurs et radiographies biplanes ; MC1 **par rapport au 3ᵉ métacarpien** ; **arc total** ; aucun zéro défini ; actif / passif non dit | **53°** d'arc flexion-extension | 53° d'arc = +26,5 / −26,5° depuis le neutre mesuré | **0° sur l'arc** ; répartition 26,5 / 26,5 **sans source** (§ 11) |
| CMC, flexion | Crisco JJ, Halilaj E, Moore DC, Patel T, Weiss AP, Ladd AL, *J Hand Surg Am* 2015 ; 40(2) : 289-296, PMC4306611 — **texte intégral**, Results, « Bone Kinematics » | **in vivo**, scanner de 44 sujets en positions **maximales**, MC1 **par rapport au trapèze** ; arc extension -> flexion ; neutre non défini | **45°** d'arc (« the 45° of Ex-Fl range of motion ») | 53° | **+8°** sur l'arc |
| CMC, flexion | Crisco JJ, Patel T, Halilaj E, Moore DC, *J Biomech Eng* 2015 ; 137(10) : 101002, PMC4574857 — texte intégral, Results § 1, fig. 4 | in vivo, neutre (attelle) + quatre maxima actifs | **pas de flexion en degrés** (θ de 1,5 à 77°, toutes directions) | — | ne se compare pas |
| **MCP, flexion** | Barakat MJ, Field J, Taylor J, *Hand (N Y)* 2013 ; 8(2) : 179-182, PMC3653006 — **texte intégral**, Results, « The Metacarpophalangeal Joint » | in vivo, 100 adultes, pouce droit, goniomètre, 2 examinateurs ; actif / passif non dit | **60 ± 5,5°** (43-70°) | **60,5°** | **+0,5°** |
| MCP, flexion | Jenkins M et al., *J Hand Surg Br* 1998 ; 23(6) : 796-797, PMID 9888685 — **résumé** | in vivo, 119 sujets (238 pouces), **flexion active**, goniomètre Greenleaf | **59°** (moyenne) | 60,5° | +1,5° |
| **IP, flexion** | Barakat 2013 — texte intégral, Results, « The Interphalangeal Joint » | idem | **88 ± 2,3°** (80-90°) | **80,5°** | **−7,5°** |
| IP, flexion | Jenkins 1998 — résumé | idem (actif) | **67°** | 80,5° | +13,5° |

Aucune source ouverte ne donne la flexion de la CMC **seule, depuis un neutre** : seulement des **arcs** (53°, 45°),
avec deux références différentes (3ᵉ métacarpien, trapèze). Les normes AAOS (CMC 15°, MCP 0-50°, IP 0-80°) **n'ont pas
été ouvertes** : non citées.

**Kapandji 10** — Kapandji A., *Ann Chir Main* 1986 ; 5(1) : 67-73, PMID 3963909 — **résumé anglais seul** : le pouce
descend « proximally along the volar aspect of the little finger … 9 on the proximal crease of the little finger …
**10 when it reaches the distal volar crease of the hand** » ; « the method proposed here **does not require the
measuring of angles** » ; « valid only if the first stages are possible ». **Définition** : stade 10 = **la pulpe du
pouce sur le pli palmaire distal**, au-delà du pli de base de l'auriculaire (stade 9). **Traduction en position
articulaire : aucune source ouverte ne la donne.** Kapandji est une **cote cutanée** (un point de contact), pas une
position articulaire : un 10 ne se convertit pas en degrés de CMC / MCP / IP sans convention — l'article dit lui-même
qu'il ne mesure pas d'angle. Les plus proches : Kuroiwa et al., *J Hand Surg Eur* 2019 ; 44(7) : 728-733, PMID 31033377
(résumé : orientation de **MC1** au gyroscope à chaque stade, « ceiling effect » vers le stade 6, **pas d'angles
articulaires par stade**) ; Kurumadani et al., *J Hand Surg Eur* 2022 ; 47(5) : 495-500, PMID 35001677 (résumé :
capture de mouvement pendant le test, **aucun angle chiffré**).

**Écart aux butées de B5, valeur par valeur** : **MCP** à la source (60,5 vs 59-60°) ; **IP** dans la fourchette
(80,5 vs 67-88°) et **jamais en butée** dans ce geste ; **CMC** à l'arc de Cooney (53°), 8° au-dessus de Crisco (45°),
répartition sans source. Or **le geste demande ≈ 66° de flexion de CMC depuis le neutre de B5** (§ 25.2) — **plus que
l'arc total de l'une et l'autre source**. Le blocage est articulaire dans B5, mais **il ne se lève pas en rendant la
butée conforme à une source** : aucune ne donne 66°.

### 25.4 Point 4 — la planche

`docs/FR3DV2-27-planche-kapandji10/planche_kapandji10.png` (4 rendus, 8,1 s ; écart de relecture max 3,3·10⁻⁴ cm,
aucune vue refusée ; rapport `brutes/planche_kapandji10.json`) : **deux états côte à côte**, B5 commité, main gauche
× 1,0, **de face et de trois-quarts**, main entière avec poignet B4 et début d'avant-bras, **barre de 2 cm** sous chaque
vue, cible entourée :

- **gauche — la pose la plus proche dans les butées** (26,5 / 25 ; 60,5 ; 71,75°) : **il manque 2,52 cm**, **P1 / plan
  palmaire +10,9°** ;
- **droite — la cible des photos portée sur B5** : pulpe sous la base de l'auriculaire, obtenue en **relâchant en
  mémoire la seule butée de flexion de la CMC** (66,3 / −17 ; 47,2 ; 76,3° ; pulpe à 0,008 cm ; P1 −3,9°) — **pas une
  pose permise par B5**.

Marge grise : distance manquante, angle P1, ce qui bloque (flexion de CMC, puis plaque / manchon au-delà), ordre
d'atteinte, gain par butée, modèle § 24. Aucune étiquette sur le modèle.

### 25.5 Ce que Pepper doit trancher

1. **Le geste demande ≈ 66° de flexion de CMC depuis le neutre de B5**, plus que l'arc total publié (53° Cooney, 45°
   Crisco). Avant toute butée : le **neutre de MC1** (37,6 / 23,8° mesuré sur la silhouette ; 48 / 39° osseux au § 23)
   et les **axes de Crisco** (H1-H4, hypothèses) placent-ils MC1 trop « relevé » au départ, ce qui consomme l'arc ? Le
   modèle § 24 (MC1 48 / 39°) ne fait pas mieux (2,48 cm).
2. **La répartition 26,5 / 26,5** de l'arc flexion-extension n'a pas de source (§ 11). Un partage plus fléchi (40 / 13,
   même arc de 53°) gagnerait ~1 cm (1,52 cm à 40,5°) sans atteindre la cible. À décider avec une source qui donne la
   flexion **depuis le neutre** (aucune ouverte).
3. **La cible** : le pli palmaire distal est **cutané** et B5 n'a pas de peau. Garder la tête de MC5 + face de plaque
   (fait ici), ou y ajouter une épaisseur de parties molles palmaires (pas de source chiffrée ici) ?
4. **Au-delà de la butée, le premier volume est la plaque contre le manchon de CMC** (0,089 cm à 50,5° ; 0,083 cm à
   34,5° au § 24) : si la flexion de CMC est élargie, le découpage de la paume doit en tenir compte.
5. Aucune conclusion sur l'annulaire (hors consigne).

### 25.6 Commandes, tests

- `python -m fr3d.checks.mesure_kapandji10` (99,9 s, 8 processus ; lancé sur `9efeca2`) ;
- planche : `C:/dev/blender/blender-4.5.9-windows-x64/blender.exe -b --factory-startup --python-exit-code 1 --python
  fr3d/blender/planche_kapandji10.py -- --dossier docs/FR3DV2-27-planche-kapandji10/brutes --echantillons 32`, puis
  `python fr3d/blender/legendes_kapandji10.py docs/FR3DV2-27-planche-kapandji10/brutes
  docs/FR3DV2-27-planche-kapandji10/planche_kapandji10.png` ;
- `python -m pytest -q tests/test_projet.py tests/test_planches_etiquettes.py tests/test_pose_repos_pouce.py
  tests/test_checks.py tests/test_pouce_enroule.py tests/test_eventail.py tests/test_pivot_mobile.py` : **73 passed,
  4 xfailed, 1 failed** — l'échec est `test_toute_scene_qui_monte_b5_est_couverte` sur `planche_oppositions_arche`,
  **antérieur** (depuis 58e84cd), sans rapport avec ce paragraphe. Aucun test modifié ni ajouté.

---

## 26. La deuxième pose cible, la cible corrigée, la circumduction du pouce, l'arche transversale — geste atteignable avec l'arche de MC5, calculé, pas encore construit (lecture seule)

> **Correction du titre (§ 27, Tony)** : « geste obtenu » était trop fort. Tout ce qui touche à l'arche dans ce § 26
> est un **calcul en mémoire** ; le recouvrement de **0,60 cm** n'a jamais été un résultat du modèle commité. La
> construction est au § 27.

**Cadre** (Tony, suite de la même session) : lecture seule ; aucune longueur, butée, seuil ni test modifié ; les
pénétrations se rapportent. Outil : `python -m fr3d.checks.mesure_kapandji10_suite` (596 s + `--reste`) ->
`fr3d/articulations/mesures_kapandji10_suite.json`. **Tout ce qui touche à l'arche est un CALCUL DE CIBLE en mémoire,
pas une modification du modèle.** Seul changement dans `b5_main.py` : un **commentaire** qui écrit l'hypothèse
HYP-PARTAGE-FE (§ 26.5), valeur inchangée.

**Ce que le § 25 ne conclut PAS** : les ≈ 66° de flexion de CMC du § 25 mesuraient le pouce **plus le creusement
manquant** (cible sous l'auriculaire, paume rigide). Aucune conclusion sur la butée de flexion de la CMC avant le
calcul du creusement (§ 26.9) — elle vient en § 26.10.

**Anomalie, en tête** : **le cône du pouce de B5 n'est pas trop étroit — il est plus LARGE que celui de Tony** (demi-
angles 17,2° / 30,7° contre ≈ 12,8°) : **il n'y a pas de déficit d'ouverture, il y a un déficit d'ORIENTATION et de
PAUME.** Deux constats le chiffrent : (1) la pose de profil (pouce / annulaire) bute d'abord sur l'**abduction de la
CMC** (25°), pas sur la flexion, et la libérer de 18° donne le contact avec **P1 à 55°**, l'angle même de la photo ;
(2) vers l'auriculaire, **la paume rigide** est le premier frein : le creusement aux amplitudes de Buffi 2013 (dont
l'abduction de la CMC 5, que `arche_flexion` n'a pas) fait passer le manque de **2,52 à 0,85 cm**, rapproche les
bases de **1,06 cm** (7,59 -> 6,53) et fait apparaître le recouvrement (**0,00 -> 0,60 cm** sur les 88 poses) — mais
**aucune arche de la grille (jusqu'à 3× Buffi) ne donne seule le contact** : il reste **0,22 cm** au mieux, et le
dernier pas est **articulaire**.

### 26.1 La cible corrigée de la pose 1 (Tony a relu sa photo)

**Cible** : la face palmaire **au niveau des têtes du majeur et de l'annulaire** — milieu des deux centres de MCP,
w = face palmaire de la plaque : (u, v, w) = **(7,755 ; 0,000 ; 0,600) cm**. Kapandji 10 reste la cote clinique citée
(§ 25.3) ; la comparaison se fait avec cette cible.

- **Les grandeurs du § 25 restent valables** (pulpe -> base palmaire de MC5 2,523 cm, P1 +10,9°) ; **l'écart change** :
  la même pose (26,5 / 25 ; 60,5 ; 71,75°) est à **2,988 cm** de la cible corrigée.
- **Pose la plus proche de la cible corrigée** (grille 6⁴ + motifs depuis 6 départs, butées actuelles) : **CMC 26,5° /
  −17,0° (adduction en butée) ; MCP 60,5° ; IP 80,5°** — **les quatre butées atteintes** — **il manque 2,62 cm**,
  **P1 / plan palmaire +19,5°** (cible 0°). Aucune pénétration.
- Butées relâchées seules (+20°) : flexion de CMC **2,06 cm** (le seul gain notable, 0,57 cm ; P1 8,4°), adduction
  2,49, MCP 2,54, IP 2,53. Sans aucune butée (en mémoire) : contact à **CMC 58,6° / −48,9°, MCP 40,5°, IP 109°, P1
  −4,8°** — il faudrait **32° de flexion et 32° d'adduction au-delà des butées**.

### 26.2 La pose A — pulpe du pouce contre pulpe de l'annulaire (photo de profil)

**Photo** (`8d11304e…`, 946 × 2048 px, un panneau ; repères dans `PHOTO_A`, ±10 px ; non commitée) :

- **plan palmaire** vu par la tranche : sa trace = le bord palmaire du majeur tendu, (415, 300) -> (400, 850) px ;
- **annulaire** : P1 de (400, 945) à (850, 915) -> **84,6°** du plan palmaire (MCP ≈ 90° : confirmé) ;
- **axe du pouce** -> plan palmaire : **54,5°** (centre de la MCP du pouce (560, 1200) -> pulpe (880, 985)) ;
  **47,8°** (base du pouce sur la paume (420, 1380) -> pulpe). **Estimation de Tony : 45°** -> **écart +2,8 à +9,5°**
  selon le point de départ ; c'est le choix des points qui domine (pointage ±3°). Angles **projetés** (profil).

**B5** (annulaire MCP 90°, dans sa butée 90,5°, IPP / IPD 0 ; pouce dans ses butées ; distance pulpe -> pulpe = les
sommets les plus proches des pièces distales ; grille 9⁴ = 6 561 poses + motifs) : **pose la plus proche CMC 26,5° /
25,0° (les deux en butée) ; MCP 18,4° ; IP 54,8°** — **il manque 1,39 cm** ; **P1 / plan palmaire 40,5°** (corde MCP ->
bout 24,4°). **Aucun volume** : seule paire, paume / manchon 0,024 cm (dette tolérée).

**Ce qui bloque, preuve par butée relâchée seule** : **l'abduction de la CMC (25°) en premier** — +10° : 0,53 cm ;
**+18° : contact** (CMC 26,5 / **43°**, MCP 2,4°, IP 58,8°, **P1 55,0°**) ; la flexion de CMC relâchée ne gagne que
0,20 cm (plafond à 36°) ; MCP, IP, adduction, extension : 0. Sans aucune butée : contact à abduction 45°, **P1 55,3°**
— **l'angle mesuré sur la photo (54,5°)**. Les pénétrations au contact sans butée sont celles du contact lui-même
(`annulaire_p2` / `pouce_p2` 0,196 cm, joues d'IPD de l'annulaire jusqu'à 0,216 cm) : pulpe contre pulpe.

**Comparaison des deux poses** : **la pose 1 est la plus exigeante** — 2,62 cm, **quatre** butées atteintes, et il
faudrait ~32° au-delà **de deux** butées (flexion et adduction de CMC) ; la pose A manque 1,39 cm, **une seule** butée
la bloque (abduction de CMC) et +18° suffisent. Elles tirent la CMC dans **deux directions opposées** : la pose 1
couche le pouce (flexion + adduction : vers la paume), la pose A l'écarte (abduction palmaire). Les +18° d'abduction
de la pose A dépassent la butée de 25° ; l'arc publié d'abduction-adduction est 42° (Cooney 1981), que B5 partage 25 /
17 (partage calibré sur la pince, sans source, § 11) : 43° d'abduction depuis le neutre dépasse **l'arc entier**.

### 26.3 B1 — la CMC du pouce de B5 : deux degrés de liberté, circumduction continue (lu dans le code)

- **Deux degrés de liberté, indépendants.** `fr3d/articulations/b5_main.py`, `rigide_cmc(flexion, abduction, p)` :
  `rot(P_fe, fe, flexion) ∘ rot(P_aa, aa, abduction)` — **flexion-extension** autour de l'axe FE de Crisco 2015, fixe
  dans le trapèze, et **abduction-adduction** autour de l'axe AA porté par le métacarpien (`axes_cmc`,
  `Parametres.axe_crisco_fe` / `axe_crisco_aa`, poses H1-H4). Butées : `Parametres.butees_cmc` = flexion 26,5 /
  extension 26,5 / abduction 25 / adduction 17° ; domaine = `B5.bornes_pouce` -> `cm.domaines`
  (`pouce_cmc_flexion`, `pouce_cmc_abduction`), **un rectangle** en (φ, α), sans contrainte croisée.
- **Pas de loi de couplage.** La loi ψ = 0,5 φ + 0,5 α de FR3DV2-26 a été **retirée** au § 16.3 (« PLUS DE LOI DE
  COUPLAGE ») : la rotation axiale du 1ᵉʳ métacarpien n'est **ni un degré de liberté ni une loi**, c'est la rotation
  **conjointe** produite par les deux axes obliques (lue par `rotation_axiale_trapeze`) ;
  `Parametres.butee_rotation_axiale_deg = None` (pas de source, pas de butée). `transformations` refuse une clé
  `pronation` ou `opposition`.
- **Circumduction continue : oui.** Toute paire (φ, α) du rectangle est une pose : n'importe quelle direction
  intermédiaire entre les deux axes est atteinte, et le bord du rectangle se parcourt continûment (c'est le cône du
  § 26.4, mesuré sur 160 points du bord). **Degré de liberté manquant** : aucun pour la circumduction ; ce qui n'existe
  pas, c'est une **rotation axiale indépendante** (pronation volontaire du 1ᵉʳ métacarpien) — anatomiquement conjointe,
  donc cohérente avec Cooney / Crisco, et **sans source qui en ferait un degré de liberté**.

### 26.4 B2 — le cône de la pulpe du pouce, mesuré

Pouce **tendu** (MCP = IP = 0), CMC balayée sur **tout** son domaine — les 160 points du bord du rectangle (φ, α) ;
vecteur C -> pulpe (`bout`). Pas de loi de couplage à appliquer (§ 26.3).

| grandeur | pulpe (MC1 + P1 + P2) | tête de MC1 (MC1 seul) |
|---|---|---|
| **bras de levier** C -> point (neutre ; min-max sur le bord) | **11,00 cm** (10,89-11,11) | 4,56 cm (4,46-4,67) |
| **contour décrit** : largeurs le long des axes principaux | **6,82 × 13,06 cm** | 2,44 × 5,26 cm |
| diamètre maximal (corde la plus longue) | 13,32 cm | 5,41 cm |
| **ouverture totale** (axes principaux) | 34,5° × 61,5° | 30,0° × 60,0° |
| **demi-angles** = atan(demi-largeur / bras) | **17,2° / 30,7°** | — |
| angles extrêmes depuis le neutre, le long des axes : flexion / extension / abduction / adduction | **25,4 / 25,2 / 20,8 / 14,1°** | 26,4 / 25,9 / 18,2 / 12,3° |
| forme | **quadrilatère arrondi, allongé** (image du rectangle 53° × 42° par deux axes obliques) ; neutre décentré (12,4° à 42,0° du bord) — ni cercle ni arc partiel | idem |

**La cible de Tony, calculée de la même façon** (estimation à vue d'œil, à traiter comme approximative) : cercle de
**≈ 5 cm** de diamètre décrit par **le bout du pouce**, bras = MC1 + P1 + P2 de B5 = 11,00 cm -> **demi-angle ≈
atan(2,5 / 11,0) = 12,8°**. **Ne pas confondre** le cercle (≈ 5 cm, une trajectoire) et le bras de levier (11 cm, une
longueur) : le cercle ne mesure pas la longueur du pouce.

**Écart** : B5 **17,2° / 30,7°** contre Tony **≈ 12,8°** -> **le cône de B5 est PLUS OUVERT de 4,4 à 17,9°**. **Sur le
fond** : à longueurs égales, un cône plus étroit dans B5 aurait été un déficit angulaire, pas une question de
longueur — **ce n'est pas le cas** : **B5 n'a pas de déficit d'ouverture de circumduction**. (Si le cercle de Tony
était celui de la tête de MC1 — « le premier métacarpe comme une phalange proximale » —, B5 décrit 2,44 × 5,26 cm :
comparable, pas plus étroit.) Ce qui manque est ailleurs : **où le cône pointe** (le neutre de MC1 et les axes) et
**la paume** (§ 26.9).

**Références de l'amplitude de la CMC déjà dans B5** : Cooney et al. 1981 (*JBJS Am* 63(9) : 1371-1381, PMID 7320028,
résumé) — arcs 53° flexion-extension / 42° abduction-adduction / 17° rotation axiale, utilisés pour `butees_cmc`
(53 = 26,5 + 26,5 ; 42 = 25 + 17) ; Crisco et al. 2015 (*J Hand Surg Am* 40(2) : 289-296, PMC4306611, Results « Bone
Kinematics ») — **axes** de la CMC (`axe_crisco_fe`, `axe_crisco_aa`) et arc 45° extension-flexion / 42° abduction-
adduction. **Ce qui manque pour la circumduction** : aucune source ouverte ne publie le **contour** de circumduction
(l'enveloppe complète, pas deux arcs) os à os ; Crisco, Patel, Halilaj, Moore 2015 (*J Biomech Eng*, PMC4574857) en
parle (« envelope ») mais ne donne en degrés que θ de 1,5 à 77° toutes directions confondues ; Serra López et al.
2021 (PMC8991865, tableau 2) mesure une circumduction **au bout du pouce** (extension 58,4°, flexion 39,9°), pas à la
CMC.


### 26.5 Le partage 26,5 / 26,5 de la flexion de la CMC : cherché, pas trouvé -> HYPOTHÈSE EXPLICITE

Cherché : une mesure de la flexion ET de l'extension de la trapézo-métacarpienne **séparées, depuis un neutre**, os à os.
**Aucune n'a été ouverte.** Ce qui existe :

- Crisco et al. 2015, *J Hand Surg Am* 40(2) : 289-296, PMC4306611, texte intégral, Results « Bone Kinematics » :
  « The mean extension-flexion range of motion was 45° (SD: 15°, CI: 5°) » — un **arc**, positions maximales
  seulement, neutre non défini ;
- Halilaj et al. 2013 (PMC3594374, § 2.3) : définit le neutre (« the axes of the two segment coordinate systems are
  aligned ») sans cinématique ; Halilaj et al. 2014 (PMC3940759) : neutre en attelle « approximately 0° of
  flexion/extension », tableau 2 = variations chargé / non chargé seulement ; Halilaj et al. 2015 (PMC4492811) :
  positions où les ligaments sont les plus longs (ex. « 8.5 ± 8.1° of flexion » au pot), pas des maxima ;
- **Serra López et al. 2021**, *J Hand Surg Glob Online* 3(4) : 190-194, PMC8991865, texte intégral, tableau 2 —
  **la plus proche** : témoins, extension max **58,4°** (± 9,1), flexion max **39,9°** (± 8,7), le neutre fixant
  « 0° of abduction and 0° of extension » ; **mais** capteur électromagnétique **au bout du pouce** pendant la
  circumduction, pas un angle os-à-os (« motion at the thumb CMC is not directly measured », les auteurs) ;
- Gehrmann et al. 2010 (PMID 20807622, résumé) : arcs seulement (59 ± 10°).

**Décision appliquée (consigne)** : le partage 26,5 / 26,5 est **assumé comme hypothèse explicite HYP-PARTAGE-FE**,
écrite dans le code (`b5_main.Parametres.butees_cmc`, commentaire seul, valeur inchangée) et ici. Si Serra López
devait servir un jour, il pencherait vers **plus d'extension que de flexion** (58 / 40) — l'inverse de ce que le geste
demande.


### 26.6 C bis — la planche

`docs/FR3DV2-27-planche-kapandji10-suite/planche_kapandji10_suite.png` (LISEZMOI à côté ; 4 rendus, aucune vue
refusée) : **pose 1 obtenue** (pouce couché, cible corrigée) et **pose 2 obtenue** (pouce / annulaire), B5 commité,
butées actuelles, de face et de trois-quarts, main entière, poignet, avant-bras, barre de 2 cm, cible entourée ; **les
deux cibles photographiées en vignettes** — des **schémas** tracés depuis les repères mesurés, **aucune photo de Tony
n'est commitée** (dépôt public). Marge grise : angles P1 (B5 et photo), distances résiduelles, volume qui bloque, cône
(B5 et Tony, demi-angles), gain de l'arche (bases avant / après, recouvrement).

### 26.7 D1 — l'arche transversale dans le code : les deux niveaux

**Niveau articulaire (degré de liberté).** **B5 n'a pas de degré de liberté de CMC 4 / CMC 5** : `b5_main.py` n'a ni
os de métacarpien 4 / 5 ni angle d'arche (`transformations` ne connaît que les doigts, le pouce et l'os `main` fixe).
L'arche existe **seulement comme pose de mesure** dans `fr3d/checks/arche_flexion.py` (commit `306772b`, installée
dans le processus par `arche_flexion.installer`) : flexion de la CMC autour de +v par le centre de CMC de Buchholz
(`centre_cmc`), et pour le 5ᵉ une rotation autour de son grand axe (−u), appliquée avant la flexion (`rigide_rayon`).
Amplitudes : `BUTEES_SOURCE_DEG` = **CMC 4 flexion 7,65°, rotation 0** ; **CMC 5 flexion 14,67°, rotation 27,30°**
(Buffi 2013, tableau 1) ; engagées à −5° (`engagee`) ; `HYPOTHESE_FLEXION_DEG` (CMC 4 10-15°, CMC 5 20-30°) sans
source. `cm.domaines(butees_arche=…)` sait porter un domaine d'arche (`<d>_arche`), mais B5 ne l'appelle pas.

**Niveau volume.** **La paume de B5 est UNE pièce rigide** : `paume`, os `main`, une boîte de 8 sommets
(u 2,7-6,04 ; v −3,18 à +3,17 ; w ±0,6 cm), partagée par tous les rayons ; le centre de la CMC du pouce
(C = 2,6 ; −3,7 ; 1,0) et la plaque sont sur le même os fixe. Dans B5, **la largeur base du pouce -> base de
l'auriculaire ne peut pas varier** : 7,59 cm, constante. Dans la pose de mesure, l'arche déplace la barre `<d>_mc` et
les femelles de la MCP, **pas la plaque** : les barres MC4 / MC5 et le pont de la MCP 5 **traversent la plaque**
(§ 18.3, § 24 : `auriculaire_mc / paume`, `auriculaire_mcp_pont / paume`…). **La cause est donc double et
hiérarchisée** : le degré de liberté manque dans B5 (il n'existe qu'en mesure), ET même en mesure, **c'est le volume
unique de la paume qui l'empêche** — précisément ce que le découpage en trois zones
(`wip-fr3dv2-27-paume-trois-zones`) doit lever.

### 26.8 D2 — les références

| CMC | source | ce qu'elle mesure | flexion-extension | rotation (pronation-supination) | autre |
|---|---|---|---|---|---|
| **CMC 4** | Buffi JH, Crisco JJ, Murray WM, *J Biomech* 2013 ; 46(12) : 2104-2108, PMC3788642, **texte intégral, tableau 1** | in vivo, scanner, **1 sujet**, 7 postures, angles depuis la « Extended Posture » | **7,65°** | **8,44°** | abduction-adduction 3,07° |
| **CMC 5** | idem | idem | **14,67°** | **27,30°** | abduction-adduction 11,37° ; erreur de segmentation de l'axe PS 6,17 ± 3,06° |
| CMC 4 / CMC 5 | El-Shennawy et al., *J Hand Surg Am* 2001 ; 26(6) : 1030-1035, PMID 11721246, **résumé** | **cadavres** | 4ᵉ : 7 à 20° ; 5ᵉ : **27°** | 4ᵉ : 5 à 27° ; 5ᵉ : **22°** | — |
| CMC 5 | McRae et al., *Cureus* 2019, PMC6975243, Discussion (citations **secondaires**) | — | « most commonly quoted as being 10-15 degrees » ; « may be as much as 35 degrees » (sans référence) | 10-15° après flexion complète | non retenu comme source |

**Buffi suffit-il ?** **Non, partiellement** : B5 (`BUTEES_SOURCE_DEG`) prend la flexion des deux CMC et la rotation
du 5ᵉ, mais **met à 0 la rotation du 4ᵉ (Buffi : 8,44°)** et **ignore l'abduction-adduction du 5ᵉ (11,37°)** — un
glissement du 5ᵉ vers l'annulaire qui rapproche aussi la base de l'auriculaire du pouce. Et Buffi, c'est **un sujet** ;
le cadavre d'El-Shennawy donne près du double en flexion du 5ᵉ (27°).

**Largeur de paume, main à plat contre arche creusée : aucune mesure publiée en cm n'a été trouvée.** Sangole & Levin
(2008-2009, résumés) donnent des **pourcentages** de variation d'arche pendant la saisie (sphérique 47,4 %,
cylindrique 63,7 %), pas de largeur ; Gabra et al. 2012 (PMC3594106) mesure l'arche **carpienne** (22,6 ± 2,7 mm),
pas la paume. **Le 1 cm de Tony est donc une estimation du propriétaire de la main** — une donnée recevable, **pas une
source**, et **probablement un minimum sous-estimé** : le calcul ci-dessous **n'est pas borné à 1 cm**.

**D0 — constat, tel quel** : **avec la main sans creusement, Tony ne touche ni la base de l'auriculaire ni aucune autre
partie de l'auriculaire avec le pouce. Le creusement est donc obligatoire pour ce geste.** Le recouvrement à 0,00 cm
sur les 88 poses (§ 24.3) est **cohérent avec une paume rigide** : ce **n'est pas un défaut des réglages du pouce**, et
**aucune poursuite du réglage du pouce ne le fera apparaître**.

### 26.9 D3 — le creusement, calculé (CALCUL DE CIBLE, en mémoire ; rien n'est modifié)

**Modèle de mesure** : B5 commité ; l'arche de `arche_flexion` (flexion f de la CMC autour de +v, rotation r du 5ᵉ
autour de son grand axe) **plus, en mémoire seulement, l'abduction-adduction de la CMC 5** (`deviation` d, rotation
autour de +w par le centre de CMC, tête vers le pouce) que `arche_flexion` n'a pas et que Buffi donne (11,37°). Pour
chaque arche : la meilleure pose du pouce vers la base palmaire de l'auriculaire (centre de MCP 5 emporté + face
palmaire), **le pouce dans ses butées actuelles**. Grille : f5 ∈ {0, 10, 14,67, 20, 25, 30, 35, 45}, r5 ∈ {0 ; 27,3},
d5 ∈ {0 ; 11,37 ; 20 ; 30}, × 4 hypothèses de départ de MC1 (256 arches) ; f4 (CMC 4) à part. Contact = ≤ 0,05 cm.

**Décomposition aux amplitudes de Buffi 2013** (B5 commité) :

| étape | pouce -> base de l'auriculaire | gain | bases pouce -> auriculaire |
|---|---|---|---|
| sans arche (paume rigide) | **2,523 cm** | — | **7,589 cm** |
| + MC4 seul (flexion 7,65°) | 2,523 | **0** (la cible est sur MC5) | 7,589 |
| + MC5 flexion 14,67° | 1,363 | **1,160** | 7,44 |
| + MC5 rotation 27,30° | 1,256 | 0,107 | 7,44 |
| + MC5 abduction 11,37° (absente d'`arche_flexion`) | **0,854** | **0,402** | **6,531 (−1,06 cm)** |
| **reste à Buffi complet** | **0,854 cm** | | |

**Part de MC5 : 1,67 cm sur 2,52 (66 %)** — dont la flexion 1,16, l'abduction 0,40, la rotation 0,11. **Part de MC4 :
0** pour ce contact (et **négative** pour la pose A, ci-dessous). **Reste : 0,85 cm (34 %).** Le rapprochement des
bases, **1,06 cm**, vient **presque entièrement de l'abduction de la CMC 5** : la flexion et la rotation seules ne
rapprochent les bases que de 0,15-0,25 cm (7,59 -> 7,35 au mieux) — **le centimètre de Tony ne s'obtient pas sans ce
degré de liberté**.

**Arche minimale au contact : aucune dans la grille.** La plus proche : **CMC 5 flexion 25°, rotation 27,3°, abduction
11,37° (1,70 × Buffi)** -> **0,22 cm**, bases 6,52 cm. Au-delà, plus de flexion **éloigne** la cible (la tête de MC5
passe sous la pulpe : 0,81 cm à 30°, 1,87 cm à 45° sans abduction). Le dernier pas est donc **articulaire, côté
pouce** (§ 26.10).

**À l'arche de Buffi complète** (MC5 14,67 / 27,3 / 11,37° ; MC4 7,65°) :

- **recouvrement de l'auriculaire** (§ 22.4, pouce de la meilleure pose, auriculaire MCP 90°, IPP 0-100 × IPD 0-70,
  88 poses) : **0,601 cm sur les 88 poses** (0,00 sans arche) ; à l'arche la plus proche (f5 25°) : 0,08 cm (le pouce
  passe plus loin) ;
- **pose A** (pouce / annulaire) : **2,665 cm** — **plus loin** que sans arche (1,39 cm) : la flexion de la CMC 4
  descend la base de l'annulaire vers la paume, son bout (MCP 90°) part avec elle. Le creusement qui sert
  l'auriculaire **dessert** le contact pouce / annulaire de la photo de profil ;
- **volumes** : les barres MC4 / MC5 et le pont de la MCP 5 sont, **dès le repos**, logés **dans** la plaque unique
  (en mesure, sur leurs os virtuels : `annulaire_mc / paume` 0,300, `auriculaire_mc / paume` 0,300,
  `auriculaire_mcp_pont / paume` 0,160 cm) — c'est la plaque d'un seul bloc ; à Buffi, la barre MC5 sort de la plaque
  (0) mais **`annulaire_mc / paume` reste à 0,287 cm** et **les deux rayons se touchent**
  (`annulaire_mcp_pont / auriculaire_mcp_joue_r` 0,079 cm) : **le volume qui empêche l'arche est la plaque rigide**,
  et la MCP 4 contre la MCP 5.

**L'hypothèse de départ de MC1, combinée** (même grille d'arche ; « écarté » = MC1 48 / 39° osseux ; « tourné » =
orientation axiale 19,1 + 15° ; les deux) :

| MC1 | sans arche | MC5 à Buffi (14,67 / 27,3 / 11,37°) | arche la plus proche de la grille | apporte |
|---|---|---|---|---|
| **commité** (37,6 / 23,8°, 19,1°) | 2,523 | **0,854** | 0,220 (f5 25 / r5 27,3 / d5 11,37) | — |
| écarté (48 / 39°) | 2,570 | 0,919 | 0,638 (f5 20 / r5 0 / d5 20) | **rien** (−0,05 à −0,07 cm) |
| tourné (+15°) | **2,188** | **0,836** | 0,789 (f5 14,67 / r5 0 / d5 20) | **+0,34 cm sans arche, +0,02 à Buffi** |
| les deux | 2,911 | 1,619 | 1,467 | **pire** (−0,39 à −0,77 cm) |

**Chacune** : « tourné » aide seule (0,34 cm sans arche) mais son apport **disparaît une fois l'arche installée**
(0,84 contre 0,85 cm) ; « écarté » n'aide pas ; **les deux ensemble font pire** que chacune. **Ce que la somme
laisse** : **0,84 à 0,85 cm à l'arche de Buffi, 0,22 cm au mieux** — aucune combinaison de la grille ne donne le
contact. **L'hypothèse de MC1 ne comble pas le reste.**

### 26.10 Ce qui reste après le creusement — la conclusion sur la butée de flexion de la CMC, maintenant

À l'arche de Buffi complète (MC5 14,67 / 27,3 / 11,37° ; MC4 7,65°), chaque butée du pouce relâchée seule, par pas de
2°, jusqu'au contact (en mémoire ; `reste_a_buffi`) :

| cible | butée relâchée | résultat |
|---|---|---|
| base de l'auriculaire (départ 0,854 cm) | **flexion de CMC** | **0,091 cm** à **+21,4° -> CMC 47,9°** (adduction −12,6°, MCP 60,5°, IP 80,5°), **P1 / plan palmaire 4,4°** (à plat) ; au-delà, plus de gain |
| | abduction de CMC | contact à +50° (75°, P1 1°) — hors de toute amplitude |
| | MCP | 0,40 cm à +36° (96,5°) |
| | IP, adduction | 0,85 cm (rien) |
| pulpe de l'annulaire, pose A (départ 2,665 cm) | **abduction de CMC** | contact à **+32° -> 57°** (P1 61°) |
| | flexion de CMC, MCP, IP, adduction | 2,50 à 2,67 cm (rien) |

**La conclusion sur la butée de flexion**, une fois le creusement calculé : **sans arche, il fallait ≈ 66°** (§ 25) ;
**avec l'arche de Buffi, ≈ 48°** suffisent à poser la pulpe sous l'auriculaire **à plat** (0,09 cm, P1 4,4°). La
différence (≈ 18°) **était le creusement manquant**. 48° depuis le neutre **reste au-delà de la butée de 26,5°**, mais
**en deçà de l'arc publié de 53°** (Cooney 1981) : il tiendrait dans l'arc **si le partage** penchait vers la flexion
(≈ 48 / 5) — or ce partage est **sans source** (HYP-PARTAGE-FE, § 26.5), et la seule mesure séparée ouverte (Serra
López 2021, au bout du pouce) penche dans l'**autre** sens (flexion 39,9 < extension 58,4). **Le découpage en trois
zones ne suffit pas à lui seul** : il lève le volume (la plaque) et ouvre le degré de liberté de la CMC 5 — ce qui
vaut 1,67 cm sur 2,52 — **mais il reste ≈ 0,85 cm qui ne se comblent qu'en dépassant une butée du pouce** (flexion de
CMC à ≈ 48°), ou en dépassant Buffi (1,7 × : 0,22 cm, toujours pas de contact).

### 26.11 Ce que Pepper doit trancher

1. **La flexion de la CMC du pouce** : 26,5° (hypothèse HYP-PARTAGE-FE) ou un partage plus fléchi de l'arc de 53°
   (≈ 48 / 5 donne le pouce couché avec l'arche de Buffi) — sans source de répartition. Faut-il aller chercher une
   mesure os-à-os séparée (Kuczynski 1974, Hollister 1992, Luker 2014 n'ont pas été ouverts) avant de décider ?
2. **L'abduction de la CMC** : la pose de profil (pouce / annulaire) demande 43° depuis le neutre (25° aujourd'hui,
   partage 25 / 17 calibré sur la pince) ; avec l'arche, 57°. Les deux poses tirent la CMC dans des directions
   opposées : un partage qui sert l'une ne sert pas forcément l'autre.
3. **L'abduction-adduction de la CMC 5** (Buffi 11,37°), **absente d'`arche_flexion`** : c'est elle qui donne le
   centimètre de Tony (1,06 cm) et 0,40 cm de contact. À ajouter au découpage en trois zones ? Et la rotation de la
   CMC 4 (Buffi 8,44°), mise à 0 dans B5 ?
4. **La CMC 4 dessert la pose A** (1,39 -> 2,67 cm quand elle fléchit) : le creusement doit-il être porté **par la
   seule CMC 5** pour ce geste, ou la pose A demande-t-elle un autre mouvement de l'annulaire ?
5. **Buffi = un sujet** ; El-Shennawy (cadavres) donne 27° de flexion à la CMC 5 (près du double). Quelle source fixe
   l'amplitude du creusement ?
6. **Le cône** : B5 n'a pas de déficit d'ouverture (17-31° contre ≈ 13° estimés par Tony) — l'hypothèse « pouce trop
   peu écarté / pas assez tourné » ne comble pas le reste (§ 26.9) : on la laisse de côté ?

### 26.12 Commandes, tests

- `python -m fr3d.checks.mesure_kapandji10_suite` (596 s, 8 processus, lancé sur `129246d`) puis
  `python -m fr3d.checks.mesure_kapandji10_suite --reste` ;
- planche : `C:/dev/blender/blender-4.5.9-windows-x64/blender.exe -b --factory-startup --python-exit-code 1 --python
  fr3d/blender/planche_kapandji10_suite.py -- --dossier docs/FR3DV2-27-planche-kapandji10-suite/brutes --echantillons
  32` puis `python fr3d/blender/legendes_kapandji10_suite.py docs/FR3DV2-27-planche-kapandji10-suite/brutes
  docs/FR3DV2-27-planche-kapandji10-suite/planche_kapandji10_suite.png` ;
- `python -m pytest -q tests/test_projet.py tests/test_planches_etiquettes.py tests/test_pose_repos_pouce.py
  tests/test_checks.py tests/test_pouce_enroule.py tests/test_eventail.py tests/test_pivot_mobile.py
  tests/test_arche_flexion.py tests/test_axes_crisco.py` : **86 passed, 4 xfailed, 1 failed** — l'échec est le même,
  antérieur (`test_toute_scene_qui_monte_b5_est_couverte` sur `planche_oppositions_arche`, depuis 58e84cd).

---

## 27. Construction : abduction de CMC du pouce à 43°, paume en trois zones, MC5 mobile

**Cadre** (décisions de Pepper, Tony : « on construit ») : (1) abduction de CMC du pouce à 43° ; (2) paume en trois
zones reprise de `e89bd2b`, rayon de MC5 mobile à sa CMC aux amplitudes de Buffi 2013, plaque découpée pour le manchon
de CMC ; (3) MC4 fixe, rotation de 8,44° comprise ; (4) partage 26,5 / 26,5 de la flexion de CMC inchangé — **HYPOTHÈSE
NON SOURCÉE (HYP-PARTAGE-FE)**. Garde-fous : poing vert, k = 31°, MC1 48 / 39°, pivot mobile, +w 0,2 cm, marges, seuils
et planchers inchangés. Mesures : `python -m fr3d.checks.mesure_construction_s27 <sortie.json>` lancé **sur deux
arbres** (avant = `fdaf1cd`, worktree détaché, les nouveaux scripts copiés ; après = la tête) — même code de mesure.

(§ 28.1 : la source de 43° est désormais écrite « mesure photo Tony, arc publié 42° (Cooney 1981) dépassé ».)
**Anomalie, en tête** : **43° n'est pas une valeur de Cooney 1981.** Cooney (JBJS Am 63(9) : 1371-1381, PMID
7320028) publie un **ARC** de 42° d'abduction-adduction, pas 43° depuis un neutre. 43° est la valeur qui, dans B5,
donne le contact de la pose 2 (§ 26.2 : 25 + 18). L'adduction restant à 17°, **l'arc de B5 vaut 60°** (> 42°). Appliqué
tel que décidé, écrit tel quel dans le code (`Parametres.butees_cmc`) ; les tests qui vérifiaient l'arc de Cooney et la
règle A0 + 5 du § 18.1 sont passés en échec attendu **avec cette raison** (`test_arc_d_abduction_adduction_de_cooney`,
`test_partage_des_arcs_autour_du_neutre`, `test_partage_abduction_25_17_regle_stricte_sans_loi`, `test_b5_inchange`).

### 27.1 L'abduction à 43° (rouge, puis vert)

- **Rouge** (`tests/test_construction_s27.py::test_pose2_contact_dans_les_butees`, `fr3d.checks.pose2_pouce_annulaire` :
  annulaire MCP 90°, IPP / IPD 0, pouce dans ses butées, grille 7⁴ + motifs ; contact ≤ 0,05 cm) sur `fdaf1cd` :
  **1,3897 cm**, CMC 26,5 / 25,0° (deux butées), MCP 18,40°, IP 54,87°, P1 / plan palmaire 40,5°.
- **Vert** (`b6c5aeb`) : **0,0038 cm**, **CMC 26,5° / 43,0°, MCP 2,04°, IP 52,23°**, P1 55,3° (photo : 54,5°).
  « Contact » = sommets les plus proches à 0,004 cm : **les pulpes se recouvrent** — `annulaire_ipd_joue_r / pouce_p2`
  0,077, `annulaire_p3 / pouce_p2` 0,074, `annulaire_p3 / pouce_bout` 0,067, `annulaire_ipd_tenon / pouce_p2` 0,066,
  `annulaire_ipd_tenon / pouce_bout` 0,050, `annulaire_ipd_joue_r / pouce_bout` 0,002 cm (pulpe contre pulpe, aucune
  autre paire).
- **Ce que la butée plus large déplace** :
  - balayage du pouce (B5 seul, CMC {−26,5 ; 0 ; 26,5} × abduction {−17 ; 0 ; 25 ; 34 ; 43} × MCP / IP {0 ; max},
    `fr3d.checks.balayage_abduction_cmc`) : seule paire, avant comme après, `paume / pouce_cmc_manchon` 0,0243 cm (coin
    26,5 / 25) ; **aucune pénétration aux abductions 34° et 43°** ;
  - balayage complet du domaine (grille 9 × 13, avant le découpage) : dans le modèle du § 24, la plaque / manchon
    monte de 0,090 à **0,110 cm** (CMC 13,25 / 43°) — c'est ce que la découpe du § 27.2 supprime ;
  - **la pince bouge** (le solveur va au bord du domaine réduit, 43 − 5 = 38°) : × 1,0 abduction 20 -> **38°**, flexion
    11,24 -> −7,16°, face à face 87,2 -> 70,3°, exacte ; marge 5,00° (`test_marge_lue_sur_la_pince_retenue` vert) ;
  - **oppositions** (B5 seul, × 1,0) : annulaire 1,774 -> **0,464 cm**, auriculaire 2,396 -> **1,442 cm** ; dans le
    modèle du § 24 : annulaire 1,509 -> **exacte**, auriculaire 1,202 -> **exacte** ;
  - **le pivot mobile ne bouge pas** : son amplitude était lue sur l'opposition vers l'annulaire au coin (21,5° ;
    butée d'abduction − 5) et aurait suivi la butée (1,116 -> 1,294 cm) ; la pose de calage est **figée à α = 20°**
    (`pivot_mobile.ABDUCTION_CALAGE_PIVOT_DEG`) : 1,116 cm, `test_amplitude_hypothese` vert.

### 27.2 La paume en trois zones, MC5 mobile, la plaque découpée

- **Reprise de `e89bd2b`** (`wip-fr3dv2-27-paume-trois-zones`) sur la tête, pas de merge : le code de `b5_main`
  réappliqué à la main (la tête avait bougé : 27 commits), `arche_flexion` (`jeux_paume`, `poing`) et
  `test_empreinte_enveloppes` (plan de coupe entre les rayons 2 et 3) par `git apply` du diff du commit ; **artefacts,
  planche et tests du WIP non repris** (ils lisaient un `mesures_arche_flexion.json` du WIP, « rien ne se traverse
  n'est pas encore prouvé »). Zones : `paume` (centrale, fixe, MC2 / MC3), `paume_annulaire`, `paume_auriculaire`
  (os `main`, emportées par leur rayon dans `arche_flexion.pieces_posees`), `paume_thenar` (os `pouce_mc`), pli 0,3 cm.
- **MC5 mobile à sa CMC** : `arche_flexion.rigide_rayon(..., deviation)` porte maintenant l'abduction-adduction de la
  CMC (autour de +w, tête vers le pouce), en plus de la flexion et de la rotation ; `DOMAINE_MC5_DEG` = **flexion
  0-14,67°, rotation 0-27,30°, abduction 0-11,37°** (Buffi 2013, tableau 1, un sujet) ; `arche_mc5()` refuse un angle
  hors domaine. **Le degré de liberté vit dans `arche_flexion`** (comme l'arche du § 18.2) : B5 n'a toujours pas d'os de
  métacarpien 5 (voir § 27.6).
- **MC4 fixe, vérifié dans le code** : `arche_mc5()` ne contient que `auriculaire` ; aucune flexion ni rotation de MC4
  n'est ouverte (`test_mc4_fixe_mc5_mobile_aux_amplitudes_de_buffi`). **Réserve** : la configuration `engagee` du § 18.2,
  que le modèle du § 24 installe, fléchit toujours la CMC 4 de 2,65° (non touchée : le § 24 ne bouge pas).
- **Plaque découpée** : la zone centrale est un prisme (u, v) dont le coin radial-proximal est chanfreiné
  (`chanfrein_paume_u_cm` 1,45, `chanfrein_paume_v_cm` 1,50 ; minimum mesuré 1,32 × 1,39 cm sur les sommets du manchon
  dans la tranche de la plaque, 3 modèles × 3 longueurs, grille 13 × 16) ; le bras de CMC (`pouce_cmc_bras`) est
  prolongé jusqu'au chanfrein (0,3 cm dedans). **`paume / pouce_cmc_manchon` : 0 sur tout le domaine** (grille 9 × 13,
  B5 seul, pivot mobile seul, modèle du § 24, × 0,9 / 1,0 / 1,1) ; avant : 0,057 / 0,066 / 0,078 (B5), 0,090 / 0,118 /
  0,147 (pivot mobile), 0,092 / 0,090 / 0,093 cm (§ 24) — `test_manchon_de_cmc_ne_touche_plus_la_plaque`.

### 27.3 Le recouvrement pouce / auriculaire, avec l'arche de MC5

Pouce à sa meilleure pose vers la base de l'auriculaire (`mesure_kapandji10_suite.Main`, grille 6⁴ + motifs), puis
recouvrement du § 22.4 (auriculaire MCP 90°, IPP 0-100 × IPD 0-70, 88 poses). Grille de CMC 5 : flexion {0 ; 7,3 ;
14,67} × rotation {0 ; 13,65 ; 27,3} × abduction {0 ; 5,7 ; 11,37}, MC4 fixe.

| CMC 5 (flexion / rotation / abduction) | avant (fdaf1cd, arche en mémoire) | après | min-max, poses > 0 | bases pouce -> auric. | pénétrations (après) |
|---|---|---|---|---|---|
| 0 / 0 / 0 (sans arche) | 0,00 | **0,00** | 0 / 88 | 7,589 | aucune |
| **14,67 / 27,3 / 11,37 (Buffi)** | 0,601 (MC4 7,65 compris, § 26) / 0,601 | **1,291** | 1,291-1,291, 88 / 88 | **6,531 (−1,06)** | **`paume_annulaire / paume_auriculaire` 0,314** |
| 14,67 / 27,3 / 5,69 | 0,37 | 1,301 | 88 / 88 | 6,992 | `paume_annulaire / paume_auriculaire` 0,014 |
| **14,67 / 27,3 / 0** | 0,08 | **1,441** | 88 / 88 | 7,438 | **aucune** |
| 7,34 / 27,3 / 0 | 0,80 | 1,802 | 1,762-1,802, 88 / 88 | 7,506 | aucune |
| 0 / 27,3 / 0 | 1,15 | 0,941 | 72 / 88 | 7,589 | aucune |
| 0 / 13,65 / 5,69 (½ Buffi) | 0,00 | 0,280 | 48 / 88 | 7,137 | bandes 0,188 ; doigts 4 / 5 ≤ 0,036 |

- **Test** `test_recouvrement_pouce_auriculaire_avec_l_arche_de_mc5` (Buffi complet) : **1,291 cm** (rouge sur
  `fdaf1cd` : `arche_mc5` n'existe pas ; sans arche 0,00 cm sur les 88 poses).
- **Comparé au creusement minimal du § 26.9** : l'arche la plus proche du contact y était à **1,70 × Buffi** (f5 25°) ;
  tout ce qui est ici est **dans 1 × Buffi** — on reste dedans. **C'est la rotation de la CMC 5 (27,3°) qui fait le
  recouvrement** (sans elle : 0 partout, sauf ½ Buffi combiné) ; **l'abduction de la CMC 5 fait le centimètre de Tony**
  (bases −1,06 cm) **mais elle pousse la bande de MC5 dans celle de MC4, fixe** (0,31 cm à 11,37°, 0,01 cm à 5,7°).
- Le pouce va moins loin de la base de l'auriculaire grâce aux 43° : 2,523 -> 1,921 cm sans arche ; 0,854 -> 0,527 cm
  à Buffi.

### 27.4 Les mesures, avant / après

| | avant (`fdaf1cd`) | après |
|---|---|---|
| **pose 1** (pouce couché, têtes majeur / annulaire) | 2,62 cm, CMC 26,5 / −17, MCP 60,5, IP 80,5 (4 butées) | **2,62 cm, inchangée** (même pose : l'abduction ne sert pas la pose 1) |
| **pose 2** (pulpe / pulpe annulaire) | 1,3897 cm | **0,0038 cm** (pulpes 0,077 cm l'une dans l'autre) |
| recouvrement pouce / auriculaire, 88 poses | 0,00 (min = max) | **1,291 cm (min = max) à Buffi** ; 1,441 à 14,67 / 27,3 / 0 |

**Pénétrations, en cm** (avant -> après ; « § 24 » = éventail k 31, MC1 48 / 39, arche engagée, pivot mobile) :

| paire | avant | après |
|---|---|---|
| **`annulaire_mc / paume`** (§ 24, oppositions et poing) | **0,593** | **0** (la barre de MC4 n'est plus dans la zone centrale ; `paume_annulaire` suit son rayon) |
| `paume / pouce_cmc_manchon` (domaine entier) | 0,066 (B5) ; 0,118 (pivot mobile) ; 0,090 (§ 24) — × 1,0 | **0** |
| `main / pouce_mc` (éminence thénar comprise) | — | **0** (balayage du domaine, oppositions § 24, gestes) |
| **nouvelle** : `paume_annulaire / paume_auriculaire` | — | **0,314** à l'arche de Buffi (abduction CMC 5 11,37°) ; 0 sans abduction de CMC 5 |
| `paume / pouce_cmc_bras` (pivot mobile, § 24 ; le bras est ancré dans la plaque, os virtuel du repère de CMC) | 0,561 | 0,598 (bras prolongé jusqu'au chanfrein) |
| `pouce_cmc_axe / pouce_cmc_manchon` (dette du cardan, § 10.6 / § 20) | 0,175 | 0,175 (inchangée) |
| pose 2 : pulpe du pouce / pulpe de l'annulaire | — | 0,077 (contact) |

**Le poing reste vert** (§ 24, auriculaire enroulé 90 / 100 / 70) : croisement annulaire / auriculaire **0 cm** avant
et après ; paires : `annulaire_mc / paume` 0,593 avant, **aucune** après (7 021 paires contrôlées).
`test_poing_sans_croisement_annulaire_auriculaire` vert.

### 27.5 La planche

`docs/FR3DV2-27-planche-construction-s27/planche_construction_s27.png` (12 rendus, aucune vue refusée, écart de
relecture ≤ 2,6·10⁻⁴ cm) : **avant** (B5 de `fdaf1cd`) / **après** (la tête), pose 1, pose 2 et geste pouce sur
auriculaire (arche de MC5 à Buffi), de face et de trois-quarts, main entière, poignet, avant-bras, barre de 2 cm, cible
entourée. Marge grise : distances avant / après, recouvrement, angles de CMC 5, pénétrations restantes avec leur paire.
Chaque état est rendu **par la B5 de son propre arbre** (le script tourne une fois par worktree) :

    blender -b --factory-startup --python-exit-code 1 --python <arbre>/fr3d/blender/planche_construction_s27.py -- \
      --mesures <mesures_<état>.json> --etat avant|apres --arche "0.0|0.0|0.0" | "14.67|27.3|11.37" \
      --dossier docs/FR3DV2-27-planche-construction-s27/brutes --echantillons 32
    python fr3d/blender/legendes_construction_s27.py docs/FR3DV2-27-planche-construction-s27/brutes \
      mesures_avant.json mesures_apres.json "14.67|27.3|11.37" docs/FR3DV2-27-planche-construction-s27/planche_construction_s27.png

Les deux JSON de mesure sont copiés dans `brutes/` (`mesures_construction_s27_avant.json`, `..._apres.json`).

### 27.6 Ce que Pepper doit trancher

1. **43° n'est pas Cooney** (arc 42°) : l'arc de B5 vaut 60°. Garder 43° comme valeur de geste (pose 2), ou réduire
   l'adduction pour revenir à un arc publié (ce qui change la pince et l'opposition vers l'auriculaire) ?
2. **L'abduction de la CMC 5 pousse la bande de MC5 dans celle de MC4 fixe** (`paume_annulaire / paume_auriculaire`
   0,314 cm à 11,37° ; 0,014 cm à 5,7°). Elle donne le centimètre de Tony (bases −1,06 cm) mais **pas** le recouvrement
   (1,441 cm sans elle, aucune pénétration). Options : MC5 sans abduction ; abduction ≤ ~5,7° ; pli plus large côté
   4 | 5 ; ou ouvrir MC4 (refusé pour l'instant : il dessert la pose 2).
3. **La pince et les oppositions ont bougé** avec l'abduction (pince à 38° d'abduction, face à face 70°) — à valider
   comme nouvelle pince de référence.
4. **MC5 mobile vit dans `arche_flexion`**, pas dans un os de B5 : en faire un vrai os (`auriculaire_mc`, enveloppes,
   rig Blender) est le pas suivant de la construction.
5. **Pose 1 inchangée à 2,62 cm** : le reste est la flexion de CMC (HYP-PARTAGE-FE, § 26.10).
6. **Partage 26,5 / 26,5** : toujours une hypothèse non sourcée.

### 27.7 Commandes, tests

- `python -m fr3d.checks.pose2_pouce_annulaire` ; `python -m fr3d.checks.balayage_abduction_cmc` ;
  `python -m fr3d.checks.mesure_construction_s27 <sortie.json> --processus 6` (≈ 150 s par arbre).
- Rouges prouvés sur `fdaf1cd` (worktree détaché, nouveaux scripts et tests copiés) :
  `python -m pytest tests/test_construction_s27.py` -> **5 failed** (pose 2 à 1,3897 cm ; manchon / plaque touchés ;
  `DOMAINE_MC5_DEG`, `arche_mc5` absents ; une seule zone de paume).

### 27.8 La suite complète, et ce que le découpage a fait tomber

- **Ligne de base** (`fdaf1cd`, worktree détaché, `python -m pytest tests -q -rfEx`) : **1 failed, 752 passed,
  1 skipped, 7 xfailed** (1 419 s) — l'échec est l'ancien `test_toute_scene_qui_monte_b5_est_couverte`
  (`planche_oppositions_arche`, depuis 58e84cd).
- **Après l'étape 1** (sous-ensemble lourd : `test_main`, `test_etape8*`, `test_enveloppes*`, `test_empreinte_enveloppes`,
  `test_pivot_*`, `test_eventail`) : **304 passed, 10 xfailed, 0 failed** — `enveloppes.json` n'a PAS eu à être régénéré
  pour l'abduction (l'empreinte ne porte pas les butées de CMC).
- **Après l'étape 2, premier passage** (`58e61aa`) : **6 failed, 748 passed, 1 skipped, 11 xfailed** (1 136 s). Les
  cinq nouveaux échecs, et leur traitement :
  1. `test_enveloppes_json_porte_l_empreinte_du_build` : la composante `ossature_main` a changé (3 pièces ajoutées :
     `paume_annulaire`, `paume_auriculaire`, `paume_thenar` ; géométrie changée : `paume`, `pouce_cmc_bras`) -> **le
     contrôle échoue : `enveloppes.json` est régénéré, dans le même commit que la cause** (`enveloppes_lancer.py`,
     15 processus) ;
  2-3. `test_chaque_cas_mord_pour_la_bonne_raison`, `test_la_plaque_de_paume_coupee_change_l_empreinte` : le plan de
     coupe du test (milieu des rayons 2 | 3, v = −1,75) passait derrière le bout du chanfrein (v = −1,675) : deux
     sommets confondus une fois ramenés sur le plan (« maillage dégénéré »). Le plan passe maintenant au milieu du bout
     du chanfrein et du bord de la chape de la MCP du majeur (v ≈ −1,55) — toujours entre les rayons 2 et 3, ne
     traverse que la plaque ;
  4. `test_rouge_seuil_du_manchon_mord` : la preuve que le seuil manchon / plaque (0,08 cm, **inchangé**) mord
     reposait sur la traversée de 0,024 cm, qui n'existe plus ; elle est faite sur la plaque d'avant le découpage
     (chanfrein 10⁻³ cm) — même ligne, « 0.024 cm > 0.01 cm » ;
  5. `test_seul_le_bord_proximal_retient_la_base` : `contour_paume` = enveloppe des pièces `paume*` ; le chanfrein ôte
     le coin radial-proximal où se trouve la base du pouce, qui sort du contour avec le pivot engagé (annulaire × 0,9 :
     +0,5165 cm). **Passé en échec attendu avec cette raison** — à trancher (contour = plaque chanfreinée, ou forme de
     paume sans le chanfrein).
  - `test_manchon_de_cmc_controle` (échec attendu depuis le § 20.1) : il reste **une** traversée, **0,017 cm** dans la
    configuration de **sensibilité +5 mm** du pivot (opposition annulaire × 1,1) ; pivot fixe, 1 cm, engagé, −5 mm : 0.
    Le chanfrein qui couvrirait aussi +5 mm (minimum 1,62 × 2,07 cm) n'est pas retenu : il couperait la zone centrale
    jusqu'à la chape du majeur. La raison du marqueur est mise à jour.

## 28. CMC 5 limitée au contact, MC5 os de B5, source de 43° réécrite, pose 1 en lecture seule, planche corrigée

**Cadre** (Pepper) : sur `02b26ef` (pouce croise l'auriculaire, pose 2 0,0038 cm, P1 55,3° contre 54,5° photo).
Inchangés : abduction CMC 1 43° et adduction 17° (arc 60°), partage 26,5 / 26,5, MC4 fixe (rotation 8,44° comprise),
k = 31°, MC1 48 / 39, pivot mobile, seuils (0,21 / 0,03 / 0,10 / 0,08 cm, H2, 0,87), aucun tissu mou.

**Anomalie, en tête** : **la limite sans pénétration de l'abduction de la CMC 5 vaut 4,128°, pas ~5,7°.** À 5,7° les
bandes de paume 4 | 5 se pénètrent déjà de **0,0141 cm** (le § 27.3 donnait 0,014 cm à 5,69° : « ~5,7° » était la
ligne du tableau, pas une limite). Valeur retenue : **4,12°**.

### 28.1 La source de l'abduction 43° (CMC 1), réécrite

Écrite telle que décidée, à l'endroit où la butée est définie (`b5_main.Parametres.butees_cmc`, commentaire, et
`Parametres.SOURCE_ABDUCTION_CMC`) et ici :

> **« mesure photo Tony, arc publié 42° (Cooney 1981) dépassé »**

Ce n'est pas une valeur de Cooney (§ 27, anomalie). L'adduction n'est **pas** réduite (la pose 1 en a besoin : elle est
à sa butée d'adduction −17°, § 28.5). Les quatre tests de Cooney restent en **échec attendu**, avec cette raison écrite
dans le marqueur : `test_arc_d_abduction_adduction_de_cooney`, `test_partage_des_arcs_autour_du_neutre`,
`test_partage_abduction_25_17_regle_stricte_sans_loi`, `test_b5_inchange` (`tests/test_main.py`).

### 28.2 MC5 devient un os de B5

- **Os `auriculaire_mc`** (parent `main`), de son centre de CMC (base du métacarpien de Buchholz, `centre_cmc_rayon`)
  à la MCP ; **la p1 de l'auriculaire en dépend** (`os_du_module`). Pièces portées : la barre `auriculaire_mc` (rayon
  `rayon_mc` 0,28 cm, inchangée), les femelles de la MCP (`auriculaire_mcp_axe`, `_joue_c`, `_joue_r`, `_pont`) et la
  bande `paume_auriculaire`. Pose : `{"cmc5": {"flexion", "rotation", "abduction"}}` (`rigide_cmc_rayon` : rotation
  axiale autour de −u, puis flexion autour de +v, puis abduction autour de +w, par le centre de CMC) — **la même
  transformation** que l'arche de `arche_flexion` (test `test_l_os_porte_la_meme_transformation_que_l_arche`, 10⁻¹²).
- **Butées** (`Parametres.butees_cmc5`) : flexion **14,67°**, rotation **27,30°** (Buffi 2013, tableau 1), abduction
  **4,12°** (§ 28.3). `arche_flexion.DOMAINE_MC5_DEG` lit ces butées ; `arche_mc5(14,67, 27,30, 11,37)` est refusé.
- **Contrôle** : `cm.exclusions` ajoute (`auriculaire_mc`, `auriculaire_p1`) — l'axe de la MCP. La paire
  `main` / `auriculaire_mc` n'est **pas** exclue (aucune pièce d'articulation commune : la CMC 5 n'est pas
  matérialisée) : c'est elle qui voit `paume_annulaire / paume_auriculaire`. `main` / `auriculaire_p1` reste exclue comme
  avant. `cm.poing` exclut, pour la p1, l'os porteur de sa MCP (`os_porteur_mcp`) en plus de `main`. Les enveloppes
  d'installation (`arche_flexion`, `eventail`, `mesure_arche`) tournent le rayon ENTIER (`B5.os_du_rayon`).
- **MC4 reste fixe** : pas d'os `annulaire_mc`, `annulaire_p1` portée par `main`. Partage 26,5 / 26,5 inchangé.
- **Ce que ça change pour les autres rayons** : rien au repos (aucune pièce ne bouge, seul l'os porteur de 6 pièces
  change) ; **aucune pénétration** au repos ni au réglage retenu. Le geste pouce / auriculaire à abduction 0 redonne
  exactement le § 27.3 (recouvrement **1,441 cm**, bases 7,438 cm) : l'os et l'arche « en mémoire » coïncident.
- **Coques / enveloppes** : `ossature_main` change (os porteur de 6 pièces : `auriculaire_mc`, `auriculaire_mcp_axe`,
  `_joue_c`, `_joue_r`, `_pont`, `paume_auriculaire` : `main` -> `auriculaire_mc`) -> **le contrôle de l'empreinte
  échoue** -> **`enveloppes.json` est régénéré dans le même commit** (`enveloppes_lancer.py`, 14 processus, worktree
  figé au code du commit) — § 28.4.

### 28.3 L'abduction de la CMC 5 limitée au contact

`python -m fr3d.checks.limite_abduction_cmc5 <sortie.json>` : B5 posée (main au repos), CMC 5 flexion 14,67° et
rotation 27,30° (butées), l'abduction seule varie ; **toutes les paires d'os** contrôlées (`cm.interpenetrations`,
exclusions de B5, seuils intacts) ; dichotomie au 0,001°. Artefact : `docs/FR3DV2-27-planche-s28/brutes/limite_abduction_cmc5.json`.

| abduction CMC 5 | paire qui touche | pénétration (cm) |
|---|---|---|
| 0 ; **4,12 (retenu)** ; 4,1277 | aucune | 0 |
| **4,1284 (premier contact)** | **`paume_annulaire / paume_auriculaire`** | 0,0000 |
| 5,7 | idem (seule paire) | 0,0141 |
| 6 / 7 / 8 / 9 / 10 | idem (seule paire) | 0,0225 / 0,0571 / 0,1064 / 0,1677 / 0,2292 |
| 11,37 (Buffi, **écartée**) | idem (seule paire) | 0,3138 |

- **Première paire** : la bande de paume de MC5 contre celle de MC4 (fixe) ; c'est la **seule** paire jusqu'à 11,37°.
- **Réglage retenu : 14,67 / 27,30 / 4,12°.** Geste pouce / auriculaire (§ 22.4, 88 poses) : recouvrement **1,331 cm**
  (88 / 88, min = max), **aucune pénétration**, bases pouce -> auriculaire **7,117 cm** (7,589 sans arche) ; pouce à
  0,546 cm de la base de l'auriculaire (CMC 26,5 / 43, MCP 60,5, IP 69,6). Pour mémoire : 1,441 cm à abduction 0 ;
  1,291 cm à 11,37 (écartée).
- Tests : `TestMC5OsDeB5::test_limite_abduction_cmc5_au_contact`, `test_mc4_fixe_mc5_mobile_aux_amplitudes_de_buffi`,
  `test_recouvrement_pouce_auriculaire_avec_l_arche_de_mc5` (réglage retenu).

### 28.4 La suite complète

- **Premier passage** (MC5 os, avant `enveloppes.json` régénéré ; `python -m pytest tests -q -rfEx`) : **7 failed, 749
  passed, 1 skipped, 12 xfailed** (769 tests, 2 374 s). Les sept, et leur traitement :
  1. `test_enveloppes_json_porte_l_empreinte_du_build` : `ossature_main` (6 pièces changent d'os) -> **`enveloppes.json`
     régénéré** (même commit) ;
  2. `TestMC5OsDeB5::test_limite_abduction_cmc5_au_contact` : 0,1593 cm à 4,12° dans la suite, {} seul — un test
     précédent laisse `B5.transformations` remplacée (arche installée) ; la limite se mesure désormais sur la fonction
     d'origine (`B5.transformations_b5`), indépendante de l'ordre des tests ;
  3. `test_exclusions_ecrites` : 15 -> **16** exclusions (+ `auriculaire_mc` / `auriculaire_p1`) — le test compte la
     nouvelle paire et la nomme ;
  4. `TestArtefact::test_exclusions_dans_le_json` : `mesures_b5.json` (artefact de la scène des mains) porte encore 15
     exclusions — **NON régénéré** (rejouer `scene_mains`) ;
  5-6. `TestDegagement::test_table_a_jour`, `test_table_conforme` : `degagements.json` et ses sources
     (`mesures_a1_a4.json`, `mesures_b2_b4.json`) enregistrent l'os porteur des témoins au moment de la scène :
     `auriculaire_mcp_joue_c` y est sur `main`, le code dit `auriculaire_mc` (3 lignes : A1 lombaire extension+rotation
     gauche contre `D13_thigh.L` ; B4 poignet L / R flexion contre `hanche_coque_haut`) — **NON régénérés** (rejouer
     `scene_colonne_cou`, `scene_epaule_poignet`, `scene_mains`, puis `python -m fr3d.checks.degagement --ecrire`) ;
  7. `test_toute_scene_qui_monte_b5_est_couverte` (`planche_oppositions_arche`) : **préexistant** (ligne de base
     `fdaf1cd`, § 27.8), non lié.
- **Deuxième passage** (corrections 2 et 3, `enveloppes.json` pas encore copié) : **5 failed, 751 passed, 1 skipped,
  12 xfailed** (769 tests, 1 930 s) — l'empreinte (1), les trois artefacts de scène (4, 5, 6), le préexistant (7).
  Puis `enveloppes.json` régénéré (`enveloppes_lancer.py`, 14 processus, **5 368 s**) et la vue
  (`python -m fr3d.checks.enveloppes --vue`, une ligne de `epaisseurs_vue.md` change) :
  `tests/test_empreinte_enveloppes.py tests/test_enveloppes.py tests/test_construction_s27.py` -> **118 passed**.
  **État final : 4 échecs, tous nommés** — 3 artefacts de scène non rejoués (4, 5, 6) et le préexistant (7). Pas de
  vert global.
- **Échecs attendus (12 xfailed), nommés** : les quatre de Cooney (abduction 43°, « mesure photo Tony, arc publié 42°
  (Cooney 1981) dépassé ») — `test_arc_d_abduction_adduction_de_cooney`, `test_partage_des_arcs_autour_du_neutre`,
  `test_partage_abduction_25_17_regle_stricte_sans_loi`, `test_b5_inchange` ; **les 482 / 491 sont toujours là** —
  `test_opposition_pouce_annulaire_aux_trois_longueurs`, `test_opposition_pouce_auriculaire_aux_trois_longueurs` ;
  et `test_recouvrement_auriculaire_positif` (éventail), `test_borne_atteinte_dans_les_butees` (pronation),
  `test_base_du_pouce_dans_le_contour`, `test_manchon_de_cmc_controle`, `test_seul_le_bord_proximal_retient_la_base`
  (pivot mobile), `test_rapport_pouce_index_tony` (pouce enroulé) — marqueurs inchangés (sauf la raison des quatre de
  Cooney).
- **Poing** (modèle du § 24 : éventail k = 31°, MC1 48 / 39, auriculaire enroulé 90 / 100 / 70) : **0 paire en
  pénétration sur 7 021 contrôlées, croisement annulaire / auriculaire 0 cm** (`mesure_construction_s27.t_poing`) —
  vert ; `test_poing_sans_croisement_annulaire_auriculaire` vert. **Éventail : k = 31°** (`eventail.K_RETENU_DEG`),
  `tests/test_eventail.py` vert (hors son échec attendu).

### 28.4 bis Ce que Pepper doit trancher

1. **Abduction CMC 5 à 4,12°, pas 5,7°** (la mesure contredit l'estimation) — valider 4,12°.
2. **Artefacts de scène** (`mesures_b5.json`, `mesures_a1_a4.json`, `mesures_b2_b4.json`, puis `degagements.json`) :
   les rejouer (`scene_mains`, `scene_colonne_cou`, `scene_epaule_poignet` : 1 010 s et 1 135 s publiées pour les deux
   dernières, `scene_mains` non chiffrée ici, puis `python -m fr3d.checks.degagement --ecrire`) dans une session dédiée — ils n'enregistrent qu'un nom
   d'os changé (aucune géométrie), mais ce sont eux que le build relit.
3. **Pose 1** : la première butée est la flexion de CMC, adossée au partage 26,5 / 26,5 NON SOURCÉ — décider s'il
   faut chercher une source du partage, ou ouvrir la flexion (et de combien) dans un ticket à part.
4. Le contour de paume et le chanfrein (§ 27.8, `test_seul_le_bord_proximal_retient_la_base`) restent à trancher.

### 28.5 La pose 1, en lecture seule (aucune correction)

`python -m fr3d.checks.pose1_lecture_s28 <sortie.json> --processus 3` (butées relâchées et partages **en mémoire**,
dans le domaine de recherche seulement ; B5 inchangée). Artefacts : `docs/FR3DV2-27-planche-s28/brutes/pose1_lecture_s28.json`,
`pose1_partage_s28.json`. Cible (§ 26.1, relecture de la photo par Tony) : pulpe au niveau des têtes du majeur et de
l'annulaire, (u, v, w) = (7,755 ; 0 ; 0,600) cm, P1 parallèle au plan palmaire (0°).

- **Base** : **2,62 cm**, CMC 26,5 / −17,0°, MCP 60,5°, IP 80,5° — **les quatre butées atteintes**, **aucune
  pénétration**. Pulpe en (7,498 ; −0,114 ; **3,205**) : l'écart est presque tout **en w** (2,6 cm au-dessus de la face
  palmaire) — le pouce croise la paume mais reste **levé** ; **P1 à +19,5°** du plan palmaire (cible 0°).
- **Ce qui bloque en premier : une BUTÉE, la flexion de la CMC (26,5°)**, pas un volume. Chaque butée relâchée seule de
  +5° : flexion CMC −0,246 cm ; MCP −0,067 ; IP −0,049 ; adduction −0,032. Flexion relâchée seule : 2,374 (+5), 2,196
  (+10), 2,055 (+20), 2,053 (+40 : la recherche s'arrête à 47,7°) — **il manque ~21° de flexion de CMC** pour épuiser
  ce gain ; puis bloquent l'adduction (−17°) et l'IP (80,5°). Aucune pénétration à aucune de ces poses.
- **Sans aucune butée** (en mémoire) : contact (0,0 cm) à CMC **58,6° / −48,9°**, MCP 40,5°, IP 109°, P1 −4,8° — soit
  **+32° de flexion, +32° d'adduction, +28,5° d'IP** au-delà des butées — et **alors un volume** :
  `index_mcp_bec_flexion / pouce_p1` **0,164 cm**, `index_mcp_joue_r / pouce_p1` 0,135, `index_mcp_joue_c / pouce_p1`
  0,124, `majeur_p1 / pouce_ip_joue_c` 0,122 cm : la **charnière MCP de l'index** contre la P1 du pouce.
- **Le partage 26,5 / 26,5 y joue — oui, au premier ordre.** Même mesure, arc FE de 53° partagé autrement, en mémoire
  (recherche bornée au domaine) :

| flexion / extension CMC | distance (cm) | écart vs 26,5 / 26,5 | P1 | butées atteintes |
|---|---|---|---|---|
| 16,5 / 36,5 | 2,843 | +0,22 | 11,6° | les 4 (abduction +43) |
| 21,5 / 31,5 | 2,833 | +0,21 | 9,8° | abduction +43, MCP, IP |
| **26,5 / 26,5** | **2,620** | 0 | 19,5° | les 4 |
| 30 / 23 | 2,441 | **−0,18** | 17,3° | les 4 |
| 35 / 18 | 2,240 | −0,38 | 14,0° | les 4 |
| 40 / 13 | 2,121 | −0,50 | 11,2° | flexion, adduction, IP |
| 45 / 8 | 2,062 | −0,56 | 9,0° | flexion, adduction, IP |
| 53 / 0 | 1,633 | −0,99 | 1,2° | les 4 |

  Même tout l'arc en flexion (53 / 0), **il manque encore 1,63 cm** : le partage seul ne fait pas la pose 1. (Écart
  non monotone 45 -> 53 : la recherche par motifs a des minimums locaux, § 25 ; chiffres trouvés, pas une borne
  prouvée. Anomalie corrigée en route : `Main.meilleure` évalue ses départs fixes à flexion 26,5° sans les ramener dans
  le domaine — avec la flexion bornée à 16,5 / 21,5° elle rendait 2,62 cm hors domaine ; `meilleure_bornee` les y ramène.)
- **Comparé aux photos de Tony au pouce couché** (cible telle que Tony l'a relue, § 26.1 ; les photos elles-mêmes
  n'ont pas été rouvertes dans cette session) : sur la photo la pulpe est posée au niveau des têtes du majeur et de
  l'annulaire et P1 est parallèle au plan palmaire ; dans B5 la pulpe arrive au-dessus de la bonne zone en (u, v)
  (écart 0,26 cm en u, 0,11 en v) mais **2,6 cm trop haut en w**, P1 relevé de 19,5°.
- **Ce qui manque (non corrigé)** : de la **flexion de CMC** (≈ +21° pour le gain qu'elle donne seule, +32° pour le
  contact), puis de l'**adduction** (+32°) et de l'**IP** (+28,5°) ; ensuite la **place sous la MCP de l'index**
  (0,16 cm). Le partage 26,5 / 26,5 (non sourcé) en est la première pièce : ~0,04-0,05 cm par degré pris à l'extension
  jusqu'à ~40°.

### 28.6 La planche corrigée

`docs/FR3DV2-27-planche-s28/planche_s28.png` (4 531 × 3 764) : **avant** = l'après du § 27.5 (`02b26ef`, rendus
repris ; geste auriculaire à la variante **11,37° étiquetée ÉCARTÉE**, 0,314 cm de pénétration) ; **après** = le
réglage retenu (14,67 / 27,30 / 4,12°, MC5 os de B5). Pose 1, pose 2 et geste pouce sur auriculaire, de face et de
trois-quarts, main entière, poignet B4 et avant-bras, barre de 2 cm, cible entourée. Étiquettes **dans la marge grise
seulement** : recouvrement 1,29 (écartée) -> **1,33 cm**, pose 2 **0,0038 cm**, **P1 55,3° modèle contre 54,5° photo**,
pose 1 2,62 cm, pénétrations restantes avec leur paire (geste auriculaire : aucune ; pose 2 : pulpe contre pulpe,
`annulaire_ipd_joue_r / pouce_p2` 0,077 cm…). Relecture avant rendu ≤ 1,6·10⁻⁴ cm, aucune vue refusée.

    python -m fr3d.checks.mesure_construction_s27 docs/FR3DV2-27-planche-s28/brutes/mesures_s28_apres.json \
      --processus 3 --planche "14.67|27.3|4.12,0.0|0.0|0.0"
    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/planche_construction_s28.py -- \
      --mesures docs/FR3DV2-27-planche-s28/brutes/mesures_s28_apres.json --etat apres --arche "14.67|27.3|4.12" \
      --dossier docs/FR3DV2-27-planche-s28/brutes --echantillons 32
    python fr3d/blender/legendes_construction_s28.py docs/FR3DV2-27-planche-construction-s27/brutes \
      docs/FR3DV2-27-planche-s28/brutes docs/FR3DV2-27-planche-s28/planche_s28.png

### 28.7 Les artefacts de scène périmés, rejoués (session `599be3`)

Ce qui était périmé, par artefact, et pourquoi (aucune géométrie, aucune butée, aucune longueur, aucun seuil modifié) :

| artefact | périmé par | rejoué par | ce qui change |
|---|---|---|---|
| `mesures_b5.json` | `b6c5aeb` (abduction CMC 43°), `c4d68b8` (paume en trois zones), `c46c06b` (MC5 os de B5) : scène non rejouée depuis `a8803ad` | `scene_mains.py` (sortie 1 = contact documenté du majeur, inchangé) | 135 feuilles (`c3d76d1`) — exclusions 15 -> 16 ; paramètres ; pince du solveur (abduction CMC 20 -> 38°, flexion CMC 11,236 -> −7,159°, face à face 87,20 -> 70,25°) ; pièces de paume dans la comparaison, cadres ; nom de la paume dans une paire du poignet ; cible « main » de la flexion MCP de l'annulaire 1,1945 -> 1,0167 cm (la joue de la MCP 5, sur `auriculaire_mc`, n'est plus exclue). Aucun angle de butée, aucun dégagement |
| `mesures_a1_a4.json` | `c46c06b` (os du témoin `auriculaire_mcp_joue_c`) **et `c4d68b8`** (paume en trois zones : la scène n'avait pas été rejouée depuis `f3d4349`) | `scene_colonne_cou.py` (sortie 0, `erreurs: []`) | `bc235ef` : 16 distances (10 hausses, 6 baisses), aucune au contact — inclinaison bras / jambes **0,9153 -> 0,667 cm** (paire `paume_thenar / D13_thigh`), extension 4,9453 -> 5,1487, rotation 4,8517 -> 4,8886, extension + rotation gauche 3,3554 -> 3,4357 (os du témoin -> `auriculaire_mc`) |
| `mesures_b2_b4.json` | idem | `scene_epaule_poignet.py` (sortie 0, `erreurs: []`) | `677b15c` : section `degagement` seule (épaule, poignet, repos, B3 dans la scène inchangés) ; 44 distances (32 hausses, 12 baisses), plus petite 5,0276 cm ; B4 flexion + inclinaison cubitale / avant-bras 10,844 -> 10,3285 ; os des témoins B4 L / R flexion -> `auriculaire_mc` |
| `degagements.json` (+ vue) | ses sources ci-dessus, et le registre (`c46c06b`) | `python -m fr3d.checks.degagement --ecrire` | `c382197` : 338 entrées, conditionnelles 140 -> 142 ; seules erreurs du contrôle = les deux contacts documentés du majeur |

- **Correction du § 28.4 bis, point 2** : ces artefacts n'enregistraient pas « qu'un nom d'os changé (aucune géométrie) ».
  `mesures_a1_a4.json` et `mesures_b2_b4.json` ignoraient aussi la paume en trois zones du § 27.2 (`c4d68b8`), et
  `mesures_b5.json` l'abduction de CMC 43° (§ 27.1) et cette même paume. Les distances qui bougent viennent de la
  géométrie déjà publiée par ces commits ; aucune n'a été modifiée ici.
- **Ligne de base de `mesures_b5.json`** : `a8803ad` -> **`c3d76d1`** (`45492a3`), `a8803ad` devient historique ;
  `test_rouge_b5_contre_a8803ad` borne les 135 feuilles (aucun angle de butée, aucun dégagement, aucune `distance_cm`).
  Les deux autres artefacts restent comparés à `5c91e7a` : leurs écarts sont déclarés par leur table `avant_apres`.
- **4ᵉ échec, `test_toute_scene_qui_monte_b5_est_couverte`** (préexistant) : `planche_oppositions_arche` ne peut pas
  entrer dans `SCENES` (elle pose le pouce EN OPPOSITION, `test_chaque_scene_monte_le_pouce_au_repos` y exigerait le
  repos). Exclusion nommée `HORS_REPOS`, raison écrite, tenue par `test_exclusions_hors_repos_tenues` (module qui monte
  vraiment B5, absent de `SCENES`, rendu seul : pas de `--mesures`, écritures sous `--dossier` seulement) — `3c400ef`.
  Le test de la pose de repos reste vert.
- **Rien d'autre n'a bougé** (`python -m fr3d.checks.mesure_construction_s27 <sortie> --processus 3 --planche
  "14.67|27.3|4.12,0.0|0.0|0.0"`, comparé feuille à feuille à `docs/FR3DV2-27-planche-s28/brutes/mesures_s28_apres.json` :
  59 feuilles, seules `commit` et `duree_s` diffèrent) : recouvrement pouce / auriculaire **1,331 cm, 88 / 88**, aucune
  pénétration ; pose 2 0,0038 cm ; pose 1 2,62 cm. Pince du solveur (`cm.resoudre_pince`) : abduction CMC 38°, flexion
  CMC −7,159°, face à face 70,25°, exacte — celle que l'artefact porte désormais.
- **Suite complète** (`python -m pytest tests -v`, état final `c382197` + doc) : **0 failed, 758 passed, 1 skipped,
  12 xfailed** (771 tests = 769 + `test_exclusions_hors_repos_tenues` + `test_rouge_b5_contre_a8803ad`), **1 161,95 s**.
  Avant : 4 failed (`test_exclusions_dans_le_json`, `test_table_a_jour`, `test_table_conforme`,
  `test_toute_scene_qui_monte_b5_est_couverte`), tous verts. Les 12 échecs attendus sont ceux du § 28.4, inchangés
  (oppositions pouce / annulaire et pouce / auriculaire comprises). Poing : `test_poing_sans_croisement_annulaire_auriculaire`
  vert, section `poing` de `mesures_b5.json` inchangée ; éventail `K_RETENU_DEG` = 31°, `tests/test_eventail.py` vert hors
  son échec attendu.

## 29. La position de la CMC 1, le jalon « pouce collé », puis la flexion-adduction qui couche le pouce

**Cadre** (Pepper) : sur `8813e86` (§ 28.7 : 758 réussis, 0 échec, 12 échecs attendus). Inchangés : abduction CMC 1 43°
(arc 60°), k = 31°, MC1 48 / 39, pivot mobile, seuils (0,21 / 0,03 / 0,10 / 0,08 cm, H2, 0,87), inclinaison de colonne
0,667 cm (provisoire, FR3DV2-16). Acquis gardés : MC5 os de B5, abduction CMC 5 4,12°, recouvrement 1,331 cm, pose 2
0,0038 cm, poing vert, pince de référence 70,25° face à face.

**Anomalie, en tête** : **dans B5, l'adduction maximale de la CMC 1 (−17°) ne colle pas le pouce à l'index** : la pulpe
reste à **4,39 cm** du pli de la MCP de l'index (2,75 cm trop radiale, 3,35 cm au-dessus de la paume) ; il faut
**flexion 67° / adduction −48°** (contre 26,5 / −17) pour l'y amener, MCP et IP tendues. Tony fait ce geste sans effort.
Le même manque (flexion et adduction de la CMC) que la pose 1 (§ 28.5) : le jalon « pouce collé » le montre sans
MCP ni IP.

### 29.1 La position de la CMC 1 dans B5, la photo, la littérature

`python -m fr3d.checks.cmc1_position_s29 docs/FR3DV2-27-planche-s29/brutes/cmc1_position_s29.json` (lecture seule).

- **B5** : centre de la CMC du pouce `Parametres.cmc` = (u, v, w) = **(2,6 ; −3,7 ; 1,0) cm** depuis W ; W est le pli du
  poignet (hypothèse de FR3DV2-4 étape 7), u l'axe de l'avant-bras (au repos, celui de la main). **2,60 cm du pli du
  poignet le long de l'axe de l'avant-bras**, soit 0,143 longueur de main. (Pour mémoire : les bases de MC2-MC5 sont à
  u = 1,31 cm.)
- **Littérature (ouverte, page citée)** : Cao Y, Yang X, Lim Z, Jung H, Park D, You H, *A Linkage Representation of the
  Human Hand Skeletal System Using CT Hand Scan Images*, Appl. Sci. 2021 ; 11(13) : 5857, doi:10.3390/app11135857.
  p. 4, § 2.3 : « The wrist joint center was estimated as the intersection of the distal wrist crease and the centerline
  of the third metacarpal » ; p. 7, § 3 : « The y-coordinates were modeled as a linear function of hand length: y = C ×
  HL » ; **tableau 3 (p. 7), CMC du pouce : C = 0,110 ± 0,003 (R² 0,990 ; IC 95 % [0,104 ; 0,116])**, 15 mains
  d'hommes au scanner ; tableau 5 (p. 7), sujet de validation (HL 189 mm) : y mesuré 21,0 mm. Même repère que B5
  (origine au pli distal du poignet, y vers la MCP du majeur) ; contrôle du repère : MCP du majeur 0,458 HL chez Cao,
  0,445 dans B5. Pour la main de Tony (18,1831 cm) : **2,00 cm** (IC 1,89-2,11).
  Cité aussi (qualitatif, sans chiffre) : handsurgeryresource.net, *Surface anatomy* — le pli distal du poignet est
  « typically located over the proximal carpal row, waist of the scaphoid » ; Buchholz, Armstrong, Goldstein 1992
  (Ergonomics 35(3) : 261-273) publie un modèle de la position axiale de la CMC du pouce depuis le pli distal du
  poignet (résumé PubMed 1572336), **texte non ouvert** : coefficients non lus.
- **Photo** (pouce collé, paume face à l'objectif ; repères dans `cmc1_position_s29.PHOTO`) : la CMC n'est **pas
  visible** sur une vue palmaire ; la photo ne la place pas. Elle donne la longueur de main (pli du poignet -> bout du
  majeur, 1 172 px) et celle de l'index (bout -> pli digital, 410 px) qui servent d'échelle au jalon (§ 29.2).
- **Écart : la base de B5 est 0,60 cm trop haute** (distale) : 2,60 contre 2,00 cm (0,143 contre 0,110 HL ; hors de
  l'IC de Cao de 0,49 cm).

### 29.2 Le jalon « pouce collé »

Adduction maximale de la CMC, MCP et IP en extension : la pulpe atteint-elle le pli de la MCP de l'index ?

- **Tony** (photo) : pulpe (centre du coussinet, 35 % de bout -> pli IP) à **0,585 HL** du pli du poignet, pli de la
  base de l'index à **0,6015 HL** : la pulpe est **0,0167 HL = 0,048 longueur d'index en dessous du pli** (0,30 cm à
  18,18 cm), à la précision de lecture (±10 px = ±0,009 HL) : **oui, au pli**. Bout du pouce à 0,6485 HL.
- **B5** (cm, même échelle : pli à u = 10,94 cm, bord radial de P1 de l'index) : CMC à −17° (sa butée), flexion libre
  dans ses butées, MCP = IP = 0 : la meilleure est **flexion 26,5° (butée) / −17° : pulpe à 4,39 cm du pli**, en (10,30 ;
  −5,66 ; 3,35) — à 0,64 cm sous le pli en u, mais **2,75 cm trop radiale et 3,35 cm au-dessus de la paume**. Flexion
  0 : 6,36 cm. **Sans butée** : 0,32 cm à **flexion 67,4° / adduction −48,4°**, P1 −8°.
- **Écart Tony / B5 : 0,30 cm contre 4,39 cm.** Ce n'est pas la position de la base (u) ni la longueur qui manquent
  ici : en u B5 arrive presque au pli ; c'est la **direction** — la CMC de B5 ne rabat pas MC1 le long de l'index.

### 29.3 Les deux chiffres, côte à côte

| | B5 | référence | écart |
|---|---|---|---|
| **position de la base** (u depuis le pli du poignet) | 2,60 cm (0,143 HL) | 2,00 cm (Cao 2021, 0,110 HL) | **+0,60 cm** |
| **longueur des segments** (CMC -> bout du pouce) | 11,00 cm (Buchholz 0,251 + 0,196 + 0,158 HL) | 9,98 cm (Cao 2021 tableau 2, p. 6 : 0,233 + 0,179 + 0,137 HL) | **+1,02 cm (+10,2 %)** |
| rapport P1+P2 pouce / P2+P3 index | 1,475 | 1,235 (Tony, § 24, photo) | **+19,4 %** |

Les deux vont dans le même sens (le pouce de B5 va trop loin distalement : base +0,60, longueur +1,02 cm) ; ni l'un ni
l'autre n'explique le jalon (§ 29.2 : il manque de la flexion-adduction, pas du u).

### 29.4 L'abaissement de la CMC 1 (base trop haute de 0,60 cm > 0,3) : calculé, NON appliqué

Calcul sur un worktree jetable (`8813e86`, seule la ligne `cmc: tuple = (2.6, …)` -> `(2.0, −3.7, 1.0)`, jamais
commitée) : `python fr3d/checks/pose1_s29_quatre.py <sortie.json> <racine>` (pose 1, pose 2, recouvrement au réglage
MC5 retenu, poing ; les fonctions de `mesure_construction_s27`). Artefacts : `brutes/quatre_base_8813e86.json`,
`brutes/quatre_cmc_abaissee_2_0.json`.

| | avant (u = 2,60) | après, en mémoire (u = 2,00) |
|---|---|---|
| **pose 1** | 2,620 cm, P1 +19,47° | **2,731 cm** (pire), P1 +19,47° |
| **pose 2** | 0,0038 cm, P1 55,28° (photo 54,5°), CMC 26,5 / 43, MCP 2,0, IP 52,2 ; pénétration max 0,0766 cm (`annulaire_ipd_joue_r / pouce_p2`), 6 paires | 0,0020 cm mais **P1 37,75°**, CMC 17,7 / 43, MCP 30, IP 23,1 ; **pénétration max 0,2158 cm** (`annulaire_ipd_bec_extension / pouce_bout`), 13 paires |
| **recouvrement pouce / auriculaire** | 1,331 cm (88 / 88), aucune pénétration | 1,401 cm (88 / 88), aucune pénétration |
| **poing** | 0 paire / 7 021, croisement 0 cm | 0 paire / 7 021, croisement 0 cm |

**Non appliqué** : la pose 2 ne tient pas « sans rien de visible » — le contact reste, mais P1 passe de 55,3° (l'angle
de la photo) à 37,8° et la plus grande pénétration triple (0,077 -> 0,216 cm). La pose 1 s'éloigne de 0,11 cm. Le
recouvrement (+0,07) et le poing tiendraient.

### 29.5 La flexion-adduction de la CMC 1 qui couche le pouce : la plus petite combinaison, cherchée — pas trouvée

**Test rouge d'abord** : `tests/test_pose1_s29.py::test_pose1_pulpe_aux_tetes_p1_parallele` (distance < 0,3 cm et
|P1| ≤ 5° ; « ±5° » est un choix de cette session, à trancher). Sur `8813e86` : **échoue, 2,620 cm, P1 +19,47°**
(`python -m pytest tests/test_pose1_s29.py` : `AssertionError … pulpe à 2.620 cm …, P1 à +19.47°`). Laissé en
**échec attendu** (marqueur `echec_attendu`, raison écrite) ; `test_pose1_etat_mesure` fige l'état 2,620 / 19,47.

**Recherche en mémoire** (`python fr3d/checks/pose1_s29_grille.py <sortie> <racine> arc [etendue]`, butées dans le
domaine de recherche seulement ; MCP 60,5 et IP 80,5 inchangées). Artefacts : `brutes/pose1_grille_flexion_adduction.json`
(8 × 7), `brutes/pose1_grille_etendue.json` (6 × 6). Distance (cm) / P1 (°), lignes = butée de flexion F, colonnes =
butée d'adduction A :

| F / A | 17 | 25 | 35 | 45 | 50 | 60 |
|---|---|---|---|---|---|---|
| 26,5 | 2,620 / 19,5 | 2,568 | 2,504 | 2,441 | 2,411 | — |
| 40 | 2,121 / 11,2 | 1,921 | 1,681 | 1,461 | 1,362 | — |
| 50 | 1,800 / 3,4 | 1,623 | 1,389 | 1,041 | 0,875 / 2,3 | — |
| 55 | 1,543 / −0,3 | 1,283 | 1,121 | 1,000 | 0,822 / −0,6 | — |
| 60 | 1,419 / −4,1 | 1,061 | 0,774 | 0,757 | 0,757 | **0,486 / −1,5** |
| 65 | 1,413 / −5,0 | 1,007 | 0,591 | 0,516 | 0,516 | 0,486 |
| 70-90 | — | — | 0,586 | 0,487 / −8,0 | 0,487 | 0,486 |

(La recherche par motifs a des minimums locaux — 60 / 45 et 60 / 50 rendent 0,757, 60 / 60 rend 0,486 — chiffres
trouvés, pas une borne prouvée, comme au § 28.5.)

- **Aucune combinaison flexion + adduction n'amène la pose 1 sous 0,3 cm** : la distance **plafonne à 0,486 cm**
  (F ≥ 60°, A ≥ 45-60°), P1 entre −1,5 et −8°. Au plafond, la **pulpe est posée sur la paume** (w 0,57-0,85 cm pour
  0,60) mais **trop distale de 0,17 à 0,41 cm** (u 7,92-8,17 pour 7,755), **IP à sa butée 80,5°** (et MCP 57-60,5) :
  ce qui reste n'est plus de la flexion-adduction, c'est **la longueur du pouce et la hauteur de sa base**
  (§ 29.3 : +1,02 cm et +0,60 cm), ou l'IP (109° au contact sans butée, § 28.5).
- **Le partage** : sans effet sur la pose 1 (elle n'utilise que le côté flexion) ; il ne change que l'extension
  disponible (53 − F), qu'aucun garde-fou n'utilise.
- **Garde-fous à la combinaison du plafond (F 60 / E 26,5 / A 60, en mémoire)**, `python fr3d/checks/pose1_s29_garde.py`,
  artefact `brutes/garde_F60_E26.5_A60.json` :
  - **recouvrement pouce / auriculaire : 1,331 -> 0,09 cm — ACQUIS PERDU.** Le pouce va plus loin (0,004 cm de la
    base de l'auriculaire au lieu de 0,546), mais la meilleure pose vers la base devient CMC 48,4 / −4,2 (au lieu de
    26,5 / 43) et ne croise presque plus l'auriculaire ;
  - pose 2 : 0,0088 cm (contre 0,0038), P1 55,5°, pénétration max 0,157 cm (`annulaire_p3 / pouce_p2`, contre 0,077) ;
  - poing : vert (0 / 7 021).
  **Arrêt** (consigne : un acquis tombe -> on s'arrête, sans chercher une autre combinaison). **Rien n'est appliqué** :
  les butées de la CMC restent 26,5 / 26,5 / 43 / 17 ; aucune source « mesure photo Tony » n'est écrite dans le code.

### 29.6 Le volume P1 contre la charnière MCP de l'index : il apparaît

À la pose du plafond (CMC 53,6 / −60, MCP 57,0, IP 80,5) : **`index_mcp_joue_c / pouce_p1` 0,271 cm**,
`index_mcp_pont / pouce_p1` 0,268, `index_mcp_tenon / pouce_p1` 0,262, `index_mcp_joue_r / pouce_p1` 0,261,
`index_p1 / pouce_p1` 0,261, `index_mcp_bec_flexion / pouce_p1` 0,253, `index_mcp_axe / pouce_p1` 0,201 ; puis
`majeur_p1 / pouce_ip_joue_c` 0,199, `majeur_p1 / pouce_p2` 0,097, `majeur_mcp_joue_c / pouce_p2` 0,062 cm. La
recherche ne pénalise pas les volumes : ce plafond de 0,486 cm est **obtenu à travers** la charnière MCP de l'index
(0,27 cm). Correction minimale **non calculée** : la combinaison n'est pas retenue (arrêt du § 29.5) ; ni butée ni
compensation.

### 29.7 La planche — renvoyée

Rien n'a été appliqué à B5 : l'« après » est l'« avant » (`8813e86`, planche du § 28.6 inchangée). La planche n'est
pas refaite.

### 29.8 Ce que Pepper doit trancher

1. **La base de la CMC 1 : 2,60 cm (B5) contre 2,00 cm (Cao 2021).** L'abaisser seule casse la pose 2 (P1 55,3 ->
   37,8°, pénétration 0,077 -> 0,216 cm) : la pose 2 avait été calée (abduction 43°) sur la base actuelle. Faut-il
   corriger la base ET recaler la pose 2 ensemble, ou garder 2,60 ?
2. **La longueur du pouce** (+1,02 cm contre Cao, +19,4 % contre la photo de Tony au § 24) : c'est elle, avec la
   base, qui laisse la pulpe trop distale au plafond de la pose 1 (0,17-0,41 cm).
3. **Le jalon « pouce collé »** demande flexion 67° / adduction −48° depuis le neutre de B5 (37,6 / 23,8°), alors que
   Tony le fait sans effort : soit les butées, soit le **neutre de MC1** et les axes de Crisco (H1-H4) posés dans la
   main ne rendent pas ce geste. Lequel ouvrir (ticket à part) ?
4. **Le recouvrement pouce / auriculaire comme garde-fou** : il dépend de la meilleure pose trouvée vers la base de
   l'auriculaire ; dès que la CMC s'ouvre, cette pose change (1,331 -> 0,09 cm alors que le pouce s'approche de la
   base, 0,546 -> 0,004 cm). Garder l'indicateur tel quel, ou le figer sur une pose ?
5. **« P1 proche du parallèle »** : ±5° retenu dans le test (choix de session, non sourcé).
6. **IP du pouce** : la pose 1 sans butée demande 109° (butée 80,5°) — hors du périmètre (flexion / adduction CMC).

### 29.9 La suite complète

`python -m pytest tests -q -rfEx -p no:cacheprovider` sur `1fdbde6` (+ ce texte) : **0 failed, 759 passed, 1 skipped,
13 xfailed** (773 tests, 1 205,45 s) — **vert global**. 759 = 758 + `test_pose1_etat_mesure` ; 13 échecs attendus =
les 12 du § 28.7, inchangés — les quatre de Cooney (`test_arc_d_abduction_adduction_de_cooney`,
`test_partage_des_arcs_autour_du_neutre`, `test_partage_abduction_25_17_regle_stricte_sans_loi`, `test_b5_inchange` :
abduction 43° « mesure photo Tony, arc publié 42° (Cooney 1981) dépassé »), **les 482 / 491 toujours là**
(`test_opposition_pouce_annulaire_aux_trois_longueurs`, `test_opposition_pouce_auriculaire_aux_trois_longueurs`),
`test_recouvrement_auriculaire_positif` (éventail), `test_borne_atteinte_dans_les_butees` (pronation),
`test_base_du_pouce_dans_le_contour`, `test_manchon_de_cmc_controle`, `test_seul_le_bord_proximal_retient_la_base`
(pivot mobile), `test_rapport_pouce_index_tony` (pouce enroulé) — plus le nouveau,
`test_pose1_pulpe_aux_tetes_p1_parallele` (§ 29.5). Poing : `test_poing_sans_croisement_annulaire_auriculaire` vert.
Aucune régénération (ni enveloppes ni artefacts de scène) : B5 n'a pas changé.

## 30. La proportion du pouce corrigée (base de la CMC 1 et longueurs), puis le réglage du pouce sur l'auriculaire

**Cadre** (Tony a tranché : on corrige la proportion du pouce) : sur `5e1d2f4` (§ 29.9 : 759 réussis, 0 échec,
13 échecs attendus). Inchangés : k = 31°, MC1 48 / 39, pivot mobile, abduction CMC 1 43° (arc 60°), butées CMC
26,5 / 26,5 / 43 / 17, seuils (0,21 / 0,03 / 0,10 / 0,08 cm, H2, 0,87). Acquis de départ : pose 2 0,0038 cm,
recouvrement pouce / auriculaire 1,331 cm (88 / 88), poing vert, pince 70,25° face à face.

**Anomalies, en tête** :

1. **Le raccourcissement fait tomber le recouvrement pouce / auriculaire de 1,331 à 0,000 cm (0 / 88)** — l'indicateur
   tel qu'il est défini (pouce à sa meilleure pose VERS LA BASE de l'auriculaire, § 22.4 / § 27.3). **Arrêt du réglage
   (c), (d) non commencé**, comme le veut la consigne. Pourtant, dans les butées, **une autre pose du pouce recouvre
   l'auriculaire de 2,081 cm sur les 88 poses, sans aucune pénétration** (CMC 26,5 / 43, MCP 50,42, IP 20,12) : la
   chute vient de la pose que choisit l'indicateur, pas de la portée du pouce (§ 30.3). Non appliqué : changer la
   définition de l'indicateur revient à Pepper (c'est la question 4 du § 29.8).
2. **La cible « rapport pouce / doigt 1,235 » n'est pas de Cao 2021** : 1,235 est la mesure de Tony (photo, § 24.1).
   Cao 2021 (tableau 2) donne pour ses propres moyennes **1,333** (pouce P1 + P2 0,179 + 0,137 = 0,316 HL ; index
   P2 + P3 0,128 + 0,109 = 0,237 HL). Avec les longueurs de Cao au pouce et celles de Buchholz à l'index (inchangé),
   B5 passe de **1,475 à 1,317** (+6,6 % contre 1,235, tolérance du test 5 %) : `test_rapport_pouce_index_tony` reste
   en échec attendu. Le pouce de Tony (P1 + P2 5,25 cm sur la photo) est plus court que la moyenne de Cao (5,75 cm)
   alors que son index (4,25 cm) la suit (4,31 cm).
3. **Le neutre de la CMC 1 est une mesure qui suit la géométrie** : avec C abaissé et MC1 raccourci, sa mesure passe de
   37,6 / 23,8° à **31,70 / 22,34°** (§ 30.4). Non remesuré dans B5 ; remesuré en mémoire, même la pose figée du
   recouvrement tombe à 0,82 cm.

### 30.1 Les tests rouges d'abord (a)

`tests/test_proportion_pouce_s30.py` (`python -m pytest tests/test_proportion_pouce_s30.py`). Source écrite mot pour
mot dans le code (`b5_main.SOURCE_PROPORTION_POUCE`, à côté de `cmc` et de la ligne du pouce) et ici :
**« Cao 2021 + mesure photo Tony, pouce collé »**. Cao Y, Yang X, Lim Z, Jung H, Park D, You H, Appl. Sci. 2021 ;
11(13) : 5857, doi:10.3390/app11135857 ; tableau 2 (longueurs centre à centre, A × HL, « ± » = erreur type) et
tableau 3 (CMC du pouce, y = C × HL, origine au pli distal du poignet). Longueur de main utilisée pour le 0,110 :
**18,1831 cm** (`Parametres.longueur_main`, FR3DV2-29, `longueur_main_p1.json`).

| test | sur `5e1d2f4` (rouge) | cible | écart | après `82dd8ae` |
|---|---|---|---|---|
| `test_base_cmc1_cao` | **2,600 cm** (0,143 HL) | 2,000 cm (0,110 HL), IC 1,891-2,109 | **+0,600 cm** | 2,000 cm (0,110 HL) — vert |
| `test_longueur_pouce_cao` | **11,001 cm** : MC1 4,564, P1 3,564, P2 2,873 (les trois hors IC) | 9,983 cm : IC MC1 4,164-4,309, P1 3,182-3,328, P2 2,418-2,564 | **+1,018 cm** | 9,983 cm : 4,237 / 3,255 / 2,491 — vert |
| rapport P1 + P2 / P2 + P3 de l'index (`test_rapport_pouce_index_tony`, ± 5 %) | **1,475** (6,437 / 4,364) | 1,235 (Tony) | **+19,4 %** | **1,317** (5,746 / 4,364), +6,6 % — reste en échec attendu (anomalie 2) |

Messages bruts sur `5e1d2f4` : « base de la CMC 1 à 2.600 cm du pli du poignet (0.143 HL) contre 2.000 cm (0,110 HL,
Cao 2021 tableau 3, IC 1.891-2.109) : écart +0.600 cm (longueur de main 18.1831 cm) » ; « pouce CMC -> bout 11.001 cm
contre 9.983 cm (Cao 2021 tableau 2, 0,549 HL) : écart +1.018 cm ; segments hors IC 95 % (nom, B5, bas, haut) :
[('MC1', 4.564, 4.164, 4.309), ('P1', 3.564, 3.182, 3.328), ('P2', 2.873, 2.418, 2.564)] ».

### 30.2 La base abaissée et le pouce raccourci (b) — commit `82dd8ae`

- **CMC 1** : `Parametres.cmc` (2,6 ; −3,7 ; 1,0) -> **(2,0 ; −3,7 ; 1,0)** (−0,60 cm le long de u ; v, w inchangés).
- **Répartition du raccourcissement (1,018 cm)** = les coefficients de Cao 2021 tableau 2, segment par segment (ni
  uniforme, ni au hasard ; une répartition « proportionnelle aux longueurs » aurait donné MC1 −0,433 / P1 −0,333 /
  P2 −0,254 cm, sans source) :

| segment | avant (Buchholz 1992) | après (Cao 2021, tableau 2) | raccourcissement |
|---|---|---|---|
| MC1 | 0,251 HL = 4,564 cm | 0,233 ± 0,002 HL = 4,237 cm | **−0,327 cm** (−0,018 HL) |
| P1 | 0,196 HL = 3,564 cm | 0,179 ± 0,002 HL = 3,255 cm | **−0,309 cm** (−0,017 HL) |
| P2 (jusqu'au bout) | 0,158 HL = 2,873 cm | 0,137 ± 0,002 HL = 2,491 cm | **−0,382 cm** (−0,021 HL) |
| CMC -> bout | 11,001 cm | 9,983 cm | **−1,018 cm** |

  Code : `b5_main.SEGMENTS_POUCE_CAO_2021` dans la ligne `pouce` de `SEGMENTS_BUCHHOLZ` (nom du dictionnaire gardé : il
  est lu par `longueurs_phalanges.proposition` et ses tests ; les quatre doigts restent Buchholz) ; l'ancienne ligne
  reste dans `SEGMENTS_POUCE_BUCHHOLZ_1992` (voie abandonnée). `test_longueurs_inchangees` mis à jour en conséquence ;
  `test_pose1_etat_mesure` refigé (2,620 -> 2,714 cm, P1 +19,47°).
- **Enveloppes** : le contrôle d'empreinte (`test_enveloppes_json_porte_l_empreinte_du_build`, composante
  `ossature_main`) échoue après le changement -> `enveloppes.json` régénéré depuis un worktree figé sur `82dd8ae`
  (`python fr3d/blender/enveloppes_lancer.py --refs … --bundle … --mesures <hors dépôt> --cache <neuf> --processus 13`)
  — **5 292 s** (Blender 4.5.9 ; prep 196 s, niveaux 1 379 s, plan 42 paires dont 30 au niveau 3 — identique,
  niveau 3 1 010 s, essai 2 592 s), copié tel quel, puis `python -m fr3d.checks.enveloppes --vue` :
  `epaisseurs_vue.md` change sur 7 lignes — `cuisse.L` (713 -> 709 nœuds ; carte, stations t = 0,3 à 0,7 : le pouce
  contre la cuisse au repos) et `thorax` (4 529 -> 4 536 nœuds). Contrôles : `tests/test_empreinte_enveloppes.py`,
  `test_enveloppes.py`, `test_enveloppes_surface.py` : 130 réussis. Dans le même commit (`82dd8ae`, le `b2eebca` du
  calcul, complété avant d'être poussé).

### 30.3 La pose 2 et le recouvrement dans la nouvelle géométrie (c) — ARRÊT

`python fr3d/checks/pose1_s29_quatre.py <sortie> <racine>` (artefacts `brutes/quatre_5e1d2f4.json`,
`brutes/quatre_b2eebca.json`) et `python -m fr3d.checks.proportion_s30_recouvrement <sortie>`
(`brutes/recouvrement_s30.json`) :

| | `5e1d2f4` | `82dd8ae` (§ 30) |
|---|---|---|
| **pose 2** (pulpe du pouce / pulpe de l'annulaire) | 0,0038 cm, P1 55,28°, CMC 26,5 / 43, MCP 2,04, IP 52,23 ; **pénétration max 0,0766 cm** (`annulaire_ipd_joue_r / pouce_p2`), 6 paires | **0,0118 cm**, P1 **40,88°** (photo 54,5°), CMC 26,5 / 43, MCP 19,83, IP 9,73 ; **aucune pénétration** |
| **recouvrement pouce / auriculaire** (indicateur, MC5 14,67 / 27,30 / 4,12) | 1,331 cm (88 / 88), pouce à 0,546 cm de la base | **0,000 cm (0 / 88)**, pouce à 1,132 cm de la base (CMC 26,5 / 43, MCP 60,5, IP 53,15) |
| **pose 1** (pulpe aux têtes du majeur et de l'annulaire) | 2,620 cm, P1 +19,47° | 2,714 cm, P1 +19,47° |
| **poing** | 0 paire / 7 021 | 0 paire / 7 021 — vert |

Où se perd le recouvrement (variantes en mémoire, même script) : base seule (u 2,0, Buchholz) **1,401 cm** ;
longueurs seules (u 2,6, Cao) **0,470 cm** ; les deux **0,000 cm**. C'est le raccourcissement qui le fait tomber ; la
base abaissée éloigne en plus la base de l'auriculaire (7,117 -> 7,461 cm).

**L'indicateur, pas la portée** : balayage de 7 371 poses du pouce dans ses butées (9 × 13 × 7 × 9, auriculaire MCP 90,
IPP = IPD = 0) : **recouvrement maximal 2,081 cm** à CMC 26,5 / 43, MCP 50,42, IP 20,12. Cette pose figée
(`python -m fr3d.checks.proportion_s30_pose_candidate <sortie> 26.5 43 50.42 20.12`,
`brutes/pose_candidate_recouvrement.json`) : **2,081 cm sur les 88 poses, aucune pénétration** (toutes les paires de
B5, MC5 14,67 / 27,30 / 4,12).

**Arrêt** (consigne : « si le recouvrement tombe sous 1,0 cm : tu t'arrêtes et tu postes les chiffres ») : l'indicateur
commité tombe à 0 ; le figer sur une pose retenue est un changement de définition, laissé à Pepper. Aucun réglage
appliqué, aucune butée touchée. `test_recouvrement_pouce_auriculaire_avec_l_arche_de_mc5` (> 0) passe en **échec
attendu**, raison écrite.

### 30.4 Le neutre de la CMC 1 : sa mesure suit la géométrie — non remesuré dans B5

La suite complète sur `b2eebca` (avant régénération ; § 30.9 pour la suite finale) montre que **le neutre de la CMC 1 est une mesure qui dépend de C et de la
longueur de MC1** (`fr3d.checks.neutre_cmc` : la MCP du pouce de la silhouette est prise à la distance « longueur du
métacarpien » de C). Dans la géométrie du § 30 :

| | B5 (inchangé) | mesure, géométrie de la mesure (17,2333 cm) | mesure à 18,1831 cm |
|---|---|---|---|
| neutre radial / palmaire | 37,6 / 23,8° | **31,70 / 22,34°** | 32,10 / 22,04° |
| orientation axiale (`orientation_axiale_cmc`) | 19,1° | **18,85°** (± 2,66) | — |

**Non appliqué** : changer le neutre redéfinit toute la cinématique du pouce (les butées sont comptées depuis lui) —
c'est un réglage, et (c) est arrêté. `test_neutre_mesure`, `test_rouge_ancien_neutre_n_est_pas_la_mesure` (|15 − 32,10|
= 17,1 < 20) et `test_orientation_axiale_estimee` passent en **échec attendu**, raisons chiffrées.

Ce qu'il donnerait (en mémoire, `python -m fr3d.checks.proportion_s30_neutre <sortie>`,
`brutes/neutre_remesure_s30.json` ; neutre 31,7 / 22,3, orientation 18,9) : pose 2 **0,0061 cm**, P1 42,89°, CMC
26,5 / 38,6, MCP 17,3, IP 13,0, **pénétrations 0,0291 cm** (`annulaire_p2 / pouce_bout`) et 0,0100
(`annulaire_ipd_bec_flexion / pouce_bout`) ; recouvrement (indicateur) **0,000 cm**, pouce à 1,530 cm de la base ;
**pose figée du § 30.3 : 0,821-0,871 cm (0 / 88 au-dessus de 1,0)**, aucune pénétration ; pose 1 2,698 cm, P1 +20,28° ;
poing vert (0 / 7 021). Avec le neutre remesuré, **même la pose figée passe sous 1,0 cm**.

### 30.5 Les autres tests touchés par la géométrie (suite sur `82dd8ae`)

- `test_artefact_a_jour` (`longueurs_phalanges.json`, mesure historique de `1db6678`) : rejoué dans la géométrie du
  pouce de ce SHA (ligne de Buchholz, u = 2,6), comme il l'était déjà pour la longueur de main ; artefact non réécrit.
- `test_rouge_seuil_du_manchon_mord` : le manchon n'entre plus dans la plaque non chanfreinée (0 sur une grille 11 × 13
  du domaine de la CMC) ; la preuve que le seuil (0,08 cm) mord est rejouée dans la géométrie d'avant le § 30 (0,024 cm
  > 0,01 cm). Seuil intact.
- `test_manchon_de_cmc_controle` (pivot mobile) : **succès inattendu** — la sensibilité +5 mm ne traverse plus la
  plaque (était 0,017 cm). La condition de sortie écrite dans le test est atteinte : marqueur retiré.
- `test_recouvrement_pouce_auriculaire_avec_l_arche_de_mc5` (> 0) : 0,000 cm -> échec attendu (§ 30.3).

### 30.6 La pose 1 (d) — non commencée

Garde-fou « recouvrement ≥ 1,0 cm » déjà tombé en (c) : rien n'est cherché. État mesuré, pour mémoire
(`python -m fr3d.checks.cmc1_position_s29`, `brutes/cmc1_position_s30.json`) : test de la pose 1
(`test_pose1_pulpe_aux_tetes_p1_parallele`) **2,714 cm, P1 +19,47°** (échec attendu inchangé) ; jalon « pouce collé »
(pulpe -> pli de la MCP de l'index, MCP = IP = 0) **4,476 cm** dans les butées (flexion 26,5 / −17, P1 16,4°, contre
4,39 sur `5e1d2f4`), **0,196 cm sans butée** à flexion 71,2 / adduction −48,2 (P1 −8,1°). Butées 26,5 / 26,5 inchangées.

### 30.7 La planche — renvoyée

Le réglage (c) est arrêté et (d) n'est pas commencé : il n'y a ni pose 2 ni pose 1 RETENUES dans la nouvelle
géométrie, et le neutre n'y est pas remesuré (§ 30.4) — une planche « après » montrerait un état intermédiaire que
Pepper doit encore trancher. Non commencée.

### 30.8 Ce que Pepper doit trancher

1. **Le neutre de la CMC 1** (§ 30.4) : sa mesure suit la géométrie (37,6 / 23,8 -> 31,70 / 22,34°). Le remesurer
   dans B5 (cohérent, mais tout le pouce change et la pose figée tombe à 0,82 cm), ou garder le neutre de l'ancienne
   géométrie (comme au § 11 de FR3DV2-29 pour la longueur de main) ?
2. **Le recouvrement pouce / auriculaire** : garder l'indicateur (meilleure pose vers la base : 0,000 cm) ou le figer
   sur une pose retenue (CMC 26,5 / 43, MCP 50,42, IP 20,12 : 2,081 cm sur 88 / 88, sans pénétration, neutre actuel) ?
   Si figé (et le neutre gardé), (c) et (d) peuvent reprendre.
3. **Le rapport 1,235** : c'est la mesure de Tony, pas Cao (qui donne 1,333). Avec Cao au pouce, B5 est à 1,317
   (+6,6 %). L'atteindre demande 0,36 cm de moins sur P1 + P2 (le pouce de Tony est plus court que la moyenne de Cao,
   son index la suit) : une mesure de Tony par phalange, ou accepter 1,317 ?
4. **Pose 2** : contact (0,0118 cm) sans aucune pénétration, mais P1 à 40,9° au lieu des 54,5° de la photo.

### 30.9 La suite complète

Sur `b2eebca` (avant régénération des enveloppes, sans les ajustements du § 30.5) : `python -m pytest tests -q -rfEx
-p no:cacheprovider` -> **8 failed, 755 passed, 1 skipped, 12 xfailed** (776 tests, 2 350,42 s, en concurrence avec la
régénération) ; les 8 échecs sont ceux des § 30.2-30.5 (empreinte des enveloppes, recouvrement, neutre × 2, orientation
axiale, artefact `longueurs_phalanges`, témoin du seuil du manchon, succès inattendu du manchon contrôlé), chacun
traité au § 30.5.

**Suite finale sur `c165594`** : `python -m pytest tests -q -rfEx -p no:cacheprovider` -> **0 failed, 759 passed,
1 skipped, 16 xfailed** (776 tests, 1 249,68 s) — **vert global**. 759 = 759 (§ 29.9) + 3 (`test_proportion_pouce_s30`)
+ 1 (`test_manchon_de_cmc_controle`, marqueur retiré) − 4 (nouveaux échecs attendus). Les 16 échecs attendus :
- **nouveaux (§ 30)** : `test_recouvrement_pouce_auriculaire_avec_l_arche_de_mc5` (indicateur 0,000 cm, § 30.3),
  `test_neutre_mesure`, `test_rouge_ancien_neutre_n_est_pas_la_mesure`, `test_orientation_axiale_estimee` (neutre et
  orientation non remesurés, § 30.4) ;
- **raison mise à jour** : `test_rapport_pouce_index_tony` (1,475 -> 1,317 contre 1,235) ;
- **inchangés** : les quatre de Cooney (`test_arc_d_abduction_adduction_de_cooney`, `test_partage_des_arcs_autour_du_neutre`,
  `test_partage_abduction_25_17_regle_stricte_sans_loi`, `test_b5_inchange` : abduction 43° « mesure photo Tony, arc
  publié 42° (Cooney 1981) dépassé ») ; **les 482 / 491 toujours là** (`test_opposition_pouce_annulaire_aux_trois_longueurs`,
  `test_opposition_pouce_auriculaire_aux_trois_longueurs`) ; `test_recouvrement_auriculaire_positif` (éventail),
  `test_borne_atteinte_dans_les_butees` (pronation), `test_base_du_pouce_dans_le_contour`,
  `test_seul_le_bord_proximal_retient_la_base` (pivot mobile), `test_pose1_pulpe_aux_tetes_p1_parallele` (§ 29.5 :
  2,714 cm, P1 +19,47°).
- **sorti** : `test_manchon_de_cmc_controle` (§ 30.5). Poing : `test_poing_sans_croisement_annulaire_auriculaire` vert ;
  k = 31° inchangé (`test_eventail_photo_et_k_retenu` vert) ; pince verte (`test_pince_survit_aux_longueurs`,
  `test_pince_dans_les_butees`) — `cm.resoudre_pince("L")` : ok, exacte, bouts à 0,05 cm, **face à face 63,36°**
  (70,25° avant le § 30 ; le contrat est < 90°).

## 31. Décisions de Pepper appliquées : pose figée, neutre remesuré, pose 2 à P1 visé, pose 1, planche

**Cadre** (Pepper, sur `f3a609f`, « on enchaîne ») : 1. l'indicateur du recouvrement se fige sur une pose ; 2. le
neutre de la CMC 1 est remesuré ; 3. le rapport reste 1,317 (Cao), vérifier Cao sur le PDF ; 4. la pose 2 vise
P1 = 54,5° ; puis la pose 1 (d), la suite, la planche. Inchangés : k = 31°, MC1 48 / 39, pivot mobile, abduction CMC 1
43° (arc 60°), butées CMC 26,5 / 26,5 / 43 / 17, seuils, longueurs du pouce (§ 30).

**Anomalies, en tête** :

1. **La pose 2 ne peut pas viser 54,5° dans les butées** : au contact (≤ 0,05 cm), P1 plafonne à **42,30°** (écart
   **−12,2°**). Toutes les solutions sont à la butée de flexion de la CMC (26,5°). Le **partage flexion / extension**
   (HYP-PARTAGE-FE, sans source) l'ouvrirait : flexion 35 / extension 18 -> **P1 51,89°** (écart −2,6°), contact
   0,0443 cm, aucune pénétration — **non appliqué** (la consigne ne permet de bouger 26,5 / 26,5 que pour la pose 1,
   avec la source « mesure photo Tony, pose pouce couché », et la pose 1 n'y gagne que 0,10 cm).
2. **La pose 1 reste hors d'atteinte** : 3,607 cm au mieux dans les butées, 3,437 cm avec tout le partage
   flexion / extension ; la pulpe reste **3,0 cm au-dessus du plan palmaire** : il manque de l'**adduction**, bornée à
   17° par l'arc de 60° (intouchable).
3. **L'orientation axiale dépend du neutre** : réestimée avec le neutre remesuré, elle vaut **21,05°** (et non 18,85°,
   valeur du § 30.4 mesurée avec l'ancien neutre).
4. **Le neutre déplace l'amplitude lue du pivot mobile** : 1,116 -> 1,102 cm (§ 31.6), l'artefact du pivot date de
   l'ancien neutre ; pivot intouché, deux échecs attendus.

### 31.1 Le neutre remesuré (décision 2)

`fr3d.checks.neutre_cmc.mesurer` (géométrie de la mesure, 17,2333 cm) : **31,70 / 22,34°** -> `pouce_neutre_radial_deg`
**31,7**, `pouce_neutre_palmaire_deg` **22,3** (étaient 37,6 / 23,8, voie abandonnée). `orientation_axiale_cmc.estimer`
avec ce neutre : **21,05°** (± 2,66) -> `pouce_orientation_axiale_deg` **21,0** (était 19,1) ; elle ne dépend pas
d'elle-même (relancée à 21,0 : 21,05°). `test_neutre_mesure` et `test_orientation_axiale_estimee` repassent (marqueurs
du § 30.4 retirés) ; `test_rouge_ancien_neutre_n_est_pas_la_mesure` reste en échec attendu (|15 − 32,10| = 17,1 < 20,
marge écrite pour 37,6°). **Empreinte des enveloppes inchangée** (le neutre n'entre pas dans `ossature_main`) : pas de
régénération.

### 31.2 La pose figée du recouvrement (décision 1)

`mesure_construction_s27.POSE_FIGEE_POUCE_AURICULAIRE` = **CMC 26,5 / 43, MCP 50,42, IP 20,12** (MC5 14,67 / 27,30 /
4,12) ; `t_pose_figee()` mesure le recouvrement sur les 88 poses de l'auriculaire **à cette pose seule, sans aucune
recherche** (`t_arche`, la « meilleure pose », reste pour rejouer les artefacts des § 27-29).
`test_recouvrement_pouce_auriculaire_avec_l_arche_de_mc5` : la pose est écrite dans le test, qui **ne balaie plus** ;
cible ≥ 1,0 cm sur 88 / 88, aucune pénétration. Avec le neutre ET l'orientation remesurés : **1,191 cm sur 88 / 88,
aucune pénétration** — la pose figée tient ; **pas de nouvelle recherche** (le 0,82 cm du § 30.4 avait été mesuré avec
l'orientation 18,9).

### 31.3 Le rapport et Cao 2021 sur le PDF (décision 3)

Rapport gardé : **1,317** (Cao 2021 au pouce, Buchholz à l'index ; Cao seul : 1,333). **1,235 reste une piste** :
mesure photo Tony, non détaillée par phalange. **Cao 2021 vérifié sur le PDF** (texte extrait de
`applsci-11-05857.pdf`, p. 6) : tableau 2, pouce « 0.233 ± 0.002 (0.998, −2.5–3.7, [0.229, 0.237]) 0.179 ± 0.002
(0.998, −2.7–3.0, [0.175, 0.183]) 0.137 ± 0.002 (0.998, −2.1–2.2, [0.133, 0.141]) » ; index « 0.476 … 0.231 … 0.128 ±
0.001 … 0.109 ± 0.002 » ; tableau 3 (p. 7), CMC du pouce « y 0.110 ± 0.003 (0.990, −3.5–4.5, [0.104, 0.116]) ».
**Identique** : la répartition −0,327 / −0,309 / −0,382 cm **ne change pas**. À noter : le tableau 1 de Cao termine le
dernier segment au « Bone Tip » (bout de l'os), alors que la P2 de B5 va jusqu'au bout du doigt — non corrigé (pas
de changement de longueur aujourd'hui), piste pour Pepper.

### 31.4 La pose 2, P1 visé à 54,5° (décision 4)

`pose2_pouce_annulaire.mesurer()` vise désormais P1 = 54,5° (`Pose2.visee_p1` : grille 9⁴, puis recherche par motifs
sur |P1 − 54,5| + 1 000 × dépassement de 0,045 cm ; `viser_p1=False` rend la recherche du § 27.1). Résultat, dans les
butées : **P1 42,30°, écart −12,20°**, CMC 25,21 / 41,13, MCP 18,56, IP 9,63, **contact 0,0450 cm, aucune
pénétration**. Borne (`python -m fr3d.checks.pose2_p1_borne_s31`, 13⁴ = 28 561 poses, `brutes/pose2_p1_borne.json`) :
P1 max **40,46°** à ≤ 0,05 cm, 44,40° à ≤ 0,10, 48,15° à ≤ 0,20 ; 60,39° sans condition de distance (4,30 cm) — la
recherche visée n'est pas dans un minimum local. Avant la recherche visée (contact le plus proche, neutre remesuré) :
0,0021 cm, P1 37,35°, pénétration 0,143 cm (`annulaire_p2 / pouce_bout`). Test `test_pose2_p1_vise_54_5` : contact,
aucune pénétration, P1 = 42,30 ± 0,05° (écart écrit). Partage (non appliqué, anomalie 1) : flexion 35 -> 51,89°,
flexion 45 -> 50,94°.

### 31.5 La pose 1 (d) : pulpe au pli de la MCP de l'index

`fr3d/checks/pose1_index_s31.py` : cible = le pli de la MCP de l'index (§ 29.2, u = 0,6015 HL = 10,937 cm, bord radial
de P1 de l'index, w = 0) ; meilleure pose des quatre angles du pouce dans les butées. **Test rouge d'abord**
(`tests/test_pose1_s31.py`, < 0,3 cm et |P1| ≤ 5°) : **3,607 cm, P1 +14,86°** (CMC 26,5 / −17, MCP −0,5, IP 68,1).
Partage flexion / extension (adduction 17° fixe : arc 60° intouché), `brutes/pose1_partage.json` :

| flexion / extension | 26,5 / 26,5 | 30 / 23 | 35 / 18 | 40 / 13 | 45 / 8 | 50 / 3 | 53 / 0 |
|---|---|---|---|---|---|---|---|
| distance (cm) | 3,607 | 3,573 | 3,503 | 3,457 | 3,437 | 3,437 | 3,437 |
| P1 (°) | 14,9 | 17,5 | 16,7 | 16,3 | 16,2 | 16,2 | 16,2 |

Plafond 3,437 cm (CMC 44,8 / −17, MCP et IP en extension) : pulpe en (9,31 ; −2,81 ; 3,03) pour un pli en (10,94 ;
−2,91 ; 0) — bien placée en v, **3,0 cm au-dessus de la paume (w)** et 1,6 cm trop proximale. Aucune combinaison
flexion + partage n'approche 0,3 cm : **26,5 / 26,5 inchangés**, le test reste en **échec attendu** (raison écrite).
**Pénétration P1 / charnière MCP de l'index : aucune** à toutes les combinaisons essayées (`penetrations_tout` vide).
Le test du § 29 (`test_pose1_etat_mesure`, cible têtes majeur / annulaire) est refigé : 2,543 cm, P1 +18,63°.

### 31.6 Les acquis vérifiés

- pose figée : 1,191 cm sur 88 / 88, aucune pénétration ;
- poing : 0 paire / 7 021 (croisement 0 cm), k = 31° ;
- pince : verte (`resoudre_pince` ok, exacte), face à face **66,50°** (70,25° sur `5e1d2f4`, 63,36° au § 30 : le
  contrat est < 90°) ;
- pose 2 : contact 0,0450 cm sans pénétration.

**Ce que le neutre remesuré a fait bouger ailleurs** (suite sur `29b30c2` : 6 failed, 757 passed, 1 skipped,
14 xfailed, 1 362,63 s) :
- axes de Crisco (B5 actuel, H1 : repère du trapèze aligné sur MC1 au neutre) : FE à **50,68°** de −w (51,94),
  AA à **24,76°** de l'axe de Hollister (24,5), torsion ±30° -> **43,4 / 70,46°** (44,9 / 71,3) — constats réépinglés,
  anciennes valeurs écrites dans les tests ;
- lectures historiques du § 14 (axes de Hollister : AA à 53,07° du 2ᵉ métacarpien, Cardan −1,017°) : rejouées avec le
  neutre de leur époque (`P_S14`), inchangées ;
- **pivot mobile** : l'amplitude engagée est LUE (distance de C à l'axe de MC2 à la pose plafond) : **1,116 -> 1,1017
  cm** ; `mesures_pivot_mobile.json` a été calculé avec l'ancien neutre (amplitude alignée 1,112 dans l'artefact,
  1,099 lue). La règle du pivot n'est pas touchée ; `test_amplitude_hypothese` et
  `test_amplitude_lue_sur_l_annulaire_a_pivot_fixe` passent en **échec attendu** (raisons écrites) — réépingler ou
  régénérer l'artefact est à trancher.

### 31.7 La planche avant / après

`docs/FR3DV2-27-planche-s31/planche_s31.png` (3 985 × 3 810) : AVANT = `5e1d2f4` (§ 29), APRÈS = `29b30c2` ;
pose 1, pose 2, poing, de face et de trois-quarts, main entière avec poignet B4 et avant-bras, même échelle
(40 px/cm), barre de 2 cm sous chaque vue ; base de la CMC 1 entourée (rouge), segments MC1 / P1 / P2 entourés
(ellipses violettes), cible entourée (bleu) ; libellés dans la marge grise seulement (rapport 1,475 -> 1,317, base
2,60 -> 2,00 cm, segments, neutre, distances des deux poses, recouvrement sur la pose figée, pince, pénétrations
restantes). Le poing est rendu dans B5 seul (doigts 90 / 100 / 70, pouce au neutre) ; son contrôle est celui du modèle
retenu (éventail k = 31°). Chaque vue relit la base de la CMC (écart ≤ 1e-3 cm, sinon refusée) : aucune refusée.

    python fr3d/checks/planche_s31_mesures.py <worktree 5e1d2f4> docs/FR3DV2-27-planche-s31/brutes/mesures_avant.json
    python fr3d/checks/planche_s31_mesures.py . docs/FR3DV2-27-planche-s31/brutes/mesures_apres.json
    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/planche_s31.py -- --racine <arbre> \
      --mesures <json> --etat avant|apres --dossier docs/FR3DV2-27-planche-s31/brutes
    python fr3d/blender/legendes_s31.py docs/FR3DV2-27-planche-s31/brutes docs/FR3DV2-27-planche-s31/planche_s31.png

### 31.8 La suite complète

Sur `a086e5f` : `python -m pytest tests -q -rfEx -p no:cacheprovider` -> **0 failed, 761 passed, 1 skipped,
16 xfailed** (778 tests, 1 348,58 s) — **vert global**. Les 16 échecs attendus :
- **nouveaux (§ 31)** : `test_pose1_pulpe_au_pli_mcp_index_p1_parallele` (pose 1, 3,607 cm, § 31.5),
  `test_amplitude_hypothese`, `test_amplitude_lue_sur_l_annulaire_a_pivot_fixe` (amplitude lue du pivot 1,116 ->
  1,102 cm, § 31.6) ;
- **sortis au § 31** : `test_recouvrement_pouce_auriculaire_avec_l_arche_de_mc5` (pose figée, 1,191 cm),
  `test_neutre_mesure`, `test_orientation_axiale_estimee` (neutre remesuré) ;
- **raison mise à jour** : `test_rouge_ancien_neutre_n_est_pas_la_mesure` (|15 − 32,10| = 17,1 < 20) ;
  `test_rapport_pouce_index_tony` (1,317 contre 1,235, gardé, § 31.3) ;
- **inchangés** : les quatre de Cooney (`test_arc_d_abduction_adduction_de_cooney`, `test_partage_des_arcs_autour_du_neutre`,
  `test_partage_abduction_25_17_regle_stricte_sans_loi`, `test_b5_inchange` : abduction 43° « mesure photo Tony, arc
  publié 42° (Cooney 1981) dépassé ») ; **les 482 / 491** (`test_opposition_pouce_annulaire_aux_trois_longueurs`,
  `test_opposition_pouce_auriculaire_aux_trois_longueurs`) ; `test_recouvrement_auriculaire_positif` (éventail) ;
  `test_borne_atteinte_dans_les_butees` (pronation) ; `test_base_du_pouce_dans_le_contour`,
  `test_seul_le_bord_proximal_retient_la_base` (pivot mobile) ; `test_pose1_pulpe_aux_tetes_p1_parallele` (§ 29.5,
  2,543 cm). Nouveaux tests verts : `test_pose2_p1_vise_54_5` ; poing, k = 31° et pince verts.


## 32. Partage flexion / extension 35 / 18 partout, pivot mobile réaligné

**Cadre** (Pepper, sur `61f53ff`) : (1) le partage flexion / extension « 35 / 18 » partout, cinq contrôles ;
(2) le pivot mobile réaligné, lectures réépinglées, deux tests sortis de l'échec attendu ; suite complète, commit sur
la branche principale. (3) l'arc d'adduction en exploration sur une branche séparée (§ 33, branche
`fr3dv2-27-explo-adduction`, non fusionnée). Inchangés : k = 31°, MC1 48 / 39, abduction CMC 1 43° / arc 60°,
rapport 1,317, seuils, type de liaison.

**Anomalies, en tête** :

1. **Le partage 35 / 18 n'est pas celui de la MCP du pouce** : la consigne parle de la MCP, mais le 35 / 18 chiffré au
   § 31.4 (P1 51,89°) est le partage de l'arc de **flexion / extension de la CMC 1** (Cooney, 53°, HYP-PARTAGE-FE,
   `Parametres.butees_cmc`). La MCP du pouce de B5 n'a pas de partage à régler (flexion 60,5°, extension 0,5°,
   `butee_pouce`). **Appliqué à la CMC 1** (le seul endroit où 35 / 18 a un sens et où il avait été mesuré).
2. **Le partage déplaçait le pivot mobile** : `phi_plafond` était « butée de flexion − marge » ; à 35 / 18 il passait
   de 21,5 à **30°** et l'amplitude lue de 1,102 à **1,073 cm** (mesuré : `amplitude_engagee` = 1,07265 ; preuve
   rouge ci-dessous). Le « 1,102 » de la consigne est chiffré AVANT le partage. **Appliqué : φ de calage FIGÉ à
   21,5°** (`pivot_mobile.FLEXION_CALAGE_PIVOT_DEG`), exactement comme α l'a été au § 27.1 quand la butée
   d'abduction a quitté 25° (« le pivot mobile ne bouge pas », `ABDUCTION_CALAGE_PIVOT_DEG` = 20) -> **1,102 cm**,
   le pivot ne bouge pas avec le partage. L'autre voie (suivre la butée, 1,073 cm) est écrite, à trancher (§ 32.6).
3. **L'artefact du pivot avait deux trains de retard** : `mesures_pivot_mobile.json` datait d'AVANT le § 27.1
   (l'opposition vers l'annulaire à pivot fixe y est à CMC 21,5 / **20**, la butée d'abduction de l'époque − 5).
   Régénéré : elle est à CMC **30 / 38** (coin du domaine du solveur, butées 35 et 43) — **plus à la pose de calage**
   (21,5 / 20). `test_amplitude_lue_sur_l_annulaire_a_pivot_fixe` affirmait « l'opposition est à la pose de calage » :
   ce n'était plus vrai depuis le § 27.1, le test passait sur l'artefact périmé. Il est réécrit (§ 32.2) ; la
   distance de C à l'axe de MC2 À L'OPPOSITION (pivot fixe) est **1,231 cm** (× 1,0), contre 1,102 à la pose de
   calage — à trancher (§ 32.6).

### 32.1 Le partage 35 / 18 (CMC 1), appliqué

`butees_cmc` = flexion **35** / extension **18** / abduction 43 / adduction 17 (était 26,5 / 26,5) ;
`SOURCE_PARTAGE_FE_CMC` = « décision de Pepper (FR3DV2-27 § 32), 35 / 18, arc de Cooney 1981 (53°) inchangé ».
**Les cinq contrôles, tous ensemble** (`python fr3d/checks/controles_s32.py <sortie>`,
`docs/FR3DV2-27-s32/brutes/controles_3518.json`) :

| contrôle | exigé | mesuré à 35 / 18 |
|---|---|---|
| poing (modèle à éventail, k = 31°, 90 / 100 / 70) | 0 / 7 021 | **0 / 7 021**, croisement annulaire / auriculaire 0 cm |
| éventail | k = 31° | **31°** (photo 27,45 / 30,51°) |
| pince | ≤ 90° | **66,50°**, ok, exacte |
| recouvrement sur la pose figée (CMC 26,5 / 43, MCP 50,42, IP 20,12) | ≥ 1,0 cm sur 88 / 88 | **1,191 cm, 88 / 88**, pose inchangée |
| pénétrations | zéro | **aucune** (pose figée, pose 2, pose 1, poing) |

**Aucun acquis ne casse : le partage retenu est 35 / 18 exactement (écart 0).** La pose figée reste dans le domaine
(26,5 ≤ 35).

Ce qui bouge : **pose 2** P1 **51,89°** (écart −2,61° au 54,5° de la photo ; était 42,30°), contact 0,0443 cm, CMC
33,24 / 36,99, MCP −0,5 (butée), IP 29,88, aucune pénétration — `test_pose2_p1_vise_54_5` réépinglé (42,30 -> 51,89).
**Pose 1** (pli de la MCP de l'index) **3,503 cm**, P1 +16,72° (CMC 35 / −17, adduction toujours en butée ; était
3,607) — reste en échec attendu (raison mise à jour). Pose 1 du § 29 (têtes majeur / annulaire,
`test_pose1_etat_mesure`) : 2,543 -> **2,240 cm**, P1 +15,28° (réépinglé). Tests qui écrivaient 26,5 / 26,5 :
`test_marge_lue_sur_la_pince_retenue`, `test_eventail` (butées) — mis à 35 / 18.

**Deux témoins rouges de la pince ne sont plus rouges à 35 / 18** (suite sur l'arbre de cette étape) : avec 8,5° de
flexion de CMC en plus, la CMC seule suffit à la pince — sans flexion du pouce (MCP = IP ≤ 2°) : ok, exacte, face à
face **82,38°** (CMC 27,11 / 18,80) ; sans rotation axiale (`sans_couplage`, orientation 0) : ok, exacte, **84,50°**
(CMC 30,0 / 9,33). À 26,5 / 26,5 : 83,71° non exacte, et 91,04° — rouges. `test_rouge_pouce_sans_flexion` et
`test_rouge_pince_par_le_cote_sans_pronation` sont **rejoués dans la géométrie pour laquelle ils ont été écrits**
(butées 26,5 / 26,5, comme les témoins du § 30.5) ; le constat est écrit dans le test (à trancher, § 32.6).

### 32.2 Le pivot mobile réaligné

- **Calage figé** (anomalie 2) : `pivot_mobile.phi_plafond` rend `FLEXION_CALAGE_PIVOT_DEG` = **21,5°** (26,5 − 5),
  plus « butée de flexion − marge » ; α de calage reste 20° (§ 27.1). La pose de calage est (21,5 / 20) : le partage
  35 / 18 ne déplace pas le pivot. `test_degre_continu_et_nul_ouvert` : le plafond est 21,5 = 26,5 − 5 (figé), le
  degré vaut 1 jusqu'à la butée (35°).
- **Amplitude lue au nouveau neutre** : **1,1017 cm** (× 1,0 ; 1,0990 / 1,1044 à × 0,9 / 1,1) — écart −0,014 au
  1,116 dû au seul neutre (31,7 / 22,3, orientation 21,0). `test_amplitude_hypothese` réépinglé **1,116 -> 1,102**.
- **Artefact régénéré** : `python -m fr3d.checks.mesure_pivot_mobile --processus 12` -> `mesures_pivot_mobile.json`
  (45 résolutions, 168,9 s ; `b5_au_commit` = 552de85, l'arbre de cette étape : partage commité, calage figé en
  cours de commit). Il porte la pose de calage 21,5 / 20, `amplitudes_cm.pivot_mobile` 1,101701 et l'amplitude
  alignée aux trois longueurs. Opposition vers l'annulaire à pivot fixe : CMC **29,999-30 / 38** (coin du domaine du
  solveur), distance de C à l'axe de MC2 **1,2155 / 1,2311 / 1,2467 cm** (anomalie 3).
- **`test_amplitude_lue_sur_l_annulaire_a_pivot_fixe` réécrit** (anomalie 3) : (1) l'artefact porte la pose de calage
  et l'amplitude alignée lues aujourd'hui, aux trois longueurs (4 décimales) et l'amplitude engagée (6 décimales) ;
  (2) l'amplitude = distance de C (pivot fixe, pose de calage) à l'axe de MC2 ; (3) à l'opposition vers l'annulaire
  de l'artefact, le pivot est entièrement engagé (φ ≥ 21,5, degré 1). L'ancienne assertion « l'opposition EST à la
  pose de calage » est retirée : elle était fausse depuis le § 27.1 (abduction 38 ≠ 20), le test passait sur un
  artefact périmé.
- **Les deux tests sortent de l'échec attendu** (marqueurs retirés). **Preuve qu'ils échouent sans le réalignement**
  (`python ../scripts/preuve.py` : artefact de 61f53ff et épinglage 1,116 remis en place, puis restaurés) :

      === SANS realignement (artefact 61f53ff, epinglage 1,116) ===
      E       AssertionError: 1.1017014843025592 != 1.116 within 3 places (0.014298515697440894 difference)
      E       AssertionError: 1.116275 != 1.1017014843025592 within 6 places (0.014573515697440698 difference)
      2 failed in 0.16s
      === AVEC realignement ===
      2 passed in 0.22s

  Avant le calage figé (plafond suivant la butée, 30°), les mêmes tests donnaient `1.0726498531126722 != 1.116` et
  `21.5 != 30.0` : la voie « suivre la butée » est mesurée (1,073 cm), non retenue.
- **Deux échecs révélés par la régénération, ANTÉRIEURS au partage** : `test_c_sur_l_axe_du_2e_metacarpien` (oppositions
  vers l'auriculaire, pivot engagé, à CMC 16,8 / 13,6 / 10,8 et abduction 38 : C à **0,399 / 0,592 / 0,760 cm** de
  l'axe de MC2, tolérance 0,2) et `test_composante_w_par_dessus_la_paume` (pince × 0,9, CMC −4,1 / 38 : base à
  **w = 0,5988** contre > 0,6, −0,0012 cm). Diagnostic : artefact régénéré à 26,5 / 26,5 dans un arbre jetable
  (worktree d'exploration, restauré ensuite) -> **mêmes chiffres** : ils viennent de l'abduction 43 du § 27.1, que
  l'artefact périmé cachait, pas du partage ni du calage. Tolérances intactes : **échecs attendus**, chiffres écrits.

### 32.3 La suite complète

`python -m pytest tests -q -rfEx -p no:cacheprovider` :
- premier passage (avant les deux traitements ci-dessus) : **4 failed**, 759 passed, 1 skipped, 14 xfailed
  (1 390,23 s) — les deux témoins de la pince (§ 32.1) et les deux échecs révélés du pivot (§ 32.2) ;
- **passage final : 0 failed, 761 passed, 1 skipped, 16 xfailed** (778 tests, 1 370,36 s) — **vert global**.
  16 échecs attendus = les 16 du § 31.8 − 2 sortis (`test_amplitude_hypothese`,
  `test_amplitude_lue_sur_l_annulaire_a_pivot_fixe`) + 2 révélés (`test_c_sur_l_axe_du_2e_metacarpien`,
  `test_composante_w_par_dessus_la_paume`). Poing, k = 31°, pince, pose figée, pose 2 verts.

### 32.5 La planche

`docs/FR3DV2-27-s32/planche_s32.png` : pose 1, pose 2, **poing sur le modèle à éventail** (k = 31°, MC1 48 / 39, pivot
à l'amplitude figée, arche engagée : le modèle que contrôle `test_poing_sans_croisement_annulaire_auriculaire` ; au
§ 31.7 il était rendu dans B5 seul) ; de face et de trois-quarts, vue large (main entière, poignet B4, début
d'avant-bras), 40 px/cm, barre de 2 cm sous chaque vue ; base de la CMC 1, segments MC1 / P1 / P2 et cible entourés ;
libellés dans la marge grise : distances résiduelles (pose 1 3,503 cm, pose 2 0,0443 cm / P1 51,89°), recouvrement sur
la pose figée (1,191 cm, 88 / 88), pénétrations restantes (aucune), pivot (1,102 cm), **palier d'adduction retenu :
aucun** (exploration rappelée, § 33 sur sa branche). Chaque vue relit la base de la CMC (écart ≤ 1e-3 cm) : aucune
refusée.

    python fr3d/checks/planche_s32_mesures.py . <abs>/mesures_s32.json <abs>/exploration.json
    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/planche_s32.py -- --racine . \
      --mesures <abs>/mesures_s32.json --etat s32 --dossier docs/FR3DV2-27-s32/brutes
    python fr3d/blender/legendes_s32.py docs/FR3DV2-27-s32/brutes docs/FR3DV2-27-s32/planche_s32.png

### 32.6 Ce que Pepper doit trancher

1. **Le calage du pivot** : appliqué = figé à 21,5 / 20 (1,102 cm, le pivot ne bouge pas avec le partage, comme au
   § 27.1). Autre voie : suivre la butée de flexion (φ 30°, 1,073 cm). Et, plus profond : l'opposition vers
   l'annulaire à pivot fixe est à CMC 30 / 38 depuis les butées 35 et 43 ; la distance de C à l'axe de MC2 y vaut
   1,231 cm — caler le pivot sur l'opposition réelle (1,231) plutôt que sur la pose de calage figée (1,102) ?
2. **« MCP » ou « CMC »** : le 35 / 18 est appliqué à la CMC 1 (anomalie 1). Si la consigne visait vraiment la MCP du
   pouce, il n'y a rien à partager dans B5 (extension 0,5°) — une extension de la MCP serait un nouveau chiffre.
3. **Les témoins de la pince** : à 35 / 18 la pince n'exige plus ni flexion du pouce ni rotation axiale (82,38 /
   84,50°). Les témoins sont rejoués à 26,5 / 26,5 ; faut-il un nouveau témoin (pince ok mais quel critère la rend
   rouge à 35 / 18) ?
4. **Les deux échecs révélés du pivot** (C à 0,40-0,76 cm de l'axe de MC2 à l'auriculaire ; w 0,5988 à la pince
   × 0,9), antérieurs au partage : recaler le pivot sur les oppositions réelles (abduction 38) ?


## 34. Passe unique sur la CMC 1 (le gabarit de Tony), puis clôture de FR3DV2-27

**Cadre** (recadrage de Tony, 2026-12-12) : la main actuelle est jugée bonne ; les ajustements fins se feront au
moment des coques. Passe **unique**, sans boucle de recherche. Départ vérifié : `527c9f6` (tête de
`fr3dv2-27-arche-palmaire`). Inchangés : k = 31°, MC1 48 / 39, abduction CMC 1 43° / arc 60°, rapport 1,317, partage
35 / 18, seuils (0,21 / 0,03 / 0,10 / 0,08 cm, H2, 0,87, 0,2, 0,6). NB : la branche d'exploration numérote déjà son
§ 33 (paliers d'adduction) — cette passe est donc le § 34.

**Anomalies, en tête** :

1. **Le gabarit est hors tolérance d'un facteur ~1,5, et le recul qui le corrigerait sort la base de la main** :
   dist(C, MCP 2) = **6,284 cm** contre index MCP 2 -> pointe **9,182 cm**, rapport **0,684** (écart −0,316 ; la
   tolérance ±10 % exige ≥ 0,90). Atteindre 1,0 par un recul proximal dans le plan de la paume demande **−2,955 cm**
   le long de l'axe de la main : C passerait de u = 2,00 à **u = −0,955 cm, derrière le pli du poignet** (Cao 2021 :
   1,89-2,11 cm). Même le bord de la tolérance (0,90) mettrait C au pli du poignet (u ≈ −0,02). Le recul unique a été
   fait (en mémoire) et rejoué : **recouvrement 0 / 88, pose 2 sans contact** -> **rejeté, B5 reste à `527c9f6`**.
   Le rapport reste comme **constat** : le gabarit de la photo et le centre articulaire de Cao ne mesurent
   vraisemblablement pas le même point (la « base du pouce » sous l'éminence thénar contre le centre de la
   trapézo-métacarpienne), à relire avec les coques.
2. **Le but initial du ticket n'est pas atteint au sens de son premier contrat** : les deux tests d'opposition du
   solveur de B5 seul (`test_opposition_pouce_annulaire_aux_trois_longueurs`,
   `test_opposition_pouce_auriculaire_aux_trois_longueurs`, en tête de ce document) restent en échec attendu ; les
   gestes retenus (pose 2, pose figée du recouvrement, poing, pince) sont verts sur le modèle à arche. Gardés comme
   dette (§ 34.4).
3. **La planche du § 32.5 n'est pas sur la branche principale** : ses scripts et son image sont sur la branche
   d'exploration (`fr3dv2-27-explo-adduction`). La planche finale (§ 34.5) en reprend l'OUTIL seul (copie, aucun
   palier d'adduction) et vit sur la branche principale.

### 34.1 La mesure, une fois (sur `527c9f6`)

Source : « mesure photo Tony, gabarit index de l'autre main » (2026-12-12, l'index de l'autre main posé de la base du
pouce, sur l'éminence thénar, jusqu'à la base de l'index ; il couvre la travée). Critère (Pepper) : centres
articulaires, sans plis de peau, rapport ≈ 1,0 à ±10 %. **Le rapport 1,64 du 11:01 (pris depuis le pli palmaire) est
jeté et n'est pas réutilisé.**
`python -m fr3d.checks.gabarit_cmc1_mcp2_s34 docs/FR3DV2-27-s34/brutes/gabarit_527c9f6.json` :

| grandeur | définition dans B5 | valeur |
|---|---|---|
| centre CMC 1 (C) | `Parametres.cmc` (u, v, w) | (2,000 ; −3,700 ; 1,000) cm |
| centre MCP 2 | (`u_mcp("index")`, `v_doigt("index")`, 0) | (8,110 ; −2,625 ; 0) cm |
| **dist(C, MCP 2)** | composantes u 6,110 / v 1,075 / w −1,000 | **6,284 cm** |
| **index MCP 2 -> pointe** | P1 + P2 + P3 de l'index (`longueurs("index")[1:]`) | **9,182 cm** |
| **rapport** | dist / index | **0,684** — écart à 1,0 : **−0,316** ; ±10 % : **hors** (manque 0,216 sous 0,90) |

### 34.2 Le recul unique — fait, rejeté

Un seul déplacement, calculé (pas cherché) : C glisse en proximal le long de u, v et w inchangés, jusqu'à
dist = 9,182 cm (`gabarit_cmc1_mcp2_s34.recul_vers_1`) : **Δu = −2,955 cm** (axe de la main), **0 dans la paume (v)**,
0 en w ; C (2,00 ; −3,70 ; 1,00) -> (**−0,955** ; −3,70 ; 1,00), rapport 1,000. Variante appliquée en mémoire,
sans toucher au dépôt (`python fr3d/checks/controles_s32.py <sortie> --cmc -0.9547,-3.7,1.0`,
`docs/FR3DV2-27-s34/brutes/controles_recul.json` ; témoin sans option : `controles_527c9f6.json`) :

| contrôle | exigé | `527c9f6` | recul −2,955 cm |
|---|---|---|---|
| recouvrement, pose figée (88 poses) | ≥ 1,0 cm sur 88 / 88 | **1,191 cm, 88 / 88** | **0,0 cm (max 0,51), 0 / 88** ✗ |
| poing (éventail k = 31°) | 0 / 7 021 | 0 / 7 021 | 0 / 7 021 |
| éventail | k = 31° | 31° | 31° |
| pince | ok, ≤ 90° | 66,50°, exacte | 43,05°, exacte |
| pose 2 | contact ≤ 0,05 cm | **0,0443 cm, P1 51,89°** | **1,604 cm, P1 33,84° — pas de contact** ✗ |
| pose 1 (information) | — | 3,503 cm | 4,507 cm |
| pénétrations | aucune | aucune | aucune |

**Deux acquis cassent : la modification n'est pas gardée. B5 reste exactement à `527c9f6` (C = (2,0 ; −3,7 ; 1,0)).**
Le recul aurait aussi sorti C de l'IC de Cao verrouillé par `test_base_cmc1_cao` (1,89-2,11 cm). Pas d'autre essai
(consigne : un seul recul).

### 34.3 La pose 1 : limite connue

**3,503 cm** (pulpe au pli de la MCP de l'index, P1 +16,72°, CMC 35 / −17, adduction en butée) — **limite connue, à
revoir avec les coques ; elle ne bloque plus rien**. `test_pose1_pulpe_au_pli_mcp_index_p1_parallele` reste en échec
attendu, marqué « LIMITE CONNUE », comme garde de la dette chiffrée.
**Voie explorée, non fusionnée** : les paliers d'adduction (branche `fr3dv2-27-explo-adduction`, tête `4691514`,
document `docs/FR3DV2-27-s32/exploration_adduction.md` sur cette branche) — arc d'adduction-abduction 60 -> 75° :
pose 1 3,049 / 2,509 / **1,972 cm à 75°**, ≈ **0,53 cm gagnés tous les 5°**, ≈ **90° d'arc** nécessaires pour passer
sous 0,3 cm : **anatomiquement non tenable** (Cooney 1981 publie 42°). Abandonnée pour cette raison.

### 34.4 Nettoyage des échecs attendus (16 -> 8)

**Retirés — ils ne protégeaient plus rien** (raison écrite dans le commit et à leur place dans les tests) :

| test | pourquoi il part | ce qui verrouille la valeur retenue |
|---|---|---|
| `test_rouge_ancien_neutre_n_est_pas_la_mesure` | témoin de l'ancien neutre 15°, remplacé deux fois | `test_neutre_mesure` (31,7 / 22,3) |
| `test_partage_des_arcs_autour_du_neutre` | partage égal F / E et arc 40-45° : remplacés par 35 / 18 et 43 / 17 (arc 60°) | `test_marge_lue_sur_la_pince_retenue`, `test_eventail` |
| `test_partage_abduction_25_17_regle_stricte_sans_loi` | règle A0 + 5 = 25° abandonnée pour 43° | idem |
| `test_b5_inchange` (mesure combinée) | comparait B5 aux butées de l'artefact historique du § 13.4 | idem ; l'artefact reste lu par les deux autres tests de la classe |
| `test_arc_d_abduction_adduction_de_cooney` | arc 42° abandonné pour 60° | **remplacé** par `test_arc_d_abduction_adduction_decide` (43 / 17, arc 60, source écrite) |
| `test_recouvrement_auriculaire_positif` (éventail) | lisait le recouvrement sur l'opposition du solveur ; définition remplacée au § 31.2 par la pose figée | `test_recouvrement_pouce_auriculaire_avec_l_arche_de_mc5` (1,191 cm, 88 / 88) |
| `test_rapport_pouce_index_tony` | visait 1,235 ± 5 % ; le rapport retenu est 1,317 (§ 31.3) | **remplacé** par `test_rapport_pouce_index_retenu` (1,317 ± 0,0005 ; 1,235 écrit comme piste) |
| `test_pose1_pulpe_aux_tetes_p1_parallele` | cible (têtes majeur / annulaire) remplacée au § 31.5 par le pli de la MCP de l'index | `test_pose1_etat_mesure` (verrou) ; la pose 1 est portée par `test_pose1_s31` |

**Gardés — ils protègent une dette** (justification ajoutée au-dessus de chaque marqueur) :

| test | dette |
|---|---|
| `test_borne_atteinte_dans_les_butees` | borne de rotation axiale de la CMC : pas de source (§ 16.2) |
| `test_opposition_pouce_annulaire_aux_trois_longueurs`, `test_opposition_pouce_auriculaire_aux_trois_longueurs` | contrat d'opposition du solveur de B5 seul (sans arche ni pivot), aux trois longueurs (anomalie 2) |
| `test_base_du_pouce_dans_le_contour`, `test_seul_le_bord_proximal_retient_la_base` | contour de la base du pouce (plaque rigide / chanfreinée contre forme de paume), à relire avec les coques |
| `test_c_sur_l_axe_du_2e_metacarpien`, `test_composante_w_par_dessus_la_paume` | calage du pivot sur les oppositions réelles (abduction 38), § 32.6 points 1 et 4 |
| `test_pose1_pulpe_au_pli_mcp_index_p1_parallele` | pose 1, limite connue (§ 34.3) |

### 34.5 La planche finale

`docs/FR3DV2-27-s34/planche_s34.png` : rangée 1 — **la photo du gabarit et le modèle au repos côte à côte, même
échelle** (la photo est mise à l'échelle en posant le doigt-gabarit, bout -> MCP, lu à l'œil à ±40 px, égal à l'index
du modèle ; sur le modèle C -> MCP 2 en rouge, MCP 2 -> pointe en bleu) ; rangée 2 — pose 1, pose 2, poing (modèle à
éventail), de face et de trois-quarts, vue large, 40 px/cm, barre de 2 cm sous chaque vue ; libellés dans la marge
grise : le rapport mesuré et le recul rejeté, la pose 1 (limite connue), le recouvrement, les pénétrations restantes.
La photo n'est pas commitée seule (dépôt public), seule la planche composée.

    python fr3d/checks/planche_s34_mesures.py . <abs>/docs/FR3DV2-27-s34/brutes/mesures_s34.json
    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/planche_s34.py -- --racine . \
      --mesures <abs>/mesures_s34.json --etat s34 --dossier docs/FR3DV2-27-s34/brutes
    python fr3d/blender/legendes_s34.py docs/FR3DV2-27-s34/brutes <photo gabarit> docs/FR3DV2-27-s34/planche_s34.png

Rendu : Blender 4.5.9, 8 vues (gabarit, pose 1, pose 2, poing × face / trois-quarts), aucune refusée ; planche 4 466 × 3 873 px, échelle de la photo 0,6703 (548 px de doigt-gabarit -> 9,18 cm à 40 px/cm). La photo est `C:/ProgramData/Friday/images/63/633e90d3….jpg` (image `img_633e90d3de04`), hors dépôt.

### 34.6 Les valeurs retenues, leurs sources, les voies abandonnées (clôture)

| grandeur | valeur retenue | source |
|---|---|---|
| partage flexion / extension CMC 1 | **35 / 18** (arc 53°) | décision de Pepper (§ 32.1), arc de Cooney 1981 |
| abduction / adduction CMC 1 | **43° / 17°, arc 60°** | « mesure photo Tony, arc publié 42° (Cooney 1981) dépassé » (§ 28.1) |
| pivot mobile | **1,102 cm**, calage figé φ 21,5° / α 20° | hypothèse (consigne Tony, alignement index), § 32.2 |
| pose figée du recouvrement | **CMC 26,5 / 43, MCP 50,42, IP 20,12** -> **1,191 cm, 88 / 88** | décision de Pepper (§ 31.2) |
| rapport pouce / index | **1,317** | Cao 2021 (tableau 2) au pouce, Buchholz à l'index (§ 31.3) |
| base de la CMC 1 | u = **2,00 cm** (0,110 HL) | « Cao 2021 + mesure photo Tony, pouce collé » (§ 30) |
| neutre CMC 1 | 31,7 / 22,3°, orientation 21,0° | mesure dans le maillage (§ 31.1) |
| éventail | **k = 31°**, MC1 48 / 39 | photo Tony + Brown (§ 23-24) |
| pose 1 (pouce couché, pulpe au pli de la MCP de l'index) | **limite connue, 3,503 cm** | cible : « mesure photo Tony, pose pouce couché » (§ 26.1, § 29.2, § 31.5) |
| gabarit CMC 1 -> MCP 2 | **constat 0,684**, non appliqué | « mesure photo Tony, gabarit index de l'autre main » (§ 34.1) |

**Voies abandonnées** : partage 26,5 / 26,5 (HYP-PARTAGE-FE, sans source -> 35 / 18) ; règle A0 + 5 (25°) et arc de
Cooney 42° (la pose 2 exige 43°) ; neutre 37,6 / 23,8 et 15 / 30 (remesuré) ; recouvrement sur l'opposition du
solveur (indicateur instable -> pose figée) ; rapport 1,475 (Buchholz) et 1,235 (photo, non détaillée par phalange) ;
calage du pivot « suivre la butée » (1,073 cm, le pivot bougerait avec le partage) ; paliers d'adduction 65-75°
(§ 34.3, ≈ 90° nécessaires) ; recul de la CMC 1 vers le gabarit (§ 34.2, casse recouvrement et pose 2) ; rapport
1,64 du 11:01 (pli palmaire, jeté).

**Limite connue** : la pose 1 (3,503 cm), à revoir avec les coques.
**Branches non fusionnées** : `fr3dv2-27-explo-adduction` (`4691514`, paliers d'adduction, exploration).

### 34.7 La suite complète

`python -m pytest tests -q -rfEx -p no:cacheprovider` (arbre de la clôture, B5 identique à `527c9f6`) : **0 failed, 763 passed, 1 skipped, 8 xfailed** (772 tests, 1 599,25 s) — **vert global**. 778 -> 772 : 8 échecs attendus retirés, dont 2 remplacés par des verrous verts (`test_arc_d_abduction_adduction_decide`, `test_rapport_pouce_index_retenu`) ; 761 + 2 = 763 passés. Les 8 échecs attendus restants sont ceux du tableau « gardés » du § 34.4, aucun succès inattendu.
