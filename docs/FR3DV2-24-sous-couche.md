# FR3DV2-24, phase 2 — la sous-couche souple aux articulations : méthode

Branche `fr3dv2-24-methode-sous-couche`, partie de `origin/main = 4f6f454` (merge de la PR #36 : les quatre artefacts
dérogés rejoués, § 7.11 de docs/FR3DV2-24-enveloppes.md). H = 160,00 cm. Phase 1 (enveloppes maximales) : faite,
artefact `fr3d/articulations/enveloppes.json` (§ 7.9 de FR3DV2-24-enveloppes.md), **non touchée ici**.

**Ordre d'écriture.** Ce document est écrit et commité **avant tout chiffre** de la sous-couche (même règle que
FR3DV2-30). Il ne contient aucune mesure : les seuls nombres sont des constantes déjà publiées (lues dans les artefacts et
les règles exécutables, chacune avec sa source) et l'arithmétique qui les combine (§ 7). La règle exécutable est
`fr3d/checks/sous_couche.py` (`REGLE_SOUS_COUCHE`), testée égale à ce document (`tests/test_sous_couche.py`), commitée
après lui.

**Ce que cette passe ne fait pas.** Aucun Blender, aucun maillage de sous-couche construit, aucun poids calculé, aucune
planche. Aucun seuil, aucune tolérance, aucune butée, aucune géométrie de B5, ni `k`, ni le partage 35/18, ni
l'abduction 43°, ni `segment_affinage`, ni `ASYMETRIE_MIROIR_D13_CM` (FR3DV2-35) ne bougent. Aucune seconde méthode des
enveloppes : celle de FR3DV2-24-enveloppes.md §§ 1 à 3.9 est **utilisée telle quelle**, la sous-couche s'appuie sur ses
objets (champs de distance, paires, gabarits, poses). Les calculs que la méthode demande sont listés au § 9 comme
demandes à Pepper.

**La règle qui prime : le squelette est la source de vérité.** Aucune cote de ce document ni de son calcul futur ne se
prend sur un maillage de référence de style ou sur une vidéo IA : ils ne servent qu'au style et au volume ressenti, jamais
à une dimension. Toute grandeur vient (a) de l'ossature (champs de distance de ses sites, centres et DDL des modules),
(b) de la silhouette de 1,60 m (le corps de référence de la phase 1), ou (c) d'un artefact du dépôt. Tableau des
sources, § 8.

## 1. Où : les zones et leur étendue

### 1.1 Les quatre zones

Ce sont quatre des zones de compression de la phase 1 (`fr3d.checks.enveloppes.zones_de_compression`, § 1.2 révision 2
de FR3DV2-24-enveloppes.md), reprises **par leur nom**, sans nouvelle liste :

| zone | paire de sites (segment A / segment B) | articulation | chemin de DDL balayé (artefacts) |
|---|---|---|---|
| aisselle | `thorax` / `bras.<c>` | B2 épaule | flexion / extension ; abduction ; rotation externe / interne (`mesures_b2_b4.json`, `butees_modules_deg/B2`) |
| coude | `bras.<c>` / `avant_bras.<c>` | B3 coude | flexion / hyperextension (`mesures_b2_b4.json`, `degagement/B3_coude/…/butee_deg`) |
| aine (pli de l'aine) | `bassin` / `cuisse.<c>` | C1 hanche | flexion / extension ; abduction / adduction ; rotation interne / externe (`mesures_c1_c3.json`, `butees_modules_deg/C1_hanche`) |
| genou (arrière du genou) | `cuisse.<c>` / `tibia.<c>` | C2 genou | flexion / extension (`mesures_c1_c3.json`, `butees_modules_deg/C2_genou`) |

Chaque zone a **exactement une paire de deux sites, voisins dans l'arbre** : le chemin entre eux ne traverse qu'une
articulation, donc l'espace des poses de la zone est celui de cette articulation seule (décomposition exacte, § 3.1 de
FR3DV2-24-enveloppes.md). Le côté gauche est calculé ; le droit est son miroir par X = 0, comme les enveloppes.

**Hors de cette passe, nommé** (dette, § 10) : les autres zones de compression (taille, cou, poignet, cheville) —
la même règle s'y appliquera sans changement, le ticket ne les demande pas ; la main et les doigts (charnières de B5 :
FR3DV2-30, leur propre marge de sous-couche) ; les poches retirées par prudence d'`avant_bras.L` et de `cuisse.L`
contre la main pendante et les poses de la table hors balayage (§§ 7.4 à 7.6 de FR3DV2-24-enveloppes.md) : ce sont des
rencontres de chairs, pas le pli d'une articulation ; elles restent sans coque rigide, et leur traitement (non-
interpénétration) est une passe à part.

### 1.2 L'étendue : un critère de géométrie, le même que celui des enveloppes

Notations de la phase 1 : `d_X` distance signée à l'ossature du site X ; `T_AB(q)` porte un point du repère de A dans
celui de B à la pose q ; `m = marge_fixe_cm` ; un nœud du corps de A appartient à l'enveloppe `E_A` si, pour toute pose
échantillonnée de toute paire retenue, `d_B(T_AB(q) x) − d_A(x) ≥ 2 m`.

Pour la zone de l'articulation J, de paire (A, B), on note la **marge de la paire** en un point `x` du corps de A :

    s_AB(x) = min sur les poses admissibles q du chemin de J de  d_B(T_AB(q) x) − d_A(x)

(c'est le champ de la phase 1 restreint à la seule paire de J ; il est dans le cache du balayage, § 9).

**Définition.** La **zone** de J est l'ensemble des points de la peau de référence (la silhouette, à la pose de
référence) qui sont dans le corps de A et vérifient `s_AB(x) < 2 m`, ou dans le corps de B et vérifient `s_BA(x) < 2 m`.
En mots : ce sont les points de peau qu'**au moins une pose** de l'articulation amène à moins de `2 m` (relativement à
leur propre os) de l'ossature de l'autre segment — les points que la règle de la phase 1 retire des deux enveloppes à
cause de **cette** articulation. On y ajoute, de chaque côté, la **bande de recouvrement** (§ 2.2).

**Pourquoi exactement `X = 2 m` et pas un autre seuil.** Le seuil n'est pas un réglage : c'est le seul qui ne crée ni
chevauchement ni trou.
- Avec `X > 2 m`, la zone mord sur des nœuds qui **sont** dans `E_A` ou `E_B` : la sous-couche y occuperait la place
  d'une coque permise ; deux matières revendiquent le même volume (contradiction avec la contrainte 3, § 6).
- Avec `X < 2 m`, il reste entre le bord de la zone et le bord des enveloppes une bande de peau qui n'appartient ni à
  une coque possible ni à la sous-couche : l'intérieur y est **exposé**.
- Avec `X = 2 m`, la zone est exactement le complément, sur la peau, des enveloppes de A et B **dû à J** : la coque et la
  sous-couche se partagent la peau sans recouvrement ni trou (aux bandes près, § 2.2).

**Conséquence de la définition, à vérifier, pas à supposer.** Comme `E_A` et `E_B` sont séparées par le médiateur
d'au moins `2 m` à **chaque** pose (§ 1.2 de FR3DV2-24-enveloppes.md), la zone contient au repos toute la ligne où le
médiateur de A et B traverse la peau : elle **fait le tour du membre**. Elle est large du côté qui se plie (pli du coude,
creux de l'aisselle, pli de l'aine, creux poplité) et étroite du côté qui s'ouvre (olécrane, rotule) ; les noms du ticket
(« arrière du genou ») désignent la partie large, la règle donne l'anneau entier. Le calcul (§ 9) publie, par zone, la
largeur de l'anneau par secteur de 22,5° (axe et secteurs de la carte des épaisseurs, § 5 de FR3DV2-24-enveloppes.md) ;
si l'anneau n'est pas fermé, c'est une anomalie en tête du rapport, pas un réglage.

**Ce que la zone n'inclut pas.** Les points retirés de `E_A` par une **autre** paire (la main pendante contre la cuisse,
une pose de la table hors balayage) n'en sont pas : ils ne sont pas dus à J.

## 2. Quoi : la forme

### 2.1 Une surface, pas un volume

La sous-couche est une **surface** (une peau), une seule nappe orientée, sans épaisseur propre ni matière simulée :
c'est la décision de Tony (pas de simulation physique, temps réel téléphone), et FR3DV2-30 § 3.3 en tire la conséquence
(« sous-couche réduite à un décalage » : aucun élément n'a besoin de tenir dans son épaisseur). Ce qu'on appelle son
« épaisseur » est le **dégagement** entre la surface et ce qui est rigide dessous (§ 2.4).

### 2.2 Topologie, bords, bandes

- **Une sous-couche par zone et par côté**, topologie d'un **anneau** (genre 0, deux bords) : un manchon qui fait le tour
  de l'articulation (§ 1.2).
- **Ses deux bords sont glissés sous les coques** des segments A et B : de chaque côté, la nappe continue au-delà du bord
  de la zone, dans l'enveloppe du segment, sur une **bande de recouvrement de largeur `b = h`** (mesurée sur la peau, en
  géodésique, depuis le bord de la zone). Dans la bande, la nappe est sous la coque.
- **Pourquoi `b = h` = 0,5 cm** (le pas de la grille des enveloppes, `REGLE["h_cm"]`) : le bord de la zone et le bord
  d'une enveloppe ne sont connus qu'au nœud près (gabarit au pas `h`, ± h/2 de chaque côté). Une bande de `h` garantit
  que la coque, quelle que soit la position de son bord dans l'enveloppe à la résolution connue, recouvre la nappe. Une
  bande plus large ne gagne rien que la règle sache voir ; plus étroite, la couverture n'est plus garantie.

### 2.3 Résolution

**Arête cible du maillage de la sous-couche : `ℓ = h` = 0,5 cm.** Raison : tout ce qui définit la sous-couche — la
zone (§ 1.2), le plafond (§ 6, contrainte 3), les champs de distance qui jugent ses mesures (§ 4) — est connu au pas `h`.
Une arête plus fine ne porterait que du détail que la règle ne connaît pas (et coûterait au téléphone) ; une arête plus
grossière perdrait la zone elle-même. Le nombre de sommets par zone est **publié** par le calcul (§ 9) ; s'il ne tient
pas dans un budget temps réel que Tony fixerait, c'est une décision à prendre sur un chiffre, pas avant.

### 2.4 Où elle se pose au repos, et le dégagement au rigide

- **Position au repos** (pose de référence `q_ref`, § 1.2 de FR3DV2-24-enveloppes.md) : sur la **silhouette** (la marge
  de silhouette de la phase 1 est 0, § 4 de FR3DV2-24-enveloppes.md : la peau de la sous-couche est la peau de
  référence). Les sommets sont posés sur la surface de la silhouette restreinte à la zone et aux bandes.
- **Dégagement minimal au rigide `e_min`** : la distance de la surface à toute pièce rigide de l'ossature, à toute pose,
  est **au moins** la marge de sous-couche de FR3DV2-30, **lue** dans `fr3d/articulations/sections_charnieres.json`
  (`revision2.marge_cm` = 0,21 cm, règle `sections_charnieres.marge_depuis_maillage`, décision de Pepper du
  10/12/2026). Raison : c'est la même grandeur — l'épaisseur minimale entre un organe rigide et la peau qui le couvre —
  et le projet n'en a qu'une ; en prendre une autre pour le corps serait une décision nouvelle. Elle est prudente pour une
  surface (FR3DV2-30 § 3.3 : un décalage pourrait descendre à 0,10). Si la marge de FR3DV2-30 change, `e_min` suit (elle
  est lue, jamais recopiée).
- **Là où l'ossature sort déjà de la silhouette** au repos (cas connu : l'humérus de Dummy 13, épaisseur négative de la
  carte, § 1.3 de FR3DV2-24-enveloppes.md), la surface posée sur la silhouette serait percée. Ce n'est **pas** corrigé en
  soulevant la peau : c'est une contradiction, publiée en tête (pièce, profondeur), et elle relève de la pièce `D13_*`
  provisoire, pas de la sous-couche.

### 2.5 Ce qui la distingue des coques (plaques rigides blanc nacré)

| | coque | sous-couche |
|---|---|---|
| nature | plaque rigide, volume | surface souple (peau) |
| os | **un** seul, poids 1 | deux (A et B de la zone), poids par la règle du § 3 |
| forme selon la pose | constante (corps rigide) | change avec la pose |
| où | dans l'enveloppe `E` de son segment, **fixe** dans le repère de son os | dans la zone (complément des enveloppes dû à J) et dans les bandes sous les bords des coques |
| plafond | `E` (phase 1) | pose par pose, § 6 contrainte 3 |
| matière, couleur | blanc nacré (décidé ailleurs) | **non décidées ici** (références de style seulement) |

## 3. Comment elle se déforme : les poids

**Source unique de déformation : le skinning.** Aucune simulation physique, aucun correctif de pose (« blend shape »)
dans cette méthode. Chaque sommet `v` porte deux poids `w_A(v) + w_B(v) = 1`, `0 ≤ w ≤ 1`, sur les os des segments A et B
de sa zone.

**La règle, sans valeur posée à la main.**
1. **Bandes** : `w = 1` sur l'os du segment dont la bande est sous la coque (bande de A : `w_A = 1`). Raison : la bande
   est sous la coque ; elle doit bouger **rigidement avec elle**, sinon la coque glisse sur la nappe et la perce ou la
   découvre. C'est une condition au bord, pas un réglage.
