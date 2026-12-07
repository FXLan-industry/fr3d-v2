# FR3DV2-4 — étape 5, PR B : hanche C1, genou C2, cheville C3

Branche `fr3dv2-4-etape5-pr-b`, partie de `main = 8158851` (PR A fusionnée). Tous les chiffres sortent de scripts du
dépôt, cités à chaque fois ; une valeur qui n'en sort pas est écrite « à mesurer ». H = 160,00 cm.

## 1. Avant les hanches : la rotation interne d'épaule, rejouée contre la chaîne actuelle (commit 1)

**Le défaut.** La scène de l'étape 3 (`fr3d/blender/scene_epaule_poignet.py`) montait encore la taille, l'abdomen et
le cou de Dummy 13 — trois pièces retirées de l'ossature depuis l'étape 4 (A1 et A4 les remplacent). Avec la hanche
avancée de la PR A, l'abdomen incliné de 6,32° venait à **0,0345 cm** de l'avant-bras en rotation interne : un
chiffre mesuré contre une pièce qui n'existe plus.

**Ce qui change.** La scène monte la chaîne actuelle : colonne A1 (bassin avancé, y = −9,70 cm), cou A4, tête de
Dummy 13 avancée sur l'axe du cou (4,75 cm), taille / abdomen / cou de Dummy 13 retirés (`RETIRES`, consigné dans
l'artefact). Rien d'autre ne bouge : même butée (61,97°), même pose (coude 90°).

| rotation interne d'épaule, coude 90° (`mesures_b2_b4.json`) | main 8158851 | commit 1 |
|---|---:|---:|
| membre / tronc, G = D | 0,0345 cm | **0,4236 cm (0,0026 H)** |
| paire la plus proche | `D13_forearm.L / D13_abdomen` | **`D13_upper_arm.L / D13_chest`** (bras / poitrine de Dummy 13) |
| première collision du membre avec le corps | 62,16° | 65,44° |

