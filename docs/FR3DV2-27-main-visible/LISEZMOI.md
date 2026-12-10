# FR3DV2-27 — la main B5, visible

Images hors de `content/rendus` (ce ne sont pas des planches publiées : pas de `rendus.yaml`, pas de contrôle de
mise en page). Rendu seul : aucune pièce, aucun paramètre, aucune butée, aucun marqueur, aucune enveloppe de B5 n'est modifié ;
aucun build. Main **gauche**, à la longueur publiée (× 1,0 = 18,1831 cm), seule (ni corps, ni poignet).

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/rendu_main_visible.py -- \
        --dossier <dossier>/brutes --echantillons 128 --largeur 1200 --hauteur 1500
    python fr3d/blender/legendes_main_visible.py <dossier>/brutes <dossier>

- **Poses** : repos = `B5.transformations(None)` ; oppositions **lues** dans les artefacts publiés
  (`mesures_arche_m1.json` : index, la pince ; `mesures_arche_m0.json` : annulaire, auriculaire), jamais recalculées.
  Le résidu est relu (`cm._residu`) sur la pose lue : écart à l'artefact ≤ 5·10⁻⁵ cm (`brutes/rendu_main_visible.json`).
- **Échelle** : une seule pour toutes les images (barre de 2 cm sur chacune) ; même caméra pour les trois oppositions
  d'une même direction — l'os `main` ne bouge pas, un doigt qui n'atteint pas se voit comme un écart.
- **Couleurs** : pouce orange, doigt visé bleu, doigts gris, paume gris clair. **Trait rouge** : du centre du bout du
  pouce au point où il devrait être (devant le bout du doigt visé, à r_doigt + r_pouce + 0,05 cm) ; sa longueur est le
  résidu. Dans la vue de paume on en voit la projection ; la vue `_cote` (pouce vers nous) montre la profondeur.

| image | contenu |
|---|---|
| `poing_repos_paume.png` | main au repos, vue de la paume |
| `poing_repos_dos.png`, `poing_repos_cote.png` | main au repos, dos et côté radial, même échelle |
| `poing_repos_trois_vues.png` | les trois côte à côte |
| `opposition_index.png` (+ `_cote`) | la pince : ça touche, face à face 84,64° (× 1,0) |
| `opposition_auriculaire.png` (+ `_cote`) | il manque 3,15 cm |
| `opposition_annulaire.png` (+ `_cote`) | il manque 2,29 cm |
| `paire_index_auriculaire.png`, `oppositions_trois.png` | côte à côte, même échelle |

Les 86,83 / 84,64 / 82,56° de la pince sont les trois longueurs de main (× 0,9 / 1,0 / 1,1) ; l'image est à × 1,0.
