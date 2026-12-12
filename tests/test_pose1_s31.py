"""FR3DV2-27 § 31.5 — la pose 1 (pouce couché contre l'index) : pulpe au pli de la MCP de l'index à moins de 0,3 cm,
P1 à ± 5° du plan palmaire, dans les butées de B5. Test rouge d'abord (chiffre dans le document, § 31.5)."""
import unittest

from fr3d.checks import pose1_index_s31 as P
from tests.test_main import echec_attendu


class TestPose1Index(unittest.TestCase):

    @echec_attendu("FR3DV2-27 § 31.5 : 3,607 cm, P1 +14,86° dans les butées (26,5 / 26,5 / 43 / 17) ; le partage "
                   "flexion / extension seul plafonne à 3,437 cm dès la flexion 45° (pulpe 3,0 cm au-dessus du plan "
                   "palmaire, 1,6 cm trop proximale, adduction à sa butée −17°) : l'adduction manque et l'arc de 60° "
                   "n'est pas touché. § 32.1 (partage 35 / 18 appliqué) : 3,503 cm, P1 +16,72° (CMC 35 / −17, "
                   "adduction toujours en butée)")
    def test_pose1_pulpe_au_pli_mcp_index_p1_parallele(self):
        r = P.mesurer()
        self.assertTrue(r["distance_cm"] < P.DISTANCE_POSE1_CM and abs(r["angle_p1_deg"]) <= P.P1_PARALLELE_DEG,
                        f"pose 1 : pulpe à {r['distance_cm']} cm du pli de la MCP de l'index, P1 à "
                        f"{r['angle_p1_deg']:+.2f}° ; pose {r['angles_deg']}, butées CMC flexion "
                        f"{r['butee_flexion']} / extension {r['butee_extension']}")


if __name__ == "__main__":
    unittest.main()
