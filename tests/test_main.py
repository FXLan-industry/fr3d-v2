"""B5 main (FR3DV2-4, étape 7) : chaque contrôle a un test qui échoue sans le correctif (« rouge »)."""
import json
import unittest
from dataclasses import replace
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import main as cm
from fr3d.checks.amplitudes import Mesure
from fr3d.checks.collisions import collision
from fr3d.render import mise_en_page as mp

RACINE = Path(__file__).resolve().parents[1]
SIL = json.loads((RACINE / "fr3d/exploration/mesures_silhouette.json").read_text(encoding="utf-8"))
CHEMIN = RACINE / cm.ARTEFACT
ART = json.loads(CHEMIN.read_text(encoding="utf-8")) if CHEMIN.is_file() else None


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

    def test_main_b5_conforme(self):
        m = cm.mesures_modele()
        self.assertEqual(cm.controle_proportions(m, cm.reference(SIL)), [])
        self.assertAlmostEqual(m["longueur_cm"], 17.23, delta=0.01)

    def test_rouge_main_trop_longue(self):
        m = cm.mesures_modele(B5.avec_longueur(18.05))
        self.assertTrue(cm.controle_proportions(m, cm.reference(SIL)))


class TestButees(unittest.TestCase):
    def test_butees_dans_la_tolerance(self):
        ms = [Mesure("majeur_ipp_flexion", 100.0, 100.688), Mesure("majeur_ipp_extension", 0.0, 0.5)]
        self.assertEqual(cm.controle_butees(ms), [])

    def test_rouge_depassement_et_hyperextension(self):
        e = cm.controle_butees([Mesure("majeur_mcp_flexion", 90.0, 91.6), Mesure("majeur_mcp_extension", 0.0, 12.0),
                                Mesure("majeur_ipd_flexion", 70.0, 68.0)])
        self.assertEqual(len(e), 3, e)

    def test_rouge_butee_sur_l_axe(self):
        e = cm.controle_butees([], {"majeur_ipp_flexion": ["FR2_sq_main_majeur_p2.L / FR2_sq_main_majeur_ipp_axe.L"]})
        self.assertTrue(e)

    def test_mesure_d_une_charniere(self):
        r = cm.mesurer_butee("index_ipd", "flexion")
        self.assertTrue(70.0 <= r["butee_deg"] <= 71.0, r)
        self.assertTrue(all("_bec_flexion" in x and "_pont" in x for x in r["contact"]), r)

    def test_rouge_butee_dessinee_hors_cible(self):
        p = replace(B5.PARAMS, butee_flexion=(("mcp", 92.0), ("ipp", 100.5), ("ipd", 70.5)))
        self.assertTrue(any("mcp" in x for x in B5.controles_propres("L", p)))


class TestCouplage(unittest.TestCase):
    def test_un_ddl_par_doigt(self):
        a = B5.angles_doigt(100.0)
        self.assertAlmostEqual(a["ipd"] / a["ipp"], 0.70)
        self.assertAlmostEqual(a["mcp"] / a["ipp"], 0.90)

    def test_pouce_deux_ddl(self):
        noms = {m.nom for m in B5.MOUVEMENTS}
        self.assertTrue({"pouce_opposition", "pouce_flexion"} <= noms)


