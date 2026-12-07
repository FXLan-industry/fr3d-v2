"""FR3DV2-4 — coude à axe incliné : les six contrôles, et chacun échoue sans le correctif."""
import json
import types
import unittest
from pathlib import Path

from fr3d import squelette
from fr3d.articulations import b3_coude as B3
from fr3d.articulations import c1_hanche, registre
from fr3d.checks import coude as cc
from fr3d.checks.distances import axe_principal, distance_min, point_triangle
from fr3d.checks.maillage import controler as controler_maillage
from fr3d.conventions import COTES
from fr3d.mesh.primitives import cylindre, tube
from tests.outils import melange

RACINE = Path(__file__).resolve().parents[1]
ARTEFACT = json.loads((RACINE / cc.ARTEFACT).read_text(encoding="utf-8"))
DOC = RACINE / "docs/modules/B3-coude.md"


def _surfaces(module, cote):
    fixes = [cc._piece(module, cote, n).maillage for n in ("axe", "joue_laterale", "joue_mediale")]
    return fixes, [cc._piece(module, cote, "tenon").maillage]


class TestPrimitivesEtMesures(unittest.TestCase):
    def test_tube_ferme_oriente(self):
        t = tube(0.5, 1.0, -1.0, 1.0, 32)
        self.assertEqual(controler_maillage(t), [])
        self.assertGreater(t.volume(), 0.0)

    def test_distance_coaxiale_et_ordre(self):
        t, c = tube(0.53, 1.0, -1.0, 1.0, 64), cylindre(0.5, -1.5, 1.5, 64)
        d = distance_min(t, c)[0]
        self.assertGreater(d, 0.0299)
        self.assertLess(d, 0.0307)
        self.assertAlmostEqual(distance_min(melange(t, 3), melange(c, 4))[0], d, places=12)

    def test_point_triangle(self):
        a, b, c = (0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)
        for x, y in zip(point_triangle((0.2, 0.2, 5.0), a, b, c), (0.2, 0.2, 0.0)):
            self.assertAlmostEqual(x, y, places=12)
        self.assertEqual(point_triangle((-1.0, -1.0, 0.0), a, b, c), a)

    def test_axe_principal_d_un_fut(self):
        ax = axe_principal(cylindre(0.8, 0.0, 6.0, 32).tourne((0.0, 1.0, 0.0), 15.0).sommets)
        self.assertAlmostEqual(abs(ax[0]), 0.258819, places=5)


class TestModule(unittest.TestCase):
    def test_enregistre_et_os_declares(self):
        self.assertIn(B3, registre.implementes())
        noms = {o.nom for o in squelette.os_du_squelette()}
        for c in COTES:
            for p in B3.pieces(c):
                self.assertIn(p.os, noms)
        self.assertEqual(squelette.controler(), [])

    def test_maillages_et_controles_propres(self):
        for c in COTES:
            self.assertEqual(B3.controles_propres(c), [])
            for p in B3.pieces(c):
                with self.subTest(p.nom):
                    self.assertEqual(controler_maillage(p.maillage), [])

    def test_droit_est_le_miroir_du_gauche(self):
        g = {p.nom[:-2]: p.maillage for p in B3.pieces("L")}
        for p in B3.pieces("R"):
            self.assertEqual(p.maillage.empreinte(), g[p.nom[:-2]].miroir_x().empreinte())

    def test_une_seule_charniere_pas_de_rotule(self):
        noms = {p.nom.split("_", 3)[3][:-2] for p in B3.pieces("L")}
        self.assertTrue({"axe", "tenon", "joue_laterale", "joue_mediale"} <= noms)
        self.assertEqual([m.nom for m in B3.MOUVEMENTS], ["flexion", "hyperextension"])

    def test_parametres_nommes(self):
        self.assertEqual(B3.ANGLE_PORT_COUDE_DEG, 15.0)
        self.assertEqual(B3.PARAMS.angle_port_deg, 15.0)
        self.assertAlmostEqual(B3.PARAMS.beta_deg, 11.25)

    def test_controles_propres_refusent(self):
        self.assertTrue(B3.controles_propres("L", B3.Parametres(jeu_radial=0.0)))
        self.assertTrue(B3.controles_propres("L", B3.Parametres(part_humerale=0.0)))


