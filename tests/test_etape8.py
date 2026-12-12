"""FR3DV2-4 étape 8, PR A : contrôles d'ossature montée, de symétrie miroir, de ligne de base et de vue des planches.
Chaque contrôle a son rouge : il échoue sur un artefact ou une planche fabriqués pour être faux, ou sur la ligne de
base 5c91e7a elle-même."""
import copy
import json
import unittest
from pathlib import Path

from fr3d.checks import ossature as co
from fr3d.render import vues
from fr3d.render.planches import VUES

RACINE = Path(__file__).resolve().parents[1]
BASE = RACINE / co.DOSSIER_LIGNE_DE_BASE
B5 = "fr3d/articulations/mesures_b5.json"


def base(p):
    """La copie à 5c91e7a (historique, voulue par les rouges « sur la ligne de base 5c91e7a elle-même »)."""
    return co.lire_json(BASE / p.replace("/", "__"))


def base_courante(p):
    """La copie à la ligne de base de l'artefact (b1ea430 pour mesures_b5.json depuis FR3DV2-26, 5c91e7a sinon)."""
    return co.lire_json(RACINE / co.copie_ligne_de_base(p))


class TestOssatureMontee(unittest.TestCase):
    def test_main_montee(self):
        self.assertEqual(co.main_montee(["D13_hand.L", "D13_thigh.L"]), "dummy13")
        self.assertEqual(co.main_montee(["FR2_sq_main_paume.L", "D13_thigh.L"]), "b5")
        self.assertEqual(co.main_montee(["D13_thigh.L"]), "aucune")
        with self.assertRaises(ValueError):
            co.main_montee(["FR2_sq_main_paume.L", "D13_hand.R"])

    def test_rouge_sur_les_artefacts_d_avant_5c91e7a(self):
        """Tous les artefacts tels qu'à 5c91e7a (copies de la ligne de base) n'ont pas le champ : rouge."""
        for p, att in co.SCENES.items():
            e = co.controle_ossature(p, base(p), att)
            self.assertTrue(any("ossature.main absent" in x for x in e), (p, e))

    def test_rouge_scene_rejouee_avec_l_ancienne_main(self):
        art = co.lire_json(RACINE / B5)
        faux = copy.deepcopy(art)
        faux["ossature"]["main"] = "dummy13"
        self.assertTrue(co.controle_ossature(B5, faux, co.SCENES[B5]))
        self.assertEqual(co.controle_ossature(B5, art, co.SCENES[B5]), [])

    def test_rouge_table_changee_scene_non_rejouee(self):
        """La PR B a passé les scènes vivantes à « b5 » / « miroir » : un artefact de la PR A (main de Dummy 13, copie),
        non rejoué, est rouge."""
        p = "fr3d/articulations/mesures_a1_a4.json"
        self.assertEqual((co.SCENES[p]["main"], co.SCENES[p]["droite"]), ("b5", "miroir"))
        pra = copy.deepcopy(co.lire_json(RACINE / p))
        pra["ossature"].update({"main": "dummy13", "droite": "copie"})
        e = co.controle_ossature(p, pra, co.SCENES[p])
        self.assertEqual(len(e), 2, e)

    def test_artefacts_actuels_conformes(self):
        for p, att in co.SCENES.items():
            self.assertEqual(co.controle_ossature(p, co.lire_json(RACINE / p), att), [], p)

    def test_geles(self):
        for p, sha in co.GELES.items():
            self.assertEqual(co.sha256(RACINE / p), sha, p)
            self.assertEqual(co.SCENES[p]["statut"], "historique")


