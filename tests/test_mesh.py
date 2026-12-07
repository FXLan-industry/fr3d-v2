import math
import unittest

from fr3d.checks import maillage as ctl
from fr3d.mesh.maillage import Maillage
from fr3d.mesh.primitives import calotte, cylindre, revolution, sphere
from tests.outils import melange


class TestPrimitives(unittest.TestCase):
    def test_primitives_fermees_et_orientees(self):
        for nom, m in {
            "sphere": sphere(2.0),
            "cylindre": cylindre(1.0, 0.0, 3.0),
            "calotte": calotte(2.0, 2.5, 100.0),
        }.items():
            with self.subTest(nom):
                self.assertEqual(ctl.controler(m), [])
                self.assertGreater(m.volume(), 0)

    def test_volume_sphere(self):
        v = sphere(2.0, 64, 32).volume()
        self.assertAlmostEqual(v, 4 / 3 * math.pi * 8, delta=0.02 * 4 / 3 * math.pi * 8)

    def test_profil_inverse_meme_solide(self):
        p = [(0.0, 0.0), (1.0, 0.0), (1.0, 2.0), (0.0, 2.0)]
        self.assertEqual(revolution(p, 12).empreinte(), revolution(list(reversed(p)), 12).empreinte())

    def test_profil_invalide(self):
        with self.assertRaises(ValueError):
            revolution([(0.5, 0.0), (1.0, 1.0), (0.0, 2.0)], 8)


class TestOrdreSommets(unittest.TestCase):
    """Le cœur de la règle §6 : l'ordre de stockage ne change aucun résultat."""

    def test_empreinte_independante_de_l_ordre(self):
        m = calotte(2.0, 2.5, 100.0)
        for g in range(5):
            self.assertEqual(melange(m, g).empreinte(), m.empreinte())

    def test_controles_independants_de_l_ordre(self):
        m = cylindre(1.0, 0.0, 3.0)
        for g in range(5):
            mm = melange(m, g)
            self.assertEqual(ctl.controler(mm), ctl.controler(m))
            self.assertEqual(mm.volume(), m.volume())

    def test_empreinte_distingue_les_formes(self):
        self.assertNotEqual(sphere(2.0).empreinte(), sphere(2.0001).empreinte())

    def test_miroir_involutif(self):
        m = calotte(2.0, 2.5, 100.0).translate((3.0, 1.0, 0.0))
        self.assertEqual(m.miroir_x().miroir_x().empreinte(), m.empreinte())
        self.assertEqual(ctl.controler(m.miroir_x()), [])


class TestControleMaillage(unittest.TestCase):
    def test_detecte_maillage_ouvert(self):
        m = sphere(1.0)
        ouvert = Maillage(m.sommets, tuple(sorted(m.faces))[1:])
        self.assertTrue(any("ouvertes" in e for e in ctl.controler(ouvert)))

    def test_detecte_normales_incoherentes(self):
        m = sphere(1.0)
        faces = sorted(m.faces)
        retournee = (tuple(reversed(faces.pop())),)  # une face retournée
        self.assertTrue(any("mal orientées" in e for e in ctl.controler(Maillage(m.sommets, tuple(faces) + retournee))))

    def test_detecte_normales_rentrantes(self):
        m = sphere(1.0)
        inverse = Maillage(m.sommets, tuple(tuple(reversed(f)) for f in m.faces))
        self.assertTrue(any("rentrantes" in e for e in ctl.controler(inverse)))


if __name__ == "__main__":
    unittest.main()
