# FR3DV2-27 — sources : orientation des métacarpiens 2 à 5 dans le plan de la paume, et du 1ᵉʳ au repos

Lecture seule, 2026-12-11. **Bibliographie argumentée, pas une géométrie** : aucun chiffre de ce document n'entre dans
le code. Branche `fr3dv2-27-sources-eventail`, partie de `fr3dv2-27-arche-palmaire` (PR #32) à `586bc52`.

Seules sont citées comme sources les pages **ouvertes** dans cette passe (texte intégral, ou résumé quand c'est dit).

## 0. Anomalies, en tête

1. **El-Shennawy 2001 est fermé ; seul le résumé a été lu.** Le texte intégral n'a pas été obtenu :
   `jhandsurg.org/article/S0363-5023(01)01648-3/pdf` et `/fulltext` → HTTP 403 ; ScienceDirect
   (`pii/S0363502301016483`) → HTTP 403 ; OpenAlex `doi:10.1053/jhsu.2001.28761` → `is_oa: False`,
   `oa_status: closed`, `any_repository_has_fulltext: False` (aucun manuscrit d'auteur, aucun dépôt, pas de PMC).
   **Le résumé (PubMed 11721246) ne donne ni l'éventail des métacarpiens 2–5 ni l'orientation au repos du 1ᵉʳ** : il ne
   donne que des **amplitudes** de mouvement (§ 1). On ne sait pas si le texte intégral contient un éventail : le résumé
   décrit une étude de cinématique (mouvements), pas de morphologie au repos. **Rien n'est extrapolé du résumé.**
2. **Le repli ne donne pas non plus l'orientation au repos du 1ᵉʳ métacarpien dans un repère de la main.** Les trois
   articles PMC ouverts (Halilaj 2013, Crisco 2015 *J Biomech Eng*, Crisco 2015 *J Hand Surg*) expriment tout dans le
   **repère du trapèze** (TCS), et ne publient que des **mouvements relatifs** (axes hélicoïdaux) ; Halilaj 2013
   *définit* un neutre (axes des deux repères alignés), il ne le *mesure* pas.
3. **Les identifiants du brief sont décalés** : PMC4574857 n'est pas « Halilaj 2014 » mais **Crisco, Patel, Halilaj,
   Moore 2015**, *J Biomech Eng* 137(10):101002 (PMID 26201612). PMC4306611 (« Crisco 2015 ») est **Crisco, Halilaj,
   Moore, Patel, Weiss, Ladd**, *J Hand Surg Am* 2015;40(2):289–296 (PMID 25542440, mis en ligne déc. 2014).
4. **Le sens de `w` du brief contredit la méthode.** Le brief dit « `w` vers le dos » ; le document de méthode
   (§ 8.2, trois ancrages indépendants) établit **+w = palmaire**, repère (u, v, w) indirect, **v < 0 = vers le
   pouce**. Ce document suit le § 8.2. À trancher dans les prochains briefs (§ 5).
5. **Numéros de page** : PMC4306611 et PMC3594374 sont des **manuscrits d'auteur** (NIHMS) ; la pagination de la revue
   n'y figure pas page par page. Les provenances sont donc données par **section, tableau ou figure**, avec la plage de
   pages de l'article publié. PMC4574857 est la version éditeur (numéro d'article 101002, pages 1010021–1010028).

## 1. Le tableau des valeurs trouvées

Aucune ligne n'est une **orientation au repos** d'un métacarpien dans le plan de la paume : il n'y en a aucune dans les
pages ouvertes. Ce qui suit est tout ce qui s'en approche, avec son repère.

| # | Os | Grandeur | Valeur | Repère de mesure (tel qu'écrit) | Provenance | Accès |
|---|----|----------|--------|--------------------------------|------------|-------|
| A1 | MC2 / MC3 / MC4 / MC5 | amplitude flexion-extension CMC | 11° / 7° / 20° / 27° | **non lu** (résumé seul) | El-Shennawy 2001, résumé, *J Hand Surg Am* 26(6):1030–1035 | résumé seul |
| A2 | MC2 / MC3 / MC4 / MC5 | amplitude déviation radio-ulnaire CMC | 2° / 4° / 7° / 13° | **non lu** | idem, résumé | résumé seul |
| A3 | MC2 / MC3 / MC4 / MC5 | amplitude prono-supination CMC | 5° / 5° / 27° / 22° | **non lu** | idem, résumé | résumé seul |
| A4 | MC5 | flexion-extension, CMC4 immobilisée | 28° (« reduced by 40% ») | **non lu** | idem, résumé | résumé seul |
| A5 | MC2–MC5 | position des axes de rotation | FE : « within the base of each respective metacarpal bone » ; RU : « passes through the distal carpal bone … except in the 3rd CMC joint » (base de MC3) ; PS : « through the base of the respective metacarpal except in the 3rd CMC joint where it is located within the hamate » | qualitatif, sans repère | idem, résumé | résumé seul |
| B1 | MC1 / trapèze | axe d'extension-flexion | azimut **63°** côté radial depuis −X (dorsal), SD 13°, IC 4° ; élévation **21°** vers proximal hors du plan X–Z, SD 13° | TCS : +X volaire, +Y proximal, +Z radial, origine au point d'inflexion de la selle trapézienne ; plan X–Z = plan articulaire du trapèze | Crisco 2015 *JHS*, Results § 3 et Fig. 3c / 3a ; *J Hand Surg Am* 40(2):289–296 | texte intégral (PMC) |
| B2 | MC1 / trapèze | axe d'abduction-adduction | azimut **4°** côté ulnaire depuis +X (volaire), SD 11° ; élévation **25°** vers distal, SD 14° | idem TCS | idem, Results § 4 et Fig. 3c / 3b | texte intégral |
| B3 | MC1 / trapèze | angle entre les deux axes | **124°** (SD 19°, IC 6°) ; distance minimale 9,2 mm | idem TCS | idem, Results § 5 et Fig. 4 | texte intégral |
| B4 | MC1 / trapèze | amplitudes et rotations couplées | Ex-Fl **45°** → ≈ **16°** de rotation interne ; Ab-Ad **42°** → ≈ **18°** de rotation externe | idem TCS ; positions extrêmes, gabarit d'Ex-Fl incliné de 30° sur le dos de la main | idem, Results § 3–4, Methods (Imaging) | texte intégral |
| C1 | MC1 / trapèze | directions principales de rotation | azimuts des axes hélicoïdaux ≈ **−15°** et **130°** ; N→F : azimut moyen 117° (SD 31°) | TCS identique (Fig. 2) ; azimut dans X–Z, 0° = +X | Crisco 2015 *J Biomech Eng* 137(10):101002, Results et Fig. 4 ; Methods (Kinematic Description) | texte intégral (PMC, version éditeur) |
| C2 | MC1 / trapèze | élévation de l'axe en fonction de l'azimut | 1ʳᵉ harmonique, amplitude **36,566°**, phase −2,347 rad ; RMSE 14,5° | idem | idem, **Table 1**, Fig. 5 | texte intégral |
| D1 | MC1 / trapèze | variabilité inter-sujets des repères | orientation **3,1 ± 2,7°** (TPM 2,8 ± 2,3° ; MC1 3,5 ± 3,1°) | SCS trapèze et MC1 par courbures principales ; neutre = « position where the axes of the two segment coordinate systems are aligned » (définition) | Halilaj 2013, *J Biomech* 46(5):1031–1034, § 2.3, § 3.2, Fig. 5 | texte intégral (PMC) |

**Le 1ᵉʳ métacarpien au repos** : aucune des quatre sources ne donne son orientation par rapport à la paume, au 2ᵉ ou
au 3ᵉ métacarpien. Les scans « neutral » de Crisco 2015 *JBE* (Methods : « neutral position braced with a modified thumb
spica splint ») servent de **position de départ** des transformations ; l'orientation de MC1 dans ce neutre n'est pas
publiée.

## 2. Ce qui se projette dans (u, v), et ce qui ne se projette pas

Rappel du repère de B5 (méthode § 8.2) : `u` le long de la paume, `v` en travers (v < 0 vers le pouce), **+w
palmaire**. Un éventail est une rotation **autour de w**, lue dans le plan (u, v). Aujourd'hui les quatre barres
`<doigt>_mc` de B5 vont de (fin − 0,3 ; v_doigt ; 0) à (u_mcp ; v_doigt ; 0) (`fr3d/articulations/b5_main.py:1133`
et `centres_doigt`, l. 546) : **toutes parallèles à `u`, l'éventail du modèle vaut 0** (index : v = −2,625, § 22).

| # | Projection dans (u, v) |
|---|------------------------|
| A1, A3 | **Hors plan par nature** : la flexion-extension tourne autour d'un axe transverse (≈ v), la prono-supination autour de l'axe du métacarpien (≈ u). Aucune des deux n'est un éventail. Et le repère n'est pas lu. |
| A2 | **Pas projectible sans hypothèse.** La déviation radio-ulnaire est la seule composante qui *serait* une rotation dans (u, v) — mais c'est une **amplitude**, pas une orientation au repos, et le résumé ne dit ni autour de quel axe (perpendiculaire au dos de la main ? au métacarpien ? au capitatum ?), ni le repère. Hypothèse nécessaire : « axe RU ∥ w ». Seul le texte intégral la lèverait. |
| A4, A5 | Qualitatif ; aucun chiffre d'orientation. A5 situe les centres de rotation (base des métacarpiens, carpe distal) sans coordonnées. |
| B1–B4, C1–C2, D1 | **Pas projectible sans hypothèse.** Tout est dans le TCS. Passer du TCS à (u, v, w) demande la **rotation trapèze → paume**, qu'aucune source ouverte ne publie ; B5 n'a pas de trapèze. Le gabarit « 30° to the dorsum of the hand » (B4) est l'inclinaison d'une plaque de positionnement, pas celle du trapèze. Conversion nécessaire : R(TCS → u, v, w), à mesurer sur un scanner de main au neutre. Ce verrou est le même que celui déjà noté pour Hollister (orientation dans la main illisible). |
| B3 | Un angle entre deux axes est invariant par rotation de repère : **124° vaut dans tout repère**, mais il ne dit pas comment les axes sont posés par rapport à la paume. Déjà utilisé dans B5 (axes CMC). |

**Conclusion** : rien, dans les pages ouvertes, ne se projette tel quel dans (u, v) comme orientation d'un métacarpien.

## 3. Ce qui reste sans source

« Pas de source » est le résultat, pour chacune de ces grandeurs :

| Grandeur manquante | Ce qui l'établirait |
|--------------------|---------------------|
| **Angles d'éventail au repos MC2 → MC5** dans le plan de la paume (divergence entre axes des diaphyses) | Le texte intégral d'El-Shennawy 2001 *s'il* les donne (inconnu) ; sinon une mesure sur modèles osseux CT d'une main au neutre (axes diaphysaires par ACP, projetés sur un plan de paume défini par MC2–MC5) |
| **Point de convergence** des axes vers le carpe (capitatum ? lunatum ?) | Même mesure CT ; aucune source lue |
| **Orientation au repos de MC1** par rapport à MC2 / MC3 ou au plan de la paume | Aucune source littérature ouverte. B5 a sa propre mesure cutanée (FR3DV2-26 § 10.8, `pouce_neutre_palmaire_deg`) — une mesure, pas une référence |
| **Orientation du trapèze (TCS) dans la main** | Scanner de main au neutre avec trapèze et MC2–MC3 ; seule voie pour convertir B1–C2 |
| **Bornes de déviation radio-ulnaire MC2–MC5 avec repère** | Texte intégral d'El-Shennawy 2001 (A2 n'a pas de repère) |
| **Coordonnées des centres de rotation CMC 2–5** | Texte intégral d'El-Shennawy 2001 (A5 est qualitatif) |
| **Couplage éventail ↔ flexion de l'arche** (MC4 / MC5 qui divergent en se fléchissant) | Aucune source lue |

Pistes **non ouvertes** (titres de recherche, **pas des sources**) : une recherche « metacarpal divergence angle … palm
plane CT » ne remonte aucune étude d'éventail ; les plus proches portent sur la courbure ou le plan du 5ᵉ métacarpien
(PMC4641089, PMC8313143, *Orthopaedic Surgery* 2021 sur l'hamatum). Non lues, non citées.

## 4. Commandes

- Résumé El-Shennawy : `efetch.fcgi?db=pubmed&id=11721246&rettype=abstract` ; métadonnées : Crossref
  `query.title=…` → DOI `10.1053/jhsu.2001.28761` ; accès : OpenAlex `works/doi:10.1053/jhsu.2001.28761`.
- Textes PMC : `efetch.fcgi?db=pmc&id=3594374|4306611` (XML complet) ; PMC4574857 : l'XML eutils ne contient que le
  résumé (restriction éditeur), texte intégral lu sur `pmc.ncbi.nlm.nih.gov/articles/PMC4574857/`.

## 5. Ce que Pepper doit trancher

1. **Obtenir El-Shennawy 2001 en texte intégral** (accès institutionnel, prêt entre bibliothèques, achat à l'unité) —
   c'est la seule source nommée pour l'éventail, et on ne sait pas si elle le contient.
2. **Ou mesurer l'éventail** sur un jeu de modèles osseux CT d'une main au neutre : une mesure, étiquetée comme telle,
   pas une référence publiée. Elle donnerait aussi R(TCS → paume) pour convertir Crisco.
3. **Ou poursuivre la piste « éventail » en HYPOTHÈSE déclarée**, sans chiffre publié.
4. **Le sens de `w` dans les briefs** : « vers le dos » (brief) contre « palmaire » (méthode § 8.2).
