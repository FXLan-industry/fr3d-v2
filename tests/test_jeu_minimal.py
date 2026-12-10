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

    def test_le_parametre_est_la_regle(self):
        """FR3DV2-30 (empreinte) : la géométrie lit son jeu minimal dans les paramètres (`Parametres.jeu_minimal_cm`,
        un paramètre de charnière, dans l'empreinte d'enveloppes.json) ; le contrôle garde la règle (son seuil). Ils
        coïncident ; le module B5 n'a plus de constante de jeu minimal (une constante échappait à l'empreinte)."""
        self.assertEqual(B5.PARAMS.jeu_minimal_cm, J.JEU_MINIMAL_CM)
        self.assertFalse(hasattr(B5, "JEU_MINIMAL_CM"))
        # le paramètre agit : à 0, l'alésage des charnières mises à l'échelle revient à 0,03·s et le contrôle le voit
        p = replace(B5.PARAMS, jeu_minimal_cm=0.0)
        radial = J.jeux_radiaux_aux_axes(p)
        for nom, s in B5.PARAMS.echelles_charnieres:
            self.assertAlmostEqual(radial[nom], 0.03 * s, places=9, msg=nom)
        self.assertTrue(all(abs(x - 0.03) < 1e-9 for x in J.jeux_radiaux_aux_axes().values()))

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
                                      "main", "index_p1", p.segments, jeu_minimal=p.jeu_minimal_cm)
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

    def test_retraits_phalanges(self):
        """§ 18.4 : chaque retrait est sur la phalange DISTALE (la pièce mobile), à la profondeur que donne sa règle —
        latéral : rayon − (j0·s − 0,03), exacte (joues planes) ; palmaire : la plus petite profondeur au pas de
        0,0001 cm qui ramène le jeu mesuré à 0,03 (la précédente ne suffit pas). Épaisseur restante au-dessus du
        plancher ; rien d'autre ne bouge (centres, butées, échelles, pièces des charnières)."""
        p = B5.PARAMS
        self.assertEqual(B5.controles_propres("L"), [])
        for nom, face, x in p.retraits_lus():
            rr = p.rayons[{"mcp": 0, "ipp": 1, "ipd": 2, "ip": 1}[nom.rsplit("_", 1)[1]]]
            reste = 2 * (rr - x) if face == "laterale" else 2 * rr - x
            self.assertGreaterEqual(reste, B5.PLANCHER_EPAISSEUR_CM, nom)
            if face == "laterale":
                j0 = p.dessin(nom).a_l_echelle(p.echelle_charniere(nom)).j0
                self.assertAlmostEqual(x, rr - (j0 - J.JEU_MINIMAL_CM), places=12, msg=nom)
                continue
            ch = next(c for c in J.charnieres_definies(p) if c["nom"] == nom)
            for prof, tient in ((x, True), (round(x - 1e-4, 4), False)):
                q = replace(p, retraits_phalanges=tuple((k, prof if k == f"{nom}/{face}" else y)
                                                        for k, y in p.retraits_phalanges))
                r = J.balayer(ch, "L", q)
                d = min(v[0] for (a, b), v in r.items() if J._court(a).endswith(("_p1", "_p2", "_p3")))
                self.assertEqual(d >= J.JEU_MINIMAL_CM - J.TOLERANCE_FLOTTANTE_CM, tient, (nom, prof, d))
        # les pièces des charnières et les autres phalanges : identiques sans les retraits
        sans = replace(p, retraits_phalanges=())
        touchees = {f"FR2_sq_main_{B5.os_du_joint(n)}.L" for n, _, _ in p.retraits_lus()}
        a = {x.nom: x.maillage.empreinte() for x in B5.pieces("L", p)}
        b = {x.nom: x.maillage.empreinte() for x in B5.pieces("L", sans)}
        self.assertEqual(sorted(n for n in a if a[n] != b[n]), sorted(touchees))
        for d in B5.DOIGTS:
            self.assertEqual(B5.centres_doigt(d, p), B5.centres_doigt(d, sans))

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
