# FR3DV2-24, phase 1 — enveloppes maximales des coques et carte des épaisseurs

Branche `fr3dv2-24-enveloppes`, partie de `origin/main = 242e514` (C3 et C4 livrés, ossature complète). H = 160,00 cm.
Commandes : § 9. Code : `fr3d/checks/enveloppes.py` (règle, cinématique, échantillonnage, contrôles — Python pur),
`fr3d/blender/enveloppes.py` (balayage dans Blender). Artefacts : `fr3d/articulations/enveloppes.json` (gabarits, carte,
échantillonnage, preuves) et sa vue générée `fr3d/articulations/epaisseurs_vue.md`.

**Ce que la phase 1 ne fait pas.** Aucune coque n'est dessinée, aucun volume n'est sculpté, aucune pièce de l'ossature ne
bouge (empreintes contrôlées, § 8). Aucune planche pour Tony.

**Ordre d'écriture.** Les §§ 1 à 6 (méthode, échantillonnage, marges, critère d'arrêt, contrôles) sont écrits et
committés **avant** le premier balayage ; les résultats (§ 7 et suivants) viennent après, dans un commit séparé. La règle
exécutable est `fr3d/checks/enveloppes.REGLE` (mêmes chiffres, testés égaux à ce document).

## 1. Ce qu'on calcule

### 1.1 Segments et sites

