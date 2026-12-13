# FR3DV2-39 — chair déformable autour des articulations : audit de la chair rigide, puis note de méthode

Base `main = 35b98ed`. **Lecture de code et d'artefacts seulement** : aucun Blender, aucun balayage, aucune pose, aucun
artefact de mesure modifié. Ce document attend la validation de Pepper ; rien n'est implémenté.

> **Mise à jour 13/12/2026** : la partie 2 a été validée par Pepper. Son pilote au coude (implémentation et mesure)
> est la **partie 3** ; les parties 1 et 2 ne sont pas modifiées.

## Partie 1 — audit : les zones publiées utilisent-elles la même chair rigide que le coude ?

### Rappel : ce qu'est la chair rigide mesurée au coude

`fr3d/checks/chair_coude.py` (l. 8-10, § 9.5 de `FR3DV2-24-sous-couche.md`) : la chair d'un segment = les points de la
silhouette dont l'os le plus proche, **parmi tous les sites**, est un site du segment ; la chair est **rigide avec son
os**. La frontière entre deux chairs est la surface équidistante des deux os, figée dans chaque os. Au coude
(`chair_coude.json`, référence `flexion_reference_deg` = 17°), elle tient `e_min` = 0,21 cm entre **13,8–14,5°** et
**20,1–21,4°** ; 2,38–2,97 cm de croisement à 145°.

### Trois usages de la règle « l'os le plus proche » dans le dépôt — un seul est la chair rigide

| usage | code | ce que c'est | atteint par le défaut ? |
|---|---|---|---|
| **enveloppes** (phase 1), toutes zones | `fr3d/blender/enveloppes.py` l. 445, 607, 663 (`s >= seuil`) ; § 1.2 de `FR3DV2-24-enveloppes.md` | un nœud est dans `E_A` si `d_B(T_AB(q) x) − d_A(x) ≥ 2 m` à **toute** pose échantillonnée : l'attribution est **balayée**, pas figée | **non** : un point de `E_A` est plus proche de A que de B, avec 0,35 cm de marge, à chaque pose, donc jamais dans la chair de B. Le croisement du coude vit **hors** des enveloppes, dans leur complément |
| **zones de la sous-couche** (lecture attribuée) | `fr3d/checks/zones_sous_couche.py` l. 408-414 : `peau = candidat & corps < h` ; `dans &= repos >= 0` avec `repos = d_B(T x) − d_A` **à `q_ref`** | une **variante** de la chair rigide : plus proche de A ou de B (**deux** sites seulement, pas tous ; § 9.1 bis incertain 2), figée à la pose de référence, **peau seule** (profondeur < h) | **oui, pour le partage côté A / côté B** ; l'étendue de la zone (union des deux côtés, minimum sur les poses) reste juste |
| **chair du coude** (§ 9.5) | `fr3d/checks/chair_coude.py` | la chair rigide **complète** (tous les sites, peau + faces intérieures, volume) | c'est la mesure du défaut |

Le test M4 des passes de sous-couche (`fr3d/blender/sous_couche.py` l. 445-452 : sommet ramené par la pose de son **os
dominant**, lu dans le corps de référence) suppose aussi la chair rigide de l'os dominant. Il n'a tourné qu'au coude.

### Par zone

Pose de référence : `enveloppes.json`, `pose_reference.q` (un DDL absent vaut 0). Plages : `enveloppes.json`, `ddl.<id>.lo/hi`.

| zone | chair : code, principe | référence `q_ref` | plage balayée (côté gauche) | publié sur la zone |
|---|---|---|---|---|
| **genou** (C2) | zones : `zones_sous_couche.py` l. 411-414 (plus proche de cuisse.L ou tibia.L à `q_ref`, peau) | **C2 flexion 1,5°** | flexion **−0,5 → 141°** (1 DDL) | `zones_sous_couche.json` `zones.genou` (côtés cuisse 804 ; tibia 896 nœuds, `largeur_min_par_niveau` 0,562 cm s3) ; `temoins_dans_zones.json` `poses_par_zone.genou` (4 poses, jeu 1,1068 cm) ; gabarits `segments.cuisse.L` / `tibia.L` |
| **aine** (C1) | idem, bassin / cuisse.L | **C1 flexion 0,575°, abduction 2,0°, rotation 0** | flexion **−20,6 → 121,4°**, abduction **−9 → 45,9°**, rotation **−45,9 → 35,9°** (3 DDL) | `zones.aine` (bassin 3 815 ; cuisse 2 278) ; `temoins_dans_zones.json` (6 poses ; `majeur_bout` **estimé dedans**, `temoins_a_mesurer`) ; gabarits `bassin`, `cuisse.L` |
| **aisselle** (B2) | idem, thorax / bras.L | **B2 flexion −2,2°, abduction 18,1°, rotation 0** | flexion **−52,0 → 182,0°**, abduction **0 → 182,0°**, rotation **−62,0 → 92,0°** (3 DDL) | `zones.aisselle` (bras 2 811 ; thorax 5 203) ; `temoins_dans_zones.json` (8 poses, jeux 0,4228 / 0,4236 cm) ; gabarits `thorax`, `bras.L` |
| **poignet** (B4) | **aucune chair, aucune zone** : seul le gabarit d'enveloppe (paires avant_bras, radius, carpe, main, doigts ; `FR3DV2-24-sous-couche.md` § 1.1, « hors de cette passe ») | **B4 = 0, 0, 0** (absent de `q_ref`) | pronation **±81,9°**, flexion **−72 → 81,9°**, inclinaison **−32,1 → 22,1°** (3 DDL) | gabarits `avant_bras.L` (`non convergé`, prudence) et `main.L` (`reporté`, 0,12 cm³) |
| **doigts** (B5) | **aucune** : `doigts.L` est **un seul site**, solidaire de la paume ; B5 n'est pas balayé (`FR3DV2-24-enveloppes.md` § 2.1, l. 135 ; `main.L / doigts.L` = 0 DDL, `FR3DV2-26-main-doigts.md` § 2.3) | B5 au repos | MCP jusqu'à 90,5°, IPP 100,5° (non balayés) | `enveloppes_main_doigts_arret.json` (`doigts.L` arrêté, rien publié) ; `sections_charnieres.json` (pièces contre peau **au repos** seulement) |

### Ce qui deviendrait faux

- **Rien de mesuré ne devient faux en chiffres** hors du coude : aucune mesure de chair, de couche ou de croisement n'a
  été publiée au genou, à l'aine, à l'aisselle, au poignet ou aux doigts.
