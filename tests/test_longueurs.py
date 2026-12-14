"""FR3DV2-4 longueurs — centre de hanche mesuré, fémur corrigé ; chaque contrôle échoue sans le correctif."""
import json
import random
import unittest
from dataclasses import replace
from pathlib import Path

from fr3d.checks import coude as cc
from fr3d.checks import longueurs as lg
from fr3d.exploration import dummy13 as d
from fr3d.exploration import silhouette as s

RACINE = Path(__file__).resolve().parents[1]
SIL = json.loads((RACINE / lg.SILHOUETTE).read_text(encoding="utf-8"))
SIL_CM = SIL["mesures_silhouette_cm"]
ART_PATH = RACINE / lg.ARTEFACT
ART = json.loads(ART_PATH.read_text(encoding="utf-8")) if ART_PATH.is_file() else None
ART_COUDE = json.loads((RACINE / cc.ARTEFACT).read_text(encoding="utf-8"))
DOC = RACINE / "docs/FR3DV2-4-longueurs.md"
# la correction faite « au mauvais endroit » : raccourcir le fémur en REMONTANT LE GENOU, hanche laissée sur D-C
MAUVAIS_ENDROIT = d.Reglages(genou_cm_160=d.DECALAGE_GENOU_CM_160 + d.CORRECTION_FEMUR_CM_160, femur_cm_160=0.0)


def _bassin_synthetique(z_pli: float, entrejambe: float = 74.0, graine: int = 3):
    """Un tronc en tranches : contour avant qui recule (cuisse) puis avance (ventre), creux à z_pli ;
    fesse la plus en arrière à z_pli + 0,5. Deux jambes séparées sous l'entrejambe."""
    pts = []
    z = entrejambe - 3.0
    while z < entrejambe + 20.0:
        if z < entrejambe:
            for sg in (1.0, -1.0):
                for i in range(21):
                    pts.append((sg * (3.0 + 0.5 * i), -15.0 + 0.6 * i, z))
        else:
            y_av = -18.0 - 0.04 * (z - z_pli) ** 2
            y_ar = 2.7 - 0.03 * (z - z_pli - 0.5) ** 2
            for i in range(41):
                x = -16.0 + 0.8 * i
                pts.append((x, y_av, z))
                pts.append((x, y_ar, z))
        z += 0.05
    random.Random(graine).shuffle(pts)
    return pts


class TestCentreHancheMesure(unittest.TestCase):
    """La méthode : pli de l'aine en profil (hauteur), axe mécanique en face (abscisse)."""

    def test_trouve_le_pli(self):
        N = s.Nuage(_bassin_synthetique(81.0))
        h = s.centre_hanche(N, 74.0, (10.0, 0.0, 42.0), (12.0, 0.0, 8.0), 160.0, 0.25)
        self.assertAlmostEqual(h["z"], 81.0, delta=0.25)
        self.assertAlmostEqual(h["z_sommet_fesse"], 81.5, delta=0.25)
        # droite cheville (12, 8) -> genou (10, 42) prolongée à z = 81
        self.assertAlmostEqual(h["x"], 10.0 - 2.0 * (h["z"] - 42.0) / 34.0, places=9)

    def test_independant_de_l_ordre_des_sommets(self):
        a = s.centre_hanche(s.Nuage(_bassin_synthetique(82.3, graine=1)), 74.0, (10, 0, 42), (12, 0, 8), 160.0, 0.25)
        b = s.centre_hanche(s.Nuage(_bassin_synthetique(82.3, graine=9)), 74.0, (10, 0, 42), (12, 0, 8), 160.0, 0.25)
        self.assertEqual((a["z"], a["x"]), (b["z"], b["x"]))

    def test_sans_bassin_echoue(self):
        N = s.Nuage([(x, 0.0, z / 4) for x in (-5.0, 5.0) for z in range(0, 600)])
        with self.assertRaises(ValueError):
            s.centre_hanche(N, 74.0, (10, 0, 42), (12, 0, 8), 160.0, 0.25)

    def test_largeur_frontale_d_un_cylindre_incline(self):
        import math
        a, b = (0.0, 0.0, 100.0), (math.sin(math.radians(20)) * 30, 0.0, 100.0 - math.cos(math.radians(20)) * 30)
        t = [(b[i] - a[i]) / 30.0 for i in range(3)]
        u = (t[2] * -1.0 * -1.0, 0.0, -t[0])            # perpendiculaire frontale
        pts = []
        for k in range(300):
            h = k * 0.1
            for j in range(36):
                th = math.radians(j * 10)
                pts.append(tuple(a[i] + t[i] * h + u[i] * 3.5 * math.cos(th) + (0, 1, 0)[i] * 2.5 * math.sin(th)
                                 for i in range(3)))
        w = s.largeur_frontale_segment(pts, a, b, 15.0)
        self.assertAlmostEqual(w["largeur_frontale"], 7.0, delta=0.01)
        self.assertAlmostEqual(w["profondeur_y"], 5.0, delta=0.01)

    def test_artefact_silhouette(self):
        self.assertIsNotNone(SIL_CM["hauteur_hanche"])
        self.assertAlmostEqual(SIL_CM["longueur_femur"], SIL_CM["hauteur_hanche"] - SIL_CM["hauteur_genou"], places=3)
        self.assertIn("pli de l'aine", SIL["methodes_silhouette"]["hauteur_hanche"])
        self.assertAlmostEqual(SIL_CM["ecart_centres_hanches"], 2 * SIL["details_silhouette"]["hanche_xyz"][0], places=3)


