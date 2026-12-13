"""FR3DV2-4 étape 5, PR B — hanche C1, genou C2, cheville C3 : un test par exigence, chacun rouge sans le correctif."""
import json
import unittest
from dataclasses import replace
from pathlib import Path

from fr3d.articulations import c1_hanche as C1
from fr3d.articulations import c2_genou as C2
from fr3d.articulations import c3_cheville as C3
from fr3d.articulations import jambe as J
from fr3d.articulations import registre
from fr3d.checks import amplitudes as am
from fr3d.checks import empreinte_b5 as eb
from fr3d.checks import jambe as cj
from fr3d.exploration import dummy13 as d13

RACINE = Path(__file__).resolve().parents[1]
ART = json.loads((RACINE / cj.ARTEFACT).read_text(encoding="utf-8"))
SIL = json.loads((RACINE / "fr3d/exploration/mesures_silhouette.json").read_text(encoding="utf-8"))["details_silhouette"]
BUTEES = ART["butees_modules_deg"]
COTES = ("L", "R")


def copie(x):
    return json.loads(json.dumps(x))


class TestRegistre(unittest.TestCase):
    def test_trois_modules_implementes_dans_l_ordre(self):
        codes = [m.FICHE.code for m in registre.implementes()]
        self.assertEqual(codes[:3], ["C1", "C2", "C3"])
        for m in (C1, C2):
            self.assertEqual(m.FICHE.statut, "provisoire")
        # C3 passe `livre` : jugé par Pepper le 2026-12-08 (ossature : cohérence et capacité de mouvement ; la cheville
        # tient 4 et 5 cm de talon avec 37,2° / 33,6° de réserve). Le pré-envol reste à mesurer.
        self.assertEqual(C3.FICHE.statut, "livre")
        for m in (C1, C2, C3):
            for c in COTES:
                self.assertEqual(m.controles_propres(c), [], f"{m.FICHE.code} {c}")


class TestC1Hanche(unittest.TestCase):
    def test_rotule_trois_ddl_sur_l_axe_mecanique(self):
        noms = {m.nom for m in C1.MOUVEMENTS}
        self.assertEqual(noms, {"flexion", "extension", "abduction", "adduction", "rotation_interne", "rotation_externe"})
        rot = [m for m in C1.MOUVEMENTS if m.nom == "rotation_externe"][0].axe("L")
        meca = J.axe_mecanique("L")
        self.assertAlmostEqual(abs(sum(rot[k] * meca[k] for k in range(3))), 1.0, places=9)

    def test_centre_au_y_retenu(self):
        self.assertAlmostEqual(C1.centre("L")[1], d13.PROFONDEUR_HANCHE_Y_CM_160, places=3)

    def test_adduction_a_mesurer_sans_cible(self):
        self.assertIsNone(C1.CIBLES["adduction"])

    def test_section_au_diametre_du_membre(self):
        self.assertTrue(any("cuisse de Dummy 13" in e for e in C1.controles_propres("L", replace(C1.PARAMS, rayon_fut=2.0))))
        self.assertTrue(any("moitié de la cuisse" in e
                            for e in C1.controles_propres("L", replace(C1.PARAMS, rayon_rotule=3.9))))

    def test_jeu_non_nul(self):
        self.assertTrue(C1.controles_propres("L", replace(C1.PARAMS, jeu_radial=0.0)))


class TestC2Genou(unittest.TestCase):
    def test_un_seul_ddl(self):
        self.assertEqual(len(C2.MOUVEMENTS), 2)
        ax = {tuple(m.axe("L")) for m in C2.MOUVEMENTS}
        self.assertEqual(ax, {(1.0, 0.0, 0.0), (-1.0, 0.0, 0.0)})   # deux sens d'un seul axe
        # toute rotation hors de l'axe touche : le tibia est pris dans la chape (rouge : la hanche, une rotule, tourne)
        fixes, mobiles = am.separer(C2, "L")
        for axe in ((0.0, 1.0, 0.0), (0.0, 0.0, 1.0)):
            self.assertTrue(am.premier_contact(fixes, mobiles, axe, 4.0, C2.centre("L")), axe)
        f1, m1 = am.separer(C1, "L")
        self.assertEqual(am.premier_contact(f1, m1, (0.0, 0.0, 1.0), 4.0, C1.centre("L")), [])

    def test_axe_derriere_la_ligne_de_charge(self):
        self.assertEqual(cj.controle_genou(J.distance_signee_genou_ligne(), C2.valgus_deg()), [])
        self.assertAlmostEqual(J.distance_signee_genou_ligne(), 0.25, delta=0.002)
        # rouge : axe sur la ligne (ancienne ossature), ou trop loin derrière
        self.assertTrue(cj.controle_genou(0.0, C2.valgus_deg()))
        self.assertTrue(cj.controle_genou(0.5, C2.valgus_deg()))

    def test_valgus_mesure_sur_l_axe(self):
        self.assertEqual(C2.valgus_deg(), {"axe_horizontale_deg": 0.0, "axe_perpendiculaire_axe_mecanique_deg": 0.0})
        self.assertTrue(cj.controle_genou(0.25, {"axe_horizontale_deg": 3.0}))

    def test_pas_d_hyperextension(self):
        self.assertTrue(any("hyperextension" in e for e in C2.controles_propres("L", replace(C2.PARAMS, butee_extension_deg=3.0))))
        self.assertTrue(C2.controles_propres("L", replace(C2.PARAMS, butee_extension_deg=0.0)))

    def test_vis_de_serrage(self):
        noms = {p.nom.split("_", 3)[3][:-2] for p in C2.pieces("L")}
        self.assertTrue({"vis_axe", "tete_vis", "ecrou"} <= noms)
        self.assertNotIn("rotation_axiale", {m.nom for m in C2.MOUVEMENTS})


