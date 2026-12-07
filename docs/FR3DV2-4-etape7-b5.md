# FR3DV2-4 — étape 7 : B5, les mains (phase 1)

Branche `fr3dv2-4-etape7-b5`, partie de `origin/main = 719be67` (étape 6, C4 fusionnée). H = 160,00 cm.

La main de Dummy 13 (`hand-open`) est **remplacée** : c'est un seul maillage d'un tenant, à 1,60 m **18,05 cm** du centre
du poignet au bout des doigts et **9,81 cm d'épaisseur**, contre 17,23 cm de longueur sur la silhouette et environ
3 cm d'épaisseur pour une paume de femme. C'est une erreur de proportion, pas un style : elle ne peut pas servir de
non-régression. La nouvelle main est construite en primitives (paume, métacarpiens, phalanges, charnières), pièces
rigides sur os ; FR3DV2-16 gardera les os, les axes et les longueurs, et changera les volumes.

## 1. Protocole de mesure — écrit AVANT tout chiffre de la nouvelle main

Ce paragraphe est commité seul, avant que la main ne soit construite ni mesurée (une règle écrite après le chiffre est
une justification, pas un contrôle). Il ne sera pas réécrit après la mesure ; ce qui suit la mesure s'écrit au § 2.

### 1.1 Les trois cotes

| cote | sur la référence | sur la main construite |
|---|---|---|
| **longueur** | pli du poignet -> bout du majeur, silhouette | du centre du poignet W (B4) au point le plus distal des pièces du majeur, le long de l'axe u de la main, au repos |
| **largeur de paume aux têtes métacarpiennes** | table anthropométrique féminine citée (§ 1.3) | étendue, le long de v (radio-cubital), des pièces des quatre doigts et de la paume (pouce exclu) dans la bande des charnières MCP |
| **épaisseur de paume** | hypothèse (§ 1.4) | étendue, le long de w (normale à la paume), des pièces de l'os `main` (pouce exclu) |

Chaque cote est écrite en cm **et en fraction de H** (H = 160,00 cm). Le côté droit est le miroir exact du gauche
(contrôlé par empreintes) : on mesure le gauche.

**W et le pli du poignet.** La silhouette donne le pli (bout distal de l'étranglement de l'avant-bras) ; l'ossature
donne le centre W de la charnière du poignet B4. On les **identifie** : c'est une hypothèse, écrite telle. La main de
Dummy 13 a été mesurée de la même façon (18,05 cm depuis W), la comparaison est donc homogène.

### 1.2 Longueur : 17,23 cm, tolérance = incertitude de la méthode silhouette

- **Référence** : `fr3d/exploration/mesures_silhouette.json`, `details_silhouette.longueur_main_le_long_de_l_axe` =
  **17,2333 cm** (côté gauche ; le droit lit 16,9696 cm).
- **Méthode silhouette** (`fr3d/exploration/silhouette.py`, `mesurer(pas = 0,25)`) : le bras est suivi par tranches
  horizontales de pas b = 0,25 cm ; le bout des doigts est la plus basse tranche du bras, le pli du poignet est une
  tranche ; la longueur est (z_poignet − z_bout) / cos i, i = inclinaison du bras = 21,81°.
- **Incertitude de la méthode** : chaque bout est lu sur une tranche, au pire à un pas près, et les deux erreurs
  s'ajoutent au pire : **u = 2 b / cos i = 2 × 0,25 / cos 21,81° = 0,54 cm**. Tolérance retenue : **± 0,54 cm**
  (code : `fr3d.checks.main.tolerance_longueur`). Constat qui la soutient, déjà dans l'artefact avant cette étape :
  gauche et droit diffèrent de 0,26 cm, exactement une tranche au poignet (83,3867 contre 83,1367 cm) sur un maillage
  symétrique.
