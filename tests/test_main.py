"""B5 main (FR3DV2-4, étape 7), commit 3 : la mesure avant la main — le protocole et son rouge sur Dummy 13."""
import json
import unittest
from pathlib import Path

from fr3d.checks import main as cm

RACINE = Path(__file__).resolve().parents[1]
SIL = json.loads((RACINE / "fr3d/exploration/mesures_silhouette.json").read_text(encoding="utf-8"))


class TestProtocole(unittest.TestCase):
    def test_tolerance_de_la_methode(self):
        """± 2 tranches de 0,25 cm rapportées à l'axe du bras (§ 1.2) : 0,54 cm, écrite avant la mesure."""
        self.assertAlmostEqual(cm.tolerance_longueur(SIL["details_silhouette"]["inclinaison_bras_deg"]), 0.5385, places=3)
        ref = cm.reference(SIL)
        self.assertAlmostEqual(ref["longueur_cm"], 17.2333, places=3)
        self.assertAlmostEqual(ref["largeur_max_cm"], 7.683, places=2)     # ANSUR II, femmes : 78,2 / 1628,5 × 160
        self.assertEqual(ref["epaisseur_max_cm"], 3.0)                      # hypothèse (dette)

    def test_rouge_main_dummy13(self):
        """Le rouge prévu : la main de Dummy 13 échoue en longueur et en épaisseur."""
        e = cm.controle_proportions(cm.mesures_dummy13(SIL), cm.reference(SIL))
        self.assertTrue(any(x.startswith("longueur 18.06") for x in e), e)
        self.assertTrue(any(x.startswith("épaisseur de paume 9.81") for x in e), e)


if __name__ == "__main__":
    unittest.main()
