"""FR3DV2-27 § 27 (construction, décisions de Pepper) — tests rouges d'abord.

1. § 27.1 — la pose 2 (pulpe du pouce contre la pulpe de l'annulaire, MCP de l'annulaire 90°, IPP / IPD tendues) atteint
   le contact (≤ 0,05 cm) avec le pouce DANS SES BUTÉES. Rouge sur fdaf1cd (abduction CMC 25° : 1,390 cm).
"""
import unittest

from fr3d.checks import pose2_pouce_annulaire as P2


class TestPose2PouceAnnulaire(unittest.TestCase):

    def test_pose2_contact_dans_les_butees(self):
        r = P2.mesurer()
        self.assertLessEqual(r["distance_cm"], P2.CONTACT_CM,
                             f"pose 2 : pulpe du pouce à {r['distance_cm']} cm de la pulpe de l'annulaire ; pose "
                             f"{r['angles_deg']}, butées atteintes {r['butees_atteintes']}, butées CMC "
                             f"{r['butees_cmc_deg']}")


if __name__ == "__main__":
    unittest.main()
