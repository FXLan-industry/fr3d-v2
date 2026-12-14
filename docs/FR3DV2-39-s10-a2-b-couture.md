# FR3DV2-39 — secteur 10 : (a2) encoche au-dessus de la joue + (b) lames à 1,45 cm, la combinaison mesurée (14/12/2026)

> **Recadrage du 14/12/2026** (avatar numérique, matériaux simulés) : les jeux 0,05 / 0,04 cm et le déficit « impression » (ligne 4) ne sont plus des critères. Seuils en vigueur : `FR3DV2-39-seuils-reference.md`. Le texte ci-dessous est conservé tel quel.

Choix de Pepper (14/12/2026) : (a2) + (b), **référence carbone**. (a1) et (c) fermées, non réintroduites. Jeux d'usage
inchangés (0,05 cm impression, 0,04 cm carbone), seuil 2 m = 0,35 cm inchangé. **Rien n'est appliqué** :
`enveloppes.json`, `b3_coude.py`, zones sous-couche, poids, seuils, butées : blobs identiques à `main`.

**Base : `main` = `49600eb`** (merge-base de la branche `fr3dv2-39-a2-plus-b` = `49600eb3c323`).

## 0. Réponse courte

| # | point | mesure | verdict |
|---|---|---|---|
| 1 | **flexion max** (encoche + lames P = 1,45, n = 4) | **145°** ; règle hybride : P critique 145° = 1,4414 cm ≤ 1,45 (marge 0,009 cm ; 1,40 → 132°) ; les 4 lames, longueur 1,817 cm, contrôlées à chaque degré de −1° à 145° : **aucune position interdite** | **145° tenu** — au-delà, c'est la butée B3 (fût / pont, recalculée à 145,00°) |
| 2 | **dégagement min lames / os** sur la course | **0,352 cm** (pile contre la joue, à 25°, face à la joue latérale) ; 0,502 cm (pile contre la peau, à 18°) | **inchangé** par les lames courtes (voir § 2) |
| 3 | **déficit carbone** sans Δr / **avec Δr** | sans Δr : **0** (marge **+0,16** exacte, +0,15 grille ; 41 / 41 rayons). Avec Δr : **0,21 cm** (pile exacte 0,81) / **0,25 cm** (grille 0,85), 17 / 41 rayons | **avec Δr, NE TOMBE PAS à 0** |
| 4 | déficit impression (info, P = 1,60) | 0,13 / 0,15 cm (24 / 41) ; avec Δr 0,50 cm (4 / 41) | information |
| 5 | **silhouette extérieure du bras** | 26 nœuds cédés (pile contre la joue) : la coupe portée dans le bras **affleure la peau, −0,010 cm**, au nœud h·(33, −9, 202) (38 points sur 4,49 M) ; les 25 autres nœuds laissent **≥ 0,107 cm** de peau. Pile contre la peau (30 nœuds) : **ouvre la peau de 0,162 cm** | **non prouvée identique** : à la résolution du champ (0,05 cm) |
| 6 | **joue, butée, charnière** | `b3_coude.py` identique (blob `c735a73`), `controles_propres` vide ; butées recalculées 145,00° / −1,00° ; poche à ≥ 0,352 cm de la joue, 1,269 de l'axe, 1,643 du pont, 1,282 du bras de chape, à toute flexion ; hors du tenon (0,401) | **intactes** |