- **Restent justes** : les enveloppes (`enveloppes.json`, gabarits et cartes ; preuve ci-dessus), la table des
  dégagements (`degagements.json` : os contre os, la chair n'y entre pas), l'**étendue** des zones et leurs largeurs
  (`largeur_min_par_niveau`), les témoins dedans / dehors (`temoins_dans_zones.json` : un lieu de peau, pas une chair).
- **Perd son sens** dans les quatre zones de `zones_sous_couche.json` : le partage par côté, `zones.<z>.attribuee.cotes.<seg>`
  (`noeuds_zone`, `plages`, `noeuds_zone_attribues_a_l_autre_au_repos` = 0). C'est l'appartenance figée à `q_ref`. Dans
  une bande de mélange, un sommet n'a plus un côté mais deux poids. Le nombre reste juste comme lieu de peau ; il est
  faux comme appartenance à un segment.
- **Coude seulement** : `sous_couche_coude.json` et `sous_couche_coude_p2.json`. Leurs verdicts M2 à M6 sont ceux d'une
  couche de 0,21 cm posée entre deux chairs rigides. Le M4 lit la chair rigide de l'os dominant. `chair_coude.json`
  montre la cause.
- **Plan non lancé, atteint** : la passe Blender par zone (`fr3d/checks/sous_couche_passe.py`, `--zone`, § 9.3 :
  « réutilisable tel quel pour le genou, l'aine et l'aisselle »). Les § 2.1, 2.4 et 5.3 de `FR3DV2-24-sous-couche.md`
  posent une nappe sur la silhouette au repos, au-dessus d'une chair rigide. Lancée telle quelle au genou, à l'aine et à
  l'aisselle, la passe se heurterait au même mur qu'au coude.

### Zones touchées, par coût

Au coude, la fenêtre mesurée fait environ −3° / +4° autour de la référence. Avec une fenêtre de quelques degrés, le défaut
mord sur plus de 95 % de chaque plage. Le classement ne change que l'excursion maximale.

| rang | zone | référence | excursion max depuis la réf. | fenêtre où la chair rigide tient `e_min` |
|---|---|---|---|---|
| 1 — réf. neutre, balaie loin | **aisselle** | flex −2,2°, abd 18,1°, rot 0 | 184° (flexion), 164° (abduction), 92° (rotation) | **non calculable sans Blender** ; ordre de grandeur ±2,5–3,5° par axe de flexion (estimation ci-dessous) |
| 1 | **genou** | 1,5° | 139,5° (d'un seul côté : la référence est à la butée d'extension) | estimation **[−0,5° (butée) ; ≈ 3,5–4°]** |
| 1 | **aine** | flex 0,575°, abd 2°, rot 0 | 121° (flexion), 44° (abduction), 46° (rotation) | estimation **±1,1–1,5°** en flexion et en abduction |
| 2 — réf. au milieu de la plage | **poignet** | 0, 0, 0 | 82° de chaque côté (pronation, flexion), 32° (inclinaison) | **non calculable** : le rayon au poignet ne se lit pas dans la carte (`avant_bras.L` : « hors ossature » de t = 0,7 à 1,2). La pronation tord le membre autour de son axe ; le modèle de charnière ne s'y applique pas |
| hors classement — rien de publié | **doigts** | B5 au repos | 90–100° (non balayés) | estimation **±9–15°** (rayon de peau du doigt supposé 0,8–1 cm, **non lu dans un artefact**) ; aucune chair par phalange n'existe |
| référence | **coude** (mesuré) | 17° | 128° | **[13,8–14,5° ; 20,1–21,4°]** (`chair_coude.json`) |

**Estimation, pas mesure.** § 9.5 : la profondeur croît comme la distance à l'axe fois l'angle. Les fenêtres mesurées
au coude donnent un bras de levier ρ = e_min / Δθ = 0,21 / 0,066 rad ≈ 3,2 cm en flexion et 0,21 / 0,051 ≈ 4,1 cm en
extension. C'est **1,0 à 1,3 fois** le rayon de peau du coude, 3,10 cm : médiane des secteurs « silhouette » de la
carte, `segments.bras.L.carte`, t = 1,0. Les autres zones sont mises à l'échelle avec ce même facteur :
- genou : 4,57 cm (`cuisse.L`, t = 1,0) ;
- aine : 8,1 cm (`epaisseur_cuisse` / 2, `mesures_silhouette.json`) ;
- aisselle : 3,6 cm (`epaisseur_bras` / 2).

Cette mise à l'échelle n'est valable que pour une charnière, près de la référence. À l'aisselle, elle est optimiste : la
face thorax / bras est bien plus large que le rayon du bras (la zone y fait 61,5 cm, secteur 2).

## Partie 2 — note de méthode (à valider par Pepper)

**1. Largeur de la bande de transition.** Repère : le centre `c` de l'articulation et l'axe `a` du segment distal au
repos. Ce sont l'axe et les 16 secteurs de 22,5° de la carte des épaisseurs et du § 9.1 bis. Pour un point `x` de chair
au repos, la cote est `λ(x) = (x − c)·a`. La bande d'un secteur est `λ ∈ [λ⁻ ; λ⁺]`.

Bornes :
- **Borne haute : la bande n'entre jamais dans une enveloppe publiée.** Une coque est rigide avec un seul os ; la bande
  tient donc dans l'étendue de la zone de ce secteur (`zones_sous_couche.json`), prolongée dans le volume. Cela donne
  ≥ 0,56 cm aux flancs de la rotule et ≥ 0,85 cm au côté latéral du coude, mais 10 à 31 cm au creux.
- **Plafond de chaque côté** : la moitié de la distance au site voisin suivant. La bande ne touche jamais l'articulation
  suivante.
- **Borne basse : le rayon du membre.** Au pli, la peau doit absorber un arc `R·θ_max`. En deçà de `R` environ, la
  compression dépasse la tolérance de volume (point 3). C'est à mesurer, pas posé.

**2. Loi de mélange.** On pose `s = (λ − λ⁻)/(λ⁺ − λ⁻)` ramené à [0 ; 1], puis `w_B = 3s² − 2s³` et `w_A = 1 − w_B`.
La déformation se fait en quaternions duaux (DQS), comme au § 3 de la sous-couche.
- **Continuité** : aux deux bords, `w` vaut 0 ou 1 et sa dérivée est nulle. La position et la pente se raccordent à la
  chair rigide (et à la coque) : il n'y a ni saut ni pli au bord. Hors de la bande, `w` vaut exactement 1 : c'est la
  règle des bandes de recouvrement du § 3.
- **Pas de changement de segment brutal** : les poids sont calculés **une fois, au repos**, et jamais recalculés selon
  la pose. Aucun sommet ne change d'os quand l'angle varie. L'« appartenance » ne sert plus qu'aux rapports (le poids le
  plus grand).
- Entre deux secteurs, `λ⁻` et `λ⁺` sont interpolés en angle, pour qu'il n'y ait pas de marche d'un secteur à l'autre.

**3. Conservation du volume.** On mesure le volume de la chair comprise entre deux bouchons plans, posés aux bords de la
bande et rigides avec leur os (`V(q)` contre `V(q_ref)`).
- **Mesure** : nombre d'enroulement généralisé sur une grille de 0,25 cm, le pas de `chair_coude`. On compte les mailles
  où ce nombre vaut au moins ½. Ce n'est pas le volume signé : au pli, la peau se touche et un volume signé compterait le
  recouvrement deux fois.
- **Seuil proposé** : `|V(q) − V(q_ref)| / V(q_ref) ≤ 5 %`. C'est un choix à valider, sans source anatomique.
- **Incertitude** : l'aire de peau de la bande fois h/2. Elle est publiée avec le chiffre ; si elle dépasse 5 %, le
  critère n'est pas mesurable à ce pas, et ce sera dit.

**4. Critère de validation.** Il s'applique à chaque pose de la grille et de la table, jusqu'à 145° au coude (jusqu'à la
butée ailleurs). Les deux moitiés de la chair déformée sont `w_A ≥ ½` et `w_B > ½` ; on les mesure comme au § 9.5
(minorant certifié et majorant).
- **Hors du pli antérieur** : la profondeur de croisement chair / chair est ≤ 0,21 cm, et c'est le **majorant** qui
  doit tenir. Un minorant seul ne prouve rien.
- **Pli antérieur** : les secteurs du côté de la flexion. Pour le coude et le genou, ce sont ceux dont la zone est
  large ; leur liste est figée avant la mesure. Le contact y est permis. « Permis » veut dire :
  - la peau d'un côté peut toucher la peau d'en face (distance nulle) ;
  - aucun sommet n'entre dans la chair d'en face de plus de 0,21 cm (même majorant) ;
  - la peau ne traverse pas la peau d'en face (même test que M5).
- **Partout, sans exception** : chair / os ≥ `e_min`.

**Ce que la note ne prétend pas.** Elle ne dit pas qu'une bande de la largeur de la zone suffit à absorber les 2,4 à
3 cm du coude à 145°. Elle ne traite ni la torsion (rotations de l'aisselle et de l'aine, pronation), ni les os qui
entrent dans la chair (pont et fût du coude, 0,76 cm à 145°) : le mélange de la chair ne les corrige pas. À mesurer
avant de savoir si elle marche : le coude d'abord, avec le lanceur du § 9.5 sur la chair déformée (profondeur par angle,
volume, secteurs étroits 0,56 et 0,85 cm). Les autres zones ne viennent qu'après.