Un **site** est un corps rigide de l'ossature : l'ensemble des pièces (projet `FR2_*` et Dummy 13 `D13_*`) portées par
un même os, dans l'ossature publiée (main B5, côté droit en miroir : `scene_colonne_cou.elements(main="b5",
droite="miroir")`). 29 sites :

| sites | rôle |
|---|---|
| `bassin`, `thorax`, `cou` (cervicales), `tete` ; et par côté `bras`, `avant_bras`, `main` (paume), `cuisse`, `tibia`, `pied` | **segments de coque** : on calcule leur enveloppe |
| `lombaire_1..3`, et par côté `radius`, `carpe`, `doigts`, `talus`, `orteils` | **zones d'articulation** : ils prennent leur part du corps (taille, poignet, doigts, cheville, orteils), mais n'ont pas de coque rigide en phase 1 |

Les segments de coque sont calculés pour le **côté gauche** (et le tronc) ; le côté droit est leur miroir par X = 0
(l'ossature est construite en miroir, CONVENTIONS § 2). Les sites droits sont présents comme **voisins**.

### 1.2 La silhouette attribue l'espace (équidistance aux ossatures)

Le volume disponible pour la coque d'un segment A est, dans le **repère de son os au repos** :

    E_A = { x :  x est dans le corps de référence (silhouette de 1,60 m), posé sur A
                 x est hors de l'ossature de A                (d_A(x) ≥ 0)
                 pour tout autre site B et toute pose q échantillonnée :
                     d_B(T_AB(q) x) − d_A(x) ≥ 2 m_A }

où `d_X` est la distance signée à l'ossature du site X (négative dedans), `T_AB(q)` porte un point du repère de A dans
celui de B à la pose q, et `m_A` la marge (§ 4). C'est la règle d'un corps réel : **un point de chair appartient à l'os
le plus proche**, à chaque pose. Là où rien ne se comprime, la frontière de cette attribution passe loin des segments et
**c'est la silhouette qui tranche**. Là où deux segments se rapprochent — aisselle, pli de l'aine, arrière du genou, bras
contre la hanche, coude et genou fléchis — la frontière est le **plan médiateur** des deux ossatures : chaque coque reçoit
la moitié de l'espace, moins sa marge. C'est la même règle que le champ `partage` de la table des dégagements (« moitié
chacune »). Aucun autre arbitrage n'est fait.

**Révision 2 — seules les zones de compression sont arbitrées (avant toute enveloppe publiée).** La formulation
ci-dessus, appliquée à **tous** les voisins, entaille l'enveloppe partout où l'ossature d'un autre segment peut venir
toucher celle du segment : la main droite peut toucher l'humérus gauche presque partout, le médiateur au contact passe
alors sur l'humérus, et l'enveloppe tend vers zéro à mesure qu'on échantillonne. Mesuré sur le bras gauche (essai de
mise au point, toutes paires) : 2 865 nœuds au niveau 0, 2 388 au niveau 1, **1 332 au niveau 2** (−44 %, carte −3,15 cm),
sans convergence. Ce n'est pas un corps : quand la main rencontre l'autre bras, ce sont les **chairs** qui se touchent,
le geste s'arrête là, et c'est le corps qui tranche. La règle du ticket le dit : « on n'arbitre que les zones où un
corps se comprime ». Le médiateur n'est donc appliqué qu'aux paires de **zones de compression**
(`fr3d.checks.enveloppes.zones_de_compression`, testé) :

| zone | paires | DDL balayés |
|---|---|---|
| taille | bassin, lombaire_1..3, thorax (toutes les paires) | A1 |
| cou | thorax, cou, tête | A4 |
| aisselle | thorax / bras | B2 |
| coude | bras / avant-bras | B3 |
| poignet | avant-bras, radius, carpe, main, doigts | B4 |
| aine (pli de l'aine) | cuisse / bassin | C1 |
| genou (arrière du genou) | cuisse / tibia | C2 |
| cheville | tibia, talus, pied, orteils | C3, C4 |
| bras contre la hanche | bras, avant-bras, radius, carpe, main, doigts / bassin, lombaire_1..3, cuisse du même côté | A1 seule — **bras pendant et jambes au repos**, la configuration du contact mesuré à 6,2° d'inclinaison à l'étape 4 |

**Révision 3 — les deux zones lues au plus près du ticket (après les niveaux 0 à 2 du premier calcul de production).**
La première écriture de cette table étendait l'aine à la cuisse contre lombaires et thorax (hanche + colonne, 6 DDL) et
le bras contre la hanche à une hanche mobile (colonne + hanche, 6 DDL). Le calcul de production l'a montré : ces deux
extensions, et elles seules, empêchent la convergence. Attribution des entailles nouvelles du niveau 1 au niveau 2
(script hors dépôt, sur les résultats des tâches) : thorax 4 985 nœuds par la cuisse (gauche 1 310, droite 3 675)
contre 75 par l'aisselle ; cuisse gauche 965 nœuds, dont 835 par la main, les doigts et le bras pendant **avec la hanche
qui bouge** et 130 par le thorax ; avant-bras 138 par la cuisse. Une cuisse fléchie que la main pendante touche en
avant, une cuisse qui monte contre la poitrine : ce sont des rencontres de chairs, pas le pli de l'aine ni le bras
contre la hanche que nomme le ticket (mesuré bras pendant, jambes au repos). Elles sortent de la table ; aucun autre
paramètre ne change. Les zones d'articulation (taille, cou, coude, poignet, genou, cheville) restent : ce sont les plis
de chaque articulation, les seuls endroits où deux segments se rapprochent sans que leurs chairs se rencontrent
d'abord. Toutes les paires restantes ont au plus 3 DDL : elles sont toutes échantillonnées en **grille** (la suite R_d
de § 3.2 reste dans la règle, elle n'a plus de paire à servir).

Toute autre rencontre (main contre l'autre bras, bras levé contre la tête, talon contre la fesse…) n'entaille rien :
c'est le corps — les deux enveloppes qui se touchent — qui arrête le geste. Dette déclarée (§ 10) : ces contacts ne
sont pas vérifiés pose par pose (il faudrait la non-interpénétration des enveloppes comme critère d'admissibilité,
c'est la phase 2 avec la sous-couche).

Conséquences, par construction, à chaque pose échantillonnée d'une zone de compression : l'ossature d'un voisin n'entre jamais dans `E_A`
(`d_B = 0` sur elle, donc `d_B − d_A < 0`), et deux enveloppes ne se recouvrent jamais (elles sont séparées par le
médiateur, d'au moins `m_A + m_B`).

**Le corps de référence.** La silhouette est en A-pose ; l'ossature, bras le long du corps. La pose de référence
`q_ref` est celle qui pose l'ossature dans la silhouette : flexion et abduction d'épaule et flexion de coude **ajustées**
(moindres carrés) sur le coude et le poignet relevés sur la silhouette (`mesures_silhouette.json`,
`details_silhouette/coude_apose_xyz`, `poignet_apose_xyz`), flexion et abduction de hanche ajustées sur le genou et la
cheville ; tronc, cou, chevilles au repos. Les écarts résiduels sont publiés (§ 7). Le corps d'un segment A est la
silhouette ramenée dans le repère de A par sa pose de référence ; `q_ref` est ajoutée aux poses de chaque paire, si bien
que l'attribution à la pose de référence est elle-même appliquée.

### 1.3 Grandeurs

- **Gabarit d'enveloppe** : l'ensemble des nœuds d'une grille de pas `h` (repère de l'os au repos) qui vérifient les
  conditions ci-dessus — stocké en plages (RLE) par segment.
- **Carte des épaisseurs** : pour chaque segment, un axe (centre d'articulation proximal -> distal ; § 5), 15 stations
  (t = −0,2 à 1,2 par pas de 0,1 de la longueur de l'axe) × 16 secteurs de 22,5° ; sur chaque rayon : `r_in` = rayon du
  point d'ossature du segment le plus extérieur, `r_out` = premier rayon au-delà de `r_in` qui sort de l'enveloppe ;
  **épaisseur disponible = r_out − r_in**, avec sa cause (silhouette, voisin nommé, portée).

  *Révision, avant toute enveloppe publiée.* Quand l'ossature du segment **sort elle-même** de la silhouette (le point
  `r_in` est hors du corps), l'épaisseur est écrite **négative** : c'est la distance signée de ce point à la peau, cause
  « ossature hors silhouette ». Le premier essai l'a montré sur le bras : l'humérus de Dummy 13 fait 9,5 cm
  d'épaisseur pour 7,2 cm à la silhouette (docs/EXPLORATION-DUMMY13.md, table des proportions) ; un « 0 » aurait caché
  de combien il dépasse.

## 2. L'espace des poses

### 2.1 Degrés de liberté et butées — lus dans les artefacts

Chaque articulation est un ou plusieurs DDL signés, bornés par les **butées mesurées du dépôt**, lues (jamais
recopiées) par `fr3d.checks.enveloppes.ddl_depuis_artefacts` ; chaque borne garde son chemin dans l'artefact :

| articulation | DDL (sens +, sens −) | source |
|---|---|---|
| A1 colonne | flexion / extension ; inclinaison gauche / droite ; rotation gauche / droite — **total** sur les 4 rotules, réparti au prorata des butées par rotule | `mesures_a1_a4.json`, `butees_rotules_deg/colonne` |
| A4 cou | idem, 2 rotules | `mesures_a1_a4.json`, `butees_rotules_deg/cou` |
| B2 épaule | flexion / extension ; abduction (0 -> butée) ; rotation externe / interne | `mesures_b2_b4.json`, `butees_modules_deg/B2` |
| B3 coude | flexion / hyperextension | `mesures_b2_b4.json`, `degagement/B3_coude/{c}/<mvt>/torse/butee_deg` |
| B4 poignet | pronation / supination ; flexion / extension ; inclinaison radiale / cubitale | `mesures_b2_b4.json`, `butees_modules_deg/B4` |
| C1 hanche | flexion / extension ; abduction / adduction ; rotation interne / externe | `mesures_c1_c3.json`, `butees_modules_deg/C1_hanche` |
| C2 genou | flexion / extension | `mesures_c1_c3.json`, `butees_modules_deg/C2_genou` |
| C3 cheville | flexion dorsale / plantaire (talo-crurale) ; inversion / éversion (sous-talienne) | `mesures_c1_c3.json`, `butees_modules_deg/C3_cheville` |
| C4 orteils | extension / flexion | `mesures_c4.json`, `butees_modules_deg/C4_orteils` |

Les doigts (B5) restent **au repos** : leurs poses ne sont pas balayées (dette, § 10) ; le site `doigts` est solidaire de
la paume.

**Ordre de composition** dans une articulation à plusieurs DDL (celui des poses combinées des scènes) : le premier DDL
de la liste ci-dessus est appliqué en dernier — flexion (inclinaison) (rotation) pour A1, A4, B2, C1, la rotation sur
elle-même d'abord ; B4 et C3 enchaînent leurs os (radius -> carpe -> main ; talus -> pied). Les axes sont ceux des
modules (`Mouvement.axe(côté)`), les centres aussi.

### 2.2 Poses admissibles

Une pose est **admissible** si, dans la boîte des butées, aucune ossature n'en pénètre une autre de plus de
**τ = 0,3 cm** (champs de distance, § 3.3) parmi les sites concernés par la paire (les deux sites et ceux du chemin
cinématique entre eux). Le corps arrête le geste : une pose où le bras traverse le thorax n'existe pas, elle n'entame
aucune enveloppe. τ > 0 garde les poses de contact limite (sens prudent : une pose gardée à tort entame plus, jamais
moins). Une paire de sites qui paraît déjà en contact au repos (artefact de résolution d'un jeu de 0,5 mm) est retirée du
test et listée ; le repos doit être admissible pour toute paire.

Une pose échantillonnée **non admissible** est **projetée** sur le bord de l'admissible : bissection (6 pas) sur le
segment qui la relie au repos dans l'espace des DDL ; la dernière pose admissible est ajoutée aux échantillons. C'est là
que se trouvent les contacts, donc les compressions les plus fortes.

## 3. La stratégie d'échantillonnage — règle écrite avant les résultats

### 3.1 Décomposition par paires (exacte)

La condition de § 1.2 est une intersection, sur les voisins B, de conditions qui ne dépendent que de la **pose relative**
de A et B, c'est-à-dire des seules articulations du chemin de A à B dans l'arbre (les articulations communes s'annulent
dans `T_AB`). L'espace des poses de toutes les articulations se réduit donc **sans perte** à un espace par paire :
1 à 3 DDL pour deux segments voisins, plus pour deux segments éloignés (main / cuisse : poignet, coude, épaule, colonne,
hanche = 13 DDL). Il n'y a pas de combinaison « oubliée » entre paires : chaque paire couvre toutes les combinaisons de
son chemin.

### 3.2 Échantillonnage par paire, niveaux emboîtés

- **Chemin de 1 à 3 DDL : grille régulière.** Par DDL d'étendue L : `n_0 = ⌈L / 24°⌉` intervalles, `n_k = n_0 · 2^k` au
  niveau k ; tous les nœuds de la grille, bornes comprises (donc toutes les butées et tous les coins de la boîte). Pas au
  niveau 2 : **≤ 6°**. Les grilles sont **emboîtées** (le niveau k contient le niveau k − 1).
- **Chemin de 4 DDL et plus : suite quasi aléatoire R_d** (Roberts, nombre d'or généralisé), `N_k = 1024 · 2^k` points
  (1 024, 2 048, 4 096), **emboîtés** (préfixes de la même suite) ; on y ajoute, à chaque niveau : le repos, la pose de
  référence, chaque DDL seul à chacune de ses butées, et les coins de la boîte de chaque articulation du chemin (les
  autres au repos).
- **Toujours** : repos, pose de référence ; projection des poses non admissibles (§ 2.2).
- **Criblage** : après le niveau 0, une paire dont la marge `d_B − d_A` reste ≥ **4 cm** sur les nœuds du ou des
  segments de coque concernés **que les autres paires n'entament pas déjà** (marge ≥ 2 × 0,25 cm au niveau 0) est
  écartée (elle n'entame rien à 4 cm près) ; ses entailles du niveau 0 sont gardées ; elle est listée avec sa marge
  minimale. Les autres paires passent aux niveaux 1 et 2.

  *Révision, avant toute enveloppe publiée (premier essai de mise au point sur le bras gauche, niveau 0).* La première
  formulation lisait la marge sur **tous** les nœuds candidats : comme ils comprennent la chair des voisins (le bras
  « voit » le thorax à moins de 16 cm), la marge y est toujours très négative et **aucune** paire n'était écartée
  (28 / 28). La lecture sur les nœuds que les autres paires laissent libres est celle qui dit si la paire change
  quelque chose ; elle ne retire rien de ce qui est déjà entamé (les entailles du niveau 0 restent), donc elle ne peut
  pas agrandir une enveloppe.
- **Paires calculées** : les paires des zones de compression (§ 1.2, révision 2) qui touchent un segment de coque
  calculé (gauche et tronc ; les zones droites entaillent le thorax et le bassin) — 55 paires (60 avant la révision 3). *Version d'origine,
  remplacée : tout segment contre chacun des 28 autres sites.*

### 3.3 Discrétisation de l'espace

- Grille des nœuds : pas **h = 0,5 cm**, alignée sur une grille globale (repère squelette au repos).
- Champs de distance signée de chaque site : **exacts aux nœuds** (plus proche point du maillage, arbres BVH ; signe par
  la normale), pas h, dans la boîte du site élargie de `D = 16 cm` (au-delà : 16 cm), lus en **interpolation trilinéaire**.
- Silhouette : champ de distance signée, même pas, dans le repère de la pose de référence.
- Nœuds candidats d'un segment : `0 ≤ d_A ≤ 16 cm` et dans le corps.
- Évaluation (n'en change aucun résultat) : la marge `d_B − d_A` d'un nœud n'est affinée que sous un **plafond de
  4,5 cm** (criblage à 4 cm ; le seuil `2 m` est bien en dessous) ; les blocs de 4 × 4 × 4 nœuds dont la borne basse
  (champ du voisin au centre du bloc − √3 × demi-diagonale − max de `d_A`) ne peut rien améliorer sous ce plafond sont
  sautés ; un test d'admissibilité (pose, paire de sites) est calculé une fois et partagé entre les paires.

### 3.4 Critère d'arrêt (convergence)

Pour chaque segment de coque, entre deux niveaux successifs (seuil de marge fixe `2 · 0,25 cm` pour comparer) :

- variation du **volume** de l'enveloppe ≤ **1 %** ;
- variation **maximale** d'une case de la carte des épaisseurs ≤ **0,25 cm**.

Le niveau 2 est le niveau de production. Un segment qui ne converge pas au niveau 2 reçoit le niveau 3 (grilles ≤ 3°,
8 192 points R_d) pour ses paires retenues ; s'il ne converge toujours pas, le contrôle de convergence échoue (dette
nommée, aucune valeur n'est retenue pour lui).

*Révision 4 — le critère porte sur la carte (après les niveaux 0 à 3 du calcul de production, révision 3).* Au niveau 3,
trois segments ne tiennent pas le critère d'origine, et c'est le **volume** qui les arrête : bassin 1,27 % (carte
0,15 cm, sous le seuil), avant-bras 3,19 % (31 nœuds, 3,9 cm³ d'un segment de 121 cm³ ; carte 0,75 -> 0,35 cm),
cuisse 5,45 % (carte 2,65 -> 0,70 cm). Ce qui reste à venir est à la pointe des doigts et de la main pendante
contre la cuisse et la hanche : à 60 cm des rotules lombaires, un pas de grille de 2,7° y déplace la main de
2,8 cm (attribution, § 7). Le critère jugeait deux grandeurs ; c'est l'épaisseur que la coque utilise, et la marge est
écrite sur elle. Il devient :

- **stricte** : variation de la carte ≤ 0,25 cm ;
- **géométrique** : variation de la carte ≤ la moitié de celle du pas précédent, et ≤ 1 cm. Si la variation au moins
  se divise par deux à chaque niveau, tout ce qui reste à venir est ≤ Δt (somme d'une suite de raison ½) : la marge
  `2 Δt` de § 3.5 le couvre deux fois ;
- le volume est publié à chaque niveau et sa **monotonie** reste contrôlée ; il ne juge plus.

Le choix des paires de niveau 3 reste celui de la règle d'origine (tout segment qui ne converge pas **strictement** au
niveau 2) : la révision ne retire aucun calcul. Ce qui n'est pas fait, écrit en dette (§ 10) : pousser la main pendante
aux niveaux 4 et 5 (≤ 1,5° puis ≤ 0,75° sur A1, 342 000 puis 2,7 millions de poses par paire, une douzaine de paires).

*Précision d'application (avant les résultats).* Une paire de niveau 3 a deux bouts : **tout segment calculé touché par
une paire de niveau 3** reçoit un instantané de niveau 3 (ses autres paires restent au niveau 2) et sa convergence est
jugée entre les niveaux 2 et 3. C'est plus strict que de garder le niveau 2 pour le second bout (on n'y jette pas des
poses calculées qui entament davantage). Le calcul est réparti en tâches indépendantes (paire, niveau, tranche de
poses) sur plusieurs processus Blender (`fr3d/blender/enveloppes_lancer.py`) : les niveaux étant emboîtés et les
minima cumulés, l'ordre des tâches ne change aucun nombre ; les niveaux 1 et 2 des paires écartées au criblage sont
calculés aussi mais **non utilisés** (ils sont listés dans l'artefact, `niveaux_calcules_non_utilises`).

### 3.5 Pourquoi l'enveloppe n'est pas sous-estimée — et la marge

« Sous-estimer », c'est rater une pose où un voisin entre : l'enveloppe calculée serait trop grande et la coque
traverserait le voisin. Trois arguments, dans cet ordre :

1. **Monotonie** : les ensembles de poses sont emboîtés ; ajouter des poses ne peut qu'entamer davantage. Le volume
   entamé **croît** avec le niveau, le volume de l'enveloppe **décroît** ; c'est contrôlé (une hausse = erreur).
2. **Convergence mesurée** (§ 3.4) : la variation entre les deux derniers niveaux borne, par la décroissance observée,
   ce que le niveau suivant changerait encore.
3. **Marge déclarée**, appliquée à l'enveloppe retenue (seuil `d_B − d_A ≥ 2 m_A`) :

        m_A = max( 0,25 cm ,  2 × Δt_A ,  Δ_grille )

   - 0,25 cm = h / 2 : la demi-maille d'un nœud du gabarit ;
   - `Δt_A` = variation maximale de la carte de A entre les deux derniers niveaux (facteur 2 : ce qui reste à venir
     si la variation au moins se divise par deux à chaque niveau — vérifié sur le segment de raffinement, § 3.6) ;
   - `Δ_grille` = écart maximal de la carte entre h = 0,5 et h = 0,25 cm sur le segment de raffinement (§ 3.6).

### 3.6 Raffinement sur un segment : le bras gauche

Le bras gauche (aisselle, coude, bras contre la hanche) est poussé au **niveau 3** pour toutes ses paires retenues
(grilles ≤ 3°, 8 192 points R_d) : on publie volume entamé et carte aux niveaux 0, 1, 2, 3 — la croissance puis la
convergence se lisent dans la suite. Le raffinement **spatial** (h = 0,25 cm, mêmes poses) est fait sur ses deux paires
voisines (thorax, avant-bras) ; il donne `Δ_grille`.

*Révision 4 bis — deux corrections du raffinement spatial (après le premier calcul).* (1) Le premier `Δ_grille` valait
5,26 cm : à h / 2, la silhouette n'est calculée que dans une boîte autour du bras, et la parité des rayons partait du
bord de cette boîte, qui coupe le corps — le champ disait « dehors » à l'épaule (−4,7 cm). Les rayons partent désormais
hors du maillage entier ; les champs à h = 0,5 cm n'étaient pas touchés (leurs boîtes contiennent tout le maillage).
(2) `Δ_grille` compare les cases où les deux grilles voient l'ossature du segment au **même rayon** (± h / 2) : ailleurs,
c'est une pièce fine vue à h / 2 seulement qui déplace le point de départ du rayon, pas l'enveloppe ; ces cases sont
comptées et publiées à part.

### 3.7 Révision 5 — le seuil est découplé de la convergence (écrite avant tout calcul de cette passe)

**Le mur.** L'assemblage s'est arrêté sur `avant_bras.L : seuil 2 m = 10.512 trop près du plafond 4.5 des marges
suivies`. La marge de § 3.5, `m = max(0,25 ; 2 Δt ; Δ_grille)`, fixe le seuil `d_B − d_A ≥ 2 m` qui DÉFINIT l'enveloppe ;
or `Δt` mesure la variation de la carte de cette même enveloppe d'un niveau à l'autre. Le critère est dans la mesure :
une pièce qui converge mal réclame un seuil plus grand, donc une enveloppe plus petite, jusqu'à dépasser ce qu'on sait
mesurer. C'est une circularité ; aucun réglage de ce couplage ne fait converger quoi que ce soit. La règle devient :

1. **Marge fixée d'avance, la même pour tous les segments : `m = 0,175 cm`**, seuil `d_B − d_A ≥ 0,35 cm`. Elle ne
   dépend plus ni de `Δt` ni de `Δ_grille`. **Le plafond de 4,5 cm ne bouge pas** (le relever ferait passer « tout
   libre » sans bruit) ; un segment qui le dépasserait encore serait une information, pas une erreur à contourner.
2. **La convergence se juge sur le champ, pas sur le volume** (un volume dépend du seuil), entre les deux derniers
   niveaux retenus pour le segment :
   - **carte** : variation maximale d'une case de la carte des épaisseurs (calculée au seuil fixe de 0,35 cm) ≤ **0,25 cm** ;
   - **stabilité du champ** : sur les nœuds candidats dont la marge `d_B − d_A` est sous le plafond à l'un des deux
     niveaux, le **99e centile** de `|s_k − s_{k−1}|` ≤ **0,25 cm** (le maximum est publié).
   Les deux ensemble = **convergé**. Le volume est publié à chaque niveau, sa monotonie reste contrôlée ; il ne juge
   pas. Le mode « géométrique » de la révision 4 est retiré.
3. **Statuts** d'un segment : `convergé` (2 tenu) ; `borne supérieure` (2 non tenu au dernier essai autorisé) ;
   `reporté` (pas calculé dans cette passe, avec sa raison). Le contrôle de convergence n'accepte `borne supérieure` que
   pour un segment nommé dans la règle avec son essai maximal, **et avec sa preuve de complétude écrite** (ci-dessous),
   et `reporté` qu'avec une raison.

   *Correction (Pepper, 2026-12-08) — la carte la plus fine n'est pas une valeur sûre.* Plus de poses ne peuvent que
   l'entamer davantage : la carte la plus fine **majore** l'enveloppe vraie. C'est exactement pourquoi elle n'est pas
   sûre : une pose manquée laisse libre un espace qui ne l'est pas, l'enveloppe est trop grande, et une coque dessinée
   dessus **touche**. La formulation d'origine (« on garde la carte la plus fine […], c'est donc une borne supérieure »,
   présentée comme une valeur à retenir) est fausse en ce qu'elle laissait croire à une borne utilisable. Une carte non
   convergée n'est utilisable que si l'échantillonnage est **démontré complet** pour la région qui bouge (par exemple :
   la pose qui réalise le contact le plus profond est atteinte, pas seulement approchée). Le statut `borne supérieure`
   doit donc nommer cette preuve ; sans elle, l'assemblage le refuse et le segment reste non convergé.
4. **Le raffinement spatial (§ 3.6) ne nourrit plus aucune marge.** Après la correction de la révision 4 bis, ses
   tâches n'ont pas été recalculées jusqu'au bout (81 sur 302) ; il n'est pas refait dans cette passe (dette, § 10).

**Vérification d'abord (étape 2).** Les segments déjà stables et l'avant-bras — cou, pied, tibia, bras, avant-bras,
thorax, tête, bassin — sont ré-assemblés sur le cache avec le seuil fixe, et comparés au seuil couplé tel qu'il
s'appliquait à eux : `2 × max(0,25 ; 2 Δt)` = 0,5 cm pour tout segment dont `2 Δt ≤ 0,25` (le `Δ_grille` de 5,26 cm,
faux, est écarté de la comparaison : avec lui, tout seuil dépassait le plafond). **Règle d'arrêt absolue : si un
segment bouge de plus de 1 % en volume entre les deux seuils, la passe s'arrête là** (pas d'étape 3) et le chiffre est
publié.

**Cuisse gauche (étape 3), règle d'arrêt écrite avant le calcul.** Ce qui la fait encore bouger au niveau 3 est la main
et les doigts pendants (bras contre la hanche, colonne seule) : à ~60 cm des rotules lombaires, un pas de grille de θ°
y déplace le bout des doigts de ~1,05 θ cm.
- **Pas plancher : 0,20 cm** de déplacement du nœud le plus éloigné entre deux poses voisines de la grille. Il
  demanderait ≈ 0,19° sur A1 (≈ 2 × 10⁸ poses par paire) : il n'est **pas atteignable** ; l'essai est borné par le
  nombre, pas par le plancher.
- **Essais : un seul**, le niveau 4 (grilles ≤ 1,5°, 342 000 poses par paire A1) sur les paires retenues de la cuisse
  gauche ; leur autre bout (bassin, tibia, main…) garde son niveau.
- **Si le critère 2 n'est pas tenu au niveau 4** : la carte du niveau 4 est la plus fine, statut **`borne supérieure`**
  — seulement avec une preuve de complétude écrite (point 3, correction de Pepper) ; sans elle, la cuisse reste non
  convergée et aucune carte n'est publiée pour elle.
- `main.L` (et les doigts) **ne sont pas dans cette passe** : statut `reporté`, raison « échantillonnage de surface,
  passe à part » ; les paires main / doigts contre la cuisse et le bassin restent calculées (elles entaillent la cuisse
  et le bassin : les retirer agrandirait ces enveloppes).

*Révision 5 bis — précisions d'application, écrites et committées avant tout calcul de la passe de découplage.* Le texte
ci-dessus ne tranchait pas quatre points ; ils le sont ici, avant de lire le moindre chiffre.

1. **Le champ comparé.** `s` est, pour chaque nœud candidat, le minimum sur les paires de `d_B − d_A`, tel que les
   tâches l'ont gardé : lu dans **[−1 cm ; plafond]**. Sous −1 cm un nœud est figé et n'est plus suivi (§ 3.3, sa valeur
   n'est pas exacte), au-dessus du plafond (4,5 cm) sa marge n'est pas affinée (un nœud jamais passé sous le plafond
   vaut le plafond). Les nœuds jugés sont les candidats dont `s` est sous le plafond à l'un des deux niveaux ; un nœud
   qui passe sous le plafond compte pour (plafond − s), ce qui sous-estime son écart réel : c'est le seul biais, publié.
2. **Le seuil couplé de la comparaison (étape 2).** `2 × max(0,25 ; 2 Δt)`, où Δt est la variation maximale d'une case
   entre les deux derniers niveaux **des cartes au seuil 0,5 cm** (celles qui ont produit Δt dans le calcul d'origine),
   aux niveaux retenus par la règle d'origine (3 pour un segment touché par une paire de niveau 3, 2 sinon). Les deux
   gabarits sont lus sur le **même** champ `s`, seul le seuil change. Écarts publiés : volume en %
   (`(V_fixe − V_couplé) / V_couplé`, c'est lui qui juge à 1 %), et pour la carte : l'écart maximal d'une case (cm) et
   l'écart de l'épaisseur moyenne des cases (%). Le choix des paires de niveau 3 reste lu au seuil 0,5 cm, comme il a
   été fait (la révision 5 ne retire aucun calcul).
3. **L'essai de la cuisse (étape 3).** Les tâches du niveau 4 ne calculent que le côté `cuisse.L` des paires retenues
   de la cuisse ; dans l'assemblage, ces paires sont lues au niveau 4 pour la cuisse et à leur niveau (3) pour l'autre
   bout. Sa convergence est jugée entre les niveaux 3 et 4. **Nombre d'essais : un, et un seul calcul** ; s'il échoue
   pour une cause technique (tâche en erreur), il est relancé une fois sur la même hypothèse, jamais avec d'autres
   paramètres. Le niveau 5 (≤ 0,75°, 2,7 millions de poses par paire) n'est pas tenté.
   *FR3DV2-32 — ligne de cuisse.L, à jour (artefact du 2026-12-13).* La **borne passe de 4 à 5**
   (`REGLE["borne_superieure"]`) : après le déplacement du pouce de FR3DV2-27, le champ p99 du pas 3 → 4 valait
   0,2499 → **0,2508 cm**, au-dessus du seuil prudent 0,25 cm (§ 3.9), et le témoin `B4_poignet/L/pronation`
   (`FR2_sq_main_pouce_cmc_manchon.L / FR2_sq_hanche_coque_haut.L`) n'était plus recoupé. Le **balayage complet des
   niveaux 4 et 5** (source : FR3DV2-32, 8 069 / 8 069 tâches, `erreurs: []`, 404 103,7 s de calcul, 2026-12-12/13 ;
   calcul payé, non relancé) donne, k1 → k5, `champ_p99_cm` = 1,5173 / 1,0668 / 0,5368 / **0,2508** / **0,0713 cm** :
   au pas 4 → 5 le champ tombe à **0,0713 cm** (≤ 0,25) et la carte ne varie plus que de 0,15 cm (≤ 0,25), donc
   cuisse.L est **`convergé`**, le témoin de pronation est recoupé et le marqueur d'échec attendu est **retiré**
   (`TEMOINS_NON_RECOUPES_ATTENDUS = {}`). Aucun seuil ne bouge, `segment_affinage` non plus. L'essai passe par
   **chaque** niveau jusqu'à la borne (4 puis 5) : le lanceur calcule les niveaux manquants (un niveau ne porte que ses
   poses nouvelles) et l'assemblage juge le dernier pas 4 → 5, pas 3 → 5. Coût mesuré et clôture : § 7.8 et § 7.9.
4. **`main.L`** reste dans l'artefact avec son gabarit et sa carte calculés comme pour les autres segments, mais statut
   `reporté` : rien n'en est publié dans la vue, et ses chiffres ne sont pas une enveloppe.

### 3.8 Révision 6 — preuve de complétude par borne de Lipschitz (écrite et committée avant tout calcul)

**Pourquoi.** Une case de la carte qui bouge entre les deux derniers niveaux ne dit pas si le dernier niveau est juste :
la grille approche le contact le plus profond sans le contenir (§ 7.3). Pepper l'a rappelé : la carte la plus fine
majore l'enveloppe, et une pose manquée laisse libre un espace qui ne l'est pas. La révision 6 **prouve**, case par case,
que la carte du dernier niveau est la vraie, ou elle échoue.

**Ce qu'il faut prouver.** Un nœud `x` est dans l'enveloppe si `s(x) ≥ 0,35 cm` (seuil fixe), où `s(x)` est le minimum sur
les paires et sur les poses **admissibles** de `f_p(q, x) = d_B(T_AB(q) x) − d_A(x)`. La grille donne `s_n(x)`, valeur
atteinte en des poses admissibles, donc `s(x) ≤ s_n(x)` **toujours**. Conséquence : un nœud que la grille met hors de
l'enveloppe en est vraiment hors (sa pose témoin est réelle), et **la carte du dernier niveau ne peut pas être trop
pessimiste**. Elle peut seulement être trop généreuse. La seule chose à prouver est donc : pour chaque nœud que la
grille met **dans** l'enveloppe, aucune pose admissible ne donne `f_p < 0,35 cm`.

**La borne (mesurée, pas supposée).** Pour une paire de DDL `θ` (degrés convertis en radians) :

    |f_p(q, x) − f_p(q', x)| ≤ L_p(x) · ‖q − q'‖₂ ,   L_p(x) = K_B · ‖G_p(x)‖₂   (cm/rad)

- `K_B` : constante de Lipschitz **du champ** de `B` tel qu'il est lu (interpolation trilinéaire de valeurs aux
  nœuds) : `√(Kx² + Ky² + Kz²)`, avec `Ki` = plus grand écart entre deux nœuds voisins selon l'axe `i`, divisé par `h`,
  bord de la boîte compris (au-delà, le champ vaut sa valeur par défaut). Mesurée sur le cache, champ par champ.
- `G_p(x)_j` : borne du **bras de levier** de `x` pour le DDL `j`, en cm/rad. Chaque lien de l'arbre est une suite de
  rotations autour d'un même centre `c_ℓ` (§ 2.1), et un DDL tourne d'un angle `facteur × θ_j` (facteur = part de la
  rotule, § 2.1, le plus grand des côtés + et −). La vitesse du point est donc au plus `facteur × |z − c_ℓ|`, où `z` est
  le point après les rotations des liens en aval. Les rotations conservent la distance à leur centre, et l'inégalité
  triangulaire donne, en remontant les seuls liens balayés depuis le bout de la chaîne :
  `D_premier = |x − c_premier|`, puis `D_ℓ = D_aval + |c_aval − c_ℓ|`. Du côté de `B`, on part du dernier `D` du côté
  de `A` (ou de `|x − c|` s'il n'y en a pas) et on continue de même. `G_j = facteur_j × D_lien(j)`. Un test unitaire
  vérifie la borne par différences finies en des poses tirées au hasard.

**L'admissibilité.** Une cellule de l'espace des poses est **certifiée non admissible** si le test de la paire elle-même
(§ 2.2, points de celui des deux sites qui en a le moins) y échoue partout : `g(c) + L_g · r < −τ`, où `g` est la plus
basse valeur du champ du voisin aux points posés au centre `c`, `r` le rayon de la cellule et `L_g = K × max des
‖G(point)‖`. C'est une condition suffisante : un seul test violé suffit à rendre une pose non admissible.

**Le branch-and-bound** (par segment, par paire, pour tous les nœuds à prouver à la fois) :
1. La boîte des butées de la paire est découpée selon la grille du niveau 0 ; chaque cellule porte les nœuds encore à
   prouver.
2. Au centre `c` de la cellule, de rayon `r` (norme euclidienne de la demi-diagonale, en radians) : un nœud est
   **élagué** si `f(c, x) − L(x) · r ≥ 0,35 cm`. Les nœuds restants sont **élagués ensemble** si la cellule est certifiée
   non admissible.
3. Un nœud qui reste et dont `L(x) · r ≤ 0,05 cm` atteint une **feuille** (le pas du brief : `L · h ≤ 0,05 cm`). Si le
   centre est admissible (test complet de § 2.2) et que `f(c, x) < 0,35 cm`, c'est un **contre-exemple** : une pose
   admissible que la grille a manquée met le nœud hors de l'enveloppe. Sinon, la feuille est **indécise** et le nœud
   n'est prouvé qu'à `f(c, x) − L(x) · r` près.
4. Sinon, la cellule est coupée en 8 (chaque DDL en deux) et l'on recommence.
5. **Budget** : 3 × 10⁶ cellules évaluées par paire et par segment, et 40 minutes de calcul par segment. Au-delà, la
   certification **échoue**.

Pour chaque nœud, `s_bas(x) = min(0,35 ; plus basse borne de ses feuilles indécises)` : **aucune pose admissible ne
donne moins**. C'est la preuve, à la tolérance 0,05 cm près.

**Quels nœuds, quelles cases.** Les cases jugées sont **toutes** celles dont la variation entre les deux derniers niveaux
dépasse 0,25 cm, pas seulement les trois listées dans le brief. Pour chacune, les nœuds à prouver sont les 8 voisins
(interpolation trilinéaire) de chaque échantillon du rayon, de `r_in` jusqu'au bord de la case au dernier niveau, qui
sont dans l'enveloppe à ce niveau. Toutes les paires du segment sont prouvées, y compris celles écartées au criblage.

**Verdict d'une case.** `e_n` : l'épaisseur de la case au dernier niveau. `e_bas` : l'épaisseur relue sur le champ
`min(s_n, s_bas)`. C'est la plus petite épaisseur compatible avec la preuve.
- **contre-exemple** sur un nœud de la case → **certification échouée** (la carte du dernier niveau est trop généreuse) ;
- sinon, `e_n − e_bas ≤ 0,25 cm` (la tolérance de la carte, § 3.7) → **carte certifiée** : la valeur du dernier niveau
  est une mesure, pas un défaut. Si elle vaut 0, c'est un **contact réel** : la pose témoin de la grille est admissible
  et entame la case jusqu'à l'ossature ;
- sinon → **certification échouée** (intervalle trop large), avec `e_bas` et `e_n` publiés.

Il n'y a pas d'issue « case libre, niveau trop pessimiste » : c'est impossible (ci-dessus).

**Statut.** `convergé sur preuve` : le critère 2 de § 3.7 est tenu sur toutes les cases **sauf** celles qui dépassent
0,25 cm, et chacune de celles-ci est **certifiée** par la preuve ci-dessus, inscrite dans l'artefact (méthode, `K`, `L`
maximal, cellules évaluées, élaguées, non admissibles, feuilles, contre-exemples, `e_n`, `e_bas`). Le contrôle 6 vérifie
que les cases certifiées sont exactement celles qui dépassent, que chacune a `e_n − e_bas ≤ 0,25` et zéro
contre-exemple, et que le champ tient (p99 ≤ 0,25 cm). Une preuve qui ne s'écrit pas ne s'invoque pas.

*Précision ajoutée après le commit de la révision 6, pendant le codage, avant tout chiffre.* Un DDL réparti sur
plusieurs rotules (A1 : 4 rotules ; A4 : 2) les tourne **toutes** à la fois. Sa borne est donc la **somme** sur les liens
qui le portent : `G_j = Σ_ℓ facteur_ℓ,j × D_ℓ`, et non `facteur × D_lien(j)` comme écrit plus haut. Le test par
différences finies l'a montré sur la première écriture du code (vitesse mesurée 26,5 cm/rad contre une borne de
10,9 cm/rad). Le test garde ce cas.

**Ordre et arrêts.** D'abord `avant_bras.L` (niveau 3). Si une de ses cases échoue : arrêt, la cuisse n'est pas lancée.
Sinon, `cuisse.L` : ses paires retenues ont-elles 3 DDL au plus (vérifié dans l'artefact avant de lancer) ; essai unique
au niveau 4 (§ 3.7), puis la même preuve sur ses cases au niveau 4 ; le statut ne s'obtient que sur preuve. Ensuite
l'assemblage.

### 3.9 Correction de `s_bas` et règle prudente (écrites et committées avant tout calcul de cette passe)

**La faute (relevée par Tony, 2026-12-08).** Dans la première écriture du code de la révision 6, la borne basse d'un
nœud `s_bas` **démarrait à la valeur du seuil** (0,35 cm) et n'était abaissée que par une feuille indécise. Une case où
« rien n'a abaissé la borne » s'affichait donc à 0,35, comme si elle était prouvée. Or c'est souvent **qu'aucune feuille
n'a été examinée** : au calcul du § 7.4, le budget a sauté sur la première paire, et les 9 autres n'ont jamais été
évaluées. C'est la même faute que la circularité du départ : **une valeur par défaut qui ressemble à une garantie**.

**La correction, dans le code et dans le contrôle.**
- Un nœud est **« non prouvé »** (NaN) par défaut.
- Il ne reçoit une borne que si **toutes** les paires du segment ont **fini** leur recherche (pile vidée, sans
  dépassement de budget). Alors seulement, la plus basse borne de ses feuilles indécises borne quelque chose, ou, s'il
  n'en a aucune, il est prouvé ≥ seuil.
- **Une recherche interrompue ne borne rien**, pas même par ses feuilles déjà examinées : des cellules restent dans la
  pile.
- La preuve porte une version (2) et l'état de chaque paire (`finie`). Le contrôle 6 refuse toute preuve d'avant la
  correction, toute paire non finie et tout nœud non prouvé. Chaque refus a son test rouge.

**La règle prudente (Pepper, sans marge ajoutée).** Pour un segment qui ne converge pas :
- **Poches.** Ce sont les cases qui perdent plus de 0,25 cm entre les deux derniers niveaux. Leurs nœuds sont ceux de
  § 3.8 : les voisins trilinéaires du rayon, dans l'enveloppe au dernier niveau.
- **Valeur prudente** d'un nœud = **min(plus petite marge admissible observée, plus petite borne basse réelle)**.
  « Réelle » veut dire calculée par une recherche finie. Sans borne réelle, le nœud est **« non prouvé »**.
- Un nœud **non prouvé, ou sous le seuil, sort de l'enveloppe** : il n'est plus dans le gabarit. Les poches sont relues
  sur ce champ, et la cause d'une case qu'elle change est « zone de compression (règle prudente) ».
- Statut : **`poches retirées (règle prudente)`**. Il n'est admis **que si le champ tient** (p99 ≤ 0,25 cm au dernier
  pas, § 3.7) : la règle retire les poches de la carte, elle ne répare pas un champ instable.
- Le contrôle 6 vérifie trois choses : les poches sont exactement les cases qui bougent ; aucun nœud non prouvé n'est
  gardé, et aucun nœud sorti n'est dans le gabarit ; l'épaisseur prudente de chaque poche est celle de la carte
  publiée. Chacune a son test rouge.
- Ce statut n'est pas une preuve. Les nœuds qui sortent **sortent par prudence, pas par mesure**.

**cuisse.L, passe légère : grille seule, pas de branch-and-bound.** Sa carte est lue au seuil fixe (`m = 0,175 cm`,
seuil `2 m = 0,35 cm`) entre les niveaux 2 et 3, et la règle prudente lui est appliquée telle qu'écrite ci-dessus.
**Le chiffre est déjà publié (§ 7.2)** : champ p99 = 0,30 cm au pas 2 → 3, au-dessus de 0,25. La règle prudente n'y est
donc **pas admise** au niveau 3 : la grille ne suffit pas, et elle justifie l'essai déjà écrit (§ 3.7). C'est **un
essai**, au niveau 4, côté cuisse, avec le même critère au pas 3 → 4 puis la même règle prudente. Pas plancher 0,20 cm
(non atteignable, l'essai est borné par le nombre). Aucun pavage fin. Si le champ ne tient toujours pas au niveau 4, la
cuisse n'a **pas** de statut admis, l'assemblage ne s'écrit pas, et la ligne rouge reste nommée.

## 4. Marges

| marge | valeur | où |
|---|---|---|
| τ (pénétration tolérée pour l'admissibilité) | 0,3 cm | § 2.2 ; sens prudent |
| m (épaisseur retirée de chaque côté d'un médiateur) | **0,175 cm, fixe** (révision 5) ; avant : `max(0,25 ; 2 Δt_A ; Δ_grille)` | § 3.7 |
| silhouette | 0 | la coque peut aller jusqu'à la peau de référence |
| ossature du segment | 0 | la coque est fixée à son os |

## 5. Axes de la carte des épaisseurs

| segment | axe (proximal -> distal) |
|---|---|
| bassin | milieu des centres de hanche C1 -> centre de la rotule r1 de A1 |
| thorax | rotule r4 de A1 -> rotule r1 de A4 |
| cou | rotule r1 de A4 -> rotule r2 de A4 |
| tête | rotule r2 de A4 -> sommet du crâne (z = 160) |
| bras | centre B2 -> centre B3 |
| avant-bras | centre B3 -> centre B4 |
| main | centre B4 -> milieu des centres MCP des quatre doigts (B5) |
| cuisse | centre C1 -> centre C2 |
| tibia | centre C2 -> centre C3 |
| pied | centre C3 -> centre C4 |

Secteur 0 = la direction perpendiculaire à l'axe la plus proche de l'avant (−Y) — de haut (+Z) pour le pied — puis
sens direct autour de l'axe. Chaque case porte son nom anatomique (avant, arrière, médial, latéral, haut, bas), lu sur
sa direction au repos. On publie deux minima par segment : sur toute la carte, et sur le **corps du segment**
(t de 0,2 à 0,8, là où iront les plaques rigides) ; une case dont le rayon ne rencontre pas l'ossature du segment est
« hors ossature » et n'entre pas dans les minima.

## 6. Contrôles (`étape FR3DV2-24 — 1.` à `— 8.`, `controles_enveloppes` de `build.py`)

| # | propriété | ce qui est vérifié, sur l'artefact versionné, en Python pur |
|---|---|---|
| 1 | butées | les bornes de chaque DDL sont égales à celles relues dans les artefacts cités |
| 2 | enveloppe non vide | chaque segment de coque a un gabarit non vide et une carte complète |
| 3 | incluse dans la silhouette | chaque nœud du gabarit, porté par la pose de référence (recalculée en Python), tombe dans la silhouette (gabarit de la silhouette versionné) |
| 4 | aucune pénétration | aux poses témoins de chaque paire retenue (recalculées en Python depuis les DDL) : aucun point de l'ossature du voisin, aucun nœud de l'enveloppe du voisin, ne tombe sur un nœud intérieur du gabarit |
| 5 | cardinalité | nombre d'échantillons de chaque paire et de chaque niveau = formule de § 3.2 ; pas ≤ 6° au niveau retenu ; repos admissible |
| 6 | convergence | monotonie (volume entamé croissant) ; statut de la révision 5 (§ 3.7) redonné par la règle : `convergé`, `borne supérieure` (segment nommé, à son essai), `reporté` (avec sa raison) ; tout autre cas échoue |
| 7 | marge | `m` appliquée = la marge fixe de la révision 5 (0,175 cm), gabarit extrait au seuil 2 m |
| 8 | recoupement | pour chaque entrée de la table des dégagements dont un témoin est sur un segment calculé : épaisseur de l'enveloppe le long de la normale ≤ moitié du dégagement + h / 2 |

Chaque contrôle a sa preuve du rouge (test qui échoue quand le contrôle est neutralisé), § 9.

## 7. Passe de découplage (révision 5)

### 7.1 Seuil couplé contre seuil fixe — documentation du biais, ne juge plus

*Décision de Tony (2026-12-08, après le premier tour) : cette comparaison ne sert plus de test.* Les valeurs au seuil
couplé étaient elles-mêmes biaisées par le seuil (l'avant-bras à +186,7 % est le seuil couplé qui mangeait
l'enveloppe) ; on ne juge pas un calcul neuf contre un calcul faux. Elle reste ici comme mesure du biais. L'option A est
retenue : `m = 0,175 cm` fixe, pas de retour à 0,25 cm. Le test est celui de § 7.2.

Calculée sur le cache et les résultats des tâches existants (rien de recalculé), code `e6b44da` (révision 5 et 5 bis
committées avant le calcul), en 14 s :

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/enveloppes.py -- --mode final \
        --cache out/enveloppes --resultats out/enveloppes/resultats --comparer <fichier>

Chiffres bruts : `fr3d/articulations/enveloppes_decouplage.json`. Même champ `s`, aux niveaux retenus par la règle
d'origine ; seul le seuil change. Le seuil couplé redonne exactement l'état antérieur (bras.L 3 831 nœuds au niveau 3,
tibia.L 6 358, thorax 35 628 : les nombres du premier assemblage).

| segment | niveau | Δt (cartes à 0,5 cm) | seuil couplé | volume couplé (cm³) | volume au seuil fixe 0,35 cm (cm³) | écart volume | carte : écart max d'une case | carte : écart de l'épaisseur moyenne |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| cou | 2 | 0,05 | 0,5 | 34,9 | 57,8 | **+65,6 %** | 3,25 cm | +36,0 % |
| pied.L | 2 | 0,05 | 0,5 | 173,6 | 204,8 | **+17,9 %** | 0,25 cm | +27,0 % |
| tibia.L | 3 | 0,00 | 0,5 | 794,8 | 839,0 | **+5,6 %** | 1,15 cm | +5,2 % |
| bras.L | 3 | 0,05 | 0,5 | 478,9 | 506,5 | **+5,8 %** | 2,35 cm | +6,5 % |
| avant_bras.L | 3 | 0,35 | 1,4 | 48,9 | 140,1 | **+186,7 %** | 3,35 cm | +438,8 % |
| thorax | 3 | 0,05 | 0,5 | 4 453,5 | 4 635,4 | **+4,1 %** | 1,15 cm | +6,3 % |
| tête | 2 | 0,00 | 0,5 | 2 365,8 | 2 401,9 | **+1,5 %** | 3,15 cm | +5,1 % |
| bassin | 3 | 0,15 | 0,6 | 555,3 | 668,3 | **+20,4 %** | 4,60 cm | +29,3 % |

Au premier tour, les huit segments dépassant 1 %, la passe s'est arrêtée là (règle de § 3.7, écrite avant). Cette
règle est retirée par la décision ci-dessus ; elle ne compte plus.

**Lecture.** Ce n'est pas la convergence qui bouge : au seuil fixe, le champ est aussi
stable qu'au seuil couplé (99e centile de `|s_3 − s_2|` : thorax 0,016 cm, bras 0,011, bassin 0,053, tibia 0,0003 ;
seuls la cuisse, 0,30 cm, et la carte de l'avant-bras, 1,10 cm, ne tiennent pas). C'est le **seuil lui-même** qui
déplace la frontière : abaisser `2 m` de 0,5 à 0,35 cm ajoute tous les nœuds dont `s` est dans [0,35 ; 0,5[, une
coquille le long de chaque plan médiateur. Là où le médiateur est presque parallèle au rayon de la carte (cou contre
thorax et tête, bassin contre les lombaires et la cuisse), 0,15 cm de seuil font plusieurs centimètres d'épaisseur. La
règle « ≤ 1 % entre les deux seuils » mesure donc la sensibilité de l'enveloppe au seuil, et non la santé du
découplage ; avec ce critère, un seuil fixe sensiblement différent de 0,5 cm ne pouvait pas passer pour le cou, le
pied ou le bassin.

### 7.2 Le test : convergence n → n+1 au seuil fixe — avant_bras.L ne converge pas, la passe s'arrête

**Point de méthode, vérifié avant de conclure.** Les tâches ne dépendent d'aucun seuil : chacune garde, pour chaque
nœud, la marge minimale `d_B − d_A` sur ses poses, exacte sous le plafond de 4,5 cm. La carte au seuil fixe (0,35 cm)
se lit donc sur le cache tel qu'il est, sans aucune pose manquante. La seule trace du seuil couplé est le **choix des
paires de niveau 3** (fait au seuil 0,5 cm, § 3.4) : cou, pied et tête sont jugés entre les niveaux 1 et 2, les autres
entre 2 et 3 (« les deux derniers niveaux retenus », § 3.7). Aucun balayage n'a été relancé.

Critère de la révision 5 (§ 3.7, point 2), appliqué tel qu'écrit : carte ≤ 0,25 cm **et** p99 du champ ≤ 0,25 cm. Calcul
sur le cache en 14 s (même commande, `--comparer`) ; chiffres bruts, cases qui bougent et leur cause :
`fr3d/articulations/enveloppes_decouplage.json`, clé `convergence_seuil_fixe`.

| segment | pas | carte : variation max (≤ 0,25) | champ : p99 (≤ 0,25) | champ : max | nœuds suivis | volume au seuil fixe (cm³) | verdict | biais couplé / fixe (§ 7.1, documentation) |
|---|---|---:|---:|---:|---:|---:|---|---:|
| cou | 1 → 2 | 0,05 | 0,001 | 0,055 | 79 123 | 58,0 → 57,8 | **convergé** | +65,6 % |
| pied.L | 1 → 2 | 0,00 | 0,010 | 0,064 | 8 262 | 204,8 → 204,8 | **convergé** | +17,9 % |
| tibia.L | 2 → 3 | 0,00 | 0,0003 | 0,022 | 29 233 | 839,0 → 839,0 | **convergé** | +5,6 % |
| bras.L | 2 → 3 | 0,05 | 0,011 | 0,055 | 75 739 | 506,9 → 506,5 | **convergé** | +5,8 % |
| avant_bras.L | 2 → 3 | **1,10** | 0,097 | 0,454 | 26 498 | 143,9 → 140,1 | **non convergé** | +186,7 % |
| thorax | 2 → 3 | 0,05 | 0,016 | 0,117 | 157 258 | 4 637,9 → 4 635,4 | **convergé** | +4,1 % |
| tête | 1 → 2 | 0,05 | 0,038 | 0,077 | 42 077 | 2 402,1 → 2 401,9 | **convergé** | +1,5 % |
| bassin | 2 → 3 | 0,10 | 0,053 | 0,369 | 142 499 | 674,3 → 668,3 | **convergé** | +20,4 % |

**avant_bras.L : carte 1,10 cm > 0,25 cm, non convergé.** Le champ, lui, tient (p99 0,097 cm). Ce sont quelques cases
de la carte qui bougent, et elles ont toutes la même origine, l'avant-bras pendant contre la hanche (zone « bras contre
la hanche », colonne A1 seule) :

| case | niveau 2 → niveau 3 | cause au niveau 3 |
|---|---|---|
| t = 0,3, médial-avant | 2,10 → 1,00 cm | bassin |
| t = 0,4, avant | 0,85 → 0,00 cm | bassin |
| t = 0,5, arrière | 1,35 → 1,00 cm | cuisse.L |

C'est le mécanisme de la cuisse (§ 3.4, révision 4) : à 40–60 cm des rotules lombaires, un pas de grille de A1 déplace
beaucoup le bassin et la cuisse par rapport à l'avant-bras pendant. **La passe s'arrête ici, comme demandé** : l'étape
3 (cuisse.L au niveau 4) n'est pas lancée, aucun essai n'est consommé, et l'assemblage n'est pas tenté.
L'assemblage le refuserait de toute façon : il exige un statut pour chaque segment, et la règle ne nomme pas
l'avant-bras en « borne supérieure ». `enveloppes.json` reste donc absent.

**À discuter, pas tranché ici.** La règle écrite (§ 3.7) ne donne d'essai qu'à `cuisse.L`. Pour l'avant-bras, les options
qui se présentent sont les suivantes :
(a) lui donner le même traitement que la cuisse : un essai au niveau 4 sur ses paires retenues contre le bassin et la
cuisse, de son côté seulement, avec « borne supérieure » s'il ne tient pas ;
(b) le déclarer « borne supérieure » au niveau 3, sans calcul de plus — *option retirée* : la carte la plus fine majore
l'enveloppe, elle n'est pas sûre sans preuve de complétude (correction de Pepper, § 3.7 point 3).
**Coût estimé de (a)**, mesuré sur les durées du niveau 3 : avant_bras.L / bassin 578 s et avant_bras.L / cuisse.L 441 s
de calcul pour 38 580 poses chacune. Le niveau 4 a 8 fois plus de poses, soit environ 4 600 + 3 500 ≈ 8 100 s de calcul,
≈ 15 à 20 min sur 12 processus Blender. On peut le lancer avec le même lanceur, en même temps que l'essai de la cuisse
(niveau 3 de ses 8 paires retenues : 3 690 s, donc ≈ 30 000 s de calcul au niveau 4, ≈ 45 min sur 12 processus).

### 7.3 Hypothèse des coins de l'amplitude — réfutée, la passe s'arrête

*Hypothèse (brief du 2026-12-08)* : la grille n'échantillonnerait pas les coins de l'amplitude ; le contact le plus
profond de l'avant-bras avec la hanche serait en bout d'amplitude (épaule × coude en butée), et chaque niveau plus fin
s'en approcherait. *Test écrit dans le brief* : ajouter les combinaisons de butées épaule (3 DDL) × coude aux poses des
paires `avant_bras.L / bassin` et `avant_bras.L / cuisse.L`, refaire la carte au seuil fixe, et mesurer la convergence
2 → 3 : sous 0,25 cm, l'hypothèse est confirmée ; sinon, arrêt, et la cuisse n'est pas lancée.

**Ce que l'artefact dit avant le test (vérifié).** Ces deux paires sont de la zone « bras contre la hanche » : leurs DDL
sont **A1 seule** (flexion, inclinaison, rotation de la colonne), bras pendant (révision 3) ; l'épaule et le coude n'en
sont pas. Les **8 coins** de leur boîte de butées sont dans la grille **à chaque niveau** (8 / 8 aux niveaux 2 et 3 ;
§ 3.2, « bornes comprises »). Les coins épaule × coude sont donc des poses **hors** de l'espace de ces paires. Le test est
fait en mesure seulement : `fr3d/blender/enveloppes.py --coins`, rien n'entre dans `enveloppes.json`, la règle des
paires ne change pas. Une seule passe, 10 s sur le cache. Chiffres : `fr3d/articulations/enveloppes_coins.json`.

| avant_bras.L, niveau 2 → 3 au seuil fixe | carte : variation max | champ : p99 | volumes 2 / 3 (cm³) | verdict |
|---|---:|---:|---:|---|
| avant (§ 7.2) | 1,10 cm | 0,097 cm | 143,9 / 140,1 | non convergé |
| après les 16 coins épaule × coude | **1,10 cm** | **0,097 cm** | 143,9 / 140,1 | **non convergé** |

Coins : 16 par paire, 15 admissibles, 1 non admissible projeté sur le bord (par paire). Ils entaillent plus
profondément 6 967 nœuds (bassin) et 2 537 nœuds (cuisse), tous déjà hors de l'enveloppe ; aucune case de la carte ne
change. **L'hypothèse, sous cette forme, est réfutée ; la passe s'arrête, la cuisse n'est pas lancée** (0 essai
consommé).

**Où est le contact le plus profond (diagnostic, même passe).** Pour les nœuds des rayons des trois cases qui bougent,
la pose qui donne la marge minimale :

| case | paire | niveau 2 : pose (flex, incl, rot) → marge | niveau 3 : pose → marge | position dans la boîte |
|---|---|---|---|---|
| t = 0,3, médial-avant | bassin | (5,7 ; **37,0** ; −35,4)° → 0,46 cm | (13,9 ; **37,0** ; −41,3)° → 0,27 cm | inclinaison en butée, le reste à mi-course (face, sur la grille) |
| t = 0,4, avant | bassin | (49,3 ; 27,8 ; **−47,2**)° → −0,33 cm | même pose → −0,33 cm | rotation en butée (face) ; inchangée |
| t = 0,4, avant | cuisse.L | (58,3 ; 35,8 ; −45,8)° → −0,09 cm | (61,9 ; 36,4 ; −46,5)° → −0,11 cm | hors grille : **projetée** sur le bord de l'admissible |

Limite du diagnostic : il donne le nœud le plus entaillé de chaque rayon, pas celui qui fait basculer la case. Pour
t = 0,4, le minimum du rayon (bassin, −0,33 cm) ne bouge pas, alors que la case passe de 0,85 à 0 cm. La pose qui la fait
basculer n'est donc pas isolée ici.
| t = 0,5, arrière | cuisse.L | (−26,2 ; 31,4 ; −5,7)° → 0,21 cm | (−7,9 ; 34,7 ; −20,7)° → −0,01 cm | intérieur, près de l'inclinaison en butée |

L'intuition du « bout d'amplitude » est juste dans l'espace de la paire, mais pas aux coins. Le contact le plus profond
est sur la **face** « inclinaison latérale en butée » (37°), en un point intérieur de cette face, ou sur le **bord du
domaine admissible** (pose projetée, bissection en 6 pas). La grille s'approche de ce minimum en se raffinant, sans
jamais le contenir. Aucun coin ne peut le donner.

**Ce qui se présente (pas tranché ici, ce serait une réparation improvisée).** Chercher ce minimum au lieu de
l'approcher : partir de la meilleure pose de la grille pour chaque nœud qui borde l'enveloppe, et minimiser localement
la marge sur la face, ou sur le bord admissible (2 DDL libres). Si le minimum est atteint, c'est la **preuve de
complétude** que demande la correction de Pepper. Coût estimé : quelques dizaines d'évaluations par nœud, pour les
nœuds sous 1 cm de marge, soit de l'ordre de la minute par paire. C'est une révision de méthode, à écrire avant tout
calcul.

### 7.4 Preuve de complétude d'avant_bras.L (révision 6) — elle n'existe pas ; règle prudente (§ 3.9)

**Ce qui manque, dit d'abord : la preuve de complétude d'`avant_bras.L` n'existe pas. Les nœuds de ses six cases « non
prouvées » sortent de l'enveloppe par prudence, pas par mesure.**

**La zone avant-bras / hanche se lit comme une zone de compression : pas de coque rigide là, c'est la place de la
sous-couche souple de la phase 2.**

Méthode de § 3.8, écrite et committée avant le calcul (`6a5fabd`), code `d4a6e5d`. Commande :
`enveloppes.py -- --mode final ... --certifier avant_bras.L`, 1 432 s. Résultat brut :
`fr3d/articulations/enveloppes_preuve_avant_bras.json`.

**Six cases, pas trois.** Entre les niveaux 2 et 3, six cases dépassent 0,25 cm. Le § 7.2 ne listait que les trois plus
grandes ; les trois autres sont à t = 0,5 (secteurs 3, 4 et 8 : 0,30 à 0,35 cm). 39 nœuds sont à prouver.

**Constantes mesurées.** `K` du champ du bassin = 1,732 (le maximum trilinéaire √3 est atteint : les valeurs voisines
diffèrent de `h` sur chaque axe). Bras de levier maximal `L` = 91,6 cm/rad. Le test d'admissibilité de la paire donne
`L_g` = 100,4 cm/rad. Une feuille demande donc `r ≤ 0,05 / 91,6 ≈ 5,5 × 10⁻⁴ rad` (0,03°).

**Budget.** La première paire, `avant_bras.L / bassin`, a épuisé les 3 × 10⁶ cellules en 1 432 s. Les 9 autres paires
du segment n'ont **pas été évaluées** : l'artefact ne contient que cette paire. Ses comptes :
- 5,66 × 10⁶ nœuds élagués par `f` ;
- 1 067 700 cellules certifiées non admissibles ;
- 637 421 feuilles, dont 490 277 indécises.

**Lecture corrigée de `s_bas` (§ 3.9).** Le calcul a été fait avec le code d'avant la correction, où `s_bas` démarrait
au seuil. La valeur 0,35 publiée pour quatre cases voulait donc dire « aucune feuille n'a abaissé la borne », jamais
« prouvé ≥ 0,35 cm ». Les deux cases causées par `cuisse.L` n'ont **rien** de prouvé : la paire n'a pas été évaluée.

Il faut aller **plus loin que la première relecture**. Les deux valeurs effectivement abaissées, 0,2888 cm (t = 0,3) et
0,1902 cm (t = 0,4), ne sont **pas non plus des bornes basses réelles** : ce sont les minima des feuilles examinées
**par une recherche arrêtée au budget**, avec des cellules encore dans la pile. Une recherche interrompue ne borne
rien. L'effet sur la carte est le même, puisque ces nœuds sortent de toute façon. Mais aucune des six cases n'a de borne
basse réelle. De même, l'« observé » de t = 0,4 est ≤ 0,3311 cm : c'est le minimum des 20 contre-exemples enregistrés
sur 171 685.

Règle prudente (§ 3.9) : valeur prudente = min(observé, borne basse réelle). Sans borne réelle, « non prouvé ».

**Deux statuts distincts (demande de Pepper, lecture stricte).** Ce sont des valeurs du code et de l'artefact
(`statut_poche` de chaque poche, `ce.POCHE_CONTACT` et `ce.POCHE_PRUDENCE`), vérifiées par le contrôle 6, chacune avec
son test rouge. Ce ne sont pas des mots du seul document.
- **« contact mesuré »** si et seulement si la grille du dernier niveau met la case à **0,00 cm** : sa pose témoin est
  admissible et entame jusqu'à l'ossature. Le contact est **observé, pas déduit**.
- **« non prouvée, retirée par prudence »** pour toutes les autres, avec la raison propre à chacune, tirée de la preuve.
- Écrire « contact mesuré » sur 0,2888 ou 0,1902 serait **faux** : ce sont les minima des feuilles examinées par une
  recherche interrompue, et une recherche interrompue ne borne rien.

| case | e niveau 2 → 3 (cm) | cause | nœuds | observé (cm) | ce que l'artefact affichait | valeur prudente | **statut de la poche** | raison |
|---|---|---|---:|---:|---|---|---|---|
| t = 0,3, médial-avant | 2,10 → 1,00 | bassin | 14 | — | 0,2888 | non prouvée → sort | **non prouvée, retirée par prudence** | recherche interrompue : 0,2888 est le minimum des feuilles examinées, il ne borne rien |
| t = 0,4, avant | 0,85 → **0,00** | bassin | 3 | ≤ 0,3311 | 0,1902 | non prouvée → sort | **contact mesuré** | épaisseur 0,00 cm dans la grille du niveau 3 : contact observé. C'est le **seul** contact mesuré du tableau |
| t = 0,5, médial-avant | 0,45 → 0,15 | bassin | 6 | — | 0,35 | non prouvée → sort | **non prouvée, retirée par prudence** | valeur d'initialisation : la recherche sur le bassin, interrompue, n'a rien abaissé |
| t = 0,5, médial | 0,45 → 0,15 | bassin | 6 | — | 0,35 | non prouvée → sort | **non prouvée, retirée par prudence** | valeur d'initialisation (idem) |
| t = 0,5, arrière | 0,75 → 0,40 | cuisse.L | 10 | — | 0,35 | non prouvée → sort | **non prouvée, retirée par prudence** | paire `avant_bras.L / cuisse.L` jamais évaluée |
| t = 0,5, arrière | 1,35 → 1,00 | cuisse.L | 16 | — | 0,35 | non prouvée → sort | **non prouvée, retirée par prudence** | paire `avant_bras.L / cuisse.L` jamais évaluée |

Décompte : 1 contact mesuré. 5 cases non prouvées : 1 par recherche interrompue, 2 par valeur d'initialisation, 2 par
paire jamais évaluée. Le brief comptait « deux du bassin par recherche interrompue », mais l'une des deux est t = 0,4,
qui est le contact mesuré. Les deux cases « valeur d'initialisation » relèvent elles aussi d'une recherche interrompue :
rien n'y avait encore été abaissé.

**Ce que la correction change dans le statut.** Plus aucun nœud ne peut passer pour prouvé. `convergé sur preuve` est
refusé à `avant_bras.L` : la preuve est d'avant la correction, sa recherche n'est pas finie, et ses nœuds sont non
prouvés ; chacun de ces trois refus a son test rouge. Le seul statut qui reste est `poches retirées (règle prudente)`.
Il est admis parce que le **champ** d'`avant_bras.L` tient (p99 = 0,097 cm ≤ 0,25, § 7.2). Les 39 nœuds des six poches
sortent du gabarit. Les épaisseurs qui en résultent sont au § 7.5, calculées par l'assemblage.

**Pourquoi le budget saute.** Le contact le plus profond est sur le **bord du domaine admissible** (§ 7.3) : la surface de
l'espace des poses où l'avant-bras arrive à τ = 0,3 cm dans le bassin. Juste au-delà de ce bord, `f < 0,35 cm`. Une
cellule qui le chevauche ne peut être élaguée ni par `f`, ni par l'admissibilité, et elle doit être coupée jusqu'à la
feuille. La recherche **pave donc une surface** de l'espace des poses à 0,03° près, avec un nombre de cellules en `1/r²`.
C'est ce que disent les 1,07 million de cellules non admissibles et les 490 000 feuilles indécises. L'estimation
« de l'ordre de la minute par paire » du § 7.3 valait pour une minimisation locale, **pas** pour une preuve : elle était
fausse pour la preuve.

**Les contre-exemples sont réels, et petits.** Ce sont des poses admissibles (test complet de § 2.2 au centre de la
feuille) que la grille du niveau 3 n'a pas. Exemple : flexion −4,21°, inclinaison 35,35°, rotation −23,61°. En ces poses,
un nœud que la grille plaçait à `s ≥ 0,35 cm` est à **0,331 à 0,338 cm** (20 exemples enregistrés). C'est le
« bout d'amplitude » : une pose admissible plus près du contact que la projection en 6 pas de la grille. Ce nœud est
dans la case t = 0,4, **déjà nulle au niveau 3** : sa valeur ne change pas. Mais la preuve montre que **la grille du
niveau 3 est trop généreuse**, de quelques centièmes de cm sur ce nœud. La correction de Pepper est vérifiée sur un cas
réel.

**Au tour de la preuve**, les deux conditions d'échec étaient réunies (budget dépassé, pose admissible plus profonde que
la grille), et la passe s'était arrêtée. Depuis, la règle prudente (§ 3.9) donne un statut sans preuve, en retirant les
poches.

**Pour une preuve un jour (pas tranché, pas lancé).** Ces deux options ne s'excluent pas :
(a) **une preuve qui tient compte du bord.** Sur une cellule qui chevauche le bord, les poses admissibles vérifient `g ≥ −τ`. Il faudrait
borner `f` sur cette seule partie, par exemple en propageant le contact du point le plus enfoncé au nœud par
l'inégalité triangulaire sur les champs, au lieu de couper jusqu'à 0,03°. C'est une révision 7, à écrire avant tout
calcul.
(b) **Accepter une tolérance plus large** sur la marge, `L · r ≤ 0,15 cm` au lieu de 0,05 (environ 9 fois moins de
cellules sur une surface), et répartir les paires et les cellules de départ sur 12 processus. Budget à fixer avant ;
de l'ordre de 10⁷ cellules par paire si la surface domine.
Les contre-exemples, eux, ne disparaîtront avec aucune des deux. Ils disent que le niveau 3 surestime l'enveloppe de
quelques centièmes de cm près des contacts. Il faudra ou bien les absorber dans la marge (0,175 cm est très au-dessus),
ou bien les intégrer aux poses : c'est une décision de méthode.

### 7.5 Essai de cuisse.L au niveau 4, assemblage, artefact publié

**L'essai.** Il a tourné sur 8 paires retenues, côté cuisse seulement (§ 3.7). Il compte 1 030 tâches : 149 par paire A1
(297 576 poses), 135 pour `bassin / cuisse.L` (268 520 poses), et **une** pour le genou (48 poses). Une première passe,
coupée par le plafond horloge, en avait fait 937. Le lanceur a repris les **93** manquantes sans réécrire les autres :
il saute toute tâche dont le `.json` existe, et aucune tâche n'était coupée en cours d'écriture. **Un seul essai** a été
consommé. Le pas plancher de 0,20 cm n'est pas atteint (non atteignable, § 3.7).

**Verdict de cuisse.L, pas 3 → 4, au seuil fixe** (m = 0,175 cm, seuil 0,35 cm) :

| | carte : variation max | champ : p99 | champ : max | volumes 3 → 4 (cm³) | verdict |
|---|---:|---:|---:|---:|---|
| pas 2 → 3 (§ 7.2) | 0,75 cm | 0,300 cm | — | 940,6 → 893,0 | champ instable : la règle prudente n'est pas admise |
| **pas 3 → 4** | **0,45 cm** | **0,2487 cm** | 0,72 cm | 893,0 → 865,6 | carte non convergée, **champ tenu** (de justesse : 0,2487 ≤ 0,25) |

Statut : **`poches retirées (règle prudente)`**. Quatre poches, toutes **« non prouvée, retirée par prudence »** (aucune
preuve n'a été calculée pour la cuisse, conformément au brief : pas de pavage fin). 65 nœuds sortent. Volume publié
861,4 cm³, contre 865,6 cm³ à la grille du niveau 4.

| poche | e niveau 3 → 4 (cm) | cause | nœuds sortis | e publiée (cm) | statut |
|---|---|---|---:|---:|---|
| t = 0,3, médial-avant | 0,70 → 0,25 | main.L | 5 | 0,00 | non prouvée, retirée par prudence (aucune preuve calculée) |
| t = 0,6, médial-avant | 1,15 → 0,80 | doigts.L | 16 | 0,00 | idem |
| t = 0,6, médial-arrière | 1,20 → 0,85 | doigts.L | 16 | 0,00 | idem |
| t = 0,7, médial-avant | 2,45 → 2,15 | doigts.L | 28 | 0,00 | idem |

C'est le même mécanisme que pour l'avant-bras : la main et les doigts pendants contre la face médiale de la cuisse. **Ce
qui reste non prouvé pour la cuisse** : ces quatre cases, retirées par prudence et non par mesure. Plus largement,
comme pour tous les segments, la complétude de l'échantillonnage n'est démontrée nulle part (§ 3.8). La cuisse paie
aussi, en plus, une pose de la table hors balayage (§ 7.6, entrée 1) : volume publié **760,8 cm³**.

**avant_bras.L** : `poches retirées (règle prudente)`. Ses 6 poches portent les statuts du § 7.4 : 1 contact mesuré
(t = 0,4) et 5 non prouvées. Leurs 55 nœuds sortent. Le **§ 7.4 annonçait 39 nœuds** : c'est le nombre de nœuds
**distincts** de la preuve, alors que 55 compte chaque nœud dans chacune des poches qui le partagent. Volume publié
137,5 cm³, contre 140,1 cm³ à la grille du niveau 3. Les six cases sont à 0,00 cm dans la carte publiée.

**Statuts publiés** (`fr3d/articulations/enveloppes.json`, vue `epaisseurs_vue.md`) :
- `convergé` : bassin, bras.L, cou, pied.L, tête, thorax, tibia.L ;
- `poches retirées (règle prudente)` : avant_bras.L, cuisse.L. *Depuis le § 7.6, c'est `statut = non convergé` plus
  `prudence_appliquee = poches retirées` : le statut ne dit plus que la convergence de grille* ;
- `reporté` : main.L (échantillonnage de surface, passe à part).

Vérification exacte (arbres BVH, 261 mesures aux poses témoins) : distance minimale **0,38 cm**, aucune pénétration.

### 7.6 Contrôle 8 : les 9 contradictions classées une par une (règle de Pepper)

**Historique.** Sur l'artefact `7617a21`, le contrôle 8 (recoupement avec la table des dégagements) relevait 9
contradictions. J'avais proposé de le restreindre. **La règle tranchée par Pepper** pose une seule question, pour
chaque pose : est-elle admissible ?
- **cas 1**, inadmissible (butée dépassée, ou combinaison que le modèle interdit) : la pose sort du contrôle, qui ne
  tire que dans le domaine admissible du balayage ;
- **cas 2**, admissible mais non couverte par le balayage : **l'enveloppe est fausse à cet endroit et paie**, par la
  règle prudente ; on ne touche pas au contrôle ;
- **cas 3**, la main en bec bras écarté : elle relève de `main.L`.

**Une correction de ma lecture, d'abord.** J'avais écrit au § 7.5 que l'entrée 1 était mesurée « index en flexion
(bec) ». C'était **faux**. `FR2_sq_main_index_ipd_bec_flexion` est le **nom d'une pièce** : le bec de flexion,
c'est-à-dire la butée mécanique de l'articulation IPD de l'index. Ce n'est pas une pose de la main. La pose de cette
entrée, lue dans la table, est **A1 inclinaison gauche 37° + B2.L abduction 13°**, doigts au repos. Le cas 3, posé sur
ma mauvaise lecture, est donc **vide**.

**Méthode du classement** (`fr3d/blender/enveloppes.py`, `classer_recoupement`, une passe de 17 s sur le cache) :
1. La pose de la table est traduite en DDL du modèle (§ 2.1), par les noms de mouvement (sens + et −).
2. Chaque valeur est comparée à sa butée : en butée ou dépassée.
3. La **pénétration** est mesurée comme au test d'admissibilité (§ 2.2) : la plus basse valeur du champ d'un site du
   chemin aux points d'un autre, toutes paires du chemin sauf les exclusions du repos. Admissible si ≥ −τ = −0,3 cm.
4. On vérifie si la paire est une **zone de compression** (table de la révision 3, `paires_calculees`), et si la pose
   est **dans le domaine balayé** de la paire : ses DDL sur le chemin font partie des DDL balayés.
5. Pour un cas 2, la marge `d_B − d_A` de chaque nœud du segment est calculée à cette pose. Elle entre comme
   **observé** dans la valeur prudente (§ 3.9), et un nœud sous le seuil sort.

| # | entrée de la table | paire (segment / voisin) | pose (modèle) | butées | pénétration la plus forte | règle de la révision 3 | balayée ? | cas |
|---:|---|---|---|---|---|---|---|---|
| 1 | A1 inclinaison gauche, index / D13_thigh.L | cuisse.L / doigts.L | A1.inclinaison 37,0 ; B2.L.abduction 13,0 | inclinaison **en butée**, non dépassée ; abduction à 13 sur [0 ; 181,97] | −0,066 cm (avant-bras dans radius), ≥ −τ | zone « bras contre la hanche », **A1 seule, bras pendant** | **non** : B2.L.abduction n'est pas un DDL balayé de la paire | **2** |
| 2 | B2.L abduction + rotation externe / D13_head | tête / avant_bras.L | B2.L.abduction 181,97 ; B2.L.rotation +91,97 ; B3.L.flexion 90 | abduction et rotation **en butée**, non dépassées | −0,092 cm (bras dans thorax) | **pas** une paire de compression (révision 3 : « bras levé contre la tête » n'est pas arbitré) | non | **2** |
| 3 | B2.L flexion + rotation interne / D13_head | tête / avant_bras.L | B2.L.flexion 181,97 ; B2.L.rotation −61,97 ; B3.L.flexion 90 | flexion et rotation **en butée**, non dépassées | −0,048 cm (avant-bras dans bras) | pas une paire de compression | non | **2** |
| 4 | B2.R abduction + rotation externe / D13_head | tête / avant_bras.R | B2.R.abduction 181,97 ; B2.R.rotation +91,97 ; B3.R.flexion 90 | en butée, non dépassées | −0,167 cm (bras dans thorax) | pas une paire de compression | non | **2** |
| 5 | B2.R flexion + rotation interne / D13_head | tête / avant_bras.R | B2.R.flexion 181,97 ; B2.R.rotation −61,97 ; B3.R.flexion 90 | en butée, non dépassées | −0,042 cm (avant-bras dans bras) | pas une paire de compression | non | **2** |
| 6 | B3.L flexion / D13_chest | thorax / avant_bras.L | B3.L.flexion 145 | **en butée**, non dépassée | −0,067 cm (avant-bras dans bras) | pas une paire de compression (le coude n'arbitre que bras / avant-bras) | non | **2** |
| 7 | B3.L flexion + pronation / D13_chest | thorax / avant_bras.L | B3.L.flexion 145 ; B4.L.pronation 81,94 | en butée, non dépassées (la pronation est hors du chemin avant-bras → thorax) | −0,067 cm | pas une paire de compression | non | **2** |
| 8 | B3.R flexion / D13_chest | thorax / avant_bras.R | B3.R.flexion 145 | en butée, non dépassée | −0,038 cm (avant-bras dans bras) | pas une paire de compression | non | **2** |
| 9 | B3.R flexion + pronation / D13_chest | thorax / avant_bras.R | B3.R.flexion 145 ; B4.R.pronation 81,94 | en butée, non dépassées | −0,038 cm | pas une paire de compression | non | **2** |

**Verdict : 0 cas 1, 9 cas 2, 0 cas 3.**
- **Aucune pose n'est inadmissible.** Toutes sont **en butée sans la dépasser**, et aucune pénétration n'atteint τ (la
  plus forte vaut 0,167 cm).
- **Le modèle de poses n'a aucune règle qui les interdise.** Le « c'est le corps qui arrête le geste » des révisions 2
  et 3 n'était pas une règle du modèle : c'était un **choix de ne pas arbitrer**. Il ne rend aucune de ces poses
  impossible. **L'enveloppe paie donc**, comme la règle l'exige.

**Ce que paie l'enveloppe** (marge observée aux poses de la table, nœuds sous le seuil retirés, carte relue ; cause
« pose de la table hors balayage (règle prudente) ») :

| segment | entrées | nœuds retirés | volume avant → après (cm³) |
|---|---|---:|---|
| tête | 2 à 5 (bras levé, deux côtés) | 7 392 | 2 401,9 → **1 477,9** (−38 %) |
| thorax | 6 à 9 (coude fléchi, deux côtés) | 727 | 4 635,4 → 4 544,5 |
| cuisse.L | 1 (colonne inclinée, bras écarté de 13°) | 805 | 861,4 → 760,8 |

La tête perd 38 % de son enveloppe : l'avant-bras en butée de bras levé longe le crâne de chaque côté. C'est le prix,
écrit, de poses admissibles que le balayage ne couvrait pas.

**Traçabilité par pose et par case (demande de Pepper, 2026-12-09).** L'artefact disait d'abord, par segment, quatre
noms d'entrées et **une seule liste** de nœuds retirés. On ne pouvait pas savoir quel nœud venait de quelle pose, ni
dans quelle case (t, secteur) il tombait. Et `tête` et `thorax` affichaient `statut = convergé` alors que 38 % de
l'enveloppe de la tête avait été retirée. Désormais :
- `poses_hors_balayage.entrees` donne, **par entrée de la table**, sa paire, ses nœuds et ses cases.
- `poses_hors_balayage.noeuds_retires` donne, **par nœud**, la liste des entrées qui le retirent (un nœud retiré par
  deux poses n'est pas compté deux fois), sa **case (t, secteur)** et le statut de la case.
- La case est calculée sur l'axe publié de la carte, avec le même repère qu'elle (`ce.case_du_noeud`). Le contrôle 8 la
  recalcule et la compare.

**Pourquoi trois statuts de case et pas deux.** La marge d'un nœud retiré par une pose de la table **n'est pas
inconnue** : elle est **mesurée** à une pose admissible que le balayage ne couvrait pas. L'appeler « non prouvée » serait
faux, l'appeler « contact » aussi, puisqu'elle n'est pas nulle. Les trois valeurs sont distinctes dans le code
(`ce.POCHE_CONTACT`, `ce.POCHE_TABLE`, `ce.POCHE_PRUDENCE`), dans l'artefact et dans les tests :
- **contact mesuré** : épaisseur mesurée nulle (t = 0,4 d'avant_bras.L) ;
- **retirée sur mesure, pose de la table hors balayage** : marge lue à une pose admissible non balayée (cas 2) ;
- **non prouvée, retirée par prudence** : aucune borne réelle (recherche interrompue, paire non évaluée, valeur
  d'initialisation).

**Le statut ne confond plus deux choses.** `statut` dit **la convergence de grille** et seulement elle : `convergé`,
`convergé sur preuve`, `non convergé`, `reporté`. Un champ distinct, `prudence_appliquee`, dit ce qui a été retiré :
`aucune`, `poches retirées`, `retraits hors balayage`, ou les deux. Un segment `non convergé` n'est admis que si sa
prudence contient `poches retirées`. Le contrôle 6 redonne ce champ depuis l'artefact et refuse un écart ; un
segment qui porte des retraits hors balayage sans le dire est rouge.

| segment | statut (grille) | prudence |
|---|---|---|
| avant_bras.L | non convergé | poches retirées |
| cuisse.L | non convergé | poches retirées + retraits hors balayage |
| tête | convergé | **retraits hors balayage** |
| thorax | convergé | **retraits hors balayage** |
| bassin, bras.L, cou, pied.L, tibia.L | convergé | aucune |
| main.L | reporté | aucune |

**Les 9 poses, ligne par ligne.** La liste complète des cases et des nœuds de chaque entrée est dans l'artefact,
`segments.<segment>.poses_hors_balayage.entrees`.

| # | entrée | paire | segment qui paie | cases (t, secteur) touchées | nœuds retirés | statut de la case |
|---:|---|---|---|---|---:|---|
| 1 | A1 inclinaison gauche, index / D13_thigh.L | cuisse.L / doigts.L | cuisse.L | 16 cases : t 0,6 → 0,8, secteurs 10 à 15 (face médiale-arrière) | 805 | retirée sur mesure, pose de la table hors balayage |
| 2 | B2.L abduction + rotation externe / D13_head | avant_bras.L / tête | tête | 109 cases : t 0,2 → 1,0 ; secteurs 3 à 11 en bas, puis tous les secteurs de t 0,6 à 1,0 | 5 979 | idem |
| 3 | B2.L flexion + rotation interne / D13_head | avant_bras.L / tête | tête | 45 cases : t 0,3 → 1,0, secteurs 3 à 10 | 1 327 | idem |
| 4 | B2.R abduction + rotation externe / D13_head | avant_bras.R / tête | tête | 109 cases : t 0,2 → 1,0 ; secteurs 5 à 13 en bas, puis tous de t 0,6 à 1,0 | 5 975 | idem |
| 5 | B2.R flexion + rotation interne / D13_head | avant_bras.R / tête | tête | 44 cases : t 0,3 → 1,0, secteurs 6 à 12 | 1 274 | idem |
| 6 | B3.L flexion / D13_chest | avant_bras.L / thorax | thorax | 15 cases : t 0,0 → 0,3, secteurs 1 à 5 | 361 | idem |
| 7 | B3.L flexion + pronation / D13_chest | avant_bras.L / thorax | thorax | **les mêmes 15 cases que 6** | 361 (**les mêmes que 6**) | idem |
| 8 | B3.R flexion / D13_chest | avant_bras.R / thorax | thorax | 15 cases : t 0,0 → 0,3, secteurs 11 à 15 | 366 | idem |
| 9 | B3.R flexion + pronation / D13_chest | avant_bras.R / thorax | thorax | **les mêmes 15 cases que 8** | 366 (**les mêmes que 8**) | idem |

**Recouvrements, dits plutôt que comptés deux fois.**
- Tête : 7 392 nœuds retirés, dont **4 600** par plusieurs poses (les deux côtés et les deux mouvements se recouvrent
  au sommet du crâne). La somme des lignes 2 à 5 (14 555) n'est donc pas le total.
- Thorax : 727 nœuds, **tous** retirés par deux entrées. Les lignes 7 et 9 ajoutent la pronation, qui est **hors du
  chemin** avant-bras → thorax ; leur pose dans ce chemin est celle des lignes 6 et 8. C'est la même pose, comptée deux
  fois dans la table.
- Cuisse : 805 nœuds, une seule entrée.

**Aucune pose ne retire zéro nœud**, et aucun nœud retiré ne tombe hors des stations de la carte.

**Le contrôle 8 n'a pas été modifié pour passer** : aucune pose n'est de cas 1, il n'y a donc rien à restreindre. Il passe de 9
contradictions à **0**, parce que l'enveloppe a été corrigée. Ajouts :
- le contrôle 8 vérifie aussi que les nœuds retirés par une pose de la table ne sont plus dans le gabarit, et refuse
  toute pose « admissible et couverte » qui contredirait l'enveloppe (cas 0) ;
- **garde-fou** : un test prouve que le contrôle 8 refuse toujours une contradiction à une paire de compression
  (`cuisse.L / doigts.L`, dans le domaine balayé A1) ; s'il ne la détecte plus, le test est rouge ;
- deux autres tests rouges couvrent les deux vérifications ajoutées.

**Ce qui reste, et qui n'est pas réglé.**
1. **Dette, l'asymétrie.** Seules les 9 entrées qui contredisaient l'enveloppe ont été passées par la règle. Les 223
   autres entrées de la table qui touchent un segment calculé sont, elles aussi, des poses admissibles hors balayage
   pour beaucoup. Elles ne contredisent pas le recoupement **à leur témoin**, mais leur pose pourrait entailler
   l'enveloppe ailleurs. Il faudrait les passer toutes par `classer_recoupement` (quelques secondes) : c'est la
   version sans asymétrie de la règle. Ce n'est pas fait.
2. **La raison de fond** : les révisions 2 et 3 avaient retiré ces paires de l'arbitrage, et la règle de Pepper les y
   fait revenir par la table. Les autres poses admissibles non balayées de ces paires (bras levé à 170°, coude à 140°…)
   ne sont pas plus couvertes que ne l'étaient ces 9 : l'enveloppe de la tête reste trop généreuse là où la table n'a
   pas de témoin. Il faut trancher : ou bien ces paires reviennent au balayage, au prix de la convergence (révision 3),
   ou bien elles passent à la phase 2 (non-interpénétration).
3. **main.L** reste reporté (échantillonnage de surface ; passe FR3DV2-26, `docs/FR3DV2-26-main-doigts.md` : arrêtée par
   sa règle du volume, rien publié). Aucune entrée du contrôle 8 n'est sortie à son titre dans
   cette passe.

**Build** (`python build.py --sans-blender`, sur l'artefact corrigé) : **`== SUCCÈS en 983.7 s : 0 erreur(s) ==`**.
538 tests unitaires OK, contrôles FR3DV2-24 1 à 8 verts, vue régénérée identique, scène sans erreur (vérification
exacte : 261 mesures, minimum 0,38 cm). Après la traçabilité par pose et par case (2026-12-09) :
**`== SUCCÈS en 1019.9 s : 0 erreur(s) ==`**, 545 tests.

**Dette ouverte, tranchée par Pepper le 2026-12-09 : les poses admissibles hors table vont en phase 2.**
La règle ne change pas — une pose admissible non couverte par le balayage est payée par l'enveloppe. Mais l'arbitrage
s'arrête là : **on ne retourne pas au balayage pour ces paires maintenant**. Les poses admissibles que la table des
dégagements ne porte pas **ne sont pas connues**, et c'est une **dette de phase 2** (non-interpénétration, sous-couche
souple), pas un reste de la phase 1. L'enveloppe de la tête reste donc trop généreuse là où la table n'a pas de témoin,
et c'est écrit comme un choix assumé, pas comme un oubli.

**Premier cas connu : `avant_bras.L`.** Sa preuve de complétude n'existe pas (§ 7.4) ; ses six poches sont sorties par
prudence, dont un contact mesuré, et la zone avant-bras / hanche est une zone de compression — donc place de la
sous-couche souple, jamais de coque rigide. Les paires hors zone de compression suivent (`bras levé contre la tête`,
`coude fléchi contre la poitrine`) : elles ne reviennent pas au balayage dans cette phase.

### 7.7 Toutes les entrées de la table passées par la règle (2026-12-09) — sans asymétrie

**Pourquoi.** Le § 7.6 n'avait passé par la règle (§ 7.5 cas 2, règle prudente § 3.9) que les 9 entrées qui
contredisaient le contrôle 8. Les autres entrées de la table qui touchent un segment calculé ne contredisaient pas le
recoupement **à leur témoin**, mais leur pose pouvait entailler l'enveloppe **ailleurs**.

**Le compte.** L'unité de classement est le couple (entrée de la table, segment calculé qui porte un de ses témoins),
comme le recoupement. Il y a **232 unités**, issues de **154 entrées distinctes** : une entrée a jusqu'à deux témoins.
Les « 223 » du brief, ce sont 232 − 9. Les 232 sont toutes classées ici, les 9 du § 7.6 comprises.

**Méthode.** C'est exactement celle des 9, sur le cache et sans nouveau balayage : `classer_recoupement` appliqué à
toutes les unités (`unites_de_la_table`).
1. **La pose est traduite en DDL du modèle.** Le traducteur lit désormais les 5 formes de la table : A1 et A4
   (mouvements totaux, bras pendants ou écartés), B2 (épaule, un ou deux mouvements, coude), B3 (coude, pronation),
   B4 (coude, flexion, inclinaison, pronation, déjà signées dans la convention des DDL). Une clé inconnue arrête le
   calcul : rien n'est ignoré en silence.
2. **Chaque valeur est comparée à sa butée.**
3. **La pénétration est mesurée** sur toutes les paires du chemin (§ 2.2, τ = 0,3 cm).
4. **On vérifie si la paire est une zone de compression** (révision 3) **et si la pose est dans le domaine balayé.**
5. **Cas 2** (admissible, non balayée) : la marge observée à la pose fait sortir les nœuds sous le seuil, avec la
   traçabilité du § 7.6 (par entrée, par nœud, par case).
6. **Cas 0** (admissible et couverte) : la même marge est calculée, et **l'assemblage s'arrête** si elle retire un seul
   nœud du gabarit publié. Chaque cas 0 porte son décompte (`noeuds_retires`). Le contrôle 8 refuse un cas 0 qui
   retire un nœud, ou qui n'a pas de décompte ; tests rouges.

**Résultat.**

| | unités | dont les 9 du § 7.6 | nœuds retirés |
|---|---:|---:|---|
| cas 0 : admissible et couverte | **123** | 0 | **0** pour chacune (vérifié par l'assemblage) |
| cas 1 : inadmissible | **0** | 0 | — (aucune butée dépassée, aucune pénétration ≥ τ) |
| cas 2 qui retire des nœuds | **13** | 9 | voir ci-dessous |
| cas 2 qui ne retire rien | **96** | 0 | 0 |
| cas 3 : hors modèle | **0** | 0 | — |

**Les 4 cas 2 nouveaux qui retirent des nœuds** sont tous le **bras levé contre la tête** (B2 en butée, coude
tendu) : bras.L abduction (405 nœuds, 20 cases), bras.L flexion (116 nœuds, 13 cases), bras.R abduction (311 nœuds,
21 cases), bras.R flexion (58 nœuds, 7 cases). **Tous ces nœuds étaient déjà retirés** par les poses de l'avant-bras
du § 7.6 (entrées 2 à 5) : aucun n'est retiré par l'une de ces 4 entrées seule. La tête compte toujours 7 392 nœuds
retirés, dont **4 780** (au lieu de 4 600) par plusieurs poses.

**Volumes par segment : aucune perte nouvelle.** Les 223 unités ajoutées ne retirent aucun nœud qui ne l'était déjà.

| segment | volume publié (cm³) | nœuds retirés par la table | dont par plusieurs poses | perte due aux 223 nouvelles unités |
|---|---:|---:|---:|---:|
| tête | 1 477,9 | 7 392 | 4 780 | **0** |
| thorax | 4 544,5 | 727 | 727 | **0** |
| cuisse.L | 760,8 | 805 | 0 | **0** |
| avant_bras.L, bassin, bras.L, cou, main.L, pied.L, tibia.L | inchangés | 0 | 0 | **0** |

**Ce qui le rend décidable (pour Pepper).**
- 13 unités cas 2 retirent des nœuds. 9 sont celles du § 7.6 ; les 4 autres ne retirent que des nœuds déjà retirés.
- 96 unités cas 2 ne retirent rien.
- Les segments qui paient sont la **tête** (−38 %, tout entier par le bras levé), puis la **cuisse.L** et le
  **thorax**. Le volume perdu de plus, avec les 223 entrées restantes, est **nul**.

**Le tableau complet** suit : les 232 unités, triées par segment puis par entrée. Les cases sont groupées par station
(« t 0,6 s10,11 » = stations t = 0,6, secteurs 10 et 11). La liste des nœuds de chaque unité, et leur case une par
une, est dans l'artefact : `segments.<segment>.poses_hors_balayage.entrees` et
`recoupement.classement_controle_8`, avec pour chaque unité la pose, les butées, la pénétration et la décision.

| # | entrée | paire | segment qui paie | cas | raison | cases touchées | nœuds retirés | statut de la case |
|---:|---|---|---|---:|---|---|---:|---|
| 1 | A1_lombaire/centre/inclinaison_gauche/D13_forearm.L / FR2_sq_hanche_rotule.L | avant_bras.L / bassin | avant_bras.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 2 | A1_lombaire/centre/rotation_droite/FR2_sq_poignet_secteur_butee.L / FR2_sq_hanche_butee_flexion.L | avant_bras.L / bassin | avant_bras.L | 0 | zone bras_hanche.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 3 | B2_epaule/L/abduction+rotation_externe/D13_forearm.L / D13_head | avant_bras.L / tete | avant_bras.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 4 | B2_epaule/L/abduction+rotation_externe/D13_forearm.L / FR2_sq_hanche_coque_pole.L | avant_bras.L / cuisse.L | avant_bras.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 5 | B2_epaule/L/flexion+rotation_interne/D13_forearm.L / D13_head | avant_bras.L / tete | avant_bras.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 6 | B2_epaule/L/flexion+rotation_interne/D13_forearm.L / FR2_sq_hanche_coque_pole.L | avant_bras.L / cuisse.L | avant_bras.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 7 | B2_epaule/L/rotation_externe/D13_forearm.L / FR2_sq_hanche_coque_pole.L | avant_bras.L / cuisse.L | avant_bras.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 8 | B2_epaule/L/rotation_interne/D13_forearm.L / FR2_sq_hanche_coque_pole.L | avant_bras.L / cuisse.L | avant_bras.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 9 | B3_coude/L/flexion+pronation/D13_forearm.L / D13_chest | avant_bras.L / thorax | avant_bras.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 10 | B3_coude/L/flexion+pronation/D13_forearm.L / D13_upper_arm.L | avant_bras.L / bras.L | avant_bras.L | 0 | zone coude.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 11 | B3_coude/L/flexion/D13_forearm.L / D13_chest | avant_bras.L / thorax | avant_bras.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 12 | B3_coude/L/flexion/D13_forearm.L / D13_upper_arm.L | avant_bras.L / bras.L | avant_bras.L | 0 | zone coude.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 13 | B3_coude/L/hyperextension/D13_forearm.L / D13_upper_arm.L | avant_bras.L / bras.L | avant_bras.L | 0 | zone coude.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 14 | B3_coude/L/hyperextension/D13_forearm.L / FR2_sq_cou_r1_bout_gauche | avant_bras.L / cou | avant_bras.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 15 | B4_poignet/L/extension+inclinaison_radiale/FR2_sq_main_paume.L / D13_forearm.L | avant_bras.L / main.L | avant_bras.L | 0 | zone poignet.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 16 | B4_poignet/L/extension/FR2_sq_main_paume.L / D13_forearm.L | avant_bras.L / main.L | avant_bras.L | 0 | zone poignet.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 17 | B4_poignet/L/flexion+inclinaison_cubitale/FR2_sq_main_pouce_cmc_manchon.L / D13_forearm.L | avant_bras.L / doigts.L | avant_bras.L | 0 | zone poignet.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 18 | B4_poignet/L/flexion/FR2_sq_main_pouce_cmc_manchon.L / D13_forearm.L | avant_bras.L / doigts.L | avant_bras.L | 0 | zone poignet.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 19 | B4_poignet/L/inclinaison_cubitale/FR2_sq_main_paume.L / D13_forearm.L | avant_bras.L / main.L | avant_bras.L | 0 | zone poignet.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 20 | B4_poignet/L/inclinaison_radiale/FR2_sq_main_pouce_cmc_axe.L / D13_forearm.L | avant_bras.L / main.L | avant_bras.L | 0 | zone poignet.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 21 | B4_poignet/L/pronation/FR2_sq_main_pouce_cmc_axe.L / D13_forearm.L | avant_bras.L / main.L | avant_bras.L | 0 | zone poignet.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 22 | B4_poignet/L/supination/FR2_sq_main_pouce_cmc_axe.L / D13_forearm.L | avant_bras.L / main.L | avant_bras.L | 0 | zone poignet.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 23 | A1_lombaire/centre/extension+rotation_gauche/D13_chest / D13_hips | bassin / thorax | bassin | 0 | zone taille, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 24 | A1_lombaire/centre/extension+rotation_gauche/FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_butee_extension.L | bassin / radius.L | bassin | 0 | zone bras_hanche.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 25 | A1_lombaire/centre/extension/D13_chest / D13_hips | bassin / thorax | bassin | 0 | zone taille, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 26 | A1_lombaire/centre/extension/FR2_sq_poignet_fond.L / FR2_sq_hanche_butee_flexion.L | bassin / radius.L | bassin | 0 | zone bras_hanche.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 27 | A1_lombaire/centre/flexion+rotation_gauche/D13_chest / FR2_sq_hanche_butee_flexion.R | bassin / thorax | bassin | 0 | zone taille, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 28 | A1_lombaire/centre/flexion+rotation_gauche/D13_forearm.R / FR2_sq_hanche_butee_flexion.R | avant_bras.R / bassin | bassin | 0 | zone bras_hanche.R, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 29 | A1_lombaire/centre/flexion/D13_chest / FR2_sq_hanche_butee_flexion.L | bassin / thorax | bassin | 0 | zone taille, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 30 | A1_lombaire/centre/flexion/FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_rotule.L | bassin / radius.L | bassin | 0 | zone bras_hanche.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 31 | A1_lombaire/centre/inclinaison_droite/D13_chest / FR2_sq_hanche_butee_flexion.R | bassin / thorax | bassin | 0 | zone taille, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 32 | A1_lombaire/centre/inclinaison_droite/D13_forearm.R / FR2_sq_hanche_rotule.R | avant_bras.R / bassin | bassin | 2 | zone bras_hanche.R, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 33 | A1_lombaire/centre/inclinaison_gauche/D13_chest / FR2_sq_hanche_butee_flexion.L | bassin / thorax | bassin | 0 | zone taille, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 34 | A1_lombaire/centre/inclinaison_gauche/D13_forearm.L / FR2_sq_hanche_rotule.L | avant_bras.L / bassin | bassin | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 35 | A1_lombaire/centre/rotation_droite/D13_chest / FR2_sq_hanche_butee_flexion.L | bassin / thorax | bassin | 0 | zone taille, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 36 | A1_lombaire/centre/rotation_droite/FR2_sq_poignet_secteur_butee.L / FR2_sq_hanche_butee_flexion.L | avant_bras.L / bassin | bassin | 0 | zone bras_hanche.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 37 | A1_lombaire/centre/rotation_gauche/D13_chest / FR2_sq_hanche_butee_flexion.R | bassin / thorax | bassin | 0 | zone taille, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 38 | A1_lombaire/centre/rotation_gauche/FR2_sq_poignet_secteur_butee.R / FR2_sq_hanche_butee_flexion.R | avant_bras.R / bassin | bassin | 0 | zone bras_hanche.R, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 39 | B3_coude/L/hyperextension/FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_rotule.L | bassin / radius.L | bassin | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 40 | B3_coude/R/hyperextension/FR2_sq_poignet_butee_flexion.R / FR2_sq_hanche_rotule.R | bassin / radius.R | bassin | 2 | zone bras_hanche.R, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 41 | B4_poignet/L/extension/FR2_sq_main_paume.L / FR2_sq_hanche_butee_flexion.L | bassin / main.L | bassin | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 42 | B4_poignet/L/flexion+inclinaison_cubitale/FR2_sq_main_auriculaire_ipd_joue_c.L / FR2_sq_hanche_butee_flexion.L | bassin / doigts.L | bassin | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 43 | B4_poignet/L/inclinaison_cubitale/FR2_sq_main_paume.L / FR2_sq_hanche_butee_flexion.L | bassin / main.L | bassin | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 44 | B4_poignet/L/supination/FR2_sq_main_paume.L / FR2_sq_hanche_butee_flexion.L | bassin / main.L | bassin | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 45 | B4_poignet/R/extension/FR2_sq_main_paume.R / FR2_sq_hanche_butee_flexion.R | bassin / main.R | bassin | 2 | zone bras_hanche.R, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 46 | B4_poignet/R/flexion+inclinaison_cubitale/FR2_sq_main_auriculaire_ipd_joue_c.R / FR2_sq_hanche_butee_flexion.R | bassin / doigts.R | bassin | 2 | zone bras_hanche.R, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 47 | B4_poignet/R/inclinaison_cubitale/FR2_sq_main_paume.R / FR2_sq_hanche_butee_flexion.R | bassin / main.R | bassin | 2 | zone bras_hanche.R, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 48 | B4_poignet/R/supination/FR2_sq_main_paume.R / FR2_sq_hanche_butee_flexion.R | bassin / main.R | bassin | 2 | zone bras_hanche.R, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 49 | B2_epaule/L/abduction+rotation_externe/D13_upper_arm.L / D13_chest | bras.L / thorax | bras.L | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 50 | B2_epaule/L/abduction+rotation_externe/D13_upper_arm.L / D13_clavicle.L | bras.L / thorax | bras.L | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 51 | B2_epaule/L/abduction/D13_upper_arm.L / D13_chest | bras.L / thorax | bras.L | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 52 | B2_epaule/L/abduction/D13_upper_arm.L / D13_clavicle.L | bras.L / thorax | bras.L | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 53 | B2_epaule/L/abduction/D13_upper_arm.L / D13_head | bras.L / tete | bras.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 54 | B2_epaule/L/abduction/D13_upper_arm.L / D13_upper_arm.R | bras.L / bras.R | bras.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 55 | B2_epaule/L/extension/D13_upper_arm.L / D13_chest | bras.L / thorax | bras.L | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 56 | B2_epaule/L/extension/D13_upper_arm.L / D13_clavicle.L | bras.L / thorax | bras.L | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 57 | B2_epaule/L/extension/D13_upper_arm.L / D13_upper_arm.R | bras.L / bras.R | bras.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 58 | B2_epaule/L/extension/D13_upper_arm.L / FR2_sq_cou_r1_bout_gauche | bras.L / cou | bras.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 59 | B2_epaule/L/flexion+rotation_interne/D13_upper_arm.L / D13_chest | bras.L / thorax | bras.L | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 60 | B2_epaule/L/flexion+rotation_interne/D13_upper_arm.L / D13_clavicle.L | bras.L / thorax | bras.L | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 61 | B2_epaule/L/flexion/D13_upper_arm.L / D13_chest | bras.L / thorax | bras.L | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 62 | B2_epaule/L/flexion/D13_upper_arm.L / D13_clavicle.L | bras.L / thorax | bras.L | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 63 | B2_epaule/L/flexion/D13_upper_arm.L / D13_head | bras.L / tete | bras.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 64 | B2_epaule/L/flexion/D13_upper_arm.L / D13_upper_arm.R | bras.L / bras.R | bras.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 65 | B2_epaule/L/rotation_externe/D13_upper_arm.L / D13_chest | bras.L / thorax | bras.L | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 66 | B2_epaule/L/rotation_externe/D13_upper_arm.L / D13_clavicle.L | bras.L / thorax | bras.L | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 67 | B2_epaule/L/rotation_externe/D13_upper_arm.L / D13_upper_arm.R | bras.L / bras.R | bras.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 68 | B2_epaule/L/rotation_externe/D13_upper_arm.L / FR2_sq_cou_r1_bout_gauche | bras.L / cou | bras.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 69 | B2_epaule/L/rotation_interne/D13_upper_arm.L / D13_chest | bras.L / thorax | bras.L | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 70 | B2_epaule/L/rotation_interne/D13_upper_arm.L / D13_clavicle.L | bras.L / thorax | bras.L | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 71 | B2_epaule/L/rotation_interne/D13_upper_arm.L / FR2_sq_cou_r1_bout_gauche | bras.L / cou | bras.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 72 | B2_epaule/R/abduction+rotation_externe/FR2_sq_main_pouce_bout.R / FR2_sq_epaule_cuvette_haut_avant.L | bras.L / doigts.R | bras.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 73 | B2_epaule/R/abduction/D13_upper_arm.R / D13_upper_arm.L | bras.L / bras.R | bras.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 74 | B2_epaule/R/extension/D13_upper_arm.R / D13_upper_arm.L | bras.L / bras.R | bras.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 75 | B2_epaule/R/flexion+rotation_interne/FR2_sq_main_pouce_bout.R / FR2_sq_epaule_cuvette_haut_arriere.L | bras.L / doigts.R | bras.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 76 | B2_epaule/R/flexion/D13_upper_arm.R / D13_upper_arm.L | bras.L / bras.R | bras.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 77 | B2_epaule/R/rotation_externe/D13_upper_arm.R / D13_upper_arm.L | bras.L / bras.R | bras.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 78 | B2_epaule/R/rotation_interne/FR2_sq_main_pouce_ip_joue_r.R / D13_upper_arm.L | bras.L / doigts.R | bras.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 79 | B3_coude/L/flexion+pronation/D13_forearm.L / D13_upper_arm.L | avant_bras.L / bras.L | bras.L | 0 | zone coude.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 80 | B3_coude/L/flexion/D13_forearm.L / D13_upper_arm.L | avant_bras.L / bras.L | bras.L | 0 | zone coude.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 81 | B3_coude/L/hyperextension/D13_forearm.L / D13_upper_arm.L | avant_bras.L / bras.L | bras.L | 0 | zone coude.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 82 | B2_epaule/L/extension/D13_upper_arm.L / FR2_sq_cou_r1_bout_gauche | bras.L / cou | cou | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 83 | B2_epaule/L/rotation_externe/D13_upper_arm.L / FR2_sq_cou_r1_bout_gauche | bras.L / cou | cou | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 84 | B2_epaule/L/rotation_interne/D13_upper_arm.L / FR2_sq_cou_r1_bout_gauche | bras.L / cou | cou | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 85 | B2_epaule/R/extension/D13_upper_arm.R / FR2_sq_cou_r1_bout_droit | bras.R / cou | cou | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 86 | B2_epaule/R/rotation_externe/D13_upper_arm.R / FR2_sq_cou_r1_bout_droit | bras.R / cou | cou | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 87 | B2_epaule/R/rotation_interne/D13_upper_arm.R / FR2_sq_cou_r1_bout_droit | bras.R / cou | cou | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 88 | B3_coude/L/flexion+pronation/FR2_sq_main_pouce_ip_joue_c.L / FR2_sq_cou_r1_ergot | cou / doigts.L | cou | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 89 | B3_coude/L/flexion/FR2_sq_main_pouce_bout.L / FR2_sq_cou_r1_couronne | cou / doigts.L | cou | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 90 | B3_coude/L/hyperextension/D13_forearm.L / FR2_sq_cou_r1_bout_gauche | avant_bras.L / cou | cou | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 91 | B3_coude/R/flexion+pronation/FR2_sq_main_pouce_ip_joue_c.R / FR2_sq_cou_r1_ergot | cou / doigts.R | cou | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 92 | B3_coude/R/flexion/FR2_sq_main_pouce_bout.R / FR2_sq_cou_r1_couronne | cou / doigts.R | cou | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 93 | B3_coude/R/hyperextension/D13_forearm.R / FR2_sq_cou_r1_bout_droit | avant_bras.R / cou | cou | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 94 | A1_lombaire/centre/extension+rotation_gauche/FR2_sq_main_auriculaire_mcp_joue_c.L / D13_thigh.L | cuisse.L / main.L | cuisse.L | 0 | zone bras_hanche.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 95 | A1_lombaire/centre/extension/D13_chest / FR2_sq_hanche_coque_haut.L | cuisse.L / thorax | cuisse.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 96 | A1_lombaire/centre/extension/FR2_sq_poignet_fond.L / FR2_sq_hanche_coque_haut.L | cuisse.L / radius.L | cuisse.L | 0 | zone bras_hanche.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 97 | A1_lombaire/centre/flexion+rotation_gauche/FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_coque_bande.L | cuisse.L / radius.L | cuisse.L | 0 | zone bras_hanche.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 98 | A1_lombaire/centre/flexion/D13_chest / FR2_sq_hanche_coque_haut.L | cuisse.L / thorax | cuisse.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 99 | A1_lombaire/centre/flexion/FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_coque_bande.L | cuisse.L / radius.L | cuisse.L | 0 | zone bras_hanche.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 100 | A1_lombaire/centre/inclinaison_gauche/D13_chest / FR2_sq_hanche_coque_pole.L | cuisse.L / thorax | cuisse.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 101 | A1_lombaire/centre/inclinaison_gauche/FR2_sq_main_index_ipd_bec_flexion.L / D13_thigh.L | cuisse.L / doigts.L | cuisse.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | 16 : t 0.6 s10,11,12,13 ; t 0.7 s10,11,12,13,14,15 ; t 0.8 s10,11,12,13,14,15 | 805 | retirée sur mesure, pose de la table hors balayage |
| 102 | A1_lombaire/centre/rotation_droite/D13_chest / FR2_sq_hanche_coque_pole.L | cuisse.L / thorax | cuisse.L | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 103 | A1_lombaire/centre/rotation_droite/FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_coque_bande.L | cuisse.L / radius.L | cuisse.L | 0 | zone bras_hanche.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 104 | B2_epaule/L/abduction+rotation_externe/D13_forearm.L / FR2_sq_hanche_coque_pole.L | avant_bras.L / cuisse.L | cuisse.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 105 | B2_epaule/L/abduction/FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_coque_bande.L | cuisse.L / radius.L | cuisse.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 106 | B2_epaule/L/extension/FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_coque_bande.L | cuisse.L / radius.L | cuisse.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 107 | B2_epaule/L/flexion+rotation_interne/D13_forearm.L / FR2_sq_hanche_coque_pole.L | avant_bras.L / cuisse.L | cuisse.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 108 | B2_epaule/L/flexion/FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_coque_bande.L | cuisse.L / radius.L | cuisse.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 109 | B2_epaule/L/rotation_externe/D13_forearm.L / FR2_sq_hanche_coque_pole.L | avant_bras.L / cuisse.L | cuisse.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 110 | B2_epaule/L/rotation_interne/D13_forearm.L / FR2_sq_hanche_coque_pole.L | avant_bras.L / cuisse.L | cuisse.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 111 | B3_coude/L/flexion+pronation/FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_coque_bande.L | cuisse.L / radius.L | cuisse.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 112 | B3_coude/L/flexion/FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_coque_bande.L | cuisse.L / radius.L | cuisse.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 113 | B3_coude/L/hyperextension/FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_coque_bande.L | cuisse.L / radius.L | cuisse.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 114 | B4_poignet/L/extension+inclinaison_radiale/FR2_sq_main_paume.L / FR2_sq_hanche_coque_haut.L | cuisse.L / main.L | cuisse.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 115 | B4_poignet/L/extension/FR2_sq_main_paume.L / FR2_sq_hanche_coque_haut.L | cuisse.L / main.L | cuisse.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 116 | B4_poignet/L/flexion+inclinaison_cubitale/FR2_sq_main_auriculaire_ipd_joue_c.L / FR2_sq_hanche_coque_haut.L | cuisse.L / doigts.L | cuisse.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 117 | B4_poignet/L/flexion/FR2_sq_main_auriculaire_mcp_joue_c.L / FR2_sq_hanche_coque_haut.L | cuisse.L / main.L | cuisse.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 118 | B4_poignet/L/inclinaison_cubitale/FR2_sq_main_paume.L / FR2_sq_hanche_coque_haut.L | cuisse.L / main.L | cuisse.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 119 | B4_poignet/L/inclinaison_radiale/FR2_sq_main_paume.L / FR2_sq_hanche_coque_haut.L | cuisse.L / main.L | cuisse.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 120 | B4_poignet/L/pronation/FR2_sq_main_paume.L / FR2_sq_hanche_coque_haut.L | cuisse.L / main.L | cuisse.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 121 | B4_poignet/L/supination/FR2_sq_main_paume.L / FR2_sq_hanche_coque_haut.L | cuisse.L / main.L | cuisse.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 122 | A1_lombaire/centre/extension+rotation_gauche/FR2_sq_main_auriculaire_mcp_joue_c.L / D13_thigh.L | cuisse.L / main.L | main.L | 0 | zone bras_hanche.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 123 | B4_poignet/L/extension+inclinaison_radiale/FR2_sq_main_paume.L / D13_forearm.L | avant_bras.L / main.L | main.L | 0 | zone poignet.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 124 | B4_poignet/L/extension+inclinaison_radiale/FR2_sq_main_paume.L / FR2_sq_hanche_coque_haut.L | cuisse.L / main.L | main.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 125 | B4_poignet/L/extension/FR2_sq_main_paume.L / D13_forearm.L | avant_bras.L / main.L | main.L | 0 | zone poignet.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 126 | B4_poignet/L/extension/FR2_sq_main_paume.L / FR2_sq_hanche_butee_flexion.L | bassin / main.L | main.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 127 | B4_poignet/L/extension/FR2_sq_main_paume.L / FR2_sq_hanche_coque_haut.L | cuisse.L / main.L | main.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 128 | B4_poignet/L/flexion/FR2_sq_main_auriculaire_mcp_joue_c.L / FR2_sq_hanche_coque_haut.L | cuisse.L / main.L | main.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 129 | B4_poignet/L/inclinaison_cubitale/FR2_sq_main_paume.L / D13_forearm.L | avant_bras.L / main.L | main.L | 0 | zone poignet.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 130 | B4_poignet/L/inclinaison_cubitale/FR2_sq_main_paume.L / FR2_sq_hanche_butee_flexion.L | bassin / main.L | main.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 131 | B4_poignet/L/inclinaison_cubitale/FR2_sq_main_paume.L / FR2_sq_hanche_coque_haut.L | cuisse.L / main.L | main.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 132 | B4_poignet/L/inclinaison_radiale/FR2_sq_main_paume.L / FR2_sq_hanche_coque_haut.L | cuisse.L / main.L | main.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 133 | B4_poignet/L/inclinaison_radiale/FR2_sq_main_pouce_cmc_axe.L / D13_forearm.L | avant_bras.L / main.L | main.L | 0 | zone poignet.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 134 | B4_poignet/L/pronation/FR2_sq_main_paume.L / FR2_sq_hanche_coque_haut.L | cuisse.L / main.L | main.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 135 | B4_poignet/L/pronation/FR2_sq_main_pouce_cmc_axe.L / D13_forearm.L | avant_bras.L / main.L | main.L | 0 | zone poignet.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 136 | B4_poignet/L/supination/FR2_sq_main_paume.L / FR2_sq_hanche_butee_flexion.L | bassin / main.L | main.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 137 | B4_poignet/L/supination/FR2_sq_main_paume.L / FR2_sq_hanche_coque_haut.L | cuisse.L / main.L | main.L | 2 | zone bras_hanche.L, pose hors des DDL balayés | — | 0 | — (0 nœud) |
| 138 | B4_poignet/L/supination/FR2_sq_main_pouce_cmc_axe.L / D13_forearm.L | avant_bras.L / main.L | main.L | 0 | zone poignet.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 139 | A4_cou/centre/extension+rotation_gauche/D13_head / D13_chest | tete / thorax | tete | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 140 | A4_cou/centre/extension+rotation_gauche/D13_head / D13_clavicle.R | tete / thorax | tete | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 141 | A4_cou/centre/extension/D13_head / D13_chest | tete / thorax | tete | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 142 | A4_cou/centre/extension/D13_head / D13_clavicle.L | tete / thorax | tete | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 143 | A4_cou/centre/flexion+rotation_gauche/D13_head / D13_chest | tete / thorax | tete | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 144 | A4_cou/centre/flexion+rotation_gauche/D13_head / D13_clavicle.L | tete / thorax | tete | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 145 | A4_cou/centre/flexion/D13_head / D13_chest | tete / thorax | tete | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 146 | A4_cou/centre/flexion/D13_head / D13_clavicle.L | tete / thorax | tete | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 147 | A4_cou/centre/inclinaison_droite/D13_head / D13_chest | tete / thorax | tete | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 148 | A4_cou/centre/inclinaison_droite/D13_head / FR2_sq_epaule_butee_flexion.R | tete / thorax | tete | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 149 | A4_cou/centre/inclinaison_gauche/D13_head / D13_chest | tete / thorax | tete | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 150 | A4_cou/centre/inclinaison_gauche/D13_head / FR2_sq_epaule_butee_flexion.L | tete / thorax | tete | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 151 | A4_cou/centre/rotation_droite/D13_head / D13_chest | tete / thorax | tete | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 152 | A4_cou/centre/rotation_droite/D13_head / FR2_sq_epaule_butee_flexion.L | tete / thorax | tete | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 153 | A4_cou/centre/rotation_gauche/D13_head / D13_chest | tete / thorax | tete | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 154 | A4_cou/centre/rotation_gauche/D13_head / FR2_sq_epaule_butee_flexion.R | tete / thorax | tete | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 155 | B2_epaule/L/abduction+rotation_externe/D13_forearm.L / D13_head | avant_bras.L / tete | tete | 2 | paire hors zones de compression | 109 : t 0.2 s4,5,6,7,8 ; t 0.3 s4,5,6,7,8,9,10 ; t 0.4 s3,4,5,6,7,8,9,10,11 ; t 0.5 s3,4,5,6,7,8,9,10,11 ; t 0.6 s0,1,2,3,4,5,6,7,8,9,10,11,12,13,14 ; t 0.7 s0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15 ; t 0.8 s0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15 ; t 0.9 s0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15 ; t 1.0 s0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15 | 5979 | retirée sur mesure, pose de la table hors balayage |
| 156 | B2_epaule/L/abduction/D13_upper_arm.L / D13_head | bras.L / tete | tete | 2 | paire hors zones de compression | 20 : t 0.4 s4,5 ; t 0.5 s4,5 ; t 0.6 s3,4,5,6 ; t 0.7 s3,4,5,6 ; t 0.8 s3,4,5,6 ; t 0.9 s3,4,5,6 | 405 | retirée sur mesure, pose de la table hors balayage |
| 157 | B2_epaule/L/flexion+rotation_interne/D13_forearm.L / D13_head | avant_bras.L / tete | tete | 2 | paire hors zones de compression | 45 : t 0.3 s5,6,7,8 ; t 0.4 s5,6,7,8 ; t 0.5 s5,6,7,8,9 ; t 0.6 s4,5,6,7,8,9 ; t 0.7 s4,5,6,7,8,9 ; t 0.8 s4,5,6,7,8,9 ; t 0.9 s4,5,6,7,8,9,10 ; t 1.0 s3,4,5,6,7,8,9 | 1327 | retirée sur mesure, pose de la table hors balayage |
| 158 | B2_epaule/L/flexion/D13_upper_arm.L / D13_head | bras.L / tete | tete | 2 | paire hors zones de compression | 13 : t 0.4 s5 ; t 0.5 s4,5 ; t 0.6 s4,5 ; t 0.7 s4,5,6 ; t 0.8 s4,5,6 ; t 0.9 s4,5 | 116 | retirée sur mesure, pose de la table hors balayage |
| 159 | B2_epaule/R/abduction+rotation_externe/D13_forearm.R / D13_head | avant_bras.R / tete | tete | 2 | paire hors zones de compression | 109 : t 0.2 s8,9,10,11,12 ; t 0.3 s6,7,8,9,10,11,12 ; t 0.4 s5,6,7,8,9,10,11,12,13 ; t 0.5 s5,6,7,8,9,10,11,12,13 ; t 0.6 s0,2,3,4,5,6,7,8,9,10,11,12,13,14,15 ; t 0.7 s0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15 ; t 0.8 s0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15 ; t 0.9 s0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15 ; t 1.0 s0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15 | 5975 | retirée sur mesure, pose de la table hors balayage |
| 160 | B2_epaule/R/abduction/D13_upper_arm.R / D13_head | bras.R / tete | tete | 2 | paire hors zones de compression | 21 : t 0.4 s11,12 ; t 0.5 s10,11,12 ; t 0.6 s10,11,12,13 ; t 0.7 s10,11,12,13 ; t 0.8 s10,11,12,13 ; t 0.9 s10,11,12,13 | 311 | retirée sur mesure, pose de la table hors balayage |
| 161 | B2_epaule/R/flexion+rotation_interne/D13_forearm.R / D13_head | avant_bras.R / tete | tete | 2 | paire hors zones de compression | 44 : t 0.3 s8,9,10,11 ; t 0.4 s8,9,10,11 ; t 0.5 s7,8,9,10,11 ; t 0.6 s7,8,9,10,11,12 ; t 0.7 s7,8,9,10,11,12 ; t 0.8 s7,8,9,10,11,12 ; t 0.9 s6,7,8,9,10,11,12 ; t 1.0 s7,8,9,10,11,12 | 1274 | retirée sur mesure, pose de la table hors balayage |
| 162 | B2_epaule/R/flexion/D13_upper_arm.R / D13_head | bras.R / tete | tete | 2 | paire hors zones de compression | 7 : t 0.5 s11 ; t 0.6 s11,12 ; t 0.7 s11,12 ; t 0.8 s11,12 | 58 | retirée sur mesure, pose de la table hors balayage |
| 163 | A1_lombaire/centre/extension+rotation_gauche/D13_chest / D13_hips | bassin / thorax | thorax | 0 | zone taille, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 164 | A1_lombaire/centre/extension+rotation_gauche/D13_chest / FR2_sq_hanche_coque_pole.R | cuisse.R / thorax | thorax | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 165 | A1_lombaire/centre/extension/D13_chest / D13_hips | bassin / thorax | thorax | 0 | zone taille, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 166 | A1_lombaire/centre/extension/D13_chest / FR2_sq_hanche_coque_haut.L | cuisse.L / thorax | thorax | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 167 | A1_lombaire/centre/flexion+rotation_gauche/D13_chest / FR2_sq_hanche_butee_flexion.R | bassin / thorax | thorax | 0 | zone taille, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 168 | A1_lombaire/centre/flexion+rotation_gauche/D13_chest / FR2_sq_hanche_coque_haut.R | cuisse.R / thorax | thorax | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 169 | A1_lombaire/centre/flexion/D13_chest / FR2_sq_hanche_butee_flexion.L | bassin / thorax | thorax | 0 | zone taille, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 170 | A1_lombaire/centre/flexion/D13_chest / FR2_sq_hanche_coque_haut.L | cuisse.L / thorax | thorax | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 171 | A1_lombaire/centre/inclinaison_droite/D13_chest / FR2_sq_hanche_butee_flexion.R | bassin / thorax | thorax | 0 | zone taille, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 172 | A1_lombaire/centre/inclinaison_droite/D13_chest / FR2_sq_hanche_coque_pole.R | cuisse.R / thorax | thorax | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 173 | A1_lombaire/centre/inclinaison_gauche/D13_chest / FR2_sq_hanche_butee_flexion.L | bassin / thorax | thorax | 0 | zone taille, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 174 | A1_lombaire/centre/inclinaison_gauche/D13_chest / FR2_sq_hanche_coque_pole.L | cuisse.L / thorax | thorax | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 175 | A1_lombaire/centre/rotation_droite/D13_chest / FR2_sq_hanche_butee_flexion.L | bassin / thorax | thorax | 0 | zone taille, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 176 | A1_lombaire/centre/rotation_droite/D13_chest / FR2_sq_hanche_coque_pole.L | cuisse.L / thorax | thorax | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 177 | A1_lombaire/centre/rotation_gauche/D13_chest / FR2_sq_hanche_butee_flexion.R | bassin / thorax | thorax | 0 | zone taille, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 178 | A1_lombaire/centre/rotation_gauche/D13_chest / FR2_sq_hanche_coque_pole.R | cuisse.R / thorax | thorax | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 179 | A4_cou/centre/extension+rotation_gauche/D13_head / D13_chest | tete / thorax | thorax | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 180 | A4_cou/centre/extension+rotation_gauche/D13_head / D13_clavicle.R | tete / thorax | thorax | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 181 | A4_cou/centre/extension/D13_head / D13_chest | tete / thorax | thorax | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 182 | A4_cou/centre/extension/D13_head / D13_clavicle.L | tete / thorax | thorax | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 183 | A4_cou/centre/flexion+rotation_gauche/D13_head / D13_chest | tete / thorax | thorax | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 184 | A4_cou/centre/flexion+rotation_gauche/D13_head / D13_clavicle.L | tete / thorax | thorax | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 185 | A4_cou/centre/flexion/D13_head / D13_chest | tete / thorax | thorax | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 186 | A4_cou/centre/flexion/D13_head / D13_clavicle.L | tete / thorax | thorax | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 187 | A4_cou/centre/inclinaison_droite/D13_head / D13_chest | tete / thorax | thorax | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 188 | A4_cou/centre/inclinaison_droite/D13_head / FR2_sq_epaule_butee_flexion.R | tete / thorax | thorax | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 189 | A4_cou/centre/inclinaison_gauche/D13_head / D13_chest | tete / thorax | thorax | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 190 | A4_cou/centre/inclinaison_gauche/D13_head / FR2_sq_epaule_butee_flexion.L | tete / thorax | thorax | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 191 | A4_cou/centre/rotation_droite/D13_head / D13_chest | tete / thorax | thorax | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 192 | A4_cou/centre/rotation_droite/D13_head / FR2_sq_epaule_butee_flexion.L | tete / thorax | thorax | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 193 | A4_cou/centre/rotation_gauche/D13_head / D13_chest | tete / thorax | thorax | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 194 | A4_cou/centre/rotation_gauche/D13_head / FR2_sq_epaule_butee_flexion.R | tete / thorax | thorax | 0 | zone cou, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 195 | B2_epaule/L/abduction+rotation_externe/D13_upper_arm.L / D13_chest | bras.L / thorax | thorax | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 196 | B2_epaule/L/abduction+rotation_externe/D13_upper_arm.L / D13_clavicle.L | bras.L / thorax | thorax | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 197 | B2_epaule/L/abduction/D13_upper_arm.L / D13_chest | bras.L / thorax | thorax | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 198 | B2_epaule/L/abduction/D13_upper_arm.L / D13_clavicle.L | bras.L / thorax | thorax | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 199 | B2_epaule/L/extension/D13_upper_arm.L / D13_chest | bras.L / thorax | thorax | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 200 | B2_epaule/L/extension/D13_upper_arm.L / D13_clavicle.L | bras.L / thorax | thorax | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 201 | B2_epaule/L/flexion+rotation_interne/D13_upper_arm.L / D13_chest | bras.L / thorax | thorax | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 202 | B2_epaule/L/flexion+rotation_interne/D13_upper_arm.L / D13_clavicle.L | bras.L / thorax | thorax | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 203 | B2_epaule/L/flexion/D13_upper_arm.L / D13_chest | bras.L / thorax | thorax | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 204 | B2_epaule/L/flexion/D13_upper_arm.L / D13_clavicle.L | bras.L / thorax | thorax | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 205 | B2_epaule/L/rotation_externe/D13_upper_arm.L / D13_chest | bras.L / thorax | thorax | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 206 | B2_epaule/L/rotation_externe/D13_upper_arm.L / D13_clavicle.L | bras.L / thorax | thorax | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 207 | B2_epaule/L/rotation_interne/D13_upper_arm.L / D13_chest | bras.L / thorax | thorax | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 208 | B2_epaule/L/rotation_interne/D13_upper_arm.L / D13_clavicle.L | bras.L / thorax | thorax | 0 | zone aisselle.L, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 209 | B2_epaule/R/abduction+rotation_externe/D13_upper_arm.R / D13_chest | bras.R / thorax | thorax | 0 | zone aisselle.R, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 210 | B2_epaule/R/abduction+rotation_externe/D13_upper_arm.R / D13_clavicle.R | bras.R / thorax | thorax | 0 | zone aisselle.R, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 211 | B2_epaule/R/abduction/D13_upper_arm.R / D13_chest | bras.R / thorax | thorax | 0 | zone aisselle.R, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 212 | B2_epaule/R/abduction/D13_upper_arm.R / D13_clavicle.R | bras.R / thorax | thorax | 0 | zone aisselle.R, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 213 | B2_epaule/R/extension/D13_upper_arm.R / D13_chest | bras.R / thorax | thorax | 0 | zone aisselle.R, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 214 | B2_epaule/R/extension/D13_upper_arm.R / D13_clavicle.R | bras.R / thorax | thorax | 0 | zone aisselle.R, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 215 | B2_epaule/R/flexion+rotation_interne/D13_upper_arm.R / D13_chest | bras.R / thorax | thorax | 0 | zone aisselle.R, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 216 | B2_epaule/R/flexion+rotation_interne/D13_upper_arm.R / D13_clavicle.R | bras.R / thorax | thorax | 0 | zone aisselle.R, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 217 | B2_epaule/R/flexion/D13_upper_arm.R / D13_chest | bras.R / thorax | thorax | 0 | zone aisselle.R, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 218 | B2_epaule/R/flexion/D13_upper_arm.R / D13_clavicle.R | bras.R / thorax | thorax | 0 | zone aisselle.R, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 219 | B2_epaule/R/rotation_externe/D13_upper_arm.R / D13_chest | bras.R / thorax | thorax | 0 | zone aisselle.R, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 220 | B2_epaule/R/rotation_externe/D13_upper_arm.R / D13_clavicle.R | bras.R / thorax | thorax | 0 | zone aisselle.R, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 221 | B2_epaule/R/rotation_interne/D13_upper_arm.R / D13_chest | bras.R / thorax | thorax | 0 | zone aisselle.R, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 222 | B2_epaule/R/rotation_interne/D13_upper_arm.R / D13_clavicle.R | bras.R / thorax | thorax | 0 | zone aisselle.R, pose dans la boîte balayée | — | 0 | — (couverte, 0 nœud) |
| 223 | B3_coude/L/flexion+pronation/D13_forearm.L / D13_chest | avant_bras.L / thorax | thorax | 2 | paire hors zones de compression | 15 : t 0.0 s3 ; t 0.1 s1,2,3,4,5 ; t 0.2 s1,2,3,4,5 ; t 0.3 s1,2,3,4 | 361 | retirée sur mesure, pose de la table hors balayage |
| 224 | B3_coude/L/flexion/D13_forearm.L / D13_chest | avant_bras.L / thorax | thorax | 2 | paire hors zones de compression | 15 : t 0.0 s3 ; t 0.1 s1,2,3,4,5 ; t 0.2 s1,2,3,4,5 ; t 0.3 s1,2,3,4 | 361 | retirée sur mesure, pose de la table hors balayage |
| 225 | B3_coude/R/flexion+pronation/D13_forearm.R / D13_chest | avant_bras.R / thorax | thorax | 2 | paire hors zones de compression | 15 : t 0.0 s13 ; t 0.1 s11,12,13,14,15 ; t 0.2 s11,12,13,14,15 ; t 0.3 s12,13,14,15 | 366 | retirée sur mesure, pose de la table hors balayage |
| 226 | B3_coude/R/flexion/D13_forearm.R / D13_chest | avant_bras.R / thorax | thorax | 2 | paire hors zones de compression | 15 : t 0.0 s13 ; t 0.1 s11,12,13,14,15 ; t 0.2 s11,12,13,14,15 ; t 0.3 s12,13,14,15 | 366 | retirée sur mesure, pose de la table hors balayage |
| 227 | B4_poignet/L/extension+inclinaison_radiale/FR2_sq_main_pouce_ip_joue_c.L / D13_chest | doigts.L / thorax | thorax | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 228 | B4_poignet/L/flexion/FR2_sq_main_pouce_mcp_joue_r.L / FR2_sq_lombaire_r4_couronne | doigts.L / thorax | thorax | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 229 | B4_poignet/L/inclinaison_radiale/FR2_sq_main_pouce_ip_joue_r.L / D13_chest | doigts.L / thorax | thorax | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 230 | B4_poignet/R/extension+inclinaison_radiale/FR2_sq_main_pouce_ip_joue_c.R / D13_chest | doigts.R / thorax | thorax | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 231 | B4_poignet/R/flexion/FR2_sq_main_pouce_mcp_joue_r.R / FR2_sq_lombaire_r4_couronne | doigts.R / thorax | thorax | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |
| 232 | B4_poignet/R/inclinaison_radiale/FR2_sq_main_pouce_ip_joue_r.R / D13_chest | doigts.R / thorax | thorax | 2 | paire hors zones de compression | — | 0 | — (0 nœud) |

### 7.8 FR3DV2-32 — essai de cuisse.L au niveau 5 : coût mesuré, calcul arrêté (2026-12-12)

**Pourquoi.** Après le déplacement du pouce de FR3DV2-27, le p99 du pas 3 → 4 de cuisse.L vaut 0,2508 cm (0,2499 avant),
au-dessus du seuil prudent 0,25 cm : l'assemblage refuse, et le témoin `B4_poignet/L/pronation`
(`FR2_sq_main_pouce_cmc_manchon.L / FR2_sq_hanche_coque_haut.L`) reste non recoupé. Levier retenu : la borne de
cuisse.L passe de 4 à 5 (§ 3.7, note FR3DV2-32), sans toucher à aucun seuil.

**Deux défauts corrigés avant tout calcul.** (1) Le lanceur ne calculait que le niveau nommé : avec la borne 5, un
balayage neuf n'aurait eu aucune pose du niveau 4 (un niveau ne porte que ses poses nouvelles), et les minima du niveau 5
auraient eu un trou. Il calcule désormais tous les niveaux manquants jusqu'à la borne (`niveaux_essai`). (2)
L'assemblage ne faisait qu'un instantané, au niveau nommé : le dernier pas aurait été 3 → 5, pas 4 → 5. Il passe
désormais par chaque niveau (4 puis 5).

**Cache.** Nouveau cache ; le `prep` refait est identique **sur tous les sites, cuisse.L compris**
(`comparer_prep(..., set())` : aucun écart) au cache du rejeu main/doigts de FR3DV2-27, dont les 3 952 résultats sont
liés (niveaux 0 à 4 de cuisse.L compris) ; plan identique (42 paires retenues, 30 au niveau 3). Lanceur :
`--segments cuisse.L --reutiliser <ce cache>`, 12 processus.

**Essai sur les 20 premières tâches terminées.** 42,8 s par tâche (39,9 à 50,8), 2 000 poses par tâche, 21,4 ms par
pose. Le niveau 5 compte **8 069 tâches** (16,1 millions de poses : 1 169 par paire A1, 1 054 pour `bassin / cuisse.L`,
1 pour le genou), 7,8 fois le niveau 4 (1 030 tâches, 32 110 s de calcul dans le cache source). Estimation : **240 800
à 345 100 s de calcul (67 à 96 h), soit 5,6 à 8,0 h murales à 12 processus** (pondéré par le coût du lanceur / moyenne
simple ; l'ancre du niveau 4, 31 s par tâche, donne 5,8 h). Au-dessus du budget de 3 h : **calcul arrêté** après 82
tâches (3 503 s de calcul), toutes valides ; le lanceur reprend là où il s'est arrêté.

**Ce qui reste.** cuisse.L n'est pas réassemblée, `enveloppes.json` n'est pas régénéré, le témoin reste en échec
attendu (marqueur FR3DV2-32 en place). Le niveau 5 entier demande une session de 6 à 8 h murales (ou plus de
processus), ou un autre levier.

### 7.9 FR3DV2-32 — niveau 5 terminé, artefact posé, témoin recoupé (2026-12-13)

Le balayage du niveau 5 a été **terminé** (la session de 6 à 8 h annoncée au § 7.8, faite) : **8 069 / 8 069 tâches**,
`erreurs: []`, `durees.niveaux_s = 404 103,7 s`. Aucun calcul n'a été relancé pour poser l'artefact : `enveloppes.json`
est écrit à partir du résultat de ce balayage, borne `cuisse.L = 5` appliquée.

**Verdict de cuisse.L, pas 4 → 5, au seuil fixe** (m = 0,175 cm, seuil 0,35 cm) :

| `champ_p99_cm` | k1 | k2 | k3 | k4 (pas 3 → 4) | k5 (pas 4 → 5) |
|---|---:|---:|---:|---:|---:|
| valeur (cm) | 1,5173 | 1,0668 | 0,5368 | **0,2508** | **0,0713** |

Le pas qui juge est 4 → 5 : p99 **0,0713 cm** ≤ 0,25, carte **0,15 cm** ≤ 0,25 → **`convergé`**, prudence
`retraits hors balayage` (volume publié 795,6 cm³ à la grille du niveau 5, contre 806,1 cm³ au niveau 4). Le témoin
`B4_poignet/L/pronation/FR2_sq_main_pouce_cmc_manchon.L / FR2_sq_hanche_coque_haut.L` est **recoupé** (segment cuisse.L,
cm 25,9293, épaisseur 0,0) : le marqueur `TEMOINS_NON_RECOUPES_ATTENDUS` est retiré, et `controle_recoupement` rend
218 témoins de la table sur un segment calculé, **0 contradiction, 0 manquant**.

**Les quatre valeurs de B5 ne bougent pas** (une géométrie n'a pas changé, seule une enveloppe de distance) : pince
**66,5°** (face à face, exacte), recouvrement pouce / auriculaire **1,191 cm sur 88 / 88**, pose 2 contact **0,0443 cm**
(P1 51,89°), poing **0 / 7 021** paires pénétrantes (croisement annulaire / auriculaire 0 cm).

**Écarts hors cuisse.L, mesurés et attribués.** L'artefact versionné datait de 82dd8ae (`enveloppes.json` régénéré
avant le § 30 de FR3DV2-27) : le rejeu reprend donc aussi les conséquences du déplacement du pouce de FR3DV2-27 et de la
table des dégagements réécrite (69285a7). Ils sont listés ici, chiffrés, et non corrigés :

- `segments.thorax` : volume publié **4 535,5 → 4 539,6 cm³** (+0,09 %), **33 nœuds retirés en moins** — la seule
  différence est le retrait `B4_poignet/*/flexion/FR2_sq_main_pouce_bout.* / FR2_sq_lombaire_r4_couronne` (le bout du
  pouce a bougé) ; le jeu retiré du nouveau calcul est inclus dans l'ancien (A ⊃ B, 33 nœuds de moins, 0 de plus) ;
- `segments.main.L.convergence` : champ p99 du niveau 1 **0,3102 → 0,308 cm**, du niveau 2 **0,3225 → 0,3191 cm** ;
- `recoupement` : 22 témoins portant une pièce `FR2_sq_main_pouce_*` changent de `cm` (les autres sont identiques) ;
- `paires` : aucune paire hors cuisse.L ne change de `temoins`, de `niveaux` ni de `retenue` ; trois paires changent
  leur `marge_min_criblage_cm` de moins de 0,0033 cm (`bassin / doigts.L` et `bassin / doigts.R` 1,5382 → 1,535 ;
  `doigts.L / main.L` −0,1933 → −0,1937), très loin du crible de 4 cm : aucune ne change de sort ; une paire
  (`bassin / doigts.L`) voit ses 8 témoins **réordonnés** (même ensemble, indices permutés) ;
- `ossature_points/doigts.L` et `.R` : **57 → 55** points (échantillonnage à 2 cm de la surface des doigts, qui a
  changé au § 30 de FR3DV2-27).

Aucun de ces écarts ne touche un seuil, une butée du pouce (25 / 17), la pince, `segment_affinage` ou la géométrie.

### 7.10 FR3DV2-31 — la garde : les artefacts qui montent B5 enregistrent les paramètres de B5 (2026-12-13)

**Ce que la garde couvre.** Toute scène qui monte B5 écrit désormais l'empreinte `parametres.B5`, **exactement sous
la forme de `mesures_b5.json`** (`fr3d.checks.empreinte_b5.empreinte_b5()` : `asdict` de `b5_main.Parametres` + le
bloc `couplage`, sans horodatage — c'est la seule sérialisation du dépôt, `fr3d.checks.main.parametres_scene`
l'appelle aussi). Quatre artefacts sont contrôlés, un appel de `controle_peremption` par artefact dans `build.py` :
`mesures_a1_a4.json` (`scene_colonne_cou.py`), `mesures_c1_c3.json` (`scene_jambes.py`), `mesures_c4.json`
(`scene_orteils.py`) et `mesures_b2_b4.json` (`scene_epaule_poignet.py` — quatrième cas, **mesuré** : la scène monte
B5 depuis FR3DV2-27 sans l'enregistrer. `mesures_b5.json` était déjà couvert par
`fr3d.checks.main.parametres_scene`, `enveloppes.json` par FR3DV2-30). Aucune autre scène ne monte B5 : l'inventaire
est écrit dans `fr3d/checks/empreinte_b5.py` et tenu par `tests/test_empreinte_b5.py`
(`test_le_perimetre_est_l_inventaire_ecrit`).

**Ce qu'il refuse.** Une empreinte présente et différente de `b5_main.PARAMS` échoue en nommant la scène, l'artefact
et chaque champ changé (nom pointé, valeur enregistrée → valeur du build) : « artefact … périmé (…/scene_…py) : la
scène a été jouée avec d'autres paramètres de B5 que le build — paramètres changés, relancer la scène :
longueur_main 18.1831 → 18.1832 ». Un artefact qui monte B5 **sans** empreinte échoue franchement.

**Dérogations nommées** — échecs attendus écrits en ligne, sur le modèle de `TEMOINS_NON_RECOUPES_ATTENDUS`. Ces
artefacts ont été calculés avant la pose de l'empreinte ; l'absence de `B5` est admise et **levée par FR3DV2-24**
(« rejouer les enveloppes / artefacts après FR3DV2-27 ») :

| artefact | scène | raison | levée |
|---|---|---|---|
| `mesures_a1_a4.json` | `fr3d/blender/scene_colonne_cou.py` | calculé avant FR3DV2-27 ; empreinte B5 posée par FR3DV2-31 | FR3DV2-24 |
| `mesures_c1_c3.json` | `fr3d/blender/scene_jambes.py` | calculé avant FR3DV2-27 ; empreinte B5 posée par FR3DV2-31 | FR3DV2-24 |
| `mesures_c4.json` | `fr3d/blender/scene_orteils.py` | calculé avant FR3DV2-27 ; empreinte B5 posée par FR3DV2-31 | FR3DV2-24 |
| `mesures_b2_b4.json` | `fr3d/blender/scene_epaule_poignet.py` | B5 monté depuis FR3DV2-27, empreinte posée par FR3DV2-31 | FR3DV2-24 |

La dérogation ne couvre que l'**absence** d'empreinte : une dérive de B5 échoue franchement, même pour ces
quatre-là. La liste **se vide d'elle-même** : une entrée n'est lue que tant que l'artefact n'a pas de `parametres.B5` ;
au rejeu, l'empreinte est présente, l'entrée n'est plus consultée, plus aucune ligne « ÉCHEC ATTENDU » n'est écrite,
et aucun geste n'est nécessaire (aucun artefact n'a été rejoué pour ce ticket : la garde se pose sur les fichiers
tels quels). *Suite : les quatre artefacts sont rejoués et la table est vidée à la main, § 7.11.*

**Contrôles.** `tests/test_empreinte_b5.py` : un test par scène (artefact rejoué → passe ; un seul paramètre de B5
décalé d'un cran → échec, avec son nom), l'empreinte identique à `mesures_b5.json`, un artefact hors liste sans
empreinte qui échoue franchement, une dérive sur un artefact dérogé qui échoue franchement, et la dérogation qui ne
sert plus quand l'empreinte est là.

**Complément (session 2).** La liste des dérogations est **figée** : `test_la_liste_ne_peut_que_se_vider` (y ajouter une
entrée le casse, en retirer une est permis) ; l'inventaire est recoupé contre la table de ce que les scènes montent,
`fr3d.checks.ossature.SCENES` (`main = b5`) : `test_inventaire_recoupe_la_table_des_scenes`. Rejouer ces quatre scènes
(FR3DV2-24) ajoute des feuilles `parametres/B5/*` absentes de leur ligne de base : elles sont déclarées comme ajouts
(un champ qui ne mesure rien) dans `ossature.AJOUTS_PAR_ARTEFACT`, sinon l'étape « étape 8 — 6. ligne de base » du build
les compterait comme écarts non déclarés (`test_rejouer_ne_bascule_pas_la_ligne_de_base`). Hors de `ossature.SCENES`,
quatre scripts Blender montent B5 sans en consigner l'empreinte entière et ne sont **pas** gardés ici :
`contact_doigts_cuisse.py` et `abduction_degagement_majeur.py` (ils consignent `longueur_main_cm` ; leurs chiffres sont
recoupés contre `mesures_b5.json` par `fr3d.checks.main.controle_contacts_attendus`), `planche_ossature.py`
(`planches_passe10.json`) et `planche_oppositions_arche.py` (une planche).

### 7.11 FR3DV2-24 — les quatre artefacts dérogés rejoués, table `SANS_EMPREINTE_ATTENDU` vidée (2026-12-13)

**Ce qui a été fait.** Les quatre scènes de la table ont été rejouées sur les paramètres de B5 de `main = 3f0d8a2`, avec
la ligne de commande documentée de chacune (docstring de la scène ; docs/FR3DV2-4-colonne-cou.md,
docs/FR3DV2-4-etape5-pr-b.md, docs/FR3DV2-4-epaule-poignet.md), Blender 4.5.9, `--refs C:/Sessions/_refs/fr3dv2-dummy13`,
bundle de silhouette sha256 `3c1215…` (celui que les artefacts consignent). Quatre processus en parallèle, priorité
BelowNormal, un journal par scène ; tous sortis, aucun orphelin.

| scène | artefact | durée murale (≈, à 15 s près) |
|---|---|---:|
| `scene_orteils.py` | `mesures_c4.json` | 74 s |
| `scene_jambes.py` | `mesures_c1_c3.json` | 745 s |
| `scene_colonne_cou.py` | `mesures_a1_a4.json` | 1 029 s |
| `scene_epaule_poignet.py` | `mesures_b2_b4.json` | 1 175 s |

**L'empreinte.** Les quatre artefacts portent `parametres.B5` (150 feuilles chacun), égale à `empreinte_b5()` du
build. Les quatre entrées de `SANS_EMPREINTE_ATTENDU` ne sont plus lues — vérifié sur le code
(`controle_empreinte` ne consulte la table que si `"B5" not in parametres`) et sur la sortie du build (plus aucune
ligne « ÉCHEC ATTENDU — … pas d'empreinte B5 »).

**La table : vidée à la main, et pourquoi.** Elle cesse d'être *lue* d'elle-même, mais ses entrées restent dans le
code. Une entrée morte n'est pas neutre : si un artefact reperdait son empreinte (scène revenue en arrière, artefact
recopié d'une branche ancienne), l'absence serait de nouveau admise en « ÉCHEC ATTENDU » au lieu d'échouer
franchement. La table est donc vidée (`SANS_EMPREINTE_ATTENDU = {}`) ; les tests « l'artefact actuel est un échec
attendu » deviennent « l'artefact actuel porte l'empreinte du build » et « sans empreinte, il échoue franchement »
(`tests/test_empreinte_b5.py`), et `test_la_table_est_videe_apres_le_rejeu` la tient vide.

**Les valeurs qui bougent — chiffrées, attribuées, rien d'absorbé.** Aucun seuil, aucune tolérance, aucune marge n'a été
touché. Écarts entre l'artefact de `origin/main` et l'artefact rejoué, hors `parametres.B5` (tableau complet :
docs/FR3DV2-24-rejeu-artefacts.md) :

| artefact | calculé à | feuilles hors B5 qui changent | dont mesures | cause |
|---|---|---:|---:|---|
| `mesures_b2_b4.json` | 5cba695 (clôture de FR3DV2-27) | **0** | 0 | — (déjà calculé avec la main de la clôture) |
| `mesures_c4.json` | f3d4349 (FR3DV2-29) | 13 | **0** | caméras seulement : la main B5 a 3 pièces de plus par main (`paume_annulaire`, `paume_auriculaire`, `paume_thenar`, FR3DV2-27), présentes en copies posées → cadre `sources` 1 186 → 1 198, `points` 210 754 → 225 538 ; seule la vue trois-quarts change d'étendue (133,53 → 132,877 cm), les mains la bornent |
| `mesures_c1_c3.json` | f3d4349 (FR3DV2-29) | 238 | 39 (+ 137 `avant_apres`, 62 caméras) | main B5 de FR3DV2-27 : **chaque** distance qui bouge a pour paire la plus proche une pièce `FR2_sq_main_*`, avant ET après |
| `mesures_a1_a4.json` | bc235ef (FR3DV2-27 § 28.7) | 264 | 84 scalaires + 116 coordonnées de témoins (+ 40 `avant_apres`, 24 caméras) | main B5 de FR3DV2-27 (§ 30 à 34) : les dégagements A1 ne changent que sur les cibles `bras_jambes` (185) et `bras_bassin` (4, pas intermédiaires de la course) — celles qui portent la main |

Preuves de l'attribution :

- entre bc235ef et `main`, le seul module de géométrie modifié qu'importent les scènes est
  `fr3d/articulations/b5_main.py` ; les autres modifications (`fr3d/checks/colonne.py`, `epaule.py`, `jambe.py`,
  `ossature.py`) n'ajoutent que `parametres.B5` ou des bases de ligne de base ;
- le jeu main–cuisse au repos **5,1487 → 5,1991 cm** est exactement celui déjà mesuré et écrit lors de la bascule de
  la ligne de base de `mesures_b5.json` (35fc4fd, commentaire de `ossature.LIGNES_DE_BASE`) ;
- dans `avant_apres`, la colonne **« avant » ne bouge jamais** ; seules bougent « après », « main_b5 », « part_main »,
  « total » (et « part_miroir » 3 fois, côté droit) ;
- **aucune butée ne bouge** (aucun `butee_deg`, aucun `butees_modules_deg`).

Les écarts à lire (la main de FR3DV2-27 contre la cuisse) :

- A1 inclinaison (L/R), jeu bras–jambes à la butée : **0,667 → 0,5746 cm** (−0,0924), paire `paume_thenar` / cuisse
  (pièce nouvelle de FR3DV2-27) ; inclinaison disponible bras pendant 12,31 → 12,78° ; abduction nécessaire
  12,12 → 12,19° ;
- A1 rotation (L/R), à la butée : 4,8886 → 5,1989 cm (paire `pouce_p2` → `pouce_bout`) ; minimum de course
  4,5369 → 4,6253 cm, à 37,798 → 33,074° ;
- A1 flexion, bras–jambes : minimum 4,6239 → 5,0583 cm ; flexion + rotation gauche : 3,791 → 4,4898 cm ;
- C1 hanche (L/R), segment main–cuisse : extension 7,0344 → 6,9737, rotation externe 4,649 → 4,5498, rotation
  interne 6,2322 → 6,1675 cm ; amplitude d'abduction disponible bras pendant 30,62 → 30,5° ;
- C2 genou, flexion, tibia–main : 13,9483 → 14,2201 cm (paire `auriculaire_ipd_joue_c` → `auriculaire_bout`) ;
- poses fonctionnelles : assise et genoux 8,4563 → 8,9214 et 4,9453 → 5,1991 cm ; fente R 6,9782 → 6,8954 cm.

**La cascade : table des dégagements régénérée.** Le premier build après le rejeu a échoué sur 4 erreurs, toutes en
aval des écarts ci-dessus : `test_table_a_jour` et « étape 8 — 9. » (table périmée), « étape 8 — 11. » et
`test_indeterminees_bornes_mesurees` (borne de l'écart « indéterminée » épinglée). Corrigé sans toucher un seuil :

- `python -m fr3d.checks.degagement --ecrire` : 338 entrées ; 4 paires remplacées (C1 L/R extension et rotation
  externe, `pouce_mcp_joue_r` → `pouce_ip_joue_r` contre la cuisse), 11 entrées modifiées, toutes à une paire de la
  main (A1 `bras_jambes` ×8, A1 `bras_bassin` — la course seule, C1 rotation interne ×2) ;
- C1 D rotation interne, écart « indéterminée » : 3,3893 → 6,1329 (main) → 6,1675 (miroir), part miroir
  0,0579 → **0,0346** : borne **6e-2 → 4e-2 cm** (une valeur mesurée épinglée par le test, pas une tolérance) ;
- recoupement `enveloppes.json` / nouvelle table (`controle_recoupement`) : **0 erreur**, `enveloppes.json` non
  régénéré.

**Signalé, non touché.** `fr3d.checks.sections_charnieres.ASYMETRIE_MIROIR_D13_CM = 0.0579` (FR3DV2-30, « § 2 :
FR3DV2-29 § 14.3 ») est un seuil de méthode figé avant les chiffres, pris sur la part miroir qui vaut désormais
0,0346 cm. Il reste à 0,0579 (règle : aucun seuil ne bouge) ; s'il doit suivre la mesure, c'est une décision de
FR3DV2-30, pas de ce rejeu.

### 7.12 Phase 2 — la méthode de la sous-couche souple (2026-12-13)

Écrite à part, avant tout chiffre : docs/FR3DV2-24-sous-couche.md (règle exécutable `fr3d/checks/sous_couche.py`, tests
`tests/test_sous_couche.py`). Elle **utilise** la méthode des enveloppes telle quelle (zones de compression, seuil
`2 m`, pas `h`, niveaux, règle prudente) et n'en change aucun paramètre ; aucun balayage n'est rejoué, `enveloppes.json`
n'est pas touché.
