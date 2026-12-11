"""FR3DV2-27 § 23 : l'éventail des métacarpiens 2-5 et le recouvrement de l'auriculaire (`fr3d.checks.eventail`).

GÉNÉRIQUE : les tests installent LE MODÈLE RETENU du code (`eventail.modele_retenu()` : k et MC1 au repos) et LISENT
les axes des métacarpiens sur la géométrie posée et le recouvrement sur la pose résolue par le solveur ; aucune pose
n'est nommée dans une liste écrite à la main.

Deux affirmations (§ 23.1) :
1. l'éventail n'est pas nul : les axes de MC2, MC4 et MC5 ne sont pas parallèles à MC3 (|angle| > 1°), MC2 côté pouce
   (+), MC4 et MC5 côté cubital (−) ;
2. en opposition vers l'auriculaire, le pouce passe AU-DESSUS de l'auriculaire replié à sa MCP (pose des photos de Tony)
   sur une longueur > 0 cm (`pivot_mobile.recouvrement_auriculaire`, × 1,0).
Plus : le modèle retenu ne casse rien (pince exacte, aucun angle hors butées, butées inchangées) — lu dans l'artefact
`mesures_eventail.json` à la clé du modèle retenu."""
import json
import unittest
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import arche_flexion as A
from fr3d.checks import eventail as E
from fr3d.checks import main as cm
from fr3d.checks import mesure_eventail as ME
from fr3d.checks import pivot_mobile as PM

RACINE = Path(__file__).resolve().parents[1]
ARTEFACT = RACINE / "fr3d/articulations/mesures_eventail.json"
ANGLE_MIN_DEG = 1.0


class TestEventail(unittest.TestCase):

    def test_eventail_non_nul(self):
        k, p = E.modele_retenu()
        E.installer(k, ME.amplitude_figee(1.0), A.configurations()[ME.ARCHE])
        try:
            axes = E.axes_metacarpiens(p)
        finally:
            E.desinstaller()
        lu = {d: x["angle_vs_mc3_deg"] for d, x in axes.items()}
        sens = {d: (1.0 if E.PROPORTIONS[d] > 0 else -1.0) for d in B5.DOIGTS if d != "majeur"}
        faux = [f"{d} : {lu[d]:+.3f}° (attendu {'+' if s > 0 else '−'}, |angle| > {ANGLE_MIN_DEG}°)"
                for d, s in sens.items() if not s * lu[d] > ANGLE_MIN_DEG]
        self.assertFalse(faux, f"éventail nul ou de mauvais sens (k = {k}°) : {faux} ; axes lus : {lu}")

    def test_recouvrement_auriculaire_positif(self):
        k, p = E.modele_retenu()
        E.installer(k, ME.amplitude_figee(1.0), A.configurations()[ME.ARCHE])
        try:
            s = cm.resoudre_opposition("auriculaire", "L", p)
            r = PM.recouvrement_auriculaire(ME.pose_de(s), p)
        finally:
            E.desinstaller()
        self.assertGreater(r["recouvrement_cm"], 0.0,
                           f"k = {k}°, MC1 = {E.MC1_RETENU_DEG} : le pouce ne passe pas au-dessus de l'auriculaire "
                           f"replié — recouvrement {r['recouvrement_cm']} cm, superposé {r['superpose_cm']} cm, "
                           f"écart w {r['ecart_w_cm']} ; opposition exacte {s['exacte']} (résidu {s['residu_cm']} cm)")

    def test_modele_retenu_ne_casse_rien(self):
        self.assertTrue(ARTEFACT.exists(), "mesures_eventail.json absent : python -m fr3d.checks.mesure_eventail")
        m = json.loads(ARTEFACT.read_text(encoding="utf-8"))
        c = ME.cle(E.K_RETENU_DEG, E.MC1_RETENU_DEG, 1.0)
        self.assertIn(c, m.get("resultats", {}), f"le modèle retenu ({c}) n'est pas mesuré dans l'artefact")
        x = m["resultats"][c]
        self.assertTrue(x["index"]["exacte"], f"pince non exacte : résidu {x['index']['residu_cm']} cm")
        self.assertEqual([], [h for d in ME.DOIGTS for h in x[d]["hors_butees"]], "angles hors butées")
        self.assertEqual(B5.PARAMS.butees_cmc, (("flexion", 26.5), ("extension", 26.5), ("abduction", 25.0),
                                                ("adduction", 17.0)), "butées de CMC déplacées")


if __name__ == "__main__":
    unittest.main()