class TestCorrectionFemur(unittest.TestCase):
    """Le paramètre nommé, et ce qu'il fait — et ne fait pas."""

    def test_parametre_nomme(self):
        self.assertEqual(d.CORRECTION_FEMUR_CM_160, -3.454)
        self.assertAlmostEqual(d.CORRECTION_FEMUR_CM_160 / d.TAILLE_REFERENCE_CM, -0.0216, places=4)
        self.assertEqual(d.REGLAGES.femur_cm_160, d.CORRECTION_FEMUR_CM_160)
        self.assertEqual(d.PASSE_3.femur_cm_160, 0.0)

    def test_seuls_femur_et_colonne_changent(self):
        o0, o1 = lg.ossature(d.PASSE_3), lg.ossature()
        self.assertAlmostEqual(o1["hanche"] - o0["hanche"], d.CORRECTION_FEMUR_CM_160, places=9)
        self.assertAlmostEqual(o1["femur"] - o0["femur"], d.CORRECTION_FEMUR_CM_160, places=9)
        self.assertAlmostEqual(o1["colonne_lombaire"] - o0["colonne_lombaire"], -d.CORRECTION_FEMUR_CM_160, places=9)
        for k in ("genou", "cheville", "tibia", "torse", "sommet", "hauteur", "hanche_x"):
            self.assertAlmostEqual(o1[k], o0[k], places=9)
        self.assertEqual(d.controler_assemblage(), [])
        self.assertEqual(d.controler_assemblage(reglages=d.PASSE_3), [])

    def test_etirements_dans_les_plages_vides(self):
        # la cuisse raccourcit (moins étirée qu'en passe 3), la colonne se raccourcit moins : rien ne s'inverse
        (a, b), ub, uh = d.etirement("frame-thigh-2x")
        self.assertLess(ub, 0.0)
        # FR3DV2-4 étape 5, PR A : + l'allongement de la cuisse inclinée (hanche avancée, genou en place)
        allonge = d.inclinaison_cuisse()["allongement"]
        self.assertGreater(allonge, 0.0)
        self.assertAlmostEqual(ub, -d.vers_figurine(d.DECALAGE_GENOU_CM_160 + d.REGLAGES.montee_hanche_cm_160) - allonge)
        (a0, b0), ub0, _ = d.etirement("frame-thigh-2x", reglages=d.ETAPE_4)
        self.assertAlmostEqual(ub0, -d.vers_figurine(d.DECALAGE_GENOU_CM_160 + d.REGLAGES.montee_hanche_cm_160))
        t, ab = d.absorption_colonne()
        self.assertGreater(t, 0.0)
        self.assertGreater(ab, 0.0)
        self.assertAlmostEqual(t + ab, d.vers_figurine(d.REMONTEE_HANCHE_CM_160 + d.CORRECTION_FEMUR_CM_160))


