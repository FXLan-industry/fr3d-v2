# FR3DV2-39 — chiffrage papier de trois architectures de couverture du coude (13/12/2026)

> **Recadrage du 14/12/2026** (avatar numérique, matériaux simulés) : la tenue en fatigue du soufflet et la limite d'allongement ε de la peau ne sont plus des critères. Seuils en vigueur : `FR3DV2-39-seuils-reference.md`. Le texte ci-dessous est conservé tel quel.

Demande de Pepper du 13/12/2026, après la clôture de la piste peau continue (`FR3DV2-39-chair-deformable-a1.md` § 6).
**Sur papier : 0 Blender, aucune nouvelle méthode de déformation, rien de modifié** (poids, seuils, butées, enveloppes
publiées, artefacts). **Aucun choix d'architecture ici** : c'est à Pepper d'arbitrer et à Tony de décider.

## 0. Ce qui est calculé, et avec quoi

- **Une seule grandeur géométrique**, mesurée sans Blender : la distance `d(θ)` entre les deux **bords de coque**
  d'un secteur, de −1° à 145° au pas de 1°.
  - Bord de coque : la peau rigide au bord de la bande publiée. Côté bras, `w` = 0 à λ ≈ λ⁻ ; côté avant-bras, `w` = 1 à
    λ ≈ λ⁺ (bande du pilote, `chair_deformable_coude.json`).
  - Pour chaque secteur : 1 à 8 lignes, appariées en φ dans le cœur du secteur (± 5,6°), sur la peau extérieure.
  - Tout ce qui couvre la bande (le pli antérieur comme la fente des secteurs 4 à 13), lames, soufflet ou peau, doit
    franchir cette distance.
- **Entrées, en lecture seule** :
  - le cache de la passe A1 : peau de U au repos (17°), poids et secteurs du pilote ;
  - la cinématique publiée, par les modules numpy du dépôt (`ce.Cinematique`, `cd.coordonnees`).
- **Contrôles** :
  - secteurs recalculés = secteurs du cache sur **100 %** des 31 423 sommets ;
  - le bras ne bouge pas en flexion (écart 2·10⁻¹⁵) ;
  - l'axe de charnière tiré de la cinématique fait **86,25°** avec l'axe de l'avant-bras et passe par son centre P0
    (5·10⁻⁵ cm) — c'est l'axe déjà trouvé au chiffrage A/B/C.
- **Épaisseur que les enveloppes publiées autorisent** : `fr3d/articulations/epaisseurs_vue.md` (vue générée de
  `enveloppes.json`), épaisseur disponible au-dessus de l'ossature, marge déduite.
  - Pour chaque secteur, on prend deux valeurs : la ligne t = 0,1 d'`avant_bras.L` (2,3 cm sous le coude) et la ligne
    t = 1,0 de `bras.L` (au coude).
- **Hypothèses d'impression** : ce sont les valeurs du dépôt, pas des mesures.
  - paroi de lame **t = 0,10 cm** (`charniere_compacte.paroi_joue`) ;
  - jeu **g = 0,03 cm** (`jeu_minimal_cm`, `jeu_radial` des charnières).
- Scripts et sorties brutes : `docs/FR3DV2-39-chiffrage-architectures-brutes/`
  - `chiffrage.py` → `chiffrage.json` ;
  - `derive.py` → `derive.json`.
  - Les chemins y sont ceux de la session : ils lisent le cache A1, hors dépôt.

### Les distances bord à bord, par secteur (cm, médiane des lignes)

