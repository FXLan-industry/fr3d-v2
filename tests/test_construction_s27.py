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


class TestPaumeTroisZonesMC5(unittest.TestCase):
    """§ 27.2 : paume en trois zones (repris de e89bd2b), MC5 mobile à sa CMC (Buffi 2013), MC4 fixe, plaque découpée
    pour le manchon de la CMC du pouce."""

    def test_zones_et_os_porteurs(self):
        from fr3d.articulations import b5_main as B5
        from fr3d.checks import arche_flexion as A
        z = {n: o for n, o, m in B5._pieces_gauche(B5.PARAMS) if n.startswith("paume")}
        self.assertEqual(z, {"paume": "main", "paume_annulaire": "main", "paume_auriculaire": "main",
                             "paume_thenar": "pouce_mc"})
        self.assertTrue(A.du_rayon("paume_auriculaire", "auriculaire"))
        self.assertFalse(A.du_rayon("paume", "auriculaire"))

    def test_mc4_fixe_mc5_mobile_aux_amplitudes_de_buffi(self):
        from fr3d.checks import arche_flexion as A
        self.assertEqual(A.DOMAINE_MC5_DEG, {"flexion": (0.0, 14.67), "rotation": (0.0, 27.30),
                                             "deviation": (0.0, 11.37)})
        self.assertEqual(set(A.arche_mc5(14.67, 27.30, 11.37)), {"auriculaire"})   # MC4 absent : fixe
        with self.assertRaises(ValueError):
            A.arche_mc5(14.67, 27.30, 12.0)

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
        """Recouvrement pouce / auriculaire (§ 22.4, 88 poses) > 0 avec l'arche de MC5 dans ses amplitudes (Buffi
        2013 : flexion 14,67, rotation 27,30, abduction 11,37°), MC4 fixe. Rouge sur fdaf1cd : 0,00 cm sur les 88 poses
        (l'arche n'existe pas dans le modèle ; `arche_mc5` absent)."""
        from fr3d.checks import arche_flexion as A
        from fr3d.checks import mesure_construction_s27 as M
        arche = A.arche_mc5(*M.BUFFI_MC5)
        _, r = M.t_arche(tuple(arche["auriculaire"][k] for k in ("flexion", "rotation", "deviation")))
        self.assertGreater(r["recouvrement_88"]["max_cm"], 0.0, r)


if __name__ == "__main__":
    unittest.main()
