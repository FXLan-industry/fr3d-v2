# B2 — Épaule : rotule à cuvette ajourée

**Code** B2 · **Titre** Épaule · **Statut** `livre` (`validé` — écart tranché par **Pepper** le **2026-12-08** ; **planches de l'épaule pas encore soumises à Tony**), rotation interne en **écart déclaré** (§ 4 bis) · **Fichier** `fr3d/articulations/b2_epaule.py` ·
**Commit** : géométrie de la PR FR3DV2-4 « épaule et poignet », inchangée ; déclaration de l'écart : PR FR3DV2-4
« B2 : écart déclaré » (branche `fr3dv2-4-b2-ecart-declare`, depuis `main = 7632ca0`).

Tous les chiffres sortent de `python build.py` (contrôles `B2_epaule`) ou de l'artefact de scène
**`fr3d/articulations/mesures_b2_b4.json`** (script `fr3d/blender/scene_epaule_poignet.py`). Résultats chiffrés,
tableau de correspondance et distances : **docs/FR3DV2-4-epaule-poignet.md**. Une valeur qui n'en sort pas est
écrite « à mesurer ».

## 1. Principe mécanique

Une rotule à cuvette pleine ne porte pas une épaule : pour retenir sa bille, la cuvette couvre plus d'une
demi-sphère, et le col qui en sort ne balaie qu'un cône de moins de 90°. Or lever le bras devant (180°), sur le
côté (180°) et en arrière (50°) couvre plus d'une demi-sphère de directions. La rotule est donc **inversée et
ajourée** :

- **mâle, fixe** (os `clavicule`) : la bille, centrée sur le centre d'épaule, portée par une **tige** horizontale
  dirigée vers le dedans (−X côté gauche) qui rejoint la clavicule de Dummy 13 ;
- **femelle, mobile** (os `humerus`) : une **coque sphérique creuse** autour de la bille, percée de **lumières**
  où passe la tige ; le fût du bras en part.

Dans le repère du bras :

| mouvement | ce que fait la tige dans la coque | butée |
|---|---|---|
| lever devant (flexion), en arrière (extension) | rien : c'est une rotation **autour de la tige** | deux **butées fixes** derrière l'épaule, sur lesquelles vient le fût du bras |
| sur le côté (abduction) | passe du dedans au dehors **par-dessus la bille** : lumière méridienne + disque polaire | fin de la lumière méridienne, côté dehors |
| rotation interne / externe | glisse le long de **l'équateur** | les deux fins de la lumière équatoriale |

Tout l'hémisphère bas et deux grandes pièces hautes restent pleins : la bille est **retenue** (emboîtement,
contrôlé : les six translations sont bloquées au jeu près). Toutes les parois de lumière sont des surfaces exactes
(cônes de sommet le centre, demi-plans passant par l'axe du bras) : le jeu tige / paroi est le même tout le long du
mouvement. Le jeu bille / coque est radial, constant par construction (sphères concentriques), et mesuré.

**La clavicule n'a pas besoin de participer** : la rotule seule atteint l'abduction visée (mesure §4). Le module
B1 (clavicule / omoplate) reste à construire ; la clavicule de Dummy 13 est fixe dans ce chantier.

## 2. Pièces

| pièce | rôle | os |
|---|---|---|
| `FR2_sq_epaule_rotule.L/.R` | **mâle** — bille Ø 4,0 cm | `FR2_os_clavicule` |
| `FR2_sq_epaule_tige.L/.R` | tige Ø 12 mm, vers le dedans, jusque dans la clavicule de Dummy 13 | `FR2_os_clavicule` |
| `FR2_sq_epaule_bras_butee_flexion / _extension` | bras des butées, dans un plan en dedans de la coque | `FR2_os_clavicule` |
| `FR2_sq_epaule_butee_flexion / _extension` | butées de lever devant et d'extension | `FR2_os_clavicule` |
| `FR2_sq_epaule_cuvette_calotte` | **femelle** — hémisphère bas de la coque (retient la bille) | `FR2_os_humerus` |
| `FR2_sq_epaule_cuvette_haut_avant / _haut_arriere` | pièces hautes de la coque, entre les lumières méridiennes | `FR2_os_humerus` |
| `FR2_sq_epaule_cuvette_bande_avant / _bande_arriere` | équateur côté dehors ; leurs faces sont les butées de rotation | `FR2_os_humerus` |
| `FR2_sq_epaule_fut_humerus` | fût du bras Ø 18 mm, jusque dans la membrure de Dummy 13 | `FR2_os_humerus` |

Le côté droit est le miroir du gauche (`Maillage.miroir_x`), vérifié pièce par pièce par empreinte.

**Raccord à Dummy 13** (scène seulement) : la pièce d'épaule de Dummy 13 (cuvette + pivot) n'est **plus montée** ;
la clavicule est coupée au col de sa bille (y local 0,432 cm de figurine, plage vide ]0,4243 ; 0,4402[) — la bille
Ø 6 mm (Ø 7,1 cm à 1,60 m) part ; le bras est coupé dans la fenêtre du pivot (y = 1,05, plage vide
]0,9449 ; 1,16[). Le fût du bras entre de 0,5 cm dans la membrure, la tige de 1,0 cm dans la clavicule.

## 3. Centre de rotation

- Repère du module : l'origine (centre commun de la bille et de la coque). Repère du bras = repère monde, bras le
  long du corps (X dehors, Y arrière, Z haut).
- Repère squelette (cm, 1,60 m) : **(±13,854, −6,617, 127,795)** = centre d'épaule de l'ossature retenue (bille de
  clavicule de Dummy 13, réglages courants), le même que la tête de l'humérus de B3.

## 4–6. Amplitudes, dimensions, contrôles

Voir **docs/FR3DV2-4-epaule-poignet.md** §1 (tableau de correspondance, butées mesurées, distances à chaque
butée, paramètres nommés, contrôles et preuve du rouge).

## 4 bis. Rotation interne : écart déclaré

**Friday, arbitrage technique, 2026-12-08.** Le contrôle de B2 était mal posé : un build doit échouer sur un chiffre
non mesuré ou non déclaré, jamais sur « l'anatomie ne va pas assez loin ». 70° de rotation interne est une **norme de
population, pas une exigence** fonctionnelle de ce personnage. **62° est retenu** : c'est ce que le corps autorise.
Condition posée : **l'écart est déclaré**. C'est une décision d'ingénierie, pas un jugement de design. **Pepper a
tranché l'écart le 2026-12-08**, en choix anatomique : « 70° est une norme de population, pas une exigence, et 62° avec
l'écart déclaré est acceptable pour notre personnage. » Le statut du module est passé à `livre` sur cette décision.

**Tony n'a pas vu B2.** Aucune planche de l'épaule ne lui a été soumise ; la règle du projet est qu'un statut se valide
sur images. Le statut `livre` porte donc le jugement de Pepper, pas le sien, et il revient à `provisoire` si Tony en
juge autrement. La correction d'attribution du 2026-12-08 (une version antérieure de ce module attribuait à tort la
décision à Tony) est tracée dans FR3DV2-4 ; le message de commit de la PR #23 dit encore « Tony a jugé » et n'a pas été
réécrit — pas de force-push.

