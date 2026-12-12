"""FR3DV2-27 § 15-16 : les axes de Crisco 2015 dans B5 (`B5.axes_cmc`, depuis le § 16.3), le couplage publié qu'ils
portent (plus de loi), le contrôle des butées sur la rotation axiale totale, et les hypothèses H1-H4.

Sens du couplage, sources (doc § 15.3) :
- flexion -> rotation INTERNE : Crisco 2015 JHSA (PMC4306611), Discussion, « as the first metacarpal moved from
  extension to flexion it also rotated internally » ; Envelope 2015 (PMC4574857), Results, flexion et abduction
  « coupled with internal rotation » ;
- abduction -> rotation INTERNE, adduction -> EXTERNE : Envelope 2015, Results, « The ele of the flexion (90 deg) and
  abduction (180 deg) screw axes were both positive, indicating that the screw axes were directed proximally and
  coupled with internal rotation » / « The ele of both extension (−90 deg) and adduction (0 deg) was negative » ;
  Crisco 2015 JHSA, Discussion, « the first metacarpal rotated externally with adduction ».
Rotation interne = sens de la pulpe vers les doigts — étalonnée dans `B5.rotation_axiale_trapeze`.
"""
import inspect
import unittest
from dataclasses import replace

from fr3d.articulations import b5_main as B5
from fr3d.checks import axes_crisco as CR
from fr3d.checks import main as cm


class TestCouplagePublie(unittest.TestCase):
    """§ 16.3 : le couplage est porté par l'élévation des axes publiés — sens publié pour les quatre directions."""

    def test_flexion_rotation_interne_publiee(self):
        self.assertGreater(B5.rotation_axiale_cmc(20.0, 0.0), 0.0)
        self.assertLess(B5.rotation_axiale_cmc(-20.0, 0.0), 0.0)                    # extension -> externe

    def test_abduction_rotation_interne_publiee(self):
        self.assertGreater(B5.rotation_axiale_cmc(0.0, 20.0), 0.0)
        self.assertLess(B5.rotation_axiale_cmc(0.0, -15.0), 0.0)                    # adduction -> externe

    def test_elevations_publiees(self):
        """Crisco 2015 JHSA, Results : FE azimut 117° (« 63° radial to −X »), +21° ; AA −4°, −25° ; positions en mm."""
        self.assertEqual(B5.PARAMS.axe_crisco_fe, (117.0, 21.0, (-2.1, 3.1, 0.0)))
        self.assertEqual(B5.PARAMS.axe_crisco_aa, (-4.0, -25.0, (0.0, -9.2, -0.6)))


class TestAxesCrisco(unittest.TestCase):
    def test_droites_publiees_a_124_degres(self):
        """Les deux droites moyennes (azimut, élévation) sont à 125,96° : Crisco publie la moyenne des angles, 124°."""
        e = CR.tableau()["entre_axes"]
        self.assertAlmostEqual(e["angle_entre_les_droites_publiees_orientees_deg"], 125.96, places=2)

    def test_b5_porte_les_axes_de_crisco(self):
        """§ 16.3 : `B5.axes_cmc` = les axes de Crisco sous H1-H4 (FE à 51,9° de −w, AA à 24,5° de l'axe AA de
        Hollister) ; plus `fe = −w`. FR3DV2-27 § 31.1 : avec le neutre remesuré (31,7 / 22,3, orientation 21,0), la
        même lecture rend FE à 50,68° de −w et AA à 24,76° (étaient 51,94 / 24,5 avec le neutre 37,6 / 23,8)."""
        t = CR.tableau()
        self.assertAlmostEqual(t["fe"]["ecart_droite_avec_moins_w_deg"], 50.68, places=2)
        self.assertAlmostEqual(t["aa"]["ecart_avec_l_axe_du_code_correspondant_deg"], 24.76, delta=0.1)
        a = B5.axes_cmc()
        self.assertGreater(abs(a["fe"][2] + 1.0), 0.1)

    def test_torsion_du_trapeze_parametre(self):
        """H2 : `trapeze_torsion_deg` tourne le repère du trapèze autour de Y ; ±30° -> FE à 43,4° / 70,46° de −w
        (FR3DV2-27 § 31.1, neutre remesuré ; étaient 44,9 / 71,3 avec le neutre 37,6 / 23,8)."""
        self.assertAlmostEqual(CR.tableau(B5.PARAMS, -30.0)["fe"]["ecart_droite_avec_moins_w_deg"], 43.4, delta=0.05)
        self.assertAlmostEqual(CR.tableau(B5.PARAMS, 30.0)["fe"]["ecart_droite_avec_moins_w_deg"], 70.46, delta=0.05)
        p = replace(B5.PARAMS, trapeze_torsion_deg=30.0)
        self.assertNotEqual(B5.axes_cmc(p)["fe"], B5.axes_cmc()["fe"])

    def test_etalonnage_rotation_interne(self):
        R = B5.rot(B5.local(B5.PARAMS.cmc), B5.t_neutre(), 10.0)
        self.assertAlmostEqual(B5.rotation_axiale_trapeze(R)["rotation_interne_deg"], 10.0, places=6)

    def test_hypotheses_ecrites(self):
        """Chaque hypothèse de pose du trapèze est écrite dans le code, marquée « hypothèse », avec ce qui la
        remplacerait."""
        src = inspect.getsource(B5)
        for h in ("H1", "H2", "H3", "H4"):
            i = src.index(f"# {h} (hypothèse)")
            self.assertIn("Remplacée par", src[i:i + 600], h)


