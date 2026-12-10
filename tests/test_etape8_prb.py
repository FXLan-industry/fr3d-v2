"""FR3DV2-4 étape 8, PR B : avant / après dans la même scène, causes des écarts, asymétrie résiduelle, table des
dégagements. Chaque contrôle a son rouge (docs/FR3DV2-4-etape8-pr-b.md § 7)."""
import copy
import json
import unittest
from pathlib import Path

from fr3d.checks import degagement as cd
from fr3d.checks import ossature as co
from fr3d.checks import poignet as cp

RACINE = Path(__file__).resolve().parents[1]
VIVANTES = sorted(co.SECTIONS_MESUREES)


def art(p):
    return co.lire_json(RACINE / p)


def base(p):
    return co.lire_json(RACINE / co.copie_ligne_de_base(p))


class TestCauses(unittest.TestCase):
    def cfg(self, a, m, p):
        return co.deltas_avant_apres({"avant": {"s": {"x": a}}, "main_b5": {"s": {"x": m}}, "apres": {"s": {"x": p}}})

    def test_une_cause_par_pas(self):
        self.assertEqual(self.cfg(1.0, 2.0, 2.0)["s/x"]["cause"], "main")
        self.assertEqual(self.cfg(1.0, 1.0, 2.0)["s/x"]["cause"], "miroir")
        self.assertEqual(self.cfg(1.0, 1.0, 1.0), {})

    def test_indeterminee_jamais_au_hasard(self):
        """Un chiffre qui bouge aux deux pas n'est attribué à aucun des deux : « indéterminée », valeurs écrites."""
        d = self.cfg(1.0, 1.5, 2.25)["s/x"]
        self.assertEqual(d["cause"], "indéterminée")
        self.assertEqual((d["part_main"], d["part_miroir"], d["total"]), (0.5, 0.75, 1.25))

    def test_feuille_absente(self):
        d = co.deltas_avant_apres({"avant": {"s": {}}, "main_b5": {"s": {"bras": 1}}, "apres": {"s": {"bras": 1}}})
        self.assertEqual(d["s/bras"]["avant"], co.ABSENT)
        self.assertEqual(d["s/bras"]["cause"], "main")


class TestAvantApres(unittest.TestCase):
    def test_scenes_vivantes_rejouees_vertes(self):
        for p in VIVANTES:
            with self.subTest(p):
                _, err = co.controle_avant_apres(p, base(p), art(p))
                self.assertEqual(err, [])

    def test_rouge_avant_qui_ne_reproduit_pas(self):
        p = "fr3d/articulations/mesures_c4.json"
        a = art(p)
        s = sorted(a["avant_apres"]["deltas"])[0]
        faux = copy.deepcopy(a)
        faux["avant_apres"]["deltas"][s]["avant"] = "autre chose"
        _, err = co.controle_avant_apres(p, base(p), faux)
        self.assertTrue(any("ne reproduit pas" in e for e in err), err)

    def test_rouge_cause_fausse(self):
        p = "fr3d/articulations/mesures_c4.json"
        faux = copy.deepcopy(art(p))
        s = sorted(faux["avant_apres"]["deltas"])[0]
        faux["avant_apres"]["deltas"][s]["cause"] = "miroir"
        _, err = co.controle_avant_apres(p, base(p), faux)
        self.assertTrue(any("la règle donne" in e for e in err), err)

    def test_rouge_apres_different_du_publie(self):
        p = "fr3d/articulations/mesures_c4.json"
        faux = copy.deepcopy(art(p))
        faux["butees"]["C4_orteils"]["L"]["extension"]["par_cible"]["tronc_bras"]["cm"] += 0.01
        _, err = co.controle_avant_apres(p, base(p), faux)
        self.assertTrue(any("artefact publié" in e for e in err), err)

    def test_rouge_scene_non_rejouee(self):
        p = "fr3d/articulations/mesures_c4.json"
        _, err = co.controle_avant_apres(p, base(p), base(p))
        self.assertTrue(err)

    def test_rouge_ecart_non_declare(self):
        """Un chiffre de l'après déplacé sans passer par la table avant_apres : rouge à la ligne de base."""
        p = "fr3d/articulations/mesures_c4.json"
        faux = copy.deepcopy(art(p))
        faux["butees"]["C4_orteils"]["L"]["extension"]["distance_cm"] += 0.01
        mesures = {s: (d["avant"], d["apres"]) for s, d in faux["avant_apres"]["deltas"].items()}
        # la déclaration complète du build (ajouts de l'artefact, écarts déclarés, cadrages : passe du pied)
        r = co.ecarts_ligne_de_base(base(p), faux, co.AJOUTS + co.AJOUTS_PAR_ARTEFACT.get(p, ()),
                                    {**co.DELTAS_DECLARES.get(p, {}), **mesures}, co.CADRAGE)
        self.assertEqual([x[0] for x in r["non_declares"]], ["butees/C4_orteils/L/extension/distance_cm"])