| secteur | bande publiée W | d à 17° (réf.) | d à −1° | d à 145° | d min (angle) | d max (angle) | max/min, pire ligne |
|---:|---:|---:|---:|---:|---|---|---:|
| 0 avant (pli) | 20,53 | 23,01 | 24,60 | 9,91 | 9,63 (134°) | 24,60 (−1°) | 2,66 |
| 1 avant (pli) | 10,31 | 11,08 | 11,70 | 1,92 | 1,92 (145°) | 11,70 (−1°) | 6,10 |
| 2 avant-médial (pli) | 20,58 | 20,86 | 21,50 | 6,41 | 6,41 (145°) | 21,50 (−1°) | 3,45 |
| 3 médial-avant (pli) | 23,89 | — | — | — | non échantillonné : aucun sommet rigide au bord λ⁻ = −12,67 dans le cœur du secteur | | |
| 4 médial | 3,34 | 3,63 | 3,68 | 5,84 | 3,62 (14°) | 5,84 (145°) | 1,61 |
| 5 médial-arrière | 2,62 | 3,07 | 2,91 | 6,71 | 2,91 (−1°) | 6,71 (145°) | 2,31 |
| 6 arrière-médial | 8,29 | 8,61 | 8,02 | 6,77 | 6,77 (145°) | 9,24 (63°) | 1,39 |
| 7 arrière | 7,37 | 7,76 | 6,91 | 7,73 | 6,91 (−1°) | 9,13 (81°) | 1,32 |
| 8 arrière | 4,12 | 4,63 | 3,64 | 7,75 | 3,64 (−1°) | 7,84 (127°) | 2,15 |
| 9 arrière | 8,86 | 9,15 | 8,17 | 9,12 | 8,17 (−1°) | 10,73 (81°) | 1,32 |
| **10** arrière-latéral | **0,61** | 0,72 | 0,41 | 4,78 | **0,40 (0°)** | 4,78 (145°) | **13,26** |
| **11** latéral-arrière | **0,96** | 1,29 | 1,47 | 7,92 | 1,20 (11°) | 7,92 (145°) | **8,55** |
| **12** latéral | **0,84** | 1,15 | 1,62 | 7,44 | 1,15 (17°) | 7,44 (145°) | **7,85** |
| **13** latéral-avant | 2,79 | 4,06 | 4,93 | 10,10 | 3,64 (34°) | 10,10 (145°) | 2,92 |
| 14 avant-latéral (pli) | 14,74 | 16,09 | 17,08 | 5,34 | 5,31 (141°) | 17,08 (−1°) | 3,36 |
| 15 avant (pli) | 16,77 | 17,77 | 18,93 | 4,31 | 4,28 (142°) | 18,93 (−1°) | 4,92 |

**Contrôle croisé avec A1.** Course rigide `d max − d min`, pire ligne : **4,60 / 7,16 / 6,60 cm** aux secteurs
10 / 11 / 12. A1 avait mesuré une course totale des volets de 4,04 / 6,32 / 6,81 cm (§ 3, glissement sur la ligne de
coupe). L'écart est de −12 % à +3 % : ces deux mesures disent la même chose.

**Lecture.** Le coude a deux régimes.
- **Au pli antérieur** (14, 15, 0, 1, 2) : la distance bord à bord **se divise par 2,7 à 6** entre −1° et 145°. Il
  faut donc couvrir un pli qui se ferme.
- **Au latéral et au postéro-latéral** (10, 11, 12) : la distance bord à bord **se multiplie par 8 à 13**, à partir de
  0,4 à 1,2 cm. Il faut donc couvrir une fente qui s'ouvre de 4 à 7 cm.

## a. Plaques rigides emboîtées, lames télescopiques

Des lames rigides glissent l'une sous l'autre entre la coque du bras et celle de l'avant-bras, sans peau dans la bande.
**Elles ne couvrent pas le pli antérieur** (voir « Angle utile de a ») : leur zone est celle des secteurs 4 à 13.
Elles ne peuvent glisser sans se coincer que si leurs surfaces sont **coaxiales à l'axe de charnière**, c'est-à-dire
des surfaces de révolution autour de ω.

### Nombre de lames pour 145° — le calcul

On pose n lames de longueur L, avec un recouvrement minimal o à chacune des n + 1 jonctions (coque / lame / … / coque).
- **Déployées** (écart `d max`), elles couvrent : `n·L − (n + 1)·o ≥ d max`.
- **Rentrées** (écart `d min`), elles doivent tenir entre les deux coques : `L ≤ d min + 2p`, où p est la longueur
  qu'une lame peut cacher **sous** chaque coque.

D'où **n ≥ (d max + o) / (d min + 2p − o)**. Le calcul est fait ligne par ligne, on garde la pire, de −1° à 145°.