class TestC3Cheville(unittest.TestCase):
    def test_deux_axes_en_serie_ordre_et_obliquite(self):
        o = C3.obliquite_deg()
        self.assertAlmostEqual(o["elevation_deg"], 42.0, places=6)
        self.assertAlmostEqual(o["deviation_en_dedans_deg"], 23.0, places=6)
        self.assertLess(C3.centre_sous_talien("L")[2], C3.centre("L")[2])
        mv = {m.nom: m for m in C3.MOUVEMENTS}
        self.assertEqual(mv["inversion"].os_mobiles, ("pied",))
        self.assertEqual(mv["flexion_plantaire"].os_mobiles, ("talus", "pied"))
        # rouge : un axe d'inversion horizontal n'a pas l'obliquité écrite
        self.assertNotAlmostEqual(C3.obliquite_deg((0.0, -1.0, 0.0))["elevation_deg"], 42.0)

    def test_centre_par_mouvement(self):
        m = {x.nom: x for x in C3.MOUVEMENTS}
        self.assertEqual(am.centre_de(C3, m["inversion"], "L"), C3.centre_sous_talien("L"))
        self.assertEqual(am.centre_de(C3, m["flexion_dorsale"], "L"), C3.centre("L"))

    def test_asymetrie_ecrite(self):
        self.assertEqual(J.Z_CHEVILLE_SILHOUETTE_CM, {"L": 8.25, "R": 8.50})
        texte = (RACINE / "docs/modules/C3-cheville.md").read_text(encoding="utf-8")
        for v in ("8,25", "8,50", "0,7"):
            self.assertIn(v, texte)


class TestAmplitudes(unittest.TestCase):
    def test_amplitudes_mesurees(self):
        prem = {mv: r["premiere_collision_corps_deg"] for mv, r in ART["butees"]["C1_hanche"]["L"].items()}
        self.assertEqual(cj.controle_amplitudes("C1", BUTEES["C1_hanche"]["L"], C1.CIBLES, prem), [])
        for cle, mod in (("C2_genou", C2), ("C3_cheville", C3)):
            cibles = {m.nom: m.cible_deg for m in mod.MOUVEMENTS}
            self.assertEqual(cj.controle_amplitudes(cle, BUTEES[cle]["L"], cibles), [])
        self.assertEqual(cj.controle_symetrie(BUTEES), [])

    def test_ancienne_hanche_rouge(self):
        # la hanche d'essai de FR3DV2-3 : flexion 69,5° (fiche docs/MODULE.md)
        b = dict(BUTEES["C1_hanche"]["L"], flexion=69.5)
        self.assertTrue(any("flexion" in e for e in cj.controle_amplitudes("C1", b, C1.CIBLES, {"adduction": 99.0})))

    def test_adduction_apres_le_contact_rouge(self):
        col = ART["butees"]["C1_hanche"]["L"]["adduction"]["premiere_collision_corps_deg"]
        self.assertIsNotNone(col)
        b = dict(BUTEES["C1_hanche"]["L"], adduction=col + 1.0)
        self.assertTrue(any("adduction" in e for e in cj.controle_amplitudes("C1", b, C1.CIBLES, {"adduction": col})))
        self.assertTrue(any("protocole" in e for e in cj.controle_amplitudes("C1", BUTEES["C1_hanche"]["L"], C1.CIBLES, {})))


