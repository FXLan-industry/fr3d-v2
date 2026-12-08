# FR3DV2-4 — étape 8, PR C : synthèse des dégagements, passe 10, cadre sur l'ossature, proposition de statuts

Branche `fr3dv2-4-etape8-prc`, partie de `origin/main = f3c5883` (PR B, #20). H = 160,00 cm. Troisième et dernière PR
de l'étape 8 (PR A : contrôles et ligne de base ; PR B : B5 dans les scènes, dégagement étendu, passe 9).

**Règle de la PR : aucun chiffre mesuré ne bouge.** Aucune scène n'est rejouée. La table des dégagements gagne des
champs (avant / après, bornes), aucune de ses 19 601 feuilles ne change (comparaison à `f3c5883`, § 7). Aucune planche
des passes 1 à 9 n'est re-rendue : c'est contrôlé par empreinte (§ 6). **Aucun statut ne passe à `validé`** : § 8 est
une proposition, Tony juge sur les images.

Commandes : `python build.py --sans-blender` (CI) et `python build.py`. Contrôles nouveaux : `étape 8 — 11.` à
`— 13.` (`controles_etape8_prc` de `build.py`) ; code : `fr3d/checks/degagement.py` (vue, bornes),
`fr3d/render/cadrage.py` (cadre), `fr3d/render/publiees.py` (passes gelées), `fr3d/render/vues.py` (planche
d'ensemble), `fr3d/blender/planche_ossature.py` (passe 10) ; tests : `tests/test_etape8_prc.py` (chaque contrôle y a
son rouge, § 9).

Côté de référence : le **gauche** (et le tronc), comme en PR B.

## 1. La synthèse pour FR3DV2-24 : une vue de la table, pas une seconde table

`fr3d/articulations/degagements_vue.md` : les **326 entrées** de `fr3d/articulations/degagements.json` triées du plus
serré au plus large (à égalité : module, côté, mouvement, paire), une ligne par entrée. Colonnes : rang, distance (cm),
module, côté, mouvement, paire, nature (radiale / locale ; « à mesurer » pour C1–C4 et B5), classe (intrinsèque /
conditionnelle, avec les articulations du chemin et leur pose), provisoire (pièces `D13_*` de la paire), incertitude du
centre de hanche (± 1,59 cm ; **sous** quand la distance est plus petite), avant / après (ligne de base → publié, cause).

Ce qui en fait une vue et non une donnée :

- elle est **générée** (`cd.vue_texte(table)`), par la même commande que la table (`python -m fr3d.checks.degagement
  --ecrire`), en-tête « VUE GÉNÉRÉE, NE PAS ÉDITER » ; aucune cellule n'y est saisie ;
- le build la **régénère et exige l'égalité** (`étape 8 — 11.`) : une vue éditée à la main, ou une table changée sans
  régénérer la vue, est rouge ;
- pour citer un chiffre, on cite la table (`fr3d/articulations/README.md`).

Les 15 plus serrées, côté gauche et tronc (sortie de `étape 8 — 9.`, inchangée depuis la PR B) :

| cm | module, mouvement | paire | nature, classe |
|---:|---|---|---|
| 0,1601 / 0,1604 | C4 extension / flexion | `orteils_joue_mediale / cheville_avant_pied` | à mesurer, intrinsèque |
| 0,2467 | B5 majeur MCP flexion | `main_majeur_bout / D13_thigh` | à mesurer, conditionnelle, **provisoire, sous l'incertitude de hanche** |
| 0,3171 (×4) | B5 IPP flexion, quatre doigts | `p2 / p1` | à mesurer, intrinsèque |
| 0,3466 (×4) | B5 MCP flexion, quatre doigts | `p1 / mc` | à mesurer, intrinsèque |
| 0,3594 | B5 annulaire MCP flexion | `main_annulaire_bout / D13_thigh` | à mesurer, conditionnelle, provisoire, sous l'incertitude |
| 0,4095 | B3 flexion (et flexion + pronation) | `D13_forearm / D13_upper_arm` | locale, intrinsèque, provisoire |
| 0,4228 | B2 rotation externe | `D13_upper_arm / D13_chest` | locale, intrinsèque, provisoire |

Résumé de la table (inchangé) : 326 entrées, 190 au format étendu, 168 provisoires, 140 conditionnelles, 20 sous
l'incertitude du centre de hanche, 0 radiale.

## 2. Les trois écarts « indéterminée » : bornés, pas re-mesurés

**Règle, écrite avant la lecture** (`cd.REGLE_BORNE`, recopiée dans la table, `regles.borne_indeterminee`) : un chiffre
« indéterminée » bouge aux deux pas (main, puis miroir). Sa borne = |part miroir| lue dans la section `avant_apres` de
l'artefact (après − main_b5), au quantum d'arrondi de l'artefact (1e-4 cm), arrondie **vers le haut** à un chiffre
significatif (une borne arrondie vers le bas ne borne plus rien). Elle borne ce que le miroir change sur l'ossature
publiée (main B5) ; elle ne dit **pas** ce que le miroir changerait avec la main de Dummy 13 : c'est la 4e configuration,
non mesurée (+25 % de temps de scène).

Lecture (sortie de `étape 8 — 11.`) :

| artefact, feuille | avant → main_b5 → après | part main | part miroir | libellé | où |
|---|---|---:|---:|---|---|
| `mesures_c1_c3.json`, `degagement/C1_hanche/R/extension/segment_cm` | 2,9279 → 8,1971 → 8,197 | +5,2692 | −0,0001 | **indéterminée, bornée à 1e-4 cm** | ligne de la table |
| `mesures_c1_c3.json`, `butees/C1_hanche/R/extension/segment_cm` | idem (même chiffre) | +5,2692 | −0,0001 | indéterminée, bornée à 1e-4 cm | hors table (section butees) |
| `mesures_c1_c3.json`, `poses_fonctionnelles/fente/par_jambe/R/segment_cm` | 2,9279 → 8,2062 → 8,2058 | +5,2783 | **−0,0004** | **indéterminée, bornée à 4e-4 cm** | hors table (pose fonctionnelle) |

**Écart à la consigne, déclaré** : le brief dit que les trois valent 1e-4 cm ou moins. Deux le valent ; **la fente
droite vaut 4e-4 cm** (−0,0004 dans l'artefact, 4 quanta, deux fois la tolérance de symétrie de 2e-4 cm). Je l'écris
avec sa borne mesurée, pas avec 1e-4. La conclusion pratique ne change pas : 4e-4 cm sur une distance de 8,2 cm, sur une
paire provisoire (`D13_thigh.R`), contre une part main de +5,28 cm.

Sur la ligne de la table (entrée `C1_hanche / R / extension / D13_thigh.R / FR2_sq_main_paume.R`, mesure `segment`) :
`avant_apres.segment = {avant 2.9279, apres 8.197, cause "indéterminée", libelle "indéterminée, bornée à 1e-4 cm",
borne_cm 0.0001, part_main 5.2692, part_miroir -0.0001}` ; la vue l'imprime dans sa colonne avant / après. Le contrôle
de la table (`cd.controler_avant_apres`) refuse l'étiquette seule, une borne absente ou fausse.

Les autres entrées de C1–C3 et C4 portent aussi leur avant / après (`null` = inchangé ; cause `main` sinon) ; celles de
A1, A4, B2, B3, B4 sont écrites « hors avant / après » (section nouvelle en PR B, mesurée sur l'ossature publiée seule) ;
celles de B5 « non mesuré avant / après » (`scene_mains` n'a pas de section `avant_apres`).

## 3. Passe 10 : l'ossature entière, ses vues individuelles et la planche d'ensemble

`content/rendus/FR3DV2-4-passe-10/` (script `fr3d/blender/planche_ossature.py`, commit du script `3b6bc90`, 128
échantillons, Cycles CPU, ~80 s pour toute la passe) — ossature publiée des scènes vivantes (configuration `apres` :
main B5, côté droit de Dummy 13 en miroir), A1, A4, B2 à B5, C1 à C4, aucune coque, aucune silhouette :

| planche | contenu |
|---|---|
| `face-repos-ossature.png` | vue individuelle, de face |
| `trois-quarts-repos-ossature.png` | vue individuelle, trois-quarts avant gauche |
| `profil-repos-ossature.png` | vue individuelle, profil gauche |
| `planche-ensemble-ossature.png` | les trois PNG ci-dessus **assemblés tels quels** (4 320 × 1 640 px) : même rendu, même lumière |

PUBLIER § 3 : la planche d'ensemble accompagne les vues individuelles, elle ne les remplace pas. C'est **contrôlé** :
`vues.controler_ensemble` exige que chaque composante soit une planche publiée de la même passe, que sa vue mesurée sur
sa caméra soit sa vue déclarée, que la vue déclarée de l'ensemble soit celle de sa première composante et que la légende
ne cite que des vues de ses composantes. Sortie : `FR3DV2-4-passe-10/planche-ensemble-ossature.png : planche
d'ensemble de 3 vues publiées (face, trois-quarts, profil) ; déclarée face -> OK`.

Le contrôle de vue (`étape 8 — 2.`) passe sur les 77 planches de 13 passes (62 caméras relevées, 14 reconstruites, 1
ensemble).

## 4. La planche du coude, avec l'ossature actuelle

Les passes 1 et 2 viennent de `scene_coude` et `scene_longueurs`, gelées (PR A § 5) : elles ne sont ni rejouées ni
re-rendues. Le coude a ses planches dans la passe 10, sur l'ossature actuelle, **sans remonter les scènes gelées** : le
script monte l'ossature par `scene_colonne_cou.elements(main="b5", droite="miroir")`, comme les scènes vivantes.

| planche | ce qu'elle montre | chiffres (lus, pas mesurés) |
|---|---|---|
| `face-repos-coude.png` | bras au repos, coude gauche cerclé | angle de port **15,0°** — `mesures_b5.json`, `b3_scene_pivot/L/angle_port_deg` |
| `profil-max-coude.png` | coude gauche à sa butée de flexion, l'autre au repos | flexion **145,0°** ; avant-bras / bras **0,41 cm** (0,4095, pièces de Dummy 13, provisoire) — `degagements.json`, `B3_coude/L/flexion/D13_forearm.L / D13_upper_arm.L` |

Le test `Passe10.test_ossature_publiee_et_valeurs_lues` vérifie que les valeurs de l'artefact
(`fr3d/articulations/planches_passe10.json`, champ `coude`) sont celles de la table et de la scène pivot.

## 5. Le cadre des planches ne dépend plus des pièces de Dummy 13

**Constat** (PR B § 2) : chaque caméra encadrait les sommets des pièces de Dummy 13 montées ; sans la main de Dummy 13,
le cadre de l'épaule de face est passé de **447,416 cm (5c91e7a) à 377,152 cm (B5)**, sans que rien ne le signale, et il a
fallu `--marge-cadrage 1.25` pour tenir la garde de 12 px. Le jour où FR3DV2-16 remplace bassin, cuisse et tibia, tous
les cadres se replieraient de même.

**Règle, écrite avant la mesure** (`fr3d/render/cadrage.py`, `REGLE`) :

1. points du cadre = sommets posés des pièces du projet (`FR2_*`) et extrémités posées des os du squelette
   (`FR2_os_*`, la queue de l'os `tete` est le sommet du crâne à 160,00 cm) ; **une source `D13_*` est refusée**
   (`ValueError`) ;
2. échelle = étendue dans le plan de l'image + **14 cm** de chaque côté en largeur (enveloppe des pièces autour des os),
   + **4 %** de chaque côté ; le corps tient dans la bande laissée par le titre (110 px) et la légende (190 px) ;
3. **marge minimale écrite : 40 px**, mesurée sur l'image, entre la figure rendue (toutes les pièces, provisoires
   comprises : masque de rendu) et le bord. Si une pièce provisoire déborde de l'enveloppe, la planche est refusée —
   jamais recadrée sur elle.

**Contrôle** (`étape 8 — 12.`, `cg.controler_camera`) : toute planche publiée hors des passes 1 à 9 (et FR3DV2-15) a une
caméra qui porte son bloc `cadre` ; il échoue si le bloc manque, si sa source n'est pas l'ossature, s'il cite une pièce
provisoire, si l'échelle de la caméra diffère de celle du cadre (recadrage à la main, l'ancien `--marge-cadrage`) ou si la
marge mesurée est sous 40 px. Les 71 planches des passes gelées sont écrites « cadre historique (pièces de Dummy 13) ».

Mesuré sur la passe 10 (artefact `planches_passe10.json`) : 651 sources, 105 494 points, **aucune pièce provisoire** ;
échelle **210,76 cm** pour les cinq caméras (le cadre suit la hauteur de l'ossature, 160 cm, pas la figurine) ; figure à
**160 px** du bord au plus près (bas), 316 px en haut, 532 à 644 px sur les côtés (≥ 40).

Ce que ça change : retirer ou remplacer une pièce de Dummy 13 ne change plus le cadre (elle n'y entre pas) ; si la
nouvelle pièce déborde, la planche est refusée par la marge mesurée. Le cadre suit l'ossature du projet (une pièce `FR2_*`
qui change, ou les os) : c'est voulu.

**Ce qui n'est pas migré** : les fonctions de caméra des scènes vivantes (`scene_colonne_cou.camera`,
`scene_epaule_poignet.camera`, `scene_jambes.camera`) cadrent toujours sur les pièces de Dummy 13. Les migrer change
l'échelle écrite dans cinq artefacts et oblige à rejouer les cinq scènes (≈ 20 min au mur) ; cette PR ne rejoue rien
(règle : aucun chiffre ne bouge). Ce n'est plus silencieux : une nouvelle passe rendue avec ces caméras n'a pas de bloc
`cadre` et le build échoue (`étape 8 — 12.`, preuve § 9). Dette notée § 10.

## 6. Les passes 1 à 9 ne bougent pas

`fr3d/ligne_de_base/planches_publiees.sha256` : l'empreinte sha256 des **142 images** (PNG maîtres et `-web.jpg`) des 12
passes gelées (FR3DV2-15 passes 1 à 3, FR3DV2-4 passes 1 à 9), relevée à `f3c5883` (vérifiée égale aux blobs git de
`f3c5883`). Contrôle `étape 8 — 13.` : une image modifiée (re-rendu en place), retirée, ou **ajoutée** à une passe gelée
est rouge. Sortie : `142 images (PNG maîtres et -web.jpg) de 12 passes gelées, comparées à leur empreinte relevée à
f3c5883 : 142 identiques`.

## 7. Non-régression

| chiffre | avant | après | cause |
|---|---:|---:|---|
| hauteur | 160,00 cm | 160,00 cm | aucune (`étape 8 — 10.`) |
| hanche → thorax | 22,91 cm | 22,91 cm | aucune |
| axe du genou | 2,50 mm | 2,50 mm | aucune |
| angle de port B3 | 15,0° | 15,0° | aucune |
| rotation interne d'épaule | 0,4236 cm | 0,4236 cm | aucune |
| butées C1 à C4 | — | identiques | aucune |
| ancre `B5 8` | 3,4416 cm | 3,4416 cm | aucune (`mesures_b3_coude.json` gelé, `étape 8 — 5.`) |
| `degagements.json` | 19 601 feuilles | 19 601 inchangées, 393 ajoutées | champs `avant_apres` seulement |

`étape 8 — 6.` (ligne de base `5c91e7a`) et `étape 8 — 7.` (avant / après) restent verts : aucun artefact de scène n'a
été touché.

## 8. Proposition de statuts — à trancher par Tony, rien n'est appliqué

Le code connaît `provisoire` et `livre` (docs/CONVENTIONS.md § 7) : passer un module en « validé » = `FICHE.statut =
"livre"`, et alors **tout écart à une amplitude cible fait échouer le build**. Les dix modules sont `provisoire`.

| module | proposition | ce qui manque pour valider | planches à juger |
|---|---|---|---|
| **B4 poignet** | **à juger maintenant** | le verdict de Tony sur les images. Toutes les cibles atteintes ; marge la plus serrée 10,66 cm (manchon du pouce de B5 / avant-bras de Dummy 13, en flexion) | passe 9 : `*-max-poignet` |
| **A1 colonne** | **à juger maintenant** | le verdict. Cibles atteintes ; plus serrée 0,8116 cm (inclinaison, main / cuisse : marge du bras, pas de la colonne, sous l'incertitude de hanche) ; 22 / 32 paires citent le thorax ou le bassin de Dummy 13 | passe 9 : `*-max-colonne` |
| **A4 cou** | **à juger maintenant** | le verdict. Cibles atteintes ; plus serrée 2,7332 cm (tête / thorax, les deux de Dummy 13 : 16 / 16 provisoires ; le crâne viendra avec la coque) | passe 9 : `*-max-cou` |
| **B3 coude** | **à juger maintenant** | le verdict sur les planches nouvelles. Cibles atteintes ; marge à la butée 0,4095 cm entre avant-bras et bras de Dummy 13 (provisoire) | passe 10 : `face-repos-coude`, `profil-max-coude` |
| **B2 épaule** | à juger, **avec une décision** | la rotation interne s'arrête à **62,0°** pour une cible de 70° : en `livre`, le build échoue. Il faut soit accepter 62° comme cible (la butée tient la marge FR3DV2-6, 0,4236 cm au torse), soit reprendre la butée. Plus serrée 0,4228 cm (rotation externe, bras / thorax de Dummy 13) | passe 9 : `*-max-epaule`, `*-repos-bras` |
| B5 main | pas encore | butée d'opposition du pouce absente (dette de l'étape 7) ; témoins, nature et course « à mesurer » ; deux marges contre la cuisse sous l'incertitude de hanche (0,2467 et 0,3594 cm) | passe 8 |
| C1 hanche | bloqué | incertitude du centre de hanche ± 1,59 cm : 12 butées dessous ; bassin et cuisse de Dummy 13 remplacés par FR3DV2-16 | passe 6 |
| C2 genou | après FR3DV2-16 | ses 6 paires citent la cuisse ou le tibia de Dummy 13, que FR3DV2-16 remplace ; témoins « à mesurer » | passe 6 |
| C3 cheville | après la passe du pied | décision de Tony : talons de 4 à 5 cm, pied incliné au repos — la pose de repos de C3 change | passe 6 |
| C4 orteils | après la passe du pied | MTP en extension au repos avec le talon ; axe oblique des têtes 2 à 5 non construit (dette de l'étape 6) | passe 7 |

Rien dans cette PR ne fige la pose du pied : la passe 10 montre le pied à plat (pieds nus, état actuel), le cadre ne
dépend que de l'ossature et suivra un pied incliné sans réglage.

## 9. Preuves du rouge

Chaque contrôle **neutralisé**, son test rouge échoue (script hors dépôt, sortie copiée telle quelle) :

    borne « indéterminée » (controler_avant_apres) : en place -> 4 tests, 0 échecs ; RETIRÉ -> 4 tests, 4 échecs
    cadre sur l'ossature (controler_camera)         : en place -> 5 tests, 0 échecs ; RETIRÉ -> 5 tests, 5 échecs
    refus des pièces provisoires (provisoire)       : en place -> 1 test,  0 échec  ; RETIRÉ -> 1 test,  1 échec
    planche d'ensemble (controler_ensemble)         : en place -> 3 tests, 0 échecs ; RETIRÉ -> 3 tests, 3 échecs
    passes gelées (publiees.controler)              : en place -> 2 tests, 0 échecs ; RETIRÉ -> 2 tests, 2 échecs
    vue triée (vue figée au lieu d'être régénérée)  : en place -> 1 test,  0 échec  ; RETIRÉE -> 1 test, 1 échec

Et sur l'existant que les contrôles doivent refuser :

    caméra de la passe 9 « epaule_face » soumise au contrôle de cadre : ["epaule_face : aucun bloc « cadre » : le cadre
    n'est pas calculé sur l'ossature (pièces de Dummy 13 ?)"]
    table où la ligne C1 D extension ne porte que l'étiquette : ['C1_hanche R extension D13_thigh.R / FR2_sq_main_paume.R
    (segment) : libellé « indéterminée », attendu « indéterminée, bornée à 1e-4 cm »']

| contrôle | rouges (tests) |
|---|---|
| 11. vue | `VueTriee.test_rouge_vue_perimee` |
| 11. bornes | `BorneIndeterminee.test_rouge_etiquette_seule`, `_borne_absente`, `_borne_fausse`, `_le_controle_de_table_le_voit` |
| 12. cadre | `Cadre.test_rouge_piece_provisoire_dans_le_cadre`, `_cadre_absent`, `_cadre_qui_cite_une_piece_provisoire`, `_marge_mesuree_insuffisante`, `_recadrage_a_la_main` ; `Passe10.test_rouge_camera_de_la_passe_sans_cadre` |
| 2. ensemble | `Ensemble.test_rouge_composante_non_publiee`, `_composante_de_dos`, `_legende_qui_cite_une_autre_vue` |
| 13. passes gelées | `PassesGelees.test_rouge_re_rendu_en_place`, `Passe10.test_rouge_passe_10_copiee_dans_une_passe_gelee` |

## 10. Dettes

- **Caméras des scènes vivantes** encore cadrées sur Dummy 13 (§ 5) : à migrer sur `fr3d.render.cadrage` au prochain
  rejeu des scènes (≈ 20 min au mur). D'ici là, toute nouvelle passe qui les utilise est rouge (`étape 8 — 12.`).
- **4e configuration non mesurée** : les trois « indéterminée » sont bornées sur l'ossature publiée, pas départagées ;
  la fente droite est à 4e-4 cm, pas 1e-4.
- Héritées de la PR B, inchangées : témoins, nature et course de C1–C3, C4, B5 « à mesurer » ; mesure de repos de
  `scene_epaule_poignet` sans paire (asymétrie 2,1047 / 2,1029 « indéterminée ») ; ex aequo départagés par l'ordre de
  parcours.
- Passe 2 (longueurs) : pas de planche avec l'ossature actuelle (les longueurs sont mesurées en Python, la hauteur est
  contrôlée à 160,00 cm par `étape 8 — 10.`).

## 11. Commandes et durées

    python -m fr3d.checks.degagement --ecrire        # table + vue (la vue n'est jamais éditée à la main)
    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/planche_ossature.py -- \
        --refs C:/Sessions/_refs/fr3dv2-dummy13 --dossier content/rendus/FR3DV2-4-passe-10 \
        --mesures fr3d/articulations/planches_passe10.json --echantillons 128
    python build.py --sans-blender                   # 415 tests, 0 erreur, 930 s

Passe 10 : ~30 s de préparation, ~9 s par planche à 128 échantillons, ensemble assemblé sans rendu.