class Test1AngleDePort(unittest.TestCase):
    def test_mesure_15_des_deux_cotes(self):
        m = {c: cc.angle_de_port(B3, c) for c in COTES}
        self.assertEqual(cc.controle_angle_port(m), [])
        for c in COTES:
            self.assertAlmostEqual(m[c]["angle_port_deg"], 15.0, places=6)

    def test_echoue_sans_le_correctif(self):
        plan = cc.variante(B3, angle_port_deg=0.0)  # la charnière plane de Dummy 13
        m = {c: cc.angle_de_port(plan, c) for c in COTES}
        err = cc.controle_angle_port(m)
        for c in COTES:
            self.assertTrue(any(e.startswith(f"{c} : angle de port mesuré 0.000°") for e in err), err)

    def test_mesure_dans_la_scene(self):
        for c in COTES:
            self.assertAlmostEqual(ARTEFACT["angle_de_port_deg"][c]["futs_deg"], 15.0, delta=cc.TOLERANCE_ANGLE_PORT_DEG)


class Test2Symetrie(unittest.TestCase):
    def test_symetrique(self):
        m = {c: cc.angle_de_port(B3, c) for c in COTES}
        self.assertEqual(cc.controle_symetrie(m), [])

    def test_echoue_si_le_droit_n_est_pas_le_miroir(self):
        p14 = B3.Parametres(angle_port_deg=14.0)
        casse = types.SimpleNamespace(FICHE=B3.FICHE, pieces=lambda c: B3.pieces(c, B3.PARAMS if c == "L" else p14))
        m = {c: cc.angle_de_port(casse, c) for c in COTES}
        self.assertTrue(cc.controle_symetrie(m))


class Test3UnDegreDeLiberte(unittest.TestCase):
    def test_un_seul_ddl_axe_incline_mesure(self):
        inc = cc.inclinaison_axe(B3, "L")
        self.assertAlmostEqual(inc["inclinaison_sur_bras_deg"], 11.25, places=4)
        self.assertAlmostEqual(inc["inclinaison_sur_avant_bras_deg"], 3.75, places=4)
        fixes, mobiles = _surfaces(B3, "L")
        ddl = cc.degres_de_liberte(fixes, mobiles, B3.centre("L"), B3.MOUVEMENTS[0].axe("L"), cc.POSE_TEST_DEG)
        self.assertEqual(cc.controle_un_ddl(ddl, inc, 11.25, 3.75), [])
        self.assertLess(ddl["bascule u1 +"], cc.BASCULE_TEST_DEG)

    def test_echoue_sur_une_rotule(self):
        # une rotule nue (tête sphérique dans un cotyle à lèvre) : l'ancienne hanche d'essai de FR3DV2-3
        from fr3d.mesh.primitives import calotte, sphere
        ddl = cc.degres_de_liberte([calotte(2.25, 2.75, 100.0)], [sphere(2.2)], (0.0, 0.0, 0.0), (1.0, 0.0, 0.0))
        bascules = {k: v for k, v in ddl.items() if k.startswith("bascule")}
        self.assertTrue(all(v is None for v in bascules.values()))  # la rotule bascule librement
        self.assertTrue(any("plus d'un degré" in e for e in cc.controle_un_ddl(ddl, cc.inclinaison_axe(B3, "L"), 11.25, 3.75)))

    def test_echoue_si_l_axe_n_est_pas_incline(self):
        droit = cc.variante(B3, part_humerale=0.0)  # axe perpendiculaire au bras
        inc = cc.inclinaison_axe(droit, "L")
        self.assertTrue(any("non incliné" in e for e in cc.controle_un_ddl({}, inc, 11.25, 3.75)))


