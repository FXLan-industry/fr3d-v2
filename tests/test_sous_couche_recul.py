"""FR3DV2-24 passe 3 : coût du recul d'une pièce (fr3d.checks.sous_couche_recul, numpy seul)."""
import unittest

import numpy as np

from fr3d.checks import sous_couche_attribution as sa
from fr3d.checks import sous_couche_recul as rc


def cube(r=1.0):
    co = np.array([[x, y, z] for x in (-r, r) for y in (-r, r) for z in (-r, r)], float)
    q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return co, np.array([t for a, b, c, d in q for t in ((a, b, c), (a, c, d))])


class TestAireAuDela(unittest.TestCase):
    def test_cube_coupe_par_un_plan_axial(self):
        co, tri = cube()   # arête 2, aire 24
        for c in (-0.5, 0.0, 0.3, 0.9):
            perdu, tot = rc.aire_au_dela(co, tri, np.array([1.0, 0, 0]), c)
            # au-delà de x = c : la face x = 1 (4) et quatre bandes de largeur 1 − c et de hauteur 2
            self.assertAlmostEqual(tot, 24.0, places=12)
            self.assertAlmostEqual(perdu, 4.0 + 4 * 2 * (1 - c), places=12)

    def test_plan_oblique_coin(self):
        co, tri = cube()
        u = np.array([1.0, 1.0, 1.0]) / np.sqrt(3)
        c = 2.5 / np.sqrt(3)   # x + y + z > 2,5 : coupe le coin (1,1,1) à 0,5 le long de chaque arête
        perdu, _ = rc.aire_au_dela(co, tri, u, c)
        # trois triangles rectangles de côtés 0,5 : 3 × 0,125
        self.assertAlmostEqual(perdu, 0.375, places=12)
        # x + y + z > 1,5 : 1,5 le long de chaque arête, 3 × 1,125
        self.assertAlmostEqual(rc.aire_au_dela(co, tri, u, 1.5 / np.sqrt(3))[0], 3.375, places=12)

    def test_rien_ou_tout(self):
        co, tri = cube()
        self.assertEqual(rc.aire_au_dela(co, tri, np.array([0, 0, 1.0]), 5.0)[0], 0.0)
        self.assertAlmostEqual(rc.aire_au_dela(co, tri, np.array([0, 0, 1.0]), -5.0)[0], 24.0, places=12)


class TestCoupePlane(unittest.TestCase):
    def test_garantie_e_min(self):
        """Après la coupe, chaque point de X est à e_min au moins de la pièce (vérifié sur la pièce coupée)."""
        co, tri = cube()
        X = np.array([[0.9, 0.0, 0.0], [0.6, 0.2, -0.3]])   # dans la pièce
        e = 0.21
        r = rc.coupe_plane(co, tri, X, np.array([1.0, 0, 0]), e)
        self.assertAlmostEqual(r["c"], 0.6 - e)
        self.assertAlmostEqual(r["profondeur_cm"], 1.0 - (0.6 - e))
        self.assertEqual(r["sommets_qui_bougent"], 4)
        # pièce coupée = boîte x ≤ c : la distance de X à cette boîte vaut x − c ≥ e
        self.assertTrue(np.all(X[:, 0] - r["c"] >= e - 1e-12))

    def test_meilleure_direction(self):
        co, tri = cube()
        X = np.array([[0.0, 0.0, 0.95]])
        r = rc.meilleure_coupe(co, tri, X, 0.1, n_dir=2000)
        # la moins coûteuse coupe le dessus : normale proche de +z
        self.assertGreater(r["u"][2], 0.95)