2. **Zone** : `w_A` est la **fonction harmonique** sur la surface de la zone (Laplacien cotangent du maillage de la
   sous-couche) qui vaut 1 sur le bord côté A et 0 sur le bord côté B ; `w_B = 1 − w_A`. Raisons : c'est l'unique
   fonction la plus lisse (énergie de Dirichlet minimale) qui raccorde les deux bandes ; elle n'a **aucun paramètre** ;
   elle reste dans [0 ; 1] (principe du maximum) ; elle ne dépend que de la géométrie de la zone, donc du squelette.
3. **Formule de déformation : skinning par quaternions duaux** (DQS). Raison : l'aisselle (rotation externe / interne de
   B2) et l'aine (rotation interne / externe de C1) tordent la zone autour de l'axe du membre ; le mélange linéaire des
   matrices (LBS) y écrase la section (effondrement « papillote »), ce qu'aucun poids ne corrige. Si la cible temps réel
   n'offre que le LBS, la preuve (§ 4) est **refaite avec le LBS** : elle est toujours faite avec la formule qui tournera.

Ce que la règle interdit : retoucher un poids à la main pour faire passer une mesure. Si la preuve échoue, la règle est
**remplacée par écrit** (nouvelle révision, commitée avant tout nouveau chiffre), jamais ajustée.

## 4. La preuve que les poids sont justes : la mesure

Les poids sont justes si la surface déformée respecte les interdits du § 5 et le plafond du § 6 **à toutes les poses
admissibles** de l'articulation. On le mesure, on ne le regarde pas.

**Poses.** Celles de la paire de la zone dans la phase 1 : grille emboîtée du § 3.2 de FR3DV2-24-enveloppes.md sur le
chemin de J (1 à 3 DDL), admissibilité et projection sur le bord du § 2.2 (τ inchangé), plus `q_ref`, le repos, et **les
poses des entrées de la table des dégagements** dont un témoin est sur A ou B et dont la pose laisse **la position
relative de A et B ne dépendre que de J** (lecture tranchée par Pepper le 13/12/2026, § 9.2 : un DDL hors du chemin
d'os A–B, comme le coude pour l'aisselle, n'exclut pas la pose ; cas 2 de la règle de Pepper, § 7.6 de
FR3DV2-24-enveloppes.md : une pose admissible hors balayage paie). Plus les témoins à mesurer (§ 9.2), en poses hors
grille de leur phase.
**Niveaux : 2 (pas ≤ 6°) puis 3 (pas ≤ 3°)**, les mêmes que la phase 1.

**Mesures, à chaque pose, sommet par sommet** (distances exactes au maillage de l'ossature posée, arbres BVH ; position
dans une enveloppe lue sur son gabarit, à `h/2` près comme les contrôles 3 et 8 de la phase 1) :

| # | mesure | exigence |
|---|---|---|
| M1 | partition et bornes des poids | `w_A + w_B = 1` à 10⁻⁹, `0 ≤ w ≤ 1` ; `w = 1` exactement dans les bandes |
| M2 | dégagement au rigide : `min` sur les sites de l'ossature de `d_X(p_q(v))` | `≥ e_min` (§ 2.4) |
| M3 | plafond, partie libre (hors bandes) : `p_q(v)` hors de l'intérieur de l'enveloppe posée de **tout** segment, `T_X(q) E_X` | aucun sommet dedans |
| M4 | plafond extérieur : `p_q(v)`, ramené dans le repère de l'os dominant de `v` (le plus grand poids), est dans le corps de référence de cet os | aucun sommet dehors (à `h/2` près) |
| M5 | auto-intersection de la nappe | **0** paire de triangles non adjacents qui se coupent (test exact triangle / triangle) ; le contact est permis, la traversée non |
| M6 | jeux de la table (§ 5, interdit 1) | à la pose de chaque entrée dont un témoin est sur A ou B : `d_Q(p) − d_P(p) ≥ 2 m` pour tout sommet du côté de la pièce P (règle de partage « moitié chacune », seuil des enveloppes) |

**Verdict.** Pour chaque mesure, on publie la valeur la plus défavorable aux niveaux 2 et 3, la pose et le sommet qui
la réalisent.
- **Convergence** : la valeur la plus défavorable de M2, M3 (profondeur), M4 (profondeur) et M6 ne varie pas de plus de
  `seuil_carte_cm` = 0,25 cm du niveau 2 au niveau 3 (le seuil de la phase 1, non touché).
- **Règle prudente** (celle du § 3.9 de la phase 1, sans marge ajoutée) : une exigence n'est **tenue** que si la valeur
  du niveau 3 **diminuée de la variation 2 → 3** la tient encore ; sinon, elle n'est pas prouvée, et c'est dit.
- **M1 et M5 sont exactes** : une seule violation, à un seul niveau, échoue.
- Pas de niveau 4 dans cette méthode : un échec au niveau 3 est publié, la passe s'arrête, et la suite est une décision.

## 5. Ce qu'elle ne doit jamais faire

1. **Empiéter sur un jeu.** Aucune entrée de la table des dégagements (`degagements.json`) dont un témoin est sur A ou B
   ne perd, par la sous-couche, plus que la part que la règle de partage donne à son côté : M6. La contrainte 1 et la
   liste de la contrainte 2 bis (§ 6) en sont les cas nommés.
2. **Percer une coque.** Les coques ne sont pas dessinées ; elles vivent dans les enveloppes. Hors des bandes, la nappe
   n'entre **jamais** dans une enveloppe posée (M3) : elle ne peut donc rencontrer aucune coque, quelle qu'en soit la
   forme future. Dans les bandes, elle bouge rigidement avec la coque qui la couvre (`w = 1`) : aucun mouvement relatif.
3. **Exposer une pièce.** L'anneau est fermé et ses deux bords sont sous les coques (§ 2.2) ; aucune pièce de l'ossature
   ne s'approche à moins de `e_min` de la nappe (M2), donc aucune ne la traverse ; et la nappe ne se traverse pas
   elle-même (M5), ce qui ouvrirait un passage au pli.

## 6. Les contraintes nommées

Chaque chiffre est **relu** ici dans sa source (commande au § 8), pas recopié d'un message.

### Contrainte 1 — décision de Pepper du 13/12/2026

> *« A1 inclinaison, `paume_thenar` / cuisse ≥ 0,5746 cm (rang 61/338 de la table des dégagements, nature locale,
> cuisse encore D13). Ni la sous-couche ni les enveloppes main/cuisse ne peuvent empiéter sur ce jeu : la marge de
> 0,175 cm ne s'y ajoute pas, elle s'y retranche. »*

**Recoupé** sur `degagements.json` et `degagements_vue.md` (main = `4f6f454`) : 338 entrées ; la paire
`FR2_sq_main_paume_thenar.<c> / D13_thigh.<c>`, `A1_lombaire`, à **0,5746 cm**, nature **locale**, provisoire
(`D13_thigh`), sous l'incertitude du centre de hanche (± 1,59 cm), conditionnelle (B2 abduction 13,0°, B3, B4, B5, C1).
**Une précision de rang** : la vue la porte deux fois, **rang 61 = côté droit** (`inclinaison_droite`, `.R`) et **rang
62 = côté gauche** (`inclinaison_gauche`, `.L`) ; « rang 61 » est juste pour le droit, le gauche (côté calculé) est 62.
Rien d'autre n'a changé (valeur, nature, cuisse D13).

### Contrainte 2 — la marge et le seuil de champ (non touchés)

`marge_fixe_cm = 0,175` (seuil d'appartenance `2 m = 0,35 cm`) et `seuil_champ_p99_cm = 0,25` : lus dans
`fr3d.checks.enveloppes.REGLE`, non modifiés. La sous-couche les **utilise** (étendue : `2 m`, § 1.2 ; jeux : M6 ;
convergence : `seuil_carte_cm`, également 0,25, § 4) ; elle n'en ajoute aucun.

### Contrainte 2 bis — durcissement de Pepper du 13/12/2026 : les jeux contre la cuisse encore D13

La sous-couche **n'est pas dimensionnée** sur les jeux contre `D13_thigh` tant que la cuisse n'est pas finalisée (pièce
provisoire). « Pas dimensionnée » veut dire : **aucune** grandeur de la sous-couche (étendue, bande, résolution, poids)
n'est choisie ou ajustée d'après ces jeux. Ils restent des **interdits** (M6 s'y applique comme ailleurs) ; une violation
sur l'un d'eux est publiée comme telle, et le remède n'est pas de retoucher la sous-couche : c'est une donnée pour la
cuisse finale.

**Recoupée** sur la vue et sur la table (les deux donnent **40 entrées** contre `D13_thigh`) :

| rang (vue) | jeu | paire | module, mouvement | nature |
|---:|---|---|---|---|
| 1-2 | **contact** (`cm = −1,0` dans la table, écrit « contact » par la vue) | `FR2_sq_main_majeur_bout / D13_thigh` | B5, `majeur_mcp_flexion` | à mesurer |
| 5-6 | **0,123 cm** | `FR2_sq_main_annulaire_bout / D13_thigh` | B5, `annulaire_mcp_flexion` | à mesurer |
| 55-56 | **0,5344 cm** | `FR2_sq_main_index_bout / D13_thigh` | B5, `index_mcp_flexion` | à mesurer |
| 61-62 | **0,5746 cm** | `FR2_sq_main_paume_thenar / D13_thigh` | A1, inclinaison | locale |

Tous les autres jeux contre `D13_thigh` sont à **0,9104 cm ou plus** (le suivant : rangs 83-84, C1 abduction,
`D13_thigh / FR2_sq_main_majeur_p3`). Les quatre sont sous l'incertitude du centre de hanche. Rangs et valeurs
conformes à la phrase de Pepper.

**Hors périmètre, recoupé aussi :** les jeux **internes à la main** (deux pièces `FR2_sq_main_*`) — `auriculaire_p2 /
p1` à **0,03 cm** (rangs 3-4) et la série des IPP / IPD à **0,1562** (rangs 7-10) et **0,1671 cm** (rangs 15-22). **Une
précision** : la série ne s'arrête pas à 0,17 cm ; la suivante, `majeur_p2 / p1` (IPP du majeur), est à **0,1995 cm**
(rangs 23-24), puis 0,2647 (MCP). Elles sont toutes hors du périmètre de la sous-couche des quatre zones (main : FR3DV2-30).

### Contrainte 3 — l'enveloppe maximale est un plafond

La sous-couche vit dans l'enveloppe, coques comprises. Écrit point par point, puisque la sous-couche bouge et que
l'enveloppe est définie dans le repère de chaque os :
- **dans les bandes** : la nappe est dans l'enveloppe de son segment, sous la coque, et y reste (poids 1, § 3) ;
- **dans la zone** : la zone est, par définition, la part de la peau que les enveloppes de A et B **laissent** à cause
  de J (§ 1.2) — la sous-couche y occupe ce que la phase 1 a retiré, rien de plus. À chaque pose, elle n'entre dans
  aucune enveloppe posée (M3) et ne sort pas du corps de référence de son os dominant (M4) ;
- **au repos** elle est sur la silhouette, qui est le bord extérieur de toutes les enveloppes (marge de silhouette 0).

### Contrainte 4 — la garde B5 (FR3DV2-31)

Tout artefact qui monte B5 enregistre `parametres.B5` (`fr3d.checks.empreinte_b5`). Le calcul futur (§ 9) monte
l'ossature publiée, donc B5 : son artefact (`fr3d/articulations/sous_couche.json`) **écrira l'empreinte**, et sa scène
entrera dans l'inventaire de la garde (`fr3d/checks/empreinte_b5.py`, `ossature.SCENES`) **dans le commit qui pose
l'artefact** — pas de dérogation (`SANS_EMPREINTE_ATTENDU` est figée et vide). Cette passe n'écrit **aucun** artefact :
aucun ne peut perdre `parametres.B5`.

### Contrainte 5 — secteurs étroits du genou et du coude (décision de Pepper du 13/12/2026)

L'anatomie est validée par Pepper. L'anneau est **très étroit côté rotule et olécrane** et **large au creux** : côté
extension, la peau se tend au lieu de se plier, il n'y a donc pas de sous-couche large. Le genou n'est **pas** traité à
part pour la lecture de l'étendue (§ 9.1 bis : lecture attribuée pour les quatre zones).

> **Contrainte 5 — secteurs étroits du genou et du coude.** Sur les secteurs de la rotule et de l'olécrane, la passe
> Blender mesure **M2 et M3 en flexion maximale** : c'est là que la rotule avance et qu'une pièce peut affleurer.
> Si M2 échoue dans ces secteurs, on en reparle **avant** d'élargir quoi que ce soit. Aucun élargissement décidé par
> une session.

La largeur minimale de ces anneaux, à chaque niveau que porte le cache, est publiée dans
`fr3d/articulations/zones_sous_couche.json` (`largeur_min_par_niveau`) ; chiffres au § 9.1 bis.

## 7. Conséquence arithmétique des constantes (pas une mesure)

Le partage (« moitié chacune », § 1.2 de FR3DV2-24-enveloppes.md) donne à chaque côté d'un jeu `g` la place
`g / 2 − m` pour **tout** ce qui couvre son ossature (coque ou sous-couche). Une sous-couche qui couvre une pièce
rigide demande au moins `e_min` au-dessus d'elle. Elle ne peut donc couvrir un côté d'un jeu que si

    g / 2 − m ≥ e_min      soit      g ≥ 2 (m + e_min) = 2 × (0,175 + 0,21) = 0,77 cm.

Au jeu de la contrainte 1 (`g` = 0,5746 cm), la place d'un côté est 0,5746 / 2 − 0,175 = **0,1123 cm < 0,21** : **aucune
sous-couche ne peut couvrir ni la paume thénar ni la cuisse au témoin de ce jeu** ; c'est un lieu de coque (ou de
pièce nue), jamais de sous-couche. Les trois autres jeux de la contrainte 2 bis sont plus serrés encore (contact, 0,123,
0,5344 cm). Le calcul (§ 9) **vérifie** que ces témoins tombent hors de toute zone (M6 le jugerait sinon) ; un témoin dans
une zone serait une contradiction en tête du rapport. La donnée utile pour la cuisse finale : **0,77 cm** est le jeu
minimal pour qu'une sous-couche puisse y passer d'un côté.

## 8. Sources des grandeurs (aucune prise sur un maillage de style)

| grandeur | valeur | source (lue, pas recopiée, par `fr3d/checks/sous_couche.py`) |
|---|---|---|
| `m` | 0,175 cm | `fr3d.checks.enveloppes.REGLE["marge_fixe_cm"]` |
| seuil d'étendue `2 m` | 0,35 cm | `fr3d.checks.enveloppes.seuil_fixe()` |
| `h`, bande `b`, arête `ℓ` | 0,5 cm | `fr3d.checks.enveloppes.REGLE["h_cm"]` |
| seuil de convergence | 0,25 cm | `fr3d.checks.enveloppes.REGLE["seuil_carte_cm"]` |
| `e_min` | 0,21 cm | `fr3d/articulations/sections_charnieres.json`, `revision2.marge_cm` (silhouette de 1,60 m, règle `marge_depuis_maillage`) |
| zones, paires | — | `fr3d.checks.enveloppes.zones_de_compression()` |
| butées, DDL | — | `fr3d.checks.enveloppes.ddl_depuis_artefacts` (artefacts des modules) |
| jeux, rangs | § 6 | `degagements.json`, ordre de `fr3d.checks.degagement.vue_triee` (celui de la vue) |
| position au repos | — | silhouette de 1,60 m, pose de référence de la phase 1 |

Commande de recoupement des contraintes : `python -m pytest -q tests/test_sous_couche.py` (les jeux, rangs, natures et
la règle sont relus dans la table à chaque exécution).

## 9. Demandes à Pepper (calculs que la méthode appelle — non lancés ici)

1. **L'étendue des zones, sans Blender** : relire dans le cache du balayage de la phase 1 (celui de FR3DV2-32, réassemblé
   en quelques secondes comme `--comparer`) le champ **par paire** `s_AB` des quatre paires gauches, et publier par zone
   l'anneau (nœuds, largeur par secteur, fermeture). Le champ par paire n'est pas dans `enveloppes.json` (qui ne garde que
   le gabarit, la carte et les témoins par paire) : il faut le cache.
