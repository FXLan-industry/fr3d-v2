"""FR3DV2-30 : sections des charnières (docs/FR3DV2-30-sections-charnieres.md). Python pur : la charnière lue sur les
pièces montées, la géométrie plane, l'excès ; et l'artefact, s'il existe, relu contre sa propre règle."""
import json
import math
import unittest
from dataclasses import replace
from pathlib import Path

import numpy as np

from fr3d.articulations import b5_main as B5
from fr3d.checks import maillage
from fr3d.checks import sections_charnieres as SC
from fr3d.mesh.primitives import cylindre

RACINE = Path(__file__).resolve().parents[1]
CHEMIN = RACINE / "fr3d/articulations/sections_charnieres.json"
ART = json.loads(CHEMIN.read_text(encoding="utf-8")) if CHEMIN.is_file() else None


class TestGeometriePlane(unittest.TestCase):
    def test_carre(self):
        """Carré de côté 2 centré : premier et dernier impact, coin à √2."""
        sq = np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]], float)
        S = np.stack([sq, np.roll(sq, -1, axis=0)], axis=1)
        th = np.radians([0.0, 45.0, 90.0])
        r = SC.rayons_plan(S, np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), th, 5.0, premier=True)
        np.testing.assert_allclose(r, [1.0, math.sqrt(2), 1.0], atol=1e-12)
        c = SC.centroide_polygone(S, np.array([0.1, 0.2, 0.0]), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]))
        np.testing.assert_allclose(c, [0, 0, 0], atol=1e-12)

    def test_section_d_un_triangle(self):
        T = np.array([[[0, 0, -1], [1, 0, 1], [-1, 0, 1]]], float)
        S = SC.segments_section(T, np.zeros(3), np.array([0, 0, 1.0]))
        self.assertEqual(S.shape, (1, 2, 3))
        np.testing.assert_allclose(sorted(S[0][:, 0]), [-0.5, 0.5], atol=1e-12)


class TestOutilsRevision2(unittest.TestCase):
    """§§ 6.1 et 6.2 : distances entre sections, pose rigide, côté de l'impact."""

    def setUp(self):
        self.O, self.e1, self.e2 = np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])

    @staticmethod
    def carre(cx, cy, c):
        sq = np.array([[cx - c, cy - c, 0], [cx + c, cy - c, 0], [cx + c, cy + c, 0], [cx - c, cy + c, 0]], float)
        return np.stack([sq, np.roll(sq, -1, axis=0)], axis=1)

    def test_distance_sections(self):
        a, b = self.carre(0, 0, 1), self.carre(3.5, 0.2, 1)
        self.assertAlmostEqual(SC.distance_sections(a, b, self.O, self.e1, self.e2), 1.5, places=12)
        self.assertEqual(SC.distance_sections(a, self.carre(1.5, 0, 1), self.O, self.e1, self.e2), 0.0)
        self.assertEqual(SC.distance_sections(a, np.zeros((0, 2, 3)), self.O, self.e1, self.e2), math.inf)

    def test_distance_point_section(self):
        self.assertAlmostEqual(SC.distance_point_section(np.array([0.2, 0.5, 0]), self.carre(0, 0, 1), self.O,
                                                         self.e1, self.e2), 0.5, places=12)

    def test_premiers_impacts_indice(self):
        S = self.carre(0, 0, 1)
        r, j = SC.premiers_impacts(S, np.zeros(3), self.e1, self.e2, np.radians([0.0, 90.0]), 5.0)
        np.testing.assert_allclose(r, [1.0, 1.0])
        self.assertEqual(list(j), [1, 2])
        r, j = SC.premiers_impacts(S, np.zeros(3), self.e1, self.e2, np.radians([0.0]), 0.5)
        self.assertTrue(np.isnan(r[0]))
        self.assertEqual(j[0], -1)

    def test_poser_rigide(self):
        """La pose garde les rayons de section : h de la charnière posée, lu dans le repère de pose, = h dans B5."""
        ch = {c["nom"]: c for c in SC.toutes("L")}["index_ipp"]
        J2, a2, k2 = np.array([1.0, 2.0, 3.0]), np.array([0.0, 0.6, 0.8]), np.array([1.0, 0.0, 0.0])
        T2 = SC.poser(ch, J2, a2, k2)
        ch2 = dict(ch, triangles=T2, J=J2, a=a2, k=k2, e_w=np.cross(k2, a2))
        xi = np.array([-0.5, 0.0, 0.3])
        np.testing.assert_allclose(np.nan_to_num(SC.rayons_charniere(ch2, xi), nan=-1),
                                   np.nan_to_num(SC.rayons_charniere(ch, xi), nan=-1), atol=1e-9)

    def test_exces_e(self):
        e = np.array([[-np.inf, 0.1], [0.3, -0.2]])
        x = SC.exces_e(e, np.ones((2, 2)), np.full((2, 2), np.nan))
        self.assertAlmostEqual(x["exces_cm"], 0.3)
        self.assertEqual((x["plan"], x["direction"]), (1, 0))
        with self.assertRaises(ValueError):
            SC.exces_e(np.full((1, 1), -np.inf), np.ones((1, 1)), np.ones((1, 1)))


