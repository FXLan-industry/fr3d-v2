"""FR3DV2-27 § 14 : lecture des axes de la CMC du pouce et de la rotation conjointe (fr3d.checks.axes_cmc_pouce)."""
import json
import unittest
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import axes_cmc_pouce as AX

RACINE = Path(__file__).resolve().parents[1]


class TestAxesDuCode(unittest.TestCase):
    def test_fe_est_la_normale_a_la_paume(self):
        """§ 14.1 : l'axe FE du code est −w (posé, sans source) — le constat central, épinglé."""
        a = AX.axes()
        self.assertTrue(a["entre_axes"]["fe_egal_moins_w"])
        self.assertEqual(a["fe"]["angle_avec_2e_metacarpien_deg"], 90.0)

    def test_aa_a_10_degres_du_plan_de_la_paume(self):
        a = AX.axes()
        self.assertAlmostEqual(a["aa"]["inclinaison_hors_plan_paume_deg"], 10.0, places=2)
        self.assertAlmostEqual(a["aa"]["angle_avec_2e_metacarpien_deg"], 53.07, places=2)
        self.assertAlmostEqual(a["entre_axes"]["angle_fe_aa_deg"], 100.0, places=6)


class TestRotationConjointe(unittest.TestCase):
    def test_nulle_pour_les_axes_de_la_paume(self):
        """La lecture de Cardan rend 0 pour les axes orthogonaux du § 10.8 : c'est sa référence."""
        po = AX.repere_orthogonal()
        for f, a in ((16.0, 22.0), (-20.0, -10.0)):
            self.assertAlmostEqual(AX.rotation_conjointe(f, a, po)["cardan_deg"], 0.0, places=3)

    def test_loi_relue_comme_rotation_axiale(self):
        """Axes orthogonaux + loi : la relecture redonne ψ (la quantité que la loi remplace)."""
        po = AX.repere_orthogonal()
        R = B5.rigide_cmc(16.0, 22.0, po, pronation=True)
        self.assertAlmostEqual(AX.rotation_conjointe(16.0, 22.0, po, R=R)["cardan_deg"],
                               B5.pronation_cmc(16.0, 22.0, po), places=3)

    def test_axes_du_code_moins_un_degre(self):
        """§ 14.3 : les axes du code ne produisent que −1,02° à α = 22°, quel que soit φ."""
        for f in (-3.0, 16.0, 21.5):
            self.assertAlmostEqual(AX.rotation_conjointe(f, 22.0)["cardan_deg"], -1.017, places=2)


class TestArtefacts(unittest.TestCase):
    def test_lecture_de_controle_pince_sans_loi(self):
        """§ 14.5 : axes du code, loi coupée — la pince est exacte et en face aux trois longueurs (artefact commité)."""
        d = json.loads((RACINE / "fr3d/articulations/mesures_axes_du_code_loi_coupee.json").read_text(encoding="utf-8"))
        for k in ("x0.9", "x1.0", "x1.1"):
            s = d["resultats"]["axes_publies_seuls"]["index"][k]
            self.assertTrue(s["ok"], k)
            self.assertLessEqual(abs(s["rotation_axiale"]["totale_deg"]), 8.5)
        self.assertEqual(d["variante_axes"], "code")

    def test_cas_1_et_3_axes_de_crisco(self):
        """§ 15.4 (remplace le § 14.4 « pas de source ») : les axes publiés sont ceux de Crisco 2015, posés sous les
        hypothèses H1-H4 ; les trois cas sont calculés, la pince aussi avec la loi de B5 (cas 2)."""
        d = json.loads((RACINE / "fr3d/articulations/mesures_axes_publies.json").read_text(encoding="utf-8"))
        self.assertEqual(d["axes_publies_uvw"], "crisco")
        self.assertEqual(set(d["resultats"]), {"axes_publies_seuls", "arche_seule", "les_deux"})
        for k in ("x0.9", "x1.0", "x1.1"):
            self.assertTrue(d["resultats"]["axes_publies_seuls"]["index"][k]["ok"], k)


if __name__ == "__main__":
    unittest.main()
