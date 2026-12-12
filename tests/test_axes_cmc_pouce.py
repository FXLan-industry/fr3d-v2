"""FR3DV2-27 § 14 : lecture des axes de la CMC du pouce et de la rotation conjointe (fr3d.checks.axes_cmc_pouce)."""
import json
import unittest
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import axes_cmc_pouce as AX

RACINE = Path(__file__).resolve().parents[1]
# FR3DV2-27 § 31.1 : les lectures HISTORIQUES du § 14 (axes de Hollister) sont rejouées avec le neutre de leur époque
# (37,6 / 23,8, orientation 19,1) — le neutre de B5 a été remesuré (31,7 / 22,3, 21,0).
from dataclasses import replace  # noqa: E402
P_S14 = replace(B5.PARAMS, pouce_neutre_radial_deg=37.6, pouce_neutre_palmaire_deg=23.8,
                pouce_orientation_axiale_deg=19.1)


class TestAxesDuCode(unittest.TestCase):
    """HISTORIQUE depuis FR3DV2-27 § 16.3 : les axes de Hollister (`B5.axes_cmc_hollister`), axes de B5 jusqu'au § 15."""

    def test_fe_est_la_normale_a_la_paume(self):
        """§ 14.1 : l'axe FE du code est −w (posé, sans source) — le constat central, épinglé."""
        a = AX.axes(axes_fn=B5.axes_cmc_hollister)
        self.assertTrue(a["entre_axes"]["fe_egal_moins_w"])
        self.assertEqual(a["fe"]["angle_avec_2e_metacarpien_deg"], 90.0)

    def test_aa_a_10_degres_du_plan_de_la_paume(self):
        a = AX.axes(P_S14, axes_fn=B5.axes_cmc_hollister)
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
        """Axes orthogonaux + une rotation propre de 7° autour du métacarpien : la relecture redonne 7° (la quantité
        que lisait la loi, retirée au § 16.3)."""
        po = AX.repere_orthogonal()
        R = B5.rigide_cmc(16.0, 22.0, po, B5.axes_cmc_hollister(po)).apres(
            B5.rot(B5.local(po.cmc), B5.t_neutre(po), 7.0))
        self.assertAlmostEqual(AX.rotation_conjointe(16.0, 22.0, po, R=R)["cardan_deg"], 7.0, places=3)

    def test_axes_du_code_moins_un_degre(self):
        """§ 14.3 : les axes du code ne produisent que −1,02° à α = 22°, quel que soit φ."""
        for f in (-3.0, 16.0, 21.5):
            self.assertAlmostEqual(AX.rotation_conjointe(f, 22.0, P_S14)["cardan_deg"], -1.017, places=2)


class TestArtefacts(unittest.TestCase):
    def test_lecture_de_controle_pince_sans_loi(self):
        """§ 14.5 : axes du code, loi coupée — la pince est exacte et en face aux trois longueurs (artefact commité)."""
        d = json.loads((RACINE / "fr3d/articulations/mesures_axes_du_code_loi_coupee.json").read_text(encoding="utf-8"))
        for k in ("x0.9", "x1.0", "x1.1"):
            s = d["resultats"]["axes_publies_seuls"]["index"][k]
            self.assertTrue(s["ok"], k)
            self.assertLessEqual(abs(s["rotation_axiale"]["totale_deg"]), 8.5)
        self.assertEqual(d["variante_axes"], "code")

    def test_b5_et_vrillage_du_trapeze(self):
        """§ 16.4 : B5 (axes de Crisco installés) aux trois torsions du trapèze (H2 : −30, 0, +30°) ; à 0, la pince est
        exacte et en face aux trois longueurs ; à −30°, elle est perdue (H2 vacille : constat, épinglé)."""
        d = json.loads((RACINE / "fr3d/articulations/mesures_axes_publies.json").read_text(encoding="utf-8"))
        self.assertEqual(set(d["resultats"]), {"-30", "+0", "+30"})
        for k in ("x0.9", "x1.0", "x1.1"):
            self.assertTrue(d["resultats"]["+0"]["sans_arche"]["index"][k]["ok"], k)
            self.assertTrue(d["resultats"]["+30"]["sans_arche"]["index"][k]["ok"], k)
            self.assertFalse(d["resultats"]["-30"]["sans_arche"]["index"][k]["exacte"], k)


if __name__ == "__main__":
    unittest.main()
