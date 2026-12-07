"""FR3DV2-15 : catalogue ossature/coques, chaîne de la figurine, outils de mesure, table du document."""
import json
import math
import random
import unittest
from pathlib import Path

from fr3d.exploration import attaches as at
from fr3d.exploration import dummy13 as d
from fr3d.exploration import silhouette as s
from fr3d.render import etiquettes as e
from fr3d.mesh.maillage import Maillage
from tests.outils import melange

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


class TestReglages(unittest.TestCase):
    """Genou abaissé, épaules élargies : constantes nommées, hanche / cheville / hauteur intactes."""

    def test_genou_abaisse_de_la_constante(self):
        f, o = d.figurine(reglages=d.PASSE_2), d.figurine(reglages=d.ORIGINE)
        s = d.TAILLE_REFERENCE_CM / f.hauteur
        self.assertEqual(d.DECALAGE_GENOU_CM_160, 2.9)
        self.assertAlmostEqual((o.reperes["genou"][2] - f.reperes["genou"][2]) * s, d.DECALAGE_GENOU_CM_160, places=9)
        for k in ("hanche", "cheville", "sommet", "epaule", "poignet"):
            self.assertAlmostEqual(f.reperes[k][2], o.reperes[k][2], places=9)
        self.assertAlmostEqual(f.hauteur, o.hauteur)

    def test_femur_et_tibia(self):
        m2, m0, m3, m = (d.mesures_figurine(reglages=r) for r in (d.PASSE_2, d.ORIGINE, d.PASSE_3, d.REGLAGES))
        k = d.vers_figurine(d.DECALAGE_GENOU_CM_160)
        self.assertAlmostEqual(m2["longueur_femur"] - m0["longueur_femur"], k)
        self.assertAlmostEqual(m0["longueur_tibia"] - m2["longueur_tibia"], k)
        # levier 1 : la hanche remonte, le genou ne bouge pas -> seul le fémur s'allonge
        self.assertAlmostEqual(m3["longueur_femur"] - m2["longueur_femur"], d.vers_figurine(d.REMONTEE_HANCHE_CM_160))
        self.assertAlmostEqual(m3["longueur_tibia"], m2["longueur_tibia"])
        # FR3DV2-4 longueurs : la hanche redescend sur la silhouette, seul le fémur raccourcit
        self.assertAlmostEqual(m["longueur_femur"] - m3["longueur_femur"], d.vers_figurine(d.CORRECTION_FEMUR_CM_160))
        self.assertAlmostEqual(m["longueur_tibia"], m3["longueur_tibia"])

    def test_levier_1_corrections_anatomiques(self):
        f, f2 = d.figurine(reglages=d.PASSE_3), d.figurine(reglages=d.PASSE_2)
        s = d.TAILLE_REFERENCE_CM / f.hauteur
        dz = {k: (f.reperes[k][2] - f2.reperes[k][2]) * s for k in f.reperes}
        self.assertAlmostEqual(f.hauteur, f2.hauteur)                       # 1,60 m : la colonne absorbe
        self.assertAlmostEqual(dz["hanche"], d.REMONTEE_HANCHE_CM_160)
        self.assertAlmostEqual(dz["epaule"], d.REMONTEE_EPAULE_CM_160)
        self.assertAlmostEqual(dz["coude"], d.REMONTEE_EPAULE_CM_160)       # le coude suit
        self.assertAlmostEqual(dz["poignet"], d.REMONTEE_EPAULE_CM_160 - d.ALLONGEMENT_AVANT_BRAS_CM_160)
        for k in ("genou", "cheville", "torse", "cou", "tete", "sommet"):
            self.assertAlmostEqual(dz[k], 0.0, places=9)
        self.assertEqual(f.reperes["hanche"][0], f2.reperes["hanche"][0])  # hanches immobiles en largeur
        self.assertEqual(d.controler_assemblage(), [])
        self.assertEqual(d.controler_assemblage(abduction=(0.0, d.VALGUS_COUDE_DEG)), [])

    def test_epaules_elargies_symetriquement(self):
        r = d.Reglages(d.DECALAGE_GENOU_CM_160, 10.0, 0.0, 0.0, 0.0, 0.0)
        f, o = d.figurine(reglages=r), d.figurine(reglages=d.PASSE_2)
        s = d.TAILLE_REFERENCE_CM / f.hauteur
        self.assertAlmostEqual((f.reperes["epaule"][0] - o.reperes["epaule"][0]) * s, 5.0)
        self.assertAlmostEqual((d.longueur_clavicule(reglages=r) - d.longueur_clavicule(reglages=d.ORIGINE)) * s, 5.0)
        self.assertEqual(d.controler_assemblage(reglages=r), [])

    def test_etirement_des_pieces(self):
        # les repères des pièces étirées suivent : la chaîne reste fermée, la plage étirée est linéaire
        e = d.etirement("frame-thigh-2x")
        (a, b), ub, uh = e
        self.assertAlmostEqual(d.etirer_y(0.0, e), ub)
        self.assertAlmostEqual(d.etirer_y(2.72, e), 2.72)
        self.assertAlmostEqual(d.etirer_y((a + b) / 2, e), (a + b) / 2 + (ub + uh) / 2)
        self.assertIsNone(d.etirement("frame-hips"))
        self.assertIsNone(d.etirement("frame-clavicle-2x", reglages=d.ORIGINE))


