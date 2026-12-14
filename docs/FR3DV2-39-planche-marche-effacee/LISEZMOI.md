# FR3DV2-39 — planche « marche effacée » aux secteurs 4, 5 et 13 (14/12/2026)

Variante de la planche « marche Δr » (branche `fr3dv2-39-planche-marche-dr`, `docs/FR3DV2-39-planche-marche-dr/`) :
**mêmes quatre vues, même cadrage, mêmes couleurs, mêmes conventions de marge**, pour les comparer côte à côte. La
différence : aux secteurs 4, 5 et 13, les deux bords de coque sont **raccordés** dans un **artefact de vue**.

**C'est une vue, pas une modification.** Ni enveloppes, ni poids publiés, ni seuils, ni butées, ni B5, ni
`segment_affinage` ne sont touchés ; aucun artefact de mesure n'est réécrit. Le volume retouché n'existe que dans la
scène de rendu (et dans `retouche.json`, qui le décrit), dessiné en **vert** et annoncé comme tel dans la légende.

| image | pose | vue |
|---|---|---|
| `marche-effacee-face-tendu.png` | coude tendu (0°) | face |
| `marche-effacee-trois-quarts-tendu.png` | coude tendu (0°) | trois-quarts avant, côté gauche du personnage |
| `marche-effacee-face-flechi.png` | coude fléchi (140°) | face |
| `marche-effacee-trois-quarts-flechi.png` | coude fléchi (140°) | trois-quarts avant, côté gauche du personnage |

## En une phrase

La marche s'efface **sans rien épaissir** (0,00 cm) en prolongeant la coque la plus proche de l'axe sur la peau
publiée — mais alors **le coude ne plie plus au-delà de 20°** : la retouche honnête existe, elle coûte la flexion.

## Pourquoi pas un épaississement

Aux bords des trois secteurs, la normale de la peau est presque **parallèle à l'axe du coude ω** (|n·ω| médian
**0,97 / 0,85 / 0,89** aux 4 / 5 / 13) : ces bords sont sur les **faces latérales de la charnière** (côté médial aux 4
et 5, côté latéral au 13), et la marche Δr — écart de distance à ω — se lit **dans le plan** de ces faces, pas en
épaisseur. Un volume ajouté le long de la normale n'éloigne le bord de ω que de n·u par cm (u : direction radiale ;
n·u médian 0,19 / 0,37 / 0,26). Pour raccorder par épaississement il faudrait **18,9 / 7,8 / 13,2 cm** (Δr / n·u) :
le bras ne serait plus le modèle. **Pas dessiné, refusé.**

## La retouche dessinée

