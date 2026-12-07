import types
import unittest
from dataclasses import replace

from fr3d.articulations import c1_hanche
from fr3d.articulations.base import Piece
from fr3d.checks import amplitudes, ordre_sommets
from fr3d.checks.collisions import collision, enroulement
from fr3d.mesh.primitives import calotte, cylindre, sphere
from tests.outils import melange


class TestCollisions(unittest.TestCase):
    def test_spheres_disjointes(self):
        self.assertFalse(collision(sphere(1.0), sphere(1.0).translate((2.5, 0.0, 0.0))))

    def test_spheres_secantes(self):
        self.assertTrue(collision(sphere(1.0), sphere(1.0).translate((1.5, 0.0, 0.0))))

    def test_inclusion_complete(self):
        self.assertTrue(collision(sphere(3.0), sphere(1.0)))

    def test_tete_dans_cotyle_avec_jeu(self):
        self.assertFalse(collision(sphere(2.0), calotte(2.05, 2.5, 100.0)))

    def test_tete_trop_grosse(self):
        self.assertTrue(collision(sphere(2.2), calotte(2.05, 2.5, 100.0)))

    def test_enroulement(self):
        s = sphere(1.0)
        self.assertAlmostEqual(enroulement((0.0, 0.0, 0.0), s), 1.0, places=6)
        self.assertAlmostEqual(enroulement((5.0, 0.0, 0.0), s), 0.0, places=6)

    def test_collision_independante_de_l_ordre(self):
        a, b = cylindre(0.5, 0.0, 4.0), calotte(2.05, 2.5, 100.0).tourne((1, 0, 0), 70.0)
        attendu = collision(a, b)
        for g in range(3):
            self.assertEqual(collision(melange(a, g), melange(b, g + 10)), attendu)


class TestRegleOrdreSommets(unittest.TestCase):
    def test_detecte_indice_litteral(self):
        for src in ("v = obj.data.vertices[12].co", "p = m.sommets[0]", "f = bm.faces[-1]"):  # ordre-sommets: ok exemples à détecter
            with self.subTest(src):
                self.assertEqual(len(ordre_sommets.analyser_source(src)), 1)

    def test_accepte_les_cles_stables(self):
        src = "\n".join([
            "for v in obj.data.vertices: pass",
            "p = min(m.sommets)",
            "i = sommets[k]",
            "x = obj.data.vertices[3]  # ordre-sommets: ok exemple documenté",
        ])
        self.assertEqual(ordre_sommets.analyser_source(src), [])


class TestAmplitudes(unittest.TestCase):
    def test_hanche_repos_sans_collision(self):
        for c in ("L", "R"):
            self.assertEqual(amplitudes.collisions_repos(c1_hanche, c), [])

    def test_hanche_symetrique(self):
        g = {m.mouvement: m.butee_deg for m in amplitudes.mesurer(_un_mouvement(c1_hanche, "abduction"), "L")}
        d = {m.mouvement: m.butee_deg for m in amplitudes.mesurer(_un_mouvement(c1_hanche, "abduction"), "R")}
        self.assertEqual(g, d)

    def test_amplitude_independante_de_l_ordre(self):
        base = _un_mouvement(c1_hanche, "abduction")
        melangee = types.SimpleNamespace(**vars(base))
        melangee.pieces = lambda c: [replace(p, maillage=melange(p.maillage, 7)) for p in c1_hanche.pieces(c)]
        self.assertEqual(amplitudes.mesurer(base, "L"), amplitudes.mesurer(melangee, "L"))


def _un_mouvement(module, nom):
    """Vue réduite d'un module, limitée à un mouvement, pour garder les tests rapides."""
    return types.SimpleNamespace(
        FICHE=module.FICHE,
        MOUVEMENTS=[m for m in module.MOUVEMENTS if m.nom == nom],
        pieces=module.pieces,
        centre=module.centre,
    )


if __name__ == "__main__":
    unittest.main()
