"""FR3DV2-4 étape 8, PR C : vue triée des dégagements, bornes des « indéterminée », cadre des planches sur l'ossature,
planche d'ensemble, passes 1 à 9 gelées, passe 10 publiée. Chaque contrôle a son rouge (docs/FR3DV2-4-etape8-pr-c.md
§ 8)."""
import copy
import json
import shutil
import struct
import tempfile
import unittest
from pathlib import Path

from fr3d.checks import degagement as cd
from fr3d.render import cadrage as cg
from fr3d.render import publiees, vues
from fr3d.render.planches import VUES

RACINE = Path(__file__).resolve().parents[1]
DOSSIER_10 = RACINE / "content/rendus/FR3DV2-4-passe-10"
ARTEFACT_10 = RACINE / vues.PASSE_10
# L'écart « indéterminée » de la table. PR B : C1 D extension (D13_thigh.R / main_paume.R), bornée à 1e-4 cm.
# FR3DV2-26 (pouce au repos dans le constructeur commun, scène des jambes rejouée) : le segment main / cuisse passe sur
# le pouce ; l'extension devient « main », la rotation interne D devient « indéterminée » (miroir +0,0494 cm).
CLE_INDET = ("C1_hanche", "R", "rotation_interne", "D13_thigh.R / FR2_sq_main_pouce_mcp_joue_r.R")