## Partie 3 — pilote coude sur la chair déformable (mesure, 2026-12-13)

Note de la partie 2 **validée par Pepper le 13/12/2026**. Le pilote l'implémente au coude et mesure ; il ne corrige
rien d'autre. Aucune enveloppe publiée, aucune butée, aucun seuil, aucun poids existant n'est modifié ; la passe de la
sous-couche n'est pas relancée ; les pièces qui entrent dans la chair sont mesurées, pas corrigées. Artefact :
`fr3d/articulations/chair_deformable_coude.json` (nouveau). Code : `fr3d/checks/chair_deformable.py` (numpy, testé
sans Blender : `tests/test_chair_deformable.py`), `fr3d/blender/chair_deformable_coude.py` (passe),
`fr3d/blender/chair_deformable_coude_lancer.py` (lanceur), `fr3d/blender/chair_deformable_coude_rendu.py` (rendu).

### Ce qui est implémenté

- **La chair du coude `U`** : les points de la silhouette dont l'os le plus proche, parmi tous les sites, est `bras.L`,
  `avant_bras.L` ou `radius.L` — la chair de § 9.5, les deux groupes réunis. Ses faces avec les autres sites (thorax,
  main) restent celles de § 9.5.
- **Bande (point 1)** : repère de la carte de l'avant-bras (`zones_sous_couche.json`, `coude.L.attribuee.anneau` : axe,
  secteur 0 vers −Y, 16 secteurs de 22,5°), lu au repère de `avant_bras.L` à la pose de référence. Par secteur,
  `[λ⁻ ; λ⁺]` = la **bande du pli** de la zone (`bande_du_pli_cm`), coupée à mi-chemin des joints voisins ; entre deux
  centres de secteur, `λ⁻` et `λ⁺` interpolés linéairement en angle.
- **Loi (point 2)** : `w_B = 3s² − 2s³`, `s = clip((λ − λ⁻)/(λ⁺ − λ⁻))`, fonction de la position **au repos**
  seulement ; DQS entre `M_A = T_bras(q)·T_bras(réf)⁻¹` et `M_B = T_k(q)·T_k(réf)⁻¹`, `k` = le site de l'avant-bras
  (`avant_bras.L` ou `radius.L`) le plus proche du point au repos (aux trois poses de la table en pronation, le radius
  ne suit plus l'avant-bras).
- **Moitiés (point 4)** : `A = U ∩ {w_B ≤ ½}`, `B = U ∩ {w_B > ½}`.

### Comment c'est mesuré (même protocole que § 9.5)

- **Appartenance exacte** : le DQS de deux transformations avec le poids `w` est une transformation rigide `S(w)`. Un
  point posé `p` est dans l'image de la moitié `B` s'il existe `w ∈ ]½ ; 1]` avec `w_B(S(w)⁻¹p) = w` et
  `S(w)⁻¹p ∈ U` : une racine d'une fonction d'**une** variable (bords rigides exacts, 48 échantillons, bissection
  40 fois), puis l'appartenance à `U` par les distances **exactes** de § 9.5 (crible lipschitzien, puis BVH). Plusieurs
  racines = un repli de la chair sur elle-même.
- **Profondeur, fourchette** : distance de `p` au bord de l'image de la moitié, bord échantillonné au repos puis posé :
  peau (remaillage 0,25 cm coupé en 16, reposé : rayon de recouvrement `r_peau`), interface `w_B = ½` (grille
  φ × ρ, `r_interface`), faces avec les autres sites (`r_faces` = 0,217 cm). **Minorant** = `min_t (d_t − L·r_t)`
  (`L` = lipschitzien de Φ sur la bande, mesuré à chaque pose, × 1,02) ; **majorant** = `min_t d_t`, valable si Φ est
  injective sur la moitié (le signe du jacobien est publié à chaque pose : `det_min`).
- **Sommets testés** : la peau (remaillage 0,25 cm, les mêmes sommets que § 9.5), l'interface (≈ 0,1 cm, hors des
  os), les faces avec les autres sites. Tolérance `TOL` = 10 µm. Balayage de la flexion au pas de 1° (−1° → 145°, autres
  DDL à la référence), puis 0,1° entre les deux degrés qui encadrent chaque seuil ; les 105 poses de la passe du
  coude (grille k2, k3, table) ; contrôle à la référence (17°).
- **Chair / os** : un sommet testé d'une moitié, posé, dans une pièce d'un site du coude (posée avec son site),
  profondeur exacte pièce par pièce (comme § 9.5).
- **Pièces dans la chair** : les sommets des pièces de l'autre segment, posés avec leur site, dans l'image de la
  moitié (antécédent + fourchette). `FR2_sq_coude_pont.L` et `FR2_sq_coude_fut_avant_bras.L` sont **à part** : la
  colonne « chair/os » qui décide du critère `e_min` les exclut, elles sont rapportées seules.
- **Peau contre peau (pli)** : les triangles de peau posés (remaillage 0,25 cm) qui se coupent, test exact de Blender
  (paires sans sommet commun), une moitié contre l'autre. Le pli antérieur = secteurs **14, 15, 0, 1, 2, 3**, figés dans
  le code avant la mesure (les secteurs « avant » dont la bande du pli fait au moins 10 cm).
- **Volume (point 3)** : la peau de `U` entre deux bouchons plans `λ = min λ⁻` et `λ = max λ⁺` (rigides : poids 0 et 1),
  fermée par les bouchons, posée ; nombre d'enroulement par rayons multi-traversées le long des colonnes d'un réseau
  de pas 0,25 cm, dans les trois directions ; un nœud compte si son enroulement est ≥ 1 dans au moins deux directions
  sur trois (le recouvrement au pli n'est pas compté deux fois). Incertitude = aire de la peau de la bande (posée ou au
  repos, la plus grande) × h/2, rapportée au volume de référence.

### Décisions prises là où la note laisse un choix (dites, pas inventées en silence)

1. **Étendue de la bande d'un secteur = sa « bande du pli »**, pas l'étendue totale `[s_min ; s_max]` : les autres
   bandes du secteur sont séparées par une coupure axiale (≥ 1 cm sans peau de zone), c'est-à-dire par une enveloppe
   publiée ; les traverser violerait la borne haute. Conséquence : le secteur **10** (arrière-latéral) n'a que
   **0,607 cm** (sa largeur totale, coupures comprises, est 9,48 cm). Il est mesuré avec les deux secteurs nommés.
2. **Les 0,56 cm (flancs de la rotule) sont au genou** (`zones_sous_couche.json`, `genou.L`, secteurs 3 et 13) : un
   pilote au coude ne peut pas les mesurer. Les secteurs étroits du coude sont **12 (0,845 cm, latéral)** et **11
   (0,963 cm)** (`sous_couche_passe.SECTEURS_ETROITS`), plus le 10 (0,607 cm, point 1 ci-dessus).
3. **Interpolation angulaire** (note, point 1) : appliquée telle quelle. Entre un secteur étroit et un secteur large
   (12 → 13 : `λ⁻` passe de 4,06 à −6,35 cm en 22,5°), elle donne des pentes de poids très fortes : c'est là que la
   chair déformée se replie (voir « Replis »).
4. **« Prolongée dans le volume »** : les poids valent pour toute la chair de `U`, os compris. L'interface `w_B = ½`
   traverse donc les os du coude (44 432 de ses 104 706 points sont dans un os) ; des pièces de l'avant-bras (bec,
   tenon) sont dans la moitié du bras **au repos**. Ce qui est déjà dans une pièce (ou une moitié) au repos n'est pas
   compté comme une entrée : sans cela, le contrôle à la référence ne donne pas zéro.
