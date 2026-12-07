# Exploration Dummy 13 / Lady 13 — ce qu'on reprend, ce qui ne passe pas (FR3DV2-15)

**Doctrine (Tony, 7 décembre 2026).** Friday3D est un personnage virtuel : rien n'est imprimé, 13 cm ou
1,60 m n'est qu'une mise à l'échelle. On reprend **l'ossature nue** de Dummy 13 telle quelle
(emplacements et types d'articulations, amplitudes, membrures) à l'échelle 1,60 m, **sans aucune de
ses coques** ; nos propres plaques viendront dessus. Le seul vrai travail d'adaptation, ce sont les
**proportions**.

Ce document est la grille d'analyse. Il ne crée aucun module d'articulation (c'est FR3DV2-4).

---

## 1. En bref

- **Les centres d'articulation de la figurine sont déjà presque humains.** Rapportés à la hauteur,
  poignet, coude, cheville, menton, épaule et écart des hanches tombent à 0,015 H au plus de la
  silhouette (table §3). Le seul centre à plus de 2,3 cm était le genou (+2,9 cm) : **décision de
  Tony (passe 2), le genou de l'ossature est abaissé de 2,9 cm** (`DECALAGE_GENOU_CM_160`, fémur
  +2,9, tibia −2,9) ; écart résiduel mesuré sur l'axe : **+0,004 cm** (§4.5). Le centre de hanche est
  **mesuré** depuis FR3DV2-4 « longueurs » (pli de l'aine en vue de profil, 81,14 cm = 0,507 H) et le
  fémur corrigé en conséquence (docs/FR3DV2-4-longueurs.md).
- **Passe 2 : la planche montre l'ossature DANS la silhouette** (calque à 40 %, A-pose identique des
  deux côtés, chaque articulation repérée, trois plus gros écarts cerclés), les attaches à boucle
  retirées par un critère géométrique (§4.7), et **le jeu main–hanche** : bras le long du corps,
  la main de l'ossature **touche** son bassin ; 2 cm de jeu demandaient d'élargir les épaules de
  14,2 cm, plus large que la silhouette — **écarté par Tony** (§4.6).
- **Passe 3 : trois leviers anatomiques** (§4.9) : épaule +2,3 cm, avant-bras +1,5 cm, hanche +4,0 cm
  (la colonne lombaire absorbe, hauteur 160,00 cm), puis 15° d'angle de port au coude, puis la barre
  de bassin (rien à amincir). **2 cm de jeu main–hanche ne sont atteints (2,52 cm) qu'avec l'angle de
  port, que la charnière du coude actuelle ne permet pas.**
- **Ce qui ne passe pas, ce sont les sections.** Toutes les rotules de la figurine ont la même bille
  Ø6,0 mm et le même clip de 9,6 mm, dimensionnés pour l'impression à 13 cm. Portés à 1,60 m (× 11,82),
  le clip du coude fait 11,3 cm de profondeur pour un coude de 6,4 cm, la bille du poignet 7,1 cm pour
  un poignet de 5,4 cm, la cuvette de cheville 10,6 cm pour une cheville de 7,2 cm (table §4.3). À
  l'échelle uniforme, l'ossature **sort de la silhouette** au poignet, au coude et à la cheville.
  Conséquence pour FR3DV2-4 : on garde les centres, les types et l'ordre des liaisons, et on
  **redimensionne les sections par articulation** (ce que le virtuel permet : aucune contrainte
  d'impression ne fixe plus Ø6 mm partout).
- **L'enveloppe de la figurine n'est pas féminine** : bassin 0,177 H contre 0,222 H, taille
  (périmètre) 0,295 H contre 0,395 H. Ce sont des cotes de coques : elles disparaissent avec les
  coques, et ce sont nos plaques qui porteront la silhouette.

## 2. Ce qu'on a trouvé dans les fichiers

Fichiers reçus le 7 décembre 2026, décompressés dans `C:\Sessions\_refs\fr3dv2-dummy13\` (hors dépôt,
empreintes dans son `SHA256SUMS`) :

| paquet | dossier | utile ici |
|---|---|---|
| Dummy 13 v1.0 | `dummy-13-version-10/Individual parts - frame/` | 14 pièces d'ossature + 6 mains, en STL, **en mm, à plat, axe long = Y**, origine sur un centre d'articulation |
| Torse féminin officiel | `dummy-13-feminine-torso/` | `frame-chest-female.stl` (ossature) ; `frame-abdomen.stl` identique à celui de Dummy 13 |
| Lady 13 v1.0 | `lady-13-v10/` | voir ci-dessous |

**`female-frame.blend` n'est pas une ossature montée** : c'est la grappe d'impression (un seul objet
`Frame`, 82 970 sommets, pièces à plat sur un cadre de 125 × 97 mm) plus un torse `F_Chest` et deux
étiquettes gravées. Comparée sommet à sommet à `runner-frame.stl` de Dummy 13 (KD-tree, tolérance
0,02 mm), **99,77 % des sommets de la grappe Lady 13 sont ceux de Dummy 13** : Lady 13 = ossature de
Dummy 13 + un autre torse. Ce torse `F_Chest` (16,0 × 24,45 mm) diffère des deux torses officiels
(billes de clavicule à ±4,98 mm au lieu de ±6,0 ou ±5,0 ; cuvette du cou à 20,0 mm).

**Licence de Lady 13 : CC BY-SA 4.0, auteur « Jac »** (pas soozafone, pas CC BY). La planche monte
donc l'ossature de Dummy 13 avec le **torse féminin officiel** de soozafone (CC BY 4.0) ; Lady 13 ne
change que trois chiffres de la table (H = 13,49 cm au lieu de 13,54 ; entraxe d'épaules 2,396 cm au
lieu de 2,40), donnés par `fr3d.exploration.dummy13.mesures_figurine("lady13")`.

Aucune pièce de la figurine n'est versionnée : le dépôt ne garde que les **repères relevés** (centres,
axes, sections), dans `fr3d/exploration/dummy13.py`.

## 3. Proportions — figurine à gauche, silhouette à droite

La silhouette est la base mesh **féminine réaliste** du bundle officiel Blender *Human Base Meshes*
v1.4.1 (CC0, `GEO-body_female_realistic`, multirésolution figée au niveau 2, 169 362 sommets). Hauteur
d'origine mesurée sur les sommets : **163,94 cm** ; posée Z en haut, regard −Y, origine au sol à
mi-distance des talons, puis mise à l'échelle **en déplaçant les sommets** : hauteur re-mesurée sur
les sommets **160,00 cm** (artefact `fr3d/exploration/mesures_silhouette.json`, champ
`silhouette.hauteur_mesuree_cm`).

La figurine est mesurée debout, membres tendus : H = **13,54 cm** de la semelle au sommet du crâne
(chaîne §4.1). Tout est en **fraction de H** : un rapport se transporte, une cote absolue non. Écart =
silhouette − figurine ; **positif = la silhouette est plus haute / plus longue / plus large**. Les
deux dernières colonnes sont les mêmes rapports lus à 160 cm.

<!-- table générée : python -m fr3d.exploration.table (artefact fr3d/exploration/mesures_silhouette.json) -->
| repère | figurine (× H) | silhouette (× H) | écart sil. - fig. (× H) | réf. D-C (× H) | silhouette à 160 cm | figurine portée à 160 cm |
|---|---:|---:|---:|---:|---:|---:|
| hauteur de la tête | 0.129 | 0.144 | **+0.015** | 0.130 | 23.1 cm | 20.7 cm |
| menton, depuis le sol | 0.871 | 0.856 | **-0.015** | 0.870 | 136.9 cm | 139.3 cm |
| centre d'épaule | 0.799 | 0.799 | **+0.000** | 0.818 | 127.8 cm | 127.8 cm |
| centre de coude | 0.635 | 0.631 | **-0.004** | 0.630 | 101.0 cm | 101.6 cm |
| centre de poignet | 0.492 | 0.489 | **-0.004** | 0.485 | 78.2 cm | 78.8 cm |
| centre de hanche | 0.507 | 0.507 | **-0.000** | 0.530 | 81.1 cm | 81.1 cm |
| centre de genou | 0.263 | 0.263 | **-0.000** | 0.285 | 42.0 cm | 42.0 cm |
| centre de cheville | 0.052 | 0.052 | **-0.000** | 0.039 | 8.2 cm | 8.3 cm |
| longueur fémur | 0.245 | 0.245 | **+0.000** | 0.245 | 39.1 cm | 39.1 cm |
| longueur tibia | 0.211 | 0.211 | **+0.000** | 0.246 | 33.8 cm | 33.7 cm |
| longueur bras | 0.164 | 0.168 | **+0.004** | 0.188 | 26.8 cm | 26.2 cm |
| longueur avant-bras | 0.142 | 0.143 | **+0.000** | 0.145 | 22.8 cm | 22.8 cm |
| écart des centres de hanche | 0.118 | 0.116 | **-0.002** | — | 18.5 cm | 18.9 cm |
| écart des centres d'épaule | 0.173 | 0.170 | **-0.003** | — | 27.2 cm | 27.7 cm |
| largeur d'épaules (enveloppe) | 0.232 | 0.261 | **+0.028** | 0.259 | 41.7 cm | 37.2 cm |
| largeur de bassin (enveloppe) | 0.177 | 0.222 | **+0.044** | 0.191 | 35.5 cm | 28.4 cm |
| tour de taille | 0.295 | 0.395 | **+0.100** | — | 63.1 cm | 47.2 cm |
| épaisseur de cuisse (enveloppe) | 0.089 | 0.102 | **+0.013** | — | 16.3 cm | 14.2 cm |
| épaisseur de bras (enveloppe) | 0.059 | 0.045 | **-0.014** | — | 7.2 cm | 9.5 cm |
| section de membrure, cuisse | 0.037 | — | — | — | — | 5.9 cm |
| section de membrure, bras | 0.037 | — | — | — | — | 5.9 cm |
| **rapport en têtes** (H / tête) | 7.74 | 6.93 | | 7.69 | | |

« réf. D-C » : rapports de Drillis & Contini repris par Winter (déjà dans `fr3d/measures/proportions.py`) —
moyenne humaine, pas une mesure de la silhouette ; leur « épaule » est l'**acromion** (peau), pas le
centre articulaire. Quand la silhouette ne donne pas un repère, l'écart est pris contre cette
référence et marqué (réf.).

**Ce que la table montre déjà.**

La colonne « figurine » est **l'ossature réglée** (`fr3d.exploration.dummy13.REGLAGES`, passe 3 :
genou abaissé de 2,9 cm, épaule remontée de 2,3 cm, avant-bras allongé de 1,5 cm, hanche remontée de
4,0 cm, épaules non élargies — §4.5 et §4.9 ; puis FR3DV2-4 « longueurs » : fémur corrigé de
−3,454 cm, hanche à 81,14 cm sur la silhouette ; l'état de la passe 3 seul est `PASSE_3`). Figurine d'origine (`ORIGINE`, passe 1) : genou 0,281 H,
épaule 0,784 H, coude 0,620 H, poignet 0,487 H, hanche 0,504 H, fémur 0,223 H, tibia 0,229 H,
avant-bras 0,133 H. État de la passe 2 (`PASSE_2`, genou seul) : voir l'historique Git de ce fichier.

1. **Hauteurs des centres : alignées.** Après le levier 1, épaule (0,000), poignet (−0,004), coude
   (−0,004), cheville (0,000), écart des hanches (+0,004 contre l'entraxe des cuisses ; −0,002 contre
   les centres de hanche mesurés depuis FR3DV2-4 « longueurs ») : aucun centre mesuré à plus de 0,6 cm ;
   hanche (0,000) depuis la correction du fémur.
2. **Genou : réglé.** La figurine l'avait haut de 0,018 H (2,9 cm) ; Tony a tranché (passe 2) : c'est
   le centre de rotation qui doit tomber sur l'axe du genou de la silhouette, sinon la jambe plie au
   mauvais endroit. Après abaissement, genou et tibia coïncident (écart résiduel 0,04 mm, §4.5).
3. **La tête** : la base mesh a une grosse tête (6,93 têtes, menton à 0,856 H) ; la figurine (7,74) est
   plus proche de la référence (7,69). Ce n'est pas un écart à corriger sur l'ossature : c'est la
   silhouette qui s'écarte de la moyenne.
4. **Centre de hanche : mesuré (FR3DV2-4 « longueurs », docs/FR3DV2-4-longueurs.md).** La vue de face
   ne le montre pas sur cette base mesh (la largeur maximale du bassin tombe au niveau de l'entrejambe,
   74,1 cm, et non au trochanter) ; la vue de profil, si : le **pli de l'aine** (point le plus en
   arrière du contour avant, entre la cuisse et le bas-ventre) est à **81,14 cm = 0,507 H** ;
   l'abscisse est lue sur l'axe mécanique cheville → genou prolongé (9,26 cm, entraxe 18,53 cm). En
   passe 3, la hanche avait été remontée sur la référence D-C (84,59 cm) : fémur 42,6 cm, 3,4 cm de plus
   que la référence, mélange de deux sources (genou sur la silhouette, hanche sur la référence). Le
   fémur est désormais corrigé de −3,454 cm (`CORRECTION_FEMUR_CM_160`) : hanche et genou sur la
   silhouette, fémur 39,13 cm = 0,245 H, la colonne lombaire absorbe, hauteur 160,00 cm. La table
   ci-dessus est celle de l'ossature corrigée.
5. **Enveloppe** (bassin +0,044, taille +0,100, épaules +0,024) : la figurine est un mannequin
   tubulaire. Ce sont ses coques qui donnent ces cotes ; elles ne sont pas reprises.

**Les trois plus gros écarts, cerclés sur les planches de superposition (passe 2, avant le levier
1 ; ce sont eux que le levier 1 corrige).** En valeur absolue, les
trois plus gros écarts de la table sont **tous des lignes d'enveloppe** : tour de taille +0,100 H
(16,0 cm), largeur de bassin +0,044 H (7,1 cm), largeur d'épaules +0,024 H (3,9 cm). Leur valeur
« figurine » est lue sur des **coques**, qui ne sont ni dans la scène ni sur l'image : elles
disparaîtront avec les coques et ne décident rien sur l'ossature. Les cercles portent donc les trois
plus gros écarts **de l'ossature** (`dummy13.ecarts_retenus`, artefact `ecarts_retenus`) :

| rang | écart (silhouette − ossature) | × H | à 1,60 m |
|---|---|---:|---:|
| 1 | centre d'épaule (l'ossature est plus basse) | +0,0144 | 2,3 cm |
| 2 | centre de coude (plus bas) | +0,0108 | 1,7 cm |
| 3 | longueur d'avant-bras (plus court) | +0,0096 | 1,5 cm |

Après le levier 1 (passe 3), les trois plus gros écarts de l'ossature sont : centre de poignet
−0,0038 H (0,6 cm trop haut), longueur de bras +0,0036 H (0,6 cm), centre de coude −0,0036 H (0,6 cm
trop haut) — l'épaule recalée sur la silhouette, le bras de la figurine (inchangé) est 0,6 cm plus
court que celui de la silhouette, ce qui remonte coude et poignet d'autant.

La lecture « hanches un peu haut » de Pepper ci-dessous date de la passe 2 ; le levier 1 a remonté la
hanche de 4,0 cm sur la référence anthropométrique.

**Ce que Pepper lisait à l'œil, confronté à la table.**
- *Bassin nettement plus étroit* : **confirmé pour l'enveloppe** (28,4 contre 35,5 cm, +0,044 H),
  mais c'est une cote de coque ; les **centres** de hanche sont à 18,9 contre 19,5 cm (+0,004 H).
- *Hanches un peu haut* : **non confirmé en passe 2** (hanche de la figurine 80,6 cm, silhouette mesurée
  depuis à 81,14 cm : 0,5 cm plus basse) ; c'est le levier 1 de la passe 3 (+4,0 cm sur la référence
  D-C) qui l'avait rendue trop haute de 3,45 cm, corrigé par FR3DV2-4 « longueurs ».
  L'impression vient sans doute de l'entrejambe de la silhouette (74,1 cm), 6,5 cm sous les billes de
  hanche (80,6 cm) : ce n'est pas un centre articulaire.
- *Épaules à peu près justes* : **à nuancer** — l'entraxe est juste (28,4 contre 27,2 cm, −0,007 H),
  mais le centre d'épaule est le plus gros écart de l'ossature : 2,3 cm trop bas.
- *Genoux et chevilles cohérents* : **confirmé** après le réglage du genou (0,04 mm) ; cheville 0,000 H.

## 4. Charpente nue

### 4.1 La chaîne, de la semelle au crâne

Centres mesurés sur les STL (§5), en mm de figurine ; à 1,60 m, multiplier par 11,817
(`ossature.echelle` dans l'artefact). Les deux seules cotes qui viennent des coques — semelle et
sommet du crâne — sont **lues** sur `armor-foot-2x` et `armor-head`, jamais montées.

| maillon | de → à | mm | source |
|---|---|---:|---|
| pied (coque lue) | semelle → patte de cheville | 1,5 | `armor-foot-2x` : logement de la patte, à 5,6 mm devant le talon |
| cheville | patte → centre de la cuvette | 5,5 | `frame-ankle-2x` (patte à boucle r 1,5 / trou r 0,66) |
| tibia | bille → œil de genou | 28,0 | `frame-shin-2x` |
| genou | œil bas → œil haut | 6,0 | `frame-knee-and-elbow-4x` (deux C, entraxe 6,0) |
| cuisse + pivot | œil → centre de hanche | 27,2 | `frame-thigh-2x` (fenêtre du pivot) + `frame-hip-and-shoulder-4x` |
| taille | bille du bassin → bille | 11,0 | `frame-waist` |
| abdomen | → bille | 13,0 | `frame-abdomen` |
| torse | cuvette → billes de clavicule / cuvette du cou | 14,0 / 20,5 | `frame-chest-female` (Dummy 13 : 14,0 / 20,0) |
| clavicule | → bille d'épaule (latéral) | 7,0 | `frame-clavicle-2x` |
| bras + pivot | centre d'épaule → œil de coude | 19,2 | `frame-upper-arm-2x` + `frame-hip-and-shoulder-4x` |
| coude | œil haut → œil bas | 6,0 | `frame-knee-and-elbow-4x` |
| avant-bras | œil → bille de poignet | 15,0 | `frame-forearm-2x` |
| cou | bille → bille | 10,0 | `frame-neck` |
| tête (coque lue) | cuvette → sommet / menton | +12,7 / −4,8 | `armor-head` (origine = centre de la cuvette, ±1 mm) |

Centre de hanche 68,2 mm, d'épaule 106,2 mm, H = 135,4 mm. Entraxe des hanches 16,0 mm ; des épaules
24,0 mm (torse féminin), 26,0 (Dummy 13), 23,96 (Lady 13).

**Le pivot hanche/épaule (« swivel »)** : `frame-hip-and-shoulder-4x` est une cuvette prolongée d'une
tige à collerette (Ø6 mm, 2,3 mm d'épaisseur). La collerette coulisse dans la fenêtre à ressort en
haut de la cuisse ou du bras et sa face haute (y = −7,6 mm) bute sous la paroi de la fenêtre
(bras y = 11,6 mm). Le haut de la cuisse est **le même dessin que le haut du bras, décalé de
8,0 mm** (549 sommets identiques après décalage, 0 à ±0,5 mm) : d'où 19,2 et 27,2 mm.

Le montage est rejoué et contrôlé : 27 liaisons (bille ↔ cuvette, œil ↔ clip) coïncident à 1e-6 cm
en Python (`controler_assemblage`, test unitaire) et à 1e-3 cm dans Blender (`liaisons_en_erreur: []`).

### 4.2 Articulations : emplacement et type

| articulation | type | degrés de liberté | pièces |
|---|---|---|---|
| cou bas, cou haut | rotule (bille Ø6 dans cuvette r 2,90) | 3 + 3 | `frame-chest(-female)` ↔ `frame-neck` ↔ `frame-head` |
| épaule | rotule + pivot axial du bras | 3 + 1 | bille de clavicule ↔ `frame-hip-and-shoulder-4x` ↔ fenêtre de `frame-upper-arm-2x` |
| clavicule | rotule | 3 | bille du torse ↔ `frame-clavicle-2x` |
| coude | **double charnière** (clip en C sur deux yeux r 2,50, serrage 0,1 mm) | 1 + 1 | `frame-upper-arm-2x` ↔ `frame-knee-and-elbow-4x` ↔ `frame-forearm-2x` |
| poignet | rotule | 3 | bille d'avant-bras ↔ cuvette de main |
| taille, abdomen (rachis) | deux rotules en série | 3 + 3 | bassin ↔ `frame-waist` ↔ `frame-abdomen` ↔ torse |
| hanche | rotule + pivot axial de la cuisse | 3 + 1 | bille latérale de `frame-hips` ↔ `frame-hip-and-shoulder-4x` ↔ `frame-thigh-2x` |
| genou | **double charnière** | 1 + 1 | `frame-thigh-2x` ↔ clip ↔ `frame-shin-2x` |
| cheville | rotule + charnière de la patte dans le pied | 3 + 1 | bille de tibia ↔ `frame-ankle-2x` ↔ (coque de pied) |
| orteils | charnière **portée par les coques** (`armor-foot` ↔ `armor-toe`) | 1 | hors ossature : à recréer dans nos plaques ou dans l'ossature |

Rotules à bille unique Ø6,0 mm partout ; cuvettes r 2,90 mm (r 2,85 au bas du torse et de la taille).

**Amplitudes : non mesurées dans cette passe.** Les butées de la figurine sont des contacts
pièce-contre-pièce (ouverture des cuvettes, fond des clips, coques) : les chiffrer demande de balayer
chaque liaison en détectant les collisions, ce qui est le métier de `fr3d/checks/amplitudes.py` et de
FR3DV2-4. Aucune amplitude n'est donc publiée ici ; aucune n'est inventée. Les coques limitant une
partie des amplitudes de la figurine (genou, coude), celles de l'ossature nue seront **plus grandes**
que celles de Dummy 13 habillé.

### 4.3 Sections de membrure, et ce qu'elles deviennent à 1,60 m

Sections à mi-longueur (largeur × épaisseur, mm de figurine) : cuisse 5,0 × 3,1 ; tibia 5,0 × 5,0 ;
bras 5,0 × 3,1 ; avant-bras 5,0 × 3,1 ; taille 7,3 × 5,0 ; abdomen 6,6 × 5,0 ; col du cou Ø4,9 ;
clavicule 7,4 × 5,0. À 1,60 m : × 11,82 (5,0 mm → 5,9 cm).

Les pièces sont larges dans le **plan de flexion** (sagittal) : on les compare à la **profondeur**
(avant-arrière) de la silhouette au même endroit ; la bille du poignet, sphérique, au diamètre
équivalent du poignet (périmètre / π). Jeu par côté = (section − pièce) / 2 ; **négatif = la pièce
nue sort de la peau**.

<!-- table générée : python -m fr3d.exploration.table -->
| où | pièce de la figurine (provenance) | à 160 cm | section de la silhouette | jeu par côté | pièce / membre |
|---|---|---:|---:|---:|---:|
| poignet : bille d'avant-bras dans la cuvette de main | bille Ø6,0 mm (frame-forearm-2x) | 7.1 cm | 5.4 cm | **-0.8 cm** | 1.30 |
| coude : clip en C double | frame-knee-and-elbow-4x, 9,6 mm hors-tout | 11.3 cm | 6.4 cm | **-2.5 cm** | 1.77 |
| bras : membrure | frame-upper-arm-2x, 5,0 mm | 5.9 cm | 7.2 cm | **+0.6 cm** | 0.83 |
| genou : clip en C double | frame-knee-and-elbow-4x, 9,6 mm hors-tout | 11.3 cm | 10.8 cm | **-0.3 cm** | 1.05 |
| cheville : cuvette de cheville | frame-ankle-2x, 9,0 mm hors-tout | 10.6 cm | 7.2 cm | **-1.7 cm** | 1.48 |
| cuisse : membrure | frame-thigh-2x, 5,0 mm | 5.9 cm | 16.2 cm | **+5.2 cm** | 0.36 |

**Lecture.** La cuisse a 5 cm de jeu par côté : de la place pour une plaque et un recouvrement. Le
bras n'en a que 0,6 cm. Coude, cheville et poignet sont **en dehors** : ce sont les trois articulations
où la section devra être redessinée (bille plus petite au poignet, clip plus mince ou plus court au
coude, cuvette de cheville plus étroite), le centre restant où il est.

**Chaque rotule et chaque clip doit être proportionné au membre à cet endroit, pas Ø7 cm partout**
(dernière colonne : encombrement de la pièce / section du membre). Manifestement disproportionnés :
le **clip de coude, 1,77 fois** la profondeur du coude (11,3 cm pour 6,4 cm) ; la **cuvette de
cheville, 1,48 fois** (10,6 pour 7,2 cm) ; la **bille de poignet, 1,30 fois** le diamètre du poignet
(7,1 pour 5,4 cm). Le même clip au genou ne fait que 1,05 fois le genou : un clip unique ne peut
pas servir aux deux. Rien n'est redessiné dans cette passe.

### 4.4 Où les plaques se fixent sur la figurine (points de montage)

Lu sur le guide d'assemblage v1.0 et la géométrie des coques ; **la forme des coques ne nous
intéresse pas**, seulement la manière dont elles tiennent sur l'ossature.

| point de montage | sur quelle pièce | principe |
|---|---|---|
| tête | `frame-head` : patte à boucle au-dessus de la cuvette (y = 7,0–7,8 mm, bossages r 1,9) | **clipsage** dans une fente de 6,5 mm de la coque de tête |
| cou | `frame-neck` | clipsage de la coque de cou (notes v1.0 : « neck frame to neck armor ») |
| torse | `frame-chest(-female)` | **pris en sandwich** entre coque intérieure et coque extérieure de poitrine |
| bassin | `frame-hips`, `frame-waist` | la taille s'emboîte dans la coque de taille ; l'entrejambe se clipse dans la coque de taille |
| bras, avant-bras, cuisse, tibia | les membrures | **fourreau** : la membrure entre dans la coque par le bout (étapes 8, 9, 18, 19 du guide) |
| genou | `frame-knee-and-elbow-4x` | clipsage de la rotule (coque de genou) sur le clip |
| cheville | `frame-ankle-2x` : patte à boucle sous la cuvette | **clipsage** dans le pied, à 1,5 mm au-dessus de la semelle |

**Jeu prévu entre membrure et plaque sur la figurine** : la coque de cuisse fait 12,0 × 9,0 mm
hors-tout autour d'une membrure de 5,0 × 3,1 mm, celle du bras 8,0 × 7,0 mm autour de 5,0 × 3,1 mm.
Le jeu intérieur exact (épaisseur de paroi) n'est pas relevé dans cette passe.

### 4.5 Réglage du genou (passe 2, décision de Tony)

Constante **`DECALAGE_GENOU_CM_160 = 2.9`** (`fr3d/exploration/dummy13.py`), en cm à 1,60 m : le
genou descend de 2,9 cm, le **fémur s'allonge de 2,9 cm, le tibia raccourcit d'autant** ; hanche,
cheville, hauteur totale et échelle (× 11,817) ne bougent pas. Les pièces sont étirées dans une plage
de leur fût **qui ne porte aucun sommet** (`PLAGES_VIDES`, vérifié dans Blender avant d'étirer) :
seules les longues faces du fût s'allongent, aucun œil ni aucune bille n'est déformé.

Contrôle mesuré dans la scène (artefact `genou`) : axe du genou de l'ossature = milieu des deux axes du
clip en C (il n'y a pas de bille au genou : c'est une double charnière), relu sur l'objet posé ; axe
du genou de la silhouette = cassure de l'axe de jambe, **42,000 cm**. Ossature : **42,004 cm des deux
côtés**, **écart résiduel +0,004 cm** (0,04 mm), tolérance `TOLERANCE_GENOU_CM` = 0,2 cm. La mesure de
la silhouette reste la moins sûre du tableau (±0,5 cm entre plages de recherche, §5) : le réglage
suit la silhouette retenue, il se rejoue sur une autre.

### 4.6 Jeu main–hanche, bras le long du corps, et largeur d'épaules

**Le critère** (Tony) : bras le long du corps, il faut **au moins 2 cm entre la main et la hanche /
le bassin, os contre os** — on peut toucher ses hanches avec la main, mais les os ne se touchent pas :
l'espace entre les os, c'est celui des plaques. Mesure dans la scène : distance minimale entre les
maillages de la main (`hand-open`) et de `frame-hips` + pivot de hanche + cuisse, dans les deux sens
(sommets de l'un vers la surface de l'autre, arbre BVH) ; si les maillages se coupent, c'est un
**contact** (aucune profondeur n'est estimée) et l'on mesure à la place l'élargissement qui les
sépare.

Constante : **`ELARGISSEMENT_EPAULES_CM_160`** (δ, total, cm à 1,60 m ; δ/2 par côté, en allongeant
les clavicules dans une plage vide de sommets), cible `JEU_MAIN_HANCHE_MIN_CM = 2.0`. La scène
cherche δ au cm puis au millimètre (artefact `epaules.essais`).

| | gauche | droite |
|---|---:|---:|
| jeu main–hanche, os contre os, δ = 0 (état retenu) | **contact** (`frame-hips`) | **contact** (`frame-hips`) |
| jeu avant-bras–hanche, δ = 0 | contact | contact |
| plus de contact à partir de | δ = 10,2 cm | δ = 10,2 cm |
| **jeu main–hanche avec δ = 14,2 cm** (plus petit δ qui donne 2 cm) | **2,01 cm** (cuisse) | **2,01 cm** (cuisse) |
| *information, pas le critère* : main → peau de la silhouette, δ = 0 | −6,5 cm (dans la peau) | −6,5 cm |
| *idem*, δ = 14,2 cm | −0,3 cm | −0,2 cm |

**δ minimal = 14,2 cm, soit 0,089 H** (7,1 cm par côté). Avec lui : clavicule 8,27 → **15,37 cm**,
entraxe des épaules de l'ossature 28,4 → **42,6 cm**, largeur hors-tout de l'ossature bras au corps
35,5 → 49,7 cm ; l'axe du bras reste vertical (écart mesuré 0,000°). En A-pose, le poignet de
l'ossature s'éloigne de celui de la silhouette : **5,4 cm sans élargissement, 8,7 cm avec** (le jeu
main–hanche gagne 2 cm et plus, le poignet se décolle de 3,3 cm de plus).

**Garde-fou : δ n'est PAS appliqué** (`ELARGISSEMENT_EPAULES_CM_160 = 0.0`). Avec 14,2 cm, l'entraxe
des **centres** d'épaule de l'ossature (42,6 cm) dépasse la **largeur d'épaules hors-tout de la
silhouette** (41,7 cm, de deltoïde à deltoïde) et vaut 1,56 fois son entraxe de centres (27,2 cm) :
l'ossature serait manifestement plus large que les épaules. C'est un arbitrage pour Tony, sur la
planche `face-repos-elargissement` (proposition) à côté de `face-repos-brasaucorps` (état retenu).
Pourquoi le contact : le poignet de l'ossature tombe à 78 cm, à hauteur de `frame-hips` (77–84 cm,
billes de hanche jusqu'à ±13 cm du plan médian), et la main ouverte fait 9,8 cm d'épaisseur ; d'autres
leviers que la largeur d'épaule existent (barre de hanche plus courte, main plus mince, angle de
port du coude), ils ne sont pas mesurés ici.

### 4.7 Attaches à boucle retirées

Trois pièces portent une petite boucle en trou de serrure au bout d'une tige : sommet de
`frame-head`, bas de `frame-ankle-2x`, dos du clip `frame-knee-and-elbow-4x` (les « boucles sur les
flancs » du profil). Ce sont les pattes de clipsage des **coques** (§4.4) et des accroches
d'impression ; sans coques elles n'ont plus de rôle. Elles sont retirées **par un critère
géométrique** écrit dans `fr3d/exploration/attaches.py`, appliqué à toutes les pièces : un petit trou
traversant (0,3 à 4 mm²) en projection, séparé du bout de la pièce par une paroi de 1,5 mm au plus,
porté par une bande de matière qui rejoint un corps plus large ; coupe plane au ras du corps (jamais
dans le corps), fermeture de la coupe par une face, maillage refermé contrôlé, puis **re-détection :
zéro**. Un petit trou au bout d'une pièce qui ne se classe ni en attache ni en pièce **fait échouer
la scène** (`AttacheInclassable`). Aucune suppression par nom.

| pièce | attaches avant | après | sommets avant → après | dépassement retiré | instances dans la scène |
|---|---:|---:|---:|---:|---:|
| `frame-head` | 1 | 0 | 4 343 → 3 848 | 4,5 mm | 1 |
| `frame-ankle-2x` | 1 | 0 | 4 524 → 3 947 | 3,0 mm | 2 |
| `frame-knee-and-elbow-4x` | 1 | 0 | 1 803 → 1 458 | 3,5 mm | 4 (genoux, coudes) |
| les 14 autres pièces montées | 0 | 0 | inchangés | — | — |

Soit **7 boucles retirées dans la scène**. Preuve sur image : `profil-repos-ossature` (plus aucune
boucle au crâne, aux chevilles ni au dos des clips).

### 4.8 Pose : A-pose identique, mesurée sur la silhouette

La silhouette est en A-pose. Angle de chaque segment avec la verticale, dans le plan frontal, mesuré
sur ses sommets (`silhouette.angle_frontal`, centres d'épaule, de coude et de poignet) :

| | bras (épaule → coude) | avant-bras (coude → poignet) |
|---|---:|---:|
| silhouette, bras gauche | 21,614° | 27,278° |
| silhouette, bras droit | 21,719° | 27,215° |
| **angle mesuré (moyenne des deux bras)** | **21,667°** | **27,247°** |
| **appliqué à l'ossature, des deux côtés** (axe des pièces posées) | **21,667°** | **27,247°** |

Contrôles (artefact `pose`) : distance épaule → poignet **47,451 cm des deux côtés** ; axe épaule →
poignet de l'ossature à **0,42° (gauche) et 0,46° (droite)** de celui de la silhouette (tolérance 1°).
L'avant-bras plus ouvert que le bras (angle de port, +5,6°) est obtenu en tournant l'avant-bras dans
le plan frontal autour de l'œil bas du coude : la double charnière du coude plie dans le plan
sagittal ; sur la figurine ce geste passe par le pivot axial du bras. À vérifier avec les amplitudes
(FR3DV2-4).

### 4.9 Passe 3 — trois leviers anatomiques, cumulés, et le jeu main–hanche

Tony a tranché : **on n'élargit pas les épaules** (δ = `ELARGISSEMENT_EPAULES_CM_160` = 0). Trois
leviers anatomiques, appliqués dans l'ordre et mesurés après chacun ; la main n'est **pas** modifiée.
Artefact `leviers` (mesures_silhouette.json) ; planche `content/rendus/FR3DV2-15-passe-3/
planche-ensemble-leviers.png`.

**Paramètres nommés** (`fr3d/exploration/dummy13.py`, cm à 1,60 m ; fraction de H = valeur / 160) :

| paramètre | défaut | × H | mesuré (passe 2) | ce qu'il fait |
|---|---:|---:|---|---|
| `REMONTEE_EPAULE_CM_160` | 2,3 cm | 0,0144 | épaule 2,3 cm sous la silhouette | clavicule relevée de 16,14° autour de sa rotule de torse ; le coude suit |
| `ALLONGEMENT_AVANT_BRAS_CM_160` | 1,5 cm | 0,0094 | avant-bras 1,5 cm trop court | fût de l'avant-bras allongé (plage vide y −10,5..−5,0 mm) |
| `REMONTEE_HANCHE_CM_160` | 4,0 cm | 0,025 | hanche 4,2 cm sous la réf. D-C | fémur +4,0 cm ; colonne lombaire −4,0 cm |
| `PART_TAILLE` | 0,53 | — | plages vides 2,76 / 2,44 mm | part de l'absorption portée par la taille |
| `VALGUS_COUDE_DEG` | 15° | — | (valeur anatomique demandée) | angle de port, pose bras le long du corps seulement |
| `AMINCISSEMENT_BARRE_CM_160` | 0,0 cm | 0 | barre 26,0 < 35,5 cm | rien à amincir |

**Levier 1 — corrections anatomiques mesurées.**
- **Hauteur totale : 160,00 cm avant et après.** La hanche remonte de 4,0 cm, le torse ne bouge pas :
  c'est la **colonne lombaire** qui absorbe — taille −2,12 cm, abdomen −1,88 cm (hanche → torse
  28,36 → 24,36 cm), dans leurs plages vides de sommets. Cou, tête, sommet : inchangés.
- **Épaule** : la remonter de 2,3 cm sans toucher au torse, c'est relever la clavicule de **16,14°**
  autour de sa rotule de torse (la figurine a une rotule à cet endroit). Mesuré : centre d'épaule à
  **127,795 cm, silhouette 127,798 cm : écart −0,003 cm** (≤ 2 mm). Conséquence en largeur, à dire :
  le centre d'épaule rentre de **3,3 mm** par côté (14,18 → 13,85 cm), entraxe 28,36 → **27,71 cm**
  (silhouette 27,24 cm) — plus près de la silhouette, mais un repère qui bouge de plus de 2 mm.
- **Coude** : suit l'épaule (+2,3 cm) ; il tombe alors **0,57 cm au-dessus** du coude de la
  silhouette (le bras de la figurine, inchangé, est 0,6 cm plus court). **Poignet** : +0,8 cm
  (+2,3 − 1,5), **0,61 cm au-dessus** de la silhouette. Deux repères au-delà de 2 mm.
- **Hanche** : 80,59 → **84,59 cm**, référence D-C 84,80 cm (écart −0,21 cm, l'arrondi à 4,0 cm).
  **Centres de hanche immobiles en largeur** : x = 9,4535 cm avant et après.
- **Fémur / tibia** : fémur 38,59 → **42,59 cm** (passe 1 : 35,7) ; tibia **33,73 cm** inchangé. Les
  deux réglages ne se contredisent pas : le genou descend (passe 2), la hanche monte (passe 3), tous
  deux allongent le fémur. Le fémur dépasse alors la référence D-C de 3,4 cm (voir §3, lecture 4).
- **Contact nouveau** : à l'état 1, l'**avant-bras touche la cuisse** des deux côtés (la hanche
  remontée amène le haut de la cuisse à hauteur d'avant-bras) ; il disparaît avec le levier 2.
  Aucun autre contact nouveau entre pièces (contrôle par paires, arbres BVH).
- En A-pose, le poignet s'écarte de celui de la silhouette de 5,35 / 5,45 cm (passe 2) → **5,19 /
  5,34 cm** (G / D) : rien ne se dégrade.

**Levier 2 — angle de port du coude, 15°.** Appliqué en tournant avant-bras et main dans le plan
frontal autour de l'œil bas du clip de coude, **bras le long du corps seulement** (les vues en A-pose
gardent leurs angles mesurés). **C'est une POSE DE COMPARAISON** : on montre où la main tombe ; la
double charnière du coude de Dummy 13 ne plie que d'avant en arrière et **n'atteint pas 15°**. Si
l'on veut ce port au repos, c'est une **conséquence de conception** pour FR3DV2-4 : axe de charnière
incliné, ou rotule au coude.

**Levier 3 — barre de bassin.** Largeur extérieure os contre os (`frame-hips` + pivots de hanche) :
**26,00 cm**. Largeur bitrochantérienne de la silhouette (largeur maximale du corps, mains exclues,
entre 12 cm sous et 2 cm au-dessus des centres de hanche ; atteinte à 73,6 cm) : **35,46 cm**.
Écart : la barre est **9,46 cm plus étroite** — elle ne dépasse pas, **rien à amincir**, largeur
après = 26,00 cm, centres de hanche inchangés (9,4535 cm). Le levier 3 ne change pas le jeu.

**Levier 4 — la main, mesurée seulement** (main ouverte, bras le long du corps) : épaisseur
(selon X, ce qui fait face à la hanche) **9,81 cm = 0,061 H** ; largeur (avant-arrière, pouce
compris) **16,98 cm = 0,106 H** ; longueur 20,66 cm = 0,129 H. C'est l'épaisseur qui limite.

**Jeu main–hanche, os contre os, posture droite, bras le long du corps** (distance minimale réelle
entre les maillages ; *contact* = les maillages se coupent) :

| état | gauche | droite | pièce la plus proche | avant-bras ↔ bassin | *main ↔ peau (info)* |
|---|---:|---:|---|---:|---:|
| départ (passe 2) | contact | contact | `frame-hips` | contact | −6,5 cm |
| 1 (corrections anatomiques) | contact | contact | pivot de hanche | contact (cuisse) | −6,8 cm |
| 1 + 2 (valgus 15°) | **2,52 cm** | **2,52 cm** | cuisse | 1,23 cm | −1,3 cm |
| 1 + 2 + 3 (barre) | **2,52 cm** | **2,52 cm** | cuisse | 1,23 cm | −1,3 cm |

**Où l'on atteint 2 cm : à 1 + 2 seulement, et le levier 2 est une pose que la charnière actuelle
ne sait pas prendre.** Le levier 1 seul laisse le contact (la main passe du `frame-hips` au pivot de
hanche, l'avant-bras touche la cuisse) ; le levier 3 n'a rien à retirer. Avec l'ossature telle
qu'elle peut réellement se poser, **2 cm ne sont jamais atteints** ; ils le sont dès que le coude
porte 15° d'angle de port, ce qui demande de **concevoir le coude autrement**. À noter aussi :
l'**avant-bras** n'est qu'à 1,23 cm du bassin dans l'état 1 + 2 (sous les 2 cm).

## 5. Méthode et reproductibilité

**Repères de la figurine.** Ajustement RANSAC de sphères et de cylindres d'axe Z sur les sommets des
STL, puis moindres carrés (script de la passe, hors dépôt). Sorties utiles, en mm, repère de la pièce :

```
frame-hips            billes r 3.000 en (-8,0,0) (0,0,0) (8,0,0)
frame-waist           cuvette r 2.85 en (0,0,0) ; bille r 3.000 en (0,11,0)
frame-abdomen         cuvette r 2.85 en (0,0,0) ; bille r 3.000 en (0,13,0)
frame-chest           cuvette r 2.85 en (0,0,0) ; billes r 3.0 en (±6,14,0) ; cuvette r 2.90 en (0,20,0)
frame-chest-female    cuvette r 2.85 en (0,0,0) ; billes r 3.0 en (±5,14,0) ; cuvette r 2.90 en (0,20.5,0)
Lady 13 F_Chest       cuvette r 2.85 en (-7.6,20.31) ; billes en (-12.58|-2.62, 34.31) ; cuvette r 2.90 en (-7.6,40.31)
frame-clavicle-2x     cuvette r 2.90 en (0,0,0) ; bille r 3.000 en (0,7,0)
frame-hip-and-shoulder cuvette r 2.90 en (0,0,2.5) ; collerette y -9.9 .. -7.6
frame-thigh-2x        œil r 2.50 en (0,0,2.5) ; haut = haut du bras + 8.0
frame-upper-arm-2x    œil r 2.50 en (0,0,2.5) ; paroi de fenêtre y 11.6, haut 14.0
frame-knee-and-elbow  deux C r 2.40 en (0,0) et (6,0), épaisseur 2.8
frame-shin-2x         œil r 2.50 en (0,0,2.5) ; bille r 3.000 en (0,-28,2.5)
frame-forearm-2x      œil r 2.50 en (0,0,2.5) ; bille r 3.000 en (0,-15,2.5)
frame-ankle-2x        cuvette r 2.90 en (0,0,2.5) ; patte r 1.5 / trou r 0.66 en (0,-5.5)
frame-neck            billes r 3.000 en (0,0,0) et (0,10,0)
frame-head            cuvette r 2.90 en (0,0,2.5) ; patte en y 7.0 .. 7.8
hand-open-left/right  cuvette r 2.90 en (0,0,0)
```

**Repères de la silhouette.** Une peau ne montre pas les centres articulaires : ce sont des repères
cutanés mesurés par tranches horizontales (`fr3d/exploration/silhouette.py`, `METHODES`, ±1 à 2 cm).
Les plus sûrs : hauteur, menton, poignet (étranglement de l'avant-bras ; main de 17,2 cm le long de
l'axe, plausible), coude (milieu entre renflement de l'avant-bras et creux au-dessus du coude),
cheville (renflement des malléoles), largeurs et tour de taille (63,1 cm à 101,8 cm de haut). Le moins
sûr : le genou (cassure de l'axe frontal de la jambe, stable entre 42,0 et 42,5 cm sur trois plages).
Centre de hanche : pli de l'aine en vue de profil (hauteur, ± 0,3 cm selon l'épaisseur des tranches)
et axe mécanique cheville → genou prolongé en vue de face (abscisse) — docs/FR3DV2-4-longueurs.md §1.

**Tout rejouer** (Blender 4.5.9, Cycles CPU) :

```
# 1. scène + mesures (déshabillage inclus) -> out/exploration-dummy13/
blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/exploration_dummy13.py -- \
    --refs <dossier des références Dummy 13> \
    --bundle <human-base-meshes-bundle-v1.4.1>/human_base_meshes_bundle.blend \
    --sortie out/exploration-dummy13/exploration-dummy13.blend --mesures out/exploration-dummy13/mesures.json
# 2. tables du document, et versionnement de l'artefact
python -m fr3d.exploration.table out/exploration-dummy13/mesures.json --versionner
# 3. planches : 16 échantillons pour le cadrage, 128 pour la planche
blender -b out/exploration-dummy13/exploration-dummy13.blend --python-exit-code 1 \
    --python fr3d/blender/rendu_exploration.py -- --dossier <dossier> --echantillons 128 --largeur 1920
```

Bundle : `https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip`
(zip SHA-256 `811f43accbb31a88266d932f8f5563b2d13586fca0ba2693aad1f5fe582b3515`, `.blend` SHA-256
`3c121505651140ceb4d69fd1d8923f7788ffadd81672f5be14845a5f2c75c137`, consigné dans l'artefact).

**Le déshabillage** (`fr3d/blender/deshabillage.py`) : `importer_stl()` importe **tous** les fichiers
du catalogue — ossature *et* coques — et marque chaque objet de la clé exacte de son fichier ;
`deshabiller()` supprime les coques de `bpy.data` (pas un masquage) et garde l'ossature. Le
classement se fait contre le catalogue explicite de `fr3d/exploration/dummy13.py` : un objet sans clé,
ou dont la clé n'y figure pas (le support `adapter-stand`, une étiquette de grappe, un `.001`),
**fait échouer l'appel** (`ObjetInclassable`). Dernière exécution : 19 coques importées puis
supprimées, 28 instances d'ossature montées, `coques_dans_la_scene: []` ; le script de rendu refuse
de rendre si une coque est présente.

Passe 2 : après le déshabillage, `retirer_attaches()` (même fichier) retire les boucles (§4.7) ;
dernière exécution : 19 coques supprimées, 28 instances d'ossature montées par pose, 3 pièces
nettoyées (7 boucles dans la scène), 0 attache re-détectée.

**La scène** : silhouette en (−35, −35) cm, ossature en (+35, +35) cm — la diagonale garde la
silhouette à gauche dans les trois vues de comparaison. Un **calque** de la silhouette (mélange
`Transparent BSDF` / `Principled` à 0,4, ne porte pas d'ombre, éclairage inchangé) est posé exactement
sur l'ossature pour les vues de superposition. Trois montages de l'ossature, chacun dans sa
collection : `OSS_apose` (comparaison, superposition), `OSS_bras_au_corps` (état retenu),
`OSS_bras_au_corps_propose` (δ minimal, proposition). Caméras **orthographiques** (aucune
perspective), même échelle pour toutes les vues (207,4 cm sur 1 920 px) : la superposition est
cadrée sur l'ossature, à la même échelle que la comparaison. Sol, deux soleils larges (35°), fond
gris : éclairage doux. Les annotations (points, étiquettes, cercles, cotes) sont des objets plats
émissifs posés devant la caméra, placés par `fr3d/render/etiquettes.py` qui **échoue** si un libellé
recouvrait une articulation ; aucune cote n'y est à relever, les chiffres viennent des maillages.

**Les planches de la passe 2** (`content/rendus/FR3DV2-15-passe-2/`, 1 920 × 1 600, 128
échantillons, `-web.jpg` 1 600 px) : `face|trois-quarts|profil-repos-ossature` (comparaison,
A-pose), `face|trois-quarts|profil-repos-superposition` (calque, articulations repérées, trois écarts
cerclés, pivot de cou), `face-repos-brasaucorps` (bras le long du corps, état retenu, cotes
main–hanche des deux côtés, épaules entourées), `face-repos-elargissement` (même vue avec δ = 14,2 cm,
**proposition non appliquée**).

## 6. Ce qui reste ouvert

- **Jeu main–hanche** (§4.9) : Tony a écarté l'élargissement des épaules ; 2 cm ne sont atteints
  qu'avec 15° d'angle de port au coude, que la charnière actuelle ne donne pas → **tranché (FR3DV2-4)** :
  charnière unique à axe incliné, module B3 (docs/modules/B3-coude.md) ; jeu main–hanche mesuré
  3,28 cm des deux côtés (artefact fr3d/articulations/mesures_b3_coude.json).
- **Fémur** plus long que la référence de 3,4 cm → **tranché (FR3DV2-4 « longueurs »)** : centre de
  hanche mesuré sur la silhouette (81,14 cm), fémur corrigé de −3,454 cm, colonne lombaire qui absorbe
  (docs/FR3DV2-4-longueurs.md). Reste ouvert : l'abscisse du centre de hanche (0,2 cm trop large).
- **Centre d'épaule** : le plus gros écart de l'ossature (2,3 cm trop bas), à confirmer sur une
  silhouette riggée avant FR3DV2-4.
- **Amplitudes** de chaque liaison nue : à mesurer par balayage avec collisions (FR3DV2-4).
- **Sections au poignet, au coude, à la cheville** : à redessiner, centres conservés (§4.3).
- **Orteils** : la charnière est dans les coques de la figurine ; à placer chez nous.
- La silhouette retenue a une tête forte (6,93 têtes) : si le gabarit final de Friday (1,60 m, 48 kg)
  impose d'autres rapports, la table se régénère sur une autre silhouette sans toucher au code.

## 7. Attribution

Ce dépôt est public ; ces mentions y restent.

- **Dummy 13 — version 1.0** © 2024 Gabriel Rosiak (soozafone, Lucky 13 Toys), sous licence
  **CC BY 4.0** — https://www.printables.com/model/981111 (et lucky13toys.com).
- **Dummy 13 — Feminine torso** © 2024 Gabriel Rosiak (soozafone, Lucky 13 Toys), **CC BY 4.0** —
  https://www.printables.com/model/981895. La planche FR3DV2-15 montre l'ossature de ces deux
  modèles, déshabillée, mise à l'échelle et recolorée : c'est une adaptation, sous la même
  attribution.
- **Lady 13 v1.0** par Jac, remix de Dummy 13, sous licence **CC BY-SA 4.0** —
  https://www.printables.com/model/1397754. Seules des mesures en sont tirées (aucune géométrie
  montée, aucune image) ; **si une géométrie de Lady 13 devait un jour être reprise, l'œuvre dérivée
  serait sous CC BY-SA 4.0** (partage à l'identique).
- **Human Base Meshes v1.4.1** — Blender Foundation / Blender Studio et communauté, **CC0** (domaine
  public, README du bundle) — https://download.blender.org/demo/asset-bundles/human-base-meshes/.
  Le fichier contient aussi un texte « License » hérité d'un autre asset (Rain Rig, CC BY 4.0) qui ne
  concerne pas les base meshes ; on crédite la Blender Foundation par précaution.
