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
