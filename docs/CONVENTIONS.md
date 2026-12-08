# Conventions FR3D-v2

Ce document est la règle. La source exécutable de chaque valeur est `fr3d/conventions.py` ; si les
deux divergent, c'est un bogue, et le code fait foi jusqu'à correction.

## 1. Unité : le centimètre, une seule

**Tout le code, toutes les cotes, tous les rapports sont en centimètres.** Dans Blender,
`1 unité = 1 cm` (`scale_length = 0.01`, `length_unit = CENTIMETERS`).

Pourquoi le centimètre plutôt que le millimètre ou le mètre :

- le corps se lit en cm (1,60 m = 160) : les cotes de proportion restent lisibles, sans zéros ;
- les jeux mécaniques s'écrivent en décimales (`0.05` cm = 0,5 mm) — la précision des flottants
  est très au-delà (on compare à 1 µm = `1e-4` cm) ;
- c'est l'unité de l'ancien projet, donc les ordres de grandeur connus restent comparables ;
- en mètres, les jeux deviennent `0.0005` (illisibles, erreurs de facteur 10 garanties) ; en
  millimètres, les proportions deviennent `848` pour une hanche et la correspondance avec l'ancien
  projet se perd. Le millimètre ne gagne rien en précision : c'est le même flottant.

Conséquence Blender : la scène fait 160 unités de haut ; les scripts fixent eux-mêmes la distance de
coupe des caméras (`clip_end`), sans se fier aux valeurs par défaut pensées pour le mètre.

Un texte peut **citer** une valeur en mm entre parenthèses pour la lecture. Le code, jamais.
Les angles sont en **degrés** dans les noms, les fiches et les paramètres.

## 2. Repère et axes

| | |
|---|---|
| repère | repère monde Blender, **Z en haut**, main droite |
| origine | **au sol**, à mi-distance des talons, personnage au repos |
| regard | le personnage regarde **−Y** (vue *Face* de Blender = vue de face) |
| côtés | **+X = gauche du personnage** (`.L`), −X = droite (`.R`) |
| plan médian | X = 0 ; le côté droit est **construit par miroir** du gauche, jamais recopié |

**Sens des mouvements.** Chaque module donne l'axe de rotation de chaque mouvement pour le côté
gauche ; le côté droit est son miroir (`Mouvement.axe`). Le sens positif est celui du mouvement
nommé : flexion de hanche positive = genou vers l'avant (−Y).

**Repère d'un module.** Le centre de rotation du module est donné dans le repère squelette ; les
primitives sont construites autour de +Z local puis orientées (`primitives.oriente`).

## 3. Nommage

Préfixe commun **`FR2_`** (successeur de `Friday_`), ASCII minuscule, mots séparés par `_`, côté en
suffixe Blender `.L` / `.R` (le miroir de Blender le reconnaît).

| objet | forme | exemple |
|---|---|---|
| pièce | `FR2_<couche>_<module>_<piece>[.L/.R]` | `FR2_sq_hanche_cotyle.L` |
| os | `FR2_os_<os>[.L/.R]` | `FR2_os_femur.L`, `FR2_os_bassin` |
| armature | `FR2_armature` | |
| matériau | `FR2_mat_<couche longue>` | `FR2_mat_squelette` |

Couches : **`sq`** = squelette (mobile, porte les articulations), **`cq`** = coque (fine, rigide).
Le `<module>` est le slug du registre (`hanche`, `genou`…). Expressions régulières :
`RE_PIECE`, `RE_OS`, `RE_MATERIAU` dans `fr3d/conventions.py` ; Blender refuse tout objet non
conforme au build.

**Une pièce est fixée à un seul os** (parent de type *bone*). C'est la doctrine des deux couches,
et le build la contrôle.

Fichiers :

- module d'articulation : `fr3d/articulations/<code>_<slug>.py` (`c1_hanche.py`) ;
- planches : `<vue>-<pose>-<sujet>.png` (docs/PUBLIER.md §3) ;
- docs : `docs/<SUJET>.md` en capitales pour les règles, `docs/FR3DV2-<n>-<sujet>.md` pour un ticket.

## 4. Matériaux : un seul par couche

| couche | matériau | couleur (RVB linéaire) | rugosité |
|---|---|---|---|
| squelette | `FR2_mat_squelette` | orange brûlé mat `(0.80, 0.22, 0.02)` | 1.0 |
| coque | `FR2_mat_coque` | blanc neutre `(0.86, 0.86, 0.84)` — **provisoire**, le nacré vient avec le design | 0.35 |

Le squelette est **uni, mat et contrasté** : l'orange se détache du fond gris clair des planches et
du blanc des coques, et il reste lisible en noir et blanc. Aucune texture, aucun second matériau :
une pièce porte exactement le matériau de sa couche, le build le vérifie.