| secteur | d min / d max (pire ligne) | **n, o = 0,1 cm, sans poche (p = 0)** | n, o = 0,2 cm, p = 0 | **n, o = 0,1 cm, poche p = 1 cm sous chaque coque** |
|---:|---|---:|---:|---:|
| 0 | 9,04 / 28,08 | 3 | 3 | 3 |
| 1 | 1,92 / 11,70 | 7 | 7 | 4 |
| 2 | 6,15 / 21,97 | 4 | 4 | 3 |
| 4 | 3,62 / 5,84 | 2 | 2 | 2 |
| 5 | 2,91 / 6,71 | 3 | 3 | 2 |
| 6 – 9 | 3,64 – 8,07 / 7,84 – 11,01 | 2 – 3 | 2 – 3 | 2 |
| **10** | **0,38** / 4,98 | **19** | **30** | **3** |
| **11** | 0,92 / 8,08 | **10** | 12 | 3 |
| **12** | 0,96 / 7,56 | **9** | 11 | 3 |
| 13 | 3,38 / 10,69 | 4 | 4 | 2 |
| 14 | 5,07 / 17,20 | 4 | 4 | 3 |
| 15 | 3,85 / 19,01 | 6 | 6 | 4 |

Toutes les lames tournent autour du même axe. Un jeu d'anneaux de lames a donc **le même n sur tout le tour** :
- **19 lames** (o = 0,1 cm) ou **30** (o = 0,2 cm) dans la bande publiée. Le secteur 10 l'impose : à 0° d'extension,
  ses deux coques ne sont qu'à 0,38 cm l'une de l'autre.
- **4 lames** si chaque lame peut se cacher sur 1 cm sous chaque coque.

**Les deux chiffres de poche de ce document (précision du 14/12/2026).** « 1 cm sous chaque coque » (ici) et « 2 cm sous
la coque du bras » (plus bas) sont **la même poche totale**, 2p = 2 cm, et donnent le même n : la formule ne voit que la
somme des longueurs cachées des deux côtés. Le premier est l'hypothèse symétrique qui sert à **compter les lames** ; le
second est la **seule répartition possible** une fois l'épaisseur regardée (côté avant-bras, 0,15 – 0,40 cm ne logent pas
l'empilement), et c'est elle qui sert à **tenir 145°**. Les deux sont donc vrais. Ce sont des **longueurs** (le long du
glissement, sous la coque), pas des épaisseurs : « 2 cm » ne se compare pas aux 0,95 cm d'épaisseur du secteur 10 ; ce qui
s'y compare, c'est l'épaisseur de l'empilement, sur toute la longueur de la poche. Le chiffrage secteur par secteur de la
poche (longueur nécessaire, épaisseur, où ça ne rentre pas) est dans `docs/FR3DV2-39-bord-lisse-hybride.md` § 2.

### Recouvrement par lame (en partant de 1,66 / 0,77 / 0,28 cm)

A1 a mesuré le recouvrement à prévoir au repos pour **une seule** jonction : 1,658 / 0,772 / 0,278 cm aux secteurs
10 / 11 / 12. Il a mesuré aussi le glissement sous la coque voisine : 2,385 / 5,550 / 6,527 cm. Avec n lames, la
course se partage entre n + 1 jonctions, si une liaison répartit la rotation de façon égale (à prévoir, hors calcul).
- **Recouvrement au repos par jonction** = `s⁺ / (n + 1) + o`.
  - n = 3 : **0,51 / 0,29 / 0,17 cm** ;
  - n = 19 : 0,18 / 0,14 / 0,11 cm. Le minimum o l'emporte.
- **Glissement par jonction, n = 3** :
  - d'après A1 : 0,60 / 1,39 / 1,63 cm ;
  - d'après la course rigide, `(d max − d min)/4` : 1,15 / 1,79 / 1,65 cm.

  Chaque lame doit donc mesurer au moins ce glissement + 2·o, soit ≈ 1,4 – 2,0 cm de long.

### Jeu minimal, et ce qui le fixe

- **Tolérance d'impression : g = 0,03 cm** entre deux lames. C'est le jeu radial des charnières du dépôt, et c'est lui
  qui fixe le pas entre deux lames, t + g = 0,13 cm.
