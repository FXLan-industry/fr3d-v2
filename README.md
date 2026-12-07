# FR3D-v2 — squelette mécanique et coques carbone

Mannequin féminin de **1,60 m**, construit en **deux couches** :

- **Dessous, un squelette mécanique mobile** qui porte toutes les articulations.
- **Dessus, des coques fines et rigides en carbone blanc nacré**, chacune fixée à **un seul os**,
  qui donnent la silhouette et cachent le squelette.
- **Là où deux coques se rejoignent, on voit le squelette — jamais un vide.**

## Ordre de construction

1. **Le squelette féminin de 1,60 m**, couleur unie mate et contrastée, **sans design**.
2. **La validation du mouvement** : amplitudes, cycle de marche, aucune collision.
3. **Les coques.**
4. **Le design, en dernier.**

## Articulations comme modules réutilisables

Chaque articulation est documentée comme un **module** : principe, pièces, centre de rotation,
amplitudes, dimensions. Objectif : qu'un futur **squelette masculin** reprenne **environ 85 %**
du travail.

## Ce qui a précédé

L'ancien projet (`friday3d`, tickets `FR3D-*`) est **clos** ; son document de clôture est
**FR3D-89**. Rien n'est supprimé : dépôt et branches restent disponibles comme référence.
**Ce dépôt-ci n'en reprend aucun code** : le projet Blender est écrit neuf.

## Structure

| dossier | contenu |
|---|---|
| `references/` | les planches de référence du design (JPEG) |
| `docs/` | notes de méthode, schémas, mesures ; règles dans `CONVENTIONS.md`, fiche type dans `MODULE.md` |
| `fr3d/` | le code : géométrie, mesures, un fichier par articulation, contrôles, rendus, scripts Blender |
| `tests/` | tests sans Blender |
| `content/` | ce que le site publie (docs/PUBLIER.md) |

Build et contrôles, une seule commande (Blender 4.5.9 LTS) : `python build.py`
(`--sans-blender` pour la CI, `--rendu-controle` pour trois planches à 16 échantillons).

## Suivi

Le suivi du travail se fait dans Plane, projet **FR3D-v2** (tickets `FR3DV2-*`).

## Licence

Voir `LICENSE` (à définir avant la première publication de rendus).
