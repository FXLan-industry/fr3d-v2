"""Planches FR3DV2-4 passe 3 : le cercle d'une articulation reste vide, aucun libellé n'en chevauche un autre.

La mise en page est relevée par le script de rendu (`mise_en_page.json`, écrit au même passage que les PNG) ;
ce test la contrôle sans Blender, planche par planche (fr3d/render/mise_en_page.py).
"""
import json
import unittest
from pathlib import Path

from fr3d.render import etiquettes as et
from fr3d.render import mise_en_page as mp

RACINE = Path(__file__).resolve().parents[1]
DOSSIER = RACINE / "content/rendus/FR3DV2-4-passe-3"
PLANCHES = [f"{v}-max-{s}.png" for s in ("epaule", "poignet") for v in ("face", "trois-quarts", "profil")]


class Controleur(unittest.TestCase):
    """Le contrôle lui-même : il voit un texte dans un cercle, une plaque sur un cercle, deux libellés superposés."""

    def page(self, textes=(), plaques=()):
        return {"largeur_px": 1000, "hauteur_px": 600, "cercles": [{"role": "articulation", "centre": [500, 300],
                                                                    "rayon": 80}],
                "textes": [{"texte": f"t{i}", "boite": b} for i, b in enumerate(textes)], "plaques": list(plaques)}

    def test_conforme(self):
        self.assertEqual(mp.controler(self.page(textes=[[600, 100, 700, 130]], plaques=[[592, 94, 708, 136]])), [])

    def test_texte_dans_le_cercle(self):
        self.assertTrue(any("sur le cercle" in e for e in mp.controler(self.page(textes=[[470, 290, 530, 310]]))))

    def test_marge_nulle_toucher_le_disque_compte(self):
        # coin exactement sur le bord du disque (500 + 80 = 580)
        self.assertTrue(mp.controler(self.page(textes=[[580, 300, 680, 330]])))
        self.assertEqual(mp.controler(self.page(textes=[[580.5, 300, 680, 330]])), [])

    def test_plaque_qui_mord_le_cercle(self):
        self.assertTrue(any("fond opaque" in e for e in mp.controler(self.page(plaques=[[560, 280, 700, 320]]))))

    def test_libelles_superposes(self):
        self.assertTrue(any("chevauche" in e for e in mp.controler(
            self.page(textes=[[600, 100, 700, 130], [650, 120, 750, 150]]))))

    def test_hors_cadre(self):
        self.assertTrue(any("cadre" in e for e in mp.controler(self.page(textes=[[950, 100, 1010, 130]]))))


class Placement(unittest.TestCase):
    """`placer_autour` : hors du cercle, hors de la figure, sans chevauchement ; échec bruyant sinon."""

    def page(self, places, cercles):
        return {"largeur_px": 1000, "hauteur_px": 600, "cercles": [{"centre": c, "rayon": r} for c, r in cercles],
                "textes": [{"texte": e.texte, "boite": list(e.boite)} for e in places], "plaques": []}

    def test_deux_etiquettes_un_cercle(self):
        cercles = [((500, 300), 100)]
        # figure : bande verticale 450..550 (un tronc) sur toute la hauteur
        cases = [[450 <= i * 10 < 550 for i in range(100)] for _ in range(60)]
        m = et.Masque(cases, echelle=10)
        d = [{"cle": "G", "texte": "G flexion 81,9°", "largeur": 150, "lignes": 1, "cible": (500, 300), "rayon": 100,
              "cote": "droite"},
             {"cle": "D", "texte": "D extension 72,0°", "largeur": 170, "lignes": 1, "cible": (500, 300),
              "rayon": 100, "cote": "gauche"}]
        places = et.placer_autour(d, 1000, 600, 30, cercles=cercles, masque=m)
        self.assertEqual(mp.controler(self.page(places, cercles)), [])
        g, dd = places
        self.assertGreater(g.boite[0], 600)      # à droite, hors du cercle
        self.assertLess(dd.boite[2], 400)        # à gauche
        for e in places:
            self.assertFalse(m.occupe(e.boite))
            bout = e.trait[1]                    # le trait s'arrête au bord du cercle
            self.assertAlmostEqual(((bout[0] - 500) ** 2 + (bout[1] - 300) ** 2) ** 0.5, 100, delta=0.5)

    def test_pas_de_place_echec_bruyant(self):
        d = [{"cle": "x", "texte": "flexion 81,9°", "largeur": 400, "lignes": 1, "cible": (100, 100), "rayon": 90}]
        with self.assertRaises(et.EtiquetageImpossible) as cm:
            et.placer_autour(d, 300, 200, 30, cercles=[((100, 100), 90)])
        self.assertIn("flexion 81,9°", str(cm.exception))

    def test_masque(self):
        m = et.Masque([[False, True], [False, False]], echelle=4)
        self.assertTrue(m.occupe((4, 0, 8, 4)))
        self.assertFalse(m.occupe((0, 4, 8, 8)))
        self.assertTrue(m.occupe((0, 4, 3, 8), marge=2))


