# FR3DV2-39 — planche « marche Δr » aux secteurs 4, 5 et 13 (14/12/2026)

Planche pour Tony : **voir** la marche entre les deux bords de coque aux secteurs 4, 5 et 13 avant de décider du
redessin. **Une vue, rien n'est modifié** : ni enveloppes, ni poids, ni seuils, ni butées ; aucun artefact de mesure
n'est réécrit. Chiffres repris tels quels de `docs/FR3DV2-39-deficit-redessin.md` § 1.2.

| image | pose | vue |
|---|---|---|
| `marche-dr-face-tendu.png` | coude tendu (0°) | face |
| `marche-dr-trois-quarts-tendu.png` | coude tendu (0°) | trois-quarts avant, côté gauche du personnage |
| `marche-dr-face-flechi.png` | coude fléchi (140°) | face |
| `marche-dr-trois-quarts-flechi.png` | coude fléchi (140°) | trois-quarts avant, côté gauche du personnage |

## Ce qu'on voit

- **Coque du bras** (w = 0) bleu-gris, **coque de l'avant-bras** (w = 1) beige ; la **bande de transition** (0 < w < 1)
  n'est **pas dessinée** : c'est l'ouverture que lames, soufflet ou peau doivent franchir, et ses deux bords sont les
  bords de coque de `chiffrage.json`.
- Aux secteurs **4 (orange), 5 (magenta), 13 (bleu)**, les sommets de bord de coque (sommet rigide qui partage une face
  avec la bande) sont marqués de **perles** de la couleur du secteur, sur les deux bords.
- **Tige noire** : l'axe du coude ω (`chiffrage.json`, `charniere`), ± 7,5 cm autour du point publié. La marche Δr est
  l'écart de distance à cet axe entre les deux bords.
- Chaque zone est **entourée** de sa couleur et reliée par un **trait fin** à sa cote, **dans la marge grise** ; rien
  n'est écrit sur le modèle. Zone cachée dans une vue : cercle et trait en pointillés, la cote le dit.

| secteur | où | manque (Δr seul, meilleur côté lisible) | marche entre les bords (Δr) |
|---|---|---:|---:|
| 4 | médial | **3,22 cm** | 3,62 cm |
| 5 | médial-arrière | **2,66 cm** | 2,91 cm |
| 13 | latéral-avant | **2,12 cm** | 3,47 cm |

Les chiffres de la consigne (3,22 / 2,66 / 2,12) sont le **déficit Δr seul** du § 1.2 (profondeur qui manque sous la
coque, meilleur côté lisible), pas Δr lui-même (3,62 / 2,91 / 3,47) : les deux sont sur la cote, le premier en gros.

## Comment c'est fait

- `rendu_marche_dr.py` (Blender 4.5.9, Cycles CPU, 32 échantillons) : peau de U du **cache de la passe A1**
  (`C:/Sessions/_workdirs/fr3dv2-39-a1-arep-20261213_223744_cecce8/sortie`, hors dépôt, lu en lecture seule — c'est
  la peau d'où `chiffrage.py` tire les bords de coque), posée par la cinématique publiée (`cdc.poser`), q_ref du
  cache, `B3.L.flexion` = 0° puis 140° (140 ∈ [135 ; 145]).
  - Contexte : la **silhouette publiée** du corps (`scene_ref.npz`, `co_sil`) ; on n'y retire que les faces du bras
    gauche (à moins de 0,6 cm de la peau du cache **et** dont la pièce d'ossature la plus proche est du bras). La main
    gauche suit l'avant-bras (même transformation rigide).
  - On ne garde de la peau du cache que les sommets du bras gauche (pièce d'ossature la plus proche portée par le bras,
    pièces de l'épaule B2 exclues du classement) **et** situés à moins de 15 cm du coude ou mobiles (w > 0) : la peau
    du bras ne bouge pas, plus haut la silhouette publiée est la même surface.
  - La silhouette publiée est l'union des corps : là où l'avant-bras touchait le flanc au repos, le flanc n'a pas de
    peau ; ces trous sont **bouchés à plat** (contexte seulement, jamais mesuré).
  - Sortie : 4 rendus + `projections.json` (points 2D des bords par secteur, visibles ou non par lancer de rayon).
- `annoter_marche_dr.py` (Python + PIL, sans Blender) : marge grise, cercles, traits, cotes →
  `marche-dr-<vue>-<pose>.png` et `annotations.json` (centre, rayon, visibilité de chaque repère).

Commandes :

    C:/dev/blender/blender-4.5.9-windows-x64/blender.exe -b --factory-startup --python-exit-code 1 \
        --python docs/FR3DV2-39-planche-marche-dr/rendu_marche_dr.py -- \
        --sortie C:/Sessions/_workdirs/fr3dv2-39-a1-arep-20261213_223744_cecce8/sortie --dossier <rendus> --echantillons 32
    python docs/FR3DV2-39-planche-marche-dr/annoter_marche_dr.py <rendus> docs/FR3DV2-39-planche-marche-dr

## Ce qui n'est pas fait

- **Deuxième planche (variante « marche effacée ») : pas faite, volontairement.** La marche fait 2,9 à 3,6 cm ; rien de
  publié ne dit quelle forme l'adoucirait : grossir la coque du bras de ~3 cm côté médial (4, 5) ou latéral-avant
  (13), ou rentrer celle de l'avant-bras dans une case à 0 (règle prudente de compression aux 4 – 5) ou dans `bras.L`.
  Chaque choix serait un redessin inventé pour l'image ; la consigne demande de ne pas l'improviser.
- Les secteurs 4 et 5 sont du côté du torse : dans les vues de l'avant, on les voit **au bord intérieur** du bras, pas
  de face. Une vue « face intérieure, torse retiré » a été essayée puis retirée (illisible).

Processus (`processus.json`) : 6 Blender (5 essais à 16 échantillons + le rendu final), 2 au plus en même temps,
tous BelowNormal, tous sortis avec le code 0 ; journal du rendu final : `rendu-final.log`. Trois autres Blender
(PID 20000, 24976, 25576) sont apparus pendant la session sans avoir été lancés par elle : notés, non touchés.
