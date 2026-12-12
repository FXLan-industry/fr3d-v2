# FR3DV2-27 — mesure de l'éventail métacarpien sur le jeu ouvert de Brown (voie 2)

Lecture et mesure seulement, 2026-12-11. **Aucun chiffre de ce document n'entre dans le code** ; aucun paramètre de B5,
aucune butée, aucun test, aucune planche n'est touché. Branche de travail partie de `fr3dv2-27-arche-palmaire` à `0c73eb3`.
Résultats bruts et scripts : `docs/FR3DV2-27-mesure-eventail-brown/`.

## 0. Anomalies, en tête

1. **Le jeu ne contient PAS les métacarpiens entiers.** Le README du jeu (p. 4) : *« 1–2 cm of the distal radius and
   ulna, the entire carpus, and 1–2 cm of the proximal portion of the metacarpals »* ; p. 5 : *« the volumes, centroid
   locations and inertial axes for the radius, ulna and five metacarpals do not reflect whole bone properties since
   these long bones were incompletely imaged »*. **Vérifié sur les fichiers** (§ 1) : longueur imagée de MC3 = 26,6 à
   38,0 mm (un MC3 entier fait de l'ordre de 6–7 cm), MC5 = 23,0 à 34,6 mm, MC1 = 23 à 29 mm. Les maillages sont
   **fermés** (0 arête libre) : la coupe du scanner a été **bouchée** par un capuchon, ce qui les fait paraître entiers.
2. **Donc les axes mesurés ici sont les axes du SEGMENT PROXIMAL imagé** (base + 1–2 cm de diaphyse), **pas l'axe
   diaphysaire de l'os entier**. Ce n'est pas l'éventail demandé ; c'est sa partie proximale, avec un biais inconnu en
   signe et en taille (base évasée, courbure de la diaphyse non vue).
3. **La sensibilité à la méthode est du même ordre que l'écart entre sujets, et parfois plus grande.** Deux
   estimateurs de l'axe (§ 3) donnent un écartement MC2–MC5 de **41,0° (A) contre 34,4° (B)** (écart entre sujets
   3,7° / 4,7°), un point de convergence à **33 mm (A) contre 42 mm (B)** en amont du capitatum, et une abduction de MC1
   par rapport à MC2 dont l'écart entre sujets passe de **6,9° (A) à 13,3° (B)**. C'est la conséquence directe de 1.
4. **Le point de convergence des axes n'est pas dans le carpe** : il est **18 à 28 mm en amont du centroïde du
   lunatum** (moyenne A / B), c'est-à-dire au niveau du radius distal. Avec des segments de 2–3 cm, c'est une
   extrapolation à 4–6 cm de la donnée : à lire comme « les axes proximaux ne convergent pas dans le carpe », pas comme
   une position.
5. **Le jeu SimTK cité dans le brief** (`carpal-database`, Akhbari et al. 2019, DOI dataset `10.18735/50S1-5A30`,
   licence MIT, 606 Mo) **exige un compte SimTK pour télécharger** (`download_confirm.php` → redirection vers
   `/account/login.php`) : **pas ouvert**. Sa page dit lui-même « carpal bones (… metacarpals) » et il est bâti sur les
   mêmes études CT du poignet ; rien ne dit qu'il contient des métacarpiens plus longs, **non vérifié**. Le jeu mesuré
   ici est la **source amont publiée par Brown** (Moore, Crisco et al. 2007), même laboratoire, même protocole CT.
6. **4 femmes sur les 4 premiers sujets** de la collection : j'ai ajouté **2 hommes** (28528, 22985) pour ne pas
   mesurer un seul sexe. Résultat sur 6 sujets (4 F, 2 H), 12 poignets.

## 1. Ce que le jeu contient — ouvert et mesuré

**Jeu** : *Wrist Bone Anatomy and Carpal Kinematics Data Collection*, Brown Digital Repository, collection
`bdr:kq3yqngc`, **DOI `10.7301/Z0T43R95`** ; sous-collection *Combined Motion Data Sets* (`bdr:zg6knujb`, 20 sujets,
10 F / 10 H, DOI `10.26300/26rn-mr75`). Créateurs : D. C. Moore, J. J. Crisco, T. G. Trafton, E. L. Leventhal.
**Licence : CC BY-NC 4.0.** Article associé : Moore et al., *J Biomech* 40(11):2537–2542, 2007,
doi `10.1016/j.jbiomech.2006.10.041`. README : `bdr:759908` (PDF, lu en entier).

