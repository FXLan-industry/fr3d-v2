"""FR3DV2-27 § 18.2 : l'arche transverse par flexion des CMC 4 et 5 (`fr3d.checks.arche_flexion`) et sa mesure
(`mesures_arche_flexion.json`)."""
import json
import unittest
from pathlib import Path

from fr3d.checks import arche_flexion as A
from fr3d.checks import main as cm

RACINE = Path(__file__).resolve().parents[1]
ARTEFACT = RACINE / "fr3d/articulations/mesures_arche_flexion.json"


class TestArcheFlexion(unittest.TestCase):

    def test_signes(self):
        """La flexion amène la tête du 5ᵉ métacarpien vers la paume (+w) ; la rotation conjointe amène sa face palmaire
        vers le pouce (−v)."""
        s = A.controle_signes()
        self.assertGreater(s["flexion_10_tete"]["w"], 0.5)
        self.assertAlmostEqual(s["flexion_10_tete"]["v"], 0.0, places=6)
        self.assertLess(s["rotation_10_point_palmaire"]["v"], 0.0)

    def test_amplitudes_source_et_hypothese(self):
        """Engagée = Buffi 2013 Table 1 − la marge de 5° (décision 2) ; l'hypothèse de la consigne n'est jamais
        engagée, elle n'est que mesurée à ses bornes."""
        self.assertIn("doi:10.1016/j.jbiomech.2013.05.019", A.SOURCE)
        self.assertEqual(A.BUTEES_SOURCE_DEG, {"annulaire": {"flexion": 7.65, "rotation": 0.0},
                                               "auriculaire": {"flexion": 14.67, "rotation": 27.30}})
        e = A.engagee()
        self.assertAlmostEqual(e["annulaire"]["flexion"], 2.65, places=9)
        self.assertAlmostEqual(e["auriculaire"]["flexion"], 9.67, places=9)
        self.assertAlmostEqual(e["auriculaire"]["rotation"], 22.30, places=9)
        self.assertEqual(e["annulaire"]["rotation"], 0.0)
        c = A.configurations()
        self.assertEqual(set(c), {"engagee", "source_sans_marge", "hypothese_basse", "hypothese_haute"})
        for d, (lo, hi) in A.HYPOTHESE_FLEXION_DEG.items():
            self.assertGreater(lo, A.BUTEES_SOURCE_DEG[d]["flexion"])   # au-delà de la source : hypothèse
            self.assertEqual((c["hypothese_basse"][d]["flexion"], c["hypothese_haute"][d]["flexion"]), (lo, hi))

    def test_artefact_au_code(self):
        m = json.loads(ARTEFACT.read_text(encoding="utf-8"))
        self.assertEqual(m["arche"]["configurations"], json.loads(json.dumps(A.configurations())))
        self.assertEqual(m["parametres"]["marge_cmc_deg"], cm.MARGE_BUTEES_CMC_DEG)
        for c in A.configurations():
            for d in ("index", "annulaire", "auriculaire"):
                self.assertEqual(set(m["oppositions"][c][d]), {"x0.9", "x1.0", "x1.1"})


