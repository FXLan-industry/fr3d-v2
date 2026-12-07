# references/

Les seven planches de référence du design, **en JPEG d'origine** (fichiers tels que Tony les a
publiés, 1 152 × 1 728 pour les vues de corps, 1 280 × 720 pour les deux planches de visage) :
ce ne sont pas des captures d'écran reconverties.

## Les sept fichiers

| fichier | ce que la planche montre | source Matrix |
|---|---|---|
| `ref-01-profil-droit-marche.jpg` | profil, marche vers la droite, talons | `mxc://matrix.blj.hk/evYIMaexVqGevAWfOXSnycam` |
| `ref-02-dos.jpg` | dos, colonne mécanique ouverte, fesses d'un seul tenant | `mxc://matrix.blj.hk/ErRNRoFSYUbxoHbdUkpcMiuO` |
| `ref-03-profil-gauche-marche.jpg` | profil, marche vers la gauche, cylindre cannelé dans la bande de hanche | `mxc://matrix.blj.hk/dNSleGamguQrxqYPSnfYUiZK` |
| `ref-04-trois-quarts-marche.jpg` | trois quarts en marche, **double disque au genou** | `mxc://matrix.blj.hk/rvNWtBxjpCMtGomDJtzbtgvu` |
| `ref-05-trois-quarts-debout.jpg` | trois quarts debout, pieds joints : bandes presque fermées au repos | `mxc://matrix.blj.hk/nkJrwaArPaGluFiXYEkuinZn` |
| `ref-06-expressions-visage.jpg` | six expressions du visage : neutre, sourire, surprise, hésitation, yeux fermés, moue | `mxc://matrix.blj.hk/TrPGHTYOiwQYNHiofhchdsYJ` |
| `ref-07-tete-buste-tour.jpg` | tête, cou et haut du torse sur quatre vues | `mxc://matrix.blj.hk/UBntyRXGmTOEiIpnmyESfDNK` |

Les empreintes SHA-256 de chaque fichier sont dans `references/SHA256SUMS` : un fichier qui change
se voit.

## Nommage

`ref-NN-<vue>.jpg` — un fichier par planche, numéroté dans l'ordre de réception, avec la vue dans le
nom. Si une planche en remplace une autre, on garde l'ancienne sous le suffixe `-remplacee-` plutôt
que de l'écraser : une référence qui change est une information.

## Statut de ces images

**Cible pour la logique des articulations et pour les proportions, pas pour le design dans
l'immédiat.** La doctrine du projet est : **l'articulation d'abord, l'esthétique ensuite.** Les
éléments purement décoratifs (disques, veinures, talons) ne sont pas des exigences de construction
tant qu'une décision de Tony ne les a pas promus.

Ce sont des **sculptures**, pas des études biomécaniques : hanches hautes, jambes longues, genoux
très rapprochés en marche. **Aucune cote ne se relève sur ces images.** La logique qu'elles
transmettent est une architecture : squelette visible dans les bandes, jamais un vide ; chaque
articulation a sa bande, sa pièce et son axe ; la hiérarchie des largeurs va de la hanche (la plus
large) à la cheville (la plus fine).

## Ce que les images ont déjà appris

- **La hanche** : bande large, franchement oblique (haute à l'arrière, basse vers l'aine), avec un
  cylindre cannelé visible dedans ; la coque de cuisse remonte devant et la couvre, donc l'ouverture
  s'élargit vers l'arrière — ce n'est pas une ouverture de largeur constante.
- **La fesse** : en porcelaine d'un seul tenant avec le bassin, la bande passe au-dessus et à
  l'extérieur d'elle, jamais en travers.
- **Le genou** : **deux disques côte à côte**, donc un module à deux axes, pas une charnière simple —
  et les disques internes se touchent quand les jambes sont jointes.
- **Le dos** : pas de coque. La colonne est ouverte et visible du crâne au sacrum, avec des
  segments lumineux. Le squelette du rachis devra donc être **conçu pour être vu**.
- **Le cou** : entièrement mécanique, aucune coque, sur les quatre vues de `ref-07`.
- **Les épaules** : les plaques de poitrine s'arrêtent au sternum ; l'épaule est nue de coque.
- **Au repos, les bandes se lisent comme des coutures** ; c'est en mouvement que la mécanique
  apparaît. Une planche au repos ne prouve donc jamais qu'une bande est correctement remplie.

## Question laissée ouverte

**Le visage peut-il rester une coque rigide ?** `ref-06` montre des paupières qui se ferment et une
bouche qui s'ouvre ; une coque rigide ne fait ni l'un ni l'autre. `ref-07` montre des lignes d'or à
la place exacte d'une mâchoire articulée (de l'oreille au menton, puis au menton à la verticale),
mais ce peut être une veinure décorative. Si la mâchoire est réellement une pièce, la tête reste
rigide et la méthode tient. Sinon, le visage serait la seule partie du corps à ne pas être en coque
rigide. **Trancher demande une vue de la tête de profil, bouche ouverte** : décision de Tony, pas
déduction sur une impression.
