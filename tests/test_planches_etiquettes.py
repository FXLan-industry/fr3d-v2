"""Planches FR3DV2-4 passe 3 : le cercle d'une articulation reste vide, aucun libellé n'en chevauche un autre.

La mise en page est relevée par le script de rendu (`mise_en_page.json`, écrit au même passage que les PNG) ;
ce test la contrôle sans Blender, planche par planche (fr3d/render/mise_en_page.py).
"""
import json
import math
import unittest
from pathlib import Path

from fr3d.render import etiquettes as et
from fr3d.render import mise_en_page as mp

RACINE = Path(__file__).resolve().parents[1]
DOSSIER = RACINE / "content/rendus/FR3DV2-4-passe-3"
PLANCHES = [f"{v}-max-{s}.png" for s in ("epaule", "poignet") for v in ("face", "trois-quarts", "profil")]


class Controleur(unittest.TestCase):
    """Le contrôle lui-même : il voit un texte dans un cercle, une plaque sur un cercle, deux libellés superposés."""

    def page(self, textes=(), plaques=(), rayon=80, traits=(), polygones=()):
        return {"largeur_px": 1000, "hauteur_px": 600, "rayon_ref": 80,
                "cercles": [{"role": "articulation", "centre": [500, 300], "rayon": rayon}],
                "textes": [{"texte": f"t{i}", "boite": b} for i, b in enumerate(textes)], "plaques": list(plaques),
                "traits": list(traits), "polygones": list(polygones)}

    def trait(self, de, a=(580, 300), centre=(500, 300), rayon=80):
        return {"texte": "G flexion", "de": list(de), "a": list(a), "centre": list(centre), "rayon": rayon}

    def test_cercle_trop_grand(self):
        self.assertEqual(mp.controler(self.page(rayon=128)), [])           # 1,6 × 80 = 128
        self.assertTrue(any("rayon" in e for e in mp.controler(self.page(rayon=129))))

    def test_trait_trop_long(self):
        # vers la droite : bord du cercle à 580, cadre à 1000 -> au plus 210 px
        self.assertEqual(mp.controler(self.page(traits=[self.trait((790, 300))])), [])
        self.assertTrue(any("px >" in e for e in mp.controler(self.page(traits=[self.trait((800, 300))]))))

    def test_trait_qui_traverse_le_tronc(self):
        tronc = {"nom": "tronc (corps 0)", "points": [[650, 200], [700, 200], [700, 400], [650, 400]]}
        self.assertTrue(any("traverse tronc" in e for e in
                            mp.controler(self.page(traits=[self.trait((750, 300))], polygones=[tronc]))))
        # la partie du trait dans le cercle désigné ne compte pas (flèche vers une pièce devant le torse)
        dans = {"nom": "tronc (corps 0)", "points": [[540, 280], [560, 280], [560, 320], [540, 320]]}
        self.assertEqual(mp.controler(self.page(traits=[self.trait((640, 300), a=(550, 300))], polygones=[dans])), [])

    def test_enveloppe_et_point_dans_polygone(self):
        env = mp.enveloppe_convexe([(0, 0), (10, 0), (10, 10), (0, 10), (5, 5), (5, 0)])
        self.assertEqual(len(env), 4)
        self.assertTrue(mp.dans_polygone((5, 5), env))
        self.assertFalse(mp.dans_polygone((15, 5), env))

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
        return {"largeur_px": 1000, "hauteur_px": 600, "rayon_ref": 100,
                "cercles": [{"centre": c, "rayon": r} for c, r in cercles],
                "textes": [{"texte": e.texte, "boite": list(e.boite)} for e in places], "plaques": [],
                "traits": [{"texte": e.texte, "de": list(e.trait[0]), "a": list(e.trait[1]), "centre": list(e.point),
                            "rayon": 100} for e in places], "polygones": []}

    def test_trait_court_et_hors_du_tronc(self):
        """Pas de place à gauche du cercle (bord du cadre) : l'étiquette ne traverse pas le tronc, elle passe
        au-dessus ou au-dessous."""
        cercles = [((150, 300), 80)]
        tronc = [[240, 100], [400, 100], [400, 550], [240, 550]]
        d = [{"cle": "D", "texte": "D extension 72,0°", "largeur": 170, "lignes": 1, "cible": (150, 300),
              "rayon": 80, "cote": "droite"}]
        e, = et.placer_autour(d, 1000, 600, 30, cercles=cercles, polygones=[tronc])
        de, a = mp.hors_disque(*e.trait, (150, 300), 80)
        self.assertFalse(mp.segment_traverse(de, a, tronc))
        self.assertLessEqual(math.dist(de, a), mp.longueur_max_trait((150, 300), 80, e.trait[0], 1000, 600) + 0.5)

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
    """FR3DV2-4 étape 4, retour de Tony : aucune boîte d'annotation sur la figure projetée ni à moins de la garde
    (le reste — cercles bornés, traits courts hors du tronc et des cuisses — est contrôlé par les règles de main)."""

    def masque(self):
        # figure : un rectangle de 40 x 60 px en (100..140, 100..160), image 400 x 300, cases de 1 px
        return et.Masque([[100 <= i < 140 and 100 <= j < 160 for i in range(400)] for j in range(300)], echelle=1)

    def page(self, **k):
        p = {"largeur_px": 400, "hauteur_px": 300, "rayon_ref": 70, "cercles": [], "textes": [], "plaques": [],
             "traits": [], "polygones": []}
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

    def test_controleur_lit_l_enveloppe(self):
        ok = self.page(enveloppe={"boites_sur_figure": []})
        self.assertEqual(mp.controler(ok), [])
        self.assertTrue(mp.controler(self.page(enveloppe={"boites_sur_figure": ["texte « x » sur la figure"]})))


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


