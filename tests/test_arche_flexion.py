"""FR3DV2-27 § 18.2 : l'arche transverse par flexion des CMC 4 et 5 (`fr3d.checks.arche_flexion`) et sa mesure
(`mesures_arche_flexion.json`)."""
import json
import unittest
from pathlib import Path

from fr3d.checks import arche_flexion as A
from fr3d.checks import main as cm

RACINE = Path(__file__).resolve().parents[1]
ARTEFACT = RACINE / "fr3d/articulations/mesures_arche_flexion.json"


class TestArcheFlexion(unittest.TestCase):

    def test_signes(self):
        """La flexion amène la tête du 5ᵉ métacarpien vers la paume (+w) ; la rotation conjointe amène sa face palmaire
        vers le pouce (−v)."""
        s = A.controle_signes()
        self.assertGreater(s["flexion_10_tete"]["w"], 0.5)
        self.assertAlmostEqual(s["flexion_10_tete"]["v"], 0.0, places=6)
        self.assertLess(s["rotation_10_point_palmaire"]["v"], 0.0)

    def test_amplitudes_source_et_hypothese(self):
        """Engagée = Buffi 2013 Table 1 − la marge de 5° (décision 2) ; l'hypothèse de la consigne n'est jamais
        engagée, elle n'est que mesurée à ses bornes."""
        self.assertIn("doi:10.1016/j.jbiomech.2013.05.019", A.SOURCE)
        self.assertEqual(A.BUTEES_SOURCE_DEG, {"annulaire": {"flexion": 7.65, "rotation": 0.0},
                                               "auriculaire": {"flexion": 14.67, "rotation": 27.30}})
        e = A.engagee()
        self.assertAlmostEqual(e["annulaire"]["flexion"], 2.65, places=9)
        self.assertAlmostEqual(e["auriculaire"]["flexion"], 9.67, places=9)
        self.assertAlmostEqual(e["auriculaire"]["rotation"], 22.30, places=9)
        self.assertEqual(e["annulaire"]["rotation"], 0.0)
        c = A.configurations()
        self.assertEqual(set(c), {"engagee", "source_sans_marge", "hypothese_basse", "hypothese_haute"})
        for d, (lo, hi) in A.HYPOTHESE_FLEXION_DEG.items():
            self.assertGreater(lo, A.BUTEES_SOURCE_DEG[d]["flexion"])   # au-delà de la source : hypothèse
            self.assertEqual((c["hypothese_basse"][d]["flexion"], c["hypothese_haute"][d]["flexion"]), (lo, hi))

    def test_artefact_au_code(self):
        m = json.loads(ARTEFACT.read_text(encoding="utf-8"))
        self.assertEqual(m["arche"]["configurations"], json.loads(json.dumps(A.configurations())))
        self.assertEqual(m["parametres"]["marge_cmc_deg"], cm.MARGE_BUTEES_CMC_DEG)
        for c in A.configurations():
            for d in ("index", "annulaire", "auriculaire"):
                self.assertEqual(set(m["oppositions"][c][d]), {"x0.9", "x1.0", "x1.1"})


if __name__ == "__main__":
    unittest.main()
