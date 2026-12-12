"""FR3DV2-27 § 27 (construction, décisions de Pepper) — tests rouges d'abord.

1. § 27.1 — la pose 2 (pulpe du pouce contre la pulpe de l'annulaire, MCP de l'annulaire 90°, IPP / IPD tendues) atteint
   le contact (≤ 0,05 cm) avec le pouce DANS SES BUTÉES. Rouge sur fdaf1cd (abduction CMC 25° : 1,390 cm).
"""
import unittest

from fr3d.checks import pose2_pouce_annulaire as P2


class TestPose2PouceAnnulaire(unittest.TestCase):

    def test_pose2_contact_dans_les_butees(self):
        r = P2.mesurer()
        self.assertLessEqual(r["distance_cm"], P2.CONTACT_CM,
                             f"pose 2 : pulpe du pouce à {r['distance_cm']} cm de la pulpe de l'annulaire ; pose "
                             f"{r['angles_deg']}, butées atteintes {r['butees_atteintes']}, butées CMC "
                             f"{r['butees_cmc_deg']}")

    def test_pose2_p1_vise_54_5(self):
        """FR3DV2-27 § 31.4 (décision de Pepper) : la pose 2 vise P1 = 54,5° (photo de profil) sous la contrainte du
        contact (≤ 0,05 cm). Dans les butées de B5, l'angle le plus proche qui tient est 42,30° (écart −12,20°),
        contact 0,045 cm, sans pénétration (balayage 13⁴ : 40,46° au mieux sur la grille, `pose2_p1_borne_s31`).
        État figé, écart écrit : le test ne cache pas l'écart, il le borne.
        FR3DV2-27 § 32.1 (partage F / E 35 / 18, décision de Pepper) : P1 51,89° (écart −2,61°), contact 0,0443 cm,
        CMC 33,24 / 36,99, MCP −0,5 (butée), IP 29,88, sans pénétration (était 42,30° à 26,5 / 26,5)."""
        r = P2.mesurer()
        self.assertTrue(r["contact"], r)
        self.assertEqual(r["penetrations"], [], r)
        self.assertEqual(r["p1_vise_deg"], 54.5)
        self.assertAlmostEqual(r["angle_p1_deg"], 51.89, delta=0.05, msg=r)


class TestPaumeTroisZonesMC5(unittest.TestCase):
    """§ 27.2 : paume en trois zones (repris de e89bd2b), MC5 mobile à sa CMC (Buffi 2013), MC4 fixe, plaque découpée
    pour le manchon de la CMC du pouce."""

    def test_zones_et_os_porteurs(self):
        from fr3d.articulations import b5_main as B5
        from fr3d.checks import arche_flexion as A
        z = {n: o for n, o, m in B5._pieces_gauche(B5.PARAMS) if n.startswith("paume")}
        # § 28.2 : la bande de l'auriculaire est portée par l'os de MC5 (`auriculaire_mc`)
        self.assertEqual(z, {"paume": "main", "paume_annulaire": "main", "paume_auriculaire": "auriculaire_mc",
                             "paume_thenar": "pouce_mc"})
        self.assertTrue(A.du_rayon("paume_auriculaire", "auriculaire"))
        self.assertFalse(A.du_rayon("paume", "auriculaire"))

    def test_mc4_fixe_mc5_mobile_aux_amplitudes_de_buffi(self):
        """§ 28.3 : flexion et rotation aux étendues de Buffi ; l'abduction limitée au contact (4,12°, pas 11,37)."""
        from fr3d.checks import arche_flexion as A
        self.assertEqual(A.DOMAINE_MC5_DEG, {"flexion": (0.0, 14.67), "rotation": (0.0, 27.30),
                                             "deviation": (0.0, 4.12)})
        self.assertEqual(set(A.arche_mc5(14.67, 27.30, 4.12)), {"auriculaire"})   # MC4 absent : fixe
        with self.assertRaises(ValueError):
            A.arche_mc5(14.67, 27.30, 11.37)

    def test_manchon_de_cmc_ne_touche_plus_la_plaque(self):
        """Le manchon de la CMC du pouce contre la zone centrale de la paume, sur tout le domaine de la CMC (grille 9 ×
        13, butées de B5), B5 seul, pivot mobile seul et modèle du § 24, aux trois longueurs : aucune collision.
        Rouge sur fdaf1cd (plaque d'un seul bloc) : 0,024 cm (B5), jusqu'à 0,089 cm (pivot mobile)."""
        from fr3d.checks import mesure_construction_s27 as M
        touche = {}
        for modele in ("commite", "pm", "s24"):
            for k in (0.9, 1.0, 1.1):
                _, r = M.t_balayage((modele, k))
                x = {c: v for c, v in r.items() if c == "paume / pouce_cmc_manchon"}
                if x:
                    touche[(modele, k)] = x
        self.assertEqual(touche, {})

    def test_recouvrement_pouce_auriculaire_avec_l_arche_de_mc5(self):
        """Recouvrement pouce / auriculaire (§ 22.4, 88 poses) avec l'arche de MC5 dans ses amplitudes (Buffi 2013 :
        flexion 14,67, rotation 27,30 ; § 28.3 : abduction limitée au contact, 4,12°), MC4 fixe. Rouge sur fdaf1cd :
        0,00 cm sur les 88 poses (l'arche n'existe pas dans le modèle).

        FR3DV2-27 § 31.2 (décision de Pepper) : mesuré sur la POSE FIGÉE `M.POSE_FIGEE_POUCE_AURICULAIRE` (CMC 26,5 /
        43, MCP 50,42, IP 20,12) — le test NE BALAIE PLUS et ne cherche plus de meilleure pose. Cible : ≥ 1,0 cm sur
        les 88 poses, aucune pénétration. Mesuré (neutre remesuré, § 31.1) : 1,191 cm sur 88 / 88. (Était > 0 à la
        meilleure pose vers la base : 1,331 cm sur 8813e86, 0,000 après le § 30.)"""
        from fr3d.checks import mesure_construction_s27 as M
        self.assertEqual(M.POSE_FIGEE_POUCE_AURICULAIRE,
                         {"cmc_flexion": 26.5, "cmc_abduction": 43.0, "pouce_mcp": 50.42, "pouce_ip": 20.12})
        _, r = M.t_pose_figee()
        rec = r["recouvrement_88"]
        self.assertEqual((rec["n_poses"], rec["n_au_moins_1cm"]), (88, 88), r)
        self.assertGreaterEqual(rec["min_cm"], 1.0, r)
        self.assertEqual(r["penetrations"], [], r)


