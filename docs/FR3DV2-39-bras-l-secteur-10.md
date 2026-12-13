# FR3DV2-39 — libérer le secteur 10 de l'avant-bras en modifiant `bras.L` : la modification, sa mesure (14/12/2026)

Décision de Tony (rapportée par Pepper, 14/12/2026) : feu vert pour modifier `bras.L` afin de loger la poche de 2 cm au
secteur 10, côté avant-bras (déficit publié 0,42 – 1,10 cm sur 2 cm, cause `bras.L`).

**Base : `main` = `49600eb`** (merge-base de la branche `fr3dv2-39-bras-l-secteur-10` = `49600eb3c323`). Aucun
artefact publié n'est modifié (§ 5) : ni `enveloppes.json`, ni poids, seuils, butées, B5, partage 35/18, ratio,
abduction 43°, `segment_affinage`.

## 0. Réponse courte

**La poche de 2 cm ne loge pas au secteur 10 en modifiant `bras.L` dans ce que le feu vert couvre (son enveloppe), ni
en impression, ni en carbone.** Le blocage n'est pas où la note précédente le plaçait :

- sur la moitié proximale de la poche, **λ 0,90 → 2,05 cm (1,15 cm sur 2)**, ce qui occupe la place n'est pas
  l'enveloppe de `bras.L`, c'est son **ossature** : la **joue latérale de la chape du coude**
  (`FR2_sq_coude_joue_laterale.L`, B3, disque Ø 3,6 × 0,8 cm autour de l'axe de charnière). Elle est **dans** la bande de
  la poche à **tous** les angles de −1° à 145° (jusqu'à 0,40 cm dedans) : aucun retrait d'enveloppe n'y change rien ;
- sur la moitié distale, **λ 2,10 → 2,90 cm (0,80 cm)**, la limite est bien la règle de partage avec `bras.L`, et le
  retrait **libère la pleine profondeur** (1,10 cm, impression avec Δr) pour presque rien : **8 nœuds de `bras.L`
  (1,0 cm³ sur 506,5)** et une case de sa carte (t 1,0, secteur 14 : 1,20 → 0 cm).

0,80 cm de poche logeable, contre 2 cm inscrits (et 1,44 – 1,58 cm requis à n = 4) : **le retrait ne suffit pas.
Il n'est donc appliqué à aucun artefact publié** (consigne : ne rien appliquer au-delà de ce que la libération du
secteur 10 exige — ici elle n'est pas atteinte). Il est chiffré et prêt (`retrait_bras_s10.json`).

Ce qu'il faudrait de plus, **hors du feu vert** (c'est la géométrie de la charnière B3) : retirer **0,62 cm (carbone)
à 0,75 cm (impression + Δr)** de la joue latérale, qui en fait **0,8**, sur le secteur 10 — c'est-à-dire évider la
joue sur ce secteur. Pas fait, pas proposé comme acquis : à juger mécaniquement (la joue tient la goupille).

| question | réponse |
|---|---|
| ce qui a été retiré, où | rien d'appliqué ; retrait chiffré : bande (r_os ; r_os + 1,10] sur λ 0,90 → 2,90, φ 213,75 – 236,25°, côté avant-bras, balayée −1° → 145° ; coût `bras.L` 8 nœuds / 1,0 cm³ + case t 1,0 s14 1,20 → 0 |
| poche 10 logée ? | **non** (impression et carbone) |
| place avant → après (min sur φ) | λ 1,0 – 1,5 : 0 → 0 ; λ 1,75 : 0,15 → 0,20 ; λ 2,0 : 0,20 → 0,25 ; λ 2,25 / 2,5 / 2,75 : 0,30 / 0,40 / 0,65 → **1,10** (impression + Δr ; 0,45 / 0,75 / 0,85 pour carbone / impression / carbone + Δr) |
| longueur logée avant → après | impression + Δr : 0 → **0,80 cm** (λ 2,10 → 2,90) ; carbone : 0,35 → 0,80 cm |
| déficit résiduel | toute la profondeur (0,44 carbone, 0,73 impression ; 0,81 / 1,10 avec Δr) sur **λ 0,90 → 2,05, 1,15 cm de long** ; cause : joue latérale (ossature de `bras.L`) |
| flexion ≥ 135° | butée non touchée ; la part libérée reste à ≥ 2 m de l'os de `bras.L` aux 585 angles −1° → 145° (pas 0,25°), dont 135° → 145° ; la joue est dans la bande à 135 – 145° comme ailleurs (−0,24 à −0,35 cm) |
| Δr 4 / 5 / 13 | **inchangés : 3,22 / 2,66 / 2,12 cm** (rejoué sur la carte modifiée, aucune valeur de `marche` ne bouge) |

## 1. Ce qui a été mesuré, et avec quoi

Passe Blender (Blender 4.5.9, ≤ 8 processus BelowNormal, registre `lots/*_processus.json` du lanceur FR3DV2-36, aucun
PID vivant à la fin), code des enveloppes **inchangé** :

1. `fr3d/blender/enveloppes.py --mode prep` : champs de distance signée des 29 sites et de la silhouette (cache hors
   dépôt) ;
2. `docs/FR3DV2-39-bras-l-s10-brutes/mesure_s10.py --mode paire` : pour chacune des 10 paires de compression
   d'`avant_bras.L`, **les mêmes poses que l'artefact publié** (même niveau de production : 3 pour bassin, `bras.L`,
   cuisse, radius ; 0 pour les autres ; même test d'admissibilité, même projection — 59 poses pour le coude, 44 650 pour
   bassin et cuisse, comptes identiques à `enveloppes.json`), marge d_B − d_A minimale sur les nœuds d'une fenêtre autour
   du secteur 10 (secteurs 7 – 13, λ −4 → 10 cm) ;
3. `mesure_s10.py --mode analyse` : (a) la carte de l'avant-bras de la fenêtre refaite avec la fonction `carte()`
   inchangée et **comparée à la carte publiée** ; (b) le retrait Z ; (c) la place sur l'empreinte de la poche avant /
   après ; (d) Z balayé de −1° à 145° (pas 0,25°, 585 poses) dans le repère du bras : nœuds du gabarit publié de `bras.L`
   et cases de sa carte publiée que le retrait entame ; (e) dégagement de Z à l'**os** de `bras.L`, angle par angle ;
4. `pieces_s10.py` : quelle pièce de l'ossature de `bras.L` est sous 2 m de Z, à quels angles, de combien ;
5. `retrait.py` (sans Blender) : le retrait retenu écrit dans `retrait_bras_s10.json`, puis appliqué à une **copie**
   d'`enveloppes.json` sur laquelle `deficit.py` et `chiffre_s10.py` (inchangés) sont rejoués : tout chiffre de
   `deficit.json` qui bouge est listé (`blast_radius.json`).

**Reproduction** (contrôle de la méthode) : les cases du secteur 10 (t −0,1 → 0,3) sont redonnées **exactement**
(0 / 0,40 cm, cause `bras.L`, aux t 0,0 / 0,1) ; sur les 25 cases de la fenêtre, deux s'écartent : t 0,1 secteur 12
(0,15 publié → 0,30) et t 0,4 secteur 8 (0 → 0,30, cause bassin). Ni l'une ni l'autre n'est sur la poche.

**Règle du retrait** (la seule chose changée, et seulement dans Z) : un point de Z appartient à l'avant-bras s'il reste à
**2 m = 0,35 cm au moins de l'os de `bras.L`** à toute flexion de −1° à 145° (au lieu de d_bras − d_avant-bras ≥ 0,35) ;
`bras.L` perd tout nœud ou point de carte que la flexion amène dans Z. Le seuil 2 m n'est pas changé, il est appliqué à
l'os au lieu de la bissectrice. Toutes les autres paires (bassin, cuisse, radius, …) gardent leur marge et leur seuil.

**Z** : sur l'empreinte de la poche (λ 0,90 → 2,90 cm le long de l'axe de l'avant-bras, φ 213,75° → 236,25°, rayons
tous les 0,05 cm × 0,5625°, 1 681 rayons), la bande radiale (r_os ; r_os + p] au-dessus du dernier échantillon d'os du
rayon (comme la carte), dans la silhouette à la pose de référence ; p = profondeur requise arrondie **au-dessus** au pas
0,05 cm de la carte (1,0989 → 1,10).