def lire(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def table():
    return lire(RACINE / cd.TABLE)


def entree(t, cle=CLE_INDET):
    m, c, mv, p = cle
    return t["table"][m][c][mv][p]


class VueTriee(unittest.TestCase):
    def test_vue_a_jour_et_triee(self):
        t = table()
        texte = (RACINE / cd.VUE).read_text(encoding="utf-8").replace("\r\n", "\n")
        self.assertEqual(texte, cd.vue_texte(t))
        cms = [float(ligne.split("|")[2]) for ligne in texte.splitlines()
               if ligne.startswith("| ") and ligne.split("|")[1].strip().isdigit() and ligne.split("|")[2].strip()
               != "contact"]
        self.assertEqual(cms, sorted(cms))
        self.assertEqual(sum(1 for ligne in texte.splitlines() if ligne.startswith("| ")
                             and ligne.split("|")[1].strip().isdigit()), 338)
        # FR3DV2-30 § 17.6 : 326 -> 338 avec la charnière compacte — aux butées voisines des cinq charnières de la
        # famille, la pièce la plus proche (main) et celle du segment voisin ne sont plus la même paire (ce sont des
        # phalanges, la compacte est à l'intérieur) : 12 paires de plus, des deux côtés

    def test_rouge_vue_perimee(self):
        """La vue n'est qu'un tri : un chiffre changé dans la table la rend différente (le build échoue)."""
        t = table()
        e = entree(t, ("B3_coude", "L", "flexion", "D13_forearm.L / D13_upper_arm.L"))
        avant = cd.vue_texte(t)
        e["cm"] = 0.5
        self.assertNotEqual(cd.vue_texte(t), avant)

    def test_une_ligne_par_entree_rien_d_autre(self):
        t = table()
        paires = {f"`{e['paire']}`" for e in cd.entrees(t)}
        for ligne in cd.vue_texte(t).splitlines():
            if ligne.startswith("| ") and ligne.split("|")[1].strip().isdigit():
                self.assertIn(ligne.split("|")[6].strip(), paires)


class BorneIndeterminee(unittest.TestCase):
    def test_la_ligne_de_la_table_porte_la_borne(self):
        d = entree(table())["avant_apres"]["segment"]
        self.assertEqual(d["cause"], "indéterminée")
        self.assertEqual(d["libelle"], "indéterminée, bornée à 4e-2 cm")
        self.assertEqual(d["borne_cm"], 0.0346)
        self.assertIn("indéterminée, bornée à 4e-2 cm", (RACINE / cd.VUE).read_text(encoding="utf-8"))

    def test_indeterminees_bornes_mesurees(self):
        """Les écarts « indéterminée » en cm, mesurés : C1 D rotation interne, segment main / cuisse. FR3DV2-26 (rejeu
        des jambes) : 3,3893 -> 6,182 (main) -> 6,2314 (miroir), part miroir 0,0494 : 5e-2 cm. FR3DV2-29 passe 2 (P1 et
        auriculaire, la main a changé) : 3,3893 -> 6,1743 -> 6,2322, part miroir 0,0579 : 6e-2 cm (butée et
        dégagement). PR B : C1 D extension 1e-4 / 1e-4, fente D 4e-4 — devenues « main » (le pouce est la pièce la plus
        proche). FR3DV2-24 (rejeu de scene_jambes sur la main de clôture de FR3DV2-27, docs/FR3DV2-24-enveloppes.md
        § 7.11) : 3,3893 -> 6,1329 -> 6,1675, part miroir 0,0346 : 4e-2 cm (butée et dégagement) — valeur mesurée, pas
        une tolérance."""
        x = {i["feuille"]: i["libelle"] for i in cd.indeterminees(RACINE)}
        self.assertEqual(x, {"butees/C1_hanche/R/rotation_interne/segment_cm": "indéterminée, bornée à 4e-2 cm",
                             "degagement/C1_hanche/R/rotation_interne/segment_cm": "indéterminée, bornée à 4e-2 cm"})

    def test_ni_paire_ni_fraction_de_h_bornees(self):
        """Un écart « indéterminée » non chiffré (nom de paire, A1-A4 repos : G et D ex aequo) ou en fraction de H
        (segment_H) existe dans les artefacts, mais n'est pas borné en cm : il ne fait pas planter la liste et n'y est
        pas (sa distance en cm porte la borne)."""
        a14 = lire(RACINE / "fr3d/articulations/mesures_a1_a4.json")["avant_apres"]["deltas"]
        c13 = lire(RACINE / "fr3d/articulations/mesures_c1_c3.json")["avant_apres"]["deltas"]
        paire = "repos/paires_les_plus_proches/haut_du_corps_bas_du_corps"
        frac = "degagement/C1_hanche/R/rotation_interne/segment_H"
        self.assertEqual((a14[paire]["cause"], "part_miroir" in a14[paire]), ("indéterminée", False))
        self.assertEqual(c13[frac]["cause"], "indéterminée")
        feuilles = {i["feuille"] for i in cd.indeterminees(RACINE)}
        self.assertNotIn(paire, feuilles)
        self.assertNotIn(frac, feuilles)

    def test_rouge_etiquette_seule(self):
        e = copy.deepcopy(entree(table()))
        e["avant_apres"]["segment"]["libelle"] = "indéterminée"
        self.assertTrue(any("libellé" in x for x in cd.controler_avant_apres(e)))

    def test_rouge_borne_absente(self):
        e = copy.deepcopy(entree(table()))
        del e["avant_apres"]["segment"]["borne_cm"]
        self.assertTrue(any("sans borne" in x for x in cd.controler_avant_apres(e)))

    def test_rouge_borne_fausse(self):
        e = copy.deepcopy(entree(table()))
        e["avant_apres"]["segment"]["borne_cm"] = 0.00001
        self.assertTrue(cd.controler_avant_apres(e))

    def test_rouge_le_controle_de_table_le_voit(self):
        t = table()
        entree(t)["avant_apres"]["segment"]["libelle"] = "indéterminée"
        self.assertTrue(any("bornée" in x for x in cd.controler(t, {})))

    def test_notation(self):
        self.assertEqual([cd.notation(x) for x in (1e-4, 4e-4, 2.5e-3, 1.4e-4, 9.5e-4)],
                         ["1e-4", "4e-4", "3e-3", "2e-4", "1e-3"])   # vers le haut : une borne ne s'arrondit pas en bas


def points_ossature():
    """Un squelette réduit : deux os et une pièce de module (sources nommées comme dans les planches)."""
    return {"FR2_os_tete": [(0.0, -11.37, 144.99), (0.0, -11.37, 160.0)],
            "FR2_os_tibia.L": [(9.45, -7.26, 42.0), (9.45, -5.63, 8.27)],
            "FR2_sq_cheville_avant_pied.L": [(9.0, -10.0, 1.0), (10.0, -18.0, 2.0)]}


class Cadre(unittest.TestCase):
    def test_cadre_sur_l_ossature(self):
        c = cg.cadre(points_ossature(), VUES["face"], (1440, 1640))
        self.assertEqual((c["source"], c["pieces_provisoires"]), ("ossature", []))
        k = c["echelle_cm"] / 1640
        self.assertGreaterEqual((1640 - cg.RESERVE_HAUT_PX - cg.RESERVE_BAS_PX) * k, 159.0 * (1 + 2 * cg.MARGE_RELATIVE))

    def test_rouge_piece_provisoire_dans_le_cadre(self):
        p = points_ossature()
        p["D13_thigh.L"] = [(30.0, 0.0, 60.0)]
        with self.assertRaises(ValueError):
            cg.cadre(p, VUES["face"], (1440, 1640))

    def camera(self):
        c = cg.cadre(points_ossature(), VUES["face"], (1440, 1640))
        c["marge_figure_px"] = {"min": 160.0}
        return {"objet": "x", "ortho_scale_cm": c["echelle_cm"], "cadre": c}

    def test_vert(self):
        self.assertEqual(cg.controler_camera("p", self.camera()), [])

    def test_rouge_cadre_absent(self):
        """Une caméra cadrée à l'ancienne (pièces de Dummy 13, sans bloc cadre) : rouge."""
        cam = self.camera()
        del cam["cadre"]
        self.assertTrue(cg.controler_camera("p", cam))

    def test_rouge_cadre_qui_cite_une_piece_provisoire(self):
        cam = self.camera()
        cam["cadre"]["pieces_provisoires"] = ["D13_hand.L"]
        self.assertTrue(cg.controler_camera("p", cam))

    def test_rouge_marge_mesuree_insuffisante(self):
        cam = self.camera()
        cam["cadre"]["marge_figure_px"] = {"min": 12.0}
        self.assertTrue(any("du bord" in x for x in cg.controler_camera("p", cam)))

    def test_rouge_recadrage_a_la_main(self):
        """L'ancienne pratique (--marge-cadrage 1.25) : échelle de la caméra ≠ échelle du cadre."""
        cam = self.camera()
        cam["ortho_scale_cm"] *= 1.25
        self.assertTrue(any("à la main" in x for x in cg.controler_camera("p", cam)))

    def test_marge_figure(self):
        occ = [[False] * 10 for _ in range(10)]
        occ[3][2] = occ[6][7] = True
        self.assertEqual(cg.marge_figure_px(occ, 4.0), {"gauche": 8.0, "droite": 8.0, "haut": 12.0, "bas": 12.0,
                                                         "min": 8.0})

    def test_passes_historiques(self):
        self.assertIn("FR3DV2-4-passe-9", cg.PASSES_HISTORIQUES)
        self.assertNotIn("FR3DV2-4-passe-10", cg.PASSES_HISTORIQUES)


class Ensemble(unittest.TestCase):
    META = {"planches": [{"fichier": f"{v}-repos-ossature.png", "vue": v} for v in ("face", "trois-quarts", "profil")]}
    COMP = [f"{v}-repos-ossature.png" for v in ("face", "trois-quarts", "profil")]

    def cams(self):
        return {f"{v}-repos-ossature.png": {"matrice": vues.rotation_camera(VUES[v])}
                for v in ("face", "trois-quarts", "profil")}

    def p(self, **k):
        return {"fichier": "planche-ensemble-ossature.png", "vue": "face", "legende": "les trois vues", **k}

    def test_vert(self):
        self.assertEqual(vues.controler_ensemble("x", self.p(), self.COMP, self.META, self.cams())[1], [])

    def test_rouge_composante_non_publiee(self):
        """Une planche d'ensemble ne remplace jamais les vues individuelles (PUBLIER § 3)."""
        meta = {"planches": self.META["planches"][:2]}
        self.assertTrue(vues.controler_ensemble("x", self.p(), self.COMP, meta, self.cams())[1])

    def test_rouge_composante_de_dos(self):
        cams = self.cams()
        cams["profil-repos-ossature.png"]["matrice"] = vues.rotation_camera(VUES["dos"])
        self.assertTrue(vues.controler_ensemble("x", self.p(), self.COMP, self.META, cams)[1])

    def test_rouge_legende_qui_cite_une_autre_vue(self):
        self.assertTrue(vues.controler_ensemble("x", self.p(legende="vue de dos"), self.COMP, self.META,
                                                self.cams())[1])


class PassesGelees(unittest.TestCase):
    def test_passes_1_a_9_intactes(self):
        lignes, err = publiees.controler(RACINE)
        self.assertEqual(err, [])
        self.assertIn("142 images", lignes[0])

    def test_rouge_re_rendu_en_place(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = Path(tmp)
            for passe in cg.PASSES_HISTORIQUES:
                (r / "content/rendus" / passe).mkdir(parents=True)
            f = r / "content/rendus/FR3DV2-4-passe-1/face-repos-coude.png"
            f.write_bytes(b"png publie")
            (r / "fr3d/ligne_de_base").mkdir(parents=True)
            publiees.ecrire(r)
            self.assertEqual(publiees.controler(r)[1], [])
            f.write_bytes(b"png re-rendu")
            self.assertTrue(any("re-rendu" in x for x in publiees.controler(r)[1]))
            (r / "content/rendus/FR3DV2-4-passe-9/face-repos-ossature.png").write_bytes(b"x")
            self.assertTrue(any("ajouté" in x for x in publiees.controler(r)[1]))


def largeur_png(p) -> int:
    return struct.unpack(">I", Path(p).read_bytes()[16:20])[0]


def largeur_jpeg(p) -> int:
    b = Path(p).read_bytes()
    i = 2
    while i < len(b):
        m, n = b[i + 1], struct.unpack(">H", b[i + 2:i + 4])[0]
        if m in (0xC0, 0xC1, 0xC2):
            return struct.unpack(">H", b[i + 7:i + 9])[0]
        i += 2 + n
    raise ValueError("pas de SOF")


class Passe10(unittest.TestCase):
    PLANCHES = ["face-repos-ossature.png", "trois-quarts-repos-ossature.png", "profil-repos-ossature.png",
                "planche-ensemble-ossature.png", "face-repos-coude.png", "profil-max-coude.png"]

    def test_publiee(self):
        meta = vues.lire_rendus_yaml((DOSSIER_10 / "rendus.yaml").read_text(encoding="utf-8"))
        for k in ("ticket", "projet", "passe", "titre", "date", "branche", "commit", "script", "echantillons",
                  "eclairage", "cotes_affichees"):
            self.assertTrue(meta.get(k), k)
        self.assertEqual((meta["passe"], meta["echantillons"]), ("10", "128"))
        self.assertEqual([p["fichier"] for p in meta["planches"]], self.PLANCHES)
        rendu = lire(DOSSIER_10 / "rendu.json")
        self.assertEqual(rendu["echantillons"], 128)
        self.assertEqual(rendu["jeton"], lire(DOSSIER_10 / "mise_en_page.json")["jeton"])
        self.assertEqual(rendu["jeton"], lire(ARTEFACT_10)["jeton"])
        for nom in self.PLANCHES:
            self.assertTrue((DOSSIER_10 / nom).is_file(), nom)
            self.assertEqual(largeur_jpeg(DOSSIER_10 / nom.replace(".png", "-web.jpg")), 1600, nom)
        self.assertEqual(largeur_png(DOSSIER_10 / "planche-ensemble-ossature.png"),
                         3 * largeur_png(DOSSIER_10 / "face-repos-ossature.png"))

    def test_ossature_publiee_et_valeurs_lues(self):
        a = lire(ARTEFACT_10)
        self.assertEqual((a["ossature"]["main"], a["ossature"]["droite"]), ("b5", "miroir"))
        t = entree(table(), ("B3_coude", "L", "flexion", "D13_forearm.L / D13_upper_arm.L"))
        self.assertEqual((a["coude"]["flexion_butee_deg"], a["coude"]["marge_cm"]), (t["butee_deg"], t["cm"]))
        self.assertEqual(a["coude"]["angle_port_deg"], lire(RACINE / "fr3d/articulations/mesures_b5.json")
                         ["b3_scene_pivot"]["L"]["angle_port_deg"])

    def test_cadres_sur_l_ossature(self):
        a = lire(ARTEFACT_10)
        for k, cam in a["cameras"].items():
            self.assertEqual(cg.controler_camera(k, cam), [], k)

    def test_rouge_camera_de_la_passe_sans_cadre(self):
        a = lire(ARTEFACT_10)
        cam = copy.deepcopy(a["cameras"]["ossature_face"])
        cam.pop("cadre")
        self.assertTrue(cg.controler_camera("ossature_face", cam))

    def test_rouge_passe_10_copiee_dans_une_passe_gelee(self):
        """Ajouter une planche de la passe 10 dans la passe 9 casse le gel."""
        with tempfile.TemporaryDirectory() as tmp:
            r = Path(tmp)
            shutil.copytree(RACINE / "content/rendus", r / "content/rendus",
                            ignore=shutil.ignore_patterns("FR3DV2-4-passe-10"))
            (r / "fr3d/ligne_de_base").mkdir(parents=True)
            shutil.copy(RACINE / publiees.EMPREINTES, r / publiees.EMPREINTES)
            self.assertEqual(publiees.controler(r)[1], [])
            shutil.copy(DOSSIER_10 / "face-repos-coude.png",
                        r / "content/rendus/FR3DV2-4-passe-9/face-repos-coude.png")
            self.assertTrue(publiees.controler(r)[1])


if __name__ == "__main__":
    unittest.main()