5. **« Chair / os ≥ e_min »** lu comme au § 9.5 : la profondeur d'un sommet de chair d'une moitié dans une pièce de
   l'**autre** segment doit rester ≤ `e_min`. La chair qui entre dans les pièces de son **propre** segment (la bande
   quitte son os) est publiée à part (`meme_segment_*`), sans critère.
6. **Pont et fût** (`FR2_sq_coude_pont.L`, `FR2_sq_coude_fut_avant_bras.L`) : retirés de la colonne qui décide
   (`chair_os_hors_pont_et_fut`), rapportés seuls, sans correction.
7. **Bouchons** : deux plans, un par côté (`λ = min λ⁻ = −12,67 cm`, `λ = max λ⁺ = 11,22 cm`), pas un bouchon par
   secteur. Le maillage fermé a de petits trous (1 354 arêtes libres au bord des bouchons ; 714 points de face avec
   d'autres sites entre les bouchons) : le nombre d'enroulement généralisé vaut 0,95–0,98 aux témoins intérieurs,
   d'où le vote 2 directions sur 3.
8. **Incertitude du volume** : formule de la note (aire de la peau de la bande × h/2, la plus grande du repos et de la
   pose). Rapportée à toute la surface du maillage (776 cm²), elle vaudrait 9,7 % et rien ne serait mesurable : la
   formule de la note est la plus favorable.
9. **Fourchette** : le minorant utilise un lipschitzien **local** (σ_max de DΦ aux 8 échantillons posés les plus
   proches, × 1,1) — une estimation, pas une certification comme au § 9.5. Le lipschitzien global (jusqu'à 2 672 à
   145°) est dominé par les replis. Le majorant suppose Φ injective : ce n'est pas le cas partout (voir « Replis »).

### Contrôle à la référence (17°)

Chair / chair : **0** des deux côtés (A dans B : aucun antécédent ; B dans A : 2 sommets d'interface, profondeur 0).
Chair / os : **0**. Pièces dans la chair : **0**. Peau contre peau : **0** paire. Jacobien : det = 1, σ = 1.
**La méthode passe le contrôle.**

### Profondeur chair / chair par angle (balayage 1°, puis 0,1° autour des seuils)

| flexion | A dans B [min ; maj] cm | B dans A [min ; maj] cm | chair/os autre segment, hors pont et fût (avec) | paires de peau A/B qui se coupent (dans le pli) |
|---:|---|---|---|---:|
| −1° | [0 ; 0,219] | [0 ; 0,260] | 0,525 (0,525) | 46 (0) |
| 5° | [0 ; 0,055] | [0 ; 0,116] | 0,324 (0,324) | 31 (0) |
| 15° | [0 ; 0,009] | [0 ; 0,018] | 0,036 (0,036) | 0 |
| **17° (réf.)** | **0** | **0** | **0** | **0** |
| 20° | [0 ; 0,015] | [0 ; 0,002] | 0 (0,040) | 0 |
| 30° | [0 ; 0,112] | [0,017 ; 0,161] | 0,044 (0,272) | 0 |
| 40° | [0,062 ; 0,233] | [0,108 ; 0,378] | 0,142 (0,503) | 62 (0) |
| 50° | [0,454 ; 0,658] | [0,276 ; 0,649] | 0,242 (0,736) | 73 (0) |
| 60° | [0,528 ; 1,254] | [0,412 ; 0,818] | 0,396 (0,753) | 86 (0) |
| 90° | [0,371 ; 1,960] | [0,866 ; 1,925] | 0,737 (0,767) | 106 (0) |
| 100° | [1,814 ; 2,166] | [0,963 ; 1,938] | 0,791 (0,791) | 108 (0) |
| 120° | [1,951 ; 2,065] | [1,494 ; 2,013] | 0,656 (0,760) | 135 (13) |
| 135° | [1,928 ; 2,096] | [1,669 ; 1,931] | 0,444 (0,658) | 185 (78) |
| **145°** | **[1,806 ; 2,065]** | **[1,294 ; 1,937]** | **0,523 (0,725)** | **508 (406)** |

Max du balayage : majorant **2,17 cm** à 99°. Passe du coude (105 poses) : k2 2,12 cm, k3 2,16 cm, table 2,06 cm
(majorant) ; 24/31, 46/59 et 15/15 poses au-delà de `e_min` au majorant.

### Les angles

| | premier croisement (> 10 µm) | dépasse `e_min` (0,21 cm) |
|---|---|---|
| chair/chair, **majorant**, flexion | 17,05° | **31,19°** (secteur 13, peau de l'avant-bras dans le bras) |
| chair/chair, **minorant**, flexion | 26,94° | **46,02°** (sûr : le minorant le dépasse) |
| chair/chair, majorant, extension | 16,77° | **1,55°** (secteur 13) |
| chair/chair, minorant, extension | jamais | jamais (indécis jusqu'à −1°) |
| chair/os autre segment, **hors pont et fût**, flexion | 27,32° | **44,10°** |
| idem, extension | 16,35° | **8,35°** (`FR2_sq_coude_fut_bras.L`, secteur 13) |
| chair/os avec pont et fût, flexion | 17,69° | 27,33° (`FR2_sq_coude_pont.L`) |
| peau contre peau (A/B), flexion / extension | 35,6° / 12° | — |
| peau contre peau **dans le pli** | 113° | — |

À comparer à la chair rigide (§ 9.5) : `e_min` dépassé à 20,1–21,4° en flexion et 13,8–14,5° en extension,
[2,38 ; 2,97] cm à 145°. **La bande recule le seuil de flexion de ≈ 10° (majorant) à 25° (minorant) et baisse le
maximum à 145° d'environ 0,6 à 0,9 cm, mais ne tient `e_min` ni jusqu'à 145°, ni même jusqu'à 46°.**

### Par secteur (premier angle au-delà de `e_min`, flexion ; valeurs à 145°)

| secteur | bande cm | > e_min majorant / minorant | 145° [min ; maj] cm | max du balayage (maj.), angle |
|---:|---:|---|---|---|
| 0 avant (pli) | 20,53 | 136° / 139° | [0,760 ; 0,860] | 0,860, 145° |
| 1 avant (pli) | 10,31 | 145° / — | [0,089 ; 0,224] | 0,224, 145° |
| 2 avant-médial (pli) | 20,58 | 142° / 143° | [0,448 ; 0,547] | 0,547, 145° |
| 3 médial-avant (pli) | 23,89 | 85° / 139° | [0,771 ; 0,871] | 0,871, 145° |
| 4 médial | 3,34 | 38,3° / 46,1° | [0,818 ; 0,918] | 0,918, 145° |
| 5 médial-arrière | 2,62 | 71° / 141° | [0,735 ; 0,838] | 0,838, 145° |
| 6 arrière-médial | 8,29 | 58° / 74° | [0,413 ; 0,673] | 0,733, 108° |
| 7 arrière | 7,37 | 101° / 101° | [0,637 ; 0,970] | 1,037, 144° |
| 8 arrière | 4,12 | 56,5° / 56,5° | [1,667 ; 1,937] | 2,051, 116° |
| 9 arrière | 8,86 | 61° / 98° | [1,806 ; 2,044] | 2,171, 99° |
| **10 arrière-latéral** | **0,607** | **36,1° / 66,1°** | **[1,801 ; 2,065]** | 2,077, 138° |
| **11 latéral-arrière** | **0,963** | **38,3° / 56,1°** | **[0,310 ; 1,705]** | 1,764, 142° |
| **12 latéral** | **0,845** | **42,3° / 46,1°** | **[0 ; 0,181]** | **1,071, 55°** |
| 13 latéral-avant | 2,79 | 31,2° / 46,6° | [1,002 ; 1,155] | 1,224, 117° |
| 14 avant-latéral (pli) | 14,74 | 67,4° / 67,4° | [0,638 ; 0,859] | 1,073, 89° |
| 15 avant (pli) | 16,77 | 100° / — | [0,205 ; 0,285] | 0,285, 145° |

**Secteurs étroits, un par un** (ni élargis, ni entrés dans une enveloppe) : **12 (0,845 cm)** dépasse `e_min` à
42,3° (majorant) / 46,1° (minorant), culmine à **1,07 cm à 55°** et retombe à [0 ; 0,18] cm à 145° ; **11
(0,963 cm)** dépasse à 38,3° / 56,1°, **[0,31 ; 1,71] cm à 145°** ; **10 (0,607 cm)** dépasse à 36,1° / 66,1°,
**[1,80 ; 2,06] cm à 145°** (le maximum de la pose). Ils échouent, comme Pepper l'attendait — mais **les secteurs
arrière 8 et 9 (4,1 et 8,9 cm de bande) échouent autant** (≈ 2 cm) : la largeur de la bande n'est pas la seule cause.

**Pli antérieur** (14, 15, 0, 1, 2, 3, figés) : la profondeur y reste ≤ `e_min` jusqu'à 85° (secteur 3), 67° (14),
≥ 136° pour 0, 1, 2, 15 ; à 145°, 0,22 à 0,87 cm. **La peau y traverse la peau d'en face dès 113°** (4 paires ; 406
à 145°). Le contact permis n'est donc pas tenu au-delà de 113°, ni la profondeur au-delà de 67° (secteur 14).

### Replis de la chair déformée

Le jacobien de Φ est négatif sur une partie de la bande à toutes les poses hors de la référence (peau dense +
interface hors des os, 158 725 points) : 2 614 à 20° (dont 13 de peau), 15 028 à 60°, 24 692 à 145°. Ils sont aux
secteurs latéraux 10–13 et médiaux 3–5, aux transitions entre secteurs de largeurs très différentes (décision 3).
Là, le majorant n'est plus garanti (un échantillon posé peut être dans l'image). **Autour du seuil `e_min` (31°), les
replis de peau sont presque nuls (13 points à 20°) ; le dépassement certain (minorant) est à 46,0°.**

### Pièces qui entrent dans la chair (mesurées à part, sans correction)

| pièce | chair dans la pièce, 145° | pièce dans la chair, 145° [min ; maj] | max du balayage (et pose) |
|---|---:|---|---|
| `FR2_sq_coude_pont.L` | 0,749 cm | [0,495 ; 0,597] | 0,794 cm (63°) |
| `FR2_sq_coude_fut_avant_bras.L` | 0,091 cm | [0,377 ; 0,521] | 0,622 cm (107°) |

Ordre de grandeur inchangé par rapport à la chair rigide (0,76–0,79 cm) : le mélange ne règle pas ces pièces.

### Volume (bande entre deux bouchons, grille 0,25 cm)

Référence : **1 002,2 cm³**. Seuil 5 % ; incertitude = aire de peau de la bande × h/2.

| flexion | volume cm³ | écart | incertitude | verdict |
|---:|---:|---:|---:|---|
| −1° | 1 029,4 | +2,7 % | 3,7 % | indécis |
| 10° | 1 014,3 | +1,2 % | 3,6 % | tenu |
| 20° | 996,3 | −0,6 % | 3,5 % | tenu |
| 30° | 982,1 | −2,0 % | 3,5 % | indécis |
| 60° | 951,0 | −5,1 % | 3,9 % | indécis |
| 100° | 914,2 | −8,8 % | 4,8 % | indécis |
| 110° | 904,6 | −9,7 % | 5,2 % | **non mesurable** |
| **145°** | **868,5** | **−13,3 %** | **6,8 %** | **non mesurable** |

Au-delà de 110°, l'aire de la peau de la bande posée (jusqu'à 549 cm² à 145°, contre 283 au repos : la peau se
plisse) fait passer l'incertitude au-dessus de 5 % : **le volume n'est pas mesurable à ce pas, et c'est dit**. En
deçà, la perte croît régulièrement (−5,1 % à 60°, −8,8 % à 100°) sans que le seuil sorte de la fourchette.

### Rendu (145°)

`docs/FR3DV2-39-chair-deformable-coude-brutes/coude-145_{laterale,anterieure,mediale}.png` (vues brutes de contrôle,
pas des planches) : peau de `U` posée par DQS ; rouge = chair contre chair (minorant > 10 µm, 806 sommets de peau),
bleu = chair contre os (321), violet = les deux, jaune = bande non croisée. Cycles CPU, 16 échantillons.

### Processus

Prep § 9.5 (1 processus, 245 s), prep de la chair déformable (1 processus, 154 s), travail 253 poses (8 processus,
271 s), affinage 171 poses (8 processus, 159 s), rendu (1 processus). Tous BelowNormal ; registres
`lots/<étape>_processus.json` ; **aucun PID vivant après chaque étape** (vérifié par le lanceur, écrit dans
l'artefact : `pid_encore_vivants_apres_toutes_les_etapes = []`). CPU moyen 7,3 s par pose. L'artefact a été
réassemblé une seconde fois par le même lanceur (pour y joindre les registres des deux preps) : toutes les poses
étaient faites, les registres `travail` et `affinage` qu'il porte sont ceux de ce second passage (8 processus qui
relisent les résultats, 14 s et 13 s) ; les durées de calcul ci-dessus sont celles du premier passage.

### Ce que le pilote établit (constat, pas décision — c'est Pepper qui tranche)

- La bande de transition de la note, appliquée telle quelle, **ne tient pas** le critère chair/chair ≤ 0,21 cm
  jusqu'à 145° : dépassé dès **31,2°** au majorant, **46,0°** au minorant ; 145° : **[1,81 ; 2,06] cm**.
- Chair/os (autre segment, hors pont et fût) : `e_min` dépassé à **44,1°** en flexion, **8,4°** en extension.
- Les secteurs étroits 12, 11, 10 échouent (12 : 1,07 cm à 55° ; 11 : 1,71 cm et 10 : 2,06 cm à 145°), et les
  secteurs arrière 8–9 aussi (≈ 2 cm), avec une bande de 4 à 9 cm.
- Pli antérieur : profondeur ≤ 0,21 cm jusqu'à 67° (secteur 14) ; la peau traverse la peau dès 113°.
- Volume : tenu ou indécis jusqu'à 100° (−8,8 % ± 4,8 %), non mesurable au-delà de 110°.
- Les replis viennent surtout de l'interpolation angulaire entre secteurs de largeurs très différentes ; c'est un
  effet de la loi elle-même, qui n'est pas corrigé ici.

## Partie 4 — passe 2 : bande lissée angulairement, porte du jacobien (2026-12-13) — ARRÊT à la porte a

Verdict de Pepper sur la partie 3 : accepté comme mesure, pas comme solution. Ordre demandé : (a) lisser la bande
angulairement, en **réduisant seulement**, porte `det J > 0` partout sur tout le balayage ; (b) seulement ensuite,
l'étape de contact. Base : `main = 5007130`. Le travail a été fait sur le pilote rebasé sur `main` (branche
`fr3dv2-39-chair-coude-p2`, `merge-base` = `5007130d074dcb95f7e0cd1f9b4d0db6f30e9678`), puis reporté par cherry-pick
sur la branche de la PR #47 (une PR par ticket) : `main` = `d19cc45` en contenu, le résultat est le même. Artefact
(nouveau) :
`fr3d/articulations/chair_deformable_coude_p2.json`. Lanceur : `fr3d/blender/chair_deformable_coude_p2_lancer.py`.
Aucune enveloppe publiée, butée, seuil ni poids existant n'est modifié ; l'artefact du pilote n'est pas réécrit.

