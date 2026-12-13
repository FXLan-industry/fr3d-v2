"""FR3DV2-4 étape 6 — C4 orteils : un test par exigence, chacun rouge sans le correctif."""
import json
import re
import subprocess
import unittest
from dataclasses import replace
from pathlib import Path

from fr3d.articulations import c3_cheville as C3
from fr3d.articulations import c4_orteils as C4
from fr3d.articulations import jambe as J
from fr3d.articulations import registre
from fr3d.checks import amplitudes as am
from fr3d.checks import empreinte_b5 as eb
from fr3d.checks import jambe as cj
from fr3d.checks import orteils as co
from fr3d.exploration import dummy13 as d13
from fr3d.exploration import pied as P

RACINE = Path(__file__).resolve().parents[1]
ART = json.loads((RACINE / co.ARTEFACT).read_text(encoding="utf-8"))
PIED = json.loads((RACINE / P.ARTEFACT).read_text(encoding="utf-8"))
JAMBE = json.loads((RACINE / cj.ARTEFACT).read_text(encoding="utf-8"))
BUTEES = ART["butees_modules_deg"]["C4_orteils"]
X0 = J.cheville("L")[0]
DOC = (RACINE / "docs/FR3DV2-4-etape6-c4.md").read_text(encoding="utf-8")


def copie(x):
    return json.loads(json.dumps(x))


def butees_modules():
    out = {k: v for k, v in JAMBE["butees_modules_deg"].items()}
    out["C4_orteils"] = BUTEES
    return out


class TestRegistre(unittest.TestCase):
    def test_c4_avant_b5(self):
        o = registre.ORDRE_CONSTRUCTION
        self.assertLess(o.index("C4"), o.index("B5"))
        self.assertEqual(o[-2:], ("C4", "B5"))
        doc = (RACINE / "docs/FR3DV2-4-articulations.md").read_text(encoding="utf-8")
        self.assertIn("9. **C4 — orteils.**", doc)
        self.assertIn("10. **B5 — mains**", doc)
        self.assertIn("la marche a besoin des orteils avant les mains", doc)

    def test_module_implemente_livre(self):
        self.assertIn(C4, registre.implementes())
        # `livre` : jugé par Pepper le 2026-12-08 — talon de référence 4 cm, 5 cm renvoyé à FR3DV2-24 (bout relevé),
        # butée de la MTP inchangée (61° pour 60°). Restent ouverts : tête des métatarsiens à 73 %, axe des têtes 2 à 5.
        self.assertEqual(C4.FICHE.statut, "livre")
        self.assertEqual(C4.HAUTEUR_TALON_REFERENCE_CM, 4.0)
        self.assertEqual(C4.PARAMS.butee_extension_deg, 61.0)
        for c in ("L", "R"):
            self.assertEqual(C4.controles_propres(c), [])
            self.assertEqual(am.collisions_repos(C4, c), [])


class TestProtocoleAvantLaMesure(unittest.TestCase):
    def test_constantes_du_protocole_dans_la_doc(self):
        section = DOC.split("\n## 1.")[1].split("\n## 2.")[0]
        for v in ("0,5 cm", "b = 0,2 cm", "δ = 0,1 cm", "0,45 L ≤ f ≤ 0,95 L", "± 1 cm", "0,05 + uρ", "0,863"):
            self.assertIn(v, section)
        self.assertEqual((P.U_MAX_CM, P.B_CM, P.DELTA_CM, P.F_MIN, P.F_MAX, P.TOLERANCE_RHO),
                         (0.5, 0.2, 0.1, 0.45, 0.95, 0.05))

    def test_protocole_commite_avant_le_script_de_mesure(self):
        """Le paragraphe 1 de la doc entre dans l'historique avant fr3d/exploration/pied.py et mesures_pied.json."""
        def premier(f):
            r = subprocess.run(["git", "log", "--diff-filter=A", "--format=%ct", "--", f], cwd=RACINE,
                               capture_output=True, text=True)
            ts = r.stdout.split()
            return int(ts[-1]) if ts else None
        doc, script = premier("docs/FR3DV2-4-etape6-c4.md"), premier("fr3d/exploration/pied.py")
        if doc is None or script is None or doc == script:
            self.skipTest("historique git indisponible ou tronqué (clone superficiel de la CI)")
        self.assertLess(doc, script)