class TestCharniere(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.chs = {c["nom"]: c for c in SC.toutes("L")}

    def test_quatorze_charnieres(self):
        self.assertEqual(len(self.chs), 14)

    def test_tranche_lue_sur_les_pieces(self):
        """§ 1.3 : du bord du pont (−(0,63 + 0,28)) au bord des joues (+0,63 ; § 14 : 0,63 − la réduction dans les
        axes), à la flèche des polygones près."""
        ch = B5.PARAMS.charniere
        for c in self.chs.values():
            self.assertAlmostEqual(c["xi_min"], -(ch.distance_pont + ch.rayon_pont), delta=0.005)
            self.assertAlmostEqual(c["xi_max"], ch.distance_pont - B5.PARAMS.reduction_axe(c["nom"]), delta=0.005)
        self.assertEqual(SC.controle_tranches(list(self.chs.values())), [])

    def test_rayon_de_section_au_plan_de_l_axe(self):
        """§ 1.2 : au plan de l'axe, latéral = bout de l'axe (j1 + dépassement = 0,60) ; dans le plan de flexion, le
        tenon (0,30) ; en diagonale, les joues (≈ 0,78 à 45°)."""
        # la charnière du § 1.2 : sans congé (B5 de 3f93800) ; avec le congé maximal (§ 8), la diagonale tombe à 0,74
        c = {x["nom"]: x for x in SC.toutes("L", replace(B5.PARAMS, conges_joues=(), reductions_axes=()))}["index_ipp"]
        h = SC.rayons_charniere(c, np.array([0.0]))[0]
        self.assertAlmostEqual(h[0], 0.60, places=6)
        self.assertAlmostEqual(h[18], 0.30, delta=0.002)
        self.assertGreater(h[9], 0.75)
        h = SC.rayons_charniere(self.chs["index_ipd"], np.array([0.0]))[0]     # congé, pas de réduction
        self.assertAlmostEqual(h[0], 0.60, places=6)
        self.assertLess(h[9], 0.75)
        # § 14 : l'IPP de l'index, réduite dans les axes, a son bout d'axe à 0,60 − v
        h = SC.rayons_charniere(self.chs["index_ipp"], np.array([0.0]))[0]
        self.assertAlmostEqual(h[0], 0.60 - B5.PARAMS.reduction_axe("index_ipp"), places=6)

    def test_cote_droit_miroir(self):
        d = {c["nom"]: c for c in SC.toutes("R")}
        xi = np.array([-0.5, 0.0, 0.3])
        for n in ("index_ipp", "pouce_ip"):
            np.testing.assert_allclose(np.nan_to_num(SC.rayons_charniere(d[n], xi), nan=-1),
                                       np.nan_to_num(SC.rayons_charniere(self.chs[n], xi), nan=-1), atol=1e-9)

    def test_sigma_J(self):
        """§ 1.4 : σ_J = la somme des phalanges distales (pièces montées = longueurs de B5)."""
        L = B5.PARAMS.longueurs("index")
        self.assertAlmostEqual(self.chs["index_ipp"]["sigma_J"], L[2] + L[3], places=6)
        L = B5.PARAMS.longueurs("pouce")
        self.assertAlmostEqual(self.chs["pouce_mcp"]["sigma_J"], L[1] + L[2], places=6)


class TestConge(unittest.TestCase):
    """§ 8 : le congé de l'arête extérieure des joues — ce qui change (le coin diagonal) et ce qui ne bouge pas."""

    @classmethod
    def setUpClass(cls):
        base = replace(B5.PARAMS, reductions_axes=())        # le congé seul (§ 8), sans la réduction du § 14
        cls.p0 = replace(base, conges_joues=())
        cls.pmax = replace(base, conges_joues=tuple((SC.nom_charniere(d, j), B5.PARAMS.charniere.epaisseur_joue)
                                                    for d, j in SC.CHARNIERES))
        cls.av = {c["nom"]: c for c in SC.toutes("L", cls.p0)}
        cls.ap = {c["nom"]: c for c in SC.toutes("L", cls.pmax)}

    def test_sans_conge_identique(self):
        """conge = 0 : la joue est le cylindre d'avant, sommet pour sommet."""
        ch = B5.PARAMS.charniere
        for cote, (z0, z1) in ((1, (ch.j0, ch.j1)), (-1, (-ch.j1, -ch.j0))):
            self.assertEqual(B5.joue(ch, 0.0, cote, 32).empreinte(),
                             cylindre(ch.distance_pont, z0, z1, 32).empreinte())

    def test_joue_fermee(self):
        ch = B5.PARAMS.charniere
        for f in (0.05, 0.2):
            for cote in (1, -1):
                self.assertEqual(maillage.controler(B5.joue(ch, f, cote, 32)), [])

    def test_conge_maximal_borne(self):
        with self.assertRaises(ValueError):
            B5.joue(B5.PARAMS.charniere, 0.21, 1, 32)

    def test_invariants(self):
        """§ 8.3 : plan de flexion identique, rayon latéral 0,60, tranche inchangée ; le coin diagonal passe de 0,82 à
        ≤ 0,76 (quart de cercle au plus loin à |(0,35 ; 0,43)| + 0,20 = 0,754, à la flèche des polygones près)."""
        for nom in ("index_ipp", "pouce_ip", "majeur_mcp"):
            a, b = self.av[nom], self.ap[nom]
            self.assertAlmostEqual(a["xi_min"], b["xi_min"], places=9)
            self.assertAlmostEqual(a["xi_max"], b["xi_max"], places=9)
            xi = SC.plans(a)
            ha, hb = SC.rayons_charniere(a, xi), SC.rayons_charniere(b, xi)
            np.testing.assert_allclose(np.nan_to_num(ha[:, [18, 54]], nan=-1), np.nan_to_num(hb[:, [18, 54]], nan=-1),
                                       atol=1e-9)
            self.assertAlmostEqual(np.nanmax(hb[:, [0, 36]]), np.nanmax(ha[:, [0, 36]]), places=6)
            self.assertAlmostEqual(np.nanmax(hb[:, [0, 36]]), 0.60, places=3)
            self.assertGreater(np.nanmax(ha), 0.80)
            self.assertLess(np.nanmax(hb), 0.76)
        self.assertEqual(self.pmax.charniere, B5.Charniere())
        self.assertEqual(self.pmax.butee_flexion, B5.PARAMS.butee_flexion)
        self.assertEqual(self.pmax.butee_pouce, B5.PARAMS.butee_pouce)

    @unittest.skipIf(ART is None or "selection" not in (ART or {}).get("revision2", {}), "sélection absente")
    def test_conges_retenus(self):
        """B5 porte exactement les rayons retenus au § 8.5 (artefact, `revision2.selection`)."""
        voulu = {n: s["conge_cm"] for n, s in ART["revision2"]["selection"].items() if s["conge_cm"] > 0}
        self.assertEqual(dict(B5.PARAMS.conges_joues), voulu)
        self.assertTrue(ART["revision2"]["b5_porte_la_selection"])


class TestExces(unittest.TestCase):
    def test_exces_egale_rayon_plus_marge_moins_peau(self):
        h = np.array([[0.5, np.nan, 0.7]])
        s = np.array([[0.6, 0.1, 0.65]])
        x = SC.exces(h, s, 0.21)
        self.assertAlmostEqual(x["exces_cm"], 0.7 + 0.21 - 0.65)
        self.assertAlmostEqual(x["exces_cm"], x["rayon_cm"] + x["marge_cm"] - x["peau_cm"])
        self.assertFalse(x["tient"])

    def test_peau_manquante_refusee(self):
        """§ 1.6 : une charnière sans peau ne s'estime pas."""
        with self.assertRaises(ValueError):
            SC.exces(np.array([[0.5]]), np.array([[np.nan]]), 0.21)


@unittest.skipIf(ART is None, "artefact absent")
class TestArtefact(unittest.TestCase):
    def test_rien_n_est_modifie(self):
        self.assertEqual(ART["regle"]["marge_retenue_cm"], SC.MARGE_PASSE1_CM)
        self.assertEqual(B5.PARAMS.charniere, B5.Charniere())      # aucun rayon touché

    def test_marge_du_maillage(self):
        """§ 9 : la marge des §§ 6 à 8 est la règle appliquée à la médiane des arêtes de la main enregistrée (côté
        gauche), et c'est elle qui est dans chaque excès (rayon + marge − peau)."""
        mg = ART["revision2"]["marge"]
        med = mg["mediane_aretes_main_cm"]["G"]
        self.assertEqual(mg["marge_cm"], SC.marge_depuis_maillage([med]))
        self.assertEqual(ART["revision2"]["marge_cm"], mg["marge_cm"])
        self.assertEqual(mg["marge_cm"], 0.21)    # la valeur retenue par Pepper sur la silhouette de référence
        for cote in ("G", "D"):
            for nom, x in ART["revision2"][cote]["apres"].items():
                if x.get("statut") == "mesuree" and x.get("regle") == "§ 2":
                    self.assertAlmostEqual(x["rayon_cm"] + mg["marge_cm"] - x["peau_cm"], x["exces_cm"], delta=2e-4)

    def test_regle_de_marge(self):
        self.assertEqual(SC.marge_depuis_maillage([0.2, 0.2082, 0.3]), 0.21)
        with self.assertRaises(ValueError):
            SC.marge_depuis_maillage([])

    def test_seuil_orientation_pouce_retire(self):
        """§ 10 : pas de seuil d'orientation sur la section du pouce (section ronde) ; l'angle est une information."""
        self.assertIsNone(SC.SEUIL_ORIENTATION_SECTION_DEG["pouce"])
        for cote in ("G", "D"):
            for nom in ("pouce_mcp", "pouce_ip"):
                o = ART[cote]["charnieres"][nom]["orientation"]
                if "angle_axe_principal_radio_cubital_deg" in o:
                    self.assertIsNone(o["seuil_deg"])
                    self.assertTrue(o["controle"].startswith("information"))
        anomalies = json.dumps(ART.get("anomalies_rayons", []), ensure_ascii=False)
        self.assertNotIn("orientation", anomalies)

    def test_chaque_ligne_coherente(self):
        for cote in ("G", "D"):
            for nom, e in ART[cote]["charnieres"].items():
                if e["statut"] != "mesuree":
                    self.assertNotIn("par_marge", e, nom)
                    continue
                for m, x in e["par_marge"].items():
                    self.assertTrue(x["controle_rayon_plus_marge_moins_peau"], (cote, nom, m))
                    self.assertGreater(x["rayon_cm"], 0.0)
                    self.assertGreater(x["peau_cm"], 0.0)


class TestReductionAxes(unittest.TestCase):
    """§ 14 (point 2) : la réduction dans les axes des IPP et de l'IP du pouce — la règle, ce qui bouge, ce qui ne bouge
    pas."""

    @classmethod
    def setUpClass(cls):
        cls.av = {c["nom"]: c for c in SC.toutes("L", replace(B5.PARAMS, reductions_axes=()))}
        cls.ap = {c["nom"]: c for c in SC.toutes("L")}

    def test_regle(self):
        self.assertEqual(SC.reduction_depuis_limite_ronde([0.0544, 0.054]), 0.06)
        self.assertEqual(SC.reduction_depuis_limite_ronde([0.0368, 0.0388]), 0.04)
        self.assertEqual(SC.reduction_depuis_limite_ronde([0.05, 0.03]), 0.05)      # déjà au centième : pas de plus
        self.assertEqual(SC.reduction_depuis_limite_ronde([-0.02, -0.01]), 0.0)
        with self.assertRaises(ValueError):
            SC.reduction_depuis_limite_ronde([0.1, float("nan")])

    def test_seulement_ipp_et_ip_du_pouce(self):
        self.assertTrue(set(dict(B5.PARAMS.reductions_axes)) <= set(SC.CHARNIERES_REDUITES))
        self.assertEqual(B5.controles_propres("L"), [])

    def test_ce_qui_bouge(self):
        """Sur k : le bout de l'axe à 0,60 − v exactement ; la tranche se termine à 0,63 − v ; le congé reste le congé
        maximal (= l'épaisseur de joue restante)."""
        ch = B5.PARAMS.charniere
        for n, v in B5.PARAMS.reductions_axes:
            xi = SC.plans(self.av[n])
            ha, hb = SC.rayons_charniere(self.av[n], xi), SC.rayons_charniere(self.ap[n], xi)
            self.assertAlmostEqual(np.nanmax(ha[:, [0, 36]]) - np.nanmax(hb[:, [0, 36]]), v, places=6, msg=n)
            self.assertLess(np.nanmax(hb[:, [18, 54]]), np.nanmax(ha[:, [18, 54]]) - 1e-3, n)
            self.assertAlmostEqual(self.ap[n]["xi_max"], ch.distance_pont - v, delta=0.005)
            self.assertAlmostEqual(B5.PARAMS.conge_effectif(n), min(B5.PARAMS.conge_joue(n), ch.epaisseur_joue - v))

    def test_ce_qui_ne_bouge_pas(self):
        """Axe de flexion (J, k), pont (donc angle des becs, butées), tenon, longueurs : identiques ; les charnières non
        réduites sont identiques sommet pour sommet."""
        for n, a in self.av.items():
            b = self.ap[n]
            np.testing.assert_allclose(a["J"], b["J"], atol=1e-12)
            np.testing.assert_allclose(a["k"], b["k"], atol=1e-12)
            self.assertAlmostEqual(a["sigma_J"], b["sigma_J"], places=12)
            self.assertAlmostEqual(a["xi_min"], b["xi_min"], places=9)
            if B5.PARAMS.reduction_axe(n) == 0.0:
                np.testing.assert_array_equal(a["triangles"], b["triangles"])
        self.assertEqual(B5.PARAMS.charniere, B5.Charniere())
        self.assertEqual(B5.PARAMS.butee_flexion, (("mcp", 90.5), ("ipp", 100.5), ("ipd", 70.5)))
        self.assertEqual(B5.PARAMS.butee_pouce, (("pouce_mcp", 60.5), ("pouce_ip", 80.5)))

    def test_reduction_nulle_identique(self):
        ch = B5.PARAMS.charniere
        for f in (0.0, 0.2):
            for cote in (1, -1):
                self.assertEqual(B5.joue(ch, f, cote, 32, 0.0).empreinte(), B5.joue(ch, f, cote, 32).empreinte())
        with self.assertRaises(ValueError):
            B5.joue(ch, 0.2, 1, 32, 0.06)       # congé > épaisseur restante
        with self.assertRaises(ValueError):
            B5.joue(ch, 0.0, 1, 32, 0.20)       # la joue disparaîtrait

    @unittest.skipIf(ART is None or "reduction_axes" not in (ART or {}), "réduction absente de l'artefact")
    def test_reductions_retenues(self):
        """B5 porte exactement les valeurs de la règle appliquée aux limites rondes de l'artefact."""
        sel = ART["reduction_axes"]["selection"]
        for n, s in sel.items():
            self.assertEqual(s["reduction_cm"], SC.reduction_depuis_limite_ronde(list(s["limite_ronde_cm"].values())))
        voulu = {n: s["reduction_cm"] for n, s in sel.items() if s["reduction_cm"] > 0 and not s.get("non_appliquee")}
        self.assertEqual(dict(B5.PARAMS.reductions_axes), voulu)
        self.assertTrue(ART["reduction_axes"]["b5_porte_la_selection"])


@unittest.skipIf(ART is None or "station_mcp" not in (ART or {}), "station des MCP absente")
class TestStationMCP(unittest.TestCase):
    """§ 13 (point 1) : la station et l'axe des huit MCP, des deux côtés, pour chaque lecture ; mesure seule."""

    LONGS = ("index", "majeur", "annulaire", "auriculaire")
    LECTURES = ("base", "poignet_base", "p1", "p1_loin_ipp")

    def test_huit_mcp_quatre_lectures(self):
        st = ART["station_mcp"]
        self.assertEqual(set(st["lectures"]), set(self.LECTURES))
        for cote in ("G", "D"):
            self.assertEqual(set(st[cote]["mcp"]), set(self.LONGS))
            for f in self.LONGS:
                self.assertEqual(set(st[cote]["mcp"][f]), set(self.LECTURES))

    def test_p1_lisible_selon_l_etendue(self):
        """P1 est lisible si ses plans complets couvrent au moins ETENDUE_MIN_P1_CM ; sinon la MCP le dit et n'a pas
        de verdict dans cette lecture."""
        st = ART["station_mcp"]
        for cote in ("G", "D"):
            for f in self.LONGS:
                for lec in ("p1", "p1_loin_ipp"):
                    info = st[cote]["axes_p1"][f"{f}/{lec}"]
                    e = st[cote]["mcp"][f][lec]
                    if "cause" in info:
                        self.assertLess(info["etendue_cm"], SC.ETENDUE_MIN_P1_CM, (cote, f, lec))
                        self.assertEqual(e["statut"], "p1_non_lisible")
                    else:
                        self.assertGreaterEqual(info["etendue_cm"], SC.ETENDUE_MIN_P1_CM - 1e-4, (cote, f, lec))
                        self.assertIn("station_J", e)

    def test_ecart_g_d_relu(self):
        """L'écart G − D publié est celui des stations publiées (la peau droite est le miroir : même repère)."""
        st = ART["station_mcp"]
        for f in self.LONGS:
            for lec in self.LECTURES:
                x = st["ecart_G_D"][f][lec]
                if x is None:
                    continue
                d = np.linalg.norm(np.array(st["G"]["mcp"][f][lec]["station_J"]) -
                                   np.array(st["D"]["mcp"][f][lec]["station_J"]))
                self.assertAlmostEqual(d, x["station_J_G_moins_D_cm"], delta=3e-4)

    def test_aucune_section_ne_bouge(self):
        """Point 1 : aucun congé ni réduction des MCP (la mesure ne touche pas B5)."""
        for f in self.LONGS:
            self.assertEqual(B5.PARAMS.conge_joue(f"{f}_mcp"), ART["revision2"]["selection"][f"{f}_mcp"]["conge_cm"])


if __name__ == "__main__":
    unittest.main()