## 5. Où va quoi

| chemin | contenu | Blender ? |
|---|---|---|
| `fr3d/conventions.py` | unités, repère, noms, matériaux | non |
| `fr3d/mesh/` | maillage en Python pur, primitives par révolution, forme canonique | non |
| `fr3d/measures/` | proportions du squelette (cm), en fonction de la taille | non |
| `fr3d/articulations/` | **un fichier par module d'articulation** + registre et ordre de construction | non |
| `fr3d/squelette.py` | os de l'armature (nom, parent, tête, queue) | non |
| `fr3d/checks/` | maillages fermés/orientés, collisions, amplitudes, règle d'ordre des sommets | non |
| `fr3d/render/` | vues, cadrage large, noms de planches | non |
| `fr3d/exploration/` | études de références (repères relevés, mesures, tables) — aucune géométrie du personnage | non |
| `fr3d/blender/` | les **seuls** scripts qui importent `bpy` : construire le .blend, rendre | oui |
| `tests/` | tests `unittest`, sans Blender | non |
| `build.py` | la commande unique | — |
| `content/` | publication (rendus, journal, décisions) selon docs/PUBLIER.md | — |
| `references/` | planches de Tony : logique des articulations, **pas** de design, aucune cote | — |
| `out/` | produits du build (`.blend`, rapports, rendus de contrôle) — **jamais versionné** | — |

Le `.blend` est un **produit**, pas une source : on ne l'édite pas à la main, on ne le versionne pas.
Toute géométrie vient du Python.

## 6. Règle : aucun résultat ne dépend de l'ordre des sommets

L'ancien projet désignait des sommets par leur position dans la liste (`vertices[1234]`) : un
changement de maillage déplaçait silencieusement tout ce qui en dépendait. Ici :

1. **On ne désigne jamais un sommet, une arête ou une face par son indice.** Le build refuse tout
   indice littéral sur `vertices`, `sommets`, `faces`, `polygons`, `edges`, `loops`
   (`fr3d/checks/ordre_sommets.py`). Exception unique : une ligne terminée par
   `# ordre-sommets: ok <raison>` (tests qui fabriquent des contre-exemples).
2. **On désigne par une clé stable** : un point nommé (centre du module), une coordonnée arrondie,
   la distance à un repère, l'appartenance à une pièce nommée, un `min()` lexicographique sur les
   coordonnées. Quand il faut un ordre, **on trie par clé** (`sorted(..., key=...)`), jamais par index.
3. **L'identité d'un maillage est son empreinte canonique** (`Maillage.empreinte()`) : sommets triés
   par coordonnées arrondies à 1 µm, faces renumérotées, tournées sur leur plus petit indice, triées.
   Deux maillages qui ne diffèrent que par l'ordre ont la même empreinte. Le build compare
   l'empreinte Python et l'empreinte relue dans Blender (en simple précision des deux côtés).
4. **Les contrôles sont écrits pour être invariants** : comptages d'arêtes orientées, sommes en
   `math.fsum` arrondies, point représentatif = plus petit sommet lexicographique. Les tests
   mélangent sommets et faces et exigent des résultats identiques (`tests/outils.melange`).
5. **Tout ce qu'on itère pour produire un résultat est trié par nom** (pièces, os, objets Blender).

## 7. Environnement et build

- **Blender 4.5.9 LTS**, en `-b --factory-startup`, rendu **Cycles CPU** (EEVEE exige OpenGL, absent
  du serveur). Chemin par défaut : `C:\dev\blender\blender-4.5.9-windows-x64\blender.exe`, ou
  variable `FR3D_BLENDER`. Le build refuse une autre version.
- **Python standard seulement** (pas de numpy) dans `fr3d/` hors `fr3d/blender/` : le même code
  tourne dans le Python de Blender (3.11) et dans la CI. Écrire du Python compatible 3.11.
- **Une seule commande** : `python build.py`. Elle enchaîne tests, géométrie, contrôles, construction
  du `.blend` et contrôles dans Blender ; code de sortie 0 ou 1.
  `--sans-blender` pour la CI ; `--rendu-controle` ajoute trois planches à 16 échantillons.
- **Avant chaque fusion** : la CI GitHub (`.github/workflows/controles.yml`) lance
  `python build.py --sans-blender` sur chaque PR. La partie Blender se lance en local avant d'ouvrir
  la PR, et la PR cite la sortie.
- **Un module `provisoire`** signale ses écarts d'amplitude sans échouer ; passé `livre` (« validé »), tout écart
  à la cible fait échouer le build, sauf un **écart déclaré** (`ECARTS_DECLARES`, docs/MODULE.md) dont la
  déclaration passe son contrôle : cible, butée, écart, raison, référence de la mesure du corps.