class TestTeteDesMetatarsiens(unittest.TestCase):
    def test_decision_rejouee(self):
        an = P.analyser(PIED["profils"], X0)
        textes = {f: (RACINE / f).read_text(encoding="utf-8") for f in co.TEXTES_TETE}
        self.assertEqual(co.controle_pied(PIED, an, C3.PARAMS.tete_metatarsiens_y, C3.PARAMS.tete_metatarsiens_z,
                                          textes), [])
        self.assertEqual(an["decision"]["verdict"], "non mesurable")
        self.assertEqual(an["decision"]["y_retenu"], -16.71)

    def test_rouge_parametre_de_c3_qui_ne_suit_pas_la_decision(self):
        an = P.analyser(PIED["profils"], X0)
        e = co.controle_pied(PIED, an, -17.5, 1.8, {})
        self.assertTrue(any("tete_metatarsiens_y" in x for x in e))

    def test_rouge_le_mot_mesure_pour_une_tete_non_mesurable(self):
        an = P.analyser(PIED["profils"], X0)
        e = co.controle_pied(PIED, an, -16.71, 1.8, {"x.md": "la tête des métatarsiens, mesurée à 73 %"})
        self.assertTrue(any("« mesuré »" in x for x in e))
        self.assertEqual(co.controle_pied(PIED, an, -16.71, 1.8, {"x.md": "tête des métatarsiens : non mesurable"}), [])

    def test_rouge_artefact_qui_ne_dit_pas_ce_que_disent_ses_profils(self):
        casse = copie(PIED)
        casse["decision"]["verdict"] = "garder"
        an = P.analyser(PIED["profils"], X0)
        self.assertTrue(co.controle_pied(casse, an, -16.71, 1.8, {}))

    def test_un_vrai_renflement_est_lu_et_corrige(self):
        """Profils synthétiques : un renflement médial net à 70 % et latéral à 61 % -> « corriger » (la règle sait
        dire autre chose que « non mesurable »)."""
        talon, L = 0.0, 23.0
        tranches = []
        for y in P.fenetre(talon, L):
            f = (talon - y) / L
            tranches.append({"y": y, "m": 10.0 + 0.5 * abs(f - 0.70) / 0.05, "l": 15.0 - 0.5 * abs(f - 0.61) / 0.05,
                             "s": 0.1, "d": 4.0})
        an = P.analyser({"L": {"talon_y": talon, "orteils_y": -L, "longueur": L, "tranches": tranches}}, 9.45)
        self.assertEqual(an["decision"]["verdict"], "corriger", an["decision"])
        self.assertAlmostEqual(an["decision"]["y_mesure"], -16.1, delta=0.2)

    def test_plateau_trop_large_non_mesurable(self):
        talon, L = 0.0, 23.0
        tranches = [{"y": y, "m": 10.0 + max(0.0, abs((talon - y) / L - 0.73) - 0.06) * 20, "l": 15.0, "s": 0.1,
                     "d": 4.0} for y in P.fenetre(talon, L)]
        r = P.renflement(tranches, "medial")
        self.assertFalse(P.mesurable(r))

    def test_borne_laterale_tronquee(self):
        r = PIED["cotes"]["L"]["lateral"]
        self.assertTrue(r["tronque"])
        self.assertFalse(r["mesurable"])


