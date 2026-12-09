"""FR3DV2-4 étape 8, passe 9 : planche de repos du bras, avant (main de Dummy 13, abduction 10,5°) / après (B5, 7,0°).

Contrôlé sans Blender, sur ce que fr3d/blender/planche_repos_bras.py a écrit au même passage que les PNG
(`mise_en_page-repos-bras.json`, `rendu-repos-bras.json`, fr3d/articulations/mesures_repos_bras.json) : mise en page de
docs/PUBLIER.md § 3bis (cercle vide <= 1,6 × R_CERCLE, étiquette dans la marge, garde de 12 px, trait court qui ne
traverse ni tronc ni cuisse), cercle qui entoure bien l'espace mesuré (témoins dans le disque), angles lus dans
l'artefact de scene_jambes (aucune mesure changée), 128 échantillons, PNG maître + -web.jpg de 1 600 px.
"""
import json
import struct
import unittest
from pathlib import Path

from fr3d.render import mise_en_page as mp
from fr3d.render import vues

RACINE = Path(__file__).resolve().parents[1]
DOSSIER = RACINE / "content/rendus/FR3DV2-4-passe-9"
ARTEFACT = RACINE / "fr3d/articulations/mesures_repos_bras.json"
PLANCHES = ["face-repos-bras.png", "trois-quarts-repos-bras.png"]
SCRIPT = "fr3d/blender/planche_repos_bras.py"


