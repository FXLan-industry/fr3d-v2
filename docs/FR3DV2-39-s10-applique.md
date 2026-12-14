# FR3DV2-39 — secteur 10, #53 appliqué : poche rognée sous la coque de `bras.L`, couche Δr comprimée localement, joue amincie à 0,36 cm (14/12/2026)

Arbitrage de Pepper (14/12/2026) : **l'interpénétration nulle est un seuil dur** ; **Δr est une couche souple interne**,
invisible sous la coque, qui **se comprime localement** là où la coque du bras descend sur la pile ; la marge de hauteur
du couloir est **+0,02 cm**. Seuils : `FR3DV2-39-seuils-reference.md`.

**Fenêtre de compression de Δr validée par Pepper (14/12/2026) : φ 213,75 → 237°**, flexions −1 → 18° et 107 → 145°.
C'est la fenêtre que la mesure a trouvée. Elle remplace la fenêtre de départ (φ 220 → 237°, −1 → 17° et 109 → 145°).
Les degrés de flexion 18° et 108° sur φ ≥ 220° sont **acceptés**. L'ordre est le bon : l'interpénétration nulle passe
avant la fenêtre. Δr est interne et invisible : aucun impact sur la silhouette ni sur le rendu.

**Branche `fr3dv2-39-a2-plus-b` (PR #53)**, départ head **`90c07cd`**, `merge-base` avec `main` = **`49600eb`**. Suite de
`FR3DV2-39-s10-v1-036.md` (inchangée).

## 0. Réponse courte

| à rendre | mesure | verdict |
|---|---|---|
| **interpénétrations, toute la course** | pile carbone + Δr appliquée, −1° → 145°, toute la profondeur de la poche : **0 point** hors du corps de référence (coque de `bras.L` et silhouette entre les coques), profondeur min **+0,0031 cm** ; contre-vérifications indépendantes sur d'autres échantillons : voir § 3 | **0** |
| **voxels de peau de `bras.L` traversés** (0,025 cm) | **0** avec Δr (appliquée) ; **0** sans Δr (pile carbone, jamais hors du corps) | **0** |
| coque / os, lames / os | dégagement min lames / os **0,352 cm** (≥ 0,35) ; la pile appliquée est un sous-ensemble de la pile mesurée en § 2.3 de la note 0,36 | tenu |
| coque / coque | aucun point de la pile par la coque de l'avant-bras ; enveloppes publiées inchangées (build : « aucune pénétration d'un voisin ») | tenu |
| **flexion** | **145°**, aucune position interdite (−1° → 145°) ; **butées 145,00° / −1,00°** (fût / pont, bec / pont), `Parametres` de B3 inchangés | tenu |
| **silhouette** | silhouette publiée inchangée : rien n'en sort à aucune flexion (0 point hors du corps, 17° compris, où le test est la silhouette de l'avant-bras elle-même) ; joue amincie : matière retirée **à l'intérieur** de l'os ; aucun voxel de 0,025 cm ne passe de dedans à dehors | **écart 0** |
| **Δr** | **0,40 cm** nominale (cote exacte 0,37) ; comprimée jusqu'à **0,15 cm** (pile carbone + Δr = **0,60 cm**) là où la coque descend ; pile carbone **toujours entière** (0,45) | propriété de la couche |
| **où Δr se comprime** | **fenêtre φ 213,75 → 237°** (validée) : sur φ 213,75 → 219,94°, flexions −1 → 16° et 107 → 145°, jusqu'à 0,25 cm ; sur φ ≥ 220°, flexions −1 → 18° et 108 → 145°, dont **18°** (φ 222,19 → 226,13°, 0,0125 cm) et **108°** (φ 220,50 et 222,19°, 0,025 / 0,0125 cm) acceptés — voir § 2 | **fenêtre validée** |
| **joue latérale** | amincie de **0,36 cm** par sa face latérale, appliquée dans `b3_coude.py` (marge du couloir +0,02) | appliquée |