class TestAngleMortDuControle(unittest.TestCase):
    """FR3DV2-27 § 16.1 : `controle_pince_dans_butees` contrôle la rotation axiale TOTALE du 1ᵉʳ métacarpien (la
    rotation conjointe des axes, et ψ tant qu'il y avait une loi), lue dans le repère du trapèze (repère articulaire de
    Halilaj 2013), pas ψ seul. Rouge au `4eee395` (ψ = 0, contrôle vide), vert au `6a06645`. Depuis le § 16.2 B5 n'a
    plus de borne (pas de source) : le contrôle est exercé ici avec une borne D'ESSAI de 8,5° (l'ancienne), posée
    dans le test, pas dans B5."""

    # (doigt, x, t_doigt, φ CMC, α CMC, flexion du pouce) — mesures_axes_publies.json (`758a0cb`, cas
    # `axes_publies_seuls` / `les_deux`) : rotation totale 12,4 à 18,2°
    POSES = (("index", 0.9, 49.708, 8.786, 22.0, 25.917), ("index", 1.0, 50.984, 8.413, 22.0, 25.363),
             ("index", 1.1, 52.079, 8.028, 22.0, 25.025), ("auriculaire", 1.0, 44.712, 19.08, 22.0, 33.991),
             ("auriculaire", 1.1, 45.893, 14.002, 22.0, 35.91), ("annulaire", 1.0, 48.809, 21.5, 22.0, 24.22))

    def _lire(self, borne):
        lus = []
        for d, k, t, f, a, fl in self.POSES:
            p = replace(B5.avec_longueur(B5.PARAMS.longueur_main * k), butee_rotation_axiale_deg=borne)
            sol = {"exacte": True, "doigt": d, "t_index_deg": t, "cmc_flexion_deg": f, "cmc_abduction_deg": a,
                   "flexion_pouce_deg": fl}
            totale = B5.rotation_axiale_cmc(f, a, p)
            e = [x for x in cm.controle_pince_dans_butees(sol, p) if "rotation_axiale" in x]
            lus.append((d, k, totale, e))
        return lus

    def test_rotation_totale_controlee(self):
        for d, k, totale, e in self._lire(8.5):
            self.assertGreater(totale, 12.0)
            self.assertNotEqual(e, [], f"{d} x{k} : rotation totale {totale:.2f}° invisible au contrôle")

    def test_sans_source_pas_de_butee(self):
        """§ 16.2 : `butee_rotation_axiale_deg` = None (pas de source) -> aucune butée de rotation, rien à signaler."""
        for d, k, totale, e in self._lire(None):
            self.assertEqual(e, [], (d, k))


if __name__ == "__main__":
    unittest.main()