- **Rayon de courbure : c'est la vraie contrainte.** Des lames coaxiales à ω ont un rayon constant dans le sens du
  glissement. Or les deux bords de coque d'un même secteur ne sont pas à la même distance de l'axe. Écart Δr :
  - **0,37 / 1,17 / 1,13 cm** aux secteurs 10 / 11 / 12 ;
  - 0,2 – 1,3 cm aux secteurs 6 à 9 ;
  - 2,9 – 3,6 cm aux secteurs 4, 5 et 13 ;
  - **1,7 – 9,5 cm au pli** (14, 15, 0, 1, 2).

  Les lames doivent rattraper Δr par une marche, ou s'écarter de la silhouette de Δr. **Au pli, des lames coaxiales à
  la charnière ne suivent pas la silhouette** : elles s'en écartent de plusieurs centimètres.

### Épaisseur totale de l'empilement (secteurs 4 à 13 ; le pli pour mémoire)

Quand les lames sont rentrées, elles s'empilent : `n·t + (n − 1)·g`, plus Δr.

| | n = 3 | n = 4 | n = 19 | n = 30 |
|---|---:|---:|---:|---:|
| empilement (cm) | 0,36 | 0,49 | 2,44 | 3,87 |

Ce que les enveloppes publiées autorisent (`epaisseurs_vue.md`), avant-bras t = 0,1 / bras t = 1,0 :
- secteurs 10 / 11 / 12 : **0,40 / 0,95**, **0,25 / 1,95**, **0,15 / 2,90** cm ;
- pli 0, 1, 15 : **0 / 0** ; 14 : 0 / 1,20 ; 2 : 0 / 0,45 ;
- secteurs 6 à 9, côté avant-bras : 0,55 – 1,55.

Conséquences :
- **Sans poche**, le secteur 10 ne loge que **7 lames**, et seulement en prenant la valeur la plus large (0,95 cm,
  côté bras). Côté avant-bras (0,40 cm), il n'en loge que 3.
- Avec 7 lames, le secteur 10 tient de −1° à **35°**. Il tiendrait jusqu'à 94° en flexion si l'on renonçait à
  l'extension sous 17°.