## 2. La modification de `bras.L` : trois formes chiffrées, la moins invasive retenue

Même profondeur (impression + Δr, 1,10 cm), même empreinte, trois formes de Z :

| forme | ce qui est pris | nœuds `bras.L` retirés (volume) | cases de carte `bras.L` | place libérée sur la poche | longueur logée |
|---|---|---:|---|---|---:|
| **conforme** (retenue) | bande (r_os ; r_os + 1,10] sur chaque rayon | **8 (1,0 cm³)** | t 1,0 s14 : 1,20 → 0 | 1,10 sur λ 2,10 → 2,90 | **0,80 cm** |
| cylindre | tout jusqu'au rayon constant R* = 2,85 cm | 33 (4,1 cm³) | idem | 2,10 sur λ 2,10 → 2,90 | 0,80 cm |
| jusqu'à la peau | tout le coin du secteur jusqu'à la silhouette | 76 (9,5 cm³) | idem | 2,95 – 3,0 sur λ 2,10 → 2,90 | 0,80 cm |

Les trois libèrent **la même longueur**, parce que la longueur est bornée par la joue, pas par l'enveloppe : la forme
conforme est retenue (4 à 9 fois moins de `bras.L` pour le même résultat). Par scénario, forme conforme :

| scénario (profondeur, arrondie au pas 0,05) | nœuds `bras.L` | case t 1,0 s14 | case avant-bras t 0,1 s10 | longueur logée |
|---|---:|---|---|---:|
| carbone (0,44 → 0,45) | 0 | inchangée (1,20) | 0,40 → 0,45 | 0,80 cm |
| impression (0,73 → 0,75) | 0 | 1,20 → 0 | 0,40 → 0,75 | 0,80 cm |
| carbone + Δr (0,81 → 0,85) | 1 (0,125 cm³) | 1,20 → 0 | 0,40 → 0,85 | 0,80 cm |
| impression + Δr (1,0989 → 1,10) | 8 (1,0 cm³) | 1,20 → 0 | 0,40 → 1,10 | 0,80 cm |

