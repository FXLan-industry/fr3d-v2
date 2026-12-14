# FR3DV2-39 — secteur 10, piste (b) : des lames plus courtes pour une poche plus petite (14/12/2026)

Décision de Pepper (14/12/2026) : la PR #51 ne se fusionne pas en l'état (poche logeable de 0,80 cm contre 2 cm), et
raboter la joue latérale de la chape B3 est refusé. Trois pistes sont évaluées, chacune sur sa branche ; **celle-ci est
la piste (b) seule**. Rien n'est appliqué : ni `enveloppes.json`, ni zones sous-couche, ni poids, seuils, butées, B5.

**Base : `main` = `49600eb`** (merge-base de la branche `fr3dv2-39-s10-piste-b` = `49600eb3c323`).

## 0. Réponse courte

- **Profondeur de poche minimale qui garde 135° à n = 4 (l'anneau actuel)** : **1,60 cm** en impression (P critique
  1,5515 cm ; marge 0,05 cm, flexion max 145°), **1,45 cm** en carbone (P critique 1,4086 ; marge 0,04 cm, flexion max
  145°). Un cran plus bas casse : **1,55 cm → 134°** (impression), **1,40 cm → 132°** (carbone).
- **Plus de lames, poche plus courte** : 6 lames → 1,10 / 1,00 cm ; 8 lames → 0,90 / 0,75 cm ; 12 lames → 0,65 /
  0,55 cm (impression / carbone). Mais la pile s'épaissit : **0,73 → 1,07 → 1,41 → 2,09 cm** en impression (0,44 →
  0,64 → 0,84 → 1,24 en carbone), sans compter Δr (+ 0,37).