- **Contrôles croisés** (information, ils ne décident pas) :
  - **0,108 H = 17,28 cm** : Drillis & Contini 1966, repris par Winter, *Biomechanics and Motor Control of Human
    Movement*, fig. 4.1 (la source de `fr3d/measures/proportions.py`). Le coefficient 0,108 n'a **pas été relu** dans
    cette session (page inaccessible depuis le serveur) : écrit tel ;
  - **ANSUR II**, femmes (Gordon et al. 2014, *2012 Anthropometric Survey of U.S. Army Personnel*, NATICK/TR-15/007,
    N = 1986) : longueur de main 181,1 ± 10,1 mm (stylion -> bout du majeur), stature 1628,5 ± 64,2 mm, soit
    **0,1112 H = 17,79 cm** à 1,60 m. Lu dans le texte OCR du rapport (archive.org, DTIC ADA611869), p. 132 et 194.

### 1.3 Largeur de paume : plafond sourcé, **0,0480 H = 7,68 cm**

**ANSUR II**, femmes, même rapport, p. 128 : *hand breadth*, « breadth of the right hand between the landmarks at
metacarpale II and metacarpale V » (p. 127) — c'est exactement la largeur aux têtes métacarpiennes — **78,2 ± 3,8 mm**
pour une stature de 1628,5 mm, soit **0,04802 H = 7,68 cm** à 1,60 m. (ANSUR 1988, NATICK/TR-89/044, p. 187 : 79,4 ±
3,8 mm pour 1629,4 mm, 0,0487 H : même ordre.)

Le « 7,5 cm » du brief était un ordre de grandeur ; **le plafond retenu est la valeur sourcée, 7,68 cm**. Règle : la
largeur de la main construite (une ossature, sous la peau) est **au plus** ce plafond. On ne la mesure pas sur la
silhouette : c'est un maillage de base aux doigts réunis, sans têtes métacarpiennes lisibles (la tête des métatarsiens
y était déjà « non mesurable », étape 6).

### 1.4 Épaisseur de paume : **hypothèse 3,0 cm (0,01875 H), source manquante**

Aucune table anthropométrique féminine citée n'a été trouvée : ANSUR II ne mesure pas l'épaisseur de la main (sa
section main : largeur, tour, longueur), ANSUR 1988 non plus, ni le rapport main de Greiner (NATICK/TR-92/011). Le
plafond de **3,0 cm** est donc une **HYPOTHÈSE**, écrite telle ; **la source manquante est une dette du ticket**. Règle :
l'épaisseur de la main construite est au plus 3,0 cm.

### 1.5 Le rouge prévu : la main de Dummy 13

La règle doit échouer sur la main actuelle, et l'échec est un test (`tests/test_main.py`, `test_rouge_main_dummy13`) :
longueur **18,05 cm** (repère `bout_doigts` de `hand-open`, 1,528 cm de figurine × 11,817) hors de 17,23 ± 0,54 (écart
0,82 cm) ; épaisseur **9,81 cm** (`mesures_silhouette.json`, `leviers.main.epaisseur_x_cm`) au-dessus de 3,0 cm. Sa
largeur aux têtes métacarpiennes n'a jamais été mesurée (seulement 16,98 cm pouce compris) : **à mesurer**, elle ne
fait pas partie du rouge.

### 1.6 Butées : sources et tolérance

- **Cibles de flexion : MCP 90°, IPP 100°, IPD 70°** — amplitudes **actives** normales des doigts, *AMA Guides to the
  Evaluation of Permanent Impairment*, 5e éd. (2001), chapitre 16, figures 16-25 (MP), 16-23 (PIP), 16-21 (DIP) : 0 %
  de déficit à 90°, 100°, 70° ; « active motion measurements take precedence » (p. 451). Lu sur des reproductions des
  figures (source secondaire : support de cours AADEP de Darby), pas dans le livre.