class TestAmplitudes(unittest.TestCase):
    def test_extension_60_flexion_0(self):
        self.assertEqual(co.controle_amplitudes(BUTEES), [])
        self.assertEqual({m.nom: m.cible_deg for m in C4.MOUVEMENTS}, {"extension": 60.0, "flexion": 0.0})

    def test_rouge_45_et_sans_butee_de_flexion(self):
        b = copie(BUTEES)
        b["L"]["extension"] = 45.0                       # le minimum de la marche, pas l'amplitude
        b["R"]["flexion"] = None                         # rien ne retient l'orteil
        e = co.controle_amplitudes(b)
        self.assertTrue(any("L extension" in x for x in e))
        self.assertTrue(any("R flexion : aucune butée" in x for x in e))
        self.assertTrue(C4.controles_propres("L", replace(C4.PARAMS, butee_flexion_deg=5.0)))
        self.assertTrue(C4.controles_propres("L", replace(C4.PARAMS, butee_extension_deg=45.0)))

    def test_axe_transverse(self):
        self.assertEqual(C4.AXE, (1.0, 0.0, 0.0))
        self.assertEqual(C4.centre("L"), C3.tete_metatarsiens("L"))


class TestScene(unittest.TestCase):
    def test_artefact_a_jour(self):
        # FR3DV2-31 : pas encore d'empreinte B5 dans cet artefact (échec attendu nommé, levée FR3DV2-24).
        self.assertEqual(eb.sans_b5(ART["parametres"]), eb.sans_b5(cj.parametres_scene()))
        self.assertEqual(eb.controle_empreinte(ART, cj.ARTEFACT)[1], [])
        self.assertEqual(ART["ossature"]["reglages"], d13.reglages_dict())
        self.assertEqual(ART["erreurs"], [])
        self.assertEqual(ART["ossature"]["coques_dans_la_scene"], [])

    def test_aucun_contact_a_la_butee(self):
        self.assertEqual(co.controle_scene(ART["butees"], BUTEES), [])

    def test_rouge_contact_et_butee_sur_l_axe(self):
        casse = copie(ART["butees"])
        casse["C4_orteils"]["L"]["extension"]["distance_cm"] = -1.0
        casse["C4_orteils"]["R"]["flexion"]["butee_contact"] = ["FR2_sq_orteils_joue_laterale.R / FR2_sq_orteils_axe.R"]
        e = co.controle_scene(casse, BUTEES)
        self.assertTrue(any("contact os contre os" in x for x in e))
        self.assertTrue(any("porte sur l'axe" in x for x in e))


class TestSol(unittest.TestCase):
    def test_rien_sous_le_sol(self):
        self.assertEqual(co.controle_sol(ART["sol"]), [])
        self.assertEqual(ART["sol"], co.section_sol(ART["repos"], ART["butees"], ART["poses"]))
        self.assertTrue(all(z >= 0 for _, z, _ in co.sol_pieces_au_repos_et_aux_butees(BUTEES)))

    def test_rouge_scene(self):
        casse = copie(ART["sol"])
        casse["poses"]["demi_pointe"]["point_bas_cm"] = -0.2
        self.assertTrue(any("sous le sol" in x for x in co.controle_sol(casse)))

    def test_rouge_python_orteils_trop_bas(self):
        """Une barre des phalanges posée à 0,3 cm (sous son rayon) passe sous la semelle."""
        p = replace(C4.PARAMS, bout_orteils_z=0.3)
        self.assertTrue(any(z < 0 for _, z, _ in co.sol_pieces_au_repos_et_aux_butees(BUTEES, p)))
        self.assertTrue(any("sous le sol" in e for e in C4.controles_propres("L", p)))

    def test_rouge_python_pont_sur_la_barre(self):
        """Le pont de butée posé sur la barre du pied (0°) : le bec de flexion reste au-dessus du sol (0,09 cm dans
        la scène) mais la marge tombe — le relever de 35° la porte au-dessus de 0,4 cm."""
        p0 = replace(C4.PARAMS, angle_pont_deg=0.0)
        bas0 = min(z for _, z, _ in co.sol_pieces_au_repos_et_aux_butees(BUTEES, p0))
        bas = min(z for _, z, _ in co.sol_pieces_au_repos_et_aux_butees(BUTEES))
        self.assertLess(bas0, 0.15)
        self.assertGreater(bas, 0.4)


