# FR3DV2-4 — étape 6 : C4, les orteils

Branche `fr3dv2-4-etape6-c4`, partie de `main = 08ff427` (PR B fusionnée : C1, C2, C3). H = 160,00 cm. Tous les
chiffres sortent de scripts du dépôt, cités à chaque fois ; une valeur qui n'en sort pas s'écrit « à mesurer ».

## 1. Protocole de mesure de la tête des métatarsiens — écrit AVANT la mesure

Ce paragraphe est commité seul, avant que le script de mesure n'existe (décision 1 de la critique : une règle écrite
après le chiffre est une justification, pas un contrôle). Il ne sera pas réécrit après la mesure ; ce qui suit la
mesure s'écrit au § 2.

### 1.1 Ce qu'on mesure

Sur la silhouette de 1,60 m (Human Base Meshes, `bundle_sha256` 3c121505…, niveau de multirésolution 2, posée comme
dans toutes les scènes par `fr3d.blender.exploration_dummy13.silhouette`), **pour chaque pied** (gauche, et droit
ramené à gauche par |x|) :

1. **le renflement médial vu de dessus** — la tête du 1er métatarsien ;
2. **le renflement latéral vu de dessus** — la tête du 5e métatarsien ;
3. **le pli à la racine des orteils vu de profil** — le sillon sous la base des orteils.

Repères : talon `y_t` = le point le plus en arrière du pied, bout des orteils `y_o` = le plus en avant, longueur
`L = y_t − y_o` (comme `pied_silhouette` de la scène de l'étape 5). Une position se donne en y (cm, repère squelette)
et en fraction de L depuis le talon : `f = (y_t − y) / L`.

### 1.2 Méthode

- Sommets du pied : `| |x| − x_cheville | < 6 cm` et `z < 6 cm` (x_cheville = 9,45 cm), fenêtre
  `0,45 L ≤ f ≤ 0,95 L` (l'avant-pied ; la jambe n'y descend pas).
- Tranches en y de **b = 0,2 cm** : chaque tranche est une **coupe exacte** du maillage par le plan `y = constante`
  (intersection des arêtes avec le plan, pas un tri de sommets : la densité du maillage ne crée pas de trou). Par
  coupe : bord médial `m(y) = min |x|`, bord latéral `l(y) = max |x|`, dessous `s(y) = min z`, dessus `d(y) = max z`.
- **Renflement** = extremum local strict sur ± 1 cm (5 tranches de part et d'autre) : minimum de `m` (le bord médial
  avance vers le plan médian), maximum de `l`, maximum de `s` (le sillon soulève la semelle). Parmi les extremums
  locaux de la fenêtre, le plus marqué. Il doit avoir un **relief d'au moins δ = 0,1 cm** de chaque côté dans les
  3 cm voisins (sinon la courbe est monotone : pas de renflement).
- **Plateau** = les tranches contiguës autour de l'extremum dont la valeur reste à moins de **δ = 0,1 cm** de
  l'extremum (δ : le plus petit relief qu'on prétend lire sur une peau ; il est fixé ici, pas après).
- **Position** lue = le milieu du plateau ; **incertitude** = demi-longueur du plateau + b / 2 (± u couvre tout
  le plateau).

### 1.3 Incertitude maximale tolérée : **± 0,5 cm**

Au-delà, la position est **« non mesurable »** : on garde l'hypothèse source (§ 1.5), on n'écrit **jamais** le mot
« mesuré ». C'est le piège à éviter : une incertitude large « confirmerait » 73 % quoi qu'il arrive.

### 1.4 Règle de décision (dans cet ordre)

1. **Tête du 1er** : incertitude `u1 > 0,5 cm`, ou aucun renflement médial (relief < δ) -> **non mesurable**, fin.
2. **Cohérence 5e / 1re** : si la tête du 5e est mesurable (`u5 ≤ 0,5`), rapport `ρ = f5 / f1` comparé à l'ordre de
   l'hypothèse `ρ0 = 0,63 / 0,73 = 0,863`. Écart « net » si `|ρ − ρ0| > 0,05 + uρ` avec
   `uρ = ρ (u5 / (y_t − y5) + u1 / (y_t − y1))` (cumul des incertitudes, au pire). Écart net, ou 5e non mesurable ->
   **c'est le maillage qui ne sait pas, pas le pied** : la tête du 1er est déclarée **non mesurable**, fin.
3. **Pièce commune** : les deux pieds mesurables -> `y1 = moyenne(G, D)` si `|y1G − y1D| ≤ max(u1G, u1D)` ;
   sinon l'asymétrie est écrite, et la pièce commune prend la moyenne (comme la cheville, étape 5).
   `u1` retenue = la plus grande des deux.