class TestSymetrie(unittest.TestCase):
    def test_miroir_nom(self):
        self.assertEqual(co.miroir_nom("FR2_sq_main_a.L / D13_thigh.L"), "FR2_sq_main_a.R / D13_thigh.R")
        self.assertEqual(co.miroir_nom("FR2_os_main.R"), "FR2_os_main.L")
        self.assertEqual(co.miroir_nom("x.Lateral"), "x.Lateral")

    def test_tolerance_de_calcul(self):
        self.assertEqual(co.ecarts_symetrie({"a": 1.0}, {"a": 1.0001}), [])
        self.assertEqual(len(co.ecarts_symetrie({"a": 1.0}, {"a": 1.0003})), 1)
        self.assertEqual(len(co.ecarts_symetrie({"p": "x.L / y.L"}, {"p": "x.R / y.L"})), 1)
        self.assertEqual(co.ecarts_symetrie({"sol": {"z": 1}}, {"sol": {"z": 2}}), [])

    def test_rouge_annulaire_sur_la_ligne_de_base(self):
        """Le contrôle échoue sur mesures_b5.json de 5c91e7a : l'annulaire, 0,3594 cm à gauche, 0,2858 à droite."""
        _, err = co.controle_symetrie_b5(base(B5))
        # la section b3_scene_pivot n'existait pas à 5c91e7a (ajoutée par cette PR) : elle est absente, à part
        err = [e for e in err if not e.startswith("b3_scene_pivot")]
        self.assertEqual(len(err), 4, err)
        self.assertTrue(all("annulaire_mcp_flexion" in e for e in err), err)
        self.assertTrue(any("0.3594" in e and "0.2858" in e for e in err), err)

    def test_vert_apres_correctif(self):
        _, err = co.controle_symetrie_b5(co.lire_json(RACINE / B5))
        self.assertEqual(err, [])


