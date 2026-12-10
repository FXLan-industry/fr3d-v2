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
        """§ 1.3 : du bord du pont (−(0,63 + 0,28)) au bord des joues (+0,63), à la flèche des polygones près — la
        charnière dessinée (B5 sans échelle, § 15, et sans la charnière compacte, § 17)."""
        ch = B5.PARAMS.charniere
        chs = {c["nom"]: c for c in SC.toutes("L", replace(B5.PARAMS, echelles_charnieres=(),
                                                            charnieres_compactes=()))}
        for c in chs.values():
            self.assertAlmostEqual(c["xi_min"], -(ch.distance_pont + ch.rayon_pont), delta=0.005)
            self.assertAlmostEqual(c["xi_max"], ch.distance_pont, delta=0.005)
        self.assertEqual(SC.controle_tranches(list(self.chs.values())), [])

    def test_rayon_de_section_au_plan_de_l_axe(self):
        """§ 1.2 : au plan de l'axe, latéral = bout de l'axe (j1 + dépassement = 0,60) ; dans le plan de flexion, le
        tenon (0,30) ; en diagonale, les joues (≈ 0,78 à 45°)."""
        # la charnière du § 1.2 : sans congé (B5 de 3f93800) ; avec le congé maximal (§ 8), la diagonale tombe à 0,74
        # § 17 : l'IPD de l'index porte la charnière compacte (sans congé) ; le congé se lit sur l'IPP
        p = replace(B5.PARAMS, echelles_charnieres=())
        c = {x["nom"]: x for x in SC.toutes("L", replace(p, conges_joues=()))}["index_ipp"]
        h = SC.rayons_charniere(c, np.array([0.0]))[0]
        self.assertAlmostEqual(h[0], 0.60, places=6)
        self.assertAlmostEqual(h[18], 0.30, delta=0.002)
        self.assertGreater(h[9], 0.75)
        for n in ("index_ipp",):     # congé ; § 14.8 : plus de réduction dans les axes (bout d'axe à 0,60)
            h = SC.rayons_charniere({x["nom"]: x for x in SC.toutes("L", p)}[n], np.array([0.0]))[0]
            self.assertAlmostEqual(h[0], 0.60, places=6)
            self.assertLess(h[9], 0.75)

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
        base = replace(B5.PARAMS, echelles_charnieres=())     # le congé seul (§ 8), sans l'échelle du § 15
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
        """B5 porte exactement les rayons retenus au § 8.5 (artefact, `revision2.selection`) — sauf sur les charnières
        compactes (§ 17), qui n'ont pas de congé."""
        voulu = {n: s["conge_cm"] for n, s in ART["revision2"]["selection"].items()
                 if s["conge_cm"] > 0 and B5.PARAMS.compacte(n) is None}
        self.assertEqual({n for n, _ in B5.PARAMS.charnieres_compactes} & set(dict(B5.PARAMS.conges_joues)), set())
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