**Résultat : la porte a échoue. Je me suis arrêté là : l'étape de contact (b), les mesures (c, d) et le rendu (e) ne
sont pas lancés.**

### a. La règle de lissage appliquée

- **Ce qui est borné** : les deux bornes `λ⁻` et `λ⁺` d'un secteur au secteur voisin, `|Δλ⁻| ≤ S` et `|Δλ⁺| ≤ S`
  (donc aussi la largeur, `|ΔW| ≤ 2S`). C'est la pente des bornes, pas seulement celle de la largeur, qui fait le
  repli (voir plus bas) : lisser la largeur en gardant les positions ne change rien au joint 12 → 13.
- **Réduction seule** : `λ⁻'_k = max_j (λ⁻_j − S·d(k, j))`, `λ⁺'_k = min_j (λ⁺_j + S·d(k, j))`, `d` = distance en
  secteurs sur le cercle (`cd.lisser_bornes`). C'est la plus petite réduction qui borne la pente : `λ⁻'` est la plus
  petite fonction ≥ `λ⁻` de pente ≤ `S`, `λ⁺'` la plus grande ≤ `λ⁺`. Chaque bande lissée est **contenue** dans celle
  du pilote : jamais élargie, jamais dans une enveloppe publiée ; les plafonds (demi-distance au joint suivant) sont
  ceux du pilote, inchangés (vérifié par assertion dans le lanceur et par `tests/test_chair_deformable.py`).