Où la flexion amène la bande dans `bras.L` : la case t 1,0 secteur 14 (latéral-avant du bout du bras, aujourd'hui
1,20 cm limitée par la silhouette) est atteinte à partir de **116,5°** ; les 8 nœuds retirés (gabarit publié, nœuds
h·(31 – 32, −17 → −10, 200 – 204)) sont atteints à des angles dont les cinq plus petits sont 1° ; 3,75° ; 20,5° ; 25° ;
33,75° (`angle_premier_contact_deg`, liste tronquée à cinq valeurs).

## 3. Le secteur 10 après modification (côté avant-bras)

Sur les 1 681 rayons de l'empreinte (aucun hors ossature), place disponible = épaisseur mesurée comme la carte (course
continue depuis l'os, échantillons 0,05 cm), **minimum sur φ** à chaque λ :

| λ (cm) | 1,0 | 1,25 | 1,5 | 1,75 | 2,0 | 2,25 | 2,5 | 2,75 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| avant | 0 | 0 | 0 | 0,15 | 0,20 | 0,30 | 0,40 | 0,65 |
| après, impression + Δr | 0 | 0 | 0 | 0,20 | 0,25 | **1,10** | **1,10** | **1,10** |
| après, carbone | 0 | 0 | 0 | 0,20 | 0,25 | **0,45** | **0,45** | **0,65** |

- **Rayons logés** (place ≥ profondeur) : 843 / 1 681 après, contre 0 avant (impression + Δr) ; les 838 autres sont
  tous arrêtés par **l'os de `bras.L`** (dégagement < 2 m), aucun par la fin du retrait, la silhouette ou une autre paire.
- **Déficit résiduel** : la profondeur entière (place 0 à 0,25 cm) sur λ 0,90 → 2,05 — impression 0,73 (1,10 avec Δr),
  carbone 0,44 (0,81 avec Δr) ; c'est la **même** valeur qu'avant le retrait : il n'y touche pas.