class TestReductionAbandonnee(unittest.TestCase):
    """§ 14.8 : la réduction dans les axes est une voie ABANDONNÉE — retirée de B5 (les quatre charnières reviennent à
    leurs cotes d'avant 3c04730), ses chiffres gardés, figés, dans l'artefact, et la règle qui les a produits relue."""

    def test_retiree_de_b5(self):
        self.assertFalse(hasattr(B5.PARAMS, "reductions_axes"))
        self.assertFalse(hasattr(B5.PARAMS, "reduction_axe"))
        self.assertFalse(hasattr(B5.PARAMS, "conge_effectif"))
        self.assertNotIn("reduction", B5.charniere.__code__.co_varnames)
        self.assertNotIn("reduction", B5.joue.__code__.co_varnames)

    def test_cotes_d_avant(self):
        """Les quatre charnières qui avaient été réduites ont la tranche et le bout d'axe de la charnière dessinée."""
        chs = {c["nom"]: c for c in SC.toutes("L", replace(B5.PARAMS, echelles_charnieres=()))}
        ch = B5.PARAMS.charniere
        for n in ("index_ipp", "majeur_ipp", "annulaire_ipp", "pouce_ip"):
            self.assertAlmostEqual(chs[n]["xi_max"], ch.distance_pont, delta=0.005, msg=n)
            h = SC.rayons_charniere(chs[n], SC.plans(chs[n]))
            self.assertAlmostEqual(np.nanmax(h[:, [0, 36]]), ch.j1 + ch.depassement_axe, places=6, msg=n)

    def test_regle(self):
        self.assertEqual(SC.reduction_depuis_limite_ronde([0.0544, 0.054]), 0.06)
        self.assertEqual(SC.reduction_depuis_limite_ronde([0.0368, 0.0388]), 0.04)
        self.assertEqual(SC.reduction_depuis_limite_ronde([0.05, 0.03]), 0.05)      # déjà au centième : pas de plus
        self.assertEqual(SC.reduction_depuis_limite_ronde([-0.02, -0.01]), 0.0)
        with self.assertRaises(ValueError):
            SC.reduction_depuis_limite_ronde([0.1, float("nan")])

    @unittest.skipIf(ART is None or "reduction_axes" not in (ART or {}), "réduction absente de l'artefact")
    def test_reduction_figee_relue(self):
        """Les chiffres de 3c04730 sont gardés, marqués voie abandonnée, et la règle les reproduit encore."""
        ra = ART["reduction_axes"]
        for k, v in SC.VOIE_ABANDONNEE_14.items():
            self.assertEqual(ra[k], v)
        sel = ra["selection"]
        for n, s in sel.items():
            self.assertEqual(s["reduction_cm"], SC.reduction_depuis_limite_ronde(list(s["limite_ronde_cm"].values())))
        self.assertEqual({n: s["reduction_cm"] for n, s in sel.items() if not s.get("non_appliquee")},
                         {"index_ipp": 0.06, "majeur_ipp": 0.04, "annulaire_ipp": 0.09, "pouce_ip": 0.05})
        self.assertTrue(sel["auriculaire_ipp"]["non_appliquee"])