**Par sujet** (un zip par sujet, `https://repository.library.brown.edu/storage/<pid>/ZIP/`) : pour **chaque poignet
(R et L)**, 15 maillages `.iv` (VRML 1 / Open Inventor ASCII, Geomagic, mm, repère du scanner, **position neutre**) :
radius `rad`, ulna `uln`, scaphoïde `sca`, lunatum `lun`, triquetrum `trq`, pisiforme `pis`, trapézoïde `tpd`,
trapèze `tpm`, capitatum `cap`, hamatum `ham`, métacarpiens `mc1`…`mc5` ; + volumes, inertie, repère radius (`RCS`),
8 positions de poignet (transformées des os du carpe seulement : *« transforms are not included for metacarpal
bone motion »*), démographie, examen clinique. Les poignets gauches sont **déjà miroités en droits** par le jeu (X
inversé, README p. 4).

**Os par os, sujet par sujet** — longueur imagée (étendue sur le 1ᵉʳ axe principal, mm) ; tous les maillages sont
fermés (`open_edges = 0`) ; empreintes SHA-256 de chaque `.iv` dans `contenu_os_6sujets.txt` et dans
`mesures_6sujets.json` (`hashes`) :

| Sujet (sexe, âge) | pid / DOI | zip SHA-256 (16 premiers) | MC1 R/L | MC2 R/L | MC3 R/L | MC4 R/L | MC5 R/L | radius R/L |
|---|---|---|---|---|---|---|---|---|
| 13586 (F, 25) | bdr:698279 / 10.7301/Z0DB801Q | f6e58a7575f1abbd | 28 / 29 | 34 / 26 | 30 / 38 | 30 / 28 | 28 / 35 | 32 / 33 |
| 14931 (F, 25) | bdr:698280 / 10.7301/Z0J38QQ6 | ec6c037a21bc90ac | 25 / 23 | 33 / 28 | 27 / 27 | 26 / 27 | 25 / 25 | 31 / 30 |
| 22985 (H, 22) | bdr:698289 / 10.7301/Z0NV9GFM | 7d00e6bcdfd6033e | 27 / 26 | 35 / 29 | 35 / 31 | 27 / 29 | 26 / 31 | 36 / 35 |
| 28528 (H, 26) | bdr:698291 / 10.7301/Z0XD0ZWT | 38a2351ff446abfd | 23 / 23 | 37 / 37 | 33 / 32 | 32 / 32 | 32 / 31 | 37 / 38 |
| 33508 (F, 25) | bdr:698281 / 10.7301/Z0251GDZ | f12d7c00c867d059 | 24 / 25 | 32 / 32 | 30 / 29 | 28 / 29 | 27 / 29 | 30 / 30 |
| 39870 (F, 21) | bdr:698282 / 10.7301/Z09K48FC | cc92d8d16a5f6867 | 25 / 28 | 34 / 37 | 31 / 35 | 27 / 29 | 23 / 27 | 35 / 30 |

(Pour le radius, la plus grande étendue est sa **largeur** distale : le fragment imagé est court.) Os du carpe (scaphoïde, lunatum, triquetrum,
pisiforme, trapèze, trapézoïde, capitatum, hamatum) : **entiers** (champ = « the entire carpus »). Radius et ulna :
1–2 cm distaux. **Métacarpiens 1 à 5 : présents dans les 12 poignets, tous tronqués** à 23–38 mm.

**Laissés de côté** : 14 sujets sur 20. Raisons : budget (90 min, Python sans numpy — voir § 7) et deux
téléchargements bloqués côté serveur (53250, 24117 : connexion ouverte, 0 octet, arrêtés). 6 sujets suffisent pour
montrer l'anomalie 3 ; en ajouter ne lèverait pas l'anomalie 1.

## 2. Repère de la main (reproductible)

Sur chaque poignet, en position neutre (les `.iv` sont le scan neutre) :

- **x** = axe de **MC3** (distal positif), selon l'estimateur choisi (§ 3).
- **y** = direction **radiale** : vecteur centroïde(MC5) → centroïde(MC2) (centroïdes surfaciques des maillages),
  orthogonalisé à x.
