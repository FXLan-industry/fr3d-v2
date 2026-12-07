"""FR3DV2-4 étape 5, PR A — profondeur du centre de hanche : un test par exigence, chacun rouge sans le correctif."""
import json
import math
import unittest
from dataclasses import replace
from pathlib import Path

from fr3d.articulations import a1_lombaire as A1
from fr3d.checks import hanche_profondeur as hp
from fr3d.exploration import dummy13 as d
from fr3d.exploration import pivot_photos as pp

RACINE = Path(__file__).resolve().parents[1]
lire = lambda p: json.loads((RACINE / p).read_text(encoding="utf-8"))  # noqa: E731
A14, PHOTOS, SIL = lire(pp.ARTEFACT_SILHOUETTE), lire(pp.ARTEFACT), lire("fr3d/exploration/mesures_silhouette.json")
SUMS = hp.sha256sums((RACINE / "references/SHA256SUMS").read_text(encoding="utf-8"))
TROIS = pp.trois_constructions(A14)
Y_OSS = d.y_ossature_cm_160()


def erreurs(**kw):
    a = dict(art_a1_a4=A14, art_photos=PHOTOS, art_silhouette=SIL, sums=SUMS, base_thorax=A1.centre())
    a.update(kw)
    return {t: e for t, _, e in hp.controler(**a)}


class TestRegleDeDecision(unittest.TestCase):
    def test_trois_constructions(self):
        self.assertAlmostEqual(TROIS["axe des tranches de cuisse"], -11.19, places=2)
        self.assertAlmostEqual(TROIS[pp.METHODE_ACTUELLE], -9.70, places=2)
        self.assertAlmostEqual(TROIS["milieu de l'épaisseur"], -8.01, places=2)

    def test_sans_methode_independante_on_garde_l_axe_cheville_genou(self):
        dec = pp.decider(TROIS, None, Y_OSS)
        self.assertAlmostEqual(dec["y_retenu_cm"], TROIS[pp.METHODE_ACTUELLE])
        self.assertAlmostEqual(dec["incertitude_cm"], 1.59, places=2)
        self.assertAlmostEqual(dec["correction_cm"], -3.08, places=2)
        self.assertTrue(dec["deplacer_la_jambe"])

    def test_loin_des_trois_on_garde_aussi(self):
        dec = pp.decider(TROIS, -5.0, Y_OSS)
        self.assertAlmostEqual(dec["y_retenu_cm"], TROIS[pp.METHODE_ACTUELLE])
        self.assertIn("plus de 1.0 cm", dec["regle"])

    def test_concordante_moyenne_des_valeurs_concordantes(self):
        dec = pp.decider(TROIS, -8.5, Y_OSS)   # à 0,49 de −8,01 et 1,20 de −9,70
        self.assertEqual(sorted(dec["concordantes"]), ["milieu de l'épaisseur"])
        self.assertAlmostEqual(dec["y_retenu_cm"], (TROIS["milieu de l'épaisseur"] - 8.5) / 2)

    def test_correction_sous_l_incertitude_on_ne_deplace_pas(self):
        dec = pp.decider(TROIS, -7.2, Y_OSS)   # concorde avec −8,01 ; retenu −7,60 ; correction 0,99 < 2,0
        self.assertFalse(dec["deplacer_la_jambe"])
        self.assertLess(abs(dec["correction_cm"]), dec["incertitude_cm"])

    def test_planches_ecartees_et_dites(self):
        # les deux planches : contour du corps non libre à la hauteur de l'anneau, sensibilité > 1 cm
        self.assertIsNone(PHOTOS["y_independant_cm"])
        for p in PHOTOS["planches"]:
            self.assertFalse(p["retenue"], p["planche"])
            self.assertGreater(p["sensibilite_etendue_cm"], pp.TOLERANCE_CONCORDANCE_CM)


class TestSegmentation(unittest.TestCase):
    """Les fonctions de pixels sur une rangée synthétique (numpy requis : ignoré sans lui, la CI relit l'artefact)."""

    def setUp(self):
        try:
            import numpy  # noqa: F401
        except ImportError:
            self.skipTest("numpy absent")

    def test_trou_comble_ou_non(self):
        import numpy as np
        r = np.zeros(100)
        r[10:40] = 200
        r[44:70] = 200   # trou de 4 px
        self.assertEqual(pp.segments(r, 22, 4), [(10, 40), (44, 70)])
        self.assertEqual(pp.segments(r, 22, 5), [(10, 70)])