class TestLigneDeBase(unittest.TestCase):
    def test_copies_integres(self):
        for sha in {co.LIGNE_DE_BASE, *co.LIGNES_DE_BASE.values(), *co.BASES_HISTORIQUES}:
            sums = co.sommes_ligne_de_base(RACINE, sha)
            self.assertTrue(sums, sha)
            for chemin, (h, nom) in sums.items():
                self.assertEqual(co.sha256(RACINE / "fr3d/ligne_de_base" / sha / nom), h, nom)
                self.assertIn(chemin, co.SCENES)

    def test_chaque_scene_a_sa_copie(self):
        for p in co.SCENES:
            self.assertIn(p, co.sommes_ligne_de_base(RACINE, co.ligne_de_base(p)), p)
            self.assertTrue((RACINE / co.copie_ligne_de_base(p)).is_file(), p)

    def test_base_b5_35fc4fd(self):
        """FR3DV2-26 : mesures_b5.json se comparait à b1ea430 ; FR3DV2-29 passe 2 (P1, auriculaire) : à 72ccf42 ;
        FR3DV2-30 révision 2 (congé des joues) : à 6ff8e2f ; FR3DV2-30 point 2 (réduction dans les axes) : à 3c04730 ;
        FR3DV2-30 mise à l'échelle des charnières : à 73a3f24 ; FR3DV2-30 charnière distale compacte : à b79bae5 ;
        FR3DV2-30 jeu minimal (§ 18) : à 0abc217 ; FR3DV2-27 § 16.6 (axes de Crisco) : à 15adb47 ; FR3DV2-27 § 18.1
        (partage 25 / 17°) : à a8803ad ; FR3DV2-27 § 28.7 (artefacts périmés : abduction 43°, paume en trois zones, MC5
        os de B5) : à c3d76d1 ; FR3DV2-27 clôture (CI : paramètres de B5 de la clôture) : à 35fc4fd, b1ea430, 72ccf42,
        6ff8e2f, 3c04730, 73a3f24, b79bae5, 0abc217, 15adb47, a8803ad et c3d76d1 restant des bases historiques
        contrôlées ; les autres artefacts à 5c91e7a."""
        self.assertEqual(co.ligne_de_base(B5), "35fc4fd")
        self.assertEqual(co.copie_ligne_de_base(B5), "fr3d/ligne_de_base/35fc4fd/fr3d__articulations__mesures_b5.json")
        for h in ("b1ea430", "72ccf42", "6ff8e2f", "3c04730", "73a3f24", "b79bae5", "0abc217", "15adb47", "a8803ad",
                  "c3d76d1"):
            self.assertIn(h, co.BASES_HISTORIQUES)
        for p in co.SCENES:
            if p != B5:
                self.assertEqual(co.ligne_de_base(p), co.LIGNE_DE_BASE, p)

    def test_annulaire_entre_les_deux_bases(self):
        """L'annulaire droit, déclaré contre 5c91e7a (PR A), est l'écart constaté entre les copies 5c91e7a et b1ea430 de
        B5 (la base où il est entré ; FR3DV2-29 a changé la base courante depuis)."""
        b1 = co.lire_json(RACINE / "fr3d/ligne_de_base" / co.BASE_ANNULAIRE_5C91E7A / B5.replace("/", "__"))
        fa, fb = dict(co._feuilles(base(B5))), dict(co._feuilles(b1))
        for s, (a, b) in co.DELTAS_DECLARES_5C91E7A[B5].items():
            c = tuple(s.split("/"))
            self.assertEqual((fa[c], fb[c]), (a, b), s)
        self.assertNotIn(B5, co.DELTAS_DECLARES)

    def test_rouge_b5_contre_l_ancienne_base(self):
        """Comparée à 5c91e7a, la scène des mains rejouée (CMC en selle) a des chiffres non déclarés : c'est la raison
        de la bascule ; le pouce, le repos main–cuisse et le poignet B4 en font partie."""
        r = co.ecarts_ligne_de_base(base(B5), co.lire_json(RACINE / B5), co.AJOUTS + co.AJOUTS_PAR_ARTEFACT.get(B5, ()),
                                    co.DELTAS_DECLARES_5C91E7A[B5], co.CADRAGE)
        nd = [x[0] for x in r["non_declares"]]
        self.assertIn("butees/B5_main/L/pouce_mcp_extension/distance_cm", nd)
        self.assertIn("repos/jeu_main_cuisse/L/apres_b5/cuisse_cm", nd)
        self.assertIn("poignet_b4/apres_b5/L/flexion/distances_cm/main_corps", nd)

    def test_rouge_b5_contre_b1ea430(self):
        """FR3DV2-29 passe 2 : comparée à b1ea430, la scène rejouée avec P1 et l'auriculaire a des chiffres non déclarés
        (la raison de la bascule à 72ccf42) : les dégagements à la cuisse des doigts longs en font partie."""
        b1 = co.lire_json(RACINE / "fr3d/ligne_de_base/b1ea430" / B5.replace("/", "__"))
        r = co.ecarts_ligne_de_base(b1, co.lire_json(RACINE / B5), co.AJOUTS + co.AJOUTS_PAR_ARTEFACT.get(B5, ()),
                                    {}, co.CADRAGE)
        nd = [x[0] for x in r["non_declares"]]
        self.assertIn("butees/B5_main/L/majeur_mcp_flexion/par_cible/corps/cm", nd)
        self.assertIn("butees/B5_main/L/auriculaire_mcp_flexion/par_cible/corps/cm", nd)

    def test_rouge_b5_contre_72ccf42(self):
        """FR3DV2-30 révision 2 : comparée à 72ccf42, la scène rejouée avec le congé des joues a des chiffres non déclarés
        (la raison de la bascule à 6ff8e2f) : le jeu main–cuisse au repos et le dégagement de l'IPD de l'auriculaire."""
        b0 = co.lire_json(RACINE / "fr3d/ligne_de_base/72ccf42" / B5.replace("/", "__"))
        r = co.ecarts_ligne_de_base(b0, co.lire_json(RACINE / B5), co.AJOUTS + co.AJOUTS_PAR_ARTEFACT.get(B5, ()),
                                    {}, co.CADRAGE)
        nd = [x[0] for x in r["non_declares"]]
        self.assertIn("repos/jeu_main_cuisse/L/apres_b5/cuisse_cm", nd)
        self.assertIn("butees/B5_main/L/auriculaire_ipd_flexion/distance_cm", nd)

    def test_rouge_b5_contre_6ff8e2f(self):
        """FR3DV2-30 point 2 : comparée à 6ff8e2f, la scène rejouée avec la réduction dans les axes a des chiffres non
        déclarés (la raison de la bascule à 3c04730) : le jeu main–cuisse au repos et le dégagement de l'IPP de l'index."""
        b0 = co.lire_json(RACINE / "fr3d/ligne_de_base/6ff8e2f" / B5.replace("/", "__"))
        r = co.ecarts_ligne_de_base(b0, co.lire_json(RACINE / B5), co.AJOUTS + co.AJOUTS_PAR_ARTEFACT.get(B5, ()),
                                    {}, co.CADRAGE)
        nd = [x[0] for x in r["non_declares"]]
        self.assertIn("repos/jeu_main_cuisse/L/apres_b5/cuisse_cm", nd)
        self.assertIn("butees/B5_main/L/index_ipp_flexion/distance_cm", nd)

    def test_rouge_b5_contre_3c04730(self):
        """FR3DV2-30 mise à l'échelle : comparée à 3c04730, la scène rejouée avec les échelles a des chiffres non
        déclarés (la raison de la bascule à 73a3f24) : le jeu main–cuisse au repos, le dégagement de l'IPP de l'index et
        de la MCP de l'auriculaire — et aucun angle de butée."""
        # comparée à la copie 73a3f24 (la scène de cette bascule) : la charnière compacte (b79bae5) a changé depuis la
        # lecture de dix butées, qui n'appartient pas à cette bascule-ci
        b0 = co.lire_json(RACINE / "fr3d/ligne_de_base/3c04730" / B5.replace("/", "__"))
        b1 = co.lire_json(RACINE / "fr3d/ligne_de_base/73a3f24" / B5.replace("/", "__"))
        r = co.ecarts_ligne_de_base(b0, b1, co.AJOUTS + co.AJOUTS_PAR_ARTEFACT.get(B5, ()), {}, co.CADRAGE)
        nd = [x[0] for x in r["non_declares"]]
        self.assertIn("repos/jeu_main_cuisse/L/apres_b5/cuisse_cm", nd)
        self.assertIn("butees/B5_main/L/index_ipp_flexion/distance_cm", nd)
        self.assertIn("butees/B5_main/L/auriculaire_mcp_flexion/distance_cm", nd)
        self.assertEqual([k for k in nd if k.endswith("butee_deg")], [])

    def test_rouge_b5_contre_73a3f24(self):
        """FR3DV2-30 charnière distale compacte : comparée à 73a3f24, la scène rejouée avec la compacte a des chiffres
        non déclarés (la raison de la bascule à b79bae5) : le dégagement des IPD, et des butées LUES — exactement les
        flexions des cinq charnières de la famille, des deux côtés (70,688 -> 70,5°, 100,688 -> 100,5°), aucune autre."""
        # comparée à la copie b79bae5 (la scène de cette bascule) : le jeu minimal (0abc217) a changé des dégagements
        # depuis, qui n'appartiennent pas à cette bascule-ci
        b0 = co.lire_json(RACINE / "fr3d/ligne_de_base/73a3f24" / B5.replace("/", "__"))
        b1 = co.lire_json(RACINE / "fr3d/ligne_de_base/b79bae5" / B5.replace("/", "__"))
        r = co.ecarts_ligne_de_base(b0, b1, co.AJOUTS + co.AJOUTS_PAR_ARTEFACT.get(B5, ()), {}, co.CADRAGE)
        nd = {x[0]: x[1:] for x in r["non_declares"]}
        self.assertIn("butees/B5_main/L/index_ipd_flexion/distance_cm", nd)
        famille = ("index_ipd", "majeur_ipd", "annulaire_ipd", "auriculaire_ipd", "auriculaire_ipp")
        lues = {k: v for k, v in nd.items() if k.startswith("butees/B5_main/") and k.endswith("/butee_deg")}
        self.assertEqual(set(lues), {f"butees/B5_main/{c}/{j}_flexion/butee_deg" for c in "LR" for j in famille})
        for k, (a, b) in lues.items():
            self.assertEqual((a, b), (100.688, 100.5) if "_ipp_" in k else (70.688, 70.5), k)

    def test_rouge_b5_contre_b79bae5(self):
        """FR3DV2-30 jeu minimal (§ 18) : comparée à b79bae5, la scène rejouée avec les retraits a des chiffres non
        déclarés (la raison de la bascule à 0abc217) : le dégagement P2 / P1 de l'IPP de l'auriculaire en flexion
        (0,0081 -> 0,03, des deux côtés) — et AUCUN angle de butée."""
        b0 = co.lire_json(RACINE / "fr3d/ligne_de_base/b79bae5" / B5.replace("/", "__"))
        # comparée à la copie 0abc217 (la scène de cette bascule) : les axes de Crisco (15adb47) ont changé la pince depuis
        b1 = co.lire_json(RACINE / "fr3d/ligne_de_base/0abc217" / B5.replace("/", "__"))
        r = co.ecarts_ligne_de_base(b0, b1, co.AJOUTS + co.AJOUTS_PAR_ARTEFACT.get(B5, ()), {}, co.CADRAGE)
        nd = {x[0]: x[1:] for x in r["non_declares"]}
        for c in "LR":
            a, b = nd[f"butees/B5_main/{c}/auriculaire_ipp_flexion/segment_cm"]
            self.assertAlmostEqual(a, 0.0081, places=4)
            self.assertAlmostEqual(b, 0.03, places=4)
        self.assertEqual([k for k in nd if k.endswith("butee_deg")], [])

    def test_rouge_b5_contre_0abc217(self):
        """FR3DV2-27 § 16.6 (axes de Crisco) : comparée à 0abc217, la scène rejouée a des chiffres non déclarés (la
        raison de la bascule à 15adb47) : les paramètres de B5 et la pose de pince SEULEMENT — aucune butée, aucun
        dégagement, aucun jeu ; la flexion de CMC de la pince 16,123 -> 8,413°."""
        b0 = co.lire_json(RACINE / "fr3d/ligne_de_base/0abc217" / B5.replace("/", "__"))
        # comparée à la copie 15adb47 (la scène de cette bascule) : le partage 25 / 17 (a8803ad) a changé la pince depuis
        b1 = co.lire_json(RACINE / "fr3d/ligne_de_base/15adb47" / B5.replace("/", "__"))
        r = co.ecarts_ligne_de_base(b0, b1, co.AJOUTS + co.AJOUTS_PAR_ARTEFACT.get(B5, ()), {}, co.CADRAGE)
        nd = {x[0]: x[1:] for x in r["non_declares"]}
        self.assertTrue(nd)
        self.assertEqual([k for k in nd if not k.startswith(("parametres/B5/", "pince/", "poses/pince/"))], [])
        self.assertEqual(nd["pince/L/cmc_flexion_deg"], (16.123, 8.413))

    def test_rouge_b5_contre_15adb47(self):
        """FR3DV2-27 § 18.1 (partage 25 / 17°) : comparée à 15adb47, la scène rejouée a des chiffres non déclarés (la
        raison de la bascule à a8803ad) : les butées de CMC du pouce et la pose de pince SEULEMENT — aucune butée de
        charnière, aucun dégagement, aucun jeu ; l'abduction de CMC de la pince 22 -> 20°."""
        b0 = co.lire_json(RACINE / "fr3d/ligne_de_base/15adb47" / B5.replace("/", "__"))
        # comparée à la copie a8803ad (la scène de cette bascule) : § 28.7 (c3d76d1) a changé la pince et d'autres
        # feuilles depuis, qui n'appartiennent pas à cette bascule-ci
        b1 = co.lire_json(RACINE / "fr3d/ligne_de_base/a8803ad" / B5.replace("/", "__"))
        r = co.ecarts_ligne_de_base(b0, b1, co.AJOUTS + co.AJOUTS_PAR_ARTEFACT.get(B5, ()), {}, co.CADRAGE)
        nd = {x[0]: x[1:] for x in r["non_declares"]}
        self.assertEqual([k for k in nd if not k.startswith(("parametres/B5/butees_cmc", "pince/", "poses/pince/"))],
                         [])
        self.assertEqual(nd["pince/L/cmc_abduction_deg"], (22.0, 20.0))
        self.assertEqual(nd["pince/R/cmc_abduction_deg"], (22.0, 20.0))

    def test_rouge_b5_contre_a8803ad(self):
        """FR3DV2-27 § 28.7 (artefacts périmés) : comparée à a8803ad, la scène rejouée a des chiffres non déclarés (la
        raison de la bascule à c3d76d1), chacun avec sa cause — paramètres de B5 (b6c5aeb, c4d68b8, c46c06b), exclusions
        15 -> 16 (c46c06b), pince du solveur (b6c5aeb), pièces de paume nouvelles dans la comparaison, les cadres et le
        nom d'une paire du poignet (c4d68b8), et UNE mesure : la cible « main » de la flexion MCP de l'annulaire,
        1,1945 -> 1,0167 cm (c46c06b : la joue de la MCP 5 sur auriculaire_mc n'est plus exclue). AUCUN angle de butée,
        aucun dégagement, aucune autre distance."""
        b0 = co.lire_json(RACINE / "fr3d/ligne_de_base/a8803ad" / B5.replace("/", "__"))
        # comparée à la copie c3d76d1 (la scène de cette bascule) : la clôture (35fc4fd) a changé la pince, le pouce et
        # des jeux depuis, qui n'appartiennent pas à cette bascule-ci
        b1 = co.lire_json(RACINE / "fr3d/ligne_de_base/c3d76d1" / B5.replace("/", "__"))
        r = co.ecarts_ligne_de_base(b0, b1, co.AJOUTS + co.AJOUTS_PAR_ARTEFACT.get(B5, ()), {}, co.CADRAGE)
        nd = {x[0]: x[1:] for x in r["non_declares"]}
        attendus = ("parametres/B5/", "exclusions/", "pince/", "poses/pince/", "comparaison/b5/objets/",
                    "cameras/", "poignet_b4/apres_b5/L/inclinaison_cubitale/paires_les_plus_proches/main_corps",
                    "poignet_b4/apres_b5/R/inclinaison_cubitale/paires_les_plus_proches/main_corps",
                    "butees/B5_main/L/annulaire_mcp_flexion/par_cible/main/",
                    "butees/B5_main/R/annulaire_mcp_flexion/par_cible/main/")
        self.assertEqual([k for k in nd if not k.startswith(attendus)], [])
        self.assertEqual([k for k in nd if k.startswith(("degagement/", "butees_modules_deg/", "repos/", "poing/"))
                          or k.endswith(("butee_deg", "distance_cm"))], [])
        for c in "LR":
            self.assertEqual(nd[f"butees/B5_main/{c}/annulaire_mcp_flexion/par_cible/main/cm"], (1.1945, 1.0167))
            self.assertEqual(nd[f"pince/{c}/cmc_abduction_deg"], (20.0, 38.0))
        self.assertEqual(len(nd), 135)

    def test_rouge_b5_contre_c3d76d1(self):
        """FR3DV2-27 clôture (CI « build-sans-blender ») : comparée à c3d76d1, la scène rejouée a des chiffres non
        déclarés (la raison de la bascule à 35fc4fd), tous causés par les 6 paramètres de B5 changés : les paramètres,
        la pince, les dégagements MCP / IP du pouce (butees/ et degagement/), deux caméras, le poignet B4 en flexion
        (main / corps 14,9758 -> 15,4153 cm) et le jeu main–cuisse au repos (5,1487 -> 5,1991 cm). AUCUN angle de
        butée, aucun dégagement d'un doigt long."""
        b0 = co.lire_json(RACINE / "fr3d/ligne_de_base/c3d76d1" / B5.replace("/", "__"))
        r = co.ecarts_ligne_de_base(b0, co.lire_json(RACINE / B5), co.AJOUTS + co.AJOUTS_PAR_ARTEFACT.get(B5, ()),
                                    {}, co.CADRAGE)
        nd = {x[0]: x[1:] for x in r["non_declares"]}
        pouce = tuple(f"{s}/B5_main/{c}/pouce_{j}_" for s in ("butees", "degagement") for c in "LR" for j in ("mcp", "ip"))
        attendus = ("parametres/B5/", "pince/", "poses/pince/", "cameras/") + pouce + tuple(
            f"{x}/{c}/" for c in "LR" for x in ("poignet_b4/apres_b5", "repos/jeu_main_cuisse"))
        self.assertEqual([k for k in nd if not k.startswith(attendus)], [])
        self.assertEqual([k for k in nd if k.endswith("butee_deg")], [])
        self.assertEqual(len([k for k in nd if k.startswith("parametres/B5/")]), 6)
        for c in "LR":
            self.assertEqual(nd[f"poignet_b4/apres_b5/{c}/flexion/distances_cm/main_corps"], (14.9758, 15.4153))
            self.assertEqual(nd[f"repos/jeu_main_cuisse/{c}/apres_b5/cuisse_cm"], (5.1487, 5.1991))
        self.assertEqual(len(nd), 90)

    def test_rouge_chiffre_non_declare(self):
        art = co.lire_json(RACINE / B5)
        faux = copy.deepcopy(art)
        faux["butees"]["B5_main"]["L"]["majeur_mcp_flexion"]["distance_cm"] += 0.01
        # la déclaration complète du build (ajouts de l'artefact, cadrages : passe du pied) : seul le chiffre faussé reste
        r = co.ecarts_ligne_de_base(base_courante(B5), faux, co.AJOUTS + co.AJOUTS_PAR_ARTEFACT.get(B5, ()),
                                    co.DELTAS_DECLARES.get(B5, {}), co.CADRAGE)
        self.assertEqual([x[0] for x in r["non_declares"]], ["butees/B5_main/L/majeur_mcp_flexion/distance_cm"])

    def test_rien_ne_bouge_sans_declaration(self):
        """PR A : seul l'annulaire ; PR B : en plus, les écarts mesurés avant / après dans la même scène (avant_apres) ;
        FR3DV2-26 : chaque artefact contre SA ligne de base (b1ea430 pour B5)."""
        for p in co.SCENES:
            art = co.lire_json(RACINE / p)
            mesures = {s: (d["avant"], d["apres"]) for s, d in art.get("avant_apres", {}).get("deltas", {}).items()
                       if d["avant"] != d["apres"]}
            r = co.ecarts_ligne_de_base(base_courante(p), art, co.AJOUTS + co.AJOUTS_PAR_ARTEFACT.get(p, ()),
                                        {**co.DELTAS_DECLARES.get(p, {}), **mesures},
                                        co.CADRAGE if p not in co.GELES else ())
            self.assertEqual(r["non_declares"], [], p)
            self.assertEqual(len(r["declares"]), len(co.DELTAS_DECLARES.get(p, {})) + len(mesures), p)