4. **Comparaison à l'hypothèse** (`y = −16,71`, 73 % de 22,94 cm depuis le talon, côté gauche) :
   `|y1 − (−16,71)| > u1` -> **on corrige le paramètre de C3** (`Parametres.tete_metatarsiens_y`), jamais la
   silhouette ; sinon on garde −16,71 et on écrit l'écart et son incertitude.
5. Le pli à la racine des orteils est une **lecture de cohérence**, pas une position d'axe : il doit être distal à la
   tête du 1er (`y_pli < y1`). Non mesurable -> écrit, sans effet sur la décision.

### 1.5 La hauteur de la tête, `z = 1,8 cm`

Une peau ne dit pas où est le centre d'un os : `z = 1,8 cm` reste une **hypothèse**, écrite telle. On mesure ce que
la peau dit : l'épaisseur de l'avant-pied au droit de la tête (`s(y1)`, `d(y1)`) ; contrôle : `s(y1) < z < d(y1)`.

### 1.6 L'hypothèse source, si la mesure n'aboutit pas

73 % de la longueur du pied depuis le talon pour la 1re tête, 63 % pour la 5e : proportions de conception des formes
de chaussure (« ball line »). Référence citée au § 2 avec la source consultée.

### 1.7 L'axe (décision 4, tranchée)

L'axe de C4 est l'**axe transverse passant par les 1re et 2e têtes** (Bojsen-Møller 1979, *Calcaneocuboid joint and
stability of the longitudinal arch of the foot at high and low gear push off*, J Anat 129:165–176 : « high gear »).
Dans le repère du squelette, il est **parallèle à X**, à la position (y, z) de la tête du 1er. L'axe oblique des
têtes 2 à 5 (« low gear ») est une **dette** : non construit. La ligne de coupe des coques suit cet axe transverse.

## 2. La mesure, et ce que dit la règle

Le § 1 a été commité seul (`d06bf48`), précisé (coupe exacte, position = milieu du plateau) avant toute mesure, puis
`fr3d/exploration/pied.py` et `fr3d/blender/mesure_pied.py` sont venus. Artefact `fr3d/exploration/mesures_pied.json`
(58 coupes par pied, Blender 4.5.9) ; le build rejoue la décision depuis les profils (`C4 1.`).

| | gauche | droit |
|---|---|---|
| longueur du pied | 22,94 cm | 22,80 cm |
| renflement médial (1re tête) | **aucun** : bord médial monotone, 10,00 -> 12,45 cm de 0,45 L à 0,95 L | **aucun** |
| renflement latéral (5e tête) | lu à 89 % de L, plateau 2,2 cm (± 1,2 cm) — **tronqué**, voir plus bas | idem |
| pli à la racine des orteils | y −18,79 ± 0,40 cm (82 % de L) | y −18,79 ± 0,40 cm (82 %) |
| épaisseur de l'avant-pied au droit de y −16,71 | 0,01 à 3,94 cm | 0,01 à 3,94 cm |

**Verdict de la règle (§ 1.4, étape 1) : NON MESURABLE.** La silhouette n'a pas de tête du 1er métatarsien : son bord
médial s'écarte régulièrement du plan médian, du talon aux orteils, sans renflement. La règle s'arrête là.

- La position reste **l'hypothèse source** : 73 % de la longueur du pied depuis le talon (y = −16,71 côté gauche),
  63 % pour la 5e tête, proportions des formes de chaussure (« ball line »). **Source** : la seule trouvée dans cette
  session est une étude par scanner 3D de 453 femmes (*Foot and Ankle Surgery*, 2018, DOI 10.1016/j.fas.2018.01.001).
  Elle situe la 1re articulation métatarso-phalangienne **entre 70 et 79 %** de la longueur du pied, et la compare aux
  « 63 ou 66 % » des spécifications de formes. **Son texte n'a pas pu être lu** (page de l'éditeur inaccessible depuis
  le serveur) : la citation vient du résumé d'un moteur de recherche. 73 % tombe dans la plage 70–79 %. Lire l'étude
  en entier est une **dette** (§ 9).
- Le paramètre de C3 **n'a pas changé** (`tete_metatarsiens_y = −16,71`). La silhouette reste la référence : elle ne
  sait pas, on ne lui fait pas dire.
- **z = 1,8 cm** reste une hypothèse ; elle est dans l'épaisseur de l'avant-pied (0,01 à 3,94 cm), contrôlé.
- **Le pli** se lit (± 0,40 cm) et il est **distal** à la tête retenue, de 2,08 cm : c'est cohérent (règle § 1.4.5),
  sans effet sur la décision.