class TestPose(unittest.TestCase):
    def test_apose_ferme_et_symetrique(self):
        P = {p.instance: p for p in d.placements(abduction=(21.7, 27.2))}
        self.assertEqual(d.controler_assemblage(abduction=(21.7, 27.2)), [])
        e, w = P["D13_shoulder.L"].repere_monde("cuvette"), P["D13_hand.L"].repere_monde("cuvette")
        e2, w2 = P["D13_shoulder.R"].repere_monde("cuvette"), P["D13_hand.R"].repere_monde("cuvette")
        self.assertAlmostEqual(math.dist(e, w), math.dist(e2, w2))
        self.assertGreater(w[0], e[0])   # bras gauche écarté vers +X
        self.assertLess(w2[0], e2[0])

    def test_angle_applique_sur_l_axe_des_pieces(self):
        P = {p.instance: p for p in d.placements(abduction=(20.0, 30.0))}
        for inst, r1, r2, attendu in (("D13_upper_arm.L", "siege_cuvette", "œil", 20.0),
                                      ("D13_forearm.L", "œil", "bille", 30.0)):
            a, b = P[inst].repere_monde(r1), P[inst].repere_monde(r2)
            self.assertAlmostEqual(s.angle_frontal(a, b), attendu, places=9)


class TestEcarts(unittest.TestCase):
    def test_ecarts_retenus_sont_de_l_ossature(self):
        rapport = json.loads(MESURES.read_text(encoding="utf-8"))
        fig, sil = d.mesures_figurine(rapport["ossature"]["torse"]), rapport["mesures_silhouette_cm"]
        tous = d.ecarts(fig, sil)
        self.assertEqual([abs(r["ecart_h"]) for r in tous], sorted((abs(r["ecart_h"]) for r in tous), reverse=True))
        ret = d.ecarts_retenus(fig, sil)
        self.assertEqual(len(ret), 3)
        self.assertTrue(all(r["nature"] == "ossature" and r["cle"] in d.LIEUX_ECART for r in ret))
        self.assertEqual([r["cle"] for r in ret], [r["cle"] for r in rapport["ecarts_retenus"]])