**La phrase qui décide (point 3)** : en carbone, la combinaison loge la pile **sans Δr** (+0,16 cm), mais **pas avec Δr** :
il reste **0,21 cm** (pile exacte) / **0,25 cm** (grille 0,05), **à la bouche du secteur 10** (λ 0,90, bord de coque de
l'avant-bras), sur **24 rayons de φ 222,19° à 235,13°** ; au pire (φ 226,69 → 228,94°) la place est de **0,60 cm**, entre
r 2,95 (en dessous : la zone de 2 m de la **joue latérale**, à 0,31 – 0,35 cm d'elle) et r 3,50 (au-dessus : la
**silhouette**). **Si les lames du secteur 10 doivent rattraper Δr, l'encoche ne suffit pas, même avec les lames
courtes.**

## 1. Pourquoi (b) ne change pas l'épaisseur : la pile ne dépend pas de P

- (b) raccourcit **la poche** : P = 1,45 cm en carbone à n = 4 (critique 1,4086 pour 135°, 1,4414 pour 145°). La
  profondeur à loger est **la pile** n·t + (n + 1)·g = 4 × 0,06 + 5 × 0,04 = **0,44 cm** : elle ne dépend pas de P.
- La piste (a2) seule était **déjà** chiffrée à P = 1,45 cm (`P_of` de `piste_a.py` = 1,45 en carbone) : (a2) seule
  et (a2) + (b) ont **la même section, la même pile, le même déficit**. Ce que (b) ajoute ici : la **longueur explicite
  des lames** (1,817 cm pour 145°, 1,784 pour 135°) suivie sur toute la course (§ 2), au lieu de la seule section.
- Moins de lames amincirait la pile, mais allonge la poche, hors du choix (b) : n = 2 → pile + Δr 0,61 (grille 0,65),
  **encore 0,05 de déficit**, P 2,74 cm ; n = 3 → 0,71 / 0,75, P 1,85. Seul n = 1 logerait (0,55), avec P 5,39 cm.

## 2. Course des lames et dégagement (points 1 et 2)

Modèle (cinématique de la piste (a), gardée pour comparer) : la section S de l'encoche à la bouche est de révolution
autour de ω ; une lame = S balayée sur sa longueur ; rentrée à θ0 = 3°, la lame k occupe [−P ; −P + L] ; à la flexion θ
elle est tournée de (θ − 3°)·k/4 (la lame 4 suit le bras). Contrôle à chaque degré −1° → 145°, pas angulaire 0,25° :
toute position côté avant-bras (λ ≥ 0,90) doit être dans la silhouette, hors de l'os de l'avant-bras, à ≥ 0,35 des
autres paires et de l'os de `bras.L` à toute flexion ; et distance **physique** des lames à l'os de `bras.L` à la
flexion courante.

| pile carbone 0,45 | ρ médian | lame (cm / °) | P (°) | positions interdites | **dégagement min** | où | pièce |
|---|---:|---|---:|---:|---:|---:|---|
| **contre la joue** | 2,23 | 1,817 / 46,7 | 37,3 | **0** | **0,352 cm** (lame entière : 0,352) | 25° | joue latérale |
| contre la peau | 2,45 | 1,817 / 42,6 | 34,0 | 0 | 0,502 cm (lame entière : 0,502) | 18° | joue latérale |

Dégagement par pièce (contre la joue) : joue latérale 0,352, axe 1,269, bras de chape latéral 1,516, joue médiale
2,663, pont 2,715, fût du bras 3,552. **(a2) seule donnait 0,352 : les lames courtes ne le changent pas**, parce que le
minimum est contre la **joue**, un solide de révolution autour de ω : sa distance à un point de lame ne dépend ni de la
longueur de la lame ni de sa position sur la course. Avec la longueur 135° (1,784 cm) : mêmes chiffres.

**Flexion max = 145°** : règle hybride tenue à 145° (P 1,45 ≥ 1,4414), aucune position interdite, et la butée de
flexion B3 (contact fût / pont) est à 145,00° : c'est elle qui arrête, pas les lames.

## 3. Déficits à la bouche (points 3 et 4)

Section à λ 0,90 (41 rayons φ 213,75 → 236,25°), place libre au-dessus de la zone de 2 m de la joue, jusqu'à la
silhouette, hors os de l'avant-bras, marges des autres paires ≥ 0,35 — même règle que la piste (a), relue :

| pile | épaisseur exacte / grille (cm) | rayons où elle tient | **déficit** exact / grille (cm) |
|---|---|---:|---|
| **carbone** | 0,44 / 0,45 | **41 / 41** | **0** (marge +0,16 / +0,15) |
| **carbone + Δr** | 0,81 / 0,85 | **17 / 41** | **0,21 / 0,25** |
| impression (info) | 0,73 / 0,75 | 24 / 41 | 0,13 / 0,15 |
| impression + Δr (info) | 1,0989 / 1,10 | 4 / 41 | 0,50 / 0,50 |

Rayons les plus serrés (libre 0,60 cm) : φ 226,69 – 228,94°, bas r 2,95 (limite : joue latérale), haut r 3,50 (limite :
silhouette). Déficit carbone + Δr sur φ 222,19 → 235,13° (24 rayons).

## 4. La peau extérieure du bras (point 5)

**Mesure.** Les nœuds cédés sont ceux de `bras.L` qu'une flexion de −1° à 145° porte dans la poche (poche de longueur
P, prolongée de la course d'extension de la lame 4 : 26 / 30 nœuds, **les mêmes** qu'avec la poche P seule). La coupe =
la poche portée dans le repère du bras à chaque degré ; ses points qui tombent dans une maille d'un nœud cédé sont la
matière que le bras perd. Chacun est replacé à la pose de référence (B3.L 17°) et lu sur le **champ de silhouette
Blender** (trilinéaire, pas radial 0,05 cm ; ≥ 0 dans le corps) : son minimum = la peau qui reste au-dessus de la coupe.
Champ élargi à φ 168,75 → 348,75° (`sil_large.py`) pour que **tous** les nœuds cédés soient lus (4 nœuds à φ 304 –
317° sortaient de la grille de la piste (a)) ; sur le recouvrement, écart avec la grille de la piste (a) : **0,000 cm**.