2. **La sous-couche et sa preuve, avec Blender** (passe à part) : maillage à `ℓ = h` sur la silhouette, poids
   harmoniques, DQS, mesures M1 à M6 aux niveaux 2 et 3. Coût : à **mesurer** sur une zone (le coude : 1 DDL) avant de
   lancer les autres ; les zones à 3 DDL (aisselle, aine) ont, au niveau 3, le nombre de poses de leur paire en phase 1.
3. **Le budget temps réel** (sommets par zone) : à fixer par Tony sur le chiffre publié par le point 2.

## 9.1 bis Mesure — l'étendue des zones lue dans le cache (2026-12-13)

Branche `fr3dv2-24-etendue-zones`, partie de `origin/main = 3793698`. **Aucun Blender, aucun balayage** : lecture du
cache du balayage de FR3DV2-32 (`env_cache`, 20 090 résultats de tâches), jamais écrit. Module
`fr3d/checks/zones_sous_couche.py` (le chemin du cache est un argument **obligatoire**), artefact
`fr3d/articulations/zones_sous_couche.json`, tests `tests/test_zones_sous_couche.py`. Commande :

    python -m fr3d.checks.zones_sous_couche --cache <…>/env_cache --ecrire --temoin-cuisse
    python -m fr3d.checks.zones_sous_couche --cache <…>/env_cache --niveau 3     # lecture à un autre niveau

`m = 0,175 cm` et le seuil `2 m = 0,35 cm` sont lus dans `REGLE` ; rien n'est modifié.

### Le cache est celui de l'artefact publié — recoupé avant tout chiffre

| recoupement (cache contre `enveloppes.json`) | publié | relu dans le cache |
|---|---:|---:|
| `cuisse.L`, nœuds au niveau 5 (historique de convergence, tous les voisins de la cuisse) | 6 365 | **6 365** |
| gabarit de `tibia.L` (convergé, aucune prudence), nœud pour nœud | 6 712 | **6 712, plages identiques** |
| poses évaluées par niveau des quatre paires (k0 à k3 ou k5) | ex. aine k5 : 2 415 011 | **identiques, les 20 niveaux** |
| témoins par paire (aisselle 15, coude 13, aine 15, genou 10) | 53 | **53, mêmes poses, même ordre** |
| poses de référence des six segments | — | écart max 5·10⁻⁷ (arrondi de l'artefact) |

Les quatre paires réelles du cache sont `bras.L / thorax` (B2, 3 DDL, niveau 3), `avant_bras.L / bras.L` (B3, niveau 3),
`bassin / cuisse.L` (C1, 3 DDL, niveau 5) et `cuisse.L / tibia.L` (C2, niveau 5) : ce sont les niveaux de l'artefact.
Les fonctions de lecture recopient celles de `fr3d/blender/enveloppes.py` (qui importe `bpy`). Le gabarit de `tibia.L`
refait nœud pour nœud prouve qu'elles lisent comme lui.

### Ce qui est mesuré

- **La peau** : les candidats d'un segment (`d_A ≥ 0`, dans la silhouette posée par `q_ref`) à moins de `h` sous la
  surface. **L'anneau** : les nœuds de zone des deux côtés, ramenés au repos dans le repère de l'os du segment
  **distal** (bras, avant-bras, cuisse, tibia). Ils sont lus sur l'axe de sa carte des épaisseurs (§ 5 de
  FR3DV2-24-enveloppes.md) avec les mêmes 16 secteurs et les mêmes noms. `s` est la cote le long de cet axe depuis le
  centre de l'articulation.
- **La fermeture** : `tour_complet` = les 16 secteurs sont occupés. `ferme` = il existe un cycle de bandes, une par
  secteur, dont chacune recouvre celle du secteur voisin (à `2 h` près). Une **coupure axiale** est un vide de plus de
  `2 h` entre deux nœuds consécutifs d'un secteur, le long de l'axe.

### Anomalie en tête : lue à la lettre, la zone n'est pas le complément des enveloppes

Le § 1.2 définit la zone par « dans le **corps de A** et `s_AB < 2 m` ». Or le corps de A de la phase 1 est **toute la
silhouette** posée sur A (§ 1.2 de FR3DV2-24-enveloppes.md). Les candidats de A couvrent donc aussi la chair de B à
portée de A (`D = 16 cm`) : le mollet dans le repère de la cuisse, la paroi du thorax dans celui du bras. Ces points ont
`s_AB < 0` dès le repos. Mesuré (lecture **littérale**) :

| zone | nœuds de zone (A ; B) | dont attribués à l'autre os au repos | dans l'enveloppe **publiée de l'autre** segment |
|---|---|---|---|
| aisselle | bras 7 181 ; thorax 8 646 | 4 370 ; 3 443 | **1 316** (dans E_thorax) ; **537** (dans E_bras) |
| coude | avant-bras 3 901 ; bras 3 916 | 3 105 ; 1 582 | **830** ; **234** |
| aine | bassin 7 759 ; cuisse 6 856 | 3 944 ; 4 578 | 0 ; 0 |
| genou | cuisse 2 550 ; tibia 3 634 | 1 746 ; 2 738 | **716** ; **805** |

Dans trois zones sur quatre, la lecture littérale **revendique des points de peau qu'une enveloppe publiée accorde
déjà à une coque**. C'est le chevauchement que le § 1.2 dit impossible avec `X = 2 m`. Son étendue est alors bornée par
la portée du champ, pas par l'articulation (genou : ±17 cm dans les 16 secteurs). L'affirmation « avec `X = 2 m`, la zone
est exactement le complément des enveloppes » est **réfutée pour cette lecture**. La règle n'est pas retouchée ici : la
lecture à retenir est une **décision** (prise : voir plus bas).