class PlanchesPasse3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        chemin = DOSSIER / "mise_en_page.json"
        cls.mep = json.loads(chemin.read_text(encoding="utf-8")) if chemin.is_file() else None
        r = DOSSIER / "rendu.json"
        cls.rendu = json.loads(r.read_text(encoding="utf-8")) if r.is_file() else None

    def test_mise_en_page_relevee_pour_les_six_planches(self):
        self.assertIsNotNone(self.mep, "mise_en_page.json absent : relancer fr3d/blender/rendu_epaule_poignet.py")
        self.assertEqual(sorted(self.mep["planches"]), sorted(PLANCHES))
        for nom in PLANCHES:
            self.assertTrue((DOSSIER / nom).is_file(), nom)

    def test_meme_passage_que_les_images(self):
        """mise_en_page.json et rendu.json viennent du même passage du script : la mise en page contrôlée est
        celle des PNG."""
        self.assertIsNotNone(self.mep)
        self.assertIsNotNone(self.rendu)
        self.assertEqual(self.mep.get("jeton"), self.rendu.get("jeton"))
        self.assertIsNotNone(self.mep.get("jeton"))

    def test_cercles_vides_et_libelles_separes(self):
        self.assertIsNotNone(self.mep)
        for nom in PLANCHES:
            with self.subTest(planche=nom):
                page = self.mep["planches"][nom]
                self.assertTrue(page["cercles"], f"{nom} : aucun cercle d'articulation relevé")
                self.assertEqual(mp.controler(page), [])


DOSSIER_4 = RACINE / "content/rendus/FR3DV2-4-passe-4"
PLANCHES_4 = [f"{v}-max-{s}.png" for s in ("colonne", "cou") for v in ("face", "trois-quarts", "profil")]


class Enveloppe(unittest.TestCase):
    """FR3DV2-4 étape 4, retour de Tony : aucune boîte sur la figure ni à moins de la garde, aucun trait sur le
    tronc / bassin / cuisse, cercles plafonnés à 1,6 x R_CERCLE. Chaque règle a son rouge."""

    def masque(self):
        # figure : un rectangle de 40 x 60 px en (100..140, 100..160), image 400 x 300, cases de 1 px
        return et.Masque([[100 <= i < 140 and 100 <= j < 160 for i in range(400)] for j in range(300)], echelle=1)

    def page(self, **k):
        p = {"largeur_px": 400, "hauteur_px": 300, "cercles": [], "textes": [], "plaques": []}
        p.update(k)
        return p

    def test_boite_hors_figure(self):
        m = self.masque()
        loin = self.page(textes=[{"texte": "flexion 82,0°", "boite": [200, 100, 260, 120]}])
        self.assertEqual(mp.boites_sur_figure(loin, m.occupe, 12), [])

    def test_boite_sur_la_figure_ou_dans_la_garde_echoue(self):
        m = self.masque()
        dessus = self.page(textes=[{"texte": "flexion 82,0°", "boite": [110, 110, 170, 130]}])
        garde = self.page(plaques=[[150, 110, 200, 130]])   # à 10 px de la figure : dans la garde de 12 px
        self.assertTrue(mp.boites_sur_figure(dessus, m.occupe, 12))
        self.assertTrue(mp.boites_sur_figure(garde, m.occupe, 12))

    def test_trait(self):
        m = self.masque()
        self.assertEqual(mp.trait_sur_figure_px((200, 50), (145, 50), m.occupe, 6), 0.0)
        self.assertGreater(mp.trait_sur_figure_px((200, 130), (60, 130), m.occupe, 6), 30.0)   # barre la figure
        self.assertEqual(mp.trait_sur_figure_px((200, 130), (136, 130), m.occupe, 6), 0.0)    # touche au bout seulement

    def test_controleur_voit_l_enveloppe_et_le_plafond(self):
        ok = self.page(cercles=[{"role": "zone", "centre": [120, 130], "rayon": 100}], r_cercle_px=70,
                       enveloppe={"boites_sur_figure": [], "traits": [{"cle": "a", "px_sur_figure": 0}]})
        self.assertEqual(mp.controler(ok), [])
        trop = dict(ok, cercles=[{"role": "zone", "centre": [120, 130], "rayon": 140}])
        barre = dict(ok, enveloppe={"boites_sur_figure": [], "traits": [{"cle": "a", "px_sur_figure": 40}]})
        dessus = dict(ok, enveloppe={"boites_sur_figure": ["texte « x » sur la figure"], "traits": []})
        for p in (trop, barre, dessus):
            self.assertTrue(mp.controler(p))

    def test_placer_autour_ne_barre_pas_la_figure(self):
        m = self.masque()
        d = [{"cle": "v", "texte": "x", "largeur": 40, "lignes": 1, "cible": (120, 130), "rayon": 8, "cote": "gauche"}]
        e = et.placer_autour(d, 400, 300, 20, masque=m, masque_traits=m, retrait_trait=30)[0]
        self.assertEqual(mp.trait_sur_figure_px(e.trait[0], e.trait[1], m.occupe, 30), 0.0)


class PlanchesEtape4(unittest.TestCase):
    """Les six planches de l'étape 4, relevées au rendu : cercles vides, rien sur la figure, traits hors du tronc."""

    @classmethod
    def setUpClass(cls):
        f = DOSSIER_4 / "mise_en_page.json"
        cls.mep = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else None

    def test_six_planches_conformes(self):
        if self.mep is None:
            self.skipTest("mise_en_page.json de l'étape 4 absent")
        self.assertEqual(sorted(self.mep["planches"]), sorted(PLANCHES_4))
        rendu = json.loads((DOSSIER_4 / "rendu.json").read_text(encoding="utf-8"))
        self.assertEqual(rendu["jeton"], self.mep["jeton"], "mise_en_page.json et les PNG ne sont pas du même passage")
        for nom in PLANCHES_4:
            with self.subTest(planche=nom):
                page = self.mep["planches"][nom]
                self.assertIn("enveloppe", page)
                self.assertTrue(page["cercles"])
                self.assertEqual(mp.controler(page), [])


if __name__ == "__main__":
    unittest.main()
