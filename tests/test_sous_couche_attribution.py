"""FR3DV2-24 passe 2 : distance exacte et parité de fr3d.checks.sous_couche_attribution (numpy seul)."""
import unittest

import numpy as np

from fr3d.checks import sous_couche_attribution as sa


def cube(c=(0.0, 0.0, 0.0), r=1.0):
    co = np.array([[x, y, z] for x in (-r, r) for y in (-r, r) for z in (-r, r)]) + np.array(c)
    q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    tri = np.array([t for a, b, c_, d in q for t in ((a, b, c_), (a, c_, d))])
    return co, tri


class TestDistance(unittest.TestCase):
    def test_cube_face_arete_sommet(self):
        co, tri = cube()
        P = np.array([[0.0, 0.0, 3.0], [2.0, 2.0, 0.0], [2.0, 2.0, 2.0], [0.5, 0.0, 0.0]])
        d = sa.distance_maillage(P, co, tri)
        np.testing.assert_allclose(d, [2.0, np.sqrt(2), np.sqrt(3), 0.5], atol=1e-12)

    def test_signe(self):
        co, tri = cube()
        P = np.array([[0.2, 0.3, -0.1], [1.5, 0.0, 0.0], [0.0, 0.99, 0.0]])
        np.testing.assert_allclose(sa.distance_signee(P, co, tri), [-0.7, 0.5, -0.01], atol=1e-12)

    def test_aleatoire_contre_echantillonnage(self):
        co, tri = cube()
        rng = np.random.default_rng(3)
        P = rng.uniform(-2, 2, (40, 3))
        d = sa.distance_maillage(P, co, tri)
        ext = np.max(np.abs(P), 1) > 1
        # dehors : distance à la boîte ; dedans : 1 − max |x|
        attendu = np.where(ext, np.linalg.norm(np.maximum(np.abs(P) - 1, 0), axis=1), 1 - np.max(np.abs(P), 1))
        np.testing.assert_allclose(d, attendu, atol=1e-12)
        np.testing.assert_array_equal(sa.dedans(P, co, tri), ~ext)

    def test_pieces_qui_se_recouvrent(self):
        """L'union sous-estime la profondeur ; la pièce par pièce la donne exacte."""
        A = cube((0, 0, 0), 1.0)
        B = cube((0, 0, 0), 0.5)
        P = np.array([[0.0, 0.0, 0.6]])
        pieces = {"A": {"site": "s", "co": A[0], "tri": A[1]}, "B": {"site": "s", "co": B[0], "tri": B[1]}}
        col = sa.par_piece(P, pieces, {"s": np.eye(4)})
        self.assertAlmostEqual(col["A"][0], -0.4)
        self.assertAlmostEqual(col["B"][0], 0.1)   # hors de B, à 0,1 de sa surface : l'union dirait −0,1
        m2 = sa.m2_sans(np.array([-0.1]), np.array([0]), col, {"A"}, 4.0)
        self.assertAlmostEqual(m2[0], 0.1)


class TestArtefactP2(unittest.TestCase):
    """sous_couche_coude_p2.json (§ 9.4) : les chiffres qui portent les conclusions, relus."""

    @classmethod
    def setUpClass(cls):
        import json
        from pathlib import Path
        f = Path(__file__).resolve().parents[1] / "fr3d/articulations/sous_couche_coude_p2.json"
        if not f.is_file():
            raise unittest.SkipTest("sous_couche_coude_p2.json absent")
        cls.art = json.loads(f.read_text(encoding="utf-8"))

    def test_garde_b5(self):
        from fr3d.checks import empreinte_b5 as eb
        self.assertIn("fr3d/articulations/sous_couche_coude_p2.json", eb.PASSES_SOUS_COUCHE)
        _, err = eb.controle_empreinte(self.art, "fr3d/articulations/sous_couche_coude_p2.json")
        self.assertEqual(err, [])

    def test_repasse_identique_et_sans_pid(self):
        self.assertTrue(self.art["repasse"]["sans"]["identique_a_la_phase_0"])
        for passe in ("sans", "avec"):
            for etape, reg in self.art["repasse"][passe]["processus"].items():
                self.assertEqual(reg["pid_encore_vivants_apres"], [], (passe, etape))
                self.assertLessEqual(len(reg["lots"]), 8)

    def test_humerus_31_sommets(self):
        ref = self.art["decision_1_humerus"]["reference"]
        self.assertEqual(ref["sommets_sous_e_min"], 31)
        self.assertEqual(sum(g["sommets"] for g in ref["par_piece"].values()), 31)
        self.assertEqual(ref["par_piece"]["D13_upper_arm.L"]["sommets"], 10)
        self.assertFalse(self.art["decision_1_humerus"]["correction_appliquee"])

    def test_l_humerus_ne_porte_pas_le_pire_cas(self):
        g = self.art["decision_1_humerus"]["attribution_aux_pires_cas"]["grille"]
        self.assertEqual(g["M2_publie"]["min_cm"], g["M2_sans_l_humerus_D13"]["min_cm"])
        self.assertLess(g["M2_sans_l_humerus_D13"]["min_cm"], self.art["regle"]["e_min_cm"])

    def test_m2_avec_egal_sans(self):
        d2 = self.art["decision_2_troisieme_segment"]
        self.assertEqual(d2["resume_par_niveau"]["sans"], d2["resume_par_niveau"]["avec"])
        self.assertFalse(d2["avec"]["pire_cas"]["porte_par_un_sommet_du_troisieme_segment"])

    def test_trois_morceaux(self):
        c = self.art["decision_3_morceaux"]
        self.assertEqual([x["sommets"] for x in c], [1283, 1029, 126])
        self.assertFalse(c[0]["ce_qu_elle_est"]["rigide"])
        self.assertTrue(c[1]["ce_qu_elle_est"]["rigide"] and c[2]["ce_qu_elle_est"]["rigide"])
        for x in c:
            self.assertAlmostEqual(x["M2"]["marge_manquante_cm"],
                                   max(0.0, self.art["regle"]["e_min_cm"] - x["M2"]["min_cm"]), places=4)


if __name__ == "__main__":
    unittest.main()
