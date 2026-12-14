"""FR3DV2-39, secteur 10 du coude (PR #53) : joue latérale amincie appliquée, Δr locale, état appliqué re-mesuré."""
import math
import unittest

import numpy as np

from fr3d.articulations import b3_coude as B3
from fr3d.articulations import coude_secteur10 as S10
from fr3d.checks import maillage as cm
from fr3d.mesh.primitives import oriente, tube


def _coords(m):
    O = np.array(B3.centre_gauche())
    ax = B3.axes_gauche()
    k, e1, e2 = (np.array(ax[x]) for x in ("k", "e1", "e2"))
    V = np.array(m.sommets) - O
    s = V @ k
    rho = np.linalg.norm(V - np.outer(s, k), axis=1)
    al = np.degrees(np.arctan2(V @ e2, V @ e1))
    return s, rho, al


class JoueAmincie(unittest.TestCase):
    def setUp(self):
        self.p = B3.PARAMS
        self.j0 = self.p.largeur_tenon / 2 + self.p.jeu_axial
        self.j1 = self.j0 + self.p.epaisseur_joue
        self.m = B3.joue_laterale_amincie()

    def test_maillage_ferme_oriente(self):
        self.assertEqual(cm.controler(self.m), [])

    def test_appliquee_dans_les_pieces(self):
        g = {q.nom: q.maillage for q in B3.pieces("L")}
        self.assertEqual(g["FR2_sq_coude_joue_laterale.L"].empreinte(), self.m.empreinte())
        d = {q.nom: q.maillage for q in B3.pieces("R")}
        self.assertEqual(d["FR2_sq_coude_joue_laterale.R"].empreinte(), self.m.miroir_x().empreinte())

    def test_volume_retire_local(self):
        plein = oriente(tube(self.p.rayon_axe, self.p.rayon_tenon, self.j0, self.j1, 360), B3.axes_gauche()["k"],
                        B3.centre_gauche())
        retire = plein.volume() - self.m.volume()
        # loi analytique de la mesure (v1_joue_T036.json, geometrie_amincissement.volume_retire_cm3) : 0,8943 cm³
        self.assertAlmostEqual(retire, 0.8943, delta=0.002)

    def test_face_mediale_et_axe_intacts(self):
        s, rho, _ = _coords(self.m)
        self.assertAlmostEqual(float(s.min()), self.j0, places=9)          # jeu axial tenon / joue inchangé
        self.assertAlmostEqual(float(rho.min()), self.p.rayon_axe, places=9)
        self.assertAlmostEqual(float(rho.max()), self.p.rayon_tenon, places=9)
        bas = rho <= B3.AMINCISSEMENT_JOUE.rho_debut_cm + 1e-9               # sous ρ 1,40 : pas touchée
        self.assertTrue(np.all(np.isclose(s[bas], self.j0) | np.isclose(s[bas], self.j1)))

    def test_profondeur(self):
        a = B3.AMINCISSEMENT_JOUE
        s, _, _ = _coords(self.m)
        self.assertAlmostEqual(float(s.max()), self.j1, places=9)
        self.assertGreaterEqual(float(s.min()), self.j0 - 1e-9)
        self.assertAlmostEqual(self.j1 - min(x for x in s if x > self.j0 + 1e-6), a.profondeur_cm, places=9)
        mid = sum(a.arc_deg) / 2
        self.assertAlmostEqual(B3.profondeur_amincissement(1.8, mid), 0.36, places=12)
        self.assertAlmostEqual(B3.profondeur_amincissement(1.8, a.arc_deg[0]), 0.36, places=12)
        self.assertEqual(B3.profondeur_amincissement(1.8, a.arc_deg[1] + a.rampe_deg + 0.01), 0.0)
        self.assertEqual(B3.profondeur_amincissement(1.40, mid), 0.0)
        # hors de l'arc et de ses rampes (62° de joue), la joue est entière
        self.assertAlmostEqual(360 - (a.arc_deg[1] - a.arc_deg[0]) - 2 * a.rampe_deg, 62.04, places=2)

    def test_parametres_et_butees_inchanges(self):
        self.assertEqual(B3.PARAMS, B3.Parametres())
        self.assertEqual((B3.PARAMS.butee_flexion_deg, B3.PARAMS.butee_extension_deg), (145.0, 1.0))
        self.assertEqual(B3.PARAMS.epaisseur_joue, 0.8)


class DrLocale(unittest.TestCase):
    def setUp(self):
        self.a = S10.artefact()
        self.nom = self.a["pile"]["dr_nominal_cm"]

    def test_meme_joue_que_le_modele(self):
        self.assertEqual(self.a["T_joue_cm"], B3.AMINCISSEMENT_JOUE.profondeur_cm)

    def test_interpenetration_nulle(self):
        e = S10.etat_applique()
        self.assertEqual(e["points_poses_hors_du_corps_de_reference"], 0)
        self.assertGreaterEqual(e["profondeur_min_sous_la_surface_cm"], 0.0)
        self.assertEqual(e["voxels_peau_bras_L_traverses"], 0)

    def test_carbone_entier_dr_bornee(self):
        z = S10.zone_comprimee()
        self.assertTrue(z["carbone_toujours_entier"])
        for r in self.a["rayons"]:
            for v in r["dr_local_par_flexion_cm"]:
                self.assertGreaterEqual(v, 0.0)
                self.assertLessEqual(v, self.nom + 1e-12)
        self.assertAlmostEqual(z["dr_local_min_cm"], z["hauteur_min_cm"] - self.a["pile"]["carbone_cm"], places=9)

    def test_nominale_hors_des_flexions_comprimees(self):
        fl = set(S10.zone_comprimee()["flexions_deg"])
        # près de l'extension et en flexion profonde seulement (lecture prudente à ±0,5° : 18° et 107° compris)
        self.assertTrue(all(-1.0 <= f <= 18.0 or 107.0 <= f <= 145.0 for f in fl))
        self.assertEqual(self.a["etat_applique"]["rognage"]["marge_sous_la_surface_cm"], 0.003)
        for r in self.a["rayons"]:
            self.assertEqual(S10.dr_local(r["phi"], 60.0), self.nom)
        self.assertEqual(S10.dr_local(200.0, 0.0), self.nom)       # hors de la bouche : nominale

    def test_lecture_conservatrice(self):
        r0, r1 = self.a["rayons"][20], self.a["rayons"][21]
        ph = (r0["phi"] + r1["phi"]) / 2
        i = self.a["flexions_deg"].index(130.0)
        self.assertEqual(S10.dr_local(ph, 130.0),
                         min(r0["dr_local_par_flexion_cm"][i], r1["dr_local_par_flexion_cm"][i]))


if __name__ == "__main__":
    unittest.main()