class TestPaumeTroisZones(unittest.TestCase):
    """FR3DV2-27 § 18.3 : la paume n'est plus un bloc rigide : zone centrale (rayons 2-3, fixe), zone cubitale (une
    bande par rayon 4 et 5, emportée par l'arche), éminence thénar (1ᵉʳ métacarpien). Aucune pièce ne se traverse dans
    les trois oppositions et le poing de repos, l'arche engagée ; jeu ≥ jeu minimal aux plis."""

    @classmethod
    def setUpClass(cls):
        cls.m = json.loads(ARTEFACT.read_text(encoding="utf-8"))

    def test_zones_et_os_porteurs(self):
        from fr3d.articulations import b5_main as B5
        p = B5.PARAMS
        z = {n: (o, m) for n, o, m in B5._pieces_gauche(p) if n.startswith("paume")}
        self.assertEqual({n: o for n, (o, _) in z.items()},
                         {"paume": "main", "paume_annulaire": "main", "paume_auriculaire": "main",
                          "paume_thenar": "pouce_mc"})
        self.assertTrue(A.du_rayon("paume_annulaire", "annulaire") and A.du_rayon("paume_auriculaire", "auriculaire"))
        self.assertFalse(A.du_rayon("paume", "annulaire"))
        for n, (o, m) in z.items():   # aucune pièce sous 1 mm
            b = m.boite()
            self.assertGreaterEqual(min(b[1][k] - b[0][k] for k in range(3)), 0.1, n)
        self.assertGreaterEqual(p.pli_paume_cm, 2 * p.jeu_minimal_cm)

    def _verifier(self, posees, quoi):
        paires, n = A.interpenetrations(posees)
        self.assertGreater(n, 6000, quoi)       # l'éminence et les bandes comprises : ~6 700 paires contrôlées
        self.assertEqual(paires, [], quoi)
        from fr3d.articulations import b5_main as B5
        for cle, j in A.jeux_paume(posees).items():
            self.assertGreaterEqual(j, B5.PARAMS.jeu_minimal_cm, (quoi, cle))
        return n

    def test_trois_oppositions_sans_traversee(self):
        """Poses de l'artefact (solveur du code, arche engagée), reposées sur la géométrie ACTUELLE de B5."""
        from fr3d.articulations import b5_main as B5
        from fr3d.checks import mesure_arche_flexion as M
        arche = A.configurations()["engagee"]
        total = 0
        for d in ("index", "annulaire", "auriculaire"):
            for k in ("x0.9", "x1.0", "x1.1"):
                s = dict(self.m["oppositions"]["engagee"][d][k], doigt=d)
                p = B5.avec_longueur(B5.PARAMS.longueur_main * float(k[1:]))
                total += self._verifier(A.pieces_posees(M.pose_de(s), arche, p), (d, k))
        print(f"\n[§ 18.3] trois oppositions × trois longueurs : {total} paires contrôlées, 0 traversée")

    def test_poing_de_repos_sans_traversee(self):
        """Sans arche : la pose de `cm.poing` ; arche engagée : `arche_flexion.poing` (doigts fermés dans l'ordre)."""
        from fr3d.articulations import b5_main as B5
        arche = A.configurations()["engagee"]
        for k in ("x0.9", "x1.0", "x1.1"):
            p = B5.avec_longueur(B5.PARAMS.longueur_main * float(k[1:]))
            r = self.m["poing_de_repos"]
            self._verifier(A.pieces_posees(r["sans_arche"][k]["pose_cm_poing"], None, p), ("poing sans arche", k))
            self._verifier(A.pieces_posees(r["engagee"][k]["poing_arche"]["pose"], arche, p), ("poing arche", k))

    def test_rouge_poing_sans_arche_pose_avec_arche(self):
        """Le poing de `cm.poing` (doigts fermés chacun seul), posé tel quel avec l'arche engagée : l'auriculaire
        (rotation conjointe vers le pouce) traverse l'annulaire — d'où `arche_flexion.poing`."""
        for k in ("x0.9", "x1.0", "x1.1"):
            x = self.m["poing_de_repos"]["engagee"][k]["interpenetrations"]
            self.assertTrue(x and all("annulaire" in c and "auriculaire" in c for c in x), (k, x))

    def test_rouge_paume_rigide(self):
        """Contrôle qui mord : la plaque de paume d'un seul tenant (bandes 4 et 5 NON emportées), arche engagée — les
        barres des métacarpiens 4 et 5 la traversent."""
        from fr3d.articulations import b5_main as B5
        arche = A.configurations()["engagee"]
        x = A.pieces_posees(None, arche, B5.PARAMS)
        R = A.rigides(arche)
        inv = {d: R[d].inverse() for d in R}
        # on ramène les deux bandes cubitales au repos (comme si elles étaient soudées à la zone centrale)
        from fr3d.conventions import nom_os
        y = [(n, nom_os("main", "L") if ("paume_annulaire" in n or "paume_auriculaire" in n) else o,
              inv["annulaire" if "paume_annulaire" in n else "auriculaire"].maillage(m)
              if ("paume_annulaire" in n or "paume_auriculaire" in n) else m) for n, o, m in x]
        self.assertTrue(A.interpenetrations(y)[0])


if __name__ == "__main__":
    unittest.main()
