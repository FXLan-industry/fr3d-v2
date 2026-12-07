"""FR3DV2-15 : catalogue ossature/coques, chaîne de la figurine, outils de mesure, table du document."""
import json
import math
import random
import unittest
from pathlib import Path

from fr3d.exploration import dummy13 as d
from fr3d.exploration import silhouette as s

RACINE = Path(__file__).resolve().parents[1]
MESURES = RACINE / "fr3d/exploration/mesures_silhouette.json"
DOC = RACINE / "docs/EXPLORATION-DUMMY13.md"


class TestCatalogue(unittest.TestCase):
    def test_chaque_cle_est_ossature_ou_coque(self):
        for cle, (classe, paquet) in d.CATALOGUE.items():
            with self.subTest(cle):
                self.assertIn(classe, (d.OSSATURE, d.COQUE))
                self.assertIn(paquet, d.SOURCES)
                self.assertTrue(cle.startswith(paquet + "/"))

    def test_inclassable_echoue(self):
        # pas de classement approché : casse, suffixe Blender, pièce hors catalogue -> erreur
        for cle in ("dummy13/adapter-stand", "dummy13/armor-head.001", "dummy13/Frame-Hips", "frame-hips",
                    "lady13/Lady 13", "lady13/Frame"):
            with self.subTest(cle), self.assertRaises(d.ObjetInclassable):
                d.classer(cle)

    def test_trier_liste_toutes_les_inconnues(self):
        with self.assertRaises(d.ObjetInclassable) as ctx:
            d.trier(["dummy13/frame-hips", "x/y", "dummy13/armor-head", "z/w"])
        self.assertIn("x/y", str(ctx.exception))
        self.assertIn("z/w", str(ctx.exception))

    def test_trier(self):
        oss, coq = d.trier(["dummy13/armor-head", "dummy13/frame-hips", "torse_feminin/armor-outer-chest-female"])
        self.assertEqual(oss, ["dummy13/frame-hips"])
        self.assertEqual(coq, ["dummy13/armor-head", "torse_feminin/armor-outer-chest-female"])

    def test_chemins_source(self):
        self.assertEqual(d.chemin_source("dummy13/frame-hips"), "dummy-13-version-10/Individual parts - frame/frame-hips.stl")
        self.assertEqual(d.chemin_source("dummy13/armor-head"), "dummy-13-version-10/Individual parts - armor/armor-head.stl")
        with self.assertRaises(ValueError):
            d.chemin_source("lady13/F_Chest")

    def test_toutes_les_pieces_montees_sont_de_l_ossature(self):
        for torse in d.TORSES:
            for p in d.placements(torse):
                with self.subTest((torse, p.instance)):
                    self.assertEqual(d.classer(p.cle), d.OSSATURE)

    def test_lady13_est_sous_share_alike(self):
        self.assertEqual(d.SOURCES["lady13"]["licence"], "CC BY-SA 4.0")
        self.assertEqual(d.SOURCES["dummy13"]["licence"], "CC BY 4.0")


class TestChaine(unittest.TestCase):
    def test_liaisons_fermees(self):
        for torse in d.TORSES:
            with self.subTest(torse):
                self.assertEqual(d.controler_assemblage(torse), [])

    def test_hauteurs(self):
        self.assertAlmostEqual(d.figurine("torse_feminin").hauteur, 13.54)
        self.assertAlmostEqual(d.figurine("dummy13").hauteur, 13.49)
        self.assertAlmostEqual(d.figurine("lady13").hauteur, 13.49)

    def test_chaine_montante(self):
        r = d.figurine().reperes
        ordre = ("cheville", "genou_bas", "genou_haut", "hanche", "taille", "torse", "epaule", "cou", "tete", "sommet")
        zs = [r[k][2] for k in ordre]
        self.assertEqual(zs, sorted(zs))
        self.assertLess(r["poignet"][2], r["coude_bas"][2])
        self.assertLess(r["coude_haut"][2], r["epaule"][2])

    def test_symetrie(self):
        P = {p.instance: p for p in d.placements()}
        for nom, p in P.items():
            if nom.endswith(".L"):
                q = P[nom[:-2] + ".R"]
                self.assertAlmostEqual(p.monde[0], -q.monde[0])
                self.assertEqual(p.monde[1:], q.monde[1:])

    def test_une_inconnue_ne_se_monte_pas(self):
        with self.assertRaises(ValueError):
            d.figurine("inconnu")