**Lecture attribuée.** On garde en plus la condition que le point soit attribué à A au repos (`d_B − d_A ≥ 0` à
`q_ref`, « un point de chair appartient à l'os le plus proche », § 1.2 de la phase 1). Ni `m` ni le seuil ne changent.
Dans cette lecture, **0 nœud** de zone ne tombe dans une enveloppe publiée, des deux côtés et dans les quatre zones.

### Décision (Pepper, 13/12/2026) : la lecture attribuée est la lecture publiée

**La lecture attribuée devient la lecture publiée**, pour les **quatre** zones, **genou compris**. Elle ajoute une
seule condition, « le point est attribué à A au repos (`d_B − d_A ≥ 0` à la pose de référence) », à la définition du
§ 1.2.

**Raison.** La lecture littérale mesure la **portée du champ** (±17 cm), pas l'articulation. Elle empiète en outre sur
l'enveloppe publiée de l'autre segment dans 3 zones sur 4 :

| aisselle | coude | genou | aine |
|---|---|---|---|
| 1 316 + 537 | 830 + 234 | 716 + 805 | 0 |

**La lecture littérale reste dans l'artefact, comme diagnostic seulement.** Elle y est marquée `diagnostic: true` ;
l'artefact porte `lecture_publiee: "attribuee"`.

La règle porte la décision : `LECTURE_PUBLIEE = "attribuee"` et `DECISION_LECTURE` dans
`fr3d/checks/zones_sous_couche.py`. `tests/test_zones_sous_couche.py` (`DecisionDeLecture`) la fige : il échoue, en
citant cette décision, si la lecture littérale redevient la lecture publiée ou si le marquage diagnostic disparaît.

### Largeur minimale des zones étroites, à chaque niveau (contrainte 5, § 6)

Lecture publiée, niveaux du cache depuis 2 (le coude n'a que les niveaux 0 à 3), lus par
`largeurs_par_niveau` (`cache.minima(cle, s, k)`). La largeur est axiale, en cm (étendue totale du secteur).

| zone | niveau | poses évaluées | largeur min | secteur (nœuds) | 2ᵉ plus étroit |
|---|---:|---:|---:|---|---|
| genou | 2 | 27 | **0,562 cm** | s3 médial-avant (4) | s13 latéral-avant, 0,600 cm (6) |
| genou | 3 | 51 | **0,562 cm** | s3 médial-avant (4) | s13 latéral-avant, 0,600 cm (6) |
| genou | 4 | 99 | **0,562 cm** | s3 médial-avant (4) | s13 latéral-avant, 0,600 cm (6) |
| genou | 5 | 195 | **0,562 cm** | s3 médial-avant (4) | s13 latéral-avant, 0,600 cm (6) |
| coude | 2 | 31 | **0,845 cm** | s12 latéral (9) | s11 latéral-arrière, 0,963 cm (6) |
| coude | 3 | 59 | **0,845 cm** | s12 latéral (9) | s11 latéral-arrière, 0,963 cm (6) |

Les chiffres du niveau publié sont **recoupés, pas recopiés** : ils sont égaux à ceux donnés par Pepper (genou s3
0,562 et s13 0,600 ; coude s12 0,845 et s11 0,963). **La largeur minimale ne bouge à aucun niveau.** Les poses
ajoutées de niveau en niveau (C2 et B3 : 1 DDL) ne changent ni le secteur le plus étroit ni sa largeur.

**À noter pour la contrainte 5.** Les secteurs **les plus étroits** sont les **flancs** de la rotule (médial-avant s3,
latéral-avant s13) et le côté **latéral** du coude (s11, s12). Ils ne sont pas pile dans l'axe de la rotule ou de
l'olécrane. Dans l'axe, la largeur est de 8,8 cm au genou (s0, avant) et de 7,4 à 8,9 cm au coude (s7 à s9, arrière).
La passe Blender devrait donc mesurer M2 et M3 sur les deux groupes de secteurs. C'est une observation, pas une
décision.

### Les anneaux (lecture publiée : attribuée)

| zone | nœuds (A ; B) | 16 secteurs occupés | cycle fermé | bande du pli fermée | côté étroit (largeur du pli) | côté large |
|---|---|---|---|---|---|---|
| aisselle | bras 2 811 ; thorax 5 203 | oui | oui | non | médial 3 et 4 : 3,8 et 0,0 cm (îlots, coupures multiples) | médial-avant 2 : 61,5 cm ; latéral 11 à 14 : 16 à 18 cm |
| coude | avant-bras 796 ; bras 2 334 | oui | oui | non | latéral 10 à 12 : **0,6 à 1,0 cm** (6 à 36 nœuds) | avant 0 à 3 : 10 à 29 cm |
| aine | bassin 3 815 ; cuisse 2 278 | oui | oui | **oui** | médial-arrière 6 : 8,0 cm | avant / latéral / arrière : 26 à 29 cm |
| genou | cuisse 804 ; tibia 896 | oui | oui | **oui** | médial-avant 3 et latéral-avant 13 : **0,6 cm** (4 à 6 nœuds) | arrière 7 à 9 : 29 à 31 cm |

La forme attendue au § 1.2 est **confirmée** pour le genou et le coude : large au creux (creux poplité, pli du coude),
presque nulle côté rotule ou olécrane, mais présente dans les 16 secteurs. L'aine est large tout autour (C1 à 3 DDL).
Aucun **secteur vide** dans aucune zone, aucune des deux lectures. Le détail par secteur (bande, largeur, coupures, noms)
est dans l'artefact.

### Ce qui reste incertain (dit, pas réglé)

1. **La lecture du « corps de A »** : **tranchée** le 13/12 par Pepper (ci-dessus). La lecture publiée est
   l'attribuée ; la littérale est un diagnostic.
2. **Les îlots** : même dans la lecture attribuée, des nœuds loin de l'articulation (aisselle jusqu'à `s` = 39 cm ;
   coude jusqu'à 30 cm, au-delà du poignet) sont séparés de la bande du pli par des coupures axiales. L'attribution ne
   compare que A et B ; un point plus proche d'un **troisième** segment (main, bassin) y reste. Le « cycle fermé »
   peut passer par ces îlots. C'est pourquoi la « bande du pli » (celle qui contient `s = 0`, sinon la plus proche) est
   publiée à part. Ce choix est **indicatif** : dans les secteurs médiaux de l'aisselle, elle tombe sur un îlot de
   largeur nulle et la bande vraie n'est pas identifiable par cette règle.
3. **La largeur est axiale**, en cm le long de l'axe du segment distal, pas géodésique sur la peau. Pour l'aisselle,
   l'axe du bras décrit mal le côté thorax (la zone y descend sur la paroi).
4. **La peau** est une couche de nœuds (profondeur `< h`) : la résolution est celle du gabarit (± `h/2`).
5. **L'aine sans chevauchement même en lecture littérale** (0 nœud dans l'autre enveloppe) : mesuré, non expliqué
   dans cette passe. Le gabarit publié de `cuisse.L` est retaillé par la règle prudente et les poses de la table (§ 7.9
   de FR3DV2-24-enveloppes.md) ; c'est une piste, pas une preuve.
6. **Côté droit** : non lu (miroir par X = 0, comme les enveloppes).
7. **Les témoins des contraintes 1 et 2 bis** (§ 7) : confrontés aux zones au § 9.2 (FR3DV2-37).

## 9.2 Mesure — les témoins de la table confrontés aux zones (FR3DV2-37, 2026-12-13)

Branche `fr3dv2-37-temoins-zones`, partie de `fr3dv2-24-etendue-zones` (PR #38, non fusionnée : le lecteur du § 9.1 bis
y vit). **Aucun Blender, aucun balayage, aucune pose recalculée** : lecture du même cache (`env_cache` de FR3DV2-32),
jamais écrit ; `enveloppes.json` et `degagements.json` non touchés. Lecture **attribuée** ; `m` = 0,175 cm et le seuil
0,35 cm lus dans `REGLE`, non modifiés. Module `fr3d/checks/temoins_dans_zones.py` (`--cache` obligatoire, sans valeur
par défaut), artefact `fr3d/articulations/temoins_dans_zones.json`, tests `tests/test_temoins_dans_zones.py`.

    python -m fr3d.checks.temoins_dans_zones --cache <…>/env_cache --ecrire

### Le cache est le bon — recoupé avant tout chiffre

`zones_sous_couche.recouper` refait : poses évaluées des quatre paires identiques aux 20 niveaux (aine k5 : 2 415 011),
53 témoins par paire identiques, gabarit de `tibia.L` 6 712 = 6 712 nœud pour nœud, **`cuisse.L` au niveau 5 : 6 365
publiés = 6 365 relus**. En plus, les huit côtés de zone relus sont égaux, **plage pour plage**, à
`zones_sous_couche.json` publié (aisselle 2 811 + 5 203, coude 796 + 2 334, aine 3 815 + 2 278, genou 804 + 896).
Recoupement réussi.

### Ce que veut dire « un témoin tombe dans la zone »

Un témoin de la table est sur l'**ossature** (repère de l'os au repos, recoupé : le témoin `paume_thenar` de la
contrainte 1 est sur la pièce B5 à 6·10⁻⁵ cm) ; la zone est une couche de **peau**. Le témoin `D13_thigh` de la
contrainte 1 est à **4,0 cm sous la peau**. On lit donc la peau **au-dessus** du témoin, de deux façons, et le témoin
est **dedans** si l'une des deux l'est (prudence : un faux « dedans » coûte une pose mesurée de plus, un faux « dehors »
coûte un jeu non vérifié) :
1. le long de la normale publiée du témoin, première profondeur < `h` dans la silhouette posée par `q_ref` ;
2. le nœud de peau le plus proche du témoin.

Marge signée à la frontière, en cm, à `h` près : positive dedans (distance au plus proche nœud de peau hors zone),
négative dehors (moins la distance au plus proche nœud de zone). Secteur : celui de l'anneau du § 9.1 bis.

### Les témoins nommés

| témoin | jeu | côté main | côté cuisse (`cuisse.L`) |
|---|---:|---|---|
| contrainte 1 et 2 bis : `paume_thenar` (rangs 61-62) | 0,5746 | `doigts.L` : hors des quatre paires, **dehors** | mesuré ; **dehors**, à **9,78 cm** de l'aine (s14 latéral-avant ; au plus proche : −9,73, s13) ; genou −13,5 cm |
| 2 bis : `index_bout` (55-56) | 0,5344 | `doigts.L` : **dehors** | estimé ; **dehors**, à **2,19 cm** de l'aine (s12 latéral ; au plus proche : −4,03) |
| 2 bis : `annulaire_bout` (5-6) | 0,123 | `doigts.L` : **dehors** | estimé ; **dehors**, à **3,36 cm** de l'aine (s13 latéral-avant ; au plus proche : −5,10) |
| 2 bis : `majeur_bout` (1-2) | contact | `doigts.L` : **dehors** | estimé ; **DEDANS l'aine, s12 latéral, marge +1,24 cm** le long de la normale ; **dehors** au plus proche (−4,85, s10) |

Aucun témoin nommé ne tombe dans le coude, l'aisselle ou le genou ; le genou est à plus de 13 cm de tous.

**En tête (§ 7) : `majeur_bout` / `D13_thigh` est dans l'aine, par estimation.** Par la règle (prudence), il met M6
au verdict.

**Décision 1 (Pepper, 13/12/2026) : il reste dans la passe, et il sera mesuré.**

> « On ne le sort pas de la passe. Une valeur estimée qui tombe à +1,24 cm dedans, c'est justement ce qu'il faut
> mesurer. Ajoute-le comme témoin mesuré, avec ses quelques poses, dans la phase aine. Il reste marqué “estimé” dans
> le rapport jusqu'à la mesure. Si la mesure le confirme dedans, il devient une contrainte nommée, et on revient vers
> Pepper avant de toucher au plan de l'aine. »

Ce que ça change, écrit dans la règle (`REGLE_A_MESURER`, `PREALABLE_B5`, `PORTE_A_MESURER` de
`fr3d/checks/temoins_dans_zones.py`) et dans l'artefact :
- **Liste des témoins à mesurer** (`temoins_a_mesurer`). `majeur_bout` y entre avec le statut **`estime`** et son
  chiffre actuel :
  - le long de la normale : **+1,24 cm, secteur 12 (latéral) de l'aine** ;
  - au nœud de peau le plus proche : **−4,85 cm**.

  Sa pose est celle de la table : MCP du majeur à la butée, 90,688° ; la course est « à mesurer » dans la table.
- **Statut visible jusqu'à la mesure.** Le statut `estime` est porté par le témoin nommé (`statut`), par la liste et
  par le verdict (`verdict_m6`, champ `statut`). Il n'est jamais fondu dans un résultat. La phase aine le porte en
  `poses_hors_grille`.
- **Préalable de la phase aine : poser B5 dans la scène.** La pose est une flexion MCP du majeur. Elle ne fait pas
  bouger la hanche et sort du modèle des DDL : elle **ne peut pas** être glissée dans la grille des autres poses. La
  mesurer demande de poser B5 dans la scène de la phase. Conséquences :
  - l'ossature montée comprend B5, donc la **garde d'empreinte** (contrainte 4, FR3DV2-31) s'applique à l'artefact de
    cette phase ;
  - cet artefact doit écrire **`parametres.B5`** ;
  - sa scène entre dans l'inventaire de la garde dans le commit qui pose l'artefact (`SANS_EMPREINTE_ATTENDU` reste
    vide).

  C'est la raison pour laquelle cette pose est à part.
- **Porte nommée.** Si la mesure confirme « dedans », la passe **s'arrête sur l'aine** et le témoin devient une
  contrainte nommée. On revient vers Pepper avant tout ajustement du plan de l'aine : aucun élargissement, aucun
  déplacement de témoin. La contrainte 2 bis tient toujours : une violation est une donnée pour la cuisse finale, pas
  une raison de retoucher la sous-couche.

**Pourquoi « estimé ».** Les témoins B5 sont « à mesurer » dans la table (dette de la PR B) : pas de point. Le témoin
côté cuisse est estimé ainsi : la pièce du bout du doigt posée par B5 (bras au repos) ; son sommet le plus proche de
l'ossature de la cuisse (champ `d_A` du cache) ; ce sommet projeté sur l'ossature le long du gradient, qui sert aussi
de normale. Contrôle de l'estimation : la distance lue du bout à l'ossature de la cuisse vaut −0,068 cm pour le majeur
(table : contact), 0,154 pour l'annulaire (table : 0,123), 0,543 pour l'index (table : 0,5344).

### Les poses que la passe ajoute à la grille (côté gauche ; le droit est leur miroir)

**Décision 2 (Pepper, 13/12/2026) : la condition est géométrique.**

> « Une exclusion ne se justifie que par la géométrie, avec la butée comme preuve, jamais par la difficulté. Le jeu de
> 0,42 cm dans l'aisselle est à mesurer, pas à éviter. »

La condition du § 4 n'est **pas** « la pose ne fait bouger que J » au sens des DDL actionnés. C'est **« la position
relative des deux segments ne dépend que de J »**. Elle est encodée par `position_relative_ne_depend_que_de_J`
(`DECISION_POSITION_RELATIVE`) : J est actionné, et aucun DDL du **chemin d'os entre A et B** autre que J ne l'est.
- Un DDL **hors** du chemin ne change pas `T_AB` : la pose est **incluse**. Exemple : le coude pour l'aisselle.
- Un DDL **du** chemin hors de J change la position relative sans J : la pose **reste dehors**.
- Pour les quatre zones, le chemin A–B ne compte qu'une articulation (`ddl_chemin` = `ddl_J`). Le second cas y est
  donc vide ; le test le fige sur la paire bras / bassin de la zone `bras_hanche` (J = A1, B2 sur le chemin).

Entrée dont un témoin est sur A ou B (os du témoin, ou os des pièces de la paire si « à mesurer ») **et** qui remplit
cette condition. Recoupé sur la table : B2 70 entrées → 14 poses (7 par côté), B3 24 → 6, C1 22 → 12, C2 6 → 4.
L'artefact publie la pose complète (`q`) et sa part sur J (`q_J`). Pour la sous-couche, seule `q_J` compte ; pour le
jeu, la pose complète, puisque les pièces portées hors de A et B bougent avec les autres DDL.

| zone | poses (q_J distinctes) | poses ajoutées (pose complète) | jeu le plus serré, témoin dans la zone |
|---|---:|---|---|
| aisselle | 8 (8) | B2 abduction 181,969°, extension 52,031°, flexion 181,969° ; **rotation externe 91,969° et interne 61,969°, coude à 90°** ; abduction + rotation externe et flexion + rotation interne, coude à 90° ; abduction 13° avec A1 inclinaison 37° (entrée de A1) | **0,4228 et 0,4236 cm**, `D13_upper_arm / D13_chest`, rotations externe et interne : **les plus serrés de la zone**, témoin dedans |
| coude | 15 (3) | B3 flexion 145° (seule, et avec B4 pronation 81,938°), hyperextension 1° ; B3 à 90° avec les 4 poses B2 coude à 90° et les 8 poses B4 | 0,4095 cm, `D13_forearm / D13_upper_arm` à 145° : témoin `D13_upper_arm` dedans (+1,40 cm, s15 avant) |
| aine | 6 (6) | C1 flexion 121,406°, extension 20,625°, abduction 45,938°, adduction 9° ; **rotations externe 45,938° et interne 35,906°, genou à 90°** | 0,9104 cm (abduction, `D13_thigh / FR2_sq_main_majeur_p3`) ; témoins « à mesurer » → M6 par prudence |
| genou | 4 (3) | C2 flexion 141°, extension 0,5° ; C2 à 90° avec les rotations C1 | 1,1068 cm ; témoins « à mesurer » → M6 par prudence |