| | valeur | source |
|---|---|---|
| cible | 70° | `b2_epaule.CIBLES` |
| butée retenue | **61,969°** (62,0°), G = D | `butees_modules_deg.B2` de `mesures_b2_b4.json`, butée mesurée par le build |
| écart | **8,031°** = 70 − 61,969 | `ECARTS_DECLARES` ; le contrôle refuse un écart qui ne tombe pas juste |
| limite du corps (première collision du membre avec le corps, coude 90°) | **65,44°**, G = D | `fr3d/articulations/mesures_b2_b4.json#/epaule/{L,R}/rotation_interne/premiere_collision_corps_deg` |
| marge FR3DV2-6 à la butée, membre / tronc | **0,4236 cm** (≥ 0,42 cm), paire `D13_upper_arm / D13_chest` | même artefact, contrôle `B2_epaule 5ter.` |

**La limite du corps : 64,69° ou 65,44°.** Le 64,69° (64,7°) est la première collision mesurée par la scène de
l'étape 3, contre l'abdomen de Dummy 13. Cette scène a été **rejouée contre la chaîne actuelle** à l'étape 5, PR B
(docs/FR3DV2-4-etape5-pr-b.md § 1 : taille, abdomen et cou de Dummy 13 retirés, A1 et A4 montés) : la première
collision y est **65,44°**, et c'est la valeur que porte l'artefact aujourd'hui. La déclaration cite **la mesure
en vigueur** (65,44°) ; le contrôle refuse 64,69° parce que ce n'est plus ce que dit l'artefact
(`test_rouge_incoherences`, cas « scène périmée »). Dans les deux cas la conclusion est la même : le corps arrête le
geste avant 70°, la butée est posée juste avant lui.

**La marge de 0,42 cm est préservée pour FR3DV2-6** : la butée ne bouge pas, rien ne change dans la géométrie ni
dans les artefacts ; membre / tronc reste 0,4236 cm.

**Ce que le contrôle exige** (`B2_epaule 2.`, `fr3d.checks.epaule.controle_ecarts_declares`, quel que soit le
statut ; et, une fois le module `livre`, le contrôle commun « amplitudes cibles atteintes (hors écarts déclarés) ») : une déclaration
(`fr3d.articulations.base.EcartDeclare`) attachée au mouvement, qui porte la cible, la butée retenue, l'écart, la
nature de la cible (« norme de population » ; une « exigence fonctionnelle » ne se déclare pas, elle se tient), la
raison en clair (norme de population, pas exigence fonctionnelle, le corps arrête le geste), la référence de la
mesure du corps et sa valeur, l'auteur de la décision, sa nature (arbitrage technique, jugement de design…) et la
date. Il échoue si la déclaration est absente, incomplète, ou
incohérente avec les mesures : butée ≠ butée mesurée (0,05°), écart ≠ cible − butée (0,001°), valeur ≠ celle lue à la
référence (0,05°), corps qui n'arrête pas le geste entre la butée et la butée + 5°, ou avant la cible. **Il ne suffit
plus que la butée soit sous la limite du corps : il faut que l'écart soit écrit.**

Preuve du rouge : sur l'état de `7632ca0` (B2 sans déclaration), le contrôle d'alors acceptait l'écart
(`controle_butees(ms, limites) -> []`, G et D) ; le nouveau le refuse (`rotation_interne : butée mesurée 61.969° <
amplitude visée 70.0°, écart NON DÉCLARÉ …`) — `tests/test_epaule_poignet.py`, `TestE2EcartDeclare`.

## 7. Images

`content/rendus/FR3DV2-4-passe-3/` : `face-max-epaule.png`, `trois-quarts-max-epaule.png`, `profil-max-epaule.png`.

Attribution : ossature Dummy 13 © 2024 Gabriel Rosiak (soozafone, Lucky 13 Toys), CC BY 4.0 — déshabillée, pièce
d'épaule retirée, clavicule et bras coupés, réglée et recolorée ; silhouette Human Base Meshes v1.4.1, Blender
Foundation, CC0.
