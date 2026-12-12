"""FR3DV2-27 § 29 — la pose 1 (pouce couché : pulpe au niveau des têtes du majeur et de l'annulaire, P1 parallèle au
plan palmaire, § 26.1), test rouge d'abord.

Rouge sur 8813e86 (butées CMC 26,5 / 26,5 / 43 / 17) : 2,620 cm, P1 à +19,47° (§ 28.5, § 29.5), butées de flexion et
d'adduction de la CMC, de la MCP et de l'IP atteintes.

ÉCHEC ATTENDU (§ 29.5) : la flexion et l'adduction de la CMC seules plafonnent à 0,486 cm (F ≥ 60°, A ≥ 45°, IP à sa
butée 80,5°, pulpe trop distale de 0,17-0,41 cm) avec le volume P1 du pouce dans la charnière MCP de l'index
(0,271 cm) ; et à ces butées le recouvrement pouce / auriculaire tombe de 1,331 à 0,09 cm (acquis perdu) : rien n'est
appliqué, B5 inchangée. Le test redevient strict quand la pose 1 sera construite.
"""
import unittest

from fr3d.checks import mesure_kapandji10_suite as S
from tests.test_main import echec_attendu

# Seuils de la pose 1 (§ 29.5). Distance : 0,3 cm (consigne Pepper, § 29). P1 « proche du parallèle au plan palmaire » :
# ±5° — CHOIX DE CETTE SESSION (aucune source ne chiffre « proche » ; la cible de Tony est 0°, § 26.1), à trancher.
DISTANCE_POSE1_CM = 0.3
P1_PARALLELE_DEG = 5.0


class TestPose1PouceCouche(unittest.TestCase):

    @echec_attendu("§ 29.5 : pose 1 à 2,620 cm / P1 +19,47° dans les butées ; flexion + adduction de la CMC seules "
                   "plafonnent à 0,486 cm (IP en butée, pulpe trop distale), volume P1 / charnière MCP de l'index "
                   "0,271 cm, et le recouvrement pouce / auriculaire tombe de 1,331 à 0,09 cm : rien appliqué")
    def test_pose1_pulpe_aux_tetes_p1_parallele(self):
        """Échec attendu (§ 29.5) : 2,620 cm / +19,47° dans les butées ; CMC seule plafonne à 0,486 cm et fait tomber
        le recouvrement pouce / auriculaire (1,331 -> 0,09 cm)."""
        m = S.Main(cible="majeur_annulaire")
        r = m.meilleure()
        d, p1 = r[4], r[5]
        self.assertTrue(d < DISTANCE_POSE1_CM and abs(p1) <= P1_PARALLELE_DEG,
                        f"pose 1 : pulpe à {d:.3f} cm de la cible, P1 à {p1:+.2f}° du plan palmaire ; pose "
                        f"{dict(zip(S.CLES, (round(x, 2) for x in r[:4])))}, domaine {m.dom}")

    def test_pose1_etat_mesure(self):
        """L'état de la pose 1 dans les butées de B5 est celui publié (§ 28.5, § 29.5 : 2,62 cm, P1 +19,47°) ;
        FR3DV2-27 § 30 (base abaissée 2,6 -> 2,0, pouce aux longueurs de Cao 2021) : 2,714 cm, P1 +19,47° ; § 31.1
        (neutre remesuré 31,7 / 22,3, orientation 21,0) : 2,543 cm, P1 +18,63° ; § 32.1 (partage F / E 35 / 18) :
        2,240 cm, P1 +15,28° (CMC 35 / −17, MCP 42,77, IP 80,5)."""
        m = S.Main(cible="majeur_annulaire")
        r = m.meilleure()
        self.assertAlmostEqual(r[4], 2.240, delta=0.0006)
        self.assertAlmostEqual(r[5], 15.28, delta=0.006)


if __name__ == "__main__":
    unittest.main()
