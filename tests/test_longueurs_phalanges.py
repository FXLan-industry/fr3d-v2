"""FR3DV2-29 : longueurs des phalanges de B5, centre articulaire à centre articulaire, lues sur les pièces montées
(docs/FR3DV2-29-longueurs-phalanges.md § 1, § 2.1, § 5). Chaque vérification a son rouge."""
import json
import unittest
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import longueurs_phalanges as LP

RACINE = Path(__file__).resolve().parents[1]
ARTEFACT = RACINE / "fr3d/articulations/longueurs_phalanges.json"


class TestLongueursB5(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = LP.mesurer()

    def test_invariance_de_pose(self):
        """§ 1 : une longueur centre à centre ne dépend pas de la pose (≤ 1e-6 cm)."""
        self.assertTrue(self.m["invariance_tenue"], self.m["invariance_max_cm"])

    def test_rouge_la_pose_d_essai_bouge_vraiment(self):
        """Rouge de l'invariance : la pose d'essai déplace des points (sinon le test serait vide) — la distance
        |W → CMC| du pouce, qui n'est pas une longueur d'os, bouge de plus de 1e-3 cm."""
        r = [l for l in self.m["lignes"] if l["doigt"] == "pouce" and l["piece"] == "rayon_paume"][0]
        self.assertTrue(r["depend_de_la_pose"])
        self.assertGreater(r["invariance_pose_cm"], 1e-3)

    def test_rouge_un_centre_hors_de_l_axe_casse_l_invariance(self):
        """Rouge : lire le centre de l'IPP de l'index sur un point hors de l'axe porté par l'os distal (le bec de
        flexion de l'IPP, sur p2) au lieu de l'axe fait dépendre p1 de la pose."""
        c_repos = LP.centres("L")["index"]
        c_essai = LP.centres("L", LP.POSE_ESSAI)["index"]
        bec = {}
        for pose in (None, LP.POSE_ESSAI):
            m = LP._pieces_montees("L", pose)
            bec[pose is None] = LP._centroide(m["index_ipp_bec_flexion"])
        L_repos = LP._norm(LP._sub(bec[True], c_repos["mcp"]))
        L_essai = LP._norm(LP._sub(bec[False], c_essai["mcp"]))
        self.assertGreater(abs(L_repos - L_essai), 1e-3)

    def test_ecart_a_la_source_nul(self):
        """§ 2.1 : B5 réalise ses cotes (Buchholz × longueur de main de la silhouette) à mieux que 1e-9 cm."""
        for l in self.m["lignes"]:
            self.assertLess(abs(l["ecart_source_cm"]), 1e-9, l)

    def test_gauche_droite_nul(self):
        """§ 1 : B5 droite est le miroir de B5 gauche."""
        for l in self.m["lignes"]:
            self.assertLess(abs(l["ecart_G_moins_D_cm"]), 1e-9, l)

    def test_rouge_une_longueur_changee_se_voit(self):
        """Rouge : une longueur de main changée de 1 % écarte toutes les pièces de leur référence d'aujourd'hui."""
        from dataclasses import replace
        L = LP.longueurs("L", None, replace(B5.PARAMS, longueur_main=B5.PARAMS.longueur_main * 1.01))
        ref = LP.reference_source()
        self.assertGreater(abs(L["majeur"]["p1"] - ref["majeur"]["p1"]), 0.04)


class TestProposition(unittest.TestCase):
    def test_phalanges_seules_gardent_les_mcp(self):
        """§ 5 : allonger les phalanges (majeur compris) laisse les MCP et la CMC où elles sont."""
        f = {"index": 1.08, "majeur": 1.12, "annulaire": 1.14, "auriculaire": 1.25, "pouce": 1.05}
        L, seg = LP.proposition(f)
        vieux = B5.SEGMENTS_BUCHHOLZ
        try:
            avant = {d: B5.u_mcp(d) for d in B5.DOIGTS}
            l_avant = {d: B5.PARAMS.longueurs(d) for d in LP.DOIGTS5}
            B5.SEGMENTS_BUCHHOLZ = seg
            from dataclasses import replace
            p = replace(B5.PARAMS, longueur_main=L)
            for d in B5.DOIGTS:
                self.assertAlmostEqual(B5.u_mcp(d, p), avant[d], places=9)
            for d in LP.DOIGTS5:
                ln = p.longueurs(d)
                self.assertAlmostEqual(ln[0], l_avant[d][0], places=9)   # métacarpien inchangé
                for a, b in zip(ln[1:], l_avant[d][1:]):
                    self.assertAlmostEqual(a, b * f[d], places=9)
        finally:
            B5.SEGMENTS_BUCHHOLZ = vieux


class TestArtefact(unittest.TestCase):
    def test_artefact_a_jour(self):
        """L'artefact de la passe 1 recopie les longueurs de B5 de `1db6678` (longueur_main = 17,2333, la projection) :
        il reste la mesure de ce SHA après P1 (passe 2, § 9.3), qui change la source. FR3DV2-27 § 30 : la géométrie du
        pouce de ce SHA aussi (ligne de Buchholz, CMC à u = 2,6) — rejouée telle quelle, l'artefact n'est pas réécrit."""
        from dataclasses import replace
        art = json.loads(ARTEFACT.read_text(encoding="utf-8"))
        ligne = B5.SEGMENTS_BUCHHOLZ["pouce"]
        B5.SEGMENTS_BUCHHOLZ["pouce"] = B5.SEGMENTS_POUCE_BUCHHOLZ_1992
        try:
            m = LP.mesurer(replace(B5.PARAMS, longueur_main=17.2333, facteurs_doigts=(), cmc=(2.6, -3.7, 1.0)))
        finally:
            B5.SEGMENTS_BUCHHOLZ["pouce"] = ligne
        for a, b in zip(art["b5"]["lignes"], m["lignes"]):
            self.assertEqual((a["doigt"], a["piece"]), (b["doigt"], b["piece"]))
            self.assertAlmostEqual(a["mesure_G_cm"], b["mesure_G_cm"], places=9)
        self.assertEqual(art["sha_reference"], "1db6678")

    def test_reproduction_des_etats_de_fr3dv2_26(self):
        """§ 4 : S0 redonne les 14 910 points hors du corps du § 7.4 de FR3DV2-26, S1 les 2 288 du § 11.9."""
        art = json.loads(ARTEFACT.read_text(encoding="utf-8"))
        self.assertEqual(art["etats"]["S0_pose_de_reference_construction"]["tous"]["hors"], 14910)
        self.assertEqual(art["etats"]["S1_placement"]["tous"]["hors"], 2288)


if __name__ == "__main__":
    unittest.main()