class TestAsymetrie(unittest.TestCase):
    def test_modele_si_piece_centrale(self):
        a = {"ossature": {"droite": "miroir"},
             "epaule_rotation_interne": {"L": {"membre_tronc_cm": 0.42, "paire": "x.L / D13_chest"},
                                         "R": {"membre_tronc_cm": 0.43, "paire": "x.R / D13_chest"}}}
        asy = co.asymetrie_residuelle("fr3d/articulations/mesures_a1_a4.json", a)
        self.assertEqual([x["cause"] for x in asy], ["modèle"])

    def test_rouge_indeterminee_sans_piece_centrale(self):
        a = {"epaule_rotation_interne": {"L": {"membre_tronc_cm": 0.42, "paire": "x.L / y.L"},
                                         "R": {"membre_tronc_cm": 0.43, "paire": "x.R / y.R"}}}
        asy = co.asymetrie_residuelle("fr3d/articulations/mesures_a1_a4.json", a)
        self.assertEqual([x["cause"] for x in asy], ["indéterminée"])

    def test_fente_asymetrique_par_construction_non_comparee(self):
        a = art("fr3d/articulations/mesures_c1_c3.json")
        noms = [n for n, _, _ in co.paires_cotes("fr3d/articulations/mesures_c1_c3.json", a)]
        self.assertNotIn("poses_fonctionnelles/fente", noms)
        self.assertIn("poses_fonctionnelles/assise", noms)


class TestPoignetMain(unittest.TestCase):
    def test_b5_est_la_main(self):
        r = {"distances_cm": {"poignet_corps": 1.0, "main_corps": 1.2},
             "paires_les_plus_proches": {"poignet_corps": "FR2_sq_main_paume.L / D13_chest",
                                         "main_corps": "FR2_sq_main_paume.L / D13_chest"},
             "poignet_corps_par_cible": {k: {"cm": 1.0 + i, "paire": "p"} for i, k in enumerate(cp.CIBLES_POIGNET)}}
        self.assertEqual(cp.controle_poignet_corps(r, "L"), [])
        r2 = copy.deepcopy(r)
        r2["paires_les_plus_proches"]["poignet_corps"] = "D13_clavicle.L / D13_chest"
        self.assertTrue(cp.controle_poignet_corps(r2, "L"))


