# fr3d/render — planches larges

`planches.py` (Python pur) : les vues (`face`, `trois-quarts`, `profil`, `dos`), le nom des planches
`<vue>-<pose>-<sujet>.png` validé contre docs/PUBLIER.md, et `cadrage()` qui place la caméra pour
que toute la scène tienne dans l'image avec une marge — jamais un gros plan.

Le rendu lui-même est `fr3d/blender/rendu.py` (Cycles CPU), lancé par
`python build.py --rendu-controle` (16 échantillons, `out/rendus/`). Une planche publiée va dans
`content/rendus/<TICKET>-passe-<n>/` avec son `rendus.yaml`.