- **Fenêtre** : tout le cercle (l'enveloppe lipschitzienne équivaut à propager la borne de voisin en voisin).
- **Bords** : aucun en φ (le cercle est périodique) ; en λ, les plafonds ne bougent pas.
- **Ensuite** : interpolation linéaire en angle entre centres de secteurs, comme le pilote ; smoothstep, DQS, moitiés :
  inchangés.
- **Borne choisie** : `S = 9,0 cm par secteur` (`cd.PENTE_LISSAGE_CM`), fixée avant la mesure réelle. Elle est entre
  la pente minimale atteignable par réduction (`S* = 7,615`, ci-dessous) et les pentes du pilote au joint 12 → 13
  (10,41 sur `λ⁻`, 8,46 sur `λ⁺` ; le maximum du pilote est 13,87, `λ⁻` de 3 à 4).

**Secteurs réduits : 3** (largeur avant → après) :

| secteur | bande du pilote cm | bande lissée cm | largeur avant → après |
|---:|---|---|---|
| 3 médial-avant (pli) | [−12,670 ; 11,221] | [−7,800 ; 11,221] | 23,891 → 19,021 |
| 13 latéral-avant | [−6,349 ; −3,559] | [−4,944 ; −3,559] | 2,790 → 1,385 |
| 14 avant-latéral (pli) | [−8,428 ; 6,316] | [−8,428 ; 5,441] | 14,744 → 13,869 |

Les secteurs étroits 10, 11, 12 ne sont pas touchés (0,607 / 0,963 / 0,845 cm).

### La borne de pente ne peut pas descendre sous 7,615 cm par secteur (fait structurel, pas une mesure)

Les bandes des secteurs **12** (`[4,056 ; 4,901]`) et **13** (`[−6,349 ; −3,559]`) sont **disjointes** : `λ⁻` de 12
est 7,615 cm au-dessus de `λ⁺` de 13. Une réduction ne peut que remonter `λ⁻` et descendre `λ⁺` ; elle ne peut donc
jamais rapprocher ces deux bornes. Toute pente `S ≤ 7,615` vide une bande (`cd.pente_min_faisable`, testé). Entre les
deux secteurs (22,5°, soit ≈ 1,2 cm d'arc à 3 cm de l'axe), pour toute cote `λ ∈ [−3,56 ; 4,06]`, `w_B` passe de 0
(secteur 12) à 1 (secteur 13). En flexion, les deux côtés s'écartent de `θ·|λ|` (jusqu'à ≈ 9 cm à 145°) sur 1,2 cm
d'arc : la chair entre les deux se retourne. **Sous la contrainte « réduire seulement », aucun lissage ne peut tenir
`det J > 0` à ce joint.** Si la chair sous `λ⁻` de 12 et au-dessus de `λ⁺` de 13 appartient bien chacune à une
enveloppe publiée rigide (lecture du pilote, décision 1), c'est même vrai de toute méthode de mélange : deux coques
rigides de deux os différents, voisines de 22,5° et superposées sur 7,6 cm en λ.

### Porte a : det DΦ sur tout le balayage (mesure)

Points testés, dans la bande (0 < w < 1) : peau dense (95 779), interface `w_B = ½` hors des os (61 989) — ce sont eux
qui décident — et, publiés à part, les nœuds de la grille δ_U dans U (2 858, os compris). Flexion −1° → 145° au pas de
1°, autres DDL à la référence ; jacobien par différences centrées (`cd.jacobien`, h = 10⁻³ cm). Contrôle : à la
référence (17°), det = 1,000 partout (les trois ensembles).

**Échec** : det < 0 dès **−1°** (et dès 16°, à 1° de la référence, sur l'interface du secteur 13). **Pire point :
secteur 13, interface, det = −29 516 à 145°.**

Minimum par secteur sur le balayage (peau dense et interface hors os ; premier angle négatif, peau / interface) :

| secteur | det min peau dense | det min interface | det min (décide) | 1er angle < 0 peau / interface |
|---:|---:|---:|---:|---|
| 0 avant (pli) | −70,66 | −3,27 | **−70,66** | 20° / 51° |
| 1 avant (pli) | −0,46 | −8,91 | **−8,91** | 110° / −1° |
| 2 avant-médial (pli) | −71,52 | −12,59 | **−71,52** | −1° / −1° |
| 3 médial-avant (pli) | −28,01 | +0,093 | **−28,01** | 21° / — |
| 4 médial | −5,61 | −0,44 | **−5,61** | 35° / −1° |
| 5 médial-arrière | −10,07 | −18 552 | **−18 552** | 30° / −1° |
| 6 arrière-médial | −0,63 | −20 620 | **−20 620** | 100° / −1° |
| 7 arrière | +0,695 | +0,165 | +0,165 | — |
| 8 arrière | +0,586 | +0,592 | +0,586 | — |
| 9 arrière | +0,529 | −4,99 | **−4,99** | — / −1° |
| 10 arrière-latéral (étroit) | −8,59 | −107,6 | **−107,6** | −1° / −1° |
| 11 latéral-arrière (étroit) | −23,14 | −175,1 | **−175,1** | 23° / 18° |
| 12 latéral (étroit) | −9,28 | −371,7 | **−371,7** | −1° / −1° |
| 13 latéral-avant | −45,99 | −29 516 | **−29 516** | −1° / −1° |
| 14 avant-latéral (pli) | −1,55 | −19,84 | **−19,84** | 59° / −1° |
| 15 avant (pli) | −15,06 | +0,070 | **−15,06** | 24° / — |

Seuls les secteurs arrière **7 et 8** restent positifs. Les secteurs 0 et 2 du pli antérieur se replient aussi (peau
dès 20° et −1°) : leurs voisins ont des `λ⁻` très différents (0 : −12,67 ; 1 : −4,16 ; 2 : −12,00), soit 7,8 à
8,5 cm par secteur, sous la borne `S = 9` — le repli n'est donc pas limité aux transitions étroit → large.

### Sensibilité à la borne de pente (information, ne décide rien)

Peau dense (seul ensemble indépendant de la bande), det min sur −1° → 145° au pas de 4° :

| borne S (cm / secteur) | largeurs réduites | det min | secteur et angle du min | secteurs < 0 |
|---|---|---:|---|---:|
| aucune (bande du pilote) | — | −77,37 | 3, 145° | 13 |
| 12 | 3 | −70,66 | 0, 145° | 13 |
| 10 | 3, 13 | −70,66 | 0, 145° | 13 |
| **9 (retenue)** | 3, 13, 14 | −71,52 | 2, 145° | 13 |
| 8,5 | 0, 3, 13, 14 | −78,69 | 2, 145° | 13 |
| 8 | 0, 3, 12, 13, 14 | −138,4 | 13, 145° | 13 |
| 7,7 | 0, 2, 3, 12, 13, 14 | −613,9 | 13, 145° | 13 |

Aucune borne ne rend le jacobien positif ; en dessous de 9, c'est pire (les bandes rétrécissent, le gradient de `w`
croît). La réduction peut même dégrader un voisin : à `S = 9`, remonter `λ⁻` du secteur 3 (−12,67 → −7,80) creuse
l'écart avec le secteur 2 (−12,00), dont le minimum passe de −8,76 (pilote) à −71,52. Les secteurs 7 et 8 sont les
seuls positifs dans tous les cas.