class TestEchelle(unittest.TestCase):
    """§ 15 : la mise à l'échelle homothétique — la règle d'arrondi, ce que l'homothétie fait (centrée sur J), ce qui
    ne bouge pas (axe de flexion, longueurs, butées), le plancher ; et B5 porte les facteurs retenus par la mesure."""

    S = 0.8

    @classmethod
    def setUpClass(cls):
        cls.p1 = replace(B5.PARAMS, echelles_charnieres=())
        noms = [SC.nom_charniere(d, j) for d, j in SC.CHARNIERES]
        cls.ps = replace(B5.PARAMS, echelles_charnieres=tuple((n, cls.S) for n in noms))
        cls.a = {c["nom"]: c for c in SC.toutes("L", cls.p1)}
        cls.b = {c["nom"]: c for c in SC.toutes("L", cls.ps)}

    def test_regle_d_arrondi(self):
        self.assertEqual(SC.echelle_retenue(0.7469), 0.74)
        self.assertEqual(SC.echelle_retenue(0.75), 0.75)
        self.assertEqual(SC.echelle_retenue(0.999), 0.99)
        self.assertEqual(SC.echelle_retenue(1.0), 1.0)
        for x in (0.0, 1.2):
            with self.assertRaises(ValueError):
                SC.echelle_retenue(x)

    def test_homothetie_centree_sur_J(self):
        """Toutes les pièces de chaque charnière, ramenées par 1/s autour de J, retombent sur la charnière dessinée —
        l'homothétie du DESSIN (§ 15). § 18 : la règle du jeu minimal y fait UNE exception, l'alésage du tenon (jeu
        radial gardé à 0,03, pas 0,03·s) : sans elle (JEU_MINIMAL_CM neutralisé) l'homothétie est exacte ; avec elle,
        seuls les sommets de l'alésage diffèrent, de 0,03 − 0,03·s."""
        jm = B5.JEU_MINIMAL_CM
        B5.JEU_MINIMAL_CM = 0.0
        try:
            a = {c["nom"]: c for c in SC.toutes("L", self.p1)}
            b = {c["nom"]: c for c in SC.toutes("L", self.ps)}
        finally:
            B5.JEU_MINIMAL_CM = jm
        for n, A in a.items():
            B = b[n]
            np.testing.assert_allclose((B["triangles"] - B["J"]) / self.S, A["triangles"] - A["J"], atol=1e-12,
                                       err_msg=n)
            # avec la règle : seul l'alésage s'écarte de l'homothétie, et de la quantité attendue
            ecart = np.abs(self.b[n]["triangles"] - B["triangles"]).max()
            attendu = B5.JEU_MINIMAL_CM - 0.03 * self.S      # jeu radial dessiné 0,03 (B5 et compacte), × s
            self.assertLessEqual(ecart, attendu + 1e-12, n)

    def test_ce_qui_ne_bouge_pas(self):
        """J, k (l'axe de flexion), σ_J (les longueurs), les butées et l'angle des becs."""
        for n, A in self.a.items():
            B = self.b[n]
            np.testing.assert_allclose(A["J"], B["J"], atol=1e-12)
            np.testing.assert_allclose(A["k"], B["k"], atol=1e-12)
            np.testing.assert_allclose(A["a"], B["a"], atol=1e-12)
            self.assertAlmostEqual(A["sigma_J"], B["sigma_J"], places=12)
        ch = B5.PARAMS.charniere
        self.assertAlmostEqual(ch.a_l_echelle(0.6).angle_bec, ch.angle_bec, places=12)
        self.assertEqual(self.ps.butee_flexion, self.p1.butee_flexion)
        self.assertEqual(self.ps.butee_pouce, self.p1.butee_pouce)
        for d in B5.DOIGTS:
            self.assertEqual(B5.centres_doigt(d, self.ps), B5.centres_doigt(d, self.p1))

    def test_echelle_un_identique(self):
        q = replace(B5.PARAMS, echelles_charnieres=(("index_ipp", 1.0),))
        self.assertEqual([x.maillage.empreinte() for x in B5.pieces("L", q)],
                         [x.maillage.empreinte() for x in B5.pieces("L", self.p1)])
        self.assertIs(B5.PARAMS.charniere.a_l_echelle(1.0), B5.PARAMS.charniere)

    def test_plancher_et_phalange(self):
        ch = B5.PARAMS.charniere
        ep = B5.epaisseurs_pieces(ch, 1.0)
        self.assertEqual(min(ep, key=ep.get), "paroi_tenon")
        self.assertAlmostEqual(min(ep.values()), 0.17, places=12)
        # § 18 : l'alésage garde le jeu minimal (0,03 cm, pas 0,03·s) — la paroi du tenon vaut 0,20·s − 0,03 et touche
        # le plancher à s = 0,65 (0,588 avant le jeu minimal, § 15.1) ; les échelles posées (>= 0,74) restent au-dessus
        self.assertGreaterEqual(min(B5.epaisseurs_pieces(ch, 0.66).values()), B5.PLANCHER_EPAISSEUR_CM)
        self.assertLess(min(B5.epaisseurs_pieces(ch, 0.64).values()), B5.PLANCHER_EPAISSEUR_CM)
        for _, s in B5.PARAMS.echelles_charnieres:
            self.assertGreaterEqual(min(B5.epaisseurs_pieces(ch, s).values()), B5.PLANCHER_EPAISSEUR_CM)
        e = B5.controles_propres("L", replace(B5.PARAMS, echelles_charnieres=(("index_ipd", 0.58),)))
        self.assertTrue(any("sous le plancher" in x for x in e), e)
        e = B5.controles_propres("L", replace(B5.PARAMS, echelles_charnieres=(("index_ipp", 0.70),)))
        self.assertTrue(any("touche les joues" in x for x in e), e)      # p2 0,25 contre j0 · 0,70 = 0,245
        e = B5.controles_propres("L", replace(B5.PARAMS, echelles_charnieres=(("index_xxx", 0.9),)))
        self.assertTrue(any("inconnue" in x for x in e), e)
        self.assertEqual(B5.controles_propres("L"), [])
        self.assertEqual(B5.controles_propres("R"), [])

    def test_jeu_p2_joues_point_surveille(self):
        """§ 15.7 (point 4), réglé au § 18 : le jeu entre P2 et les joues aux IPP de l'index et de l'annulaire, MESURÉ
        sur les pièces (distance des maillages) — 0,009 cm à s = 0,74 sans retrait (l'échelle l'avait réduit), 0,030
        avec le méplat latéral de 0,021 cm sur P2 (§ 18.4), des deux côtés, les deux joues."""
        from fr3d.checks import distances as D
        from fr3d.checks import main as cm
        for d in ("index", "annulaire"):
            nom = f"{d}_ipp"
            self.assertEqual(B5.PARAMS.echelle_charniere(nom), 0.74)
            sans = tuple(x for x in B5.PARAMS.retraits_phalanges if not x[0].startswith(f"{nom}/"))
            for p, attendu in ((replace(B5.PARAMS, retraits_phalanges=sans), 0.009), (B5.PARAMS, 0.030)):
                for cote in ("L", "R"):
                    P = {q.nom: q.maillage for q in B5.pieces(cote, p)}
                    p2 = P[f"FR2_sq_main_{d}_p2.{cote}"]
                    for j in ("c", "r"):
                        jeu = D.distance_min(p2, P[f"FR2_sq_main_{nom}_joue_{j}.{cote}"], borne=0.5)[0]
                        self.assertAlmostEqual(jeu, attendu, delta=1e-6, msg=(nom, attendu, cote, j))
                        self.assertGreater(jeu, cm.PLANCHER_CM, (nom, cote, j))   # pas un contact (float32)

    @unittest.skipIf(ART is None or "echelle" not in (ART or {}), "échelle absente de l'artefact")
    def test_echelles_retenues(self):
        """B5 porte exactement les facteurs retenus par la mesure (s retenu = règle d'arrondi appliquée au s de la
        dichotomie, ou plus bas si la mesure l'a exigé ; tenue des deux côtés ; non appliqué sous le plancher)."""
        porte = dict(B5.PARAMS.echelles_charnieres)
        for fam, res in ART["echelle"].items():
            self.assertEqual(tuple(res["charnieres"]), SC.FAMILLES_ECHELLE[fam]["charnieres"])
            for n, x in res["charnieres"].items():
                s = x.get("s_retenu")
                lies = x.get("lies", [])
                if s is None or x.get("sous_le_plancher"):
                    self.assertNotIn(n, porte, n)
                    continue
                self.assertLessEqual(s, SC.echelle_retenue(x["s_dichotomie"]), n)
                for c in ("G", "D"):
                    self.assertLessEqual(x["apres"][c]["exces_cm"], 0.0, (n, c))
                if s == 1.0:
                    self.assertNotIn(n, porte)
                    continue
                self.assertEqual(porte.get(n), s, n)
                for l_ in lies:
                    self.assertEqual(porte.get(l_), s, l_)
                self.assertAlmostEqual(x["diametre_axe_cm"], 2 * B5.PARAMS.charniere.rayon_axe * s, places=4)