class TestScene(unittest.TestCase):
    def test_artefact_a_jour(self):
        # FR3DV2-31 : pas encore d'empreinte B5 dans cet artefact (échec attendu nommé, levée FR3DV2-24) ; le reste
        # des paramètres se compare comme avant.
        self.assertEqual(eb.sans_b5(ART["parametres"]), eb.sans_b5(cj.parametres_scene()))
        self.assertEqual(eb.controle_empreinte(ART, cj.ARTEFACT)[1], [])
        self.assertEqual(ART["ossature"]["reglages"], d13.reglages_dict())
        self.assertEqual(ART["erreurs"], [])
        self.assertEqual(ART["ossature"]["coques_dans_la_scene"], [])

    def test_aucun_contact_a_aucun_fond_de_course(self):
        self.assertEqual(cj.controle_scene(ART["butees"], BUTEES), [])

    def test_contact_rouge(self):
        casse = copie(ART["butees"])
        casse["C1_hanche"]["R"]["adduction"]["distance_cm"] = -1.0
        self.assertTrue(any("contact os contre os" in e for e in cj.controle_scene(casse, BUTEES)))
        casse = copie(ART["butees"])
        casse["C3_cheville"]["L"]["inversion"]["butee_deg"] = 0.0
        self.assertTrue(any("au lieu de la butée" in e for e in cj.controle_scene(casse, BUTEES)))

    def test_butee_sur_une_surface_dediee(self):
        for cle in cj.MODULES:
            for c in COTES:
                for mv, r in ART["butees"][cle][c].items():
                    self.assertTrue(r["butee_contact"], f"{cle} {c} {mv}")
                    for paire in r["butee_contact"]:   # jamais l'axe (la goupille, la vis) : une surface dédiée
                        self.assertFalse(any(s in paire for s in ("_axe_tc", "_axe_st", "_vis_axe")),
                                         f"{cle} {c} {mv} : {paire}")

    def test_profondeurs_resorbees_par_la_liaison(self):
        p = cj.profondeurs(J.genou("L")[1], J.cheville("L")[1], SIL)
        self.assertEqual(cj.controle_profondeurs(p, J.RECUL_AXE_GENOU_CM), [])
        # rouge : genou et cheville de l'ossature d'avant (plan des talons, −6,62)
        y0 = d13.y_ossature_cm_160()
        e = cj.controle_profondeurs(cj.profondeurs(y0, y0, SIL), J.RECUL_AXE_GENOU_CM)
        self.assertEqual(len(e), 2, e)

    def test_poses_fonctionnelles(self):
        self.assertEqual(cj.controle_poses(ART["poses_fonctionnelles"]), [])
        casse = copie(ART["poses_fonctionnelles"])
        casse["assise"]["contacts_inattendus"] = ["D13_hand.L / D13_thigh.L"]
        self.assertTrue(cj.controle_poses(casse))


class TestDegagement(unittest.TestCase):
    ATTENDUS = {cle: sorted(ART["butees"][cle]["L"]) for cle in cj.MODULES}

    def test_complet_et_coherent(self):
        self.assertEqual(cj.controle_degagement(ART["degagement"], self.ATTENDUS), [])
        self.assertEqual(ART["degagement"], cj.degagement(ART["butees"]))

    def test_meme_structure_que_les_json_existants(self):
        # comme mesures_b2_b4.json : module / côté / mouvement ; cm, fraction de H, paire telle que sortie du maillage
        e = ART["degagement"]["C1_hanche"]["L"]["flexion"]
        self.assertEqual(set(e), set(cj.CHAMPS_DEGAGEMENT))

    def test_rouge(self):
        casse = copie(ART["degagement"])
        del casse["C2_genou"]["R"]["flexion"]["paire"]
        self.assertTrue(any("champs absents" in x for x in cj.controle_degagement(casse, self.ATTENDUS)))
        casse = copie(ART["degagement"])
        casse["C3_cheville"]["L"]["eversion"]["paire"] = "pied / jambe"   # un libellé de confort
        self.assertTrue(any("pas deux pièces du maillage" in x for x in cj.controle_degagement(casse, self.ATTENDUS)))
        casse = copie(ART["degagement"])
        casse["C1_hanche"]["L"]["abduction"]["H"] = 0.5
        self.assertTrue(any("fraction de H" in x for x in cj.controle_degagement(casse, self.ATTENDUS)))
        casse = copie(ART["degagement"])
        del casse["C1_hanche"]["R"]["adduction"]
        self.assertTrue(any("absent" in x for x in cj.controle_degagement(casse, self.ATTENDUS)))


if __name__ == "__main__":
    unittest.main()