DOSSIER_5 = RACINE / "content/rendus/FR3DV2-4-passe-5"
PLANCHES_5 = ["face-repos-hanche.png", "profil-repos-hanche.png"]


class PlanchesEtape5(unittest.TestCase):
    """Les planches de la PR A (centre de hanche, avant / après) : cercles vides, garde de 12 px autour de la
    figure, traits hors du tronc et des cuisses, mise en page du même passage que les PNG."""

    def test_planches_conformes(self):
        mep = json.loads((DOSSIER_5 / "mise_en_page.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(mep["planches"]), sorted(PLANCHES_5))
        rendu = json.loads((DOSSIER_5 / "rendu.json").read_text(encoding="utf-8"))
        self.assertEqual(rendu["jeton"], mep["jeton"], "mise_en_page.json et les PNG ne sont pas du même passage")
        self.assertEqual(sorted(p["fichier"] for p in rendu["planches"]), sorted(PLANCHES_5))
        for nom in PLANCHES_5:
            with self.subTest(planche=nom):
                page = mep["planches"][nom]
                self.assertEqual(page["enveloppe"]["garde_px"], 12.0)
                self.assertEqual(page["enveloppe"]["boites_sur_figure"], [])
                self.assertEqual(len(page["cercles"]), 2)
                self.assertEqual(mp.controler(page), [])


DOSSIER_6 = RACINE / "content/rendus/FR3DV2-4-passe-6"
PLANCHES_6 = ([f"{v}-max-{s}.png" for s in ("hanche", "jambe") for v in ("face", "trois-quarts", "profil")]
              + [f"{v}-{p}-{s}.png" for s, p in (("assise", 90), ("genoux", 140), ("fente", 90))
                 for v in ("face", "trois-quarts", "profil")])


class PlanchesEtape5PrB(unittest.TestCase):
    """Les planches de la PR B (hanche ; genou + cheville ; trois poses fonctionnelles) : cercles vides bornés,
    étiquettes dans la marge grise, garde de 12 px autour de la figure, traits hors du tronc, du bassin et des
    cuisses, mise en page du même passage que les PNG, 128 échantillons."""

    def test_planches_conformes(self):
        mep = json.loads((DOSSIER_6 / "mise_en_page.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(mep["planches"]), sorted(PLANCHES_6))
        rendu = json.loads((DOSSIER_6 / "rendu.json").read_text(encoding="utf-8"))
        self.assertEqual(rendu["jeton"], mep["jeton"], "mise_en_page.json et les PNG ne sont pas du même passage")
        self.assertEqual(rendu["echantillons"], 128)
        self.assertEqual(sorted(p["fichier"] for p in rendu["planches"]), sorted(PLANCHES_6))
        for nom in PLANCHES_6:
            with self.subTest(planche=nom):
                page = mep["planches"][nom]
                self.assertEqual(page["enveloppe"]["garde_px"], 12.0)
                self.assertEqual(page["enveloppe"]["boites_sur_figure"], [])
                self.assertTrue(page["cercles"])
                self.assertEqual(mp.controler(page), [])
                self.assertTrue((DOSSIER_6 / nom).is_file())
                self.assertTrue((DOSSIER_6 / nom.replace(".png", "-web.jpg")).is_file())


DOSSIER_7 = RACINE / "content/rendus/FR3DV2-4-passe-7"
PLANCHES_7 = [f"{v}-max-orteils.png" for v in ("face", "trois-quarts", "profil")] + ["profil-60-orteils.png"]


class PlanchesEtape6Orteils(unittest.TestCase):
    """Les planches de l'étape 6 (C4) : la mise en page de l'étape 5, plus un encart du pied par corps posé, dans la
    marge grise, à échelle fixe, où les orteils dépassent 12 px dans l'image -web."""

    def test_planches_conformes(self):
        mep = json.loads((DOSSIER_7 / "mise_en_page.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(mep["planches"]), sorted(PLANCHES_7))
        rendu = json.loads((DOSSIER_7 / "rendu.json").read_text(encoding="utf-8"))
        self.assertEqual(rendu["jeton"], mep["jeton"], "mise_en_page.json et les PNG ne sont pas du même passage")
        self.assertEqual(rendu["echantillons"], 128)
        facteurs = set()
        for nom in PLANCHES_7:
            with self.subTest(planche=nom):
                page = mep["planches"][nom]
                self.assertEqual(page["enveloppe"]["garde_px"], 12.0)
                self.assertEqual(page["enveloppe"]["boites_sur_figure"], [])
                self.assertTrue(page["cercles"])
                self.assertEqual(len(page["encarts"]), 2)
                self.assertEqual(mp.controler(page), [])
                for e in page["encarts"]:
                    self.assertGreater(e["orteils_px_web"], mp.SEUIL_PX_WEB)
                    self.assertLess(e["orteils_px_web_sans_encart"], mp.SEUIL_PX_WEB)   # le problème que l'encart règle
                    facteurs.add(e["facteur"])
                self.assertTrue((DOSSIER_7 / nom).is_file())
                self.assertTrue((DOSSIER_7 / nom.replace(".png", "-web.jpg")).is_file())
        self.assertEqual(facteurs, {mep["facteur_encart"]})   # échelle fixe pour toute la passe

    def test_rouge_encart(self):
        mep = json.loads((DOSSIER_7 / "mise_en_page.json").read_text(encoding="utf-8"))
        page = json.loads(json.dumps(mep["planches"]["profil-60-orteils.png"]))
        page["encarts"][0]["orteils_px_web"] = 10.0          # sans agrandissement suffisant
        page["encarts"][1]["sur_figure"] = True              # encart posé sur le modèle
        page["encarts"][1]["boite"][2] = page["largeur_px"] + 5
        e = mp.controler_encarts(page)
        self.assertTrue(any("pas au-delà de 12" in x for x in e))
        self.assertTrue(any("marge grise" in x for x in e))
        self.assertTrue(any("sort du cadre" in x for x in e))


DOSSIER_9 = RACINE / "content/rendus/FR3DV2-4-passe-9"
PLANCHES_9 = [f"{v}-max-{s}.png" for s in ("epaule", "poignet", "colonne", "cou") for v in ("face", "trois-quarts", "profil")]


class PlanchesPasse9(unittest.TestCase):
    """FR3DV2-4 étape 8, PR B : la passe 9 (épaule / poignet et colonne / cou rendus avec l'ossature actuelle — main
    B5, hanche à −9,70 cm), nouvelle passe : les passes 3 et 4 ne sont pas re-rendues. Cercles vides bornés, étiquettes
    dans la marge, garde de 12 px, traits hors du corps, même passage que les PNG (un jeton pour les deux scripts),
    128 échantillons, PNG maître + -web.jpg."""

    def test_planches_conformes(self):
        mep = json.loads((DOSSIER_9 / "mise_en_page.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(mep["planches"]), sorted(PLANCHES_9))
        self.assertEqual(sorted(mep["script"]), ["fr3d/blender/rendu_colonne_cou.py",
                                                 "fr3d/blender/rendu_epaule_poignet.py"])
        rendu = json.loads((DOSSIER_9 / "rendu.json").read_text(encoding="utf-8"))
        self.assertEqual(rendu["jeton"], mep["jeton"], "mise_en_page.json et les PNG ne sont pas du même passage")
        self.assertEqual(rendu["echantillons"], 128)
        self.assertEqual(sorted(p["fichier"] for p in rendu["planches"]), sorted(PLANCHES_9))
        for nom in PLANCHES_9:
            with self.subTest(planche=nom):
                page = mep["planches"][nom]
                self.assertEqual(page["enveloppe"]["garde_px"], 12.0)
                self.assertEqual(page["enveloppe"]["boites_sur_figure"], [])
                self.assertTrue(page["cercles"])
                self.assertEqual(mp.controler(page), [])
                self.assertTrue((DOSSIER_9 / nom).is_file())
                self.assertTrue((DOSSIER_9 / nom.replace(".png", "-web.jpg")).is_file())

    def test_passes_3_et_4_intactes(self):
        """Les planches publiées des passes 3 et 4 citent leur commit : elles ne sont pas re-rendues en place."""
        for d, n, jeton in ((DOSSIER, "59b5571", "2026-12-07T19:59:31"), (DOSSIER_4, "b97434a", "2026-12-07T21:29:49")):
            y = (d / "rendus.yaml").read_text(encoding="utf-8")
            self.assertIn(f"commit: {n}", y)
            # le jeton du passage de rendu publié : un re-rendu en place le changerait
            self.assertEqual(json.loads((d / "rendu.json").read_text(encoding="utf-8"))["jeton"], jeton)


if __name__ == "__main__":
    unittest.main()
