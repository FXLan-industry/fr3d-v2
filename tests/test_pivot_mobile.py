"""FR3DV2-27 § 19 : le pivot du pouce mobile (`fr3d.checks.pivot_mobile`) et sa mesure (`mesures_pivot_mobile.json`).

Le test du contour est GÉNÉRIQUE : il lit le contour de la paume (géométrie de B5), les poses d'opposition dans
l'artefact (configuration engagée du code) et les poses ouvertes de la mesure (butées de B5), et calcule la base du
1ᵉʳ métacarpien avec le code ; aucune pose n'est nommée dans une liste écrite à la main. Règle : une opposition vers un
doigt cubital (v du doigt > v du majeur) a la base DANS le contour ; une pose ouverte (flexion de CMC < 0) a la base à sa
place d'aujourd'hui (pivot fixe) et au bord, pas dedans."""
import json
import sys
import unittest
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import arche_flexion as A
from fr3d.checks import mesure_pivot_mobile as MP
from fr3d.checks import pivot_mobile as PM
from fr3d.conventions import nom_os

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_main import echec_attendu  # noqa: E402  (le marqueur du § 17.2, une seule définition)

RACINE = Path(__file__).resolve().parents[1]
ARTEFACT = RACINE / "fr3d/articulations/mesures_pivot_mobile.json"


def _base(amplitude, pose, p):
    PM.installer(amplitude, A.configurations()[MP.ARCHE])
    try:
        return PM.base_mc1(pose, p)
    finally:
        PM.desinstaller()


class TestPivotMobile(unittest.TestCase):

    # § 19.3 : ROUGE à 306772b + pivot fixe (base hors du contour de 0,562 / 0,566 / 0,570 cm, par le bord RADIAL) ;
    # avec le pivot mobile, la base passe le bord radial (v −3,74 -> −2,87, 0,31 cm en dedans) mais reste SUR le bord
    # PROXIMAL de la plaque : u de la base 2,697 / 2,708 / 2,718 contre u = 2,7 (`debut_paume`, recul pour le poignet) ->
    # dehors de 0,003 cm à × 0,9, dedans de 0,008 / 0,018 cm à × 1,0 / × 1,1. La translation (le long de +v) ne change
    # pas u : le verdict tient au bord proximal, pas au pivot. Rien n'est déplacé (ni C, ni la plaque) : à Pepper.
    @echec_attendu("base du pouce SUR le bord proximal de la plaque (u 2,697 < 2,7 à × 0,9, dehors de 0,003 cm) : "
                   "C (u = 2,6) est sous debut_paume (2,7) ; le pivot mobile (le long de +v) ne change pas u — § 19.3")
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

    def test_seul_le_bord_proximal_retient_la_base(self):
        """L'échec attendu ci-dessus a la raison qu'il porte, et aucune autre : pour chaque opposition vers un doigt
        cubital, la base ramenée sur le bord proximal du contour (u porté au u minimal du contour s'il est en deçà) est
        DANS le contour avec le pivot engagé — et ne l'était pas avec le pivot fixe (le rouge du § 19.3 tient au bord
        radial)."""
        m = json.loads(ARTEFACT.read_text(encoding="utf-8"))
        n = 0
        for conf, attendu_dedans in ((PM.AMPLITUDE_ENGAGEE, True), ("pivot_fixe", False)):
            for k in MP.LONGUEURS:
                p = MP._p(k)
                c = PM.contour_paume(p)
                u_min = min(q[0] for q in c)
                for d, x in m["oppositions"][conf].items():
                    if B5.v_doigt(d, p) <= B5.v_doigt("majeur", p):
                        continue
                    b = _base(PM.configurations(p)[conf], MP.pose_de({**x[f"x{k}"], "doigt": d}), p)
                    dist = PM.distance_signee((max(b[0], u_min), b[1]), c)
                    self.assertEqual(dist <= 0.0, attendu_dedans, f"{conf} {d} x{k} : {dist:.4f} cm")
                    n += 1
        self.assertGreaterEqual(n, 12)

    def test_manchon_de_cmc_controle(self):
        """§ 20.1 : la paire d'os main / pouce_mc entre dans le contrôle d'interpénétration. Générique : toutes les
        poses de l'artefact (chaque configuration du pivot, chaque opposition, chaque longueur) et les poses ouvertes
        (butées de B5), toutes les paires de pièces des deux os ; le défaut est écrit avec sa pénétration en cm et la
        pose où elle est maximale."""
        couple = (nom_os("main", "L"), nom_os("pouce_mc", "L"))
        self.assertNotIn(tuple(sorted(couple)), PM.exclusions())
        m = json.loads(ARTEFACT.read_text(encoding="utf-8"))
        arche = A.configurations()[MP.ARCHE]
        pire, n = {}, 0
        for conf in m["oppositions"]:
            for k in MP.LONGUEURS:
                p = MP._p(k)
                poses = {f"opposition {d}": MP.pose_de({**x[f"x{k}"], "doigt": d})
                         for d, x in m["oppositions"][conf].items()}
                poses.update({f"ouverte {nom}": pose for nom, pose in MP.poses_ouvertes(p).items()})
                for nom, pose in poses.items():
                    PM.installer(PM.configurations(p)[conf], arche)
                    try:
                        P = [x for x in PM.pieces_posees(pose, arche, p)
                             if x[1] in couple]
                    finally:
                        PM.desinstaller()
                    paires, n_ctl = PM.interpenetrations(P)
                    n += n_ctl
                    for x in paires:
                        if x["penetration_cm"] >= pire.get(x["paire"], (-1.0,))[0]:
                            pire[x["paire"]] = (x["penetration_cm"], f"{conf} {nom} x{k}")
        self.assertGreater(n, 0)
        self.assertEqual([f"{q} : {c:.3f} cm ({pose})" for q, (c, pose) in sorted(pire.items())], [])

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
