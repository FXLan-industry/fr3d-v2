# FR3DV2-27 — sources : direction de flexion des doigts à la MCP (Ishii et al. 2020, 4DCT)

Lecture seule, 2026-12-11. **Bibliographie chiffrée, pas une géométrie** : aucun chiffre de ce document n'entre dans le
code, aucun paramètre de B5 n'est changé. Branche `fr3dv2-27-sources-flexion`, partie de `fr3dv2-27-arche-palmaire`
(PR #32) à `dd315a6`. Tony n'a pas encore donné son accord sur la forme.

Seul est cité ce qui a été **ouvert dans cette passe**.

**L'article** : Ishii K, Oki S, Iwamoto T, Jinzaki M, Nagura T, Matsumoto M, Nakamura M. *Quantitative analysis of
metacarpophalangeal joints during active flexion using four-dimensional computed tomography.* Clinical Biomechanics
80 (2020) 105188, 7 pages, doi:10.1016/j.clinbiomech.2020.105188, PMID 33080527.

**Accès** : texte intégral lu dans la **version éditeur** (PDF Elsevier, 7 pages, métadonnées `Subject` = « Clinical
Biomechanics, 80 (2020) 105188 », déposé par la Graduate School of Medicine de Keio) dans le dépôt institutionnel
KOARA : `https://koara.lib.keio.ac.jp/xoonips/modules/xoonips/download.php/KO70001001-20205500-0003.pdf?file_id=160938`
(lien trouvé par Europe PMC, `fullTextUrlList`). Les pages citées ci-dessous sont **les pages imprimées de l'article**
(1 à 7), identiques aux pages du PDF. Le matériel supplémentaire (Supplemental Fig. 1 et 2) n'a **pas** été ouvert.

## 0. Anomalies, en tête

1. **Le PDF éditeur est fermé** : `clinbiomech.com/article/S0268-0033(20)30307-7/pdf` → HTTP 403 ;
   `sciencedirect.com/science/article/pii/S0268003320303077` → HTTP 403. Contourné par le dépôt KOARA (version
   publiée, ci-dessus). Le DOI `…2020.105227` essayé d'abord est **faux** (HTTP 404) : le bon est `…2020.105188`.
2. **L'article ne chiffre PAS la convergence vers la tubérosité du scaphoïde.** Elle n'apparaît qu'**une fois**, dans
   l'introduction, comme un fait général, **sans chiffre, sans repère, sans référence** : « When grasping and releasing
   a subject, these fingers converge to scaphoid tuberosity » (§ 1, p. 1). Aucun angle de convergence n'est mesuré ni
   rapporté nulle part (résultats, figures, tableaux). **La ligne « angle de convergence » du tableau est vide.**
3. **L'article ne mesure pas une direction de flexion dans un repère de la main.** Il mesure, **dans le repère du
   métacarpien de chaque doigt**, l'abduction radio-ulnaire et la prono-supination de P1 **en fonction de l'angle de
   flexion de la MCP**. La « déviation » est donc une rotation de P1 autour de l'axe X du métacarpien, pas un plan de
   flexion incliné.
4. **Contradiction interne sur le sens de rotation de l'index** : le résumé (p. 1) et les résultats (§ 3.1, p. 4)
   disent **supination jusqu'à 40° puis pronation** ; la discussion (§ 4, p. 5, 1ᵉʳ paragraphe) dit « the index finger
   **pronates** in the early stage of flexion, and then, **supinates** » ; puis le paragraphe suivant (p. 5) redit
   « supinates until 40° of flexion, and then, pronates ». Le tableau 2 (p. 6) donne « 6.8° (supination) / 2.9°
   (pronation) ». **On retient la version des résultats** (3 occurrences contre 1) ; la phrase de la discussion est
   une coquille probable, **à ne pas citer**.
5. **Les IP ne sont pas mesurées** : « a large motion artifact occurred owing to the small bone in the PIP and DIP
   joints » (§ 4, limites, p. 7). Rien de chiffré sur l'IPP ni l'IPD.
6. **Les amplitudes de flexion de la MCP mesurées sont bien en dessous de la cible de B5** (§ 3.1, p. 4), auriculaire
   surtout : 63,5° en moyenne en fin de prise, contre 90° dans B5 (voir § 4, point P3).
7. **Signes moins** : la police mathématique du PDF n'a pas été décodée par l'extraction de texte (pypdf, sans
   fontTools) ; les signes « − » apparaissent comme des blancs. Leur sens est établi par la légende de la Fig. 4
   (p. 4) : « pronation(−)-supination(+) (A) and radial(−)-ulnar(+) abduction (B) ». Les bornes basses d'amplitude
   (« 1.5–76.4° » etc.) portent ce même blanc : **lues −1,5, −3,7, −3,7, −8,2** (hyperextension de départ), **à
   confirmer sur la page rendue** (pas de rendu d'image disponible dans cette passe).
8. **Les valeurs point par point des courbes (tous les 10°) ne sont que dans les graphiques** Fig. 4-A et 4-B (p. 4),
   non lus (pas de rendu d'image). En particulier, **l'angle d'abduction absolu de P1 en extension (au départ) n'est
   écrit nulle part en chiffres** : seuls le sens et la variation au cours de la flexion le sont.

## 1. Le repère de l'article (sa définition, pas la nôtre)

§ 2.3.2, p. 2–3, Fig. 2 (p. 3) — un repère **par os** (métacarpien et P1, même construction) :

- **Origine** : « the midpoint between the bilateral center points of the condyle », supposé centre de la tête.
- **Y** : « the principal axis of inertia on the bone cortex » (axe long de l'os).
- **X** : produit vectoriel de Y et du vecteur joignant les centres des deux condyles, « pointing toward the palm
  direction » (palmaire).
- **Z** : produit vectoriel de Y et X (≈ axe transverse, l'axe de flexion).
- **Angles** (§ 2.3.4, p. 3) : Euler **z-x-y** de P1 **par rapport au métacarpien** ; autour de X = abduction
  radio-ulnaire, autour de Y = supination-pronation, autour de Z = extension-flexion.
- **Signes** (légende Fig. 4, p. 4) : pronation −, supination + ; radiale −, ulnaire +. Mains gauches et droites
  poolées (20 mains), « No left-right or sex differences were observed » (§ 3.1, p. 4) : les signes sont donc
  **anatomiques** (miroir entre gauche et droite), la convention de miroir n'est pas écrite.
- **Mouvement** (§ 2.2, p. 2, Fig. 1) : flexion **active simultanée des quatre doigts**, de l'extension à « full
  grip », en 5 s, à plat ventre, coudes et doigts tendus ; pouce non fléchi. Les angles de la MCP **ne sont pas
  isolés** : les IP fléchissent en même temps (non mesurées).
- **Échantillon** (§ 2.1, p. 2) : 10 volontaires sains (5 H, 5 F), 31,7 ans (26–34), deux mains = 20 mains.

## 2. Le tableau

| # | Grandeur | Index | Majeur | Annulaire | Auriculaire | Repère (de l'article) | Provenance | Page |
|---|----------|-------|--------|-----------|-------------|-----------------------|------------|------|
| T1 | **Sens de l'abduction de P1 en extension** (« to converge these fingertips ») | **ulnaire** | non dit | **radiale** | **radiale** | repère du métacarpien, rotation autour de X | § 3.1 ; redit § 4 | 4 ; 5 |
| T2 | Valeur absolue de cette abduction en extension | — | — | — | — | idem | **seulement en graphique**, Fig. 4-B, non lue | 4 |
| T3 | **Variation de l'abduction pendant la flexion** (moyenne) | **13,7° radiale** (p < 0,05) | non significative (p = 0,99) | **5,4° ulnaire** (p < 0,05) | **12,3° ulnaire** (p < 0,05) | idem | § 3.1, texte ; courbes Fig. 4-B | 4 |
| T4 | Tendance en fin de flexion | « Each radial or ulnar abduction angle approached 0° accompanied with flexion » (tous) | | | | idem | § 3.1 ; § 4 | 4 ; 5 |
| T5 | **Rotation axiale de P1 pendant la flexion** | **supination 6,8° jusqu'à 40°**, puis **pronation 2,9°** jusqu'à la fin | **supination 7,2°** | **supination 7,6°** | **supination 9,7°** | repère du métacarpien, rotation autour de Y ; + = supination | § 3.1 ; Tableau 2 ; Fig. 4-A | 4 ; 6 |
| T6 | Amplitude de flexion MCP mesurée (moyenne, extension → fin de prise) | −1,5 → 76,4° | −3,7 → 81,8° | −3,7 → 74,9° | −8,2 → 63,5° | autour de Z | § 3.1 (signes : anomalie 7) | 4 |
| T7 | Axe hélicoïdal de la flexion entière | passe « extremely close » au milieu des centres des condyles (l'origine) | | | | repère du métacarpien | § 3.2 ; Fig. 5 | 4 ; 5 |
| T8 | Orientation moyenne de l'axe hélicoïdal, index vs auriculaire | « The helical axis showed pronation in ulnar fingers » ; écart **21°** en prono-supination et **10°** en abduction entre index et auriculaire | | | | repère du métacarpien | § 4, texte ; Fig. 5 (valeurs par doigt seulement en graphique) | 6 |
| T9 | Translation de l'axe hélicoïdal | vers palmaire + proximal entre 30 et 60°, vers dorsal + proximal au-delà de 60° ; plus grande pour annulaire et auriculaire | | | | plan sagittal X-Y du métacarpien | § 3.2 ; Fig. 6 ; § 4 | 4 ; 5–6 |
| T10 | **Angle de convergence vers la tubérosité du scaphoïde** | **non chiffré** | | | | **aucun** | § 1, phrase qualitative seule | 1 |
| T11 | Butées IPP / IPD | **non mesurées** (artefacts) | | | | — | § 4, limites | 7 |

Pour comparaison, le Tableau 2 (p. 6) reprend deux études optoélectroniques (marqueurs cutanés, dont l'article
discute l'artefact de peau, p. 6) : Degeorges 2005 (N = 6) supination 1° / 5° / 8° / 13° ; Buczek 2011 (N = 20)
pronation 3,9° / supination 11,8° / 15,2° / 20,9° (index / majeur / annulaire / auriculaire). **Non ouvertes ici** :
citées seulement telles que reprises par Ishii.

### 2.1 La direction de flexion de chaque doigt, en clair

Dans le repère de son métacarpien, **P1 part dévié vers le centre de la main** en extension (index vers l'ulnaire,
annulaire et auriculaire vers le radial ; majeur non significatif), « to converge these fingertips » ; **pendant la
flexion, cette déviation revient vers 0°** (l'index revient de 13,7° vers le radial, l'annulaire de 5,4° et
l'auriculaire de 12,3° vers l'ulnaire). **En fin de prise, P1 tend à prolonger l'axe de son métacarpien**, à la
précision « approached 0° » près. La convergence des doigts fléchis ne vient donc **pas** d'une déviation de la MCP
dans ces données ; elle viendrait de l'orientation des métacarpiens eux-mêmes (l'éventail) et de la supination
croissante vers l'ulnaire (T5) — **c'est une lecture, pas une phrase de l'article**.

### 2.2 La rotation propre à chaque MCP, et la morphologie invoquée

- Sens et amplitude : T5. Supination croissante de l'index à l'auriculaire (7,2 → 9,7° pour les trois ulnaires) ;
  l'index seul s'inverse après 40°, que les auteurs relient à la pince pouce-index à 40° (§ 4, p. 5).
- Morphologie (§ 4, p. 5) : « asymmetric articular surfaces of the second and fifth metacarpals » (facteur statique),
  plus les muscles (facteur dynamique) ; « we believe that the anatomical morphology of the metacarpal head is most
  involved in the rotation » ; écart de rayon de courbure entre tête métacarpienne et base de P1 (Dumont 2009,
  non ouvert) ; pour MC2 : « the narrow dorsal articular surface is located on the ulnar side », qui sert l'opposition
  par « ulnar abduction and supination of the second MCP joint » ; ligaments collatéraux insérés plus dorsalement que le
  centre de rotation, donc lâches en extension (abduction et rotation permises), tendus en flexion (§ 4, p. 5).
- Aucune de ces explications n'est quantifiée (pas de mesure de la tête dans l'article).

## 3. Ce que B5 cite déjà pour l'IPP et l'IPD de l'auriculaire

**Il n'y a pas de butée propre à l'auriculaire** : les butées sont **communes aux quatre doigts**.

| Butée | Valeur | Fichier : ligne | Source écrite à côté |
|-------|--------|-----------------|----------------------|
| IPP (cible) | 100° | `fr3d/articulations/b5_main.py:69` (`CIBLES_FLEXION`) | commentaire l. 68 : « docs/FR3DV2-4-etape7-b5.md § 3 : amplitudes ACTIVES, AMA Guides » |
| IPD (cible) | 70° | `fr3d/articulations/b5_main.py:69` | idem |
| IPP / IPD (butées dessinées) | 100,5° / 70,5° (cible + 0,5°) | `fr3d/articulations/b5_main.py:299` (`butee_flexion`) | commentaire l. 297 : règle « cible + 0,5° », pas de source anatomique propre |
| Couplage IPD / IPP | 0,70 | `fr3d/articulations/b5_main.py:73` | « Rijpkema & Girard 1991 (couplage tendineux), = 70/100 » |

La source, dans `docs/FR3DV2-4-etape7-b5.md` § 1.6 (l. 80–83) : *AMA Guides to the Evaluation of Permanent
Impairment*, 5ᵉ éd. (2001), chap. 16, fig. 16-23 (PIP) et 16-21 (DIP), « 0 % de déficit à 100°, 70° », **lu sur des
reproductions des figures (support de cours AADEP de Darby), pas dans le livre** ; redit en dette au § 9 (l. 235–236).

**Les deux butées sont sourcées.** Le papier de 2020 **ne dit rien de chiffré sur les IP** (T11) : il ne contredit ni
ne confirme 100° / 70°. Il qualifie seulement les IP de « practically hinge joints » (§ 4, p. 6), ce qui est
cohérent avec les charnières à un axe de B5. **La source en place suffit pour ce qu'elle est** — un seuil
d'évaluation (0 % de déficit), lisible et cité — et **aucune autre source n'a été cherchée**, comme demandé. Ses deux
limites, déjà écrites dans le document de l'étape 7 et rappelées ici sans être résolues : (1) c'est un **seuil de
barème**, pas une moyenne normative avec écart ; (2) elle est lue en **source secondaire**, et elle **ne distingue pas
l'auriculaire** des autres doigts.

## 4. Ce qui se transpose, et ce qui ne se transpose pas

Repère de B5 (méthode § 8.2) : (u, v, w), +w palmaire, v < 0 vers le pouce ; métacarpiens = barres **parallèles** à u ;
MCP = écartement autour de ±w fixe dans la paume (`axe_ecartement`, `b5_main.py:752`), puis flexion ; **pas de
rotation axiale des doigts**.

| # | Grandeur | Verdict | Conversion nommée (non appliquée) / hypothèse |
|---|----------|---------|-----------------------------------------------|
| P1 | Sens de l'abduction de P1 en extension (T1) et retour vers 0° en flexion (T3, T4) | **Utilisable tel quel en sens**, pas en valeur absolue | Le sens se lit dans B5 : index vers +v, annulaire et auriculaire vers −v = `ecart` négatif selon `sens_ecartement` (adduction). Valeur au départ : **absente** (T2, graphique non lu). La variation (13,7 / 5,4 / 12,3°) est une **différence entre extension et fin de prise**, pas une butée. |
| P2 | Rotation axiale de P1 (T5) | **Conversion nommée** | (a) B5 n'a pas de degré de liberté axial aux doigts : l'introduire est un changement de modèle, pas un paramètre ; (b) passage du signe anatomique (supination +) au signe du repère indirect de B5, **miroir entre L et D** ; (c) la valeur est donnée **à la fin de la prise de l'article** (63,5–81,8° de MCP), pas à 90°. |
| P3 | Amplitudes de flexion MCP (T6) | **Ne se transpose pas sans hypothèse** | Mouvement des quatre doigts ensemble en prise active rapide, IP libres : ce n'est **pas** une amplitude maximale isolée de la MCP. Comparer 63,5° (auriculaire) à la cible de 90° de B5 (AMA) demande l'hypothèse « fin de prise = butée », que l'article ne fait pas. À signaler, pas à appliquer. |
| P4 | Supination à 90° de MCP (extrapolée) | **Ne se transpose pas sans hypothèse** | Toute valeur au-delà de l'amplitude mesurée suppose une loi (linéaire ? plateau ?) que l'article ne donne pas ; les courbes Fig. 4-A ne sont pas lues. |
| P5 | Axe hélicoïdal au centre de la tête (T7) | **Utilisable tel quel, qualitativement** | Justifie un pivot MCP au centre de la tête (milieu des condyles). B5 n'a pas de condyles : il faut nommer quel point de la barre MC tient lieu de « milieu des centres des condyles ». |
| P6 | Orientation de l'axe hélicoïdal, écart 21° / 10° index–auriculaire (T8) | **Conversion nommée** | Écart relatif entre deux repères métacarpiens distincts ; pour le reporter dans B5, il faut l'orientation de chaque métacarpien dans la paume (l'éventail), que B5 n'a pas (barres parallèles) et que FR3DV2-27 instruit à part. Valeurs par doigt : graphique Fig. 5 non lu. |
| P7 | Translation de l'axe (T9) | **Ne se transpose pas** | Sens seulement, pas de valeur dans le texte (Fig. 6 non lue) ; une charnière fixe de B5 ne la représente pas. |
| P8 | Convergence vers la tubérosité du scaphoïde (T10) | **Rien à transposer** | Non chiffrée, sans repère. Une cible « vers le scaphoïde » dans B5 demanderait une source qui la mesure, et un scaphoïde (B5 n'a pas de carpe). |

## 5. Ce qui reste sans source

- **L'angle de convergence des doigts fléchis vers la tubérosité du scaphoïde** : aucune valeur, aucun repère, dans
  aucune page ouverte. L'article de 2020 l'affirme sans le mesurer.
- **L'abduction absolue de P1 en extension** et les courbes point par point (Fig. 4-A/B, 5, 6) : dans l'article, mais
  seulement en graphique ; une lecture sur la page rendue (ou les données supplémentaires) est nécessaire.
- **Butées IPP / IPD propres à l'auriculaire** : la source en place est commune aux quatre doigts et c'est un seuil de
  barème ; une **étude normative avec moyennes et écarts par doigt** serait nécessaire pour distinguer l'auriculaire —
  **non cherchée**, conformément au brief (la source en place suffit pour la cible actuelle).
- **Les études optoélectroniques** du Tableau 2 (Degeorges 2005, Buczek 2011) : non ouvertes.

## 6. À trancher (Pepper)

1. **Faut-il un degré de liberté axial (supination) aux doigts de B5 ?** L'article le mesure (7–10° en prise, croissant
   vers l'ulnaire) ; B5 n'en a pas. C'est un changement de modèle, pas un réglage.
2. **La convergence au poing est-elle à porter par les métacarpiens (l'éventail) plutôt que par la MCP ?** L'article
   montre que la déviation MCP **revient vers 0° en flexion** : si on suit cette donnée, la convergence ne se règle pas
   à la MCP.
3. **L'écart de 63,5° (auriculaire, fin de prise active) contre 90° (cible AMA de B5)** est-il un sujet ? L'article ne
   mesure pas une amplitude maximale : rien n'oblige à changer la cible, mais l'écart mérite d'être su.
4. **Lire les figures** (Fig. 4, 5, 6) sur la page rendue, et le matériel supplémentaire, avant toute valeur absolue.