class TestCollisions(unittest.TestCase):
    def test_exclusions_ecrites(self):
        ex = cm.exclusions("L")
        self.assertIn(["FR2_os_majeur_p1.L", "FR2_os_majeur_p2.L"], ex)
        self.assertIn(["FR2_os_main.L", "FR2_os_pouce_mc.L"], ex)
        self.assertEqual(len(ex), 4 * 3 + 3)

    def test_repos_sans_interpenetration(self):
        self.assertEqual(cm.interpenetrations(cm.poser(None)), [])

    def test_rouge_doigts_trop_serres(self):
        """Un doigt qui traverse son voisin est vu (chapes plus larges que l'entraxe)."""
        p = replace(B5.PARAMS, entraxe_doigts=1.0)
        self.assertTrue(cm.interpenetrations(cm.poser(None, "L", p)))

    def test_rouge_exclusion_necessaire(self):
        """Au-delà de sa butée, une charnière se pénètre elle-même : c'est la paire exclue, mesurée comme butée."""
        posees = {n: m for n, _, m in cm.poser({"doigts": {"majeur": {"ipp": 108.0}}})}
        self.assertTrue(collision(posees["FR2_sq_main_majeur_ipp_bec_flexion.L"], posees["FR2_sq_main_majeur_ipp_pont.L"]))
        self.assertEqual(cm.interpenetrations(list((n, o, m) for n, o, m in cm.poser({"doigts": {"majeur": {"ipp": 108.0}}}))), [])


class TestPoingPince(unittest.TestCase):
    def test_poing_aux_butees(self):
        po = cm.poing("L")
        for d, r in po.items():
            self.assertEqual(r["t_fin_deg"], r["t_butees_deg"], d)
        self.assertEqual(cm.interpenetrations(cm.poser(cm.pose_poing(po))), [])

    def test_rouge_la_paume_l_emporte(self):
        """Une paume épaisse arrête les doigts avant les butées : la fin de course est le contact, pas la cible."""
        p = replace(B5.PARAMS, epaisseur_paume=7.0)
        po = cm.poing("L", p)
        self.assertTrue(any(r["t_contact_deg"] is not None and r["t_fin_deg"] < r["t_butees_deg"] for r in po.values()), po)

    def test_pince_survit_aux_longueurs(self):
        for k in (0.9, 1.0, 1.1):
            s = cm.resoudre_pince("L", B5.avec_longueur(B5.PARAMS.longueur_main * k))
            self.assertTrue(s["ok"], (k, s))
            self.assertLess(s["face_a_face_deg"], 90.0)
            self.assertAlmostEqual(s["distance_bouts_cm"], cm.ECART_PINCE_CM, places=3)

    def test_rouge_pouce_sans_flexion(self):
        p = replace(B5.PARAMS, butee_pouce=(("pouce_mcp", 2.0), ("pouce_ip", 2.0)))
        self.assertFalse(cm.resoudre_pince("L", p)["ok"])


class TestPlanche(unittest.TestCase):
    def test_rouge_doigts_sous_12_px(self):
        page = {"largeur_px": 100, "hauteur_px": 100,
                "encarts": [{"nom": "main", "facteur": 8, "boite": [0, 0, 10, 10], "sur_figure": False,
                             "piece_fine": "bout des doigts", "piece_fine_px_web": 11.0}]}
        self.assertTrue(any("bout des doigts" in x for x in mp.controler_encarts(page)))
        page["encarts"][0]["piece_fine_px_web"] = 13.0
        self.assertEqual(mp.controler_encarts(page), [])


@unittest.skipIf(ART is None, "artefact de scène absent")
class TestArtefact(unittest.TestCase):
    def test_exclusions_dans_le_json(self):
        self.assertEqual(ART["exclusions"]["L"], cm.exclusions("L"))

    def test_sans_erreur_ni_coque(self):
        self.assertEqual(ART["erreurs"], [])
        self.assertEqual(ART["ossature"]["coques_dans_la_scene"], [])
        self.assertFalse(ART["ossature"]["main_dummy13_montee"])

    def test_avant_reproduit_l_etape_4(self):
        coude = json.loads((RACINE / "fr3d/articulations/mesures_b3_coude.json").read_text(encoding="utf-8"))
        for c in ("L", "R"):
            self.assertAlmostEqual(ART["repos"]["jeu_main_cuisse"][c]["avant_dummy13"]["cuisse_cm"],
                                   coude["jeu_main_hanche"]["coude"][c]["jeu_main_hanche_cm"], places=3)


if __name__ == "__main__":
    unittest.main()