**Ce que la lecture ajoute, au-delà des rotations d'épaule** (conséquence de la règle, pas un choix de cette session) :
- **Coude : 12 poses B2 et B4 faites coude à 90°.** Leur `q_J` est la même (B3 à 90°). Pour la sous-couche du coude,
  c'est **une seule** pose de grille de plus. M6 se lit à chacune, car le jeu dépend de la pose complète.
- **Aine et genou : les deux rotations de hanche, genou à 90°.**
  - Pour l'aine, le genou est hors du chemin bassin–cuisse.
  - Pour le genou, J = C2 est à 90° et C1 est hors du chemin cuisse–tibia : elles entrent aussi.
- **Aisselle : l'entrée A1 inclinaison gauche (bras en abduction 13°).** A1 est hors du chemin thorax–bras.

**Restent hors de la passe**, toutes pour « J non actionné » (la position relative est celle du repos) :
- **18 entrées ont un témoin dedans** (`temoins_dedans_hors_passe`). Leurs jeux vont de **4,16 cm** à plus : A1, A4,
  B2 contre la hanche, etc. Aucune n'est exclue parce qu'un autre DDL du chemin bougerait.
- **34 entrées ont un témoin sans position** (`temoins_sans_position_hors_passe`), dont les trois B5 nommées.
  `majeur_bout` est pris par la décision 1, en pose hors grille de la phase aine.

### La règle, figée

`m6_au_verdict` : un témoin **dedans** met son entrée dans M6 au verdict ; un témoin **dehors** ne l'y met pas ; un
témoin **sans position** l'y met par prudence. `tests/test_temoins_dans_zones.py` fige :
- la règle M6 (`RegleM6`) ;
- la lecture « position relative » (`PositionRelative`), sur la cinématique réelle : un DDL hors du chemin n'exclut
  pas, un DDL du chemin hors de J exclut, et les rotations d'épaule à 0,4228 et 0,4236 cm sont dans l'aisselle ;
- le témoin à mesurer (`TemoinsAMesurer`) : statut `estime`, chiffre, préalable B5, porte, statut au verdict.

Avec le cache, l'artefact est refait et doit lui être égal.

### Ce qui reste incertain (dit, pas réglé)

1. **`majeur_bout` est à la frontière, et estimé** : dedans le long de la normale estimée (+1,24 cm), dehors au plus
   proche (−4,85 cm). La normale estimée monte (composante z 0,68) et la marche jusqu'à la peau fait 6,5 cm, dans la
   région où l'aine descend sur le flanc latéral. Il sera **mesuré** dans la phase aine (décision 1, préalable B5).
2. **Les témoins C1, C2 et B5 n'ont pas de point** dans la table : leur appartenance à A ou B est lue sur l'os des
   pièces, leur « dedans » est inconnu. Ils sont mis dans M6 par prudence.
3. **« Dedans » est une lecture de la peau au-dessus du témoin**, à `h` près. Ce n'est pas une mesure de la place qu'y
   prendrait la sous-couche. M6 est la mesure.
4. **Côté droit** : non lu (miroir).
5. **Lecture de la condition du § 4** : tranchée (décision 2, « position relative »). Reste dit : elle ajoute 12
   poses au coude (une seule `q_J`), et les rotations de hanche genou à 90° à l'aine et au genou. C'est le coût M6 de
   la lecture, pas une exclusion.

## 9.3 Mesure — passe Blender, phase 0 : le pilote du coude (2026-12-13)

Branche `fr3dv2-24-pilote-coude`, partie de `e288e07` (`main` + #40 reposée par #41). **Une seule zone : le coude
gauche.** Le pilote existe pour deux chiffres : le **coût par pose** et le **coût du maillage**. Il ne prouve rien
d'autre que le coude. Code de la passe (une zone = un paramètre `--zone`, réutilisable tel quel pour le genou, l'aine et
l'aisselle) :

- `fr3d/checks/sous_couche_passe.py` (numpy seul) : poses de la passe, complétion des poses de grille, Laplacien
  cotangent, bascules de Delaunay, poids harmoniques, DQS, secteurs, extrapolation ;
- `fr3d/blender/sous_couche.py` (Blender) : `prep` (scène, maillage, poids) et `travail` (mesures par pose) ;
- `fr3d/blender/sous_couche_lancer.py` : lanceur (8 processus au plus, priorité BelowNormal, registre
  `lots/<étape>_processus.json` de FR3DV2-36, journaux par processus), assemblage de
  `fr3d/articulations/sous_couche_coude.json` ;
- tests `tests/test_sous_couche_passe.py`.

    python fr3d/blender/sous_couche_lancer.py --zone coude.L --sortie <dossier> --env-cache <env_cache de FR3DV2-32> \
        --refs C:/Sessions/_refs/fr3dv2-dummy13 --bundle <human_base_meshes_bundle.blend> --processus 8 --ecrire

Aucun autre artefact modifié (`enveloppes.json`, `degagements.json`, scènes, zones et témoins : lus seulement). Le cache
de la phase 1 est lu, jamais écrit ; le bundle est vérifié contre son sha256.

### Ce qui a été construit

- **Maillage** : la silhouette remaillée par voxels au pas `ℓ = h = 0,5 cm` (corps entier, 84 030 sommets), chaque
  sommet reposé sur la silhouette (plus proche point ; écart moyen 0,009 cm). Étiquette de chaque sommet = celle du nœud
  de peau le plus proche, lecture attribuée relue dans le cache et **recoupée plage pour plage** contre
  `zones_sous_couche.json` (796 + 2 334 nœuds). Bandes : chair de A ou de B hors zone, à moins de `b = h` du bord de la
  zone (géodésique le long des arêtes, depuis le milieu des arêtes du bord). Triangulation rendue de Delaunay par
  bascules d'arêtes (sommets inchangés ; 1 029 bascules, 0 arête non Delaunay après) : sans elles, les triangles minces
  du remaillage reposé donnaient des poids cotangents négatifs et `w_A` sortait de [0 ; 1] (−1,35·10⁻⁴, M1 aurait
  échoué pour une raison de maillage, pas de règle).
- **Nappe** : **2 438 sommets** (zone 2 067, bande avant-bras 95, bande bras 276), 4 460 triangles, arêtes
  0,02 à 0,82 cm (médiane 0,48).
- **Poids** : `w = 1` dans les bandes, harmonique dans la zone (gradient conjugué, résidu 1,6·10⁻¹³), `w_B = 1 − w_A`.
  **DQS.**
- **Poses : 105** = grille de la paire `avant_bras.L / bras.L` lue dans le cache, 31 au niveau 2 et 59 au niveau 3
  (chaque niveau compte toutes ses poses, comme le plan), et les 15 poses de la table (`temoins_dans_zones.json`),
  `q` tel que publié ; plus la pose de référence, en contrôle. Pose de grille : B3 tel que publié, le reste du corps à
  la pose de référence (la position relative A–B ne dépend que de J) ; pose de la table : telle quelle (pose complète,
  autres DDL à 0, comme la table).

### Anomalies en tête

1. **La zone publiée contient de la chair d'un troisième segment.** Dans la boîte du coude, 5 079 sommets tombent dans
   la zone (lecture attribuée). **3 012** ont pour os le plus proche, parmi tous les sites, un troisième segment :
   - thorax 1 568, lombaires 468, bassin 368, cuisse 72 : la paroi du tronc, attribuée au bras parce que l'attribution
     ne compare que A et B ;
   - main 210, doigts 306, radius 20 : les îlots au-delà du poignet (§ 9.1 bis, incertain 2).

   **Choix de cette passe, à trancher par Pepper** : seule la chair dont l'os le plus proche est A ou B est maillée
   (2 067 sommets). C'est la règle « un point de chair appartient à l'os le plus proche », appliquée à tous les sites. Le
   reste est compté, non maillé ; dans la lecture publiée, il n'est couvert ni par une coque ni par la sous-couche.
2. **La nappe n'est pas un seul anneau.** Trois composantes :
   - le **manchon** (1 283 sommets) : les 16 secteurs, les deux bandes ;
   - deux **plaques** sur la face avant du bras (1 029 et 126 sommets), tenues par la seule bande du bras. Elles sont
     donc rigides avec le bras (`w_A = 0` partout).

   Topologie totale : χ = 0, 5 bords.
3. **Ossature hors de la silhouette à la pose de référence** (§ 2.4) : 31 sommets (21 dans la bande du bras) sont à
   moins de `e_min` de `bras.L`, jusqu'à **−0,23 cm** (dedans). C'est l'humérus de Dummy 13 (pièce provisoire), pas la
   sous-couche.

### Contrainte 5 — secteurs étroits, flexion maximale admissible (145°, niveaux 2 et 3)

| secteur | sommets (libres) | M2 min | M3 (sommets libres dans une enveloppe posée) |
|---|---:|---:|---:|
| s12 latéral (olécrane) | 26 (11) | **2,817 cm** ≥ 0,21 | **0** |
| s11 latéral-arrière | 27 (14) | **2,361 cm** ≥ 0,21 | **0** |

Identique aux deux niveaux. **Contrainte 5 tenue : M2 et M3 passent aux secteurs étroits.** M2 est recoupé par une
seconde voie, indépendante des arbres BVH (champs trilinéaires du cache, même pose, même DQS) : 2,32 cm (s11, `bras.L`)
et 2,82 cm (s12, `avant_bras.L`).

### M1 à M6 (valeur la plus défavorable, niveaux 2 → 3)

| | niveau 2 | niveau 3 | où | tenu |
|---|---|---|---|---|
| M1 | écart 0, w ∈ [0 ; 1], bandes à 1 | idem | — | **oui** |
| M2 | −0,741 cm (77,2°, sommet 1561, `avant_bras.L`) | −0,754 cm (95,5°, sommet 1536) | pli antérieur du manchon (secteur 0) | **non** |
| M3 | 115 sommets, 1,5 cm dans `avant_bras.L` (145°) | idem | pli antérieur | **non** |
| M4 | 218 sommets dehors, −2,41 cm (145°) | idem | manchon seulement | **non** |
| M5 | 308 paires (145°) | idem | pli | **non** |
| M6 (entrée au verdict, `D13_forearm / D13_upper_arm`, 0,4095 cm à 145°) | côté avant-bras 0,309 cm < 0,35 ; côté bras −5,76 | — | — | **non** |

Variation 2 → 3 : M2 −0,013 cm, M3 et M4 0. **Convergence au sens du § 4 : oui** (≤ 0,25 cm). Règle prudente : M2 non
prouvé. **Verdict (§ 4) : échec au niveau 3, publié ; la passe s'arrête ici, la suite est une décision.**

Lecture des échecs, mesurée par composante :
- **Manchon.** Le pli antérieur du manchon passe dans l'ossature de l'avant-bras dès les flexions moyennes, et s'y
  enfonce jusqu'à 145° : M2, M3, M4, M5. C'est l'écrasement du pli, que le skinning seul (sans correctif ni
  collision, § 3) ne sait pas empêcher.
- **Plaques avant du bras.** Elles sont rigides avec le bras.
  - Grille : elles ne touchent l'ossature qu'à 145° (−0,19 cm).
  - Table : à la rotation interne d'épaule (coude à 90°, abduction 0 comme dans la table), elles entrent dans le
    thorax (M2 −1,76 cm).
- **M6, lu à la lettre** (« tout sommet du côté de P ») : il compte des sommets loin du témoin, jusqu'à −14,5 cm sur
  `D13_upper_arm / D13_chest`. La lecture locale (sommets proches du témoin) serait une décision.

### Coûts (mesurés, séparés)

| | mur | CPU |
|---|---:|---:|
| scène (ossature, silhouette ; fixe par passe) | 19,8 s | 24,5 s |
| **maillage** (remaillage du corps 1,6 s compris, étiquettes, bandes, Delaunay, poids) | **3,3 s** | **5,1 s** |
| chargement d'un processus de mesure (fixe par processus) | ≈ 0,9 s | ≈ 1,3 s |
| **par pose** (DQS + M1 à M6), 2 438 sommets, moyenne de 105 poses | 0,210 s | **0,221 s** (médiane 0,188, max 0,563) |

Le CPU par pose se répartit ainsi : M2 0,186 s, M5 0,020, M4 0,005, M6 0,004, DQS 0,003, M3 0,002. Soit 91 µs par
sommet. L'horloge CPU de Windows a un grain de 15,6 ms ; c'est la moyenne de 105 poses qui compte.

**Durée extrapolée à 8 processus** (poses × coût par pose ÷ 8, hors frais fixes ≈ 30 s). Deux lectures :
- coût du coude tel quel ;
- coût proportionnel aux sommets. Les sommets sont estimés par le rapport des nœuds de zone de `zones_sous_couche.json`,
  sans maillage construit : ce n'est pas une mesure.

| zone | poses | au coût du coude | à l'échelle des sommets (estimés) |
|---|---:|---:|---:|
| coude | 105 | 2,9 s | 2,9 s (2 438) |
| genou | 82 | 2,3 s | 1,2 s (≈ 1 324) |
| aine | 45 961 | 21 min | 41 min (≈ 4 746) |
| aisselle | 339 354 | 2 h 36 | **6 h 40** (≈ 6 242) |

À l'échelle des sommets, l'aisselle dépasse la limite d'une session (165 min). Elle demande environ trois sessions, ou
moins de poses.

### Processus

