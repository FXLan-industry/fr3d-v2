# FR3DV2-39 — secteur 10, variante V1 : amincissement local de la joue latérale (14/12/2026)

> **Recadrage du 14/12/2026** (avatar numérique, matériaux simulés) : l'épaisseur minimale restante, la perte de section et de volume de la joue (§ 0, § 5) ; V1 est retenue et portée à 0,36 cm dans `FR3DV2-39-s10-v1-036.md` ne sont plus des critères. Seuils en vigueur : `FR3DV2-39-seuils-reference.md`. Le texte ci-dessous est conservé tel quel.

Choix technique de Pepper (14/12) : les deux conditions de #53 ne logent pas dans le couloir de la bouche. **Δr n'est
pas touché**. On chiffre deux variantes, chacune sur sa branche, sans PR ni fusion ; **celle-ci est V1** : retirer
**au plus 0,31 cm** (0,26 + 0,05 de marge) sur les **0,8 cm** d'épaisseur de la joue latérale de la chape B3, sous la
fenêtre **λ 0,85 → 0,95 × φ 220 → 237°**, avec une transition douce. Pas d'amincissement global. **Rien n'est
appliqué** : `b3_coude.py`, `enveloppes.json` et tous les artefacts publiés sont inchangés ; la joue amincie n'existe
que dans `docs/FR3DV2-39-s10-v1-joue-brutes/v1_joue.py`.

**Branche `fr3dv2-39-v1-amincissement-joue`, partie de `main` = `49600eb`** (merge-base avec `main` : `49600eb`). Les
scripts de la PR #53 (head `cc8a80f`) sont recopiés **à l'identique** dans `docs/FR3DV2-39-s10-a2-b-brutes/` (même
contenu, même chemin : le report sur #53 ne crée pas de conflit) ; V1 les réutilise sans les modifier.

## 0. Réponse courte (T = 0,31 cm, le maximum autorisé)

| à rendre | mesure | verdict |
|---|---|---|
| **épaisseur minimale restante** | **0,49 cm** (0,8 − 0,31), à l'arête extérieure (s 1,74, ρ 1,80) sur tout l'arc pleine profondeur ; quand elle fait face à la bouche, ce point est à **λ 0,73, φ 225,1°** (r 2,40) de l'avant-bras, sous les rayons les plus serrés | — |
| **perte de section** | **29,1 %** de la section dans la fenêtre (bande ρ 1,40 → 1,80 : 0,093 sur 0,32 cm²) ; **8,95 %** de la section méridienne de la joue entière (0,093 sur 1,04 cm²) ; en volume **10,2 %** de la joue (0,769 sur 7,515 cm³) | — |
| **butée 145° / −1°** | **145,00°** (fût / pont) et **−1,00°** (bec / pont) recalculées, jeu fût-pont 0 à 145°, 0,0396 cm à 144° ; la joue n'intervient dans aucune des deux | **inchangées** |
| **contact du tenon** | jeu axial tenon / joue **0,05 cm** inchangé (face médiale s 1,25 intacte ; la coupe commence à s 1,74, à **0,54 cm** du tenon) ; poche → tenon **0,401 cm** (= PR #53) | l'amincissement ne rapproche rien |
| **déficit carbone avec Δr** | couloir continu (pas 0,005 cm) : **reste 0,010 cm** sur 6 rayons **φ 223,31 → 226,13°** (hauteur 0,80 pour 0,81 ; bas r 2,705, limité par la joue amincie ; haut = silhouette). Était 0,21. Cible +0,05 : manque 0,06. Grille 0,05 : 35/41 rayons, −0,05 | **pas 0** |
| **écart de silhouette** | silhouette de l'avant-bras : **0** (pile sous la silhouette sur les 41 rayons, champ min +0,006 cm avec Δr). **Peau de `bras.L`, voxels 0,025 cm** : pile carbone 0,45 → **écart 0** (3 649 / 3 649, peau ≥ 0,117 cm au-dessus de la coupe) ; pile carbone + Δr 0,85 → **2 060 voxels** de peau retirés | 0 sans Δr, **pas 0 avec Δr** |
| **flexion** | **145°** (règle P 1,45 n 4 : 145° ; aucune position interdite de −1° à 145°, piles 0,45 et 0,85) | ≥ 135° tenu |
| **dégagement min lames / os** | **0,350 cm** contre la joue amincie (à 26° pile 0,45, à 28° pile 0,85) ; était 0,352 | ≥ 0,35 tenu |

**La phrase qui décide.** À 0,31 cm, l'amincissement fait passer le déficit avec Δr de **0,21 à 0,010 cm**, sans
toucher butées, tenon ni flexion ; il manque **0,01 cm** sur 6 rayons, et la cible +0,05 n'est pas atteinte (manque
0,06). L'épaisseur qui annulerait le déficit est **0,33 cm** (information hors cadre : 0,32 → reste 0,005 ; 0,33 → 0,
marge +0,005 ; 0,35 → marge +0,015). Deux réserves : la pile **avec Δr** traverse la peau de `bras.L` (2 060 voxels),
et la coupe couvre **277° du bord de la joue** (297° avec les transitions) — voir § 1.

