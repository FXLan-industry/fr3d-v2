# FR3DV2-39 — secteur 10, (a2) + (b) : les deux conditions de Pepper sur la PR #53, mesurées (14/12/2026)

> **Recadrage du 14/12/2026** (avatar numérique, matériaux simulés) : la condition « coupe ≥ 0,05 cm sous la peau du bras » (§ 2 – 3), remplacée par « la pile ne traverse pas la peau de `bras.L` » ne sont plus des critères. Seuils en vigueur : `FR3DV2-39-seuils-reference.md`. Le texte ci-dessous est conservé tel quel.

Suite de `FR3DV2-39-s10-a2-b-couture.md` (inchangée). Conditions de Pepper : (1) une poche locale dans le couloir de la
bouche (λ 0,90, les 24 rayons φ 222,19 → 235,13°) absorbe les 0,21 cm de la pile carbone + Δr, cible +0,05 cm, sans
toucher la joue structurelle, la butée ni le tenon ; (2) la coupe portée dans `bras.L` passe ≥ 0,05 cm sous la peau, et
la peau extérieure de `bras.L` ne bouge pas (écart maximal 0 au pas de grille). Seuils, jeux, butées, B5, poids,
`segment_affinage` inchangés ; **rien n'est appliqué** ; aucun artefact n'est remplacé (fichiers ajoutés).

**Base : head de la PR #53 = `576d54a`** (merge-base avec `main` = `49600eb3c323`).

## 0. Réponse courte