- `prep` : 1 processus.
- `travail` : 8 processus, BelowNormal, chacun inscrit au registre avant d'avoir fini, tous « fini », code 0.
- Après chaque étape, le lanceur cherche chaque PID du registre (`tasklist`) : **aucun ne survit** (champ
  `pid_encore_vivants_apres` = [] dans l'artefact).
- Aucun autre Blender sur le serveur pendant la passe.

Deux essais ont échoué avant la passe publiée, et leurs journaux sont gardés dans le dossier de session : une enveloppe
sans nœud intérieur (`main.L`, surfacique : M3 ne la teste pas, c'est dit dans chaque pose), et le découpage d'un nom
d'entrée de la table.

### Garde B5 (contrainte 4)

La scène monte B5 (`enveloppes.site_scene`). L'artefact écrit `parametres.B5` (`empreinte_b5()`). Il entre sous la
garde **dans ce commit** : `empreinte_b5.PASSES_SOUS_COUCHE`, contrôlée par `build.py` (« sous-couche : empreinte B5 des
artefacts de la passe Blender »). `SANS_EMPREINTE_ATTENDU` reste vide.

## 9.4 Mesure — passe 2 du coude : l'humérus D13, la chair du troisième segment, les trois morceaux (2026-12-13)

Branche `fr3dv2-24-coude-humerus`, partie de `3ac552e` (phase 0). Artefact `fr3d/articulations/sous_couche_coude_p2.json`
(`sous_couche_coude.json` de la phase 0 n'est pas réécrit). Code :

- `fr3d/blender/sous_couche.py` : option `--avec-troisieme-segment` (prep, diagnostic) ; chaque pose écrit en plus
  toutes les paires de M5 et M6 par sommet (pour les mesures par composante) ;
- `fr3d/blender/sous_couche_lancer.py` : transmet l'option, et refuse `--ecrire` avec elle ;
- `fr3d/checks/sous_couche_attribution.py` (numpy, testé) : distance signée exacte **pièce par pièce** ;
- `fr3d/blender/sous_couche_p2.py` (sans Blender) : relit les deux passes et écrit l'artefact.

Deux passes de 105 poses (+ la référence), 8 processus BelowNormal, registres `lots/prep_processus.json` et
`lots/travail_processus.json`, **aucun PID vivant après** (vérifié par le lanceur, écrit dans l'artefact) :
1. la **repasse** (maillage publié) redonne la phase 0 **bit pour bit** (`mesures`, `contrainte_5`, `reference`,
   `par_composante` égaux) ;
2. la **variante** où la chair d'un troisième segment est maillée (5 445 sommets).

### Décision 1 — l'humérus : la correction n'est PAS appliquée (porte de blast radius)

**Les 31 sommets, pièce par pièce** (pose de référence) :

| pièce | os qui la porte | sommets sous e_min | dont bande | dont dedans (M2 < 0) | M2 min |
|---|---|---:|---:|---:|---:|
| `D13_upper_arm.L` (humérus D13) | bras.L | **10** | 7 | 5 | **−0,2296 cm** |
| `FR2_sq_coude_joue_mediale.L` (joue médiale de B3) | bras.L | **21** | 14 | 4 | −0,0961 cm |

« 31 sommets de l'humérus » est donc 10 sommets de l'humérus D13 et 21 de la joue médiale du module de coude. La
joue est une pièce de module : la bouger serait une géométrie de module, hors de cette passe.

**Blast radius, si l'humérus D13 bouge : il faut un rebalayage.** La pièce entre dans :
- le **cache de la phase 1** : champs du site `bras.L` (et `bras.R`, miroir) à `h` et à `h_affinage` (`bras.L` EST le
  segment d'affinage), points d'admissibilité, exclusions au repos ;
- les artefacts versionnés suivants (entre parenthèses, les occurrences de `D13_upper_arm`, côtés L et R, comptées
  par l'artefact p2) : `enveloppes.json` (1 085), `degagements.json` (316), `temoins_dans_zones.json` (130),
  `mesures_b2_b4.json` (200), `mesures_repos_bras.json` (8), `mesures_a1_a4.json` (8), `planches_passe10.json` (2),
  `enveloppes_main_doigts_arret.json` (2), `sous_couche_coude.json` (38) ;
- `zones_sous_couche.json` (0 occurrence) : il en dépend par les minima relus dans le cache.

Ils deviendraient tous faux. Je m'arrête donc là pour la correction (le rebalayage est une décision de Pepper).

**Garde d'empreinte (B5).** Aucun paramètre de B5 ne change si l'humérus bouge. L'humérus D13 est posé par
`fr3d/exploration/dummy13.placements` (`siege_cuvette` à l'épaule, sans étirement) et coupé par
`scene_epaule_poignet.preparer_coupes`. **Aucun artefact n'enregistre sa géométrie** :
- `parametres.B5` et `empreintes_charnieres` / `ossature_main` ne couvrent que les pièces de B5 (la main) ;
- `bundle_sha256` ne couvre que la silhouette ;
- `cache.json` liste les noms des pièces D13, pas leur forme.

Un déplacement de l'humérus serait **silencieux** pour le build : tous les artefacts ci-dessus resteraient « à jour ».
C'est une dette, nommée au § 10.

**Ce que la correction aurait pu rapporter, mesuré à sa borne.** Retirer `D13_upper_arm.L` de l'équation est la
correction maximale de l'humérus. On recalcule pièce par pièce les sommets sous e_min, aux 105 poses :

| | M2 publié | M2 sans l'humérus D13 | M2 sans aucune pièce D13 |
|---|---:|---:|---:|
| pose de référence | −0,2296 (humérus) | −0,0961 (joue médiale ; 21 sommets restent sous e_min) | −0,0961 |
| grille, niveaux 2 et 3 | −0,7544 (`k3_00049`, 95,5°) | **−0,7544** (même pose, même sommet) | −0,7544 |
| toutes poses | −1,7639 (`table_002`) | −1,7940 (profondeur pièce par pièce) | −0,7544 |

**L'humérus ne porte pas le pire cas.** M2 reste sous 0,21 cm quelle que soit la correction de l'humérus. La règle du
brief s'applique : **arrêt**, retour avec le diagnostic par morceau.

### Attribution de la pénétration : os, chair, plaque

Les trois causes, définies ainsi :
- **os** : l'ossature sort déjà de la silhouette à la référence ;
- **chair** : un sommet libre à la référence est enfoncé par la déformation (poids, DQS) ;
- **plaque** : une composante rigide est enfoncée par un autre segment.

| pire cas | pose | sommet | pièce qui pénètre | M2 | à la référence, ce sommet | cause |
|---|---|---|---|---:|---:|---|
| manchon, grille | `k3_00049` (B3 95,5°) | 1536, zone, w_A = 0,096 | `FR2_sq_coude_fut_avant_bras.L` (avant-bras) | −0,7544 | +1,2813 cm | **chair** |
| plaque thoracique, table | `table_002` (B2 rotation −62°, B3 90°) | 916, w_A = 0 | `D13_chest` (thorax) | −1,7639 (−1,7940 pièce par pièce) | ≥ 4 cm | **plaque** |
| plaque thoracique, grille | `k3_00009` (145°) | 748 | `radius.L` | −0,1932 | — | **plaque, au pli** |
| plaque du flanc, table | `table_006` (145°, épaule à 0) | 1147 | `FR2_sq_lombaire_r3_plateau` | −0,0085 | ≥ 4 cm | **plaque** |
| (os) | référence | 1252, bande | `D13_upper_arm.L` | −0,2296 | — | **os**, mais pas un pire cas |

Lecture des pires cas :
- **Pire cas de la grille.** Il a 2,04 cm de marge à la référence. Il les perd par la déformation : le sommet suit
  l'humérus à 90 %, et le fût de l'avant-bras vient sur lui. La part de l'os y est nulle (même valeur sans l'humérus).
- **Pire cas global.** C'est une plaque rigide avec le bras, posée sur la paroi du thorax, que la rotation interne de
  l'épaule enfonce dans le thorax.

**L'union sous-estime la profondeur** (constat de mesure, pas de règle). M2 de la passe est la distance à l'union des
surfaces d'un site. Quand deux pièces d'un site se recouvrent, la profondeur publiée est trop faible. Pièce par pièce, 7
poses diffèrent, jusqu'à 0,58 cm sur un sommet. Le pire global passe de −1,7639 à −1,7940. Les verdicts ne changent
pas.

### Décision 2 — les 3 012 sommets du troisième segment

**Fait d'abord : en phase 0, ils n'étaient déjà pas maillés.** La zone maillée compte 2 067 sommets, ceux dont l'os le
plus proche est A ou B. Le compte `sommets_de_zone_a_ou_b = 2 067` du § 9.3 est celui des sommets **gardés**, pas un
sous-ensemble des 3 012. « M2 sans eux » est donc la phase 0 (et la repasse). « M2 avec eux » demande la variante ; elle
en maille 3 002. Les 10 autres ne sont dans aucun triangle retenu de la nappe, comme en phase 0 (un sommet n'est gardé
que par un triangle dont les trois sommets sont dans la nappe).

| M2 | niveau 2 | niveau 3 | table |
|---|---:|---:|---:|
| **sans** (maillage publié) | −0,7412 (`k2_00024`) | −0,7544 (`k3_00049`) | −1,7639 (`table_002`) |
| **avec** (variante, 5 445 sommets) | −0,7412 (`k2_00024`) | −0,7544 (`k3_00049`) | −1,7639 (`table_002`) |

**Identique.** Le pire cas n'est pas porté par un sommet du troisième segment. Il est sur un sommet de `bras.L`, pénétré
par le thorax (table) ou par l'avant-bras (grille). Sur leurs seuls sommets, les 3 012 vont à −1,4746 cm (`table_002`) :
moins loin que le pire cas. **Ce n'est donc pas un problème de définition de zone qui porte M2.** La zone publiée reste
telle quelle.

### Décision 3 — les trois morceaux, M2 à M6 chacun

Les morceaux sont nommés par ce qu'ils sont (repère monde à la référence ; le bras est en x 16,9 à 28,8) :

| | manchon | plaque thoracique | plaque du flanc |
|---|---|---|---|
| sommets (zone / bande A / bande B) | 1 283 (972 / 95 / 216) | 1 029 (979 / 0 / 50) | 126 (116 / 0 / 10) |
| ce que c'est | anneau du pli, w_A de 0 à 1 | **rigide avec le bras** (w_A ≡ 0), sur la paroi antérieure du thorax en dedans du bras (x 8,3 à 13,8, y jusqu'à −24), 12 à 27 cm du centre du coude | **rigide avec le bras**, sur le flanc à hauteur du coude (x 11,6 à 13,6, z 94 à 99), 12 à 14 cm du centre du coude |
| **M2** grille | −0,7544 (`k3_00049`, s. 1536, avant-bras) | −0,1932 (`k3_00009`, 145°, s. 748, `radius.L`) | ≥ 4 cm (rien à portée) |
| **M2** table | −0,6946 (`table_006`) | **−1,7639** (`table_002`, s. 916, thorax) | −0,0085 (`table_006`, s. 1147, lombaire) |
| **marge manquante** (e_min − M2 min) | **0,9644 cm** | **1,9739 cm** (0,4032 cm à la grille seule ; 2,004 cm pièce par pièce) | **0,2185 cm** (0 à la grille) |
| M3 (sommets libres dedans, max) | 115 (`k3_00009`, 1,5 cm) | 123 (`table_002`, 2,0 cm) | 13 (`table_000`, 1,5 cm) |
| M4 (sommets hors du corps, max) | 218 (`k3_00009`, −2,41 cm) | 0 | 0 |
| M5 (paires qui se coupent, max) | 308 (`k3_00009`) | 0 | 0 |
| M6 entrées au verdict (≥ 0,35) | −5,1089 (`table_006`, s. 1822) | −3,6303 (`table_006`, s. 379) | −5,7642 (`table_006`, s. 814) |

M1 est exact partout (écart de partition 0). La contrainte 5 tient (s12 2,817 cm, s11 2,361 cm, M3 0, à 145°, niveaux
2 et 3, dans les deux passes).

**Les deux plaques ne sont pas devant le bras.** Elles sont sur la paroi du tronc (thorax, flanc), en dedans du bras,
tenues par la seule bande du bras.

**Constat, noir sur blanc.**
- Une plaque pénétrée **au pli** signale une **enveloppe maximale trop grande**, pas un échec du manchon. Les deux causes
  ne se corrigent pas au même endroit.
- Mesuré :
  - la **plaque thoracique** est pénétrée au pli (grille, 145°, par l'avant-bras : −0,1932 cm, 16 sommets) : c'est le
    signe d'une enveloppe maximale trop grande ;
  - elle est surtout pénétrée **hors du pli** : aux poses de la table, l'épaule quitte la pose de référence (rotation
    interne, abduction 0) et le thorax entre de 1,76 cm. C'est la même cause (une plaque rigide avec le bras posée sur
    le tronc), à l'épaule et non au coude ;
  - la **plaque du flanc** n'est jamais pénétrée au pli (≥ 4 cm à toutes les poses de grille). Son seul échec est
    `table_006` (−0,0085 cm, lombaire, épaule à 0) ;
  - le **manchon** échoue par la chair (poids et DQS au pli antérieur) : M2, M3, M4, M5. Ce n'est pas l'os : sa valeur
    est la même sans l'humérus.

### Ce qui est rendu à Pepper (rien n'est élargi, ni repondéré, ni déplacé)

1. Humérus : correction non appliquée (rebalayage nécessaire, blast radius ci-dessus). Si elle l'était, elle ne
   changerait pas le pire cas.
2. Zone : le troisième segment ne porte pas M2. M2 avec = M2 sans.
3. Les décisions ouvertes sont par morceau :
   - manchon : chair du pli, 0,96 cm manquants ;
   - plaque thoracique : enveloppe / zone, 1,97 cm manquants (0,40 au pli seul) ;
   - plaque du flanc : 0,22 cm, à la table seulement.

## 9.5 Mesure — la chair du coude se croise-t-elle sans la couche ? (2026-12-13)

Décision de Pepper du 13/12 : la passe 3 a vu le manchon écrasé au-delà de 100 % à 145°. La question devient celle de
la **chair**. **Mesure seule** : ni butées, ni table, ni poids, ni enveloppes, ni couche ne sont touchés. Branche
`fr3dv2-24-coude-chair`, partie de `c0664d7`. Artefact neuf `fr3d/articulations/chair_coude.json` (aucun artefact
existant n'est réécrit). Code :

- `fr3d/checks/chair_coude.py` (numpy, testé par `tests/test_chair_coude.py`) : définitions, test d'appartenance,
  tolérance, crible, bissection, interpolation des angles, cas construit ;
- `fr3d/blender/chair_coude.py` (Blender) : `prep` (scène, grilles, sommets du bord de la chair) et `travail` (par pose) ;
- `fr3d/blender/chair_coude_lancer.py` : lanceur (8 processus au plus, BelowNormal, registre et journaux de FR3DV2-36
  par `sous_couche_lancer.executer`), balayage, affinage, assemblage ;
- `fr3d/blender/chair_coude_rendu.py` : la vue de contrôle (couleurs lues dans les résultats, jamais recalculées).

### Ce que « la chair » veut dire ici (sans la couche)

- **La chair d'un segment** = les points de la silhouette dont l'os le plus proche, parmi **tous** les sites (distances
  exactes aux pièces), est un site du segment. C'est la règle « un point de chair appartient à l'os le plus proche »
  (§ 1.2 de la phase 1). **Sans la couche**, elle est **rigide avec son os** : ni poids, ni DQS, ni nappe.
- **Bras** = `bras.L`. **Avant-bras** = `avant_bras.L` ∪ `radius.L` : `radius.L` est un site à part (enfant
  d'`avant_bras.L` par B4), et la chair antérieure de l'avant-bras lui revient en partie. Le radius est rigide avec
  l'avant-bras à toutes les poses **sauf trois poses de la table** (`table_005`, `table_013`, `table_014` :
  `B4.L.pronation` = ±81,9°, champ `avant_bras_d_un_bloc` = faux). Là, chaque sommet de l'avant-bras est posé avec
  **son** site, et la chair de l'avant-bras est la réunion des chairs rigides de ses deux sites ; la profondeur dans
  l'avant-bras n'y a qu'un minorant (pas de majorant : champ `majorant_non_calcule`). Ces trois poses ne portent aucun
  seuil (90° et 145°).
- **Le bord de la chair** a deux parties, et ce sont elles qui donnent « surface » et « volume » :
  - la **peau** (silhouette remaillée par voxels au pas 0,25 cm, chaque sommet reposé sur la silhouette) : un
    croisement d'un sommet de peau est un croisement **à la surface** ;
  - les **faces intérieures** (la surface où l'os le plus proche change, entre bras et avant-bras, et contre les autres
    segments) : racines par bissection, à 10⁻⁵ cm, sur les arêtes d'une grille de 0,25 cm. Un croisement d'un sommet de
    face est un croisement **en volume** (la chair de A entre dans la chair de B sans que la peau soit en cause).

### Le test d'appartenance (nommé, justifié)

Un point y, ramené dans le repère de référence de H (`M = T_H(réf) · T_H(q)⁻¹ · T_G(q) · T_G(réf)⁻¹`), est dans la chair
de H si

    δ_H(y) = min( s(y), g_H(y) / 2 )  >  0,     g_H = min_{k ∉ H} d_k − min_{k ∈ H} d_k

- `s` : distance **exacte** à la silhouette (plus proche point, arbre BVH), **signe par parité de rayons** (vote à 2 sur
  3, `enveloppes.point_dedans`, le test déjà utilisé par la phase 1) — pas par la normale du triangle le plus proche, qui
  se trompe près des arêtes ;
- `d_k` : distance signée exacte à l'ossature du site k (négative dans une pièce) ;
- ce n'est **pas** un booléen de modificateur : chaque point a une distance signée, et la profondeur publiée en sort.

**La profondeur est encadrée**, parce que la face intérieure n'est pas un maillage :
- **minorant** `δ = min(s, g/2)` : chaque `d_k` est 1-lipschitzien, donc `g` l'est à 2, et un point où `g = γ` est à au
  moins `γ/2` de la face. C'est un minorant **certain** de la distance au bord de la chair ;
- **majorant** `min(s, |y − r|)` : `r` est un point juste au-delà de la face (`g(r) ≤ 0`), le plus proche de `y`
  trouvé en partant du sommet de face le plus proche (arbre KD), puis par projections alternées (plan tangent en `r`,
  retour sur la face par Newton), gardées tant qu'elles rapprochent. Tout segment qui sort de la chair coupe son bord :
  `|y − r|` majore la distance, quelle que soit la qualité de la recherche. Une première version (Newton seul, depuis
  `y`) donnait des majorants trop lâches (0,09 / 0,56 cm à 19,9°) : elle a été remplacée avant la passe publiée.

- **minorant certifié** au sommet du majorant : `g/2` est lâche là où les deux os les plus proches ne sont pas alignés
  avec le point (`|∇g| < 2`) — sur le cas construit (`cas_construit`, os courts) il vaut 0,325 cm pour une distance
  vraie de 0,513 cm ; à la pose `k2_00010` (9,4°) il donne 0,365 cm, quand le vrai est entre 0,485 et 0,620. On
  évalue donc `g` sur une grille cubique de pas `hv = R/12` (au moins 0,005 cm ; ≈ 7 000 nœuds) autour du sommet, jusqu'au
  rayon `R` du majorant, par distance croissante. `g` est 2-lipschitzien : un nœud où `g > hv·√3` certifie toute sa
  maille. Le premier nœud non certifié borne la distance par `|n − y| − hv·√3/2`. C'est un minorant **certain** ; son écart au
  vrai n'est pas borné a priori (il grandit là où `|∇g|` est petit) : c'est le majorant qui ferme l'encadrement, et
  l'écart entre les deux est publié pose par pose.
- La profondeur maximale d'une pose est donc encadrée par **[minorant certifié, majorant]**, et **chaque angle est
  donné par ses deux bornes** (l'angle où le minorant certifié passe le seuil, et celui où le majorant le passe).
- Le **compte** des sommets croisés utilise le signe exact (`s > 0` et `g > 0`) et le minorant `g/2 > TOL` : il ne
  peut manquer que les sommets où `0 < g/2 ≤ 10⁻³ cm`.

**Chair contre os** : un sommet du bord de la chair de G est dans une pièce P d'un site de H (parité de rayons), à plus de
la tolérance de sa surface — distance exacte **à la pièce seule** (pas à l'union du site, qui sous-estime, § 9.4).

### La tolérance

`TOL_CM = 10⁻³ cm` (10 µm). Les arbres BVH de Blender sont en float32 : à 100 cm de l'origine, un ulp vaut
7,6·10⁻⁶ cm ; les racines des faces sont prises à 10⁻⁵ cm (résidu mesuré de `g` aux racines : ≤ 3·10⁻⁵ cm, soit
δ ≤ 1,5·10⁻⁵ cm). La tolérance est 30 à 100 fois ce bruit et 210 fois plus petite qu'`e_min`. Deux surfaces tangentes
(la face intérieure du bras sur celle de l'avant-bras, à la référence) ne comptent pas ; un croisement de 0,01 mm compte.

### Le test qui échoue sans le calcul

`tests/test_chair_coude.py` : une charnière analytique (silhouette cylindrique, deux os, face intérieure plane, axe
décentré). À 0°, aucun sommet n'est croisé ; à +20° et −20°, des sommets le sont, **du côté prévu par la géométrie**
(sous l'axe dans un sens, au-dessus dans l'autre), et la profondeur est bornée par la vraie distance au plan. Une
profondeur constante (nulle ou positive) à la place du calcul ne distingue plus les deux poses : le test le vérifie.

### Poses mesurées, processus

- Les **105 poses du coude** (grille `k2` 31, grille `k3` 59, table 15, `q` tels que publiés, complétés comme au § 9.3),
  la pose de référence, et un **balayage de la flexion au pas de 1°** de −1° à 145° (147 poses, B3 seul, autres DDL à la
  référence) — il contient le balayage 90° → 145° demandé, et va au-delà parce que le premier croisement est bien plus
  bas. Puis un **affinage au pas de 0,1°** entre les deux degrés qui encadrent chaque seuil (108 poses).
- **La pose de référence est à `B3.L.flexion` = 17°** (`q_ref` du cache de la phase 1), pas à 0°. La flexion 0° est une
  pose de la grille (`k2_00000`), à 17° de la référence. Le contrôle « zéro croisement » est fait à la **référence**.
- 8 processus Blender au plus, BelowNormal, registres `lots/<étape>_processus.json`, **aucun PID vivant** après chaque
  étape (vérifié par le lanceur ; champ `processus` de l'artefact). Prep 245 s (grille exacte 35 s, faces 155 s, peau
  26 s), ≈ 3,6 s CPU par pose ; passe 124 s, affinage 75 s. Le champ `processus` de l'artefact est le registre de la
  **dernière** exécution du lanceur (`--ecrire`, après le recalcul des trois poses en pronation) : ses processus ont
  relu les résultats déjà calculés (≈ 10 s) ; les durées de calcul ci-dessus sont celles des journaux de la passe.
- Deux essais ont été arrêtés et refaits avant la passe publiée, journaux gardés dans le dossier de session : un
  majorant par Newton seul, trop lâche ; une grille de certification au pas plafonné, trop lente aux grandes
  profondeurs. Les trois poses en pronation ont d'abord été calculées avec le radius posé comme l'avant-bras ; elles
  ont été recalculées (site par site) avant l'écriture de l'artefact.

### Contrôle à la référence (17°)

| | chair/chair : sommets croisés | profondeur max | chair/os |
|---|---:|---|---:|
| avant-bras dans bras | **0** (sur 12 821) | minorant 1·10⁻⁵ cm ; certifié 0 ; majorant 5,7·10⁻⁵ cm | **0** |
| bras dans avant-bras | **0** (sur 34 649) | minorant 1·10⁻⁵ cm ; certifié 0 ; majorant 0,0119 cm (un sommet) | **0** |

**Zéro croisement**, des deux côtés : la méthode passe le contrôle. Le majorant de 0,0119 cm vient d'un seul sommet de
face du bras, à la jonction des os du bras et de l'avant-bras, où `|∇g|` est presque nul : la recherche du point de
face ne s'y rapproche pas mieux. Le minorant certifié y vaut 0 ; ce n'est pas un croisement, c'est la limite du
majorant (dite, pas corrigée).

### Par niveau de la passe (105 poses)

| niveau | poses | chair/chair : poses croisées | profondeur max [certifié ; majorant], pose | chair/os : poses croisées (os du bras / de l'avant-bras) | chair/os max, pose, pièce |
|---|---:|---:|---|---:|---|
| `k2` | 31 | **30** (toutes sauf la référence) | [2,383 ; 2,972] cm, `k2_00009` (145°), sommet de peau 6236 de l'avant-bras | 26 / 8 | 0,785 cm, `k2_00006` (82,4°), `FR2_sq_coude_pont.L` dans la chair de l'avant-bras (sommet de face 10890) |
| `k3` | 59 | **58** | idem, `k3_00009` (145°) | 50 / 15 | idem, `k3_00006` |
| table | 15 | **15** | idem, `table_005` / `table_006` (145°) | 15 / 3 | 0,758 cm, `table_005` (145°), `FR2_sq_coude_fut_avant_bras.L` dans la peau du bras (sommet 12921) |

Sommets croisés au plus (une pose) : avant-bras dans bras **1 711** (1 228 de peau), bras dans avant-bras **1 619**
(1 263 de peau), à 145°. Chair contre os au plus : 363 sommets du bras dans les pièces de l'avant-bras (283 de peau,
`table_005`, 145° en pronation ; 325 et 245 sur la grille), 207 sommets de l'avant-bras dans les pièces du bras (82°).

### Par flexion (balayage, autres DDL à la référence)

Profondeur max = le plus grand des deux sens ; « peau » = part des sommets croisés qui sont des sommets de peau.

| flexion | chair/chair : sommets croisés (surface + volume) | profondeur max [minorant certifié ; majorant] | sommet du max | chair/os : sommets (surface + volume) | chair/os : profondeur max, pièce |
|---:|---:|---|---|---:|---|
| -1° | 284 + 1218 (19 % peau) | [1,160 ; 1,453] | avant-bras 5120 (peau) | 0 + 130 | 0,415 (`FR2_sq_coude_pont.L`) |
| 0° | 268 + 1229 (18 % peau) | [1,099 ; 1,378] | avant-bras 5120 (peau) | 0 + 122 | 0,369 (`FR2_sq_coude_pont.L`) |
| 5° | 205 + 1269 (14 % peau) | [0,779 ; 0,976] | avant-bras 5120 (peau) | 0 + 54 | 0,135 (`FR2_sq_coude_pont.L`) |
| 10° | 124 + 1323 (9 % peau) | [0,449 ; 0,575] | avant-bras 10217 (face) | 0 + 0 | 0 |
| 14° | 59 + 1354 (4 % peau) | [0,195 ; 0,250] | avant-bras 10217 (face) | 0 + 0 | 0 |
| 16° | 18 + 1344 (1 % peau) | [0,066 ; 0,084] | bras 32985 (face) | 0 + 0 | 0 |
| 17° | 0 + 0 | [0,000 ; 0,012] | — | 0 + 0 | 0 |
| 18° | 11 + 880 (1 % peau) | [0,059 ; 0,082] | bras 29937 (face) | 0 + 0 | 0 |
| 20° | 38 + 898 (4 % peau) | [0,144 ; 0,192] | avant-bras 9964 (face) | 0 + 0 | 0 |
| 21° | 54 + 895 (6 % peau) | [0,192 ; 0,255] | avant-bras 9964 (face) | 0 + 0 | 0 |
| 25° | 112 + 881 (11 % peau) | [0,374 ; 0,497] | avant-bras 10077 (face) | 0 + 0 | 0 |
| 30° | 152 + 864 (15 % peau) | [0,613 ; 0,788] | avant-bras 10077 (face) | 0 + 40 | 0,044 (`FR2_sq_coude_pont.L`) |
| 40° | 185 + 796 (19 % peau) | [1,033 ; 1,321] | avant-bras 10077 (face) | 0 + 87 | 0,292 (`FR2_sq_coude_pont.L`) |
| 50° | 214 + 734 (23 % peau) | [1,530 ; 1,880] | avant-bras 4790 (peau) | 0 + 127 | 0,625 (`FR2_sq_coude_pont.L`) |
| 63° | 250 + 693 (27 % peau) | [1,946 ; 2,294] | avant-bras 4790 (peau) | 36 + 162 | 0,746 (`FR2_sq_coude_pont.L`) |
| 75° | 279 + 653 (30 % peau) | [1,548 ; 1,801] | avant-bras 4801 (peau) | 79 + 74 | 0,705 (`FR2_sq_coude_pont.L`) |
| 90° | 351 + 667 (34 % peau) | [1,189 ; 1,384] | avant-bras 4747 (peau) | 90 + 48 | 0,723 (`FR2_sq_coude_pont.L`) |
| 107° | 481 + 709 (40 % peau) | [1,018 ; 1,185] | avant-bras 5435 (peau) | 81 + 44 | 0,749 (`FR2_sq_coude_pont.L`) |
| 120° | 698 + 792 (47 % peau) | [1,608 ; 1,678] | bras 12906 (peau) | 79 + 53 | 0,714 (`FR2_sq_coude_pont.L`) |
| 135° | 1182 + 778 (60 % peau) | [1,998 ; 2,405] | avant-bras 6229 (peau) | 142 + 146 | 0,776 (`FR2_sq_coude_fut_avant_bras.L`) |
| 145° | 2491 + 839 (75 % peau) | [2,383 ; 2,972] | avant-bras 6236 (peau) | 312 + 171 | 0,758 (`FR2_sq_coude_fut_avant_bras.L`) |

Lecture :
- **La chair se croise dès qu'on quitte la référence**, des deux côtés. En partant de 17°, le croisement est d'abord
  **en volume** (faces intérieures : 99 % des sommets croisés à 18°, 96 % à 14°) ; la peau prend le relais avec la
  flexion (75 % des sommets croisés à 145°).
- La profondeur croît d'abord linéairement, ≈ 0,05 à 0,065 cm par degré. Elle culmine vers 63° (≤ 2,29 cm), redescend
  jusqu'à ≈ 107° (≤ 1,19 cm) — le sommet le plus profond passe de la face intérieure à la peau entre 40° et 50° —, puis
  remonte jusqu'à 145° (≤ 2,97 cm).
- **Chair contre os** : rien entre 7,9° et 27,7°. En extension, le pont du module de coude (`FR2_sq_coude_pont.L`,
  site du bras) entre dans la chair de l'avant-bras ; en flexion, d'abord le même pont, puis à partir de ≈ 135° le
  fût de l'avant-bras (`FR2_sq_coude_fut_avant_bras.L`) et `D13_forearm.L` dans la peau du bras. À 145°,
  `D13_forearm.L` entre de 0,669 cm dans la peau du bras (sommet 10672), et des sommets de la pièce elle-même sont
  jusqu'à 1,80 cm dans la chair du bras : l'ordre de grandeur des −0,693 cm de la passe 3, cette fois sans couche.

### Les angles (le cœur de la demande)

Méthode : balayage au pas de 1°, puis 0,1° entre les deux degrés qui encadrent ; **premier angle où la profondeur max
dépasse le seuil**, en partant de la référence, avec **interpolation linéaire entre les deux poses à 0,1°** qui
l'encadrent. La profondeur est encadrée ; l'angle vrai est donc entre l'angle où le **majorant** passe le seuil (au plus
tôt) et celui où le **minorant certifié** le passe (au plus tard).

| seuil | côté flexion (au-delà de 17°) | côté extension (en deçà de 17°) |
|---|---|---|
| **premier croisement chair/chair** (> 10⁻³ cm) | **17,0° < θ ≤ 17,1°** (minorant certifié 0,0031 cm à 17,1° ; interpolé 17,03°) | **16,9° ≤ θ < 17,0°** (0,0048 cm à 16,9° ; interpolé 16,98°) |
| **chair/chair > e_min (0,21 cm)** | **entre 20,3° et 21,4°** (majorant : 20,29° ; minorant certifié : 21,39°) | **entre 13,8° et 14,5°** (majorant : 14,48° ; minorant certifié : 13,77°) |
| premier croisement chair/os | 27,72° (entre 27,7° et 27,8°) | 7,89° (entre 7,9° et 7,8°) |
| chair/os > e_min | 37,23° (entre 37,2° et 37,3°) | 3,40° (entre 3,4° et 3,3°) |

Précision :
- **premier croisement** : ± 0,1° (le pas). Il ne dépend pas de l'encadrement : à la référence, aucun sommet n'est
  croisé ; à 17,1° et 16,9°, le **minorant certain** dépasse déjà la tolérance. Le majorant ne sert pas ici (0,012 cm à
  la référence, un sommet, ci-dessus).
- **e_min** : l'encadrement de la profondeur fait **1,1° de large en flexion** et **0,7° en extension** ; le centre
  (20,8° ; 14,1°) est donc à ± 0,55° et ± 0,36° près. L'interpolation entre deux poses à 0,1° ajoute moins de 0,01° (la
  profondeur y est linéaire à 10⁻³ cm près).
- **chair/os** : distance exacte à la pièce, sans encadrement ; ± 0,1° (le pas).
- **échantillonnage** : la profondeur max est prise sur des sommets ; un point plus profond entre deux sommets échappe. Contrôle : le
  même balayage et le même affinage avec **un échantillonnage deux fois plus lâche** (peau et faces au pas de 0,5 cm au
  lieu de 0,25 ; 7 831 sommets de peau + 3 850 de face, au lieu de 31 423 + 16 047), dossier de session `run_demi` :

  | angle | pas 0,25 cm (publié) | pas 0,5 cm | écart |
  |---|---|---|---:|
  | premier croisement, flexion / extension | (17,0 ; 17,1] / [16,9 ; 17,0) | (17,0 ; 17,1] / [16,9 ; 17,0) | 0 |
  | e_min flexion, majorant / certifié | 20,29° / 21,39° | 20,47° / 21,68° | +0,18° / +0,29° |
  | e_min extension, majorant / certifié | 14,48° / 13,77° | 14,46° / 13,74° | −0,02° / −0,03° |
  | chair/os flexion : premier / e_min | 27,72° / 37,23° | 28,06° / 37,60° | +0,34° / +0,37° |
  | chair/os extension : premier / e_min | 7,89° / 3,40° | 7,89° / 3,06° | 0 / −0,34° |
  | profondeur max à 145° [certifié ; majorant] | [2,383 ; 2,972] cm | [2,450 ; 2,911] cm | — |

  Un échantillonnage plus lâche **retarde** les seuils (il manque des points profonds), de 0,37° au plus. Au pas publié,
  l'écart restant est attendu de l'ordre de la moitié (le rayon de recouvrement est divisé par deux), soit ≈ 0,2° ; ce
  n'est pas une borne prouvée. **Angles retenus, avec cette marge** : e_min en flexion **entre 20,1° et 21,4°**
  (≈ 20,8° ± 0,7°), en extension **entre 13,8° et 14,5°** ; premier croisement chair/chair ± 0,1° ; chair/os ± 0,4°.
  Toutes ces précisions tiennent sous le degré demandé.

**En une ligne** : la chair se croise à **17,0° (± 0,1°)** dès qu'on quitte la référence ; le croisement dépasse
**e_min = 0,21 cm à 20,8° ± 0,7°** en flexion (et à 14,1° ± 0,4° en extension).

### Ce que la mesure établit sur le domaine de validité des poses (constat, pas décision)

- **Sans la couche, la chair du bras et celle de l'avant-bras ne sont compatibles qu'à la référence.** Partagées par
  l'os le plus proche et rigides avec lui, elles se croisent dès le premier dixième de degré, dans les deux sens.
- Le croisement reste **sous e_min** seulement dans **[13,8°–14,5° ; 20,1°–21,4°]**, soit ≈ − 3° / + 4° autour de
  la référence. Toutes les autres poses du coude demandent que la chair se déforme d'au moins e_min au pli : **la
  flexion 0° comprise (1,10 à 1,38 cm)**, toute la table (15/15), et la grille sauf ses quatre poses dans cette fenêtre
  (14,6°, 17° = référence, 17,25°, 19,9° : majorant ≤ 0,197 cm).
- À 145°, la chair se croise de 2,38 à 2,97 cm. Une couche d'épaisseur e_min = 0,21 cm posée entre deux chairs qui se
  croisent de plusieurs centimètres ne peut qu'être écrasée au-delà de 100 % : c'est ce que la passe 3 a vu (161,5 %).
- Indépendamment de la chair, **l'ossature de chaque segment entre dans la chair de l'autre** en dehors de
  [7,9° ; 27,7°], et au-delà d'e_min hors de [3,4° ; 37,2°] : pont du module de coude en extension et aux flexions
  moyennes, fût de l'avant-bras et `D13_forearm.L` aux flexions fortes (0,76 cm à 145°).

**Cause, telle qu'on la voit (décrite, non corrigée)** : la frontière entre les deux chairs est la surface
équidistante des deux os, figée dans le repère de chaque os. La charnière tourne autour d'un axe qui passe dans
l'articulation : dès qu'elle tourne, la face de l'avant-bras passe dans la chair du bras du côté qui se ferme, et la
profondeur croît comme la distance à l'axe fois l'angle. Rien dans une chair rigide ne peut l'empêcher ; c'est le rôle
d'une chair qui se déforme au pli. Côté os, le pont et les fûts du module de coude sont près de la face intérieure : ils
la traversent quand l'angle est grand.

### Rendu

Vue large du coude à 145°, sans la couche, chair posée rigidement avec son os, matière translucide : rouge = chair
contre chair, bleu = chair contre os, violet = les deux. Cycles CPU, 16 échantillons (le serveur n'a pas d'OpenGL :
Workbench y plante). Couleurs lues dans les résultats de la passe, pas recalculées.

- `docs/FR3DV2-24-chair-coude-brutes/coude-145-laterale.png`
- `docs/FR3DV2-24-chair-coude-brutes/coude-145-anterieure.png`

Ce sont des vues de contrôle brutes, pas des planches publiées : elles ne sont donc pas sous `content/rendus/`, où
toute image doit être une planche déclarée (`rendus.yaml`, contrôle `vues.controler`).

Coût : 40 s (un processus). On y voit les plages rouges sur la face antérieure de l'avant-bras et du bras qui se
replient l'une sur l'autre, et le bleu du fût de l'avant-bras au pli.

## 10. Dette, nommée

- **Humérus D13 hors de toute empreinte** (passe 2, § 9.4) : la géométrie de `D13_upper_arm.<c>` (placement de
  `dummy13.placements`, coupe de `scene_epaule_poignet`, STL de référence) n'est enregistrée par aucun artefact. Un
  changement serait silencieux pour le build, alors qu'il invalide le cache de la phase 1 et dix artefacts versionnés.
  Une empreinte de l'ossature D13 serait à poser avant toute correction de l'humérus.

- Zones taille, cou, poignet, cheville : même règle, non demandées par le ticket.
- Poches d'`avant_bras.L` et de `cuisse.L` (main pendante) et poses admissibles hors table : non-interpénétration, passe
  à part (dette de phase 2 tranchée par Pepper le 09/12, § 7.6 de FR3DV2-24-enveloppes.md).
- Jeux contre `D13_thigh` : non dimensionnants tant que la cuisse est provisoire (contrainte 2 bis) ; seuil utile pour la
  cuisse finale : 0,77 cm (§ 7).
- Matière et couleur de la sous-couche : non décidées (style, pas méthode).
