# Fiche « module d'articulation » — modèle

Chaque module d'articulation livré a **un fichier de code** (`fr3d/articulations/<code>_<slug>.py`)
et **une fiche** qui suit ce modèle, dans `docs/modules/<code>-<slug>.md`. Les chiffres de la fiche
**citent leur artefact** (commit, sortie de `python build.py`, fichier `out/controles.json`) :
un chiffre sans provenance ne s'écrit pas (docs/PUBLIER.md, règle 5).

Les sept rubriques, dans cet ordre :

| # | rubrique | contenu attendu | source dans le code |
|---|---|---|---|
| 1 | **Principe mécanique** | quelle forme porte le mouvement, et pourquoi ; comment la pièce mâle est retenue (emboîtement) | docstring du module |
| 2 | **Pièces** | liste nommée selon CONVENTIONS §3 ; pièce **mâle** et **femelle** identifiées ; l'os de chaque pièce | `pieces()` |
| 3 | **Centre de rotation** | coordonnées dans le repère du module **et** dans le repère squelette (cm) | `centre()` |
| 4 | **Amplitudes** | par mouvement : cible humaine (FR3DV2-4), **butée mesurée**, axe ; écarts nommés | `MOUVEMENTS`, `checks.amplitudes` |
| 5 | **Dimensions** | rayons, jeux, épaisseurs, tolérances (cm) ; **plage de réglage** pour un squelette masculin | `Parametres` |
| 6 | **Contrôles** | ce que le build vérifie pour ce module, et la commande | `controles_propres()` + contrôles communs |
| 7 | **Images** | planches face / trois-quarts / profil, au repos et en butée, nommées `vue-pose-sujet.png` | `fr3d/render`, `content/rendus/` |

En tête de fiche : code, titre, **statut** (`provisoire` ou `livre`, écrit « `validé` » dans les fiches : jugé par
Tony), commit de référence. Un module `provisoire` peut avoir des écarts d'amplitude ; un module `livre` n'en a aucun
**qui ne soit déclaré** (le build échoue sinon).