class TestOutilsDeMesure(unittest.TestCase):
    def test_grappes(self):
        pts = [(x, 0.0, 0.0) for x in (-10.0, -9.5, -9.0, 0.0, 0.5, 9.0)]
        g = s.grappes_x(pts)
        self.assertEqual([len(c) for c in g], [3, 2, 1])

    def test_perimetre_carre_invariant_a_l_ordre(self):
        pts = [(x, y, 0.0) for x in (0.0, 5.0, 10.0) for y in (0.0, 5.0, 10.0)]
        self.assertAlmostEqual(s.perimetre_convexe(pts), 40.0)
        rng = random.Random(4)
        for _ in range(5):
            rng.shuffle(pts)
            self.assertAlmostEqual(s.perimetre_convexe(pts), 40.0)

    def test_perimetre_cercle(self):
        pts = [(10 * math.cos(t / 100 * 2 * math.pi), 10 * math.sin(t / 100 * 2 * math.pi), 0.0) for t in range(100)]
        self.assertAlmostEqual(s.perimetre_convexe(pts), 2 * math.pi * 10, delta=0.05)

    def test_cassure(self):
        prof = {z / 4: (0.0 if z / 4 < 30 else 0.5 * (z / 4 - 30)) for z in range(0, 240)}
        self.assertAlmostEqual(s.cassure(prof, 0, 60), 30.0, delta=0.25)

    def test_maxima_locaux(self):
        prof = {float(z): -abs(z - 7) for z in range(15)}
        self.assertEqual(s.maxima_locaux(prof, 0, 14), [7.0])

    def test_largeur_corps_ignore_les_mains(self):
        torse = [(x / 2, 0.0, 0.0) for x in range(-20, 21)]
        mains = [(25.0, 0.0, 0.0), (-25.0, 0.0, 0.0)]
        self.assertAlmostEqual(s.largeur_corps(torse + mains), 20.0)
        jambes = [(x / 2, 0.0, 0.0) for x in range(2, 21)] + [(-x / 2, 0.0, 0.0) for x in range(2, 21)]
        self.assertAlmostEqual(s.largeur_corps(jambes + mains), 20.0)

    def test_nuage_tranche(self):
        N = s.Nuage([(0.0, 0.0, z / 10) for z in range(100)])
        self.assertEqual(len(N.tranche(5.0, 0.05)), 1)
        self.assertEqual(len(N.tranche(5.0, 0.25)), 5)


class TestDocument(unittest.TestCase):
    """La table publiée est celle que le code calcule à partir de l'artefact de mesure versionné."""

    def test_table_a_jour(self):
        rapport = json.loads(MESURES.read_text(encoding="utf-8"))
        table = d.table_markdown(d.mesures_figurine(rapport["ossature"]["torse"]), rapport["mesures_silhouette_cm"])
        self.assertIn(table, DOC.read_text(encoding="utf-8"))

    def test_silhouette_a_160(self):
        rapport = json.loads(MESURES.read_text(encoding="utf-8"))
        self.assertAlmostEqual(rapport["silhouette"]["hauteur_mesuree_cm"], 160.0, places=3)
        self.assertEqual(rapport["coques_dans_la_scene"], [])
        self.assertEqual(rapport["ossature"]["liaisons_en_erreur"], [])

    def test_attribution(self):
        texte = DOC.read_text(encoding="utf-8")
        for mot in ("CC BY 4.0", "Gabriel Rosiak", "soozafone", "printables.com/model/981111", "CC BY-SA 4.0", "CC0"):
            self.assertIn(mot, texte)


if __name__ == "__main__":
    unittest.main()