**Défaut du protocole, constaté à la mesure, écrit et non corrigé après coup.** La sélection `| |x| − x_cheville | <
6 cm` coupe le bord latéral du pied à |x| = 15,45 cm : le pied de la silhouette est tourné en dehors, son bord latéral
dépasse cette borne. Le « renflement latéral » lu à 89 % est la borne, pas la 5e tête. Le code le signale désormais
(`pied.tronque` : la 5e tête est alors non mesurable). La décision n'en dépend pas : elle s'arrête à la 1re tête, que la
borne ne touche pas (bord médial entre 10,0 et 12,5 cm, borne à 3,45 cm). Relire avec une fenêtre plus large serait une
mesure faite **après** avoir vu le chiffre : elle n'a pas été faite.

**Régression demandée si le pied était corrigé** : pas de correction, donc `mesures_c1_c3.json`, `scene_jambes.py` et
le contrôle `jambe.py:144` (barre `avant_pied` dans le pied de la silhouette) ne changent pas de ce fait.

## 3. C4 construit

Fiche : `docs/modules/C4-orteils.md`. Charnière sur l'axe transverse des 1re et 2e têtes (décision 4 ; Bojsen-Møller
1979, J Anat 129(Pt 1):165–176, PMC1233091), parallèle à X, en (y −16,71 ; z 1,80). C3 n'est pas modifié : la barre
`avant_pied` entre dans le tenon de C4 (même os). Niveau de jambe `orteils` dans toutes les scènes
(`fr3d/blender/jambes.py`), os `FR2_os_orteils.L/.R` (`fr3d/squelette.py`).

| mouvement | cible | butée mesurée (G = D) | surface |
|---|---:|---:|---|
| extension | 60° | **61,0°** | `bec_extension_*` / `pont_butee` |
| flexion | 0° (butée explicite) | **0,5°** (le jeu) | `bec_flexion_*` / `pont_butee` |

45° est le **minimum fonctionnel** de la marche, pas l'amplitude : il n'est la cible de rien.

## 4. Plan du sol (décision 6)