def lire(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def fr(v, n):
    return f"{v:.{n}f}".replace(".", ",")


def largeur_png(p) -> int:
    return struct.unpack(">I", Path(p).read_bytes()[16:20])[0]


def largeur_jpeg(p) -> int:
    b = Path(p).read_bytes()
    i = 2
    while i < len(b):
        if b[i] != 0xFF:
            raise ValueError("JPEG illisible")
        m, n = b[i + 1], struct.unpack(">H", b[i + 2:i + 4])[0]
        if m in (0xC0, 0xC1, 0xC2):
            return struct.unpack(">H", b[i + 7:i + 9])[0]
        i += 2 + n
    raise ValueError("pas de SOF")


class ControleTemoins(unittest.TestCase):
    """Le contrôle `controler_temoins` lui-même : son rouge."""

    def page(self, points, centre=(500, 300), avec_temoins=True):
        p = {"cercles": [{"role": "espace bras-corps", "centre": list(centre), "rayon": 70}]}
        if avec_temoins:
            p["temoins"] = [{"corps": "apres", "cote": "L", "cercle": 0, "points": points}]
        return p

    def test_vert(self):
        self.assertEqual(mp.controler_temoins(self.page([[490, 300], [510, 302]])), [])

    def test_rouge_cercle_a_cote_de_l_espace_mesure(self):
        err = mp.controler_temoins(self.page([[490, 300], [510, 302]], centre=(600, 300)))
        self.assertTrue(any("n'entoure pas l'espace mesuré" in e for e in err), err)

    def test_rouge_cercle_sans_temoins(self):
        err = mp.controler_temoins(self.page([], avec_temoins=False))
        self.assertTrue(any("sans témoins" in e for e in err), err)

    def test_rouge_temoins_d_un_cercle_absent(self):
        p = self.page([[490, 300], [510, 302]])
        p["temoins"][0]["cercle"] = 3
        self.assertTrue(any("absent" in e for e in mp.controler_temoins(p)))


class PlancheReposBras(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mep = lire(DOSSIER / "mise_en_page-repos-bras.json")
        cls.rendu = lire(DOSSIER / "rendu-repos-bras.json")
        cls.art = lire(ARTEFACT)

    def test_meme_passage_128_echantillons(self):
        self.assertEqual(self.mep["script"], SCRIPT)
        self.assertEqual(self.rendu["script"], SCRIPT)
        self.assertEqual(self.rendu["jeton"], self.mep["jeton"], "mise en page et PNG pas du même passage")
        self.assertEqual(self.art["jeton"], self.mep["jeton"], "mesures et PNG pas du même passage")
        self.assertEqual(self.rendu["echantillons"], 128)
        self.assertEqual(sorted(p["fichier"] for p in self.rendu["planches"]), sorted(PLANCHES))
        self.assertEqual(sorted(self.mep["planches"]), sorted(PLANCHES))

    def test_fichiers_maitre_et_web(self):
        for nom in PLANCHES:
            with self.subTest(planche=nom):
                self.assertEqual(largeur_png(DOSSIER / nom), 2880)
                self.assertEqual(largeur_jpeg(DOSSIER / nom.replace(".png", "-web.jpg")), 1600)

    def test_mise_en_page_garde_12_px(self):
        for nom in PLANCHES:
            with self.subTest(planche=nom):
                page = self.mep["planches"][nom]
                self.assertEqual(page["enveloppe"]["garde_px"], 12.0)
                self.assertEqual(page["enveloppe"]["boites_sur_figure"], [])
                self.assertEqual(len([c for c in page["cercles"] if c["role"] == "espace bras-corps"]), 2)
                self.assertEqual(mp.controler(page), [])
                self.assertEqual(mp.controler_temoins(page), [])
                self.assertEqual(len(page["traits"]), 2)

    def test_angles_lus_dans_l_artefact_de_scene_jambes(self):
        """Aucune mesure changée au passage de la planche : l'« avant » est celui de mesures_c1_c3.json ; l'« après »
        (7,0°) est celui de la main B5 de la passe 9. FR3DV2-29 passe 2 (P1 et l'auriculaire, main plus longue) : la scène
        des jambes rejouée pose désormais 7,5° ; la planche publiée (passe 9, gelée : aucun re-rendu en place) reste
        celle de sa main — HISTORIQUE, écrit ici, pas re-rendue."""
        dd = lire(RACINE / "fr3d/articulations/mesures_c1_c3.json")["avant_apres"]["deltas"]
        for c in ("L", "R"):
            d = dd[f"butees/C1_hanche/{c}/abduction/bras/abduction_epaule_posee_deg"]
            self.assertEqual(self.art["mesures"]["avant"][c]["abduction_epaule_deg"], d["avant"])
            self.assertEqual(self.art["mesures"]["apres"][c]["abduction_epaule_deg"], 7.0)
        self.assertEqual((d["avant"], d["apres"]), (10.5, 7.5))

    def test_ossatures_sans_coque_sans_contact(self):
        o = self.art["ossatures"]
        self.assertEqual((o["avant"]["main"], o["avant"]["droite"]), ("dummy13", "copie"))
        self.assertEqual((o["apres"]["main"], o["apres"]["droite"]), ("b5", "miroir"))
        self.assertEqual(self.art["coques_dans_la_scene"], [])
        self.assertEqual(self.art["erreurs"], [])
        for k in ("avant", "apres"):
            self.assertEqual(self.art["mesures"][k]["contacts_inattendus"], [])
            for c in ("L", "R"):
                self.assertGreater(self.art["mesures"][k][c]["cm"], 0)

    def test_etiquettes_portent_la_valeur_de_l_artefact(self):
        for nom in PLANCHES:
            textes = [t["texte"] for t in self.mep["planches"][nom]["textes"]]
            for k in ("avant", "apres"):
                m = self.art["mesures"][k]["L"]
                with self.subTest(planche=nom, corps=k):
                    self.assertTrue(any(t.startswith("G : ") and f"{fr(m['cm'], 2)} cm" in t
                                        and f"{fr(m['bras_verticale_frontal_deg']['pose_deg'], 1)}°" in t
                                        for t in textes), textes)

    def test_publiee_dans_rendus_yaml_et_vue_controlee(self):
        meta = vues.lire_rendus_yaml((DOSSIER / "rendus.yaml").read_text(encoding="utf-8"))
        p = {x["fichier"]: x for x in meta["planches"]}
        for nom in PLANCHES:
            self.assertIn(nom, p)
            self.assertEqual(p[nom]["vue"], nom.split("-repos")[0])
            self.assertEqual(p[nom].get("script"), SCRIPT)
        lignes, err, _ = vues.controler(RACINE)
        self.assertEqual([e for e in err if "-repos-bras.png" in e], [])
        self.assertEqual(len([x for x in lignes if "-repos-bras.png" in x and x.endswith("OK")]), 2)


if __name__ == "__main__":
    unittest.main()