| pile | nœuds cédés (volume) | points de coupe lus | hors silhouette | **peau restante min** | nœud | suivants |
|---|---|---:|---:|---:|---|---|
| **contre la joue** | 26 (3,25 cm³) | 4 485 326 | 38 | **−0,010 cm** | h·(33, −9, 202) | 0,107 (32, −9, 202) ; 0,108 (32, −18, 204) ; 0,124 ; 0,142 |
| contre la peau | 30 (3,75 cm³) | 4 889 267 | 49 359 | **−0,162 cm** | h·(33, −9, 202) | −0,103 ; −0,092 ; −0,090 ; −0,071 |

**Verdict : non prouvée identique.** Avec la pile contre la joue (le placement retenu, dégagement 0,352), la coupe
**affleure** la peau du bras à un nœud (−0,010 cm, sous le pas du champ de 0,05 cm : ni prouvé intact, ni prouvé
ouvert) ; partout ailleurs il reste ≥ 0,107 cm. Pile contre la peau : la coupe **ouvre** la peau (0,162 cm). Contrôles
complémentaires : la silhouette publiée (bundle `3c121505…`) et `enveloppes.json` ne sont pas modifiés ; les 26 nœuds
restent dans la silhouette selon la règle du dépôt (`controle_silhouette`, 26 / 26), dont 22 avec leur maille
entière sous la peau, à 0,398 – 2,269 cm sous la peau en nœuds (pas h = 0,5 cm) ; 16 des 26 sont dans la couche de peau de `bras.L` (à une maille + 1 d'un nœud hors silhouette).
Une coque de bras au-dessus de ce nœud aurait 0 à 0,107 cm d'épaisseur : à dessiner, non chiffrée ici.

## 5. Joue, butée, charnière (point 6)

- `fr3d/articulations/b3_coude.py` : blob identique à `main` (`c735a7377e26…`) ; `controles_propres("L")` = [] ;
  `enveloppes.json` identique (`575210d2a76e…`).
- **Butées recalculées** depuis les pièces : flexion, contact fût d'avant-bras / pont à **145,00°** (jeu 0,0396 cm à
  144°) = paramètre 145° ; extension, contact bec / pont à **−1,00°** = paramètre.
- **Poche** (avec la course d'extension, 0,922 cm³) contre chaque pièce B3, à toute flexion −1° → 145° (pièces du
  bras) : joue latérale **0,352**, joue médiale 2,663, axe (charnière) **1,269**, pont **1,643**, bras de chape latéral
  1,282 / médial 3,182, fût du bras 2,281 ; pièces de l'avant-bras : tenon **0,401**, fût 0,788, bec 2,182 (> 0 : hors
  de la matière). Toutes ≥ 0,35 (2 m) côté bras : aucune matière B3 n'est retirée.

## 6. Ce qui reste inconnu

- **Δr au secteur 10** : 0,21 / 0,25 cm qui ne logent pas ; ni l'encoche ni les lames courtes ne les donnent.
- **Peau du bras au nœud h·(33, −9, 202)** : la coupe y affleure (−0,010 cm) ; trancher demande un champ plus fin que
  0,05 cm ou la coque du bras dessinée.
- Cases de la carte de `bras.L` touchées par les 26 nœuds : non recalculées (`enveloppes.json` non régénéré).
- Cinématique des lames (révolution autour de ω, lame k à (θ − 3°)·k/4) et jeux d'usage : hypothèses de la note
  hybride, non mesurées (éprouvette).

## 7. Méthode, contrôles, commandes

Grille Blender de la piste (a) réutilisée, **sans nouvelle passe** : `grille_s10.npz`, sha256 `b8a8a8e0…8522`, identique
à celui de `piste_a.json`. Une seule passe Blender dans cette session : `sil_large.py` (champ de silhouette élargi,
3,1 s), **1 processus BelowNormal**, registre `lots/sil_processus.json` du lanceur FR3DV2-36, `pid_encore_vivants_apres`
= [], aucun Blender vivant à la fin (`tasklist`). Cache de prep : celui de la piste (a) (copié, sha256 `b3621552…6597`).
`s10_commun.py` et `piste_a.py` : copies octet pour octet de la piste (a) (commit `9df8054`).

    python docs/FR3DV2-39-s10-a2-b-brutes/lancer.py --repo . --etape sil --sortie <out>        # <out>/cache = prep piste (a)
    python docs/FR3DV2-39-s10-a2-b-brutes/a2_b.py --grille <out>/grille_s10.npz --sortie docs/FR3DV2-39-s10-a2-b-brutes
    python docs/FR3DV2-39-s10-a2-b-brutes/peau_fine.py --grille <out>/grille_s10.npz --sil <out>/sil_large.npz --sortie docs/FR3DV2-39-s10-a2-b-brutes

Brutes : `a2_b.json` (règle, section, déficits, course degré par degré tous les 5°, nœuds cédés, poche / B3, peau en
nœuds, butées), `peau_fine.json` (peau restante par nœud cédé), `registre_sil.json`.
