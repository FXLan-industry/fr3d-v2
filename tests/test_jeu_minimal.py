"""FR3DV2-30 (règle de Pepper, docs/FR3DV2-30-sections-charnieres.md § 18) : JEU MINIMAL de 0,03 cm entre deux pièces
en mouvement relatif, sur toute l'amplitude de chaque charnière. Le test est écrit depuis la définition
(`fr3d.checks.jeux` : les charnières que `b5_main.charniere` construit, leurs os, leurs butées dessinées) — aucune
liste de cas ici : une charnière ajoutée demain est balayée sans qu'on touche à ce fichier."""
import unittest
from dataclasses import replace

from fr3d.articulations import b5_main as B5
from fr3d.checks import jeux as J
from fr3d.checks import main as cm


class TestJeuMinimal(unittest.TestCase):
    def test_le_seuil_n_est_pas_le_detecteur_de_contact(self):
        """0,03 cm (le plus petit jeu dessiné de B5, le jeu unique de la compacte) ; 0,001 cm reste un détecteur."""
        self.assertEqual(J.JEU_MINIMAL_CM, 0.03)
        self.assertEqual(J.JEU_MINIMAL_CM, B5.Charniere().jeu_radial)
        self.assertEqual(J.JEU_MINIMAL_CM, B5.CharniereCompacte().jeu_axial)
        self.assertEqual(cm.PLANCHER_CM, 1e-3)
        self.assertGreater(J.JEU_MINIMAL_CM, 10 * cm.PLANCHER_CM)

    def test_charnieres_lues_sur_leur_construction(self):
        """Toutes les charnières de la main, et rien que celles que `charniere` construit (espion), avec leurs os et
        leurs butées dessinées ; une charnière de plus dans la construction est vue sans toucher au contrôle."""
        chs = J.charnieres_definies()
        noms = [c["nom"] for c in chs]
        self.assertEqual(sorted(noms), sorted(cm.joints()))
        for c in chs:
            self.assertEqual(c["os_b"], B5.os_du_joint(c["nom"]))
            self.assertEqual(c["flexion_deg"], B5.PARAMS.butee(c["nom"].rsplit("_", 1)[1]
                                                               if not c["nom"].startswith("pouce") else c["nom"]))
            self.assertEqual(c["extension_deg"], B5.PARAMS.butee_extension_deg)
            becs, ponts = c["butee"]
            self.assertEqual(len(becs), 2, c["nom"])
            self.assertEqual(len(ponts), 1, c["nom"])
        orig = B5._pieces_gauche

        def une_de_plus(p):
            out = orig(p)
            r = B5.repere()
            return out + B5.charniere("essai_xyz", (0.0, 0.0, 50.0), r["u"], r["w"], r["v"], p.charniere, 30.0, 0.5,
                                      "main", "index_p1", p.segments)
        B5._pieces_gauche = une_de_plus
        try:
            self.assertIn("essai_xyz", [c["nom"] for c in J.charnieres_definies()])
        finally:
            B5._pieces_gauche = orig

    def test_le_controle_mord(self):
        """Un jeu axial de 0,02 cm (tenon / joues) est vu, nommé (charnière, deux pièces, angle) ; seuil INCLUSIF : le
        même contrôle à 0,02 passe (le jeu est lu exactement sur les faces planes)."""
        p = replace(B5.PARAMS, charniere=replace(B5.PARAMS.charniere, jeu_axial=0.02))
        ch = next(c for c in J.charnieres_definies(p) if c["nom"] == "majeur_mcp")
        r = J.balayer(ch, "L", p)
        jeux = {(J._court(a), J._court(b)): d for (a, b), (d, _) in r.items()}
        self.assertAlmostEqual(jeux[("majeur_mcp_tenon", "majeur_mcp_joue_c")], 0.02, places=9)
        self.assertAlmostEqual(jeux[("majeur_mcp_tenon", "majeur_mcp_joue_r")], 0.02, places=9)
        x = {"cote": "L", "charniere": "majeur_mcp", "mobile": "majeur_mcp_tenon", "fixe": "majeur_mcp_joue_c",
             "jeu_cm": 0.02, "angle_deg": -0.5}
        self.assertIn("majeur_mcp (L)", J.message(x))
        self.assertIn("majeur_mcp_tenon et majeur_mcp_joue_c, à -0.50°", J.message(x))
        # les surfaces de butée (becs contre pont) ne sont pas un jeu : elles se touchent à la butée
        self.assertFalse(any("_bec_" in a and b.endswith("_pont") for a, b in jeux))

    def test_jeu_minimal_sur_toute_l_amplitude(self):
        """LA RÈGLE : toutes les charnières, les deux côtés, toute l'amplitude [−extension ; +flexion] — aucune paire
        de pièces en mouvement relatif sous 0,03 cm (seuil inclusif). Le message nomme la charnière, les deux pièces
        et l'angle."""
        r = J.mesurer()
        self.assertTrue(r["paires"], "aucune paire lue : le balayage ne mesure rien")
        self.assertEqual({x["charniere"] for x in r["axes"]}, set(cm.joints()))
        sous = [J.message(x) for x in r["sous_le_seuil"]]
        if sous:
            self.fail(f"{len(sous)} paire(s) sous le jeu minimal de {J.JEU_MINIMAL_CM} cm :\n  " + "\n  ".join(sous))


if __name__ == "__main__":
    unittest.main()
