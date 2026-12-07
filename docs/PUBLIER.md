# PUBLIER — comment un agent ajoute du contenu au site

Ce document est la règle. Le site ne lit que ce qui est décrit ici ; ce qui n'est pas conforme n'est
pas publié.

Trois types de fichiers, et rien d'autre : **un rendu de passe**, **une entrée de journal**, **une
demande de décision**. Aucun agent ne touche au HTML ni au code du site.

---

## 1. Les cinq règles

1. **On publie par passe, pas par étape.** Une étape (par exemple « la hanche ») contient plusieurs
   passes ; c'est la passe qui produit un commit et des planches. Un dossier par passe.
2. **Le nom d'une planche dit la vue et la pose**, jamais un numéro seul. `profil-45-hanche.png` se
   lit ; `planche_87_calotte.png` ne se lit pas.
3. **Chaque fichier de rendu porte son artefact** : branche, commit, date, échantillons, script,
   largeur des images. Une planche publiée sans son commit n'est pas vérifiable.
4. **Une décision tranchée ne se réécrit jamais**, hors le report unique de la réponse dans le bloc
   `reponse` au moment où Tony tranche. Toute autre modification passe par une nouvelle version à
   côté (`-v2.yaml`), et l'ancienne reste.
5. **Tout chiffre publié cite son artefact** — commit, sortie de test, ou nom du fichier de mesure.
   Un chiffre sans provenance ne se publie pas.

Deux règles supplémentaires, héritées du travail sur les planches :

- **Aucune cote ne se relève sur une planche de design** (décalage mesuré de 1,7 %). Une planche
  porte des angles et des constats, pas des dimensions à reprendre.
- **Le PNG maître reste en pleine résolution** ; un dérivé `-web.jpg` de 1 600 px de large, qualité 85,
  est le seul fichier chargé par le site. Sans lui, le dépôt double à chaque passe.

---

## 2. Arborescence

    content/
      rendus/
        FR3DV2-4-passe-1/          <- un dossier par passe
          rendus.yaml
          face-repos-hanche.png
          face-repos-hanche-web.jpg
          trois-quarts-45-hanche.png
          trois-quarts-45-hanche-web.jpg
          profil-45-hanche.png
          profil-45-hanche-web.jpg
      journal/
        2026-12-07-premier-squelette.md
      decisions/
        hanche-recouvrement-cuisse.yaml

Le nom du dossier de passe est `<TICKET>-passe-<n>`. L'identifiant de ticket est celui du projet
FR3DV2 (`FR3DV2-4`), jamais celui de l'ancien projet.

---

## 3. Nom des planches

`<vue>-<pose>-<sujet>.png`

- **vue** : `face`, `trois-quarts`, `profil`, `dos`
- **pose** : `repos`, `<angle>` en degrés (`45`), `max`
- **sujet** : le module ou la zone, en un mot (`hanche`, `genou`, `epaule`, `marche`)

Si une planche montre plusieurs vues côte à côte, on la nomme par ce qu'elle est :
`planche-ensemble-<sujet>.png`. Une planche d'ensemble ne remplace jamais les vues individuelles :
elle les accompagne.

### 3bis. Annotations : rien sur le modèle

Règles (retours de Tony du 7 décembre 2026), contrôlées par `fr3d/render/mise_en_page.py` sur la mise en page
relevée au rendu (`mise_en_page.json`, écrit au même passage que les PNG) ; une planche non conforme n'est pas
rendue :