- **Plan de la paume** = plan (x, y) passant par le centre de l'axe de MC3. **Normale palmaire** = ± x × y, signe
  choisi pour que **pisiforme − triquetrum** soit palmaire. Contrôle : ce décalage vaut **+8,6 à +12,3 mm** sur les 24
  mesures (champ `frame_check_pis_minus_trq_palmar_mm`) : le signe n'est ambigu nulle part.
- Angles **positifs vers le radial** (vers le pouce).

## 3. Extraction des axes — deux estimateurs

- **A — axe principal du maillage** : 1ᵉʳ vecteur propre de la covariance des sommets du `.iv` (ACP), orienté vers
  le distal (s'éloigne du centroïde du capitatum). Prend tout le segment imagé, **base comprise**.
- **B — axe de la diaphyse imagée** : sur la **moitié distale** du segment (base exclue), **2 mm de capuchon exclus**,
  6 tranches perpendiculaires à l'axe ; centroïde des sommets de chaque tranche ; droite ajustée (ACP) sur ces
  centroïdes ; itéré deux fois (tranches recoupées sur le nouvel axe). Ne voit que 5–15 mm de diaphyse.
- **Angle entre A et B, par os** : 0 à 18° (colonne `angle_between_estimators_deg`). Aucun des deux n'est l'axe de
  l'os entier ; leur écart est la **sensibilité de méthode**.

Commandes (depuis `docs/FR3DV2-27-mesure-eventail-brown/scripts/`, Python 3 standard, sans dépendance) :

```
python -I fetch.py bdr:698282 bdr:698280 bdr:698281 bdr:698279 bdr:698291 bdr:698289
python -I iv_extent.py <dl>/s39870/x/39870/RightIV ...            # contenu os par os
python -I mesure_eventail.py mesures_6sujets.json <dl>/s39870/x/39870 <dl>/s14931/x/14931 <dl>/s33508/x/33508 \
          <dl>/s13586/x/13586 <dl>/s28528/x/28528 <dl>/s22985/x/22985
python -I agrege.py mesures_6sujets.json synthese_6sujets.json synthese_6sujets.md
```

## 4. Résultats — par sujet, moyenne, écart entre sujets

Valeur du sujet = moyenne de ses deux poignets ; **SD = écart-type entre les 6 moyennes de sujets**. Détail par
poignet (R, L) dans `synthese_6sujets.md` et `mesures_6sujets.json`. Angles en degrés, distances en mm.

### 4.1 Éventail MC2…MC5 par rapport à MC3, dans le plan de la paume (+ = radial)

| | 13586 F | 14931 F | 22985 H | 28528 H | 33508 F | 39870 F | **moyenne** | **SD sujets** | min–max |
|---|---|---|---|---|---|---|---|---|---|
| MC2 (A) | 19,8 | 21,3 | 19,2 | 22,1 | 18,1 | 20,6 | **20,2** | **1,5** | 18,1–22,1 |
| MC2 (B) | 18,1 | 12,4 | 14,4 | 20,1 | 19,0 | 19,1 | **17,2** | **3,1** | 12,4–20,1 |
| MC4 (A) | −5,1 | −6,5 | −2,2 | −8,4 | −6,7 | −6,7 | **−5,9** | **2,1** | −8,4–−2,2 |
| MC4 (B) | −10,9 | −12,2 | −7,8 | −10,9 | −3,4 | −5,6 | **−8,5** | **3,5** | −12,2–−3,4 |
| MC5 (A) | −17,3 | −23,3 | −17,0 | −23,3 | −23,4 | −20,5 | **−20,8** | **3,0** | −23,4–−17,0 |
| MC5 (B) | −16,0 | −21,3 | −11,7 | −19,3 | −15,5 | −19,2 | **−17,2** | **3,4** | −21,3–−11,7 |
| écart MC2–MC5 (A) | 37,2 | 44,6 | 36,2 | 45,4 | 41,4 | 41,1 | **41,0** | **3,7** | 36,2–45,4 |
| écart MC2–MC5 (B) | 34,1 | 33,7 | 26,1 | 39,4 | 34,5 | 38,4 | **34,4** | **4,7** | 26,1–39,4 |

Inclinaison de MC2 hors du plan (palmaire +) : A −2,0 ± 2,1, B −8,3 ± 3,1 — mesure de la « non-planéité » du repère.

### 4.2 Point de convergence des axes MC2–MC5 (moindres carrés, dans le plan de la paume)

| | 13586 | 14931 | 22985 | 28528 | 33508 | 39870 | **moyenne** | **SD** |
|---|---|---|---|---|---|---|---|---|
| vs centroïde **capitatum**, distal (A) | −38,3 | −26,3 | −40,3 | −30,8 | −31,0 | −30,2 | **−32,8** | **5,3** |
| idem (B) | −39,0 | −42,0 | −60,5 | −37,6 | −40,9 | −34,6 | **−42,4** | **9,2** |
| vs capitatum, radial (A) | −1,8 | −0,9 | −3,3 | 0,2 | −0,0 | −2,0 | **−1,3** | **1,3** |
| idem (B) | −0,4 | 1,7 | −2,2 | 0,8 | −1,2 | −2,3 | **−0,6** | **1,6** |
| vs centroïde **lunatum**, distal (A) | −22,1 | −12,1 | −27,3 | −13,8 | −16,5 | −17,8 | **−18,3** | **5,6** |
| idem (B) | −23,5 | −28,8 | −48,2 | −20,9 | −26,7 | −22,6 | **−28,5** | **10,1** |
| résidu max d'une droite au point (A) | 4,9 | 4,0 | 6,5 | 3,6 | 3,2 | 4,4 | **4,4** | 1,2 |

Lecture : **en travers, le point est sur la ligne du capitatum** (±3 mm) ; **en long, il est en amont du carpe**
(lunatum −18 à −28 mm), et c'est la grandeur la plus instable (SD 5–10 mm, 22985 sort à −60 mm en B). Les quatre
droites ne se coupent pas en un point (résidu 3–7 mm).

### 4.3 MC1 par rapport à MC2, au repos (repère main)

| | 13586 | 14931 | 22985 | 28528 | 33508 | 39870 | **moyenne** | **SD** |
|---|---|---|---|---|---|---|---|---|
| angle 3-D MC1/MC2 (A) | 59,6 | 66,5 | 55,0 | 60,3 | 62,2 | 63,0 | **61,1** | **3,8** |
| idem (B) | 64,7 | 80,4 | 65,5 | 67,9 | 67,9 | 70,9 | **69,5** | **5,7** |
| abduction radiale dans le plan (A) | 44,8 | 57,7 | 49,9 | 36,9 | 50,3 | 48,8 | **48,1** | **6,9** |
| idem (B) | 38,1 | 70,7 | 57,4 | 36,0 | 43,2 | 54,8 | **50,0** | **13,3** |
| élévation palmaire de MC1 (A) | 43,6 | 37,4 | 22,1 | 44,5 | 44,6 | 42,1 | **39,1** | **8,7** |
| idem (B) | 48,1 | 47,0 | 22,8 | 44,4 | 44,8 | 45,0 | **42,0** | **9,5** |

**Deux sujets s'opposent** : 22985 a un pouce **beaucoup moins palmaire** (22° contre 37–48°) ; 28528 a une
abduction de 25° (A) / 19° (B) à gauche contre 49° / 53° à droite (asymétrie R/L de 24–33° sur le même sujet). Le
neutre du pouce n'était pas contrôlé dans ce protocole (poignet neutre, pouce libre) : **l'écart entre sujets mêle
anatomie et posture**.

## 5. Transposition à B5 — nommée, pas appliquée

Repère B5 (méthode § 8.2) : u le long de la paume (distal), v en travers, **v < 0 vers le pouce**, **+w palmaire**,
repère indirect. Les quatre barres `<doigt>_mc` sont parallèles à u (éventail = 0).

| Grandeur | Utilisable dans (u, v) ? | Conversion à nommer |
|---|---|---|
| Éventail MC2/4/5 vs MC3 | **Presque directement** : c'est une rotation autour de la normale palmaire ≙ w | (1) **changement de signe** : + radial ici = **v < 0** dans B5 ; (2) **identification x ≙ u** (MC3 de B5 ∥ u) ; (3) **identification plan de la paume osseux ≙ plan w = 0 de B5** — erreur bornée par l'inclinaison de MC2 hors plan (2° en A, 8° en B). **Mais** ce sont des angles de **segment proximal**, pas d'os entier (anomalie 1) |
| Point de convergence | **Non** | (1) **mise à l'échelle mm → cm de B5** par une longueur commune (écart des bases MC2–MC5 : 37,9 ± 2,7 mm ici ; B5 n'a pas de bases distinctes de ses têtes, ses barres étant parallèles) ; (2) **report du repère capitatum/lunatum dans B5**, qui n'a pas de carpe : il faut une position de CMC3 dans B5 (`u_mcp − longueur Buchholz`, § 2.2) et l'écart CMC3 → capitatum, non mesuré ici. Et la grandeur elle-même est instable (anomalie 4) |
| MC1 / MC2 au repos | **Directement comparable** | (x, y, z_palmaire) → (u, **−v**, w). B5 a déjà sa propre mesure cutanée : MC1 = (0,725 ; −0,558 ; +0,404) dans (u, v, w), soit **abduction 37,6°, élévation palmaire 23,8°, 43,5° en 3-D** par rapport à MC2 (∥ u). Ici : **48–50° / 39–42° / 61–70°**. Le pouce osseux du jeu est **plus écarté et plus palmaire** que le neutre cutané de B5, d'environ 10° et 15–18° ; le sujet 22985 (22°) est le seul proche de B5 en élévation |