class TestPoses(unittest.TestCase):
    def test_poses_d_acceptation(self):
        self.assertEqual(co.controle_poses(ART["poses"], butees_modules()), [])
        self.assertIn("Perry", ART["poses"]["fin_appui"]["source"])
        # étape 7 : « fin d'appui » renommé ; la clé `fin_appui` reste (FR3DV2-24), le libellé dit ce que c'est
        self.assertIn("APPUI TERMINAL, TALON DÉCOLLÉ", ART["poses"]["fin_appui"]["instant"])
        self.assertIn("PAS UN APPUI", ART["poses"]["fin_appui"]["instant"])
        self.assertNotIn("fin d'appui", ART["poses"]["fin_appui"]["instant"].lower())
        self.assertIn("deux pieds", ART["poses"]["demi_pointe"]["appui"])

    def test_rouge_articulation_au_dela_de_sa_butee(self):
        poses = copie(co.POSES)
        poses["demi_pointe"]["jambes"]["L"]["cheville"] = [["flexion_plantaire", 60.0]]   # butée de C3 : 51°
        e = co.controle_poses(ART["poses"], butees_modules(), poses)
        self.assertTrue(any("n'est pas sous la butée" in x for x in e))

    def test_rouge_libelle_perime(self):
        """Le libellé de l'artefact doit être celui du code : un renommage sans scène rejouée est rouge."""
        casse = copie(ART["poses"])
        casse["fin_appui"]["instant"] = "fin d'appui de la marche — FIN D'APPUI TALON DÉCOLLÉ"
        e = co.controle_poses(casse, butees_modules())
        self.assertTrue(any("libellé « instant »" in x for x in e))

    def test_rouge_contact_et_source_absente(self):
        casse = copie(ART["poses"])
        casse["fin_appui"]["contacts_inattendus"] = ["D13_shin.R / D13_shin.L"]
        casse["demi_pointe"]["source"] = ""
        e = co.controle_poses(casse, butees_modules())
        self.assertTrue(any("contacts" in x for x in e))
        self.assertTrue(any("source" in x for x in e))

    def test_ce_qui_touche_le_sol_est_nomme(self):
        for nom, r in ART["poses"].items():
            for c, p in r["sol"]["pieds"].items():
                self.assertIn("tete_metatarsiens", p)
                self.assertIn("bout_orteils", p)
        dp = ART["poses"]["demi_pointe"]["sol"]["pieds"]["L"]
        self.assertAlmostEqual(dp["tete_metatarsiens"]["axe_z"], C4.centre("L")[2], places=3)   # la tête au sol
        self.assertGreater(dp["talon"]["dessous_z"], 5.0)                                     # talon levé

    def test_talon_parametre(self):
        self.assertEqual(C4.INCLINAISON_PIED_REPOS_DEG, 0.0)
        # passe du pied : pose_talon(hauteur) rend la pose mesurée ; à 0 cm, aucune articulation ne bouge (le repos)
        self.assertEqual(C4.pose_talon(0.0)["jambe"], {})
        self.assertEqual(C4.pose_talon(0.0)["translation_cm"], [0.0, 0.0, 0.0])
        self.assertAlmostEqual(C4.hauteur_talon(0.0), 0.0, places=9)
        self.assertGreater(C4.hauteur_talon(10.0), 2.0)
        self.assertIn("inclinaison_pied_repos_deg", cj.parametres_scene()["jambe"])


class TestDegagement(unittest.TestCase):
    def test_complet_axe_et_sol_a_part(self):
        self.assertEqual(cj.controle_degagement(ART["degagement"], {"C4_orteils": ["extension", "flexion"]}), [])
        self.assertEqual(ART["degagement"], cj.degagement(ART["butees"], cj.H, ("C4_orteils",)))
        self.assertIn("sol", ART)
        self.assertNotIn("sol", json.dumps(ART["degagement"]))      # le sol n'est pas une pièce du maillage
        self.assertEqual(ART["axe"]["L"]["direction"], [1.0, 0.0, 0.0])

    def test_rouge(self):
        casse = copie(ART["degagement"])
        casse["C4_orteils"]["L"]["extension"]["paire"] = "orteils / sol"
        e = cj.controle_degagement(casse, {"C4_orteils": ["extension", "flexion"]})
        self.assertTrue(any("pas deux pièces du maillage" in x for x in e))


if __name__ == "__main__":
    unittest.main()