class TestMC5OsDeB5(unittest.TestCase):
    """§ 28.2 / § 28.3 : MC5 est un os de B5 (`auriculaire_mc`), son abduction est limitée au contact. Rouges sur
    02b26ef : pas d'os `auriculaire_mc`, pas de `butees_cmc5`, pas de pose `cmc5`."""

    def test_os_auriculaire_mc(self):
        from fr3d.articulations import b5_main as B5
        o = B5.os_du_module("L")
        self.assertEqual(o["auriculaire_mc"][2], "main")
        self.assertEqual(o["auriculaire_p1"][2], "auriculaire_mc")
        self.assertEqual(o["annulaire_p1"][2], "main")              # MC4 fixe : pas d'os
        self.assertNotIn("annulaire_mc", o)
        porte = {n for n, os_, m in B5._pieces_gauche(B5.PARAMS) if os_ == "auriculaire_mc"}
        self.assertIn("auriculaire_mc", porte)
        self.assertIn("paume_auriculaire", porte)
        self.assertTrue(porte - {"auriculaire_mc", "paume_auriculaire"})   # les femelles de la MCP
        self.assertTrue(all(n.startswith("auriculaire_mcp_") for n in porte - {"auriculaire_mc", "paume_auriculaire"}))
        self.assertEqual(B5.os_aval("auriculaire_mc"), ("auriculaire_mc", "auriculaire_p1", "auriculaire_p2",
                                                        "auriculaire_p3"))
        self.assertEqual(dict(B5.PARAMS.butees_cmc5), {"flexion": 14.67, "rotation": 27.30, "abduction": 4.12})

    def test_l_os_porte_la_meme_transformation_que_l_arche(self):
        from fr3d.articulations import b5_main as B5
        from fr3d.checks import arche_flexion as A
        T = B5.transformations({"cmc5": {"flexion": 14.67, "rotation": 27.30, "abduction": 4.12}})
        T0 = B5.transformations(None)
        R = A.rigide_rayon("auriculaire", 14.67, 27.30, B5.PARAMS, 4.12)
        for o in B5.os_du_rayon("auriculaire"):
            X = R.apres(T0[o])
            self.assertTrue(all(abs(a - b) < 1e-12 for a, b in zip(T[o].t, X.t)), o)
            self.assertTrue(all(abs(a - b) < 1e-12 for i in range(3) for a, b in zip(T[o].R[i], X.R[i])), o)

    def test_limite_abduction_cmc5_au_contact(self):
        """À 4,12° : aucune pénétration ; au premier contact (4,1284°) la paire est `paume_annulaire /
        paume_auriculaire` ; à 11,37° (Buffi) : 0,3138 cm."""
        from fr3d.checks import limite_abduction_cmc5 as L
        self.assertEqual(L.paires(4.12), {})
        self.assertEqual(set(L.paires(4.13)), {"paume_annulaire / paume_auriculaire"})
        self.assertAlmostEqual(L.paires(11.37)["paume_annulaire / paume_auriculaire"], 0.3138, places=3)
        r = L.limite()
        self.assertTrue(4.12 <= r["limite_deg"] < 4.13, r)


if __name__ == "__main__":
    unittest.main()