class TestControles(unittest.TestCase):
    def test_tout_vert(self):
        for t, e in erreurs().items():
            self.assertEqual(e, [], t)

    def test_rouge_sans_l_avancee(self):
        # l'ossature de l'étape 4 (hanche à −6,62) : la décision dit « déplacer », la hanche n'est pas au y retenu
        e = erreurs(reglages=d.ETAPE_4)
        tout = [x for v in e.values() for x in v]
        self.assertTrue(any("avancée de la hanche 0.0 cm" in x for x in tout), tout)
        self.assertTrue(any("centre de hanche : ossature y -6.6174" in x for x in tout), tout)
        self.assertTrue(any("segment hanche -> base du thorax 23.11" in x for x in tout), tout)

    def test_rouge_si_la_regle_dit_de_ne_pas_deplacer(self):
        photos = dict(PHOTOS, y_independant_cm=-7.2)
        tout = [x for v in erreurs(art_photos=photos).values() for x in v]
        self.assertTrue(any("!= décision 0.0000" in x for x in tout), tout)

    def test_rouge_si_une_planche_change(self):
        sums = dict(SUMS)
        sums["references/ref-01-profil-droit-marche.jpg"] = "0" * 64
        tout = [x for v in erreurs(sums=sums).values() for x in v]
        self.assertTrue(any("périmé" in x for x in tout), tout)

    def test_rouge_si_le_genou_bouge(self):
        # une avancée faite en translatant toute la jambe : genou et cheville quittent leur place
        r = replace(d.REGLAGES, genou_cm_160=d.DECALAGE_GENOU_CM_160 + 1.0)
        tout = [x for v in erreurs(reglages=r).values() for x in v]
        self.assertTrue(any(x.startswith("genou a bougé") for x in tout), tout)


class TestChaine(unittest.TestCase):
    def test_hanche_au_y_retenu_genou_cheville_en_place(self):
        a, b = hp.chaine(d.ETAPE_4), hp.chaine()
        self.assertAlmostEqual(b["hanche"][1], d.PROFONDEUR_HANCHE_Y_CM_160, places=3)
        self.assertAlmostEqual(b["bassin"][1], d.PROFONDEUR_HANCHE_Y_CM_160, places=3)
        for k in ("genou", "cheville", "torse", "sommet"):
            self.assertEqual(a[k], b[k], k)
        self.assertAlmostEqual(b["hauteur"], 160.0, places=9)

    def test_segment_22_91_en_3d(self):
        self.assertAlmostEqual(hp.segment_hanche_thorax(A1.centre()), 22.91, delta=0.01)
        self.assertAlmostEqual(hp.segment_hanche_thorax(A1.centre(), d.ETAPE_4), math.hypot(22.91, 3.08), delta=0.01)

    def test_cuisse_inclinee_genou_fixe(self):
        P = {p.instance: p for p in d.placements()}
        f = d.figurine()
        for c, sg in (("L", 1.0), ("R", -1.0)):
            g = P[f"D13_thigh.{c}"].repere_monde("œil")
            self.assertAlmostEqual(math.dist(g, (sg * f.reperes["genou_haut"][0], *f.reperes["genou_haut"][1:])), 0.0, places=9)
            h = P[f"D13_thigh.{c}"].repere_monde("siege_cuvette")
            self.assertAlmostEqual(h[1], f.reperes["hanche"][1], places=9)
        self.assertEqual(d.controler_assemblage(), [])
        self.assertEqual(d.controler_assemblage(reglages=d.ETAPE_4), [])

    def test_sans_avancee_rien_n_est_incline(self):
        P = {p.instance: p for p in d.placements(reglages=d.ETAPE_4)}
        for n in ("D13_thigh.L", "D13_hip.L", "D13_waist", "D13_abdomen"):
            self.assertEqual(P[n].pose, (), n)


if __name__ == "__main__":
    unittest.main()