## 6. Le jeu ne convient pas pour l'éventail : ce qui manque, et la voie 1 préparée

**Ce qui manque** : la **moitié distale de chaque métacarpien** (au moins 2/3 de l'os, tête comprise). Sans elle, ni
l'axe diaphysaire ni la position des têtes, donc ni l'éventail réel ni la convergence réelle. **Rien n'a été
extrapolé** (aucun prolongement de diaphyse, aucune tête reconstruite).

**Ce que le jeu apporte quand même, avec provenance** (à prendre comme **bornes**, pas comme cible) :
- les **bases** de MC2–MC5 sont espacées de 37,9 ± 2,7 mm en travers et leurs segments proximaux divergent de
  34–41° (MC2 +17 à +20°, MC5 −17 à −21°) ;
- le **point de convergence est sur la ligne du capitatum en travers** ;
- **MC1 au repos est à 48–50° d'abduction et 39–42° d'élévation palmaire de MC2** (os, poignet neutre, pouce libre).

**Voie 1 préparée — hypothèse marquée « HYP-ÉVENTAIL-1 », non appliquée** :

| Paramètre (dans (u, v), w = 0) | Hypothèse proposée | Calée sur | Sensibilité à balayer | Ce qui la remplacerait |
|---|---|---|---|---|
| Éventail MC2 / MC4 / MC5 vs MC3 (rotation autour de w, + = vers v < 0) | **une seule variable `k`** : MC2 = +k/2, MC4 = −k/4, MC5 = −k/2 (proportions des segments proximaux mesurés : 20 / −6 / −21 en A) ; **k choisi pour que l'auriculaire replié passe sous le pouce** (photos de Tony) | photos (geste) ; proportions : § 4.1 | **k de 0 à 40°** (40° ≈ écart MC2–MC5 des segments proximaux, borne haute) ; pas de 5° | jeu CT de **main entière** au neutre (métacarpiens complets) |
| Pivot de l'éventail | sur la colonne de MC3 (en travers, ±3 mm mesurés) ; en long : **à la base de MC3** (hypothèse prudente) | § 4.2 en travers seulement | en long : base MC3 → 3 cm en amont (le jeu dit « en amont du carpe » mais instable) | idem |
| MC1 au repos vs MC2 | **garder la mesure cutanée de B5** (37,6° / 23,8°) comme point de départ, avec **la base du pouce dans l'alignement de l'index** (photos) | B5 FR3DV2-26 § 10.8 + photos | **abduction 37 → 50°, élévation 24 → 42°** (de B5 vers la moyenne osseuse du jeu) | mesure osseuse avec **pouce au neutre contrôlé** (le jeu ne le contrôle pas) |

Le critère de réussite de la voie 1 est celui du § 22.4 de la méthode (recouvrement pouce / auriculaire > 0 dans la
pose des photos), pas une valeur d'angle.

## 7. Contraintes qui ont pesé

- **numpy indisponible sans approbation** (le Python de la machine n'a pas numpy ; créer un venv et y installer numpy
  demande une approbation interactive impossible en session détachée). Scripts réécrits en Python pur (ACP 3×3 par
  Jacobi) : correct, mais ~1 min par poignet, ce qui a limité le nombre de sujets. Avec numpy, les 20 sujets × 2
  poignets auraient pris quelques minutes.
- **SimTK** demande un compte (gratuit) : un humain peut le créer et télécharger le paquet 2019 pour vérifier s'il
  contient autre chose que les segments proximaux.