class TestEchantillonsEtBorne(unittest.TestCase):
    def test_aire_conservee(self):
        co, tri = cube()
        S, As, tid, tot = rc.echantillons(co, tri, 0.3)
        self.assertAlmostEqual(As.sum(), 24.0, places=10)
        self.assertAlmostEqual(tot, 24.0, places=10)
        self.assertEqual(set(tid.tolist()), set(range(len(tri))))

    def test_borne_sur_un_plan_au_dessus(self):
        """Une nappe plane à z = 1 + 0,1 au-dessus du cube : seule la face du dessus est à moins de e_min = 0,21."""
        co, tri = cube()
        nappe = np.array([[-3, -3, 1.1], [3, -3, 1.1], [3, 3, 1.1], [-3, 3, 1.1]], float)
        F = np.array([[0, 1, 2], [0, 2, 3]])
        b = rc.BorneInferieure(co, tri, 0.21, pas=0.1)
        b.ajouter(nappe, F)
        r = b.resultat()
        # la face du dessus (4) et les bandes latérales de hauteur 0,11 (z > 0,89) : 4 + 4 × 2 × 0,11 = 4,88
        self.assertAlmostEqual(r["perdue_cm2"], 4.88, delta=0.15)

    def test_fenetre_ne_change_rien_quand_elle_contient_la_nappe(self):
        co, tri = cube()
        nappe = np.array([[-3, -3, 1.1], [3, -3, 1.1], [3, 3, 1.1], [-3, 3, 1.1]], float)
        F = np.array([[0, 1, 2], [0, 2, 3]])
        b1 = rc.BorneInferieure(co, tri, 0.21, pas=0.1)
        b2 = rc.BorneInferieure(co, tri, 0.21, pas=0.1, fenetre=(np.array([-5, -5, 0.5]), np.array([5, 5, 5])))
        b1.ajouter(nappe, F)
        b2.ajouter(nappe, F)
        self.assertAlmostEqual(b1.resultat()["perdue_cm2"], b2.resultat()["perdue_cm2"], places=6)
        self.assertAlmostEqual(b2.resultat()["aire_cm2"], 24.0, places=10)

    def test_coherence_distance(self):
        """Un échantillon déclaré perdu est bien à moins de e_min de la nappe (distance exacte)."""
        co, tri = cube()
        nappe = np.array([[0.5, -3, 1.05], [0.5, 3, 1.05], [3, 0, 1.05]], float)
        b = rc.BorneInferieure(co, tri, 0.21, pas=0.2)
        b.ajouter(nappe, np.array([[0, 1, 2]]))
        d = sa.distance_maillage(b.S[b.perdu], nappe, np.array([[0, 1, 2]]))
        self.assertTrue(np.all(d < 0.21))
        self.assertGreater(b.perdu.sum(), 0)


class TestArtefactP3(unittest.TestCase):
    """sous_couche_coude_p3.json (§ 9.5) : les chiffres qui portent les conclusions, relus."""

    @classmethod
    def setUpClass(cls):
        import json
        from pathlib import Path
        f = Path(__file__).resolve().parents[1] / "fr3d/articulations/sous_couche_coude_p3.json"
        if not f.is_file():
            raise unittest.SkipTest("sous_couche_coude_p3.json absent")
        cls.art = json.loads(f.read_text(encoding="utf-8"))

    def test_garde_b5(self):
        from fr3d.checks import empreinte_b5 as eb
        self.assertIn("fr3d/articulations/sous_couche_coude_p3.json", eb.PASSES_SOUS_COUCHE)
        _, err = eb.controle_empreinte(self.art, "fr3d/articulations/sous_couche_coude_p3.json")
        self.assertEqual(err, [])

    def test_44_21_10_a_la_pose_du_pire_cas(self):
        p = self.art["pieces"]
        lus = {n: p[n]["a_la_pose_du_pire_cas_du_manchon"]["sommets_sous_e_min"]
               for n in ("FR2_sq_coude_fut_avant_bras.L", "FR2_sq_coude_joue_mediale.L", "D13_upper_arm.L")}
        self.assertEqual(lus, {"FR2_sq_coude_fut_avant_bras.L": 44, "FR2_sq_coude_joue_mediale.L": 21,
                               "D13_upper_arm.L": 10})

    def test_borne_sous_la_coupe(self):
        """La borne inférieure ne dépasse jamais la coupe plane (la coupe est UN rétrécissement)."""
        for n, r in self.art["pieces"].items():
            c = r.get("cout_du_recul")
            if not c:
                continue
            b = c["borne_inferieure"]["surface_perdue_cm2"]
            for k in ("coupe_plane_le_long_du_pli_anterieur", "coupe_plane_la_moins_couteuse"):
                self.assertLessEqual(b, c[k]["surface_perdue_cm2"] + 0.05 * r["aire_de_la_piece_cm2"] / 100 + 1e-6,
                                     (n, k))

    def test_porte_et_rien_d_applique(self):
        d = self.art["decision"]
        self.assertFalse(d["recul_applique"])
        franchie = d["portes"]["surface_25_pct"]["pieces_qui_la_franchissent"]
        for n in franchie:
            self.assertGreater(self.art["pieces"][n]["cout_du_recul"]["borne_inferieure"]["surface_perdue_pct"], 25.0)
        if franchie or d["portes"]["ecrasement_60_pct_ou_os_traverse"]["franchie"]:
            self.assertIsNotNone(d["arret"])

    def test_tronc_aux_seules_poses_de_table(self):
        for n, t in self.art["decision"]["tronc"].items():
            self.assertEqual(t["contact_aux_poses_de_grille_k2_k3"],
                             self.art["pieces"][n].get("contact_aux_poses_de_grille_k2_k3", 0))
            if t["contact_aux_poses_de_grille_k2_k3"] == 0:
                self.assertFalse(t["applique"])


if __name__ == "__main__":
    unittest.main()