Rien ne descend sous **z = 0**, puisque la hauteur de 160,00 cm se mesure depuis la semelle. Deux contrôles :
`C4 4a.` en Python (pièces des jambes C1 à C4, au repos et à chaque butée de C4) et `C4 4b.` sur la scène (toute
l'ossature, au repos, à chaque butée, dans chaque pose ; clé `sol` de `mesures_c4.json`).

| état | point le plus bas | pièce |
|---|---:|---|
| repos | 0,55 cm | `FR2_sq_orteils_bout` (bout des orteils) |
| extension 61,0°, pied à plat | **0,47 cm**, le minimum | `FR2_sq_orteils_bec_flexion_laterale` |
| flexion 0,5° | 0,50 cm | `FR2_sq_orteils_bout` |
| demi-pointe | 0,70 cm | `FR2_sq_orteils_joue_laterale` (sous la tête) |
| appui terminal, talon décollé (cliché d'angles) | 0,55 cm | `FR2_sq_orteils_bout.L` (pied gauche, à plat) |

**Rouge** : à la première passe de la scène, le pont de butée était posé sur la barre du pied. À l'extension 61°, le
bec de flexion pointait vers le sol, à **0,09 cm** de z = 0. Le contrôle était vert, mais une coque serait passée
dessous. Le pont relevé de 35° (`angle_pont_deg`) porte la marge à 0,47 cm. Tests rouges : `TestSol` (bout des orteils
à z 0,3 -> sous le sol en Python ; point bas négatif dans l'artefact -> rouge ; pont à 0° -> marge < 0,15 cm).

## 5. Les deux poses d'acceptation (décision 7)

Les angles sont écrits dans `fr3d/checks/orteils.py` (`POSES`) et dans `mesures_c4.json`. Chaque articulation est
**sous sa butée** (contrôlé) ; aucun contact os contre os (contrôlé) ; **l'équilibre est hors critère**, le projet n'a
pas de modèle de masses.

**« Appui sur la pointe du pied » : demi-pointe, deux pieds.** Cheville en flexion plantaire **50°** (cible de C3,
butée 51°), MTP en extension **60°** (cible de C4, butée 61°), genoux et hanches au repos. Source : la pose est définie
par les butées (« MTP à sa butée ») ; chaque angle est 1° sous la sienne. Le corps monte jusqu'à ce que la tête des
métatarsiens retrouve sa hauteur de repos : 6,18 cm. Ce qui touche le sol : **la tête des métatarsiens** (axe à
1,80 cm, dessous des joues à 0,70 cm). **Le talon est à 13,14 cm** (1,60 cm au repos). Le bout des orteils est à
1,48 cm : les orteils sont levés de 10° (60° − 50°), parce que la cheville s'arrête à 51°. Pour des orteils à plat, il
faudrait 60° de flexion plantaire.

**« Appui terminal, talon décollé » — un CLICHÉ D'ANGLES, PAS UN APPUI.** (Renommé à l'étape 7 : l'ancien nom « fin
d'appui » laissait croire que le pied droit portait le corps. Il ne touche pas le sol : bassin fixe, tête des
métatarsiens droite à **5,83 cm** du sol. La clé de l'artefact reste `fin_appui`, pour FR3DV2-24.) L'instant est celui de
l'appui terminal, talon décollé, pas le pré-envol. Jambe droite ; jambe gauche au repos, pied à plat ; corps non décalé. Angles : **hanche en extension 20°,
genou fléchi 10°, cheville en flexion dorsale 10°, MTP en extension 50°**. Source : Umnov V.V. et al., « Hallux valgus
in children. Biomechanical aspect: A literature review », *Pediatric Traumatology, Orthopaedics and Reconstructive
Surgery* 2024;12(1):101–116, DOI 10.17816/PTORS626283, texte lu en entier. L'article cite Perry J., *Gait analysis:
normal and pathological function*, SLACK 1992 [16] et Valmassy R.L., *Clinical biomechanics of the lower
extremities*, Mosby 1994 [22]. Pour l'appui terminal : « the hip joint extends up to 20° », le genou « flexion in it by
10° », la cheville « dorsoflexion within 10° ». Pour le premier orteil : « in an extension position of 50–60° »
(appui terminal et pré-envol) ; on retient 50°, la borne basse, pour l'appui terminal. Le pré-envol n'a pas été
retenu : la source n'y donne pas d'angle de hanche.
Ce qui touche le sol : le pied gauche (bout des orteils 0,55 cm, tête 0,70 cm, talon 1,60 cm). **Rien du pied droit** :
tête à 5,83 cm, bout des orteils à 8,43 cm, talon à 11,92 cm. Le bassin est fixe et la jambe d'appui tendue ; dans la
marche, le bassin descend et le genou d'appui fléchit, ce que ce modèle sans masses ne représente pas.

Distance jambe–corps dans les deux poses : 1,28 cm, entre la coque de hanche et le bassin (la distance invariante de
C1). Aucun contact.

## 6. Dégagement pour FR3DV2-24 — `fr3d/articulations/mesures_c4.json`

- `degagement` : `C4_orteils` / côté / mouvement -> `butee_deg`, `cm`, `H`, `paire`, `cible`, `pose`, `segment_*`,
  `bras`. Même structure que `mesures_c1_c3.json` (même fonction, `fr3d.checks.jambe.degagement`) ;
- `axe` : centre, direction (X), amplitude, définition, dette (axe oblique) ;
- `sol` : **à part**, ce n'est pas une pièce du maillage. Par état (repos, butées, poses) : point le plus bas et sa
  pièce ; par pied, la hauteur au-dessus de z = 0 de la tête, du bout des orteils et du talon.

**La paire orteils / barre du pied est triviale à la butée** : 0,16 cm entre la joue médiale des orteils et la barre
`avant_pied` du même pied, la même à tous les angles (la joue est un disque autour de l'axe). Ce n'est pas elle qui
informe FR3DV2-24 : c'est l'axe, sa position, l'amplitude et le sol.

## 7. Non-régression : scènes des étapes 2 à 5 rejouées après C4

Les cinq scènes montent C4 (niveau `orteils`). Relancées, aucune erreur de scène. Comparaison exhaustive des feuilles
des JSON avec `main 08ff427`, paramètres de C4 ajoutés mis à part :

| artefact | feuilles qui changent | explication |
|---|---|---|
| `mesures_b3_coude.json` (étape 2) | **0** : fichier identique | |
| `mesures_b2_b4.json` (étape 3) | 0 mesure ; + paramètres de C4 | |
| `mesures_a1_a4.json` (étape 4) | 0 mesure ; + paramètres de C4 | |
| `mesures_longueurs.json` | 1 : bas de l'ossature 1,20 -> **0,55 cm** | le bout des orteils de C4 descend plus bas que la barre de C3 ; au-dessus du sol (contrôlé) ; le haut ne bouge pas |
| `mesures_c1_c3.json` (étape 5) | 2 mesures (G = D) : inversion de C3, distance à l'autre jambe 14,01 -> **12,04 cm** ; 12 cadrages de caméra (+0,7 à +11,8 cm d'échelle) | la plus proche de l'autre jambe est désormais la traverse avant des orteils (`orteils_pont_avant / orteils_axe`) ; le minimum de l'inversion (0,56 cm, joue / joue de C3) ne change pas ; les caméras cadrent l'ossature, dont le bas descend avec les orteils |

**Rouge sur la scène des jambes** : à la première passe avec C4, les `segment_cm` de C3 étaient passés de 0,56 à
8,88 cm (inversion), de 4,35 à 10,61 cm (flexion dorsale), etc. Ce n'était pas une mesure du pied : la règle « segment =
ce qui bouge, sans les pièces du module » ne laissait au pied que les pièces de C4. Corrigé dans
`scene_jambes.mesurer_pose` : sans membrure de Dummy 13, le segment est tout ce qui bouge (le sens de l'étape 5).

| chiffre acquis | avant | après |
|---|---:|---:|
| hauteur totale | 160,00 cm | **160,00 cm** |
| hanche -> thorax | 22,91 cm | **22,91 cm** |
| main–cuisse | 3,44 cm | **3,44 cm** |
| rotation interne d'épaule, membre / tronc | 0,4236 cm | **0,4236 cm** |
| axe du genou derrière la ligne | 0,2496 cm (2,5 mm) | **0,2496 cm** |
| butées de C1 à C3 | | **inchangées** (`butees_modules_deg` identique) |

## 8. Planches — `content/rendus/FR3DV2-4-passe-7/`

`fr3d/blender/rendu_orteils.py`, 128 échantillons, PNG maître 2 880 × 1 640 + `-web.jpg` 1 600 px, aucune coque :

1. **vues larges** `face-max-orteils.png`, `trois-quarts-max-orteils.png`, `profil-max-orteils.png` : repos (silhouette
   à 40 %) et positions extrêmes de la MTP (extension G 61,0°, flexion D 0,5°), corps entiers ;
2. **deux encarts du pied** par planche, dans la marge grise, à **échelle fixe ×4** pour toute la passe. ×4 est le plus
   petit entier pour lequel la barre des phalanges (Ø 0,9 cm, la pièce la plus fine des orteils) dépasse 12 px dans
   l'image -web : 13,4 à 13,9 px, contre **3,4 à 3,5 px sans encart**. Libellés hors du modèle, encart compris ;
3. **profil simple** `profil-60-orteils.png` : pied à plat contre demi-pointe ;
4. **contrôle automatique** (`fr3d/render/mise_en_page.py`, `controler` et `controler_encarts`) : garde de 12 px,
   cercles vides ≤ 1,6 × R_CERCLE, traits courts hors du tronc et des cuisses, encarts dans le cadre, hors de la
   figure, orteils > 12 px. Sortie au ticket. Rouge : première mise en page, 4 planches refusées (« texte « encart
   ×4 : … » à moins de 12 px de la figure » : le libellé collait à l'encart). Test : `PlanchesEtape6Orteils`.

Attributions : Dummy 13 © 2024 Gabriel Rosiak, CC BY 4.0 ; Human Base Meshes, Blender Foundation, CC0.

## 9. Ouvert (dettes assumées, « à mesurer »)

- Tête des métatarsiens : **non mesurable** sur la silhouette, 73 % reste une hypothèse ; lire en entier l'étude de
  2018 (DOI 10.1016/j.fas.2018.01.001), citée par résumé seulement ; une silhouette avec une vraie tête (autre
  maillage, ou photo de pied) : à mesurer.
- Hauteur de la tête, z = 1,8 cm : hypothèse.
- Axe oblique des têtes 2 à 5 (« low gear ») : non construit.
- Protocole : la fenêtre en x coupe le bord latéral (pied de la silhouette tourné en dehors) ; à reprendre dans le
  prochain protocole, AVANT une nouvelle mesure.
- Appui terminal, talon décollé : un cliché d'angles, pas un appui — bassin fixe, jambe gauche tendue, le pied droit
  ne touche pas le sol (5,83 cm) ; les poses à bassin mobile viendront avec un modèle de marche.
- Demi-pointe : orteils à 10° du sol (cheville limitée à 51°).
- Talons de `ref-01` : à Tony (le paramètre est prêt, `INCLINAISON_PIED_REPOS_DEG`).
- C4 reste `provisoire` jusqu'à validation sur images. Dettes closes non rouvertes : adduction de hanche 9,0°, rotation
  axiale du tibia (FR3DV2-5).