**Écart déclaré** (FR3DV2-4, arbitrage technique de Friday du 2026-12-08 sur B2 ; Tony n'a pas jugé B2, qui reste
`provisoire`). Une cible qui est une **norme de population**,
pas une exigence fonctionnelle, peut ne pas être tenue si le **corps** arrête le geste avant elle. L'écart s'écrit
alors dans le code (`ECARTS_DECLARES`, `fr3d.articulations.base.EcartDeclare`) : cible, butée retenue, écart, nature
de la cible, raison en clair, **référence** de la mesure qui établit la limite du corps (chemin dans un artefact de
scène) et sa valeur, auteur, nature et date de la décision (`decide_par` = celui qui l'a prise : un arbitrage
technique ne s'attribue pas à Tony ; seul son jugement sur images fait passer un module `livre`). Le contrôle (`fr3d.checks.epaule.controle_ecarts_declares`)
refuse un écart non déclaré, une déclaration incomplète, et une déclaration incohérente avec les mesures (butée ≠
butée mesurée, écart ≠ cible − butée, valeur ≠ celle lue à la référence, corps qui n'arrête pas le geste juste après
la butée). La fiche reprend la déclaration en rubrique 4.

---

## Exemple rempli — C1 Hanche

> **Historique (FR3DV2-3).** Cette hanche d'essai est remplacée par la hanche de l'étape 5 (PR B) :
> `docs/modules/C1-hanche.md`. L'exemple reste ici pour la forme de la fiche ; ses chiffres ne sont plus ceux du code.

> ⚠️ **TOUTES LES VALEURS CI-DESSOUS SONT PROVISOIRES.** Cette hanche est une géométrie d'essai
> qui fait tourner la chaîne build → contrôles → Blender. Ce n'est pas la hanche du projet :
> aucune cote n'est validée, aucune ne vient d'une mesure. Elle sera remplacée par le ticket hanche,
> après le bassin (D1).

**Code** C1 · **Titre** Hanche · **Statut** `provisoire` · **Fichier** `fr3d/articulations/c1_hanche.py`
· **Commit** : celui de la PR FR3DV2-3.

### 1. Principe mécanique

Rotule : une tête sphérique (mâle, os fémur) logée dans un cotyle sphérique creux (femelle, os
bassin). Le cotyle couvre **100°** depuis son fond, soit plus qu'une demi-sphère : sa **lèvre retient
la tête** — c'est l'emboîtement, sans lequel l'articulation n'est pas finie. Le col sort du cotyle
par l'ouverture ; sa butée contre la lèvre fixe les amplitudes. Au repos, l'axe du cotyle pointe
vers le bas et ouvre latéralement à **45°**.

### 2. Pièces

| pièce | rôle | os |
|---|---|---|
| `FR2_sq_hanche_cotyle.L/.R` | **femelle** — calotte creuse, lèvre | `FR2_os_bassin` |
| `FR2_sq_hanche_tete.L/.R` | **mâle** — sphère | `FR2_os_femur.L/.R` |
| `FR2_sq_hanche_col.L/.R` | col, porte la tête | `FR2_os_femur.L/.R` |

### 3. Centre de rotation

- Repère du module : l'origine (centre commun de la tête et du cotyle).
- Repère squelette : `(±8.8, 0, 84.8)` cm — hauteur = 0,530 × 160 (Drillis & Contini) ;
  écart entre centres = 0,110 × 160 = 17,6 cm, **hypothèse non sourcée**.

### 4. Amplitudes (côté gauche ; le droit est identique, testé)

Mesurées par `python build.py` (pas 4°, dichotomie à 0,5°) ; dernier angle sans contact.

| mouvement | axe (côté L) | cible | butée mesurée | état |
|---|---|---|---|---|
| flexion | −X | 120° | 69,5° | **écart** |
| extension | +X | 20° | 69,5° | ok |
| abduction | −Y | 45° | 47,5° | ok |
| rotation interne | −Z | 35° | 69,5° | ok |
| rotation externe | +Z | 45° | 69,5° | ok |

Première butée : **abduction, 47,5°**, col contre la lèvre. L'écart en flexion est attendu : une
lèvre à 100° limite le col à environ 80° − 32° autour de l'axe du cotyle. Le vrai module devra
orienter le cotyle et le col (antéversion, angle cervico-diaphysaire) pour libérer la flexion.

### 5. Dimensions (cm)

| paramètre | valeur | plage de réglage (squelette masculin) |
|---|---|---|
| rayon de tête | 2,2 | 2,2 – 2,6 |
| jeu radial | 0,05 (0,5 mm) | fixe |
| épaisseur du cotyle | 0,5 | 0,5 – 0,7 |
| couverture | 100° | fixe (emboîtement) |
| rayon du col | 1,2 | 1,2 – 1,5 |
| longueur du col | 5,0 | 5,0 – 6,0 |
| inclinaison de l'axe | 45° | à étudier |
| segments / pas d'arc | 32 / 12 | fixe |

### 6. Contrôles

Commande : `python build.py` (code 0 = conforme). Pour ce module :

- **propres** (`controles_propres`) : jeu > 2 × flèche de corde (sinon une collision n'est qu'un
  artefact de facettes) ; couverture > 90° ; col plus étroit que l'ouverture ; base du col dans la tête ;
- **communs** : six pièces fermées et orientées ; aucune collision au repos entre pièces d'os
  différents ; amplitudes mesurées ; symétrie L/R ; résultat inchangé si l'on mélange l'ordre des
  sommets ; empreinte identique en Python et dans Blender.

### 7. Images

Aucune planche publiée : ce module est provisoire. `python build.py --rendu-controle` produit
`face-repos-hanche.png`, `trois-quarts-repos-hanche.png` et `profil-repos-hanche.png` dans
`out/rendus/` (16 échantillons, contrôle seulement, non versionnés).