- **Aucune de ces poches ne loge au secteur 10, côté avant-bras, quel que soit n (2 à 12).** La poche commence à la
  bouche (bord de coque λ⁺ = 0,90 cm) et la place y est **0 cm** de λ 0,90 à 1,65 (minimum sur φ ; 0,20 – 0,30 cm
  jusqu'à 2,05). C'est la **joue latérale** de la chape (`FR2_sq_coude_joue_laterale.L`) qui l'occupe, et elle est
  à l'entrée de la poche : **raccourcir la poche ne déplace pas son entrée**. Déficit à la bouche = toute la pile.
- **Marge gagnée au secteur 10 : 0.** **Flexion max : aucune** (sans poche logée, les lames sont impossibles au 10 :
  recouvrement o = 0,57 / 0,46 cm > d min = 0,375 cm, hybride § 2.1). **Volume touché : 0** (rien n'est logeable,
  rien n'est à prendre).

**La piste (b) seule est impossible.** Ce qu'elle apporte n'a d'effet que si une autre piste libère l'entrée de la poche
(§ 4).

## 1. La descente de la profondeur à n = 4

Règle des lames inchangée (`hybride.py`, note hybride § 2.4) : n lames, poche de longueur P d'un seul côté ;
n (d_min + P − o) ≥ d_max + o et d_min + P > o, sur chaque ligne du secteur, d'un bout à l'autre de la plage de flexion
(d_min et d_max pris sur −1° → θ). Jeux d'usage **0,05 cm (impression) / 0,04 cm (carbone)**, inscrits dans FR3DV2-24 ;
o = g / tan 5° = **0,5715 / 0,4572 cm** ; paroi t = 0,12 / 0,06 cm.

Distances bord à bord du secteur 10 (`chiffrage.json`, 3 lignes × 147 angles) : **d min 0,375 cm à 3°**, d à 135° :
**4,85 cm** (pire ligne), d max 4,98 cm à 145°.

Flexion max atteinte quand on descend P au pas de 0,05 cm (n = 4) :

| P (cm) | 2,00 → 1,60 | 1,55 | 1,50 | 1,45 | 1,40 | 1,35 | 1,30 | 1,20 | 1,00 | 0,80 | 0,60 | 0,45 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| impression | **145°** | **134°** | 122° | 113° | 105° | 97° | 90° | 77° | 55° | 35° | 16° | 1° |
| carbone | 145° | 145° | 145° | **145°** | **132°** | 121° | 112° | 96° | 71° | 49° | 30° | 15° |

**Dernière valeur qui tient** : impression **1,60 cm** (critique 1,5515 ; marge 0,0485 cm ; flexion max 145°) ;
carbone **1,45 cm** (critique 1,4086 ; marge 0,0414 cm ; flexion max 145°). La chute est brutale parce que d varie peu
entre 135° et 145° (4,85 → 4,98 cm) : un rien de longueur fait 10° de flexion.

Pour mémoire : les **0,80 cm** que la PR #51 libérait (λ 2,10 → 2,90) donneraient, s'ils étaient à la bouche,
**35°** (impression) et **49°** (carbone) à n = 4.

## 2. Moins de longueur, plus de lames : ce que n coûte

Poche minimale pour 135° (P au pas de 0,05 au-dessus), longueur de lame (d max + o)/n + o, pile rentrée n·t + (n+1)·g,
recouvrement au repos par jonction s⁺/(n+1) + o (s⁺ = 1,658 cm au secteur 10, hybride § 2.3) :

| n | P 135° imp. / carb. (cm) | flexion max à ce P (imp. / carb.) | lame (cm) imp. / carb. | **pile** imp. / carb. (cm) | pile + Δr | recouvrement repos imp. / carb. | jonctions glissantes | faces en frottement |
|---:|---|---|---|---|---|---|---:|---:|
| 3 | 2,05 / 1,90 | 145 / 145 | 2,38 / 2,23 | 0,56 / 0,34 | 0,93 / 0,71 | 0,99 / 0,87 | 4 | 6 |
| **4** | **1,60 / 1,45** | 145 / 145 | 1,93 / 1,78 | **0,73 / 0,44** | 1,10 / 0,81 | 0,90 / 0,79 | 5 | 8 |
| 5 | 1,30 / 1,15 | 142 / 137 | 1,66 / 1,52 | 0,90 / 0,54 | 1,27 / 0,91 | 0,85 / 0,73 | 6 | 10 |
| 6 | 1,10 / 1,00 | 135 / 145 | 1,48 / 1,34 | 1,07 / 0,64 | 1,44 / 1,01 | 0,81 / 0,69 | 7 | 12 |
| 8 | 0,90 / 0,75 | 145 / 137 | 1,25 / 1,12 | 1,41 / 0,84 | 1,78 / 1,21 | 0,76 / 0,64 | 9 | 16 |
| 10 | 0,75 / 0,65 | 144 / 145 | 1,11 / 0,99 | 1,75 / 1,04 | 2,12 / 1,41 | 0,72 / 0,61 | 11 | 20 |
| 12 | 0,65 / 0,55 | 136 / 145 | 1,02 / 0,90 | 2,09 / 1,24 | 2,46 / 1,61 | 0,70 / 0,58 | 13 | 24 |

(n = 2 : 2,95 / 2,75 cm de poche, pile 0,39 / 0,24 cm. Tableau complet, n = 2 → 12 : `piste_b.json` → `par_n`.)

Ce que le nombre de lames coûte, chiffré :
- **la pile** : + 0,17 cm (impression) / + 0,10 cm (carbone) par lame — chaque lame ajoute une paroi et un jeu ; c'est
  la profondeur qu'il faut **sous** la coque, et c'est elle qui manque au 10 ;
- **les recouvrements** au repos diminuent peu (0,90 → 0,70 cm de 4 à 12 lames en impression) : o = g / tan 5° ne
  dépend pas de n ;
- **les jonctions** : n + 1 bords glissants et 2n faces en frottement, chacune avec son jeu de 0,05 / 0,04 cm ;
  12 lames = 13 bords à tenir dans un jeu qui n'est pas mesuré (éprouvette à faire, hybride § 2.3) ;
- **l'anneau** : n est le même sur tout le tour (le pire secteur l'impose) ; les secteurs 11 et 12 demandent à n = 4
  1,68 / 1,56 cm (impression), mais à n ≥ 6 ils demandent moins que le 10 (`P_min_135_secteur_11/12_cm`).

## 3. La poche raccourcie loge-t-elle au secteur 10 ? Non, à aucun n

Place disponible au-dessus de l'os de l'avant-bras, sur l'empreinte du secteur 10 (φ 213,75 → 236,25°, rayons au pas
0,05 cm × 0,5625°), **minimum sur φ**, avec la règle de retrait de la PR #51 (un point appartient à l'avant-bras s'il
reste à ≥ 2 m = 0,35 cm de l'**os** de `bras.L` à toute flexion de −1° à 145°) :