- **Côté retouché : celui dont le bord est le plus près de ω** — le **bras** aux 4 et 5 (bord à 1,29 et 2,03 cm de ω,
  contre 4,91 et 4,93 pour l'avant-bras), l'**avant-bras** au 13 (4,17 contre 7,64 pour le bras ; `chiffrage.json`).
  **Pourquoi lui** : c'est le seul côté où **ajouter** de la coque raccorde ; de l'autre côté, il faudrait **retirer**
  de la coque (reculer le bord lointain jusqu'au rayon du bord proche). Ce retrait ne créerait aucun croisement en
  flexion (les coques retouchées seraient un sous-ensemble des coques d'origine), mais il **agrandit l'ouverture** à
  couvrir au lieu d'ajouter du volume : c'est l'autre réponse possible, non dessinée ici (la consigne demande le volume
  ajouté).
- **Forme** : la coque proche est **prolongée sur la peau publiée de la bande** du même secteur (sommets du cache A1,
  aucune surface inventée), jusqu'à la distance à ω du bord opposé, en ne gardant que la partie **reliée** au bord
  d'origine (au 4, un morceau de bande à ~9,7 cm, sur une autre nappe de peau, passait le critère de rayon : écarté).
  La partie prolongée suit rigidement son segment, comme une coque.
- **Épaississement : 0,00 cm** dans les trois secteurs (et au maximum global) : la peau n'est pas déplacée, elle change
  seulement de côté.

| secteur | côté prolongé | prolongement le long de la peau | marche lue avant → après | flexion conservée | 1er croisement |
|---|---|---:|---:|---:|---:|
| 4 (médial) | bras | 3,40 cm | 4,12 → **0,65 cm** | 23° | 24° |
| 5 (médial-arrière) | bras | 2,86 cm | 2,96 → **0** (bande fermée au cœur du secteur) | 24° | 25° |
| 13 (latéral-avant) | avant-bras | 3,62 cm | 3,98 → **0,48 cm** | **20°** | 21° |
| **max** | | | | **20°** | |

« Marche lue » : même lecture que `chiffrage.py` (cœur du secteur |Δφ| ≤ 5,625°, par tranche de 1,5° le sommet de bord
le plus loin de l'axe de l'avant-bras, médiane des distances à ω), appliquée aux bords avant et après ; elle donne
4,12 / 2,96 / 3,98 avant, au lieu de 3,62 / 2,91 / 3,47 dans `chiffrage.json`, parce que `chiffrage.py` ne lit les bords
que dans une fenêtre de λ autour des limites de bande (ici on lit tout le bord). Les 3,22 / 2,66 / 2,12 de la consigne
sont le **déficit** Δr seul du § 1.2 de `docs/FR3DV2-39-deficit-redessin.md`, pas la marche elle-même.

## Flexion : ce qui a été mesuré

La butée (145°) n'est pas modifiée. Balayage de **−1° à 145° par pas de 1°** (la plage de `chiffrage.py`), peau posée
par la cinématique publiée (`cdc.poser`) ; à chaque angle, **intersections exactes** (`BVHTree.overlap`, sans sommet
commun) entre les triangles de la coque prolongée et ceux de la coque opposée.

- 0 croisement de −1° à 20° dans les trois secteurs ; **premiers croisements à 21° (13), 24° (4), 25° (5)**, puis ils
  croissent (au 13 : 5, 25, 52, 82 paires de 21° à 24°) ; à 140°, 24 / 14 / 29 paires.
- La pose de référence du cache est à 17° : la coque prolongée ne supporte que **3° de flexion** au-delà.
- **Témoin** (même mesure sur les coques d'origine, sans retouche) : elles se coupent déjà entre elles de −1° à 5° et à
  partir de 43° (jusqu'à 38 paires) ; le chiffre de la retouche ne compte que les paires où un triangle **prolongé**
  est en jeu, ces croisements d'origine n'y entrent pas.
- Les images à 140° montrent la coque prolongée **telle qu'elle est posée**, traversant la coque opposée : c'est ce que
  coûte la marche effacée, pas un défaut de rendu.

## Comment c'est fait

- `rendu_marche_effacee.py` (Blender 4.5.9, Cycles CPU, 32 échantillons) : `rendu_marche_dr.py` de la planche Δr, plus
  la retouche, la lecture de la marche, le balayage de flexion et `retouche.json`.
- `annoter_marche_effacee.py` (Python + PIL) : la mise en page de la planche Δr ; cotes dans la marge grise reliées par
  un trait fin, rien sur le modèle ; chiffres lus dans `retouche.json`.
- **Artefact de vue** : `w_vue.npz` (`w` : poids de VUE par sommet de la peau du cache, `ext` : sommets prolongés) et
  `retouche.json` (chiffres de la marge, balayage complet par angle et par secteur). Ils ne remplacent rien : les
  poids publiés restent ceux du cache et de `chiffrage.json`.
- Cache lu en lecture seule : `C:/Sessions/_workdirs/fr3dv2-39-a1-arep-20261213_223744_cecce8/sortie` (hors dépôt).

Commandes :

    C:/dev/blender/blender-4.5.9-windows-x64/blender.exe -b --factory-startup --python-exit-code 1 \
        --python docs/FR3DV2-39-planche-marche-effacee/rendu_marche_effacee.py -- \
        --sortie C:/Sessions/_workdirs/fr3dv2-39-a1-arep-20261213_223744_cecce8/sortie --dossier <rendus absolu> --echantillons 32
    python docs/FR3DV2-39-planche-marche-effacee/annoter_marche_effacee.py <rendus> docs/FR3DV2-39-planche-marche-effacee

`--dossier` doit être un chemin **absolu** : un chemin relatif est résolu par Blender depuis la racine du disque.

## Limites de lecture

- La retouche est sur les **faces latérales de la charnière** : dans les vues de face et de trois-quarts (celles de la
  planche Δr), elles sont vues **de biais** ; le vert y est une bande étroite le long des bords, plus lisible coude
  fléchi. On n'a pas ajouté de vue le long de ω : la planche Δr l'avait essayée et retirée (illisible).
- Là où la bande se ferme (secteur 5 au cœur, bords du 13), des triangles relient un sommet du bras à un sommet de
  l'avant-bras : ils ne sont d'aucune coque et ne sont pas dessinés (en flexion ils s'étireraient en lanières).
- Raccord par secteur : aux limites 3|4, 5|6, 12|13 et 13|14 le prolongement s'arrête net (pas de fondu entre secteurs).

Processus (`processus.json`) : 5 Blender lancés, 2 au plus en même temps, tous BelowNormal, aucun vivant à la fin ;
journal du rendu retenu : `rendu-final.log`.
