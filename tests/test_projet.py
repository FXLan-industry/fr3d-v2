"""Conventions, mesures, registre, squelette, planches : tout ce qui n'est pas géométrie."""
import re
import unittest
from pathlib import Path

from fr3d import conventions as cv
from fr3d import squelette
from fr3d.articulations import c1_hanche, registre
from fr3d.measures import proportions
from fr3d.render import planches

RACINE = Path(__file__).resolve().parents[1]


class TestConventions(unittest.TestCase):
    def test_noms_valides(self):
        self.assertEqual(cv.nom_piece("sq", "hanche", "cotyle", "L"), "FR2_sq_hanche_cotyle.L")
        self.assertEqual(cv.nom_os("femur", "R"), "FR2_os_femur.R")

    def test_noms_refuses(self):
        for mauvais in ("Friday_hanche", "FR2_sq_Hanche_cotyle", "FR2_xx_hanche_cotyle", "FR2_sq_hanche_cotyle.G",
                        "FR2_sq_hanche"):
            with self.subTest(mauvais):
                self.assertIsNone(cv.RE_PIECE.match(mauvais))

    def test_un_materiau_par_couche(self):
        self.assertEqual(sorted(cv.MATERIAUX), sorted(cv.COUCHES))
        noms = [m["nom"] for m in cv.MATERIAUX.values()]
        self.assertEqual(len(set(noms)), len(noms))
        self.assertTrue(all(cv.RE_MATERIAU.match(n) for n in noms))
        self.assertEqual(cv.materiau_de("FR2_sq_hanche_tete.L"), "FR2_mat_squelette")

    def test_une_seule_unite(self):
        self.assertEqual(cv.UNITE, "cm")
        self.assertEqual(cv.BLENDER_SCALE_LENGTH, 0.01)


class TestMesures(unittest.TestCase):
    def test_coherence(self):
        self.assertEqual(proportions.controler(), [])

    def test_taille(self):
        self.assertEqual(proportions.TAILLE, 160.0)
        self.assertAlmostEqual(proportions.cote("hauteur_hanche"), 84.8)

    def test_squelette_masculin_reutilise(self):
        self.assertEqual(proportions.controler(175.0), [])


class TestRegistre(unittest.TestCase):
    def test_ordre_couvre_tous_les_modules(self):
        self.assertEqual(sorted(registre.ORDRE_CONSTRUCTION), sorted(e.code for e in registre.MODULES))

    def test_registre_conforme_au_document(self):
        doc = (RACINE / "docs/FR3DV2-4-articulations.md").read_text(encoding="utf-8")
        codes_doc = sorted(set(re.findall(r"^\| ([A-D]\d) \|", doc, re.M)))
        self.assertEqual(codes_doc, sorted(e.code for e in registre.MODULES))
        section = doc.split("## 3.")[1].split("**Justification")[0]
        ordre_doc = [c for gras in re.findall(r"\*\*(.+?)\*\*", section) for c in re.findall(r"\b([A-D]\d)\b", gras)]
        self.assertEqual(tuple(ordre_doc), registre.ORDRE_CONSTRUCTION)

    def test_la_marche_d_abord(self):
        self.assertEqual(registre.ORDRE_CONSTRUCTION[:4], ("D1", "C1", "C2", "C3"))

    def test_modules_implementes(self):
        self.assertIn(c1_hanche, registre.implementes())
        pieces = registre.toutes_les_pieces()
        self.assertEqual([p.nom for p in pieces], sorted(p.nom for p in pieces))


class TestSquelette(unittest.TestCase):
    def test_os(self):
        self.assertEqual(squelette.controler(), [])

    def test_chaque_piece_a_son_os(self):
        noms = {o.nom for o in squelette.os_du_squelette()}
        for p in registre.toutes_les_pieces():
            self.assertIn(p.os, noms)


class TestHanche(unittest.TestCase):
    def test_controles_propres(self):
        for c in ("L", "R"):
            self.assertEqual(c1_hanche.controles_propres(c), [])

    def test_statut_provisoire(self):
        self.assertEqual(c1_hanche.FICHE.statut, "provisoire")

    def test_jeu_trop_faible_refuse(self):
        from dataclasses import replace
        self.assertTrue(c1_hanche.controles_propres("L", replace(c1_hanche.PARAMS, jeu_radial=0.001)))


class TestPlanches(unittest.TestCase):
    def test_noms(self):
        self.assertEqual(planches.nom_planche("trois-quarts", 45, "hanche"), "trois-quarts-45-hanche.png")
        self.assertEqual(planches.nom_planche("face", "repos", "hanche"), "face-repos-hanche.png")
        for vue, pose, sujet in (("dessus", "repos", "hanche"), ("face", "x", "hanche"), ("face", "repos", "Hanche")):
            with self.subTest((vue, pose, sujet)), self.assertRaises(ValueError):
                planches.nom_planche(vue, pose, sujet)

    def test_cadrage_large(self):
        boite = ((-10.0, -5.0, 70.0), (10.0, 5.0, 100.0))
        for vue in planches.VUES:
            pos, cible = planches.cadrage(boite, vue)
            self.assertEqual(cible, (0.0, 0.0, 85.0))
            dist = sum((pos[k] - cible[k]) ** 2 for k in range(3)) ** 0.5
            self.assertGreater(dist, 50.0)  # au-delà de la demi-diagonale : rien n'est coupé

    def test_face_devant_le_personnage(self):
        pos, _ = planches.cadrage(((-1.0, -1.0, 0.0), (1.0, 1.0, 2.0)), "face")
        self.assertLess(pos[1], 0.0)  # le personnage regarde -Y


if __name__ == "__main__":
    unittest.main()