class TestAttaches(unittest.TestCase):
    """Le critère géométrique sur des pièces fabriquées en cubes : corps + tige + anneau."""

    @staticmethod
    def voxels(cases, pas=0.05):
        """Surface fermée (triangles) d'une union de cubes de côté `pas` ; sommets soudés par coordonnées."""
        cases = set(cases)
        idx, S, T = {}, [], []

        def v(p):
            k = tuple(round(c, 6) for c in p)
            if k not in idx:
                idx[k] = len(S)
                S.append(k)
            return idx[k]
        for (i, j, k) in sorted(cases):
            o = (i * pas, j * pas, k * pas)
            for axe in range(3):
                for sens in (0, 1):
                    n = [0, 0, 0]
                    n[axe] = 1 if sens else -1
                    if (i + n[0], j + n[1], k + n[2]) in cases:
                        continue
                    a, b = [x for x in range(3) if x != axe]
                    coin = list(o)
                    coin[axe] += sens * pas
                    q = []
                    for da, db in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        c = list(coin)
                        c[a] += da * pas
                        c[b] += db * pas
                        q.append(v(c))
                    if (sens == 1) == ((axe, a, b) in ((0, 1, 2), (1, 0, 2), (2, 0, 1)) and axe != 1):
                        q.reverse()
                    T += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
        return S, T

    def piece(self, anneau=True, tige=True):
        corps = {(i, j, k) for i in range(12) for j in range(12) for k in range(4)}
        cases = set(corps)
        if tige:
            cases |= {(i, j, k) for i in (5, 6) for j in range(12, 15) for k in range(4)}
        if anneau:
            cases |= {(i, j, k) for i in range(3, 9) for j in range(15, 21) for k in range(4)
                      if not (5 <= i <= 6 and 17 <= j <= 18)}
        return self.voxels(cases)

    def test_anneau_au_bout_d_une_tige(self):
        S, T = self.piece()
        attaches, _ = at.detecter(S, T)
        self.assertEqual(len(attaches), 1)
        a = attaches[0]
        self.assertEqual(a.direction, "+Y")
        self.assertGreater(a.coupe, 12 * 0.05)          # le corps (y <= 0,60) n'est pas entamé
        self.assertLess(a.coupe, 17 * 0.05)             # la coupe passe sous le trou
        self.assertAlmostEqual(a.largeur_tige, 0.10, places=6)

    def test_insensible_a_l_ordre_des_sommets(self):
        S, T = self.piece()
        m = melange(Maillage(tuple(S), tuple(T)), 7)
        S2, T2 = list(m.sommets), list(m.faces)
        self.assertEqual([x.resume() for x in at.detecter(S, T)[0]], [x.resume() for x in at.detecter(S2, T2)[0]])

    def test_sans_trou_rien_n_est_retire(self):
        S, T = self.piece(anneau=False)
        self.assertEqual(at.detecter(S, T)[0], [])

    def test_boucle_trop_lourde_est_inclassable(self):
        corps = {(i, j, k) for i in range(4) for j in range(4) for k in range(2)}
        tige = {(1, j, k) for j in range(4, 6) for k in range(2)}
        anneau = {(i, j, k) for i in range(-3, 6) for j in range(6, 13) for k in range(2)
                  if not (1 <= i <= 1 and 8 <= j <= 10)}
        S, T = self.voxels(corps | tige | anneau)
        with self.assertRaises(at.AttacheInclassable):
            at.detecter(S, T)


class TestEtiquettes(unittest.TestCase):
    def test_libelles_dans_les_marges_sans_recouvrir(self):
        pts = [{"cle": f"p{i}", "texte": "x", "x": 900 + 10 * i, "y": 300 + 5 * i, "largeur": 120} for i in range(6)]
        etq = e.placer(pts, 1920, 1600, (700, 1200), 30)
        self.assertEqual(len(etq), 6)
        for a in etq:
            self.assertTrue(a.boite[2] <= 700 or a.boite[0] >= 1200)

    def test_recouvrement_refuse(self):
        pts = [{"cle": "a", "texte": "x", "x": 1500, "y": 300, "largeur": 120}]
        with self.assertRaises(e.EtiquetageImpossible):
            e.placer(pts, 1920, 1600, (700, 1200), 30, autres_points=[(1300, 300)])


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