class TestControles(unittest.TestCase):
    """Un contrôle par point corrigé ; chacun passe avec le correctif et ÉCHOUE sans."""

    def _sil(self):
        return lg.silhouette(SIL_CM)

    def test_1_hanche(self):
        sil = self._sil()
        self.assertEqual(lg.controle_repere("hanche", lg.ossature()["hanche"], sil["hanche"]), [])
        e = lg.controle_repere("hanche", lg.ossature(d.PASSE_3)["hanche"], sil["hanche"])  # sans le correctif
        self.assertEqual(len(e), 1)
        self.assertIn("+3.45", e[0])

    def test_2_femur(self):
        sil = self._sil()
        self.assertEqual(lg.controle_repere("femur", lg.ossature()["femur"], sil["femur"]), [])
        self.assertTrue(lg.controle_repere("femur", lg.ossature(d.PASSE_3)["femur"], sil["femur"]))

    def test_3_genou_ne_re_derive_pas(self):
        sil = self._sil()
        self.assertEqual(lg.controle_repere("genou", lg.ossature()["genou"], sil["genou"]), [])
        # même fémur, mais obtenu en remontant le genou : le fémur passe, le genou (et la hanche) échouent
        o = lg.ossature(MAUVAIS_ENDROIT)
        self.assertAlmostEqual(o["femur"], lg.ossature()["femur"], places=9)
        self.assertTrue(lg.controle_repere("genou", o["genou"], sil["genou"]))
        self.assertTrue(lg.controle_repere("hanche", o["hanche"], sil["hanche"]))
        self.assertTrue(lg.controle_repere("genou", lg.ossature(d.ORIGINE)["genou"], sil["genou"]))  # avant la passe 2

    def test_4_cheville(self):
        sil = self._sil()
        self.assertEqual(lg.controle_repere("cheville", lg.ossature()["cheville"], sil["cheville"]), [])
        self.assertTrue(lg.controle_repere("cheville", lg.ossature()["cheville"] + 0.25, sil["cheville"]))

    def test_5_hauteur_et_absorption(self):
        o0, o1 = lg.ossature(d.PASSE_3), lg.ossature()
        self.assertEqual(lg.controle_hauteur(o0, o1), [])
        self.assertAlmostEqual(o1["hauteur"], 160.0, places=9)
        # fémur raccourci sans que la colonne absorbe : tout le haut descend, 156,546 cm
        sans = {k: (v + d.CORRECTION_FEMUR_CM_160 if k in ("torse", "sommet", "hauteur") else v) for k, v in o1.items()}
        sans["colonne_lombaire"] = o0["colonne_lombaire"]
        e = lg.controle_hauteur(o0, sans)
        self.assertTrue(any("hauteur après" in x for x in e))
        self.assertTrue(any("ne se compensent pas" in x for x in e))
        # absorbé par le tibia au lieu de la colonne
        tib = dict(o1, tibia=o1["tibia"] + 1.0, colonne_lombaire=o1["colonne_lombaire"] - 1.0)
        self.assertTrue(lg.controle_hauteur(o0, tib))

    def test_controler_vert_avec_le_correctif(self):
        for titre, _, err in lg.controler(d.REGLAGES, SIL_CM, ART):
            self.assertEqual(err, [], titre)

    def test_controler_rouge_sans_le_correctif(self):
        rouges = [t for t, _, err in lg.controler(d.PASSE_3, SIL_CM, None, avant=d.PASSE_3) if err]
        self.assertTrue(any(t.startswith("1.") for t in rouges))
        self.assertTrue(any(t.startswith("2.") for t in rouges))


