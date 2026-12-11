"""FR3DV2-27 § 19 : le pivot du pouce mobile (`fr3d.checks.pivot_mobile`) et sa mesure (`mesures_pivot_mobile.json`).

Le test du contour est GÉNÉRIQUE : il lit le contour de la paume (géométrie de B5), les poses d'opposition dans
l'artefact (configuration engagée du code) et les poses ouvertes de la mesure (butées de B5), et calcule la base du
1ᵉʳ métacarpien avec le code ; aucune pose n'est nommée dans une liste écrite à la main. Règle : une opposition vers un
doigt cubital (v du doigt > v du majeur) a la base DANS le contour ; une pose ouverte (flexion de CMC < 0) a la base à sa
place d'aujourd'hui (pivot fixe) et au bord, pas dedans."""
import json
import unittest
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import arche_flexion as A
from fr3d.checks import mesure_pivot_mobile as MP
from fr3d.checks import pivot_mobile as PM

RACINE = Path(__file__).resolve().parents[1]
ARTEFACT = RACINE / "fr3d/articulations/mesures_pivot_mobile.json"


def _base(amplitude, pose, p):
    PM.installer(amplitude, A.configurations()[MP.ARCHE])
    try:
        return PM.base_mc1(pose, p)
    finally:
        PM.desinstaller()


class TestPivotMobile(unittest.TestCase):

    def test_base_du_pouce_dans_le_contour(self):
        m = json.loads(ARTEFACT.read_text(encoding="utf-8"))
        conf = PM.AMPLITUDE_ENGAGEE
        self.assertIn(conf, m["oppositions"], "l'artefact n'a pas la configuration engagée du code")
        hors, n_opp, n_ouv = [], 0, 0
        for k in MP.LONGUEURS:
            p = MP._p(k)
            amp = PM.configurations(p)[conf]
            c = PM.contour_paume(p)
            for d, x in m["oppositions"][conf].items():
                if B5.v_doigt(d, p) <= B5.v_doigt("majeur", p):
                    continue
                n_opp += 1
                pose = MP.pose_de({**x[f"x{k}"], "doigt": d})
                dist = PM.distance_signee(_base(amp, pose, p)[:2], c)
                if dist > 0.0:
                    hors.append(f"opposition {d} x{k} : base hors du contour de {dist:.3f} cm")
            for nom, pose in MP.poses_ouvertes(p).items():
                if PM.flexion_de(pose) >= 0.0:
                    continue
                n_ouv += 1
                b, b0 = _base(amp, pose, p), _base(0.0, pose, p)
                ecart = max(abs(b[i] - b0[i]) for i in range(3))
                if ecart > 1e-9:
                    hors.append(f"pose ouverte {nom} x{k} : la base a bougé de {ecart:.3f} cm")
                if PM.distance_signee(b[:2], c) < 0.0:
                    hors.append(f"pose ouverte {nom} x{k} : base DANS le contour (plus au bord)")
        self.assertGreaterEqual(n_opp, 6)
        self.assertGreaterEqual(n_ouv, 6)
        self.assertEqual(hors, [])

    def test_degre_continu_et_nul_ouvert(self):
        p = B5.PARAMS
        fl = p.butee_cmc("flexion")
        self.assertEqual(PM.degre_opposition(-p.butee_cmc("extension"), p), 0.0)
        self.assertEqual(PM.degre_opposition(0.0, p), 0.0)
        self.assertEqual(PM.degre_opposition(fl, p), 1.0)
        xs = [-30.0 + 0.01 * i for i in range(6001)]
        s = [PM.degre_opposition(x, p) for x in xs]
        self.assertLess(max(abs(b - a) for a, b in zip(s, s[1:])), 0.01 / fl + 1e-12)   # pas de saut

    def test_translation_ne_depend_que_de_la_flexion(self):
        p = B5.PARAMS
        a = PM.amplitude_engagee(p)
        pose1 = {"pouce": {"cmc_flexion": 15.0, "cmc_abduction": 20.0}}
        pose2 = {"pouce": {"cmc_flexion": 15.0, "cmc_abduction": -10.0}}
        b1 = [x - y for x, y in zip(_base(a, pose1, p), _base(0.0, pose1, p))]
        b2 = [x - y for x, y in zip(_base(a, pose2, p), _base(0.0, pose2, p))]
        for x, y in zip(b1, b2):
            self.assertAlmostEqual(x, y, places=9)
        self.assertAlmostEqual(b1[1], a * 15.0 / p.butee_cmc("flexion"), places=9)

    def test_repos_et_butees_inchanges(self):
        """Le repos ne bouge pas (degré 0 au neutre) ; aucune butée n'est ajoutée ni déplacée ; désinstallé, B5 est
        celui d'origine."""
        p = B5.PARAMS
        avant = dict(p.butees_cmc)
        T0 = B5.transformations(None, p)
        PM.installer(PM.amplitude_engagee(p))
        try:
            T1 = B5.transformations(None, p)
        finally:
            PM.desinstaller()
        for o in T0:
            self.assertEqual(T0[o], T1[o])
        self.assertEqual(dict(B5.PARAMS.butees_cmc), avant)
        self.assertIs(B5.transformations, PM._B5)

    def test_amplitude_hypothese(self):
        self.assertIn("HYPOTHÈSE", PM.STATUT)
        self.assertAlmostEqual(PM.amplitude_engagee(), B5.v_doigt("index") - B5.PARAMS.cmc[1], places=12)
        c = PM.configurations()
        self.assertAlmostEqual(c["pivot_plus_5mm"] - c["pivot_mobile"], 0.5, places=12)
        self.assertAlmostEqual(c["pivot_mobile"] - c["pivot_moins_5mm"], 0.5, places=12)


if __name__ == "__main__":
    unittest.main()