**La phrase qui décide.** Interpénétration nulle sur toute la course, avec et sans Δr, 0 voxel de peau de `bras.L`
traversé, 145° et les butées tenus, silhouette intacte. Δr se comprime dans la **fenêtre φ 213,75 → 237°**,
c'est-à-dire toute la section de la bouche, aux flexions proches de l'extension et en flexion profonde. Elle descend
jusqu'à 0,60 cm de pile au rayon φ 219,94°. Ailleurs, elle est nominale.

*Historique de la passe* : la fenêtre demandée au départ était φ 220 → 237°. La mesure a montré que les 12 rayons
φ 213,75 → 219,94° en avaient besoin aussi, et qu'à φ ≥ 220° la lecture prudente à ±0,5° ajoutait 18° et 108°. Pepper
a validé cette fenêtre le 14/12/2026.

## 1. Ce qui est appliqué, et où

| élément | où il vit | ce qui change |
|---|---|---|
| **joue latérale amincie** 0,36 cm | `fr3d/articulations/b3_coude.py` : `AmincissementJoue`, `profondeur_amincissement`, `joue_laterale_amincie` ; la pièce `FR2_sq_coude_joue_laterale` (L, et R en miroir) | le maillage de la joue : 4 680 sommets, pas de 1°, rampe de 8 nœuds en ρ ; volume 7,514 → **6,621 cm³** (retiré 0,894 cm³ ; loi analytique de la mesure : 0,8943). Face médiale (s 1,25), alésage (ρ 0,5), bande ρ < 1,40 et les 62° hors de l'arc et des rampes : **intacts** |
| **couche Δr locale** | `fr3d/articulations/coude_secteur10.json` (artefact) et `fr3d/articulations/coude_secteur10.py` (`dr_local(φ, flexion)`) | par rayon de la bouche (41) et par flexion (−1° → 145°, pas 1°) : hauteur de pile logeable et épaisseur de Δr ; lecture conservatrice entre deux rayons ou deux flexions |
| **poche rognée** | idem (la poche = la pile appliquée, balayée sur toute sa profondeur β) | plafond = la surface du corps de référence vue du bras (coque de `bras.L`, et silhouette entre les coques) ; marge du couloir +0,02 au fond |