| à rendre | mesure | verdict |
|---|---|---|
| **déficit carbone avec Δr après la poche locale** | le couloir fait **0,60 cm** au plus étroit (φ 227,81°, mesure continue au pas 0,005 cm) : **reste 0,21 cm** (pile 0,81), **0,26 cm** pour la cible +0,05 ; 1 rayon sur 24 loge (φ 235,13°) | **la poche ne loge pas** |
| ce qui bloque | **en bas** : la zone de 2 m (0,35 cm) de la **joue latérale** de la chape (r 2,93, à 0,354 cm d'elle) ; **en haut** : la **silhouette** de l'avant-bras (r 3,53). Absorber 0,21 cm demande de descendre la pile à **0,166 cm de la joue** (0,120 avec la marge) : dans sa zone de 2 m, c.-à-d. baisser le seuil | interdit (seuil) |
| **coupe ≥ 0,05 sous la peau du bras** | le plafond « peau du bras − 0,05 » abaisse le couloir à **0,35 cm** (φ 227,81 – 228,38°) : même la pile carbone **sans** Δr (0,44) ne loge plus, **−0,09 cm** sur 15 rayons (φ 224,44 → 232,31°) ; avec Δr **−0,46** (−0,51 avec la marge) | **incompatible avec le socle** |
| **écart silhouette maximal** | poche **rognée** au plafond peau − 0,05 : **écart 0 au pas de 0,025 cm** (4 131 voxels de peau avant = après). Poche de la PR #53 : **132 voxels de peau retirés** au pas de 0,025 (59 au pas de 0,05) | peau intacte **seulement** avec la poche rognée, qui ne loge plus la pile |
| **flexion revérifiée** | **145°** pour la poche de la PR #53 (règle 145° tenue, 0 position interdite de −1° à 145°, butée B3 à 145,00°) ; poche rognée : la pile n = 4 n'y loge pas, pas de lames à faire tourner | 145° (poche #53) |
| **dégagement min lames / os** | **0,352 cm** (contre la joue, à 25°), revérifié | inchangé |

**La phrase qui décide.** Les deux conditions tirent en sens contraire dans le même couloir. La condition 1 demande
0,21 cm **de plus** que les 0,60 cm entre la zone de 2 m de la joue et la silhouette, et il n'y a rien à creuser : le
fond est le seuil de la joue, le haut est la peau. La condition 2 **retire** de la hauteur au même endroit : pour que la
coupe reste 0,05 cm sous la peau du bras, le haut de la poche doit descendre de 0,25 cm à la bouche, et il ne reste que
0,35 cm, moins que la pile sans Δr (0,44). **Dans ce couloir, ni la pile + Δr, ni la pile seule avec la peau du bras
préservée, ne logent.**

## 1. Le couloir, mesuré en continu (condition 1)

`retouche.py` : sur chaque rayon de la bouche, au pas de 0,005 cm (au lieu de 0,05), la course libre au-dessus de l'os
où tout tient : distance exacte à la joue (analytique), os de `bras.L` analytique à toute flexion (pas 1°) ≥ 0,35,
champ Blender de l'os de `bras.L` ≥ 0,35, silhouette ≥ 0, os de l'avant-bras, marges des autres paires ≥ 0,35 (champs
interpolés le long du rayon).

| φ (°) | 222,19 | 224,44 | 226,69 | **227,81** | 228,94 | 231,19 | 233,44 | 235,13 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| bas r (joue 2 m) | 2,705 | 2,815 | 2,905 | **2,930** | 2,940 | 2,940 | 2,910 | 2,860 |
| haut r (silhouette) | 3,505 | 3,510 | 3,520 | **3,530** | 3,545 | 3,585 | 3,635 | 3,680 |
| **hauteur** | 0,800 | 0,695 | 0,615 | **0,600** | 0,605 | 0,645 | 0,725 | 0,820 |
| déficit pile + Δr (0,81) | 0,010 | 0,115 | 0,195 | **0,210** | 0,205 | 0,165 | 0,085 | 0 |

Limites basses sur les 24 rayons : « os bras.L analytique (joue latérale) » et « champ os bras.L » (la même joue vue
par le champ) ; limite haute : la silhouette, partout. **Reste 0,21 cm (0,26 avec la marge visée)**, au rayon φ 227,81°,
entre r 2,930 et 3,530. Le seul côté qui n'est pas la peau est la zone de 2 m de la joue ; y prendre 0,21 cm mettrait
la pile à **0,166 cm** de la joue (0,120 avec la marge). La joue, la butée et le tenon ne sont pas touchés, mais le
seuil de 2 m l'est : hors du cadre.

## 2. La coupe sous la peau du bras (condition 2)

**D'où vient l'affleurement.** Un point de la section de la bouche, à l'angle β dans la poche et à la flexion θ, est dans
le repère du bras à rot(−β − θ) autour de ω, et à la pose de référence (B3.L 17°) à rot(−β − θ + 17°). Table de ce
ψ = −β − θ au pas de 0,25° : les points fautifs (dans une maille de `bras.L`, à moins de 0,05 cm de sa peau) sont **les
deux rangs du haut de la pile** (0,35 et 0,40 cm au-dessus du fond), φ 225,56 → 231,75°, **près de la bouche**
(β 0 → 9,25°), aux **premières flexions** (lames : de −1° à 8°). Minimum **−0,024 cm** (17 points de section sur 369).
Même verdict avec la coupe **physique** (les lames à leur propre flexion au lieu de la poche entière) : −0,024 cm à −1°,
toutes les lames sont rentrées près de la bouche.

**Le plafond « peau du bras − 0,05 ».** Pour chaque rayon, le plus haut r de la section dont tout ψ de la poche reste
hors de `bras.L` ou ≥ 0,05 cm sous sa peau (pas radial 0,005 cm) :

| φ (°) | 222,19 | 224,44 | 226,69 | **227,81** | 228,94 | 231,19 | 233,44 | 235,13 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| plafond peau − 0,05 (r) | 3,240 | 3,250 | 3,270 | **3,280** | 3,295 | 3,330 | 3,380 | 3,485 |
| hauteur avec les deux conditions | 0,535 | 0,435 | 0,365 | **0,350** | 0,355 | 0,390 | 0,470 | 0,625 |
| déficit pile sans Δr (0,44) | 0 | 0,005 | 0,075 | **0,090** | 0,085 | 0,050 | 0 | 0 |

Le plafond est la peau du bras sur 39 rayons sur 41. **Hauteur minimale 0,35 cm** : la pile carbone sans Δr ne loge
plus sur **15 rayons** (φ 224,44 → 232,31°), **−0,09 cm** au pire ; la pile + Δr manque **0,46 cm** (0,51 avec la marge).

## 3. La peau extérieure de `bras.L` : mesure voxels

`peau_voxels.py` : voxels dans le repère du bras ; un voxel est du bras si son centre est dans une maille d'un nœud
de `bras.L` **et** dans le corps à la pose de référence (champ de silhouette Blender `sil_large.npz`, trilinéaire
0,1 cm × 1,125° × 0,05 cm) ; la **peau extérieure** = les voxels du bras dont un des 6 voisins est hors du corps. La
coupe = les voxels touchés par la poche portée dans le bras à chaque degré de −1° à 145° (section au pas radial
0,0125 cm et 4 sous-pas en φ, β au pas de 0,25°). Écart = voxels de peau avant ⊕ après.

| poche | pas voxel | voxels coupés dans le bras | voxels de peau avant / après | **écart (voxels)** | peau min au-dessus de la coupe (centres) |
|---|---:|---:|---|---:|---:|
| PR #53 (pile contre la joue) | **0,025 cm** | 177 998 | 4 131 / 3 999 | **132** | 0,0002 cm |
| **rognée au plafond peau − 0,05** | **0,025 cm** | 162 396 | 4 131 / 4 131 | **0** | 0,0405 cm |
| PR #53 | 0,05 cm | 25 273 | 1 688 / 1 629 | 59 | 0,0002 cm |
| rognée | 0,05 cm | 23 255 | 1 688 / 1 681 | 7 | 0,0241 cm |

Aucun voxel hors du champ. **Écart maximal = 0 au pas de 0,025 cm** pour la poche rognée : la peau extérieure de
`bras.L` ne bouge pas. Avec la poche de la PR #53, elle bouge (132 voxels de 0,025 cm, la coupe atteint la peau).

Au pas de 0,05 cm, un voxel coupé peut avoir son centre 0,043 cm plus près de la peau que le point de coupe qui le
touche : une marge de 0,05 cm n'est démontrable qu'avec des voxels ≤ 0,027 cm, d'où le pas de 0,025 cm.

## 4. Ce qui reste ouvert

- Avec les seuils et la peau tenus, **le couloir de la bouche ne loge pas Δr**. Les leviers restants sont **hors du cadre
  de cette retouche** et ne sont pas chiffrés ici : le seuil de 2 m de la joue, ou Δr lui-même.
- La poche rognée (condition 2 seule) ne loge plus la pile sans Δr : elle casse le socle de la PR #53 (déficit carbone nul
  sans Δr). La poche de la PR #53 reste celle qui tient 145° et la pile sans Δr, avec la peau du bras affleurée.

## 5. Commandes

Pas de nouvelle passe Blender : grille de la piste (a) (`grille_s10.npz`, sha256 `b8a8a8e0…8522`) et champ de
silhouette élargi de la PR #53 (`sil_large.npz`, sha256 `f21b7512…15ed0`, `sil_large.py`).

    python docs/FR3DV2-39-s10-a2-b-brutes/retouche.py --grille <out>/grille_s10.npz --sil <out>/sil_large.npz --sortie docs/FR3DV2-39-s10-a2-b-brutes
    python docs/FR3DV2-39-s10-a2-b-brutes/reverif.py --grille <out>/grille_s10.npz --sortie docs/FR3DV2-39-s10-a2-b-brutes
    python docs/FR3DV2-39-s10-a2-b-brutes/peau_voxels.py --grille <out>/grille_s10.npz --sil <out>/sil_large.npz --sortie docs/FR3DV2-39-s10-a2-b-brutes --voxel 0.025
    python docs/FR3DV2-39-s10-a2-b-brutes/peau_voxels.py ... --voxel 0.05

Brutes ajoutées : `retouche.json` (couloir continu, points fautifs, plafond peau − 0,05 par rayon), `reverif.json`,
`peau_voxels_025.json`, `peau_voxels_050.json`.