### Ce qui n'a pas été fait, et pourquoi

- **b (contact), c (mesures), d (pont et fût), e (rendu)** : non lancés. La consigne est explicite (« un seul secteur
  négatif et tu t'arrêtes »). Les mesures de la partie 3 restent les dernières publiées.
- Aucune enveloppe, butée, seuil ni poids existant touché ; `chair_deformable_coude.json` (pilote) n'est pas réécrit ;
  le pilote se rejoue à l'identique (`FR3D_PENTE_LISSAGE` absent = bande du pilote).

### Ambiguïtés de la consigne et décisions prises

1. **« Largeur lissée »** : j'ai borné la pente des **deux bornes** (donc aussi de la largeur). Lisser la largeur seule
   en gardant les centres laisserait le saut de 9,4 cm des centres entre 12 et 13, qui fait le repli.
2. **« Partout »** : la porte décide sur la peau dense et l'interface hors des os (les points de chair du pilote) ; la
   grille δ_U dans U (os compris) est publiée à part. Elle échoue aussi (min −85,7, secteur 11, 145°).
3. **Choix de `S`** : 9, fixé avant la mesure réelle ; la sensibilité montre que le verdict n'en dépend pas.

### Ce qu'il faudrait pour aller plus loin (proposition, c'est à Pepper de trancher)

Le repli vient de la **géométrie des bandes publiées**, pas de la loi d'interpolation. Avec la contrainte « réduire
seulement, jamais dans une enveloppe », il n'y a pas de solution au joint 12 → 13. Il faut lever l'une des deux
contraintes :
- soit **revoir les zones publiées** au joint 12-13 (et 0-1-2) pour que les bandes voisines se recouvrent en λ, avec
  une pente de l'ordre de 1 cm par secteur ;
- soit **une loi de poids qui ne dépend plus de λ seul par secteur**, par exemple des poids harmoniques ou par
  diffusion dans le volume, avec `w = 0 / 1` imposé seulement là où une coque rigide l'exige. Mais si les deux coques
  de 12 et 13 sont bien rigides de deux os différents sur 7,6 cm de λ, aucune loi ne peut éviter le repli.

## Partie 5 — rayon de courbure de la peau par secteur, à −1° et 145° (mesure seule, 2026-12-13)

Addition demandée après le chiffrage des trois voies (A, B, C). **0 Blender, rien de modifié** : aucun code, seuil,
enveloppe, poids, butée ni artefact. Lecture seule :
- le cache de la passe 2 : peau de U, remaillage 0,25 cm, 31 423 sommets, au repos ;
- `chair_deformable_coude.json` ;
- la cinématique publiée.

Le script de mesure est hors dépôt (`outils/courbure.py` de la session) : aucun code n'est ajouté au dépôt.

### Ce qui est mesuré, exactement

- **Peau posée** : DQS avec les poids de la **bande publiée du pilote** (`bande.lo_cm` / `hi_cm`), à chaque degré de
  −1° à 145°. C'est la seule peau posée qu'on sache produire sans Blender.
- **Courbure normale par sommet** : ajustement d'Euler sur le 2-anneau, avec `κ_ij = 2 n·(p_j − p_i) / |p_j − p_i|²`
  et la normale moyenne des triangles posés.
  - **Contrôle de l'estimateur** : cylindre de rayon 3 cm → r = 2,999 cm, courbure axiale −0,0001 ; tore de petit
    rayon 2 cm → κ = 0,501 (attendu 0,5).
- **Les deux replis, séparés** :
  - **repli de largeur** : courbure **axiale**, le long de l'axe du membre transporté par la rotation DQS du sommet ;
    sommets du **cœur** du secteur (|φ − φ_k| ≤ 5,625°). C'est le pli qui absorbe la flexion dans la largeur de la
    bande.
  - **repli de transition** : courbure **circonférentielle**, autour du membre ; sommets du **bord** du secteur
    (5,625° < |φ − φ_k| ≤ 11,25°), là où l'interpolation angulaire raccorde deux bandes de largeurs différentes.
- **Sommets retenus** : ceux qui sont dans la bande du secteur (λ⁻ ≤ λ ≤ λ⁺). Un sommet dont un triangle adjacent est
  **retourné** est exclu ; retourné veut dire que la normale posée et la normale de repos transportée par DQS ont un
  produit scalaire ≤ 0, c'est-à-dire det < 0. Un sommet à normale dégénérée est exclu aussi.
- **Non mesurable** : si plus de la moitié des sommets du secteur sont exclus, ou s'il en reste moins de 5, le
  secteur est déclaré **non mesurable**, avec la raison.
- **r retenu** : `1 / κ` au **90e centile de |κ|**, le décile le plus courbé, puisqu'un pli prend le rayon le plus
  serré. La médiane est donnée à côté.
- **θ** : écart à la référence, |angle − 17°|. Soit 18° (0,314 rad) à −1°, et 128° (2,234 rad) à 145°.
- **Largeur minimale** : 1,5 · r · θ.
- **Largeur disponible** : la bande du secteur **telle que publiée** dans `chair_deformable_coude.json` (pilote). La
  bande lissée de la passe 2 (S = 9) n'est pas utilisée : la voie du mélange est fermée.
- **Angle de croisement** : premier degré, en partant de la référence de chaque côté, où `1,5 · r(θ) · θ` dépasse la
  largeur disponible, avec r **mesuré à cet angle**. Si r devient non mesurable avant, c'est écrit.

**Limites** :
- r est la courbure que **le DQS** donne à la peau, pas le rayon qu'un vrai pli prendrait. À −1°, près du repos, c'est
  surtout la courbure naturelle du membre.
- Les secteurs étroits ont **10 à 23 sommets** dans leur bande (2 à 3 rangées du remaillage). Leur r est donc très
  incertain.

### Tableau 1 — repli de LARGEUR (courbure axiale, cœur du secteur)

r en cm (médiane entre parenthèses) ; « ret. » = sommets retournés / sommets du secteur.

| secteur | W publiée | r à −1° | 1,5·r·θ à −1° | ret. −1° | r à 145° | 1,5·r·θ à 145° | ret. 145° | croisement flexion | croisement extension |
|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 0 | 20,529 | 4,70 (15,0) | 2,21 | 4/845 | 1,63 (5,85) | 5,44 | 160/845 | non atteint | non atteint |
| 1 | 10,309 | 6,34 (11,9) | 2,99 | 0/140 | **non mesurable** : peau retournée 76/140 | — | 76/140 | non mesurable dès 126° (retournée 72/140) | non atteint |
| 2 | 20,579 | 10,25 (30,9) | 4,83 | 0/383 | 2,40 (9,92) | 8,06 | 1/383 | non atteint | non atteint |
| 3 | 23,891 | 8,74 (29,9) | 4,12 | 0/479 | 0,82 (3,62) | 2,75 | 85/479 | non atteint | non atteint |
| **4** | 3,338 | 3,76 (13,0) | 1,77 | 0/42 | 0,65 (8,98) | 2,19 | 11/42 | **34°** | non atteint |
| **5** | 2,622 | 3,53 (11,5) | 1,66 | 0/42 | **non mesurable** : peau retournée 29/42 | — | 29/42 | non mesurable dès 56° (retournée 22/42) | non atteint |
| 6 | 8,291 | 5,65 (13,3) | 2,67 | 0/108 | 2,22 (4,78) | 7,42 | 2/108 | non atteint | non atteint |
| 7 | 7,374 | 3,74 (9,45) | 1,76 | 0/105 | 3,52 (4,88) | 11,81 | 0/105 | **91°** | non atteint |
| 8 | 4,123 | 3,20 (7,49) | 1,51 | 0/63 | 3,44 (4,01) | 11,51 | 0/63 | **64°** | non atteint |
| 9 | 8,863 | 4,82 (11,8) | 2,27 | 0/121 | 3,10 (4,89) | 10,39 | 0/121 | **118°** | non atteint |
| **10** | **0,607** | **non mesurable** : peau retournée 6/10 | — | 6/10 | 2,38 (3,66) | 7,96 | 5/10 | **20°** | **7°** (à 10° de la réf.) |
| **11** | **0,963** | 0,28 (1,40) | 0,13 | 0/23 | **non mesurable** : peau retournée 22/23 | — | 22/23 | non mesurable dès 43° (retournée 13/23) | non atteint |
| **12** | **0,845** | 0,57 (1,52) | 0,27 | 7/17 | 6,27 (9,64) | 21,0 | 8/17 | **78°** | non atteint |
| **13** | 2,790 | 1,48 (16,0) | 0,70 | 0/93 | **non mesurable** : peau retournée 62/93 | — | 62/93 | non mesurable dès 114° (retournée 49/93) | non atteint |
| 14 | 14,744 | 8,75 (26,6) | 4,12 | 0/402 | 0,95 (5,04) | 3,19 | 16/402 | non atteint | non atteint |
| 15 | 16,771 | 8,76 (19,6) | 4,13 | 1/397 | 0,74 (3,80) | 2,47 | 1/397 | non atteint | non atteint |

### Tableau 2 — repli de TRANSITION (courbure circonférentielle, bords du secteur)

| secteur | W publiée | r à −1° | 1,5·r·θ à −1° | ret. −1° | r à 145° | 1,5·r·θ à 145° | ret. 145° | croisement flexion | croisement extension |
|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 0 | 20,529 | 3,34 (5,62) | 1,57 | 3/827 | 2,40 (5,99) | 8,06 | 103/827 | non atteint | non atteint |
| 1 | 10,309 | 2,01 (4,05) | 0,95 | 0/135 | 0,37 (3,00) | 1,22 | 48/135 | non atteint | non atteint |
| 2 | 20,579 | 2,07 (5,09) | 0,98 | 1/391 | 1,29 (6,39) | 4,33 | 36/391 | non atteint | non atteint |
| 3 | 23,891 | 2,47 (5,34) | 1,16 | 0/426 | 1,21 (6,17) | 4,05 | 93/426 | non atteint | non atteint |
| **4** | 3,338 | 2,25 (3,11) | 1,06 | 0/79 | 3,33 (10,5) | 11,14 | 6/79 | **71°** | non atteint |
| **5** | 2,622 | 2,04 (2,74) | 0,96 | 0/43 | 1,97 (4,66) | 6,60 | 22/43 | **108°** | non atteint |
| 6 | 8,291 | 1,87 (3,90) | 0,88 | 0/116 | 0,82 (3,63) | 2,75 | 18/116 | non atteint | non atteint |
| 7 | 7,374 | 2,56 (5,11) | 1,21 | 0/104 | 1,86 (5,35) | 6,23 | 0/104 | non atteint | non atteint |
| 8 | 4,123 | 1,39 (2,52) | 0,65 | 0/57 | 1,46 (2,89) | 4,88 | 0/57 | **115°** | non atteint |
| 9 | 8,863 | 1,42 (2,83) | 0,67 | 0/120 | 1,47 (2,65) | 4,94 | 0/120 | non atteint | non atteint |
| **10** | **0,607** | 1,52 (2,28) | 0,72 | 0/10 | 1,33 (3,33) | 4,45 | 0/10 | **28°** | **0°** (à 17° de la réf.) |
| **11** | **0,963** | 1,91 (6,81) | 0,90 | 0/22 | 2,64 (4,63) | 8,86 | 8/22 | **33°** | non atteint |
| **12** | **0,845** | 2,10 (2,34) | 0,99 | 0/18 | 1,78 (2,17) | 5,95 | 6/18 | **34°** | **1°** (à 16° de la réf.) |
| **13** | 2,790 | 3,07 (4,29) | 1,45 | 0/93 | 4,21 (6,27) | 14,11 | 1/93 | **47°** | non atteint |
| 14 | 14,744 | 2,89 (3,81) | 1,36 | 0/390 | 1,26 (6,62) | 4,21 | 3/390 | non atteint | non atteint |
| 15 | 16,771 | 3,09 (4,75) | 1,45 | 0/395 | 2,89 (10,5) | 9,67 | 3/395 | non atteint | non atteint |

### Lecture

- **Secteurs étroits 10, 11, 12** :
  - **en transition**, les trois croisent en flexion, à 28° / 33° / 34° ; en extension, le 10 et le 12 croisent à
    17° et 16° de la référence. À 145°, il faudrait 4,5 / 8,9 / 6,0 cm, pour 0,607 / 0,963 / 0,845 cm publiés ;
  - **en largeur** :
    - le 10 croise à 20° en flexion et à 10° de la référence en extension ; il demande 8,0 cm à 145° ;
    - le 12 croise à 78° ; il demande 21 cm à 145°, mais c'est le secteur de la percée de la charnière, où la peau
      tourne dans son plan plus qu'elle ne plie, et 8 de ses 17 sommets sont retournés ;
    - le 11 **ne croise pas** avant de devenir non mesurable (retourné à plus de la moitié dès 43°, 22/23 sommets à
      145°) : son r n'est mesuré que là où la peau tient encore.

  **L'enveloppe y est structurellement trop étroite** : en transition, la largeur minimale dépasse la bande publiée
  dès 28-34° dans les trois secteurs. Et en largeur, le 10 et le 12 croisent, tandis que le 11 se retourne avant. C'est
  la donnée que demandait C. Les effectifs (10 à 23 sommets par bande) rendent r incertain, mais l'écart est d'un
  facteur 7 à 25 à 145° : il ne tient pas à l'incertitude.
- **Secteur 4** (médial, à la percée de la charnière) : bande de 3,34 cm. Croisement à 34° en largeur, à 71° en
  transition.
- **Secteur 5** : bande de 2,62 cm. En largeur, il est retourné à plus de la moitié dès 56° : non mesurable au-delà,
  et pas de croisement avant. En transition, croisement à 108°.
- **Secteur 13** : bande de 2,79 cm.
  - En **transition**, croisement à **47°** (14,1 cm demandés à 145°).
  - En **largeur**, pas de croisement avant 114°, mais la peau y est retournée à 67 % à 145° (non mesurable dès
    114°).
- **Pli antérieur** (0, 1, 2, 3, 14, 15) et 6 : la largeur publiée (10 à 24 cm) couvre 1,5·r·θ dans les deux
  mécanismes, jusqu'à 145°, sauf le 1, retourné à 54 % à 145° en largeur.
- **Arrière 7, 8, 9** : en largeur, croisement à 91° / 64° / 118° ; le 8 croise aussi en transition (115°).
- **Ce qui est retourné n'est pas mesuré.** Aux angles et secteurs marqués « non mesurable », la peau DQS est déjà
  repliée (det < 0, comme la porte a l'a montré). Son rayon de courbure n'a pas de sens, et il n'est pas estimé.
