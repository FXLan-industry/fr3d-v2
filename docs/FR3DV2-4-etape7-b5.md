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

## 2. La mesure, et ce que dit la règle

Le § 1 a été commité seul (`037f6ab`), puis la règle est devenue du code **avant que la main n'existe** (`e0d9d4d`,
`fr3d/checks/main.py`) : le rouge sur Dummy 13 est constaté là, la main B5 vient ensuite (`45c7e43`). Contrôle
`B5 1.` du build :

| | longueur | largeur de paume | épaisseur de paume | verdict |
|---|---:|---:|---:|---|
| référence | 17,23 ± 0,54 cm (0,1077 H) | ≤ 7,68 cm (0,0480 H) | ≤ 3,0 cm (0,0188 H, hypothèse) | |
| **Dummy 13** (`hand-open`) | **18,06 cm** (0,1129 H) | à mesurer | **9,81 cm** (0,0613 H) | **ROUGE** : longueur hors tolérance (+0,82 cm), épaisseur × 3,3 |
| **B5** | **17,23 cm** (0,1077 H) | **6,45 cm** (0,0403 H) | **1,26 cm** (0,0079 H) | conforme |

Sortie du rouge, telle quelle : `longueur 18.06 cm : hors de 17.23 ± 0.54 cm (silhouette, incertitude de la méthode)`
et `épaisseur de paume 9.81 cm > plafond 3.00 cm`. Contrôles croisés : 0,108 H = 17,28 cm ; ANSUR II 17,79 cm.

La largeur et l'épaisseur de B5 sont celles d'une **ossature**, sous la peau : elles sont sous les plafonds, pas
égales. Ce qui est contrôlé, c'est qu'aucune pièce ne dépasse la main d'une femme de 1,60 m.

**Précision ajoutée après la première mesure de la pince, écrite comme telle.** Le § 1.9 définissait la pince par la
position du bout du pouce sur l'axe du bout de l'index. La première solution trouvée la satisfaisait avec le pouce à
**112°** de l'opposition : le contact tombait sur le flanc du pouce, pas sur son bout. Le contrôle exige désormais que
le contact soit sur les deux calottes (face à face < 90°) ; la solution retenue est à 17,4°. Le dessin du pouce (centre
de l'opposition, angle au repos, plan de flexion, axe d'opposition) a été choisi par une recherche sur grille puis Newton
(`fr3d.checks.main.resoudre_pince`) pour qu'une pince bout à bout existe à 0,9, 1 et 1,1 fois la longueur.

## 3. B5 construit

Fiche : `docs/modules/B5-main.md`. Toutes les butées sont sur bec / pont (contrôlé), G = D :

| charnière | cible | butée mesurée | extension |
|---|---:|---:|---:|
| MCP | 90° | 90,69° | 0,5° |
| IPP | 100° | 100,69° | 0,5° |
| IPD | 70° | 70,69° | 0,5° |
| MCP / IP du pouce (choix) | 60° / 80° | 60,56° / 80,56° | 0,5° |

## 4. Poing — annoncé avant la planche : c'est un **poing carré**

Un degré de liberté par doigt, MCP = 0,9 IPP, IPD = 0,7 IPP : les quatre doigts se plient ensemble, en angles droits.
**La paume n'arrête aucun doigt** (aucun contact paume / doigt sur toute la course) : la fin de course est celle des
butées, t = 100,69°, soit **MCP 90,62°, IPP 100,69°, IPD 70,48°** face aux cibles 90 / 100 / 70°. La règle « la paume
l'emporte » est en place et testée (`test_rouge_la_paume_l_emporte` : avec une paume de 7 cm, les doigts s'arrêtent sur
elle avant les butées) ; avec une ossature de 1,26 cm d'épaisseur, elle ne joue pas. Le pouce reste au repos au poing.

## 5. Pince pouce–index bout à bout

Index t = 62,18° (MCP 55,96°, IPP 62,18°, IPD 43,53°), opposition 101,15°, flexion du pouce 49,04° (IP 65,38°) ; bouts
à 0,05 cm, face à face 17,4°, aucune interpénétration. À 0,9 et 1,1 fois la longueur : résolue aussi (contrôle `B5 5.`,
test `test_pince_survit_aux_longueurs`). La **pince pulpe contre pulpe est impossible** sous ce couplage (IPD tendue,
IPP fléchie) : dette FR3DV2-16.

## 6. Collisions et dégagement — `fr3d/articulations/mesures_b5.json`

- **Interpénétration** (binaire, `fr3d/checks/collisions.py`) : aucune au repos, au poing, à la pince, à l'opposition
  0 à 120°, ni sur le corps entier (repos, et chaque pose de main coude à 90° et bras écartés de 20°).
- **Exclusions** : 15 paires d'os par côté (paume / p1, p1 / p2, p2 / p3 de chaque doigt ; paume / métacarpien du pouce /
  p1 / p2), écrites dans `exclusions` de l'artefact ; contrôlé égal au code.
- **float32** : une distance sous 0,001 cm compte comme un contact.
- **`degagement`** : `B5_main` / côté / `<charnière>_<sens>` -> `butee_deg`, `cm`, `H`, `paire`, `cible` (`main` ou
  `corps`), `pose`, `segment_*` — même structure que `mesures_c1_c3.json` et `mesures_c4.json` (même fonction). La plus
  serrée : **MCP du majeur à sa butée de flexion, bras pendant : 0,25 cm** (0,0015 H) entre le bout du majeur et la
  membrure de cuisse de Dummy 13 — le poing complet, lui, se replie et s'en éloigne. À reprendre par FR3DV2-24 avec les
  coques.