@unittest.skipIf(ART is None, "artefact de scène absent")
class TestArtefact(unittest.TestCase):
    def test_a_jour(self):
        self.assertEqual(ART["reglages_apres"], d.reglages_dict())
        self.assertEqual(ART["reglages_avant"], d.reglages_dict(d.PASSE_3))
        self.assertEqual(ART["erreurs"], [])
        self.assertEqual(ART["contacts_nouveaux"], [])
        self.assertEqual(ART["ossature"]["coques_dans_la_scene"], [])
        self.assertAlmostEqual(ART["silhouette"]["hauteur_hanche"], SIL_CM["hauteur_hanche"], places=3)

    def test_perime_si_les_reglages_changent(self):
        vieux = dict(ART, reglages_apres=d.reglages_dict(d.PASSE_3))
        err = [e for t, _, ee in lg.controler(d.REGLAGES, SIL_CM, vieux) for e in ee]
        self.assertTrue(any("périmé" in e for e in err))

    def test_scene_meme_resultat_que_python(self):
        for etat, rg in (("avant", d.PASSE_3), ("apres", d.REGLAGES)):
            o = lg.ossature(rg)
            for c in ("L", "R"):
                for k in ("hanche", "genou", "cheville", "femur", "tibia"):
                    self.assertAlmostEqual(ART[etat]["reperes"][c][k], o[k], delta=1e-3, msg=f"{etat} {c} {k}")
            self.assertAlmostEqual(ART[etat]["sommet_cm"], 160.0, delta=1e-3)
            self.assertAlmostEqual(ART[etat]["hauteur_cm"], 160.0, delta=1e-3)
        # le haut ne bouge pas ; le bas est le pied de C3 depuis l'étape 5, PR B (au-dessus du sol, sous l'ancienne
        # pièce de cheville de Dummy 13)
        self.assertEqual(ART["avant"]["etendue_z_cm"][1], ART["apres"]["etendue_z_cm"][1])
        self.assertGreater(ART["apres"]["etendue_z_cm"][0], 0.0)
        self.assertLess(ART["apres"]["etendue_z_cm"][0], ART["avant"]["etendue_z_cm"][0])

    def test_jeu_main_hanche_apres(self):
        for c in ("L", "R"):
            self.assertGreaterEqual(ART["jeu_main_hanche"]["apres"][c]["jeu_main_hanche_cm"], d.JEU_MAIN_HANCHE_MIN_CM)
            # l'état avant rejoue l'artefact du coude livré (be260b3) : 3,28 cm
            self.assertAlmostEqual(ART["jeu_main_hanche"]["avant"][c]["jeu_main_hanche_cm"], 3.2844, delta=0.001)
            self.assertAlmostEqual(ART["jeu_main_hanche"]["apres"][c]["jeu_main_hanche_cm"],
                                   ART_COUDE["jeu_main_hanche"]["coude"][c]["jeu_main_hanche_cm"], places=3)

    def test_coude_largeur_et_decision(self):
        b3 = lg.largeur_frontale_b3()["largeur_frontale_cm"]
        # scène gelée : elle a enregistré la chape à joue pleine ; la joue amincie du secteur 10 (FR3DV2-39) ne fait
        # que retirer de la matière
        self.assertAlmostEqual(ART["coude_b3_largeur_cm"],
                               lg.largeur_frontale_b3(sans_amincissement=True)["largeur_frontale_cm"], places=4)
        self.assertLessEqual(b3, ART["coude_b3_largeur_cm"])
        for c in ("L", "R"):
            dc = lg.decision_coude(ART["coude_largeur"][c]["largeur_frontale_cm"], b3)
            self.assertFalse(dc["depasse_la_peau"])
            self.assertTrue(dc["au_dela_du_seuil"])

    def test_document_cite_les_mesures(self):
        texte = DOC.read_text(encoding="utf-8")
        for v in (ART["silhouette"]["hauteur_hanche"], ART["apres"]["reperes"]["L"]["femur"],
                  ART["avant"]["reperes"]["L"]["femur"], ART["coude_largeur"]["L"]["largeur_frontale_cm"]):
            self.assertIn(f"{v:.2f}".replace(".", ","), texte)
        self.assertIn(lg.ARTEFACT, texte)


class TestArtefactCoudePerime(unittest.TestCase):
    """Le jeu main–hanche du coude dépend de la hanche : l'artefact mesuré sur l'ancienne hanche est refusé."""

    def test_a_jour(self):
        self.assertEqual(cc.controle_artefact_ossature(ART_COUDE), [])

    def test_ancienne_hanche_refusee(self):
        vieux = json.loads(json.dumps(ART_COUDE))
        vieux["ossature"]["reglages"] = {k: v for k, v in d.reglages_dict(d.PASSE_3).items() if k != "femur_cm_160"}
        self.assertTrue(cc.controle_artefact_ossature(vieux))
        vieux["ossature"]["reglages"] = d.reglages_dict(replace(d.REGLAGES, femur_cm_160=0.0))
        self.assertTrue(cc.controle_artefact_ossature(vieux))


if __name__ == "__main__":
    unittest.main()