- **Lecture de la carte publiée, à ne pas suivre ici** : à l'échelle des cases (stations t 0,0 / 0,1), la case t 0,1
  passe de 0,40 à 1,10 et `deficit.py` rejoué dirait qu'il ne reste qu'un déficit de 0,24 cm de long (la case t 0,0).
  C'est faux à la résolution de la mesure : la case t 0,1 couvre λ 1,14 → 2,90 et son rayon central (λ 2,28) tombe
  justement dans la partie libérée ; mesuré tous les 0,05 cm, la part bloquée fait **1,15 cm**. La lecture prudente
  (encadrement) reste, elle, 0,42 – 1,10 cm sur 2 cm.

**La pièce** (`pieces_s10.py`, distance exacte à chaque pièce de `bras.L`, signe par le champ du site) : sur 14 pièces de
`bras.L`, **une seule** passe sous 2 m de la bande, la joue latérale, aux **585 angles sur 585** ; λ 0,90 → 2,00 (carbone)
/ 2,05 (impression + Δr), sur tout le secteur (φ 213,75 → 236,25°), dès 0,05 cm au-dessus de l'os de l'avant-bras ; au
plus profond **−0,27 cm** (carbone) / **−0,395 cm** (impression + Δr) — la joue est dans la bande. La joue est un disque
centré sur l'axe de charnière (rayon 1,8 = rayon du tenon) : la flexion la fait tourner sur elle-même, d'où une
pénétration à peu près constante sur le balayage (−0,18 à −0,35 cm selon l'angle). Pour la dégager de 2 m il faudrait
en retirer **0,62 / 0,75 cm** sur 0,8 d'épaisseur : c'est une modification de la charnière B3, pas de l'enveloppe.

## 4. La flexion ≥ 135°

La butée n'est pas modifiée (`B3.L.flexion` 145°, `enveloppes.json`/`ddl` inchangés). Ce qui est vérifié, sur le modèle
modifié (Z ajouté à l'avant-bras, retiré de `bras.L`) :

- **la part libérée** (λ 2,10 → 2,90) appartient à l'avant-bras seulement là où elle reste à ≥ 2 m (0,35 cm) de l'os de
  `bras.L` à **chacun des 585 angles** −1° → 145° (pas 0,25°), donc aussi de 135° à 145° : la règle le garantit point par
  point (`mesure_s10.py`, `clearance()` sur la grille de flexion) ;
- **l'enveloppe de `bras.L`** perd tout ce que la bande balaie sur −1° → 145° : les deux enveloppes restent disjointes à
  toute flexion jusqu'à la butée ;
- **la part bloquée** l'est à 135 – 145° comme ailleurs : minimum du champ de l'os de `bras.L` sur la bande **−0,24 à
  −0,28 cm** (carbone), **−0,35 cm** (impression + Δr) entre 135° et 145° (`degagement_os_bras.par_angle_tous_les_5deg`
  de `mesure_s10.json`, `champ_os_bras_min_par_angle_5deg` de `pieces_s10.json`).

Le balayage existant de la paire coude (59 poses, jusqu'à 145°) est celui qui donne les marges ; le dégagement est en plus
mesuré au pas de 0,25°.

## 5. Blast radius, chiffré

**Rien de publié ne bouge** : ni `fr3d/articulations/enveloppes.json`, ni les zones sous-couche, ni `deficit.json` /
`chiffre_s10.json` publiés. Ce qui bougerait **si** le retrait conforme (impression + Δr) était appliqué :

| où | avant | après | cause |
|---|---|---|---|
| `bras.L`, gabarit | 4 052 nœuds, 506,5 cm³ | − 8 nœuds, **505,5 cm³** | balayage de la bande (§ 2) |
| `bras.L`, carte t 1,0 s14 (latéral-avant) | 1,20 (silhouette) | **0** (retrait s10) | bande atteinte à 116,5° |
| `bras.L`, autres cases (239) | — | inchangées | — |
| `avant_bras.L`, gabarit | 1 100 nœuds, 137,5 cm³ | + 3 nœuds (+ 0,375 cm³) | bande dégagée |
| `avant_bras.L`, carte t 0,1 s10 | 0,40 (`bras.L`) | 1,10 | voir § 3 : rayon central dans la part libérée |
| `avant_bras.L`, autres cases de la fenêtre (24) | — | inchangées | — |
| `deficit.json` | — | **50 valeurs** bougent, toutes sous `poche/10` et `option_a/10` (cellule t 0,1) | la case t 0,1 |
| `chiffre_s10.json` | — | 20 valeurs (cellule t 0,1) ; son contrôle `check_matches_deficit_note` passe à faux, c'est attendu | idem |
| **marche Δr 4 / 5 / 13** | 3,22 / 2,66 / 2,12 (Δr seul, meilleur côté lisible) ; 3,62 / 2,91 / — côté avant-bras | **identiques** | aucune case lue par la marche ne bouge |
| poche 11 / 12, option b | — | identiques | idem |
| zones sous-couche (`zones_sous_couche.py` lit les gabarits de `bras.L` et `avant_bras.L`) | — | non recalculées ; bougeraient de ces 8 / 3 nœuds | gabarits |

(Les volumes et nœuds sont ceux du gabarit **publié** ; le gain de l'avant-bras ne compte que les nœuds du gabarit hors
publication, dans Z et dégagés.) Détail : `blast_radius.json` (rejoué sur une copie d'`enveloppes.json`, `deficit.py`
« avant » redonnant exactement le `deficit.json` publié).

## 6. Ce qui reste ouvert, dit et pas estimé

- **La joue latérale** : la libérer est une décision de charnière (B3), hors de ce feu vert. Chiffre : 0,62 – 0,75 cm à
  retirer sur 0,8, secteur 10, λ 0,9 → 2,05 de l'axe de l'avant-bras. Aucune tenue mécanique n'est évaluée ici.
- **Pas d'application** : si Tony veut quand même le retrait conforme (pour d'autres raisons que la poche de 2 cm), il
  faut l'écrire dans la règle d'`enveloppes.py` et régénérer `enveloppes.json` (dernier passage 5 230 – 6 550 s à 13 – 14
  processus) ; `retrait_bras_s10.json` donne les nœuds et cases attendus pour le recouper.
- Reproduction de la carte : deux cases de la fenêtre hors poche s'écartent de 0,15 et 0,30 cm du publié (t 0,1 s12,
  t 0,4 s8) ; cause non cherchée (aucune n'est lue par la poche ni par la marche).
- `pieces_s10.py` a tourné avec la bande non arrondie au pas 0,05 (0,44 / 1,0989 au lieu de 0,45 / 1,10) : la pièce et
  les angles n'en dépendent pas, le « à retirer » est donné à ± 0,05.
- Le registre des paires (`registre_paires.json`) ne garde que le second lancement (8 paires) ; le premier (coude, radius,
  2 processus, 2,2 s) a été réécrit par le second — les résultats des deux sont dans le cache.

## 7. Commandes

    python docs/FR3DV2-39-bras-l-s10-brutes/lancer.py --etape prep   --sortie <out> --refs C:/Sessions/_refs/fr3dv2-dummy13 --bundle <human_base_meshes_bundle.blend>
    python docs/FR3DV2-39-bras-l-s10-brutes/lancer.py --etape mesure --sortie <out> --cles "avant_bras.L / bras.L" "avant_bras.L / radius.L" "avant_bras.L / bassin" "avant_bras.L / cuisse.L" "avant_bras.L / carpe.L" "avant_bras.L / doigts.L" "avant_bras.L / lombaire_1" "avant_bras.L / lombaire_2" "avant_bras.L / lombaire_3" "avant_bras.L / main.L"
    python docs/FR3DV2-39-bras-l-s10-brutes/lancer.py --etape mesure --sortie <out>
    python docs/FR3DV2-39-bras-l-s10-brutes/lancer.py --etape pieces --sortie <out> --refs … --bundle …
    python docs/FR3DV2-39-bras-l-s10-brutes/retrait.py <out>/mesure_s10.json <scratch>
    python docs/FR3DV2-39-bras-l-s10-brutes/resume.py <out>

Durées : prep 115 s, paires 144 s (8 processus), analyse 377 s, pièces 349 s ; au plus 8 Blender à la fois, tous
BelowNormal, aucun PID vivant après chaque étape (registres `registre_*.json`).
