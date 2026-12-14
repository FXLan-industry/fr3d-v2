# FR3DV2-39 — seuils de référence après le recadrage du 14/12/2026

**Cette note est la référence des critères de FR3DV2-39 à partir du 14/12/2026.** Les notes des passes précédentes
restent telles quelles (historique) ; là où elles emploient un critère abandonné, un bandeau en tête renvoie ici.

## Le cadre

FR3D-v2 est un **avatar numérique**, pas un robot réel. Ses matériaux sont **simulés** et **ne se dégradent pas**
(Tony, 14/12/2026). On n'emploie donc **plus aucun critère de résistance ni de durabilité**.

## Seuils qui restent (géométriques et visuels)

| seuil | ce qui est vérifié |
|---|---|
| **aucune interpénétration** | coque / coque, coque / os, peau / peau, pièce / peau : **0** à toute pose de la plage. Le dégagement de 2 m (0,35 cm) entre os et pièces mobiles reste la règle de non-contact de la chaîne de mesure. |
| **amplitude** | **145° visés, 135° minimum** (flexion du coude) ; butées et charnière **inchangées** |
| **silhouette propre** | écart **0** au pas de grille : rien ne sort de la silhouette, la peau extérieure ne bouge pas |
| **rendu crédible** | lecture visuelle de la silhouette et des bords |

Restent aussi, comme contraintes de conception du ticket et non comme seuils de résistance : la butée et la charnière
ne bougent pas, le tenon n'est pas touché.

## Critères abandonnés — ne plus les calculer, ne plus les citer comme seuils

| critère abandonné | où il apparaît dans les notes antérieures |
|---|---|
| tenue en **fatigue** | `FR3DV2-39-chiffrage-architectures-coude.md` (soufflet, § b) |
| **effet Mullins** | (cité dans les échanges de revue, pas dans les notes) |
| **limite d'allongement** des matériaux de peau (ε 50 % / 100 %) | `FR3DV2-39-chiffrage-architectures-coude.md` (joint CL déplacé, § c) |
| **épaisseur structurelle** de la joue, **épaisseur minimale restante**, **perte de section / de volume** | `FR3DV2-39-s10-v1-amincissement-joue.md` § 0 et § 5 |
| **jeux d'usure 0,05 / 0,04 cm** (impression / carbone) | `FR3DV2-39-bord-lisse-hybride.md` § 2.3 – 2.4, `FR3DV2-39-deficit-redessin.md`, `FR3DV2-39-s10-a2-b-couture.md` |
| **déficit « impression »** (pile FDM 0,73 cm, + Δr 1,10 cm) | `FR3DV2-39-bord-lisse-hybride.md`, `FR3DV2-39-deficit-redessin.md`, `FR3DV2-39-s10-a2-b-couture.md` |
| **coupe ≥ 0,05 cm sous la peau du bras** (condition 2 de #53, une épaisseur de peau) | `FR3DV2-39-s10-a2-b-retouche.md` § 2 – 3. Remplacée par : la pile ne **traverse** pas la peau de `bras.L` (interpénétration nulle) et la silhouette ne bouge pas. |

Les chiffres de pile **carbone** (0,44 / 0,45 cm, + Δr 0,81 / 0,85 cm) restent les dimensions de la pièce dessinée :
ce sont des cotes, pas des critères de durabilité.

## Passes mesurées dans ce cadre

- `FR3DV2-39-s10-v1-036.md` — V1 retenue par Pepper, amincissement local de la joue porté à 0,36 cm ; les voxels de peau
  de `bras.L` expliqués.
