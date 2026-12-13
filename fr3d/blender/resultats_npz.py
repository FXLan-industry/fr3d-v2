"""Lecture des résumés de tâches (.json + .npz) sans garder les fichiers ouverts.

Sans `bpy` : ce module est importable et testable hors Blender.

**Le défaut qu'il corrige** — mesuré le 2026-12-13, assemblage du niveau 5 de FR3DV2-32 :

    OSError: [Errno 24] Too many open files:
      '...\\resultats\\cuisse_L__main_L__k5__t722.json'

`np.load` rend un `NpzFile` qui garde le zip ouvert jusqu'à sa fermeture, et l'assemblage en ouvrait un par
tâche : 10 045 résumés pour 8 069 tâches, alors que Windows refuse au 2 048ᵉ descripteur d'un même processus.
Le né du lot précédent (niveau 4, ~1 000 tâches) passait sous la limite ; le niveau 5 la dépasse.

Ici on lit la liste des tableaux une fois, puis on ouvre, on lit, on referme à chaque accès. Même interface que
`NpzFile` : `.files` et `__getitem__`.
"""
from __future__ import annotations

import numpy as np


class NpzParesseux:
    """Un .npz relu à la demande, un descripteur à la fois."""

    def __init__(self, chemin):
        self.chemin = chemin
        with np.load(chemin) as z:
            self.files = list(z.files)

    def __getitem__(self, nom):
        with np.load(self.chemin) as z:
            return z[nom]
