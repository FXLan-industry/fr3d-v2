# fr3d/mesh — géométrie en Python pur

- `maillage.py` : `Maillage` (sommets, faces à normales sortantes), transformations, miroir X,
  volume signé, **forme canonique et empreinte** (identité indépendante de l'ordre des sommets).
- `primitives.py` : une seule construction, `revolution(profil)` ; `sphere`, `cylindre`, `calotte`
  en dérivent ; `oriente` pose l'axe local +Z sur un axe donné ; `fleche_corde` donne l'erreur de
  facettisation à comparer aux jeux.

Aucun `bpy`, aucun numpy. Tests : `tests/test_mesh.py`.