- **Tolérance en dépassement : +1°**, comme C4 (61° pour 60°) : la butée mesurée est dans **[cible ; cible + 1°]**.
- **Extension : butée à 0°**, au jeu près (]0 ; 1°]) — **pas d'hyperextension de la MCP**. C'est une **décision** (de
  Friday, cohérente avec le genou ; une figurine ne gagne rien à hyperextendre), contre l'anatomie : les mêmes
  *Guides* donnent +20° d'hyperextension normale à la MCP.
- **Pouce** : MCP 60°, IP 80° — **choix de conception** dans ce ticket (le brief ne fixe pas de cible au pouce) ; la
  source AMA du pouce n'a pas été lue : à sourcer.

### 1.7 Couplage (un degré de liberté par doigt)

- **IPD / IPP = 0,70** — couplage tendineux : Rijpkema & Girard 1991, *Computer animation of knowledge-based human
  grasping*, Computer Graphics 25(4):339–348, écrivent l'état d'un doigt (q1, q2, q3, 2/3 q3), soit **2/3 ≈ 0,67**
  (vu dans l'index du texte, l'article n'a pas pu être ouvert). On retient **0,70** = 70° / 100°, le rapport des deux
  cibles : les deux butées arrivent ensemble. L'écart à 2/3 (0,033) est écrit, pas caché.
- **MCP / IPP = 0,90** — **CHOIX DE CONCEPTION** : il n'existe aucun couplage anatomique fixe entre la MCP et l'IPP.
  0,90 = 90° / 100° : la MCP arrive à sa cible avec l'IPP.
- **Pouce : deux degrés de liberté** — l'opposition (rotation du métacarpien sur la paume) et la flexion couplée MCP /
  IP (IP = 80/60 de la MCP, choix de conception). C'est le pouce qui porte la pince, pas l'index.

### 1.8 Longueurs des segments (l'interface que FR3DV2-16 garde)

Fractions de la longueur de la main (Buchholz, Armstrong & Goldstein 1992, *Anthropometric data for describing the
kinematics of the human hand*, Ergonomics 35(3):261–273). **Les coefficients n'ont pas été relus dans le texte
primaire** (la table renvoie à la thèse de Buchholz, 1989, introuvable en ligne) : ils sont repris tels qu'ils
circulent dans la littérature secondaire, et leur vérification est une **dette**. Ils ne décident d'aucun contrôle :
seule la longueur totale (§ 1.2) est contrôlée.

### 1.9 Poing, pince, collisions

- **La fin de course par contact avec la paume l'emporte sur les cibles.** Pour chaque doigt, le degré de liberté
  monte jusqu'au premier contact avec la paume ou un autre doigt ; la fin de course est le plus petit de ce contact et
  des butées. Les angles à cet arrêt sont **rapportés face aux cibles**, jamais substitués.
- **Pince bout à bout** en phase 1 : le centre du bout du pouce est sur l'axe du bout de l'index, à 0,05 cm de jeu
  devant lui ; la pose est **résolue** (trois inconnues : flexion de l'index, opposition et flexion du pouce), pas
  écrite à la main — elle doit survivre à un changement de longueur des phalanges (contrôlé à ± 10 %). La **pince
  pulpe contre pulpe** est **impossible sous ce couplage** (elle exige une IPD tendue, IPP fléchie) : **dette pour
  FR3DV2-16**.
- **Pas d'interpénétration** : critère **binaire**, deux maillages fermés qui s'intersectent (arête contre triangle,
  ou un solide dans l'autre, `fr3d/checks/collisions.py`). Les os qui **partagent un axe** (paume / p1, p1 / p2,
  p2 / p3 d'un même doigt ; paume / métacarpien du pouce / p1 / p2) sont **exclus**, et la **liste d'exclusions est
  écrite dans `mesures_b5.json`** ; leur contact, s'il arrive, est la butée, mesurée sur ses surfaces dédiées. Un doigt
  ne traverse ni la paume, ni son voisin.
- **Simple précision** : Blender stocke en float32 ; une distance mesurée sous **0,001 cm** compte comme un contact.
  On ne compare jamais à zéro absolu.
