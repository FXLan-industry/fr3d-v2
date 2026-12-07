# FR3DV2-4 — Liste des articulations du squelette et ordre de construction

Proposition de Friday, 7 décembre 2026. **Aucun rendu lancé** : ce document est une liste
argumentée, pas un build.

## 1. Principe de découpage

Le squelette est découpé en **modules d'articulation**, pas en os. Un module est une unité
réutilisable et documentée : il porte une fonction de mouvement, il a un centre de rotation, des
amplitudes, des pièces, des tolérances.

Deux familles :

- **Modules de liaison** — ils portent le mouvement entre deux segments (hanche, genou, cheville,
  épaule, coude, poignet, cou, segments de rachis).
- **Modules de terminaison** — ils ferment une chaîne et n'ont pas de débouché fonctionnel
  (doigts, orteils, tête).

**Objectif de réutilisation** : un futur squelette masculin doit reprendre **environ 85 %** de ces
modules. Ce qui change d'un sexe à l'autre n'est pas l'articulation, c'est **l'écartement des
ancrages et l'épaisseur des segments** — donc les modules sont conçus avec une **plage de réglage**
d'ancrage, jamais une cote figée.

## 2. Les modules

### Chaîne axiale

| # | module | DDL | amplitudes cibles (humain) | rôle |
|---|---|---|---|---|
| A1 | **Rachis lombaire** | 2 (flexion/extension, inclinaison) | flexion 40°, extension 25°, inclinaison 20° | porteur, encaisse la charge |
| A2 | **Rachis thoracique** | 2 (flexion/extension, inclinaison) | flexion 30°, extension 20°, inclinaison 20° | porteur, base des épaules |
| A3 | **Torsion du tronc** | 1 (rotation axiale) | 45° répartis | tourner le buste sans casser le bassin |
| A4 | **Cou** | 3 | flexion 45°, extension 45°, rotation 70°, inclinaison 45° | orienter la tête |
| A5 | **Base de tête** | 1 (tangage fin) | ±10° | ajuster le regard sans bouger le cou |

### Ceinture scapulaire et membre supérieur

| # | module | DDL | amplitudes cibles | rôle |
|---|---|---|---|---|
| B1 | **Clavicule / omoplate** | 2 (haussement, avancée) | 20° / 20° | élargir le bras, suit l'épaule |
| B2 | **Épaule** | 3 (rotule) | flexion 180°, abduction 180°, rotations 90/90 | la plus large amplitude du corps |
| B3 | **Coude** | 1 (charnière) | 0–145°, sans hyperextension | plier, porter |
| B4 | **Poignet** | 2 (croisillon) | flexion 80°, extension 70°, radial 20°, cubital 30° | orienter la main |
| B5 | **Main** | 4 par doigt (ou 1 en phase 1) | MCP 90°, IPP 100°, IPD 70° | prise |

### Ceinture pelvienne et membre inférieur

| # | module | DDL | amplitudes cibles | rôle |
|---|---|---|---|---|
| C1 | **Hanche** | 3 (rotule) | flexion 120°, extension 20°, abduction 45°, rotations 35/45 | marcher, s'asseoir |
| C2 | **Genou** | 1 (charnière + vis) | 0–140° | marcher, s'agenouiller |
| C3 | **Cheville** | 2 | dorsiflexion 20°, plantaire 50°, inversion/éversion 20° | poser le pied, pousser |
| C4 | **Orteils** | 1 (MTP) | extension 60° (45° = minimum fonctionnel de la marche, pas l'amplitude), flexion : butée à 0° | déroulé du pas |

### Interface

| # | module | rôle |
|---|---|---|
| D1 | **Bassin** | pièce maîtresse : reçoit C1, A1 et les ancrages des coques |
| D2 | **Cage thoracique** | reçoit A2, B1 ; support des coques de buste |

## 3. Ordre de construction

L'ordre suit une seule règle : **on construit d'abord ce qui permet de valider le mouvement le plus
tôt**, et on garde les petites pièces pour la fin, quand les tolérances de la chaîne sont connues.

1. **D1 — Bassin.** La pièce qui porte tout le reste : ses ancrages décident de tout.
2. **C1 — Hanche.** La plus large, la plus contrainte, celle qui décide de la marche.
3. **C2 — Genou.**
4. **C3 — Cheville.** Avec C1 et C2, la jambe est complète : **c'est là qu'on valide le cycle de
   marche**, avant d'aller plus haut.
5. **A1, A2, A3 — Rachis et torsion**, puis **D2 — cage thoracique** : le tronc doit tenir avant
   qu'on y pose des bras.
6. **B2 — Épaule**, puis **B1 — clavicule**.
7. **B3 — Coude**, puis **B4 — poignet.**
8. **A4, A5 — cou et base de tête.**
9. **C4 — orteils.**
10. **B5 — mains** (doigts ; phase 1 : un DDL par doigt, la main fine viendra après la marche).

Inversion de 9 et 10 (étape 6, décembre 2026) : la marche a besoin des orteils avant les mains — le déroulé du pas
passe par la métatarso-phalangienne, pas par les doigts. La proposition du 7 décembre les avait dans l'ordre inverse,
contre sa propre règle (« la marche d'abord ») ; la numérotation est corrigée, et `registre.ORDRE_CONSTRUCTION` avec.

**Justification de l'ordre** : la marche est le geste qui valide le plus de choses à la fois
(chaîne fermée, contact sol, équilibre, collisions). Elle n'a besoin que du bassin, de la hanche, du
genou, de la cheville et des orteils. Construire ces cinq modules en premier, c'est pouvoir dire
« le squelette marche » avant d'avoir touché aux bras.

## 4. Hiérarchie des largeurs de bande (pour la couche coques)

Décision de Tony, à conserver : **hanche la plus large**, puis **genoux et coudes**, puis
**poignets et chevilles plus fins**. La largeur de bande suit la place disponible et l'effort
transmis, pas l'esthétique.

## 5. Ce que chaque module doit documenter

Pour tenir l'objectif de réutilisation, tout module livré contient :

1. **Principe** — quelle forme porte le mouvement, et pourquoi.
2. **Pièces** — la liste, avec la pièce mâle et la pièce femelle identifiées.
3. **Centre de rotation** — coordonnées dans le repère du module, et dans le repère du squelette.
4. **Amplitudes** — mesurées, pas théoriques, avec l'angle de la première butée.
5. **Dimensions** — rayons, jeux, épaisseurs, tolérances.
6. **Plage de réglage** — ce qui peut bouger pour un squelette masculin sans réétudier la pièce.
7. **Planche de contrôle** — vues larges, au repos et en amplitude maximale.
