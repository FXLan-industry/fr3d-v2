"""FR3DV2-27 § 15 : axes de Crisco 2015 convertis dans la main (fr3d.checks.axes_crisco) et couplage publié de la CMC
du pouce (B5.pronation_cmc).

Sens du couplage, sources (doc § 15.3) :
- flexion -> rotation INTERNE : Crisco 2015 JHSA (PMC4306611), Discussion, « as the first metacarpal moved from
  extension to flexion it also rotated internally » ; Envelope 2015 (PMC4574857), Results, flexion et abduction
  « coupled with internal rotation » ;
- abduction -> rotation INTERNE, adduction -> EXTERNE : Envelope 2015, Results, « The ele of the flexion (90 deg) and
  abduction (180 deg) screw axes were both positive, indicating that the screw axes were directed proximally and
  coupled with internal rotation » / « The ele of both extension (−90 deg) and adduction (0 deg) was negative » ;
  Crisco 2015 JHSA, Discussion, « the first metacarpal rotated externally with adduction ».
Quantité : Envelope 2015, Discussion, « can be computed as the product of θ and sin(ele) » ; élévations des axes moyens,
Crisco 2015 JHSA, Results : FE 21° (proximal), AA 25° (distal pour l'axe de l'adduction).
Rotation interne = pronation du code (ψ > 0 : pulpe vers les doigts) — étalonnée dans `rotation_interne_jcs`.
"""
import math
import unittest

from fr3d.articulations import b5_main as B5
from fr3d.checks import axes_crisco as CR


class TestCouplagePublie(unittest.TestCase):
    """Le rouge d'abord : la loi 0,5 / 0,5 (sans source) échoue sur la quantité ; le sens est celui de la source."""

    def test_flexion_rotation_interne_publiee(self):
        self.assertGreater(B5.pronation_cmc(10.0, 0.0), 0.0)
        self.assertLess(B5.pronation_cmc(-10.0, 0.0), 0.0)                       # extension -> externe
        self.assertAlmostEqual(B5.pronation_cmc(10.0, 0.0), 10.0 * math.sin(math.radians(21.0)), places=9)

    def test_abduction_rotation_interne_publiee(self):
        self.assertGreater(B5.pronation_cmc(0.0, 10.0), 0.0)
        self.assertLess(B5.pronation_cmc(0.0, -10.0), 0.0)                       # adduction -> externe
        self.assertAlmostEqual(B5.pronation_cmc(0.0, 10.0), 10.0 * math.sin(math.radians(25.0)), places=9)


class TestAxesCrisco(unittest.TestCase):
    def test_droites_publiees_a_124_degres(self):
        """Les deux droites moyennes (azimut, élévation) sont à 125,96° : Crisco publie la moyenne des angles, 124°."""
        e = CR.tableau()["entre_axes"]
        self.assertAlmostEqual(e["angle_entre_les_droites_publiees_orientees_deg"], 125.96, places=2)

    def test_axes_convertis_donnent_le_sens_publie(self):
        """Les axes de Crisco posés dans B5 (H1-H4), lus dans le repère articulaire de Halilaj : flexion et abduction
        -> interne, extension et adduction -> externe ; ordre de grandeur θ sin(ele)."""
        orig = B5.axes_cmc
        lu = {}
        try:
            for f, a in ((20.0, 0.0), (-20.0, 0.0), (0.0, 20.0), (0.0, -15.0)):
                B5.axes_cmc = CR.axes_b5
                R = B5.rigide_cmc(f, a, B5.PARAMS, pronation=False)
                B5.axes_cmc = orig
                lu[(f, a)] = CR.rotation_interne_jcs(R)["rotation_interne_deg"]
        finally:
            B5.axes_cmc = orig
        self.assertGreater(lu[(20.0, 0.0)], 0.0)
        self.assertLess(lu[(-20.0, 0.0)], 0.0)
        self.assertGreater(lu[(0.0, 20.0)], 0.0)
        self.assertLess(lu[(0.0, -15.0)], 0.0)

    def test_etalonnage_rotation_interne(self):
        R = B5.rot(B5.local(B5.PARAMS.cmc), B5.t_neutre(), 10.0)
        self.assertAlmostEqual(CR.rotation_interne_jcs(R)["rotation_interne_deg"], 10.0, places=6)


class TestAngleMortDuControle(unittest.TestCase):
    """FR3DV2-27 § 16.1 : `controle_pince_dans_butees` doit contrôler la rotation axiale TOTALE du 1ᵉʳ métacarpien
    (ψ de la loi + la rotation conjointe produite par les axes), lue dans le repère du trapèze (repère articulaire de
    Halilaj 2013), pas ψ seul. Poses : celles de `mesures_axes_publies.json` (`758a0cb`), axes de Crisco posés dans
    B5, loi coupée (ψ = 0) — la rotation est entièrement conjointe, 12,4 à 18,2° interne."""

    # (doigt, x, t_doigt, φ CMC, α CMC, flexion du pouce) — mesures_axes_publies.json, cas `axes_publies_seuls` /
    # `les_deux`
    POSES = (("index", 0.9, 49.708, 8.786, 22.0, 25.917), ("index", 1.0, 50.984, 8.413, 22.0, 25.363),
             ("index", 1.1, 52.079, 8.028, 22.0, 25.025), ("auriculaire", 1.0, 44.712, 19.08, 22.0, 33.991),
             ("auriculaire", 1.1, 45.893, 14.002, 22.0, 35.91), ("annulaire", 1.0, 48.809, 21.5, 22.0, 24.22))

    def test_rotation_totale_controlee(self):
        from dataclasses import replace
        from fr3d.checks import main as cm
        orig = B5.axes_cmc
        lus = []
        try:
            B5.axes_cmc = CR.axes_b5
            for d, k, t, f, a, fl in self.POSES:
                p = replace(B5.avec_longueur(B5.PARAMS.longueur_main * k), pronation_par_flexion=0.0,
                            pronation_par_abduction=0.0)
                sol = {"exacte": True, "doigt": d, "t_index_deg": t, "cmc_flexion_deg": f, "cmc_abduction_deg": a,
                       "flexion_pouce_deg": fl}
                totale = CR.rotation_interne_jcs(B5.rigide_cmc(f, a, p), p)["rotation_interne_deg"]
                psi = B5.pronation_cmc(f, a, p)
                e = [x for x in cm.controle_pince_dans_butees(sol, p) if "pronation" in x or "rotation" in x]
                lus.append((d, k, psi, totale, e))
        finally:
            B5.axes_cmc = orig
        for d, k, psi, totale, e in lus:
            print(f"{d} x{k} : psi {psi:.3f} deg, rotation totale (trapeze) {totale:.3f} deg, controle {e}")
        for d, k, psi, totale, e in lus:
            self.assertEqual(psi, 0.0)
            self.assertGreater(totale, 12.0)
            self.assertNotEqual(e, [], f"{d} x{k} : rotation totale {totale:.2f}° invisible au contrôle")


if __name__ == "__main__":
    unittest.main()