class TestCompacte(unittest.TestCase):
    """§ 16 : la charnière compacte (chape à axe traversant) — la règle du choix, ce que le dessin garde (axe de
    flexion, longueurs, butées), le plancher, les contrôles, des maillages fermés. Les tests portent sur la famille
    rendue compacte ici (`PC`), quel que soit l'état de B5."""

    NOMS = SC.FAMILLE_COMPACTE

    @classmethod
    def setUpClass(cls):
        fam = set(cls.NOMS)
        cls.PC = replace(B5.PARAMS, charnieres_compactes=tuple(sorted((n, True) for n in fam)),
                         conges_joues=tuple((k, v) for k, v in B5.PARAMS.conges_joues if k not in fam))
        cls.P0 = replace(B5.PARAMS, charnieres_compactes=())
        cls.a = {c["nom"]: c for c in SC.toutes("L", cls.P0)}
        cls.b = {c["nom"]: c for c in SC.toutes("L", cls.PC)}

    def test_regle_du_choix(self):
        def essai(lib, beta, E):
            return {"jeux": lib, "angle_pont_deg": beta, "exces": {"x": {"G": E, "D": E - 0.001}}}
        b5, un = (lib for lib, _ in SC.JEUX_COMPACTE)
        self.assertIsNone(SC.compacte_retenue([essai(b5, 0.0, 0.01), essai(un, 0.0, 0.002)]))
        # les jeux de B5 d'abord, même si le jeu unique donnerait plus de marge
        r = SC.compacte_retenue([essai(b5, 0.0, 0.01), essai(b5, 5.0, -0.001), essai(un, 5.0, -0.05)])
        self.assertEqual((r["jeux"], r["angle_pont_deg"]), (b5, 5.0))
        # la plus grande marge minimale ; à égalité, le plus petit angle
        r = SC.compacte_retenue([essai(un, 10.0, -0.02), essai(un, 20.0, -0.03), essai(un, 30.0, -0.03)])
        self.assertEqual((r["jeux"], r["angle_pont_deg"], r["marge_min_cm"]), (un, 20.0, 0.03))

    def test_ce_qui_ne_bouge_pas(self):
        """J, k, a (l'axe et le plan de flexion), σ_J (les longueurs) ; les centres des doigts ; les butées dessinées."""
        for n in self.NOMS:
            A, B = self.a[n], self.b[n]
            np.testing.assert_allclose(A["J"], B["J"], atol=1e-9, err_msg=n)
            np.testing.assert_allclose(A["k"], B["k"], atol=1e-9, err_msg=n)
            np.testing.assert_allclose(A["a"], B["a"], atol=1e-9, err_msg=n)
            self.assertAlmostEqual(A["sigma_J"], B["sigma_J"], places=9)
        for d in B5.DOIGTS:
            self.assertEqual(B5.centres_doigt(d, self.PC), B5.centres_doigt(d, self.P0))
        self.assertEqual(self.PC.butee_flexion, self.P0.butee_flexion)
        self.assertEqual(self.PC.butee_extension_deg, self.P0.butee_extension_deg)
        # les autres charnières, à l'identique
        autres = [x for x in B5.pieces("L", self.P0) if not any(f"_{n}_" in x.nom for n in self.NOMS)
                  and not any(x.nom.endswith(f"_{d}_{ph}.L") for d in ("index", "majeur", "annulaire", "auriculaire")
                              for ph in ("p1", "p2", "p3"))]
        pc = {x.nom: x.maillage.empreinte() for x in B5.pieces("L", self.PC)}
        for x in autres:
            self.assertEqual(pc[x.nom], x.maillage.empreinte(), x.nom)

    def test_butees_a_la_mesure(self):
        """Le bec bute sur le pont à la butée dessinée (mesure du build, une IPD et l'IPP de l'auriculaire, G et D)."""
        from fr3d.checks import main as cm
        for j, cible in (("auriculaire_ipd", 70.0), ("auriculaire_ipp", 100.0)):
            for cote in ("L", "R"):
                f = cm.mesurer_butee(j, "flexion", cote, self.PC)
                self.assertTrue(cible <= f["butee_deg"] <= cible + 1.0, (j, cote, f))
                self.assertEqual(f["contact"], [f"FR2_sq_main_{j}_bec_flexion.{cote} / FR2_sq_main_{j}_pont.{cote}"])
                x = cm.mesurer_butee(j, "extension", cote, self.PC)
                self.assertTrue(0.0 < x["butee_deg"] <= 1.0, (j, cote, x))
                self.assertEqual(x["contact"], [f"FR2_sq_main_{j}_bec_extension.{cote} / FR2_sq_main_{j}_pont.{cote}"])

    def test_plancher_et_controles(self):
        cc = B5.PARAMS.charniere_compacte
        ep = B5.epaisseurs_pieces(cc)
        self.assertAlmostEqual(min(ep.values()), B5.PLANCHER_EPAISSEUR_CM, places=12)
        self.assertGreaterEqual(min(ep.values()), B5.PLANCHER_EPAISSEUR_CM - 1e-12)
        self.assertEqual(B5.controles_propres("L", self.PC), [])
        self.assertEqual(B5.controles_propres("R", self.PC), [])
        for table, motif in (((("index_xxx", True),), "inconnue"), ((("index_ipd", 1),), "booléen")):
            e = B5.controles_propres("L", replace(self.PC, charnieres_compactes=table))
            self.assertTrue(any(motif in x for x in e), e)
        e = B5.controles_propres("L", replace(self.PC, conges_joues=self.PC.conges_joues + (("index_ipd", 0.05),)))
        self.assertTrue(any("congé" in x for x in e), e)
        e = B5.controles_propres("L", replace(self.PC, charniere_compacte=replace(cc, paroi_joue=0.09)))
        self.assertTrue(any("sous le plancher" in x for x in e), e)

    @unittest.skipIf(ART is None or "compacte" not in (ART or {}), "compacte absente de l'artefact")
    def test_compactes_retenues(self):
        """§ 17 : B5 porte la sélection de la mesure — la famille, les jeux et l'angle du pont retenus par la règle,
        relue sur les essais publiés ; l'essai retenu tient des deux côtés sur les cinq charnières."""
        res = ART["compacte"]
        self.assertEqual(tuple(res["famille"]), SC.FAMILLE_COMPACTE)
        sel = SC.compacte_retenue(res["essais"])
        self.assertEqual(sel, res["selection"])
        self.assertEqual(dict(B5.PARAMS.charnieres_compactes), {n: True for n in SC.FAMILLE_COMPACTE})
        cc = B5.PARAMS.charniere_compacte
        jeux = dict(SC.JEUX_COMPACTE)[sel["jeux"]]
        self.assertEqual({k: getattr(cc, k) for k in jeux}, jeux)
        self.assertEqual(cc.angle_pont_deg, sel["angle_pont_deg"])
        retenu = [x for x in res["essais"] if x["jeux"] == sel["jeux"] and x["angle_pont_deg"] == sel["angle_pont_deg"]]
        self.assertEqual(len(retenu), 1)
        for n in SC.FAMILLE_COMPACTE:
            for c in ("G", "D"):
                self.assertLessEqual(retenu[0]["exces"][n][c], 0.0, (n, c))
        self.assertAlmostEqual(retenu[0]["epaisseur_min_cm"], B5.PLANCHER_EPAISSEUR_CM, places=4)
        # les jeux de B5 ne tiennent à aucun angle (la règle est passée au jeu unique)
        b5 = SC.JEUX_COMPACTE[0][0]
        self.assertTrue(all(max(v for ch in x["exces"].values() for v in ch.values()) > 0
                            for x in res["essais"] if x["jeux"] == b5))

    def test_maillages_fermes_et_gauche_droite(self):
        for cote in ("L", "R"):
            for x in B5.pieces(cote, self.PC):
                if any(f"_{n}_" in x.nom for n in self.NOMS):
                    self.assertEqual(maillage.controler(x.maillage), [], x.nom)
        g = {x.nom[:-2]: x.maillage for x in B5.pieces("L", self.PC)}
        d = {x.nom[:-2]: x.maillage for x in B5.pieces("R", self.PC)}
        for n in g:
            self.assertEqual(g[n].miroir_x().empreinte(), d[n].empreinte(), n)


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
