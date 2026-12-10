"""FR3DV2-30 : sections des charnières (docs/FR3DV2-30-sections-charnieres.md). Python pur : la charnière lue sur les
pièces montées, la géométrie plane, l'excès ; et l'artefact, s'il existe, relu contre sa propre règle."""
import json
import math
import unittest
from pathlib import Path

import numpy as np

from fr3d.articulations import b5_main as B5
from fr3d.checks import sections_charnieres as SC

RACINE = Path(__file__).resolve().parents[1]
CHEMIN = RACINE / "fr3d/articulations/sections_charnieres.json"
ART = json.loads(CHEMIN.read_text(encoding="utf-8")) if CHEMIN.is_file() else None


class TestGeometriePlane(unittest.TestCase):
    def test_carre(self):
        """Carré de côté 2 centré : premier et dernier impact, coin à √2."""
        sq = np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]], float)
        S = np.stack([sq, np.roll(sq, -1, axis=0)], axis=1)
        th = np.radians([0.0, 45.0, 90.0])
        r = SC.rayons_plan(S, np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), th, 5.0, premier=True)
        np.testing.assert_allclose(r, [1.0, math.sqrt(2), 1.0], atol=1e-12)
        c = SC.centroide_polygone(S, np.array([0.1, 0.2, 0.0]), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]))
        np.testing.assert_allclose(c, [0, 0, 0], atol=1e-12)

    def test_section_d_un_triangle(self):
        T = np.array([[[0, 0, -1], [1, 0, 1], [-1, 0, 1]]], float)
        S = SC.segments_section(T, np.zeros(3), np.array([0, 0, 1.0]))
        self.assertEqual(S.shape, (1, 2, 3))
        np.testing.assert_allclose(sorted(S[0][:, 0]), [-0.5, 0.5], atol=1e-12)


class TestCharniere(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.chs = {c["nom"]: c for c in SC.toutes("L")}

    def test_quatorze_charnieres(self):
        self.assertEqual(len(self.chs), 14)

    def test_tranche_lue_sur_les_pieces(self):
        """§ 1.3 : du bord du pont (−(0,63 + 0,28)) au bord des joues (+0,63), à la flèche des polygones près."""
        ch = B5.PARAMS.charniere
        for c in self.chs.values():
            self.assertAlmostEqual(c["xi_min"], -(ch.distance_pont + ch.rayon_pont), delta=0.005)
            self.assertAlmostEqual(c["xi_max"], ch.distance_pont, delta=0.005)
        self.assertEqual(SC.controle_tranches(list(self.chs.values())), [])

    def test_rayon_de_section_au_plan_de_l_axe(self):
        """§ 1.2 : au plan de l'axe, latéral = bout de l'axe (j1 + dépassement = 0,60) ; dans le plan de flexion, le
        tenon (0,30) ; en diagonale, les joues (≈ 0,78 à 45°)."""
        c = self.chs["index_ipp"]
        h = SC.rayons_charniere(c, np.array([0.0]))[0]
        self.assertAlmostEqual(h[0], 0.60, places=6)
        self.assertAlmostEqual(h[18], 0.30, delta=0.002)
        self.assertGreater(h[9], 0.75)

    def test_cote_droit_miroir(self):
        d = {c["nom"]: c for c in SC.toutes("R")}
        xi = np.array([-0.5, 0.0, 0.3])
        for n in ("index_ipp", "pouce_ip"):
            np.testing.assert_allclose(np.nan_to_num(SC.rayons_charniere(d[n], xi), nan=-1),
                                       np.nan_to_num(SC.rayons_charniere(self.chs[n], xi), nan=-1), atol=1e-9)

    def test_sigma_J(self):
        """§ 1.4 : σ_J = la somme des phalanges distales (pièces montées = longueurs de B5)."""
        L = B5.PARAMS.longueurs("index")
        self.assertAlmostEqual(self.chs["index_ipp"]["sigma_J"], L[2] + L[3], places=6)
        L = B5.PARAMS.longueurs("pouce")
        self.assertAlmostEqual(self.chs["pouce_mcp"]["sigma_J"], L[1] + L[2], places=6)


class TestExces(unittest.TestCase):
    def test_exces_egale_rayon_plus_marge_moins_peau(self):
        h = np.array([[0.5, np.nan, 0.7]])
        s = np.array([[0.6, 0.1, 0.65]])
        x = SC.exces(h, s, 0.21)
        self.assertAlmostEqual(x["exces_cm"], 0.7 + 0.21 - 0.65)
        self.assertAlmostEqual(x["exces_cm"], x["rayon_cm"] + x["marge_cm"] - x["peau_cm"])
        self.assertFalse(x["tient"])

    def test_peau_manquante_refusee(self):
        """§ 1.6 : une charnière sans peau ne s'estime pas."""
        with self.assertRaises(ValueError):
            SC.exces(np.array([[0.5]]), np.array([[np.nan]]), 0.21)


@unittest.skipIf(ART is None, "artefact absent")
class TestArtefact(unittest.TestCase):
    def test_rien_n_est_modifie(self):
        self.assertEqual(ART["regle"]["marge_retenue_cm"], SC.MARGE_RETENUE_CM)
        self.assertEqual(B5.PARAMS.charniere, B5.Charniere())      # aucun rayon touché

    def test_chaque_ligne_coherente(self):
        for cote in ("G", "D"):
            for nom, e in ART[cote]["charnieres"].items():
                if e["statut"] != "mesuree":
                    self.assertNotIn("par_marge", e, nom)
                    continue
                for m, x in e["par_marge"].items():
                    self.assertTrue(x["controle_rayon_plus_marge_moins_peau"], (cote, nom, m))
                    self.assertGreater(x["rayon_cm"], 0.0)
                    self.assertGreater(x["peau_cm"], 0.0)


if __name__ == "__main__":
    unittest.main()