## 7. Non-régression

La scène `fr3d/blender/scene_mains.py` monte l'ossature entière **sans la main de Dummy 13** et mesure la nouvelle
main ; elle garde la main de Dummy 13 à part pour mesurer « avant » de la même façon, et le build vérifie que ces
mesures « avant » reproduisent les artefacts des étapes précédentes (même paire, au 1e-3 cm près).

| chiffre acquis | avant | après | explication |
|---|---:|---:|---|
| jeu main–cuisse au repos | 3,4416 cm (`D13_hand / D13_thigh`, reproduit) | **7,9311 cm** (`pouce_mcp_joue_r / D13_thigh`) | **la main change** : ossature de 1,26 cm d'épaisseur au lieu d'un bloc de 9,81 cm ; la plus proche du corps entier est `pouce_cmc_manchon / hanche_coque_bas`, 7,50 cm |
| butées du poignet B4 | 81,94 / 72,0 / 22,1 / 32,1 / 81,94 / 81,94° | **inchangées** | B4 n'est pas modifié |
| jeu main / avant-bras aux 6 butées de B4 | 1,0838 / 1,0805 / 0,9055 / 0,6562 / 8,5703 / 8,5703 cm | **identiques** | même paire (`poignet_col_main / joues, butée de flexion`) ; voir le rouge ci-dessous |
| main / corps aux butées de B4 | 13,97 à 21,46 cm | 19,05 à 21,46 cm | la main change ; aucun contact |
| hauteur, hanche -> thorax, rotation interne d'épaule, axe du genou, butées C1 à C4, sol | 160,00 cm, 22,91 cm, 0,4236 cm, 0,2496 cm, … | **inchangés** | aucun de leurs paramètres ni de leurs artefacts ne change (contrôles du build verts) ; point bas de la scène des mains : 0,55 cm (`orteils_bout`), rien sous z = 0 |

**Rouge en cours de route.** À la première passe de la scène, la paume commençait à 2,2 cm de W : aux inclinaisons du
poignet, elle s'approchait des joues du radius — main / avant-bras 0,9055 -> **0,7143 cm** (radiale) et 0,6562 ->
**0,4481 cm** (cubitale), paire `main_paume / poignet_joue_*`. Reculée à 2,7 cm, les jeux redeviennent ceux de l'étape
3, et le contrôle `B5 9.` exige désormais l'égalité.

**Ce qui n'est pas rejoué** : les scènes des étapes 2 à 6 (coude, longueurs, épaule-poignet, colonne-cou, jambes,
orteils) montent toujours la main de Dummy 13. Leurs artefacts et leurs contrôles ne changent pas ; la nouvelle main est
mesurée dans sa scène, contre les mêmes paires. Les faire passer à B5 est une proposition au ticket (§ 9).

## 8. Planches — `content/rendus/FR3DV2-4-passe-8/`

`fr3d/blender/rendu_mains.py`, 128 échantillons, PNG maître 2 880 × 1 640 + `-web.jpg` 1 600 px, aucune coque :
`face-` et `trois-quarts-repos-main.png` (main ouverte), `-max-poing.png`, `-62-pince.png` — corps entiers, bras écartés
de 20° (le plan de flexion des doigts est celui de la vue de face) — et `face-repos-comparaison.png` (Dummy 13 et B5 à la
même échelle). Sur chaque planche de corps, un **encart ×8** de la main gauche dans la marge grise : ×8 est le plus
petit entier pour lequel le bout des doigts (Ø 0,44 cm) dépasse 12 px dans l'image -web (13,6 px ; 1,7 px sans encart).
Phrase sur chaque planche : « Main mécanique provisoire, la forme fine viendra avec FR3DV2-16 ». Contrôle automatique
(`fr3d/render/mise_en_page.py`) : 0 erreur sur les 7 planches (`mise_en_page.json`).

Première mise en page refusée par le contrôle : la planche de comparaison n'avait pas relevé son rayon de cercle
(« rayon nominal des cercles (rayon_ref) non relevé »). Première passe de rendu jugée illisible (coude à 90°, la main
pointe vers la caméra : la pince ne se voyait pas) : les planches sont passées bras écartés de 20°, et la scène mesure
les contacts dans les deux positions.

Attributions : Dummy 13 © 2024 Gabriel Rosiak, CC BY 4.0 ; Human Base Meshes, Blender Foundation, CC0.

## 9. Ouvert (dettes assumées, « à mesurer »)

- **Épaisseur de paume : source manquante** (aucune table féminine citée) — le plafond de 3,0 cm est une hypothèse.
- Coefficients de Buchholz 1992 : non relus dans le texte primaire. Coefficient 0,108 H : non relu. Cibles AMA : lues
  sur reproductions des figures, pas dans le livre. Rijpkema & Girard : 2/3 vu dans l'index, article non ouvert.
- Largeur de la main de Dummy 13 aux têtes métacarpiennes : à mesurer (hors du rouge).
- Pince pulpe contre pulpe : impossible sous ce couplage — FR3DV2-16.
- Butée dédiée de l'opposition du pouce : non construite (0 à 120° libres, sans interpénétration).
- Doigts parallèles (pas de convergence vers le scaphoïde au poing), pas d'abduction des doigts.
- W identifié au pli du poignet : hypothèse.
- Scènes des étapes 2 à 6 encore montées avec la main de Dummy 13 (§ 7).
- B5 reste `provisoire` jusqu'à validation sur images. Dettes closes non rouvertes : adduction C1 9,0°, vis du genou
  C2, résolution bassin–sol (FR3DV2-5), bande 70–79 % de la tête des métatarsiens.