**0,4236 cm ≥ 0,42 cm (FR3DV2-6) : rien à corriger.** La marge est la même que dans la scène de l'étape 4
(l'assemblage réel), par la même paire : les deux scènes disent maintenant la même chose. Elle reste mince
(0,0036 cm au-dessus du minimum) et c'est désormais le bras contre la poitrine qui la fixe, plus le tronc bas.

Autres chiffres de la scène qui bougent (même cause : tronc et tête de la chaîne actuelle ; information) :
membre / tête au repos 9,05 → 11,10 cm ; en flexion 7,43 → 7,95 cm, en abduction 6,91 → 7,40 cm (bras / tête de Dummy
13 avancée, au lieu du cou de Dummy 13) ; main seule / corps en flexion du poignet 13,32 → 13,97 cm (main / plateau de
la rotule r3 de A1 au lieu de l'abdomen).

**Contrôle** `B2_epaule 5ter.` (`fr3d.checks.epaule.controle_rotation_interne_chaine`) : la scène ne monte aucune des
pièces retirées, la paire la plus proche n'en contient aucune, membre / tronc ≥ 0,42 cm des deux côtés.
Preuve du rouge (artefact de main passé au contrôle) :

```
[main 8158851] 5 erreur(s)
    - la scène monte encore D13_waist, D13_abdomen, D13_neck : ce n'est pas la chaîne actuelle (A1, A4)
    - L : paire D13_forearm.L / D13_abdomen — une pièce hors de la chaîne actuelle
    - L : rotation interne 61.969°, membre / tronc 0.0345 cm < 0.42 cm (FR3DV2-6)
    - R : paire D13_forearm.R / D13_abdomen — une pièce hors de la chaîne actuelle
    - R : rotation interne 61.969°, membre / tronc 0.0345 cm < 0.42 cm (FR3DV2-6)
[commit 1] 0 erreur(s)
```

Tests : `tests/test_epaule_poignet.py::TestE5terRotationInterneChaineActuelle` (artefact de main rouge, marge 0,41 cm
rouge, artefact vert et paire nommée).

Rejouée une seconde fois après les trois liaisons (§6) : **0,4236 cm, même paire** — C1 ne s'en approche pas.

## 2. Ce qui est construit, et où sont les chiffres

| | fichier | fiche |
|---|---|---|
| C1 hanche — rotule à coque ajourée (le mécanisme de B2), axe polaire = axe mécanique | `fr3d/articulations/c1_hanche.py` | `docs/modules/C1-hanche.md` |
| C2 genou — charnière, axe 2,5 mm derrière la ligne de charge, vis de serrage | `fr3d/articulations/c2_genou.py` | `docs/modules/C2-genou.md` |
| C3 cheville — talo-crurale puis sous-talienne oblique (42° / 23°) | `fr3d/articulations/c3_cheville.py` | `docs/modules/C3-cheville.md` |
| repères communs, coupes des membrures de Dummy 13 | `fr3d/articulations/jambe.py` | |
| scène (Dummy 13 + A1, A4, B2, B3, B4, C1, C2, C3) | `fr3d/blender/scene_jambes.py` -> `fr3d/articulations/mesures_c1_c3.json` | |
| contrôles | `fr3d/checks/jambe.py`, `build.py` (`C1/C2/C3 0.` à `5.`, `C2_genou 3.`) | `tests/test_jambe.py` |

Raccord à Dummy 13 (`fr3d/blender/jambes.py`, commun à toutes les scènes) : pièce de hanche, clip de genou et pièce de
cheville de Dummy 13 retirés ; barre de bassin coupée à x = ±0,47 (ses billes de Ø 7,1 cm à 1,60 m partent) ; cuisse
coupée à y = 0,60 et 1,85, tibia à y = −0,60 et −2,20 (plages vides de sommets relevées sur les STL ; plan refusé s'il
porte un sommet ; coupe refermée, contrôlée) ; les fûts des modules entrent de 1,0 cm dans les moignons. Les membrures
de Dummy 13 ne bougent pas : **aucun réglage de l'ossature n'a changé** (`d13.Reglages` inchangé).

Décisions tranchées, écrites :

- **C1 — adduction « à mesurer »** ; protocole : **l'autre jambe est fixée au repos (debout)** pendant toutes les
  mesures. Valeur atteinte : premier contact à **11,38°** (`D13_shin.L / D13_shin.R`) ; butée posée à **9,0°**, avant ce
  contact (contrôle : dans [contact − 5° ; contact[).
- **C1 — centre à y = −9,70 cm, meilleure estimation à ± 1,59 cm** (PR A), écrit dans la fiche.
- **C2 — « charnière + vis » : vis de serrage**, pas de rotation axiale du tibia (ce serait un second DDL).
- **C2 — « tenue » géométrique** : la chaîne n'a pas d'effort ; on vérifie l'axe derrière la ligne de charge (distance
  signée **+0,2496 cm**) et la butée d'extension (0,5° au-delà du repos, sur `pont_butee`).
- **C2 — valgus mesuré sur l'axe** : 0° à l'horizontale, 0° à la perpendiculaire de l'axe mécanique ; une charnière n'a
  pas de valgus ; l'angle visible des cuisses est renvoyé aux coques.
- **C3 — deux axes en série** (talo-crurale puis sous-talienne), pas un cardan ; axe d'inversion 42° au-dessus de
  l'horizontale, 23° en dedans (Inman 1976).
- **C3 — asymétrie mesurée, écrite** : silhouette 8,25 cm (G) / 8,50 cm (D), plateau de 0,7 cm ; ossature 8,27 cm des
  deux côtés ; écarts −0,02 / +0,23 cm, dans le plateau : **la pièce commune tient**.

## 3. Amplitudes et dégagement à chaque butée

G = D partout (mesuré des deux côtés). « Jambe » = ce que le mouvement fait tourner contre tout le reste (tronc, bras,
autre jambe au repos, même jambe), pièces de la liaison côté fixe exclues (leur contact EST la butée, relevé à part) ;
pour C1, la coque de hanche est retirée du côté mobile : sphère autour de son centre, elle garde **1,28 cm** à la barre
de bassin dans toutes les poses (1,10 cm en adduction et rotation) — distance minimale os contre os, positive partout.

| butée | cible | mesurée | surface de butée | jambe–corps | paire (du maillage) |
|---|---:|---:|---|---:|---|
| C1 flexion | 120° | **121,4°** | `fut_femur / butee_flexion` | 7,68 cm (0,0480 H) | `D13_thigh.L / D13_forearm.L` |
| C1 extension | 20° | **20,6°** | `fut_femur / butee_extension` | 2,93 cm (0,0183 H) | `D13_thigh.L / D13_hand.L` |
| C1 abduction (bras écarté de 10,5°) | 45° | **45,9°** | `coque_pole / tige` | 0,34 cm (0,0022 H) | `D13_thigh.L / D13_hand.L` |
| C1 adduction (autre jambe au repos) | à mesurer | **9,0°** | `coque_fond / tige` | 2,68 cm (0,0167 H) | `D13_shin.L / D13_shin.R` |
| C1 rotation interne (genou 90°) | 35° | **35,9°** | `coque_bande / tige` | 3,39 cm (0,0212 H) | `D13_thigh.L / D13_hand.L` |
| C1 rotation externe (genou 90°) | 45° | **45,9°** | `coque_bande / tige` | 5,00 cm (0,0312 H) | `D13_thigh.L / D13_hand.L` |
| C2 flexion | 140° | **141,0°** | `fut_tibia / pont_butee` | 1,14 cm (0,0071 H) | `D13_shin.L / D13_thigh.L` |
| C2 extension | 0° | **0,5°** | `bec / pont_butee` | 7,54 cm (0,0471 H) | `FR2_sq_genou_bec.L / D13_thigh.L` |
| C3 flexion dorsale | 20° | **21,0°** | `bec_dorsal / pont_butee` | 4,35 cm (0,0272 H) | `FR2_sq_cheville_bec_dorsal.L / D13_shin.L` |
| C3 flexion plantaire | 50° | **51,0°** | `bec_plantaire / pont_butee` | 4,29 cm (0,0268 H) | `FR2_sq_cheville_bec_plantaire.L / D13_shin.L` |
| C3 inversion | 20° | **21,25°** | `pont_st / bec_inversion` | 0,56 cm (0,0035 H) | `FR2_sq_cheville_joue_st_avant.L / FR2_sq_cheville_joue_mediale.L` |
| C3 éversion | 20° | **21,25°** | `pont_st / bec_eversion` | 0,56 cm (0,0035 H) | idem |

**Abduction et bras pendant** (comme l'inclinaison du tronc à l'étape 4) : la cuisse touche la main à **19,0°** ; à la
butée, l'épaule écarte le bras de **10,5°** (9,94° nécessaires, mesuré). Sans cet écart, la scène sortait en rouge (§7).

Poses fonctionnelles (aucun contact entre pièces d'os différents) — jambe–corps G / D : assise 4,03 / 4,03 cm,
à genoux 3,44 / 3,44 cm, fente 4,03 / 2,93 cm (paires main / cuisse).

## 4. Les écarts de profondeur, résorbés par la liaison

| y (cm) | ossature avant (PR A) | après construction | silhouette | écart résiduel |
|---|---:|---:|---:|---:|
| genou (z 42,00) | −6,62 | **−7,26** | −7,51 | **+0,25** = le recul voulu de l'axe |
| cheville (z 8,27) | −6,62 | **−5,63** | −5,63 | **0,00** |

## 5. Dégagement par butée, en JSON pour FR3DV2-24

`fr3d/articulations/mesures_c1_c3.json`, section **`degagement`** : `C1_hanche` / `C2_genou` / `C3_cheville` -> côté ->
mouvement -> `butee_deg`, `cm`, `H`, `paire`, `cible`, `pose`, `segment_cm`, `segment_H`, `segment_paire`, `bras`.
Même structure que `mesures_b2_b4.json` (module / côté / mouvement, cm, paire telle que sortie du maillage) ; `pose` est
la pose de jambe à rejouer (`fr3d.blender.jambes.matrices_jambe`), `bras` l'abduction d'épaule posée quand le bras
gêne. 24 entrées. Contrôle `C1/C2/C3 4.` : entrées complètes, cm > 0, H = cm / 160, paires = deux pièces du maillage
(un libellé de confort est refusé), section identique aux mesures de butée.

## 6. Non-régression : scènes des étapes 2 à 4 rejouées après les trois liaisons

Les quatre scènes montent désormais C1 / C2 / C3 (et, à l'étape 2, la chaîne actuelle du tronc A1 / A4) ; relancées,
aucune erreur de scène. Avant = `main 8158851` (commit 1 pour l'épaule). Comparaison exhaustive des feuilles numériques
des quatre JSON : seuls les chiffres ci-dessous bougent.

| chiffre acquis | avant | après | écart | explication |
|---|---:|---:|---:|---|
| contact main–cuisse au repos (étape 4) | 3,44 cm | **3,44 cm** | 0 | même paire `D13_hand / D13_thigh` |
| inclinaison du tronc, bras pendant (étape 4) | 9,71° | **9,71°** | 0 | |
| jeu main–hanche (B3) | 3,44 cm | **3,44 cm** | 0 | même paire (main / cuisse) |
| hauteur totale | 160,00 cm | **160,00 cm** | 0 | |
| segment hanche -> thorax | 22,91 cm | **22,91 cm** | 0 | |
| angle de port B3 (extension ; prono-supination à fond) | 15,00° | **15,00°** | 0 | |
| rotation interne d'épaule, membre / tronc | 0,4236 cm | **0,4236 cm** | 0 | `D13_upper_arm / D13_chest` |
| poignet / corps, minimum (étape 3) | 8,33 cm | **8,33 cm** | 0 | tenon de coude / poitrine |
| jeu avant-bras–hanche (B3) | 3,09 cm | **3,79 cm** | +0,70 | la pièce de hanche de Dummy 13, la plus proche de l'avant-bras, n'est plus montée |
| haut / bas du corps, rotation du tronc à fond (étape 4) | 2,99 cm | **3,64 cm** | +0,65 | même paire main / cuisse : le haut de la cuisse de Dummy 13 (fenêtre de hanche, 10,3 cm) est coupé, remplacé par le fût de C1 (Ø 2,2 cm) |
| haut / bas du corps, inclinaison du tronc à fond (étape 4) | 0,674 cm | **0,698 cm** | +0,024 | même cause, même paire |
| poignet / bassin, poignet / cuisse, par cible (étape 3) | 14,63 / 22,94 cm | **12,97 / 15,24 cm** | −1,66 / −7,70 | nouvelles paires : la butée de flexion et la coque de C1 sont plus près de l'avant-bras plié que la barre de bassin et la cuisse ; le minimum ne change pas |
| main seule / corps, extension du poignet (étape 3) | 21,25 cm | **20,70 cm** | −0,55 | même cause (main / butée de flexion de C1) |
| bas de l'ossature (longueurs) | 3,52 cm | **1,20 cm** | −2,31 | le pied de C3 remplace la pièce de cheville de Dummy 13 ; au-dessus du sol (contrôlé) ; le haut ne bouge pas |

## 7. Contrôles et preuve du rouge

| # | contrôle (`python build.py`) | exigence | test rouge sans le correctif (`tests/test_jambe.py`) |
|---|---|---|---|
| 1 | `C1/C2/C3 1.` | amplitudes ; adduction avant le contact avec l'autre jambe | `test_ancienne_hanche_rouge`, `test_adduction_apres_le_contact_rouge` |
| 2 | `C1/C2/C3 2.` | aucun contact à aucun fond de course, paire nommée, scène aux butées, surface dédiée | `test_contact_rouge`, `test_butee_sur_une_surface_dediee` |
| 3 | `C2_genou 3.` | axe 2–3 mm derrière la ligne, valgus nul, pas d'hyperextension | `test_axe_derriere_la_ligne_de_charge`, `test_pas_d_hyperextension` |
| 4 | `C2_genou 3.` | profondeurs genou / cheville après construction | `test_profondeurs_resorbees_par_la_liaison` |
| 5 | `C1/C2/C3 4.` | dégagement JSON | `TestDegagement.test_rouge` |
| 6 | `C1/C2/C3 5.` | poses fonctionnelles sans contact | `test_poses_fonctionnelles` |
| 7 | `C1/C2/C3 0.` | artefact à jour | `test_artefact_a_jour` |
| 8 | contrôles propres | sections au diamètre du membre, jeux non nuls | `test_section_au_diametre_du_membre`, `test_jeu_non_nul` |

**Rouge sur la scène** : la première passe de `scene_jambes.py` (bras pendant en abduction) est sortie en code 1 :

```
C1_hanche L abduction : contact os contre os à la butée (D13_thigh.L / D13_hand.L)
C1_hanche L abduction : contact D13_hand.L / D13_thigh.L
C1_hanche R abduction : contact os contre os à la butée (D13_thigh.R / D13_hand.R)
C1_hanche R abduction : contact D13_hand.R / D13_thigh.R
```

**Rouge sur les contrôles** (mêmes fonctions que le build, état d'avant, puis livraison : 0 erreur partout) :

```
[1. amplitudes — hanche d'essai de main, adduction au-delà du contact] 2 erreur(s)
    - C1_hanche adduction : butée 12.0° hors de [contact − 5.0° ; contact [ (premier contact avec le corps à 11.38°)
    - C1_hanche flexion : butée mesurée 69.5° < amplitude visée 120.0°
[3. genou — axe sur la ligne (0 mm)] 1 erreur(s)
    - axe du genou à +0.0000 cm de la ligne hanche–cheville (attendu 0.2 à 0.3 cm derrière)
[4. profondeurs — ossature de main (genou et cheville à −6,62)] 2 erreur(s)
    - cheville : écart résiduel -0.9876 cm (ossature -6.62, silhouette -5.63)
    - genou : écart résiduel +0.8966 cm, attendu le recul de l'axe +0.25 cm (ossature -6.62, silhouette -7.51)
[5. dégagement — libellé de confort, fraction de H fausse] 2 erreur(s)
    - dégagement C1_hanche R flexion : fraction de H 0.5 != 1.277 / 160.0
    - dégagement C3_cheville L inversion : paire 'pied / jambe' — pas deux pièces du maillage
[6. C2 — butée d'extension à 3° (hyperextension)] 1 erreur(s)
    - butée d'extension 3.0° : hors de ]0 ; 1°] (jeu de butée, pas d'hyperextension)
```

## 8. Planches

`content/rendus/FR3DV2-4-passe-6/` (`fr3d/blender/rendu_jambes.py`, 128 échantillons) — 15 planches, PNG maître +
`-web.jpg` 1 600 px, corps entiers, aucune coque, aucun gros plan :

- **hanche** : `face-max-hanche.png`, `trois-quarts-max-hanche.png`, `profil-max-hanche.png` ;
- **genou + cheville** : `face-max-jambe.png`, `trois-quarts-max-jambe.png`, `profil-max-jambe.png` ;
- **poses fonctionnelles** : `<vue>-90-assise.png`, `<vue>-140-genoux.png`, `<vue>-90-fente.png`.

Contrôle automatique (cercles vides ≤ 1,6 × R_CERCLE, étiquettes dans la marge grise, traits courts hors du tronc, du
bassin et des cuisses, garde de 12 px) : **15 × « 0 erreur(s) »** (sortie complète dans le commentaire du ticket) ;
rouge : la première mise en page des poses, refusée (9 planches × 2 erreurs, « sort du cadre (1800 x 1640) »).
Relevé retesté par `tests/test_planches_etiquettes.py::PlanchesEtape5PrB`.

Tout rejouer :

```
blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/scene_jambes.py -- \
    --refs <références Dummy 13> --bundle <human_base_meshes_bundle.blend> \
    --sortie out/jambes/scene.blend --mesures fr3d/articulations/mesures_c1_c3.json
# idem scene_coude.py, scene_longueurs.py, scene_epaule_poignet.py, scene_colonne_cou.py
blender -b out/jambes/scene.blend --python-exit-code 1 --python fr3d/blender/rendu_jambes.py -- \
    --dossier content/rendus/FR3DV2-4-passe-6 --echantillons 128
python build.py
```

## 9. Ouvert (dettes assumées, « à mesurer »)

- Profondeur de hanche : ± 1,59 cm non réduite (PR A).
- Pied : tête des métatarsiens à 73 % de la longueur du pied (proportion usuelle, non mesurée) — avec C4.
- Mouvements combinés (flexion + rotation de hanche, inversion en flexion plantaire…) : à mesurer.
- Abduction de hanche bras pendant : 19,0° ; au-delà l'épaule écarte le bras — question de coques.
- Adduction : 9,0° sous le protocole « autre jambe au repos » ; jambes croisées : à mesurer (autre protocole).
- Planches des étapes 2 à 4 non rendues à nouveau (jambes de Dummy 13 à l'image) ; artefacts à jour.
- C1, C2, C3 restent `provisoire` jusqu'à validation sur images.