class Test4Jeu(unittest.TestCase):
    def test_jeu_constant_jamais_nul(self):
        j = cc.jeux_fonctionnement(B3, "L", 20.0, pas_deg=10.0)
        self.assertEqual(cc.controle_jeu(j, 0.003), [])
        self.assertGreaterEqual(j["radial"]["min_cm"], 0.029)
        self.assertAlmostEqual(j["axial"]["min_cm"], 0.05, places=4)

    def test_echoue_sans_jeu(self):
        serre = cc.variante(B3, jeu_radial=0.0)
        j = cc.jeux_fonctionnement(serre, "L", 10.0, pas_deg=10.0)
        self.assertTrue(any("nul" in e for e in cc.controle_jeu(j, 0.003)))


class Test5MainDevantLEpaule(unittest.TestCase):
    def test_flexion_maximale(self):
        for c in COTES:
            m = cc.main_en_flexion(B3, c, B3.PARAMS.butee_flexion_deg)
            self.assertEqual(cc.controle_main_devant_epaule(m, c), [])
            self.assertEqual(cc.controle_main_devant_epaule(ARTEFACT["flexion_max"][c], c), [])

    def test_echoue_avec_un_axe_non_incline(self):
        droit = cc.variante(B3, part_humerale=0.0)  # angle de port constant : la main reste dehors
        m = cc.main_en_flexion(droit, "L", 145.0)
        self.assertTrue(any("EN DEHORS" in e for e in cc.controle_main_devant_epaule(m, "L")))

    def test_echoue_avec_l_obliquite_a_parts_egales(self):
        moitie = cc.variante(B3, part_humerale=0.5)  # repli exact sur le bras : +0,6 cm en dehors
        m = cc.main_en_flexion(moitie, "L", 145.0)
        self.assertTrue(cc.controle_main_devant_epaule(m, "L"))

    def test_scene_meme_resultat_que_python(self):
        for c in COTES:
            m = cc.main_en_flexion(B3, c, ARTEFACT["flexion_max"][c]["flexion_deg"])
            self.assertAlmostEqual(m["en_avant_cm"], ARTEFACT["flexion_max"][c]["en_avant_cm"], delta=0.01)
            self.assertAlmostEqual(m["en_dedans_cm"], ARTEFACT["flexion_max"][c]["en_dedans_cm"], delta=0.01)


class Test6JeuMainHanche(unittest.TestCase):
    def _jeux(self, etat):
        return {c: ARTEFACT["jeu_main_hanche"][etat][c]["jeu_main_hanche_cm"] for c in COTES}

    def test_coude_incline(self):
        self.assertEqual(cc.controle_jeu_main_hanche(self._jeux("coude")), [])

    def test_echoue_avec_la_charniere_plane(self):
        self.assertEqual(len(cc.controle_jeu_main_hanche(self._jeux("plan"))), 2)

    def test_seuil(self):
        self.assertTrue(cc.controle_jeu_main_hanche({"L": 1.99, "R": 2.5}))


class TestArtefactEtFiche(unittest.TestCase):
    def test_artefact_a_jour(self):
        self.assertEqual(ARTEFACT["parametres"], cc.parametres_de(B3))
        self.assertEqual(ARTEFACT["erreurs"], [])
        self.assertEqual(ARTEFACT["ossature"]["coques_dans_la_scene"], [])
        self.assertFalse(ARTEFACT["ossature"]["clip_de_coude_monte"])
        self.assertEqual(ARTEFACT["ossature"]["elargissement_epaules_cm"], 0.0)
        self.assertEqual(ARTEFACT["ossature"]["amincissement_barre_cm"], 0.0)

    def test_fiche_cite_les_mesures(self):
        texte = DOC.read_text(encoding="utf-8")
        for c in COTES:
            j = ARTEFACT["jeu_main_hanche"]["coude"][c]["jeu_main_hanche_cm"]
            self.assertIn(f"{j:.2f}".replace(".", ","), texte)
        self.assertIn(cc.ARTEFACT, texte)


if __name__ == "__main__":
    unittest.main()
