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
import sys
import unittest
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import arche_flexion as A
from fr3d.checks import eventail as E
from fr3d.checks import main as cm
from fr3d.checks import mesure_eventail as ME
from fr3d.checks import pivot_mobile as PM

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_main import echec_attendu  # noqa: E402  (le marqueur du § 17.2, une seule définition)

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

    # § 23.2 : ROUGE à ae07ddd (k 0, MC1 37,6 / 23,8 : recouvrement 0,0 cm, superposé 0,0). Avec le modèle retenu (k 10°,
    # MC1 48 / 39°), le recouvrement à la MCP de RÉFÉRENCE (90°, § 22.4) reste 0 cm, et il est 0 pour tout k de 0 à 45°
    # et pour les deux MC1 : le seul recouvrement > 0 est à MCP 60° (0,26 cm à k 10°). La définition (MCP 90°, IPP et
    # IPD droites) n'est PAS changée pour faire passer le test : à trancher par Pepper (§ 23.7). § 24.3 : au k retenu
    # (31°), nul aussi à MCP 60° et sur toute la plage IPP 0-100° × IPD 0-70° (auriculaire enroulé) ; l'opposition
    # vers l'auriculaire n'est plus exacte (1,20 cm).
    @echec_attendu("recouvrement nul à la MCP de référence (90°) pour tout k de 0 à 45° et les deux MC1 (auriculaire "
                   "replié à la MCP = poteau palmaire, bout à w ≈ 8,3 cm) ; > 0 seulement à MCP 60° : 0,26 cm à k 10° "
                   "— § 23.2, définition du § 22.4 gardée ; à k 31° (§ 24) nul sur toute la plage IPP × IPD")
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
        # FR3DV2-27 § 27.1 : abduction 43° (décision de Pepper, pose 2) ; les trois autres butées inchangées
        # FR3DV2-27 § 32.1 : partage flexion / extension 35 / 18 (décision de Pepper ; était 26,5 / 26,5)
        self.assertEqual(B5.PARAMS.butees_cmc, (("flexion", 35.0), ("extension", 18.0), ("abduction", 43.0),
                                                ("adduction", 17.0)), "butées de CMC déplacées")


if __name__ == "__main__":
    unittest.main()
