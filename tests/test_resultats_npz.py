"""FR3DV2-32 : la lecture des résumés ne doit pas garder 10 000 fichiers ouverts.

Sans Blender : `fr3d.blender.resultats_npz` n'importe pas `bpy`.

Le rouge, mesuré sur la machine le 2026-13-12 (`final.log` de l'assemblage) :

    OSError: [Errno 24] Too many open files: '...\\resultats\\cuisse_L__main_L__k5__t722.json'

`np.load` garde le zip ouvert ; l'assemblage en ouvrait un par tâche et dépassait les 2 048 descripteurs de
Windows. Le premier test ci-dessous reproduit la limite avec 3 000 résumés — il échoue avec `np.load` nu, il
passe avec `NpzParesseux`.
"""
import json
import unittest
from pathlib import Path

import numpy as np

from fr3d.blender.resultats_npz import NpzParesseux

N_FICHIERS = 10500


def ecrire_resumes(d: Path, n=N_FICHIERS):
    d.mkdir(parents=True, exist_ok=True)
    for i in range(n):
        np.savez(d / f"resume__k0__t{i}.npz", **{"segment|idx": np.arange(4, dtype=np.int32),
                                                "segment|val": np.zeros(4, np.float32)})


class ResumesSansDescripteurs(unittest.TestCase):
    def setUp(self):
        import shutil
        import tempfile
        self.d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)

    def test_dix_mille_cinq_cents_resumes_ne_depassent_pas_la_limite_windows(self):
        ecrire_resumes(self.d)
        chargeurs = [NpzParesseux(p) for p in sorted(self.d.glob("*.npz"))]
        self.assertEqual(len(chargeurs), N_FICHIERS)
        # l'accès est le geste qui ouvrait le descripteur : les 10 500 doivent passer
        for c in chargeurs:
            self.assertIn("segment|idx", c.files)
            self.assertEqual(int(c["segment|idx"][-1]), 3)

    def test_le_fichier_est_referme_apres_chaque_acces(self):
        """Un accès ne doit pas laisser le zip ouvert : on peut supprimer le fichier entre deux lectures."""
        p = self.d / "un.npz"
        np.savez(p, **{"a": np.array([1, 2, 3])})
        c = NpzParesseux(p)
        self.assertEqual(list(c["a"]), [1, 2, 3])
        p.unlink()                                    # possible seulement si aucun descripteur ne le tient
        self.assertEqual(c.files, ["a"])
        with self.assertRaises(FileNotFoundError):
            c["a"]

    def test_interface_identique_a_npzfile(self):
        p = self.d / "deux.npz"
        np.savez(p, **{"x": np.array([7]), "y": np.array([8])})
        c = NpzParesseux(p)
        with np.load(p) as ref:
            self.assertEqual(c.files, list(ref.files))
            for nom in ref.files:
                self.assertEqual(c[nom].tolist(), ref[nom].tolist())


if __name__ == "__main__":
    unittest.main()