class TestDegagement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = co.lire_json(RACINE / cd.TABLE)

    def test_table_a_jour(self):
        self.assertEqual(self.t, co.normaliser(cd.construire_table(RACINE)))

    def test_table_conforme(self):
        """FR3DV2-29 passe 4 : la table est conforme hors les contacts attendus et documentés (le majeur à sa butée MCP,
        bras pendant ; fr3d.checks.main.CONTACTS_ATTENDUS, doc des limites § 14), qui y figurent exactement, G et D."""
        from fr3d.checks import main as cm
        attendues, autres = cm.separer_contacts_attendus(cd.controler(self.t, {}))
        self.assertEqual(autres, [])
        self.assertEqual(sorted(attendues), sorted(x for x in cm.lignes_contacts_attendus()
                                                   if x.endswith("(contact à une butée simple)")))

    def test_rouge_contact_non_declare(self):
        """Le filtre ne laisse passer que les lignes déclarées : un contact de l'annulaire à sa butée reste une erreur."""
        from fr3d.checks import main as cm
        t = copy.deepcopy(self.t)
        e = next(x for x in cd.entrees(t) if x["module"] == "B5_main" and x["cote"] == "L"
                 and x["mouvement"] == "annulaire_mcp_flexion")
        e["cm"] = -1.0
        _, autres = cm.separer_contacts_attendus(cd.controler(t, {}))
        self.assertTrue(any("annulaire_mcp_flexion" in x for x in autres))

    def test_index_module_cote_mouvement_paire(self):
        for e in cd.entrees(self.t):
            self.assertIs(self.t["table"][e["module"]][e["cote"]][e["mouvement"]][e["paire"]], e)

    def test_etendus_presents(self):
        for m in cd.ETENDUS:
            self.assertIn(m, self.t["table"], m)
        self.assertEqual(set(self.t["table"]["A1_lombaire"]), {"centre"})
        self.assertEqual(set(self.t["table"]["B2_epaule"]), {"L", "R"})

    def etendue(self):
        return next(e for e in cd.entrees(self.t) if e["module"] == "B4_poignet" and isinstance(e["temoins"], list))

    def test_rouge_temoin_sans_vecteur(self):
        t = copy.deepcopy(self.t)
        e = next(x for x in cd.entrees(t) if x["module"] == "B4_poignet" and isinstance(x["temoins"], list))
        e["temoins"][0]["normale_local"] = 1.0          # un nombre nu, pas un vecteur
        self.assertTrue(any("n'est pas un vecteur" in x for x in cd.controler(t, {})))

    def test_rouge_normale_non_unitaire(self):
        t = copy.deepcopy(self.t)
        e = next(x for x in cd.entrees(t) if x["module"] == "A1_lombaire" and isinstance(x["temoins"], list))
        e["temoins"][1]["normale_local"] = [0.0, 0.0, 2.0]
        self.assertTrue(any("non unitaire" in x for x in cd.controler(t, {})))

    def test_rouge_provisoire_et_incertitude_mal_marques(self):
        t = copy.deepcopy(self.t)
        e = next(x for x in cd.entrees(t) if x["provisoire"])
        e["provisoire"] = False
        f = next(x for x in cd.entrees(t) if x["incertitude_hanche"]["sous_incertitude"])
        f["incertitude_hanche"]["sous_incertitude"] = False
        err = cd.controler(t, {})
        self.assertTrue(any("provisoire mal marqué" in x for x in err), err)
        self.assertTrue(any("incertitude mal signalée" in x for x in err), err)

    def test_rouge_partage_compte_deux_fois(self):
        t = copy.deepcopy(self.t)
        e = next(cd.entrees(t))
        e["partage"]["par_coque_cm"] = e["cm"]
        self.assertTrue(any("partage" in x for x in cd.controler(t, {})))

    def test_rouge_course_reduite_a_la_butee(self):
        t = copy.deepcopy(self.t)
        e = next(x for x in cd.entrees(t) if x["module"] == "B2_epaule")
        e["course"] = {"angles_deg": [e["butee_deg"]], "cm": [e["cm"]]}
        self.assertTrue(any("course entière absente" in x for x in cd.controler(t, {})))

    def test_rouge_sans_pose_combinee(self):
        t = copy.deepcopy(self.t)
        for cote in t["table"]["B3_coude"].values():
            for mv in [m for m in cote if "+" in m]:
                del cote[mv]
        self.assertTrue(any("aucune pose combinée" in x for x in cd.controler(t, {})))

    def test_rouge_mouvement_sans_entree(self):
        self.assertTrue(cd.controler(self.t, {"B4_poignet": {"L": ["inexistant"]}}))

    def test_classe_par_le_chemin_d_os(self):
        self.assertEqual(cd.classe("C2_genou", "L", "D13_shin.L / D13_thigh.L", {}), ("intrinsèque", []))
        cl, cond = cd.classe("C1_hanche", "L", "D13_thigh.L / FR2_sq_main_index_p3.L", {"B2.L": "abduction 10.5°"})
        self.assertEqual(cl, "conditionnelle")
        self.assertIn({"articulation": "B2.L", "pose": "abduction 10.5°"}, cond)

    def test_nature(self):
        # axe Z par l'origine ; témoin mobile à 2 cm de l'axe, le fixe 0,5 cm plus loin (normale radiale) : le fixe est
        # l'extérieur ; s'il fait le tour de l'axe, la marge est radiale (un anneau) ; s'il ne couvre qu'un secteur, locale
        def e(cov_mobile, cov_fixe, n_axe=0.0):
            return {"cm": 0.5, "axe_repos": {"centre": [0, 0, 0], "direction": [0, 0, 1], "normale_sur_axe": n_axe},
                    "temoins": [{"point_local": [2.0, 0, 0], "normale_local": [1.0, 0, 0], "couverture_axe_deg": cov_mobile},
                                {"couverture_axe_deg": cov_fixe}]}
        self.assertEqual(cd.nature(e(40.0, 300.0)), "radiale")
        self.assertEqual(cd.nature(e(300.0, 40.0)), "locale")        # la pièce intérieure qui fait le tour ne compte pas
        self.assertEqual(cd.nature(e(40.0, 300.0, 0.9)), "locale")   # normale le long de l'axe : une face
        self.assertEqual(cd.nature({"temoins": cd.A_MESURER}), cd.A_MESURER)

    def test_provisoires_et_incertitude_comptes(self):
        r = cd.resume(self.t)
        self.assertGreater(r["provisoires"], 0)
        self.assertGreater(r["sous_incertitude"], 0)
        anciens = [e for e in cd.entrees(self.t) if e["module"] not in cd.ETENDUS]
        self.assertTrue(all(e["temoins"] == cd.A_MESURER for e in anciens))


if __name__ == "__main__":
    unittest.main()