| λ (cm) | 0,90 | 1,50 | 1,65 | 1,80 | 2,00 | 2,05 | **2,10** | 2,50 | 2,90 | 4,00 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| analytique (joue exacte) | **0** | **0** | **0** | 0,20 | 0,25 | 0,30 | 2,95 | 2,95 | 3,00 | 3,10 |
| champ Blender (méthode PR #51) | 0 | 0 | 0 | 0,25 | 0,25 | 0,40 | 2,95 | 2,95 | 3,00 | 3,10 |
| règle publiée (sans retrait) | 0 | 0 | 0 | 0,20 | 0,20 | 0,25 | 0,25 | 0,40 | 0,80 | 2,10 |

Cause, de λ 0,90 à 2,05, sur tous les rayons : **la joue latérale** (`os bras.L : joue_laterale`) ; au-delà, la
silhouette. Pour chaque n, la poche [0,90 ; 0,90 + P] :

| n | P imp. / carb. | longueur bloquée (sans Δr) imp. / carb. | λ bloqués | déficit à la bouche = pile (imp. / carb.) |
|---:|---|---|---|---|
| 2 | 2,95 / 2,75 | 1,20 / 1,10 cm | 0,90 → 2,05 / 1,95 | 0,39 / 0,24 |
| 4 | 1,60 / 1,45 | 1,20 / 1,20 cm | 0,90 → 2,05 | 0,73 / 0,44 |
| 6 | 1,10 / 1,00 | 1,15 / 1,05 cm | 0,90 → 2,00 / 1,90 | 1,07 / 0,64 |
| 8 | 0,90 / 0,75 | 0,95 / 0,80 cm | 0,90 → 1,80 / 1,65 | 1,41 / 0,84 |
| 12 | 0,65 / 0,55 | 0,70 / 0,60 cm | 0,90 → 1,55 / 1,45 | 2,09 / 1,24 |

Avec Δr, le déficit à la bouche est pile + 0,37 (`logement` dans `piste_b.json`). **La partie bloquée diminue avec P,
mais elle couvre toujours toute la poche ou presque, et elle commence à la bouche** : une lame qui rentre doit passer par
λ 0,90 où la profondeur est nulle. Aucune longueur ne contourne une entrée fermée.

## 4. Ce qui reste inconnu, et ce que (b) apporterait ailleurs

- **Si l'entrée était libérée par une autre piste** (encoche (a) ou joue déplacée (c), évaluées sur leurs propres
  branches, pas ici), le tableau du § 2 donne le compromis longueur / profondeur : à n = 6, 1,10 / 1,00 cm de long
  pour 1,07 / 0,64 cm de pile ; à n = 4, 1,60 / 1,45 cm pour 0,73 / 0,44.
- **Jeux d'usage** (0,05 / 0,04 cm) et **critère de basculement 5°** : hypothèses non mesurées (éprouvette).
- **La convention « longueur de poche le long de λ »** (note déficit) est une projection sur l'axe de l'avant-bras ; les
  lames tournent autour de ω et, au secteur 10, glissent surtout **autour** de l'avant-bras (voir la piste (a)). Le
  verdict de cette note n'en dépend pas : l'entrée est fermée à λ 0,90 sur tout le secteur.
- Secteurs 11 et 12 : non réévalués ici (leur poche, côté avant-bras, rentre à n = 4 d'après la note déficit).

## 5. Méthode, contrôles, commandes

Passe Blender (Blender 4.5.9, **1 à 8 processus, tous BelowNormal**, registre `lots/*_processus.json` du lanceur
FR3DV2-36, **aucun Blender vivant à la fin**, vérifié par `tasklist`) : prep du cache (`enveloppes.py --mode prep`,
code inchangé, 254 s) ; marges des 10 paires de l'avant-bras avec `mesure_s10.py --mode paire` de la PR #51 (non
fusionnée, lue dans son commit, inchangée) ; export d'une grille de rayons du secteur 10 (`grille_s10.py`, 13 s : champ
de l'os de l'avant-bras, silhouette à la pose de référence, champ de l'**os** de `bras.L` balayé de −1° à 145° au pas
de 1°). Puis `piste_b.py`, sans Blender.

**Contrôle contre la PR #51** (`controle_pr51.py`) : la méthode « champ » redonne **exactement 843 rayons logés** et le
même premier λ logé (2,10) que la PR #51 ; la méthode analytique (joue reconstruite depuis `b3_coude.py`, tube autour
de ω, s 1,25 → 2,05, ρ 0,5 → 1,8) en donne 829 (même λ 2,10) — l'écart vient du champ échantillonné à h = 0,5 cm. Le
point le plus profond de la PR #51 (−0,395 cm, `pieces_s10.json`) est redonné par l'analytique au millième.

Note sur le registre des paires : le lanceur a signalé « PID encore vivant : 10736 » ; les 10 lots sont finis code 0,
et le PID 10736 était, au contrôle, un `bash.exe` (PID réutilisé par Windows), pas un Blender.

    python docs/FR3DV2-39-s10-piste-b-brutes/lancer.py --repo . --etape prep  --sortie <out> --refs C:/Sessions/_refs/fr3dv2-dummy13 --bundle <human_base_meshes_bundle.blend>
    python <pr51>/docs/FR3DV2-39-bras-l-s10-brutes/lancer.py --etape mesure --sortie <out> --cles "avant_bras.L / bras.L" … (10 paires)
    python docs/FR3DV2-39-s10-piste-b-brutes/lancer.py --repo . --etape grille --sortie <out>
    python docs/FR3DV2-39-s10-piste-b-brutes/controle_pr51.py --grille <out>/grille_s10.npz --repo . --sortie <dir>
    python docs/FR3DV2-39-s10-piste-b-brutes/piste_b.py --grille <out>/grille_s10.npz --sortie docs/FR3DV2-39-s10-piste-b-brutes

La grille (`grille_s10.npz`, hors dépôt) est identifiée par son sha256 dans `piste_b.json`.
