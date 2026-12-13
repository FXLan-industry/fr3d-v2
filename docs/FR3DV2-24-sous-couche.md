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
poses des entrées de la table des dégagements** dont un témoin est sur A ou B et dont la pose ne fait bouger que J
(cas 2 de la règle de Pepper, § 7.6 de FR3DV2-24-enveloppes.md : une pose admissible hors balayage paie).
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

## 10. Dette, nommée

- Zones taille, cou, poignet, cheville : même règle, non demandées par le ticket.
- Poches d'`avant_bras.L` et de `cuisse.L` (main pendante) et poses admissibles hors table : non-interpénétration, passe
  à part (dette de phase 2 tranchée par Pepper le 09/12, § 7.6 de FR3DV2-24-enveloppes.md).
- Jeux contre `D13_thigh` : non dimensionnants tant que la cuisse est provisoire (contrainte 2 bis) ; seuil utile pour la
  cuisse finale : 0,77 cm (§ 7).
- Matière et couleur de la sous-couche : non décidées (style, pas méthode).