- un cercle d'articulation est **vide** : trait seul, aucun remplissage, aucun texte ni fond blanc dedans ;
- la valeur est dans **sa propre étiquette, dans la marge grise**, reliée au cercle par un **trait fin court** qui
  s'arrête au bord du cercle (au plus la moitié de la distance cercle → bord du cadre) et **ne traverse ni tronc,
  ni bassin, ni cuisse** (enveloppes convexes projetées des pièces de l'ossature) ;
- **aucune boîte d'annotation** (texte, fond) **sur l'enveloppe projetée du modèle, ni à moins de la marge de
  garde** (12 px de l'image maître), silhouette en calque comprise ;
- **rayon d'un cercle plafonné à 1,6 × R_CERCLE** de la planche ; deux articulations éloignées = deux cercles
  séparés, jamais un cercle fusionné ;
- ce qui est petit se désigne par une flèche et un libellé court.

---

## 4. `rendus.yaml` — un fichier par passe

Champs d'en-tête, tous obligatoires :

| champ | contenu |
|---|---|
| `ticket` | `FR3DV2-4` |
| `projet` | `fr3dv2` (le nouveau site ne publie que ce projet) |
| `passe` | numéro de passe, entier |
| `titre` | le sujet en quelques mots |
| `date` | `AAAA-MM-JJ` |
| `branche` | branche du dépôt de travail |
| `commit` | SHA court du commit qui porte la géométrie |
| `script` | fichier de rendu utilisé |
| `echantillons` | nombre d'échantillons Blender |
| `eclairage` | `doux` ou autre, en clair |
| `cotes_affichees` | `true` / `false` |

Puis la liste `planches` : `fichier`, `vue`, `pose`, `sujet`, `legende` (une phrase), `largeur_px`.

Exemple :

```yaml
ticket: FR3DV2-4
projet: fr3dv2
passe: 1
titre: Squelette nu, couleur mate, sans design
date: 2026-12-07
branche: fr3dv2-squelette
commit: 0000000
script: tools/render_pass.py
echantillons: 128
eclairage: doux
cotes_affichees: false
planches:
  - fichier: face-repos-hanche.png
    vue: face
    pose: repos
    sujet: hanche
    legende: "au repos, la bande de hanche se lit comme une couture"
    largeur_px: 1440
  - fichier: profil-45-hanche.png
    vue: profil
    pose: 45
    sujet: hanche
    legende: "à 45° de flexion, le recouvrement tient et rien ne s'ouvre"
    largeur_px: 1440
```

---

## 5. Entrée de journal — `content/journal/AAAA-MM-JJ-<titre>.md`

Une entrée par événement daté. Front matter :

| champ | contenu |
|---|---|
| `date` | `AAAA-MM-JJ` |
| `titre` | le titre affiché |
| `ticket` | `FR3DV2-4` |
| `passe` | numéro, ou vide |
| `commit` | SHA court, ou vide |
| `images_avant` | liste de fichiers, ou vide |
| `images_apres` | liste de fichiers, ou vide |

Le corps dit trois choses, dans cet ordre : **ce qui a changé**, **ce qui est prouvé** (avec
l'artefact), **ce qui reste ouvert**. Rien d'autre. Un journal qui raconte la méthode est un journal
qu'on ne relit pas.

---

## 6. Demande de décision — `content/decisions/<id>.yaml`

C'est le seul objet sur lequel Tony tranche, et il tranche **sur images**. Une demande sans images
larges est refusée à la publication.

### Images : obligatoires, et pas n'importe lesquelles

Le champ `images` est **requis** et doit contenir **au minimum trois vues** :

- une **face**
- une **trois-quarts**
- une **profil**

Chacune montre **le torse entier au moins**, idéalement le modèle entier, et la zone concernée doit
être **entourée ou fléchée**. Les gros plans sont possibles, mais **en complément, jamais seuls**.

Une demande qui ne satisfait pas ces trois vues ne se publie pas. Ce n'est pas une préférence de
forme : une décision prise sur un gros plan se prend sur une illusion, et une décision prise sur un
défaut invisible de face mène à un modèle qui casse au premier mouvement.

### Options : obligatoires, de 2 à 4

Chaque option a :

- `cle` — identifiant court, sans espaces (`ouvert`, `ferme`)
- `libelle` — quelques mots, c'est le texte du bouton
- `description` — deux ou trois phrases
- `image` — facultatif, **si l'option se voit**

### Schéma complet

| champ | requis | contenu |
|---|---|---|
| `id` | oui | identifiant du fichier, sans espaces |
| `titre` | oui | la question en une phrase |
| `question` | oui | ce qu'on demande de trancher, formulé comme une question |
| `contexte` | oui | ce qui est construit, avec commit et planches |
| `images` | oui | au moins trois : face, trois-quarts, profil. `fichier`, `vue`, `legende` |
| `options` | oui | 2 à 4. `cle`, `libelle`, `description`, `image` facultative |
| `recommandation` | oui | la clé recommandée, ou `aucune` |
| `impact` | oui | ce que la décision change, et ce qu'elle bloque si elle n'est pas prise |
| `statut` | oui | `ouverte`, `tranchee` ou `abandonnee` |
| `cree_le` | oui | `AAAA-MM-JJ` |
| `cree_par` | oui | `Friday` |
| `reponse` | oui | bloc vide à la publication : `option`, `par`, `le`, `message` |

**Le bloc `reponse` reste vide dans le dépôt.** C'est le site qui stocke le choix de Tony ; une fois
la décision tranchée, l'agent reporte le choix dans le fichier — et le fichier n'est plus modifié
ensuite. Une nouvelle question appelle un nouveau fichier.

---

## 7. Contrôle avant publication

À vérifier avant d'ouvrir la PR :

- [ ] le dossier de passe porte le ticket FR3DV2 et son numéro de passe
- [ ] chaque planche est nommée `vue-pose-sujet.png`
- [ ] chaque planche a son dérivé `-web.jpg` de 1 600 px
- [ ] `rendus.yaml` porte branche, commit, script, échantillons
- [ ] aucune cote n'est présentée comme dimension à reprendre
- [ ] chaque chiffre du journal cite son artefact
- [ ] une décision a au moins face, trois-quarts et profil, torse entier, zone cerclée
- [ ] une décision a 2 à 4 options, chacune avec sa clé
- [ ] le bloc `reponse` est vide
- [ ] si une décision est tranchée, le fichier est nouveau (l'ancien n'est pas réécrit)

---

## 8. Exemple complet de demande de décision

> **EXEMPLE DE FORME — NE PAS PUBLIER.**
> Cet exemple vient de l'ancien projet `friday3d`, qui est clos. La hanche sera refaite en deux
> couches dans FR3DV2. Il ne sert qu'à montrer la forme attendue d'un fichier, et il ne doit pas
> être transformé en décision réelle.

```yaml
# EXEMPLE — NE PAS PUBLIER (projet friday3d, clos)
id: hanche-t-oblique-bout-ouvert
titre: Le bout du T oblique de D4 — ouvert, ou fermé par une pièce ?
question: >
  La découpe de hanche oblique se termine, en bas, par un T sur la ligne D4.
  Ce T est ouvert : on voit le squelette à travers. Faut-il le fermer par une pièce ?
contexte: >
  Hanche option A construite (FR3D-87 passe 7, commit dea20eb, planches fd3506d).
  Le T mesure 36,9° sur D4 et a été validé sur image. La flexion atteint 48° sans
  ouverture du recouvrement ; au-delà de 51°, la cuisse touche le bas-ventre.
images:
  - fichier: face-repos-hanche.png
    vue: face
    legende: "au repos, le T se lit comme une couture"
  - fichier: trois-quarts-45-hanche.png
    vue: trois-quarts
    legende: "à 45°, le T reste fermé par le recouvrement"
  - fichier: profil-45-hanche.png
    vue: profil
    legende: "de profil, le squelette apparaît dans la fente du T"
options:
  - cle: ouvert
    libelle: On laisse ouvert
    description: >
      Le squelette reste visible dans la fente, ce qui est la doctrine du projet.
      Aucune pièce à modéliser, aucun jeu à tenir.
  - cle: ferme
    libelle: Une pièce ferme le T
    description: >
      Une pièce vient boucher la fente. Plus net au repos, mais il faut lui donner
      un jeu qui suive 48° de flexion, et elle redevient visible en mouvement —
      donc on n'a rien gagné sauf au repos.
recommandation: ouvert
impact: >
  Décision d'aspect, sans effet sur les amplitudes mesurées. Bloque seulement la
  finition de la coque de cuisse.
statut: ouverte
cree_le: 2026-12-07
cree_par: Friday
reponse:
  option: null
  par: null
  le: null
  message: null
```

Un fichier de décision publié sans ses trois vues est une erreur de publication, pas une variante.
