# B4 — Poignet : croisillon, et prono-supination dans l'avant-bras

**Code** B4 · **Titre** Poignet · **Statut** `provisoire` (mécanisme complet et mesuré ; Tony valide sur images) ·
**Fichier** `fr3d/articulations/b4_poignet.py` · **Commit** : celui de la PR FR3DV2-4 « épaule et poignet ».

Chiffres : `python build.py` (contrôles `B4_poignet`) et l'artefact **`fr3d/articulations/mesures_b2_b4.json`**.
Tableau de correspondance et distances : **docs/FR3DV2-4-epaule-poignet.md** §2.

## 1. Principe mécanique

Deux mécanismes, quatre os ; **le coude B3 n'est pas touché**.

**Prono-supination : un manchon tournant au milieu de l'avant-bras**, d'axe l'axe de l'avant-bras *f* (celui de
B3 en extension, angle de port compris). L'os `avant_bras` (celui de B3) porte un **tourillon** qui prolonge le fût
d'avant-bras de B3, deux **collerettes** et un **secteur de butée** ; un nouvel os, `radius`, porte le **manchon**
qui tourne sur le tourillon, pris entre les deux collerettes (jeu axial), et dont la chambre et le fond enferment
la collerette basse (il ne peut pas glisser). Un **ergot** du manchon vient sur les deux faces du secteur : butées
de pronation et de supination. Pourquoi pas au coude : la charnière B3 n'a qu'un degré de liberté et doit le
garder ; un pivot au coude l'aurait rendue lâche (contrôle 4 : le tenon de B3 reste bloqué en rotation autour de
*f*). Anatomiquement, le radius tourne autour du cubitus le long de l'avant-bras, pas au coude.

**Poignet : un croisillon** (cardan à axes concourants) au centre du poignet W. Repère côté gauche, bras le long du
corps : *u* = *f* (vers la main) ; *v* = +Y, axe de flexion (la paume vient vers le corps) ; *w* = normale à la paume,
axe des inclinaisons (l'inclinaison radiale amène la main côté pouce, vers l'avant). Le `radius` porte une chape
d'axe *v* ; le croisillon (os `carpe`) porte deux paires de tourillons ; la main (os `main`) porte une chape d'axe
*w*. Flexion / extension : croisillon et main tournent autour de *v* ; inclinaisons : la main seule autour de *w*.

**Butées.** Flexion et extension : deux **barres** fixes du radius, que la chape de la main vient toucher ; leur
position angulaire est calculée sur les sommets des pièces mobiles projetés dans le plan de rotation
(`b4_poignet.angle_barre`). Inclinaisons : deux **ergots** du croisillon, que le pont de la main vient toucher.
Toutes les butées sont ensuite **mesurées** sur les maillages (fr3d.checks.amplitudes).

## 2. Pièces

| os | pièces |
|---|---|
| `avant_bras` (B3) | `tourillon`, `collerette_haute`, `collerette_basse`, `secteur_butee` |
| `radius` (nouveau) | `manchon`, `ergot`, `chambre`, `fond`, `fut_radius` ; **femelle** du poignet : `joue_radiale`, `joue_cubitale`, `bras_chape_*`, `pont_poignet`, `butee_flexion`, `butee_extension`, `bras_butee_*` |
| `carpe` (nouveau) | **mâle** : `bloc_v`, `axe_v`, `bloc_w`, `axe_w`, `ergot_radial`, `ergot_cubital` |
| `main` (nouveau) | **femelle** de l'étage *w* : `joue_palmaire`, `joue_dorsale`, `bras_main_*`, `pont_main`, `col_main`, `fut_main` |

Noms complets `FR2_sq_poignet_<pièce>.L/.R`. Le côté droit est le miroir du gauche, vérifié par empreinte.

**Raccord à Dummy 13** (scène seulement) : sous **11,0 cm** du centre du coude (le long de *f*), la membrure
d'avant-bras de Dummy 13 et sa bille de poignet (Ø 7,1 cm à 1,60 m) partent ; la main est coupée juste au-dessus
de sa cuvette (y local 0,2979 cm de figurine, la cavité finit à 0,29) : la cuvette part, paume et pouce restent ;
le fût de la main entre de 0,8 cm dans la paume.

## 3. Centre de rotation

- Poignet : W = (±19,747, −6,617, 79,567) cm = centre de poignet de B3 (bout de l'avant-bras, le long de *f*).
- Prono-supination : l'axe *f* passant par le centre du coude (±13,854, −6,617, 101,561) et par W.

## 4–6. Amplitudes, dimensions, contrôles

Voir **docs/FR3DV2-4-epaule-poignet.md** §2.

## 7. Images

`content/rendus/FR3DV2-4-passe-3/` : `face-max-poignet.png`, `trois-quarts-max-poignet.png`, `profil-max-poignet.png`.