- **Avec poche** (4 lames, 0,49 cm d'empilement sur ≈ 1 cm), il faut creuser l'enveloppe. Côté avant-bras, les
  0,15 – 0,40 cm disponibles ne suffisent pas ; côté bras, 0,95 – 2,90 cm suffisent. La poche ne peut donc être que sous
  la coque du bras : 2 cm d'un seul côté, ce qui revient au même dans la formule (2p = 2).

**Angle utile de a**
- **35°** avec les enveloppes telles quelles. C'est le secteur 10, dans 0,95 cm d'épaisseur, de −1° à 35°.
- **145°** sur les secteurs 4 à 13, avec 3 à 4 lames et une poche de 2 cm sous la coque du bras.
- **Au pli antérieur** : rien, sur papier, quel que soit n. L'épaisseur disponible y est nulle et Δr y atteint 1,7 à
  9,5 cm.

## b. Soufflet souple limité au pli antérieur

Un soufflet seulement dans les secteurs du pli (14, 15, 0, 1, 2 ; le 3 n'est pas échantillonné), tendu entre les
coques rigides du bras et de l'avant-bras, aux bords de la bande publiée.

### Longueur de soufflet nécessaire entre −1° et 145°

C'est la distance bord à bord (corde) dans chaque secteur.

| secteur | longueur à −1° | longueur à 145° | **max / min (pire ligne)** | **compression** 1 − min/max | plis possibles (pas comprimé 2t + g = 0,23 cm) | profondeur de pli minimale |
|---:|---:|---:|---|---:|---:|---:|
| 14 | 17,08 | 5,34 | 17,20 / 5,07 | **70,5 %** | 22 | 0,43 cm |
| 15 | 18,93 | 4,31 | 19,01 / 3,85 | **79,7 %** | 16 | 0,66 cm |
| 0 | 24,60 | 9,91 | 28,08 / 9,04 | **67,8 %** | 39 | 0,40 cm |
| 1 | 11,70 | 1,92 | 11,70 / 1,92 | **83,6 %** | 8 | 0,81 cm |
| 2 | 21,50 | 6,41 | 21,97 / 6,15 | **72,0 %** | 26 | 0,47 cm |

**Longueur à couvrir : 11,7 à 28,1 cm déployée, 1,9 à 9,9 cm comprimée. Compression à 145° : 68 à 84 %.**

### Ce que ça suppose comme matériau ou comme géométrie

Une peau lisse ne se comprime pas de 70 – 84 % : il faut un **accordéon**.
- **Nombre de plis** : avec une paroi de 0,1 cm, un pli comprimé occupe au moins 0,23 cm. Le secteur 1 n'en loge donc
  que **8** dans ses 1,92 cm à 145°.
- **Profondeur de pli** : pour couvrir 11,7 cm déployé avec des flancs ouverts à 90 % au plus, chaque pli doit avoir
  **≥ 0,81 cm** de profondeur. C'est 0,40 – 0,66 cm dans les autres secteurs.
- **Matériau** : un élastomère imprimable (TPU, silicone) qui encaisse 70 – 84 % de compression **en flexion de
  paroi**, sans s'étirer. Sa tenue en fatigue sur ce cycle est **inconnue**.
- **Où les plis comprimés se rangent** : dans le creux entre les deux coques.
  - Distance minimale entre la peau rigide du bras et celle de l'avant-bras, secteurs du pli, dans la zone des bandes :
    **2,33 cm à 135°, 0,985 cm à 145°** (secteurs 14 – 15, à λ ≈ −9,2 et +11,3 cm).
  - Des plis de 0,40 – 0,81 cm y tiennent jusqu'à 145°, **de justesse** pour le secteur 1 (0,81 contre 0,985).

### Ce que ça implique pour la coque

- **Où le soufflet s'arrête.**
  - Le long du membre : aux bords de bande publiés, λ⁻ = −12,67 à −4,16 cm côté bras et λ⁺ = 6,15 à 8,58 cm côté
    avant-bras.
  - Sur les côtés : contre les secteurs 13 (latéral-avant) et 3 – 4 (médial). C'est là que l'axe de charnière sort de
    la peau (secteurs 4 et 12) : les parois latérales du soufflet y **cisaillent** au lieu de se comprimer.
- **Raccord sans marche** : il faudrait loger l'épaisseur du soufflet (paroi + pli, 0,4 – 0,8 cm) dans le bord de la
  coque. Or l'épaisseur disponible y est **nulle** :
  - 0 cm aux secteurs 0, 1, 15, des deux côtés ;
  - 0 cm côté avant-bras aux secteurs 14 et 2.

  **Sans toucher aux enveloppes, le raccord fait une marche de 0,4 – 0,8 cm.** Sans marche, il faut un bord de coque
  en retrait, donc une enveloppe modifiée.
- **Le soufflet ne couvre que le pli.** Aux secteurs 10 – 13, les coques laissent une fente qui s'ouvre jusqu'à
  **4,8 / 7,9 / 7,4 / 10,1 cm** à 145°. Aux secteurs 4 – 5, elle va de 3,6 à 6,7 cm. b ne couvre le coude entier que
  complété par autre chose sur ces secteurs.

**Angle utile de b** : **145°** au pli, géométriquement : le creux à 145° (0,985 cm) est plus large que le pli le
plus profond (0,81 cm). Le coude entier n'est pas couvert : les secteurs 4, 5 et 10 à 13 sont ouverts dès que l'on
quitte la référence.

## c. Joint rigide / souple (« CL ») déplacé

**Lecture de la consigne** (dite) : le joint CL est la limite où la peau souple s'accroche à la coque rigide de
l'avant-bras, `λ⁺(φ)`. C'est la « pince rigide » du § 5 d'A1. On la déplace secteur par secteur, le bord du bras restant
fixe.

**Critère** : la porte 2 interdit tout repli. Une peau continue ne doit donc **jamais se détendre**.
- Elle est posée tendue à son écart le plus court, puis s'allonge jusqu'au plus long.
- Allongement demandé = `d max / d min − 1`, sur −1° → 135°, pire ligne.
- L'allongement admissible ε d'un matériau de peau est **inconnu**. Les deux valeurs testées, 50 % et 100 %, sont des
  hypothèses.

| secteur | λ⁺ publié | max/min avec λ⁺ publié | **λ⁺ pour ε = 100 %** (distance à l'axe de charnière) | λ⁺ pour ε = 50 % | angle atteint avec ε = 100 %, joint au mieux sous le plafond distal (11,39 cm) |
|---:|---:|---:|---|---|---|
| **10** | 0,90 | 12,9 | **5,4 cm** (+ 4,5 ; à 5,9 cm de l'axe) | 8,9 cm (à 9,2 cm) | 135° |
| **11** | 4,77 | 8,2 | **10,8 cm** (+ 6,0 ; à 10,6 cm) | 17,8 cm, **au-delà du plafond** | 135° (76° avec ε = 50 %) |
| **12** | 4,90 | 7,5 | **10,4 cm** (+ 5,5 ; à 10,0 cm) | 15,9 cm, **au-delà du plafond** | 135° (88° avec ε = 50 %) |
| **13** (la pince d'A1) | −3,56 | 2,8 | **−2,1 cm** (+ 1,5 ; à 3,0 cm) ; optimum **≈ 0** (+ 3,5 cm), max/min 1,25 | −0,6 cm (à 2,1 cm) | 135° |
| 6, 9 | 3,57 ; 3,64 | 1,29 ; 1,32 | déjà tenu | déjà tenu | 135° |
| **0** (pli) | 7,86 | **2,65** | **jamais** : max/min croît quand on descend le joint (jusqu'à 8,8) | jamais | **97°** |
| **2** (pli) | 8,58 | **2,93** | jamais sous le plafond ; 2,34 au poignet (22,6 cm) | jamais | **109°** |
| **14** (pli) | 6,32 | **3,27** | jamais ; 2,51 au poignet | jamais | **94°** |
| **15** (pli) | 7,51 | **4,59** | jamais ; 2,82 au poignet | jamais | **90°** |

Non échantillonnés : 1, 3, 4, 5, 7, 8. Aux positions testées, le cœur de ces secteurs n'a pas de sommet rigide à moins
de 0,25 cm du bord.

### Démonstration d'impossibilité au pli antérieur

Au pli, `d max / d min` reste **≥ 2,65** (secteur 0) à **4,59** (secteur 15) pour toute position du joint jusqu'au
plafond distal. Jusqu'au poignet lui-même, il reste **≥ 2,34** (secteur 2) et **2,82** (secteur 15).

La raison est géométrique. Au pli, l'avant-bras se replie sur le bras. Descendre le joint vers le poignet allonge
l'écart en extension, mais il raccourcit autant en flexion, puisque le point d'accroche s'enroule autour du pli.

**Conclusion** : une peau continue qui ne se replie jamais devrait s'allonger d'au moins **134 %** (secteur 2, joint au
poignet) et jusqu'à **359 %** (secteur 15, joint publié) pour tenir 135° au pli. Avec ε ≤ 100 %, **c ne dépasse pas
90°** (secteur 15) ; avec ε ≤ 50 %, pas 68°. **c est impossible à 135° au pli antérieur pour tout ε < 134 %.** Il est
possible aux secteurs latéraux, en descendant le joint de 4,5 à 6 cm.

### Ce que ça coûte sur l'avant-bras (secteurs latéraux)

- **Longueur** : la coque rigide de l'avant-bras commence 4,5 cm (secteur 10) à 6,0 cm (11) plus bas, et 3,5 cm plus
  loin au 13.
  - Sur le flanc latéral, la peau souple couvre alors les **10,4 – 10,8 premiers cm** d'un avant-bras de 22,77 cm
    (axe publié), soit **≈ 47 %** de sa longueur, contre 21 % aujourd'hui.
  - La coque latérale passe d'≈ 17,9 à ≈ 12 cm.
- **Diamètre** : inchangé par la géométrie, la peau suit la même silhouette. Mais une peau tendue jusqu'à 100 %
  s'amincit. De combien dépend le matériau : **inconnu**.
- **Préhension** : la moitié proximale du flanc latéral de l'avant-bras devient souple. Une prise à cet endroit
  appuie sur une peau tendue, pas sur la coque ; la zone rigide de prise latérale se réduit aux ≈ 12 cm distaux.
  L'effet sur la manipulation réelle n'est pas chiffrable sur papier.

**Angle utile de c** : **90°** (ε = 100 %) ou **68°** (ε = 50 %), limité par le pli antérieur. 135° est tenu aux
secteurs 10 – 13, 6 et 9, avec le joint descendu.

## Tableau a / b / c

| | **angle utile atteignable** | **ce que ça implique côté FR3DV2-24** | **ce qui reste inconnu** |
|---|---|---|---|
| **a. lames télescopiques** | **35°** avec les enveloppes publiées (secteur 10 : 7 lames au plus dans 0,95 cm) ; **145° aux secteurs 4 – 13** avec **4 lames** et une poche de 2 cm sous la coque du bras ; **aucun au pli** | Poches de 0,36 – 0,49 cm dans l'enveloppe du bras aux secteurs 10 – 12 (côté avant-bras : 0,15 – 0,40 cm, insuffisant). Silhouette des secteurs 4 – 13 refaite en surfaces de révolution autour de l'axe de charnière (marche Δr jusqu'à 1,2 cm en 10 – 12, 2,9 – 3,6 cm en 4, 5, 13). Nouvelles pièces mobiles dans la table des dégagements. | La liaison qui répartit la rotation entre les lames ; le frottement et le coincement ; la tolérance réelle de l'imprimante (0,03 cm supposé) ; le pli antérieur, que les lames coaxiales ne savent pas suivre ; les interférences, à vérifier dans Blender. |
| **b. soufflet au pli** | **145° au pli** (plis de 0,40 – 0,81 cm dans un creux de 0,985 cm à 145°, de justesse au secteur 1) ; **ne couvre pas 4, 5, 10 – 13** (fentes de 3,6 à 10,1 cm à 145°) | Bords de coque en retrait de 0,4 – 0,8 cm au pli, là où l'épaisseur disponible est **0** (secteurs 0, 1, 15 ; avant-bras de 14 et 2) — sinon une marche ; la zone du soufflet est la bande publiée du pli, déjà réservée. | Le matériau qui tient 70 – 84 % de compression en fatigue ; le sens de flambage des plis ; la fermeture latérale du soufflet contre les secteurs 4 et 13 (cisaillement) ; le secteur 3, non échantillonné. |
| **c. joint CL déplacé** | **90°** (ε = 100 %) / **68°** (ε = 50 %), limité par le pli ; **135° impossible au pli pour ε < 134 %** ; 135° tenu en 10 – 13 avec le joint descendu de 4,5 – 6 cm (3,5 cm au 13) | Enveloppe de l'avant-bras republiée plus courte sur le flanc latéral (λ⁺ 5,4 / 10,8 / 10,4 cm aux secteurs 10 / 11 / 12, ≈ 0 au 13) ; ≈ 47 % de l'avant-bras latéral en peau souple. | L'allongement admissible ε du matériau de peau, qui fixe tout ; la longueur réelle à la surface (ici la corde, un minorant de la course) ; les secteurs 1, 3, 4, 5, 7, 8 non échantillonnés. |

**Synthèse (pas une recommandation)**
- Aucune des trois ne couvre seule le tour complet du coude jusqu'à 135° : le pli antérieur demande un élément qui se
  **comprime de 68 – 84 %** (b), le flanc postéro-latéral un élément qui **glisse ou s'ouvre de 4,6 – 7,2 cm** (a, ou c
  latéral). c ne passe pas 90 – 109° au pli, quelle que soit la position du joint.
- Ce que le chiffrage laisse à arbitrer : a et b se partagent les deux zones sur le papier, **dans ce sens-là et pas
  l'autre** : **soufflet (b) au pli antérieur** (secteurs 14, 15, 0, 1, 2, et 3), **lames avec poche (a) sur les secteurs
  4 à 13**. Les lames ne couvrent **pas** le pli : l'épaisseur disponible y est nulle et Δr y atteint 1,7 à 9,5 cm
  (§ a). Le joint déplacé (c) n'est qu'un **secours**, pour un secteur latéral qui resterait découvert ; il ne passe pas
  90 – 109° au pli. L'une comme l'autre de a et b touche aux enveloppes publiées : des poches côté bras pour a, des bords
  en retrait de 0,4 – 0,8 cm là où l'épaisseur disponible est nulle pour b. Ce sont les seules options, parmi les trois,
  qui atteignent 145° dans leur zone.
- *Correction du 14/12/2026* : une première lecture de ce chiffrage a résumé la complémentarité en « lames pour le pli ».
  C'est l'inverse, comme le § a le montrait déjà. La combinaison est chiffrée dans
  `docs/FR3DV2-39-bord-lisse-hybride.md` § 2.
