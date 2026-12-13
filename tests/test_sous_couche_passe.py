"""FR3DV2-24, phase 2 — la passe Blender de la sous-couche : la partie sans Blender (fr3d/checks/sous_couche_passe.py).

Sans cache : DQS, poids harmoniques, topologie, complétion des poses, extrapolation, structure de l'artefact.
Avec l'artefact `fr3d/articulations/sous_couche_coude.json` : ses chiffres sont relus (poses 31 + 59 + 15, M1 exact,
contrainte 5 présente, aucun PID survivant, empreinte B5 égale à celle du build).
"""
import json
import math
import unittest
from pathlib import Path

import numpy as np

from fr3d.checks import empreinte_b5 as eb
from fr3d.checks import sous_couche_passe as sp

RACINE = Path(__file__).resolve().parents[1]


def rot_z(deg, centre=(0.0, 0.0, 0.0)):
    a = math.radians(deg)
    M = np.eye(4)
    M[:3, :3] = [[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]
    c = np.array(centre)
    M[:3, 3] = c - M[:3, :3] @ c
    return M


def tube(n_tour=24, n_long=21, rayon=2.0, longueur=10.0):
    """Un cylindre ouvert triangulé (un anneau : deux bords) le long de x."""
    V = []
    for i in range(n_long):
        for j in range(n_tour):
            t = 2 * math.pi * j / n_tour
            V.append((longueur * i / (n_long - 1) - longueur / 2, rayon * math.cos(t), rayon * math.sin(t)))
    F = []
    for i in range(n_long - 1):
        for j in range(n_tour):
            a, b = i * n_tour + j, i * n_tour + (j + 1) % n_tour
            c, d = a + n_tour, b + n_tour
            F += [(a, b, d), (a, d, c)]
    return np.array(V), np.array(F)


class DQS(unittest.TestCase):
    def test_poids_un_seul_os_rigide(self):
        P = np.random.default_rng(1).normal(size=(50, 3))
        M = rot_z(73.0, (1.0, 2.0, 0.5))
        M[:3, 3] += [0.3, -0.2, 0.7]
        w = np.tile([1.0, 0.0], (50, 1))
        out = sp.dqs(P, w, [M, np.eye(4)])
        np.testing.assert_allclose(out, P @ M[:3, :3].T + M[:3, 3], atol=1e-12)

    def test_moitie_moitie_est_la_rotation_moitie(self):
        """DQS de deux rotations de même centre, poids 1/2 : la rotation d'angle moitié (pas d'écrasement)."""
        P = np.array([[3.0, 0.0, 0.0]])
        out = sp.dqs(P, np.array([[0.5, 0.5]]), [rot_z(90.0), np.eye(4)])
        attendu = P @ rot_z(45.0)[:3, :3].T
        np.testing.assert_allclose(out, attendu, atol=1e-12)
        self.assertAlmostEqual(float(np.linalg.norm(out)), 3.0, places=12)

    def test_antipodes(self):
        P = np.array([[1.0, 0.0, 0.0]])
        M = rot_z(350.0)
        out = sp.dqs(P, np.array([[0.5, 0.5]]), [M, rot_z(-10.0)])
        np.testing.assert_allclose(out, P @ rot_z(-10.0)[:3, :3].T, atol=1e-12)


class Poids(unittest.TestCase):
    def test_harmonique_sur_un_tube_est_lineaire(self):
        V, F = tube()
        x = V[:, 0]
        fixe = (x <= x.min() + 1e-9) | (x >= x.max() - 1e-9)
        w, diag = sp.poids_harmoniques(V, F, fixe, (x >= x.max() - 1e-9).astype(float))
        np.testing.assert_allclose(w, (x - x.min()) / (x.max() - x.min()), atol=1e-9)
        self.assertGreaterEqual(w.min(), 0.0)
        self.assertLessEqual(w.max(), 1.0)
        self.assertGreater(diag["iterations"], 0)

    def test_bascules_delaunay_rendent_les_poids_positifs(self):
        """Un tube aux sommets bruités (triangles obtus) : après bascules, aucune arête intérieure non Delaunay, la
        topologie est inchangée et la fonction harmonique reste dans [0 ; 1]."""
        V, F = tube(n_tour=48, n_long=31)
        rng = np.random.default_rng(7)
        V = V + rng.normal(scale=0.06, size=V.shape) * np.array([1.0, 0.0, 0.0])
        Fd, diag = sp.bascules_delaunay(V, F)
        self.assertGreater(diag["bascules"], 0)
        self.assertEqual(diag["aretes_interieures_non_delaunay_apres"], 0)
        self.assertEqual(sp.topologie(Fd, len(V))["euler"], 0)
        self.assertEqual(sp.topologie(Fd, len(V))["bords"], 2)
        x = V[:, 0]
        bas, haut = np.arange(len(V)) < 48, np.arange(len(V)) >= len(V) - 48
        w, _ = sp.poids_harmoniques(V, Fd, bas | haut, haut.astype(float))
        self.assertGreaterEqual(w.min(), 0.0)
        self.assertLessEqual(w.max(), 1.0)
        del x

    def test_topologie_anneau(self):
        V, F = tube()
        t = sp.topologie(F, len(V))
        self.assertEqual((t["euler"], t["bords"], t["aretes_non_manifold"]), (0, 2, 0))

    def test_bande_geodesique(self):
        V, F = tube(n_long=41)
        e = sp.aretes(F)
        src = np.abs(V[:, 0]) < 1e-9
        d = sp.dijkstra_bande(V, e, src, np.ones(len(V), bool), 0.5)
        self.assertTrue(np.all(np.isfinite(d[np.abs(V[:, 0]) <= 0.5 + 1e-9])))
        self.assertTrue(np.all(~np.isfinite(d[np.abs(V[:, 0]) > 0.5 + 1e-9])))


class Poses(unittest.TestCase):
    def test_completion_grille(self):
        q_ref = {"B2.L.abduction": 18.1, "B3.L.flexion": 17.0, "C2.L.flexion": 1.5}
        q = sp.completer_pose_grille({}, ["B3.L.flexion"], q_ref)
        self.assertEqual(q, {"B2.L.abduction": 18.1, "B3.L.flexion": 0.0, "C2.L.flexion": 1.5})
        q = sp.completer_pose_grille({"B3.L.flexion": 145.0}, ["B3.L.flexion"], q_ref)
        self.assertEqual(q["B3.L.flexion"], 145.0)
        self.assertEqual(q["B2.L.abduction"], 18.1)

    def test_table_telle_quelle(self):
        t = {"origine": "table", "q": {"B3.L.flexion": 90.0, "B4.L.pronation": 81.938}, "ddl_J": ["B3.L.flexion"]}
        self.assertEqual(sp.pose_complete(t, {"B2.L.abduction": 18.1}), t["q"])

    def test_poses_de_la_table_du_coude(self):
        pt = sp.poses_table("coude.L")
        self.assertEqual(len(pt["poses"]), 15)
        self.assertEqual(sp.POSES_PAR_ZONE_PLAN["coude.L"], 31 + 59 + 15)

    def test_pieces_d_entree(self):
        self.assertEqual(sp.pieces_d_entree("B2_epaule/L/abduction+rotation_externe/D13_forearm.L / D13_head"),
                         ["D13_forearm.L", "D13_head"])

    def test_extrapolation(self):
        x = sp.extrapoler(2.0, 1000, {"coude.L": 1000, "genou.L": 500})
        self.assertAlmostEqual(x["coude.L"]["duree_a_8_processus_s"], 105 * 2.0 / 8, delta=0.06)
        self.assertEqual(x["genou.L"]["facteur_sommets"], 0.5)

    def test_e_min_lu(self):
        self.assertEqual(sp.e_min_cm(), 0.21)


class Artefact(unittest.TestCase):
    def setUp(self):
        f = sp.artefact("coude.L")
        if not f.is_file():
            self.skipTest("sous_couche_coude.json absent")
        self.art = json.loads(f.read_text(encoding="utf-8"))

    def test_poses(self):
        self.assertEqual(self.art["poses"]["grille_niveau_2"], 31)
        self.assertEqual(self.art["poses"]["grille_niveau_3"], 59)
        self.assertEqual(self.art["poses"]["table"], 15)
        self.assertEqual(self.art["poses"]["total_passe"], 105)

    def test_empreinte_b5(self):
        lignes, erreurs = eb.controle_empreinte(self.art, "fr3d/articulations/sous_couche_coude.json",
                                                "fr3d/blender/sous_couche.py")
        self.assertEqual(erreurs, [])

    def test_aucun_processus_survivant(self):
        for etape, r in self.art["processus"].items():
            self.assertEqual(r["pid_encore_vivants_apres"], [], etape)
            self.assertLessEqual(len(r["lots"]), 8, etape)
            self.assertTrue(all(e["etat"] == "fini" and e["code"] == 0 for e in r["lots"]), etape)

    def test_m1_exact_et_contrainte_5_publiee(self):
        for k in ("niveau_2", "niveau_3"):
            self.assertLessEqual(self.art["mesures"][k]["M1"]["ecart_partition_max"], sp.TOL_PARTITION)
        c5 = self.art["contrainte_5"]
        self.assertEqual(c5["secteurs"], [12, 11])
        self.assertEqual([n["k"] for n in c5["niveaux"]], [2, 3])
        self.assertEqual({n["flexion_max_deg"] for n in c5["niveaux"]}, {145.0})

    def test_couts_separes(self):
        c = self.art["couts"]
        self.assertGreater(c["par_pose"]["cpu_moyen_s"], 0)
        self.assertGreater(c["maillage"]["cpu_s"], 0)
        self.assertEqual(set(c["extrapolation_8_processus"]["cout_par_pose_du_coude"]),
                         set(sp.POSES_PAR_ZONE_PLAN))


if __name__ == "__main__":
    unittest.main()