**Ce qui ne bouge pas** : `Parametres` de B3 (butées 145 / 1, charnière, tenon, jeux), `enveloppes.json`, B5, poids,
`segment_affinage`, la silhouette. La joue n'est **pas** un champ de `Parametres` : la scène Blender du coude
(`mesures_b3_coude.json`, paramètres comparés par le build) n'est pas périmée. Ce qu'elle mesure (angle de port,
première butée fût / pont, jeu main – hanche) ne fait pas intervenir la joue. Les artefacts Blender publiés qui voient
la joue (enveloppes : distance à l'os de `bras.L`) restent **du côté sûr** : on n'a fait que retirer de la matière à
l'os. Ils ne sont pas régénérés (pas de passe Blender).

**Un contrôle a vu le changement, à juste titre** : la largeur frontale de B3, enregistrée par la scène gelée des
longueurs (`mesures_longueurs.json`, sha256 fixé), est passée de **5,0727 à 4,9946 cm**. L'arête latérale de la joue,
qui est l'extrême en X, est amincie. Le contrôle 6 de `fr3d/checks/longueurs.py` compare désormais l'enregistrement
gelé à la chape à joue pleine (`b3_coude.pieces(..., amincissement=None)`). Il rejoue ensuite la décision écrite sur la
chape amincie : B3 plus étroite que le coude de la silhouette, la décision ne change pas. Il refuse enfin tout
amincissement qui élargirait B3. La scène gelée n'est pas touchée.

**Ce qui n'existe pas dans le modèle** : les lames et la pile ne sont pas des pièces de `fr3d/` (pas de maillage), comme
dans les passes précédentes. Ce qui est appliqué pour elles, c'est leur **gabarit publié** (`coude_secteur10.json`) et
les tests qui le tiennent (`tests/test_coude_secteur10.py`). Quand les lames seront dessinées, c'est ce gabarit qu'elles
devront respecter.

## 2. La couche Δr : où elle se comprime

Δr est la couche souple posée sur la pile carbone des lames. Elle garde son épaisseur **nominale** partout où la coque
de `bras.L` laisse la place. Là où la coque descend sur la bouche de la poche (près de l'extension et en flexion
profonde), elle **se comprime**, et la pile carbone reste entière. C'est la même propriété que la peau qui se
comprime : elle est voulue, et le modèle la porte.

Hauteur de pile (carbone 0,45 + Δr) au plus serré, par rayon, et les flexions où Δr se comprime :

| φ (°) | 213,75 | 216,00 | 217,13 | **219,94** | 220,50 | 222,19 | 225,00 | 227,25 | 227,81 | 230,63 | 233,44 | 236,25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| hauteur min (cm) | 0,675 | 0,638 | 0,613 | **0,600** | 0,613 | 0,613 | 0,625 | 0,650 | 0,700 | 0,788 | 0,800 | 0,825 |
| Δr min (cm) | 0,225 | 0,188 | 0,163 | **0,150** | 0,163 | 0,163 | 0,175 | 0,200 | 0,250 | 0,338 | 0,350 | 0,375 |
| flexions, extension | — | −1 → 5 | −1 → 9 | −1 → 16 | −1 → 16 | −1 → 18 | −1 → 18 | −1 → 17 | −1 → 14 | −1 → 7 | −1 → 7 | −1 → 2 |
| flexions, flexion profonde | 108 → 145 | 107 → 145 | 107 → 145 | 107 → 145 | 108 → 145 | 108 → 145 | 113 → 145 | 119 → 145 | — | — | — | — |

Rognage : pas de β 0,125°, flexions au demi-degré, chaque flexion entière prend la pire des trois valeurs θ − 0,5,
θ et θ + 0,5. Marge de **0,003 cm** sous la surface. Une première passe (β 0,25°, flexions 1°, marge 0) avait laissé
42 points dehors, jusqu'à 0,0023 cm, aux flexions 108 → 119° ; elle a été rejetée (§ 3).

**Fenêtre de compression de Δr : φ 213,75 → 237°** (validée par Pepper le 14/12/2026). C'est toute la section de la
bouche, qui commence à 213,75°. 1 421 cellules (rayon, flexion) sont comprimées.

- **φ 213,75 → 219,94°** (12 rayons) :
  - compression aux flexions −1 → 16° (à partir de φ 216,00°) et 107 → 145° ;
  - la pile y perd de 0,175 à 0,25 cm selon le rayon ;
  - le maximum, 0,25 cm, est au rayon φ 219,94°.
- **φ 220 → 237°** : compression aux flexions −1 → 18° et 108 → 145°. Les degrés **18°** et **108°**, acceptés,
  viennent de la lecture prudente à ±0,5° :
  - 18° sur φ 222,19 → 226,13° (0,0125 cm) ;
  - 108° sur φ 220,50° (0,025 cm) et φ 222,19° (0,0125 cm).
- Entre 19° et 106°, Δr est **nominale** sur toute la section.
- Sans cette compression, la pile traverserait la coque du bras. Δr est interne et invisible : la compression ne
  change ni la silhouette ni le rendu.
- Les champs `fenetre_pepper` et `zone_comprimee.hors_fenetre_pepper` de l'artefact `coude_secteur10.json` gardent la
  fenêtre de départ (φ 220 → 237°) et ce que la mesure a trouvé au-delà. C'est l'historique de la mesure ; la
  fenêtre en vigueur est celle-ci.
- Vers 17° (pose de référence), la compression de 0,025 cm sur φ 222 → 227° vient de la cote de grille : la section
  est pavée au demi-pas, et le haut d'une pile de grille dépasse de 0,025 cm le dernier échantillon dans la silhouette.
- Ailleurs que dans la bouche (λ 0,90, φ 213,75 → 236,25°) : Δr nominale.

## 3. Les mesures de l'état appliqué

**Mesure appliquée** (`applique_s10.py`, β 0,125°, flexions 1°) : 0 point de la pile appliquée hors du corps de
référence, profondeur min +0,0031 cm ; voxels de peau de `bras.L` traversés : **0** ; voxels de peau « touchés » (à
moins d'un voxel de la surface, sans la franchir) : 1 309. Ce dernier compte est de la proximité, pas une traversée
(`FR3DV2-39-s10-v1-036.md` § 2.1). Le ramener à 0 demanderait de laisser ~0,05 cm sous la surface, et la pile carbone
seule n'y logerait plus (`FR3DV2-39-s10-a2-b-retouche.md` : −0,09 cm). Ce n'est pas un seuil.

**Contre-vérifications indépendantes** (`verif_applique.py`) : la pile est reconstruite comme un consommateur la lit
(`coude_secteur10.dr_local`, lecture conservatrice entre deux rayons et deux flexions, chaque point à son propre φ),
puis testée sur d'autres échantillons que ceux du rognage :

| contre-vérification | échantillons | points posés testés | points hors du corps | profondeur min | voxels de `bras.L` traversés |
|---|---|---:|---:|---:|---:|
| sur la 1re passe de rognage (β 0,25°, marge 0) — **rejetée** | β 0,125°, flexions au demi-degré | 1 015 120 968 | **42** (108 → 119°) | **−0,0023 cm** | 11 |
| **décalée** (aucun échantillon commun avec le rognage) | β = 0,0625 + k·0,125°, flexions −0,75 + k·0,5° | 1 021 513 680 | **0** | **+0,0031 cm** | **0** |
| **fine** | β 0,0625°, flexions au demi-degré | 2 025 482 000 | **0** | **+0,0031 cm** | **0** |

La première passe a été corrigée parce que sa contre-vérification n'était pas à 0 (seuil dur) ; c'est la raison du
rognage au pas de β 0,125°, au demi-degré et avec la marge de 0,003 cm. Brutes : `verif_applique_passe1.json`,
`verif_applique_decale.json`, `verif_applique.json`.

**Sans Δr** (pile carbone seule) : jamais hors du corps, ≥ 0,125 cm sous la coque du bras à toute flexion (note 0,36,
§ 2.2), 0 voxel de peau traversé ni touché.

**Flexion, butées, lames** : la pile appliquée est un **sous-ensemble** de la pile 0,85 mesurée en § 2.3 de
`FR3DV2-39-s10-v1-036.md`. On n'a fait qu'en retirer des points. Ses résultats valent donc ici : 145°, aucune position
interdite, dégagement lames / os 0,352 cm, butées 145,00° / −1,00°, tenon 0,05 / 0,401.

## 4. Commandes et contrôles

    python docs/FR3DV2-39-s10-v1-joue-brutes/applique_s10.py --json docs/FR3DV2-39-s10-v1-joue-brutes/v1_joue_T036.json --grille <out>/grille_s10.npz --sil <out>/sil_large.npz --artefact fr3d/articulations/coude_secteur10.json
    python docs/FR3DV2-39-s10-v1-joue-brutes/verif_applique.py --json docs/FR3DV2-39-s10-v1-joue-brutes/v1_joue_T036.json --grille <out>/grille_s10.npz --sil <out>/sil_large.npz --beta-pas 0.125 --beta-decalage 0.0625 --flexion-decalage 0.25 --nom verif_applique_decale.json
    python docs/FR3DV2-39-s10-v1-joue-brutes/verif_applique.py ... --beta-pas 0.0625
    python -m unittest tests.test_coude_secteur10 tests.test_coude
    python build.py --sans-blender

Tests ajoutés (`tests/test_coude_secteur10.py`, dans le build) :
- joue amincie fermée et orientée ;
- volume retiré 0,894 ± 0,002 cm³ ;
- face médiale, alésage et bande ρ < 1,40 intacts ;
- profondeur 0,36 dans l'arc, 0 hors de l'arc et de ses rampes ;
- pièces L / R ;
- `Parametres` et butées inchangés ;
- artefact : même T que le modèle, 0 point hors du corps, 0 voxel traversé, carbone entier, Δr ∈ [0 ; nominale],
  nominale à 60°, lecture conservatrice.

Entrées : `grille_s10.npz` (sha256 `b8a8a8e0…8522`), `sil_large.npz` (sha256 `f21b7512…15ed0`). Python seul, aucun
Blender.