class TestVues(unittest.TestCase):
    def test_mesure_des_quatre_vues(self):
        m = {v: vues.mesurer(vues.rotation_camera(d)) for v, d in VUES.items()}
        self.assertEqual((m["face"]["vue"], m["face"]["gauche_du_personnage_dans_l_image"]), ("face", "à droite"))
        self.assertEqual((m["dos"]["vue"], m["dos"]["gauche_du_personnage_dans_l_image"]), ("dos", "à gauche"))
        self.assertEqual((m["profil"]["vue"], m["profil"]["cote"]), ("profil", "gauche"))
        self.assertEqual((m["trois-quarts"]["vue"], m["trois-quarts"]["cote"]), ("trois-quarts", "avant gauche"))
        self.assertAlmostEqual(m["trois-quarts"]["azimut_deg"], 45.0)

    def test_textes(self):
        self.assertEqual(vues.vues_citees("les bouts à 0,05 cm, face à face"), [])
        self.assertEqual(vues.vues_citees("Vue de face ; ossature nue"), ["face"])
        self.assertEqual(vues.vues_citees("de profil, côté gauche"), ["profil"])
        self.assertEqual(vues.cote_cite("Vue de trois-quarts (avant gauche)"), "gauche")

    def _planche(self, vue_cam, **kw):
        p = {"fichier": "face-max-poing.png", "vue": "face", "legende": "poing carré"}
        p.update(kw)
        return vues.controler_planche("X", p, {"objet": "cam", "source": "test", "matrice":
                                               vues.rotation_camera(VUES[vue_cam])}, kw.get("page"))

    def test_rouge_camera_de_dos_legende_de_face(self):
        _, e = self._planche("dos")
        self.assertTrue(any("vue mesurée « dos »" in x for x in e), e)
        _, e = self._planche("face")
        self.assertEqual(e, [])

    def test_rouge_legende_qui_cite_une_autre_vue(self):
        _, e = self._planche("face", legende="de profil, le poing")
        self.assertTrue(e)
        page = {"textes": [{"texte": "Vue de dos ; ossature"}], "traits": []}
        _, e = self._planche("face", page=page)
        self.assertTrue(e)

    def test_rouge_etiquettes_g_d_inversees(self):
        page = {"textes": [], "traits": [{"texte": "G poing", "centre": [500, 0]}, {"texte": "D poing", "centre": [900, 0]}]}
        _, e = self._planche("face", page=page)
        self.assertTrue(any("G à gauche de D" in x for x in e), e)

    def test_lire_rendus_yaml(self):
        y = vues.lire_rendus_yaml((RACINE / "content/rendus/FR3DV2-4-passe-8/rendus.yaml").read_text(encoding="utf-8"))
        self.assertEqual(y["passe"], "8")
        self.assertEqual(len(y["planches"]), 7)
        self.assertTrue(all({"fichier", "vue", "legende"} <= set(p) for p in y["planches"]))

    def test_toutes_les_planches_publiees(self):
        lignes, err, n = vues.controler(RACINE)
        self.assertEqual(err, [])
        pngs = sum(1 for d in (RACINE / "content/rendus").iterdir() for f in d.glob("*.png"))
        self.assertEqual(n["planches"], pngs)

    def test_poing_tranche_par_la_mesure(self):
        lignes, _, _ = vues.controler(RACINE)
        poing = [x for x in lignes if "face-max-poing.png" in x]
        self.assertEqual(len(poing), 1)
        self.assertIn("vue mesurée face", poing[0])
        self.assertIn("relevée", poing[0])
        self.assertIn("G à droite de D", poing[0])


if __name__ == "__main__":
    unittest.main()