## 1. Le geste

Repère du bras, coordonnées de charnière (s le long de ω, ρ distance à ω, α angle autour de ω). La joue latérale est
le tube s ∈ [1,25 ; 2,05] (0,8 cm), ρ ∈ [0,5 ; 1,8]. Ce qui limite le couloir de la bouche est **l'arête extérieure**
de la joue (face latérale s = 2,05 × cylindre ρ = 1,8) : le bas du couloir est à 0,35 cm de cette arête, en diagonale.

**Coupe** : la matière est retirée **par la face latérale** (celle qui regarde la bouche ; la face médiale, côté tenon,
n'est pas touchée) :

    retiré  ⇔  s > 2,05 − T · c_ρ(ρ) · c_α(α)

- **c_ρ** : 0 pour ρ ≤ 1,40, rampe cosinus jusqu'à 1 à ρ = 1,60, 1 jusqu'au bord (ρ 1,8). C'est la bande du bord qui
  fait face à la fenêtre φ 220 → 237° (le bord de la face latérale à ρ 1,4 est vu à φ ≈ 237°, le cylindre extérieur à
  φ 220 → 231°). **En dessous de ρ 1,40 la joue est intacte.**
- **c_α** : 1 sur l'arc de la joue que balaie la fenêtre, rampe cosinus à 0 sur 10° au-delà de chaque bout.

**Pourquoi un arc, et quelle longueur.** La joue est fixée au bras, la fenêtre à l'avant-bras : un point de la joue ne
fait face à la bouche qu'à certaines flexions. Pour que la coupe serve à **toutes** les flexions −1 → 145°, à toute la
profondeur de la poche (β jusqu'à P + course d'extension) et sur toute la longueur des lames (ψ = γ − θ jusqu'à
1° + longueur de lame), elle doit couvrir l'arc balayé : **247,5°** strictement (angles du repère du bras −304,1° → −56,6°), plus **15° de
pleine profondeur de chaque côté** (au-delà de 15°, l'écart angulaire seul met tout point de la section à plus de
0,45 cm de la joue ; sans cette marge, la matière qui revient dans la rampe passait sous 0,35 : premier passage, 14
positions de lame interdites à −1°, poche à 0,321 cm de la joue), soit **277,5° pleine profondeur
(−319,1° → −41,6°) et 297,5° avec les deux rampes de 10°**. Le geste est donc **local en section** (la seule
bande du bord, 0,31 cm × 0,4 cm de rayon) mais **pas en angle** : c'est la cinématique de la charnière qui l'impose, et
c'est le point à arbitrer.

## 2. Les mesures

### 2.1 Le couloir de la bouche (λ 0,90), en continu

Même mesure que `retouche.py` (#53, § 1) : sur chaque rayon, au pas de 0,005 cm, la course où tout tient (joue à
≥ 0,35 cm à toute flexion −1 → 145°, autres pièces du bras analytiques, silhouette, os de l'avant-bras, autres voisins),
avec la joue amincie de T = 0,31 cm.

| φ (°) | 222,19 | 223,88 | 225,00 | 226,13 | **227,81** | 228,94 | 231,19 | 233,44 | 235,13 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bas r, #53 (joue non amincie) | 2,705 | 2,785 | 2,845 | 2,885 | **2,930** | 2,940 | 2,940 | 2,910 | 2,860 |
| bas r, **V1** | 2,680 | **2,705** | **2,710** | **2,710** | 2,695 | 2,675 | 2,615 | 2,650 | 2,680 |
| haut r (silhouette) | 3,505 | 3,505 | 3,510 | 3,515 | 3,530 | 3,545 | 3,585 | 3,635 | 3,680 |
| **hauteur V1** | 0,825 | **0,800** | **0,800** | 0,805 | 0,835 | 0,870 | 0,970 | 0,985 | 1,000 |
| déficit pile + Δr (0,81) | 0 | **0,010** | **0,010** | 0,005 | 0 | 0 | 0 | 0 | 0 |

Sur les 41 rayons du secteur, la limite basse est partout la joue (amincie) et la limite haute partout la silhouette.
Le rayon le plus serré a glissé de φ 227,81° vers **φ 223,3 → 226,1°** : là, le bas du couloir est au-dessus du
**cylindre extérieur** de la joue (ρ 1,8) plus qu'au-dessus de sa face latérale, et amincir par la face latérale y rapporte
moins. Contre-vérification indépendante (`verif_pire_rayon.py`, φ 223,875°, force brute sur un nuage de la surface) :
r 2,705 → 0,3547 cm (d3 0,3536) ; r 2,700 → 0,3501 (d3 0,3490, sous 0,35) ; r 2,695 → 0,3455. Le bas r 2,705 est le
bon.

| T (cm) | 0,31 (cadre) | 0,32 | 0,33 | 0,35 |
|---|---:|---:|---:|---:|
| hauteur min (cm) | 0,800 | 0,805 | 0,815 | 0,825 |
| déficit pile + Δr | **0,010** | 0,005 | **0** | 0 |
| déficit pile + Δr + 0,05 | 0,060 | 0,055 | 0,045 | 0,035 |

(T > 0,31 : information seulement, hors cadre, jamais retenu.)

### 2.2 Ce que la coupe ne touche pas

- **Butées** (`a2_b.stops`, recalculées) : flexion **145,00°** (contact fût de l'avant-bras / pont), extension
  **−1,00°** (bec / pont). Pièces en jeu : fût, bec, pont — pas la joue.
- **Tenon** : la face médiale de la joue (s 1,25) est intacte, jeu axial **0,05 cm** inchangé ; la coupe vit à
  s ≥ 1,74, à 0,54 cm du tenon (s ≤ 1,20). Distance poche → tenon **0,401 cm** pour les deux piles (#53 : 0,401).
- **Joue hors fenêtre** : intacte pour ρ < 1,40 (toute la partie de la joue autour de l'axe) et sur les 62,5° hors arc
  et rampes. `b3_coude.py` identique à `main` (blob `c735a73`), `controles_propres("L")` : aucune alerte.

### 2.3 Flexion et lames

`a2_b.travel`, lames de 1,8171 cm, P 1,45, n 4, toutes les positions de −1° à 145° (pas 1°), avec la section posée
contre le nouveau fond :

| pile | flexion max | positions interdites | dégagement min lames / os | où |
|---|---:|---:|---:|---|
| carbone 0,45 | **145°** | 0 | **0,350 cm** (joue) | 26° |
| carbone + Δr 0,85 | **145°** | 0 | **0,350 cm** (joue) | 28° |

Autres pièces du bras : axe 1,182, chape latérale 1,401, pont ≥ 2,606 cm. Le dégagement passe de 0,352 à 0,350 :
la pile descend jusqu'au seuil de 2 m de la joue amincie, c'est voulu.

### 2.4 Silhouette et peau du bras

- **Silhouette de l'avant-bras** : le haut de la pile reste sous la silhouette sur les 41 rayons (c'est la limite
  haute) ; champ de silhouette sur la poche entière ≥ **+0,357 cm** (pile 0,45) et ≥ **+0,006 cm** (pile 0,85).
  Écart **0**.
- **Peau extérieure de `bras.L`** (`peau_voxels.measure` de #53, voxels de 0,025 cm, flexions −1 → 145°) :

| pile (contre la joue amincie) | voxels coupés dans le bras | peau avant / après | **écart** | peau min au-dessus de la coupe |
|---|---:|---|---:|---:|
| carbone 0,45 | 156 178 | 3 649 / 3 649 | **0** | **0,117 cm** |
| carbone + Δr 0,85 | 325 515 | 7 597 / 5 537 | **2 060** | 0 |

Avec la pile carbone seule, descendue contre la joue amincie, la coupe reste **0,117 cm sous la peau du bras** : la
condition 2 de #53 (≥ 0,05) est tenue, ce que la poche de #53 ne faisait pas (132 voxels). Avec Δr, la poche monte
jusqu'à la silhouette de l'avant-bras, qui est **au-dessus** de la peau du bras près de la bouche : elle la traverse.

## 3. Méthode et limites

- **Distance à la joue amincie** : pour un point du repère du bras et un méridien à α + δ,
  |X − Q|² = (s − s_Q)² + (ρ_Q − ρ cos δ)² + (ρ sin δ)² ; min sur δ (pas 0,5°, |δ| ≤ 20°) d'une distance 2-D à la
  section méridienne (boîte pour ρ ≤ 1,40 ; au-dessus, face amincie en polyligne, nœuds tous les ≤ 0,0025 cm, flèche
  < 2·10⁻⁵ cm ; cap ρ = 1,8 ; face médiale), pas δ 0,2° là où la profondeur varie. Vérifiée par `verif_distance.py` :
  T = 0 → écart au tube analytique 4·10⁻¹⁶ cm ; T = 0,31 → contre un nuage de 909 009 points de la surface (pas
  0,004 cm / 0,1°), 1 162 points pris partout (plateau, rampes, hors arc) : écart **−0,0001 / +0,0002 cm**.
  (Deux défauts trouvés et corrigés en cours de route : colonnes au lieu d'une polyligne et pas δ 0,5°, jusqu'à
  +0,0012 cm du côté long ; face médiale oubliée, visible à T = 0.)
- **Champ Blender « os bras.L »** : il contient la joue **non amincie**. Sur la rangée de la bouche, il est remplacé
  par la mesure analytique là où la distance analytique non amincie est limitée par `joue_laterale` (< 0,45 cm) :
  1 313 des 1 323 échantillons sous 2 m ; les 10 autres restent un test. Une confirmation Blender demanderait de
  modifier la joue dans `b3_coude.py`, ce que cette proposition ne fait pas.
- **Pas de passe Blender** : grille de la piste (a) (`grille_s10.npz`, sha256 `b8a8a8e0…8522`) et champ de silhouette
  élargi de la PR #53 (`sil_large.npz`, sha256 `f21b7512…15ed0`), relus dans leurs dossiers de session d'origine.
  Aucun processus Blender lancé.
- Tout le reste est la chaîne de la PR #53 sans modification (`a2_b.mouth_section`, `deficit_table`, `travel`,
  `pocket_vs_b3`, `stops`, `retouche.corridor`, `peau_voxels.measure`), avec la joue amincie à la place de la joue.

## 4. Commandes

    python docs/FR3DV2-39-s10-v1-joue-brutes/v1_joue.py --grille <out>/grille_s10.npz --sil <out>/sil_large.npz --sortie docs/FR3DV2-39-s10-v1-joue-brutes
    python docs/FR3DV2-39-s10-v1-joue-brutes/v1_joue.py ... --rapide --hors-cadre --T 0.32   (idem 0.33, 0.35 : information, hors cadre)
    python docs/FR3DV2-39-s10-v1-joue-brutes/verif_distance.py
    python docs/FR3DV2-39-s10-v1-joue-brutes/verif_pire_rayon.py

Brutes : `v1_joue_T031.json` (tout), `v1_joue_rapide_T031.json`, `v1_joue_rapide_T032/033/035.json` (couloir seul,
information), `verif_distance.json`, `verif_pire_rayon.json`. Durée : ~25 min pour la passe complète (Python seul).

## 5. Ce qui reste à trancher

- **Δr et la peau du bras** : V1 loge presque la pile + Δr dans le couloir (reste 0,01 cm), mais une poche de 0,85 cm
  traverse la peau de `bras.L`. Avec la pile carbone seule, V1 tient en revanche la condition de peau de #53.
- **L'étendue angulaire** : 277° de bord aminci (297° avec les transitions), local en section seulement. Si
  « pas d'amincissement global » vise aussi l'angle, V1 ne le tient pas — c'est la cinématique, pas un choix de réglage.
- **0,31 ne suffit pas tout à fait** : 0,33 cm annulerait le déficit (sans la marge +0,05, qui demanderait plus de 0,35).
