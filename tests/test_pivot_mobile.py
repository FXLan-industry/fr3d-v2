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
from fr3d.checks import main as cm
from fr3d.checks import mesure_pivot_mobile as MP
from fr3d.checks import pivot_mobile as PM
from fr3d.conventions import nom_os
from fr3d.mesh.maillage import add

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_main import echec_attendu  # noqa: E402  (le marqueur du § 17.2, une seule définition)

RACINE = Path(__file__).resolve().parents[1]
ARTEFACT = RACINE / "fr3d/articulations/mesures_pivot_mobile.json"
MARGE_CM = 0.2      # § 20.3 : la base à au moins 0,2 cm dans le contour en opposition (consigne, d'ici la vraie paume)


def _base(amplitude, pose, p):
    PM.installer(amplitude, A.configurations()[MP.ARCHE])
    try:
        return PM.base_mc1(pose, p)
    finally:
        PM.desinstaller()


class TestPivotMobile(unittest.TestCase):

    # § 19.3 : ROUGE à 306772b + pivot fixe (base hors du contour de 0,562 / 0,566 / 0,570 cm, par le bord RADIAL).
    # § 20.3 : la base doit être à AU MOINS 0,2 cm DANS le contour en opposition vers un doigt cubital (MARGE_CM) ; le
    # contour est celui de la plaque RIGIDE de B5, pas la forme de paume à venir (découpage en trois zones). Rien n'est
    # déplacé (ni C, ni la plaque) pour gagner : le test reste rouge, avec son déficit.
    # § 21.2 — NE PAS « CORRIGER » CE CHIFFRE EN ATTENDANT : le déficit de ~0,2 cm au bord proximal reste ROUGE et
    # honnête. Il se relira sur le contour de la ZONE THÉNAR après le découpage de la paume en trois zones
    # (`wip-fr3dv2-27-paume-trois-zones`), SANS toucher à C (`Parametres.cmc`) ni à la plaque (`debut_paume` 2,7).
    # Ni la marge (MARGE_CM), ni C, ni la plaque ne bougent pour le faire passer.
    # FR3DV2-27 § 34.4 (clôture) : GARDÉ — protège la dette du contour de la base du pouce (plaque rigide contre forme
    # de paume), à relire avec les coques. Chiffres du § 20.3 (C était à u = 2,6 ; 2,0 depuis le § 30).
    @echec_attendu("contour = plaque RIGIDE de B5 (pas la forme de paume du découpage à venir) : la base du pouce est "
                   "sur son bord PROXIMAL (u 2,697 / 2,708 / 2,718 contre debut_paume 2,7 ; C à u = 2,6), la "
                   "translation (v, w) ne change pas u -> déficit sur la marge de 0,2 cm : 0,203 / 0,192 / 0,182 cm "
                   "(x0.9 / x1.0 / x1.1) — § 20.3")
    def test_base_du_pouce_dans_le_contour(self):
        m = json.loads(ARTEFACT.read_text(encoding="utf-8"))
        conf = PM.AMPLITUDE_ENGAGEE
        self.assertIn(conf, m["oppositions"], "l'artefact n'a pas la configuration engagée du code")
        hors, n_opp = [], 0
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
                if dist > -MARGE_CM:
                    hors.append(f"opposition {d} x{k} : base à {-dist:+.3f} cm dans le contour, déficit "
                                f"{dist + MARGE_CM:.3f} cm sur la marge de {MARGE_CM} cm")
        self.assertGreaterEqual(n_opp, 6)
        self.assertEqual(hors, [])

    def test_pose_ouverte_base_au_bord(self):
        """§ 20.3 : en pose ouverte (flexion de CMC < 0, poses lues des butées de B5), la base reste où elle est
        aujourd'hui (pivot fixe, écart nul) et au bord : pas dans le contour. Séparé de l'échec attendu ci-dessus, pour
        rester VU."""
        hors, n_ouv = [], 0
        for k in MP.LONGUEURS:
            p = MP._p(k)
            amp = PM.configurations(p)[PM.AMPLITUDE_ENGAGEE]
            c = PM.contour_paume(p)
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
        self.assertGreaterEqual(n_ouv, 6)
        self.assertEqual(hors, [])

    # FR3DV2-27 § 34.4 (clôture) : GARDÉ — même dette (contour = plaque chanfreinée ou forme de paume), à trancher.
    @echec_attendu("FR3DV2-27 § 27.2 : `contour_paume` est l'enveloppe des pièces `paume*` ; le chanfrein de la zone "
                   "centrale (pour le manchon de CMC) ôte le coin radial-proximal où se trouve la base du pouce : avec "
                   "le pivot engagé elle sort du contour (annulaire x0.9 : +0,5165 cm) — le bord RADIAL retient de "
                   "nouveau la base ; à trancher (contour = plaque chanfreinée ou forme de paume sans le chanfrein)")
    def test_seul_le_bord_proximal_retient_la_base(self):
        """L'échec attendu ci-dessus a la raison qu'il porte, et aucune autre : pour chaque opposition vers un doigt
        cubital, la base ramenée à la marge du bord proximal (u porté au u minimal du contour + 0,2 s'il est en deçà) est
        à 0,2 cm DANS le contour avec le pivot engagé — et ne l'était pas avec le pivot fixe (le rouge du § 19.3 tient
        au bord radial)."""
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
                    dist = PM.distance_signee((max(b[0], u_min + MARGE_CM), b[1]), c)
                    self.assertEqual(dist <= -MARGE_CM + 1e-9, attendu_dedans, f"{conf} {d} x{k} : {dist:.4f} cm")
                    n += 1
        self.assertGreaterEqual(n, 12)

    # § 20.1, ROUGE (525f215, repère de CMC sur l'os main) : paume / manchon 0,235 cm, axe / manchon 0,173, axe /
    # pouce_mc 0,234, bras / pouce_mc 0,269. § 20.2 (repère entier translaté : axe et bras sur `pouce_cmc_repere`, qui
    # partage l'axe avec pouce_mc) : il reste paume / manchon, la plaque RIGIDE traversée par le manchon.
    # § 21 : la même paire est contrôlée dans le CŒUR de B5 (`cm.interpenetrations`, tolérance 0,08 cm écrite dans
    # `cm.SEUIL_MANCHON_PLAQUE_CM` et `test_main::TestCollisions`) ; ici, couche du pivot mobile, le maximum dépasse
    # le seuil (0,083 cm à la pince × 1,1, 0,126 cm à +5 mm) : l'échec attendu reste. CONDITION DE SORTIE : après le
    # découpage en trois zones, la traversée doit être NULLE, et ce test passer (le marqueur est alors retiré).
    # § 22.5 : avec le pivot aligné sur l'index (1,116 cm), le maximum passe à 0,089 cm (pince × 1,0 et × 1,1), 0,128 cm
    # à +5 mm ; aucune paire nouvelle. Rapporté, PAS corrigé (le découpage de la paume les traitera) ; tolérance intacte.
    # FR3DV2-27 § 27.2 : plaque découpée (chanfrein dimensionné sur le pivot ENGAGÉ, 3 modèles × 3 longueurs) — pivot
    # fixe, 1 cm, engagé et −5 mm : 0. Reste la configuration de SENSIBILITÉ +5 mm (chanfrein minimal 1,62 × 2,07 cm,
    # non retenu : il couperait la zone centrale jusqu'à la barre de MC3).
    # FR3DV2-27 § 30 : CMC 1 abaissée (u 2,6 -> 2,0) et MC1 raccourci (Cao 2021) : la sensibilité +5 mm ne traverse
    # plus la plaque — 0 sur toutes les poses de l'artefact (poses de l'artefact, calculées sur l'ancienne géométrie)
    # et les poses ouvertes. Condition de sortie atteinte : marqueur retiré (était « seule la sensibilité +5 mm du
    # pivot traverse encore la plaque (paume / pouce_cmc_manchon 0,017 cm, opposition annulaire x1.1) »).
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
        """§ 20.2 : 0 ouvert et au neutre, 1 au plafond φ = butée de flexion − marge (21,5°), plafond jusqu'à la butée,
        linéaire et continu entre les deux."""
        p = B5.PARAMS
        fl, pl = p.butee_cmc("flexion"), PM.phi_plafond(p)
        # FR3DV2-27 § 32.2 : plafond FIGÉ au calage (26,5 − 5 = 21,5°) ; la butée de flexion est 35° (partage 35 / 18)
        self.assertAlmostEqual(pl, 26.5 - cm.MARGE_BUTEES_CMC_DEG, places=12)
        self.assertAlmostEqual(pl, 21.5, places=12)
        self.assertEqual(PM.FLEXION_CALAGE_PIVOT_DEG, 21.5)
        self.assertEqual(PM.degre_opposition(-p.butee_cmc("extension"), p), 0.0)
        self.assertEqual(PM.degre_opposition(0.0, p), 0.0)
        self.assertEqual(PM.degre_opposition(pl, p), 1.0)
        self.assertEqual(PM.degre_opposition(fl, p), 1.0)
        self.assertAlmostEqual(PM.degre_opposition(pl / 2, p), 0.5, places=12)
        xs = [-30.0 + 0.01 * i for i in range(6001)]
        s = [PM.degre_opposition(x, p) for x in xs]
        self.assertLess(max(abs(b - a) for a, b in zip(s, s[1:])), 0.01 / pl + 1e-12)   # pas de saut

    def test_translation_ne_depend_que_de_la_flexion(self):
        """Même flexion, même translation de la base : s · (A le long de +v, 0,2 le long de +w), rien en u."""
        p = B5.PARAMS
        a = PM.amplitude_engagee(p)
        pose1 = {"pouce": {"cmc_flexion": 15.0, "cmc_abduction": 20.0}}
        pose2 = {"pouce": {"cmc_flexion": 15.0, "cmc_abduction": -10.0}}
        b1 = [x - y for x, y in zip(_base(a, pose1, p), _base(0.0, pose1, p))]
        b2 = [x - y for x, y in zip(_base(a, pose2, p), _base(0.0, pose2, p))]
        for x, y in zip(b1, b2):
            self.assertAlmostEqual(x, y, places=9)
        s = 15.0 / PM.phi_plafond(p)
        self.assertAlmostEqual(b1[0], 0.0, places=9)
        self.assertAlmostEqual(b1[1], a * s, places=9)
        self.assertAlmostEqual(b1[2], PM.COMPOSANTE_W_CM * s, places=9)

    # FR3DV2-27 § 34.4 (clôture) : GARDÉ — protège la dette du calage du pivot (§ 32.6, point 4 : caler sur les
    # oppositions réelles, abduction 38), écart −0,0012 cm écrit, tolérance intacte.
    @echec_attendu("FR3DV2-27 § 32.2 : artefact régénéré (il datait d'avant le § 27.1) — à la pince × 0,9 (CMC −4,1 / "
                   "38, pivot engagé) la base est à w = 0,5988 cm contre > 0,6 (demi-épaisseur de paume), −0,0012 cm. "
                   "Mêmes chiffres à 26,5 / 26,5 : antérieur au partage, masqué par l'artefact périmé")
    def test_composante_w_par_dessus_la_paume(self):
        """§ 22.2 : la base passe PAR-DESSUS la paume, pas au travers. La composante w de la translation est ≥ 0
        (palmaire) à toute flexion de CMC ; à chaque opposition de l'artefact (configuration engagée), la base est montée
        de s·0,2 cm par rapport au pivot fixe et reste du côté palmaire de la plaque (w > demi-épaisseur)."""
        p = B5.PARAMS
        a = PM.amplitude_engagee(p)
        for i in range(-30, 31):
            self.assertGreaterEqual(PM.uvw(add(B5.local((0, 0, 0)), PM.translation(float(i), a, p)))[2], -1e-12)
        m = json.loads(ARTEFACT.read_text(encoding="utf-8"))
        n = 0
        for k in MP.LONGUEURS:
            p = MP._p(k)
            amp = PM.configurations(p)[PM.AMPLITUDE_ENGAGEE]
            for d, x in m["oppositions"][PM.AMPLITUDE_ENGAGEE].items():
                pose = MP.pose_de({**x[f"x{k}"], "doigt": d})
                b, b0 = _base(amp, pose, p), _base(0.0, pose, p)
                s = PM.degre_opposition(PM.flexion_de(pose), p)
                self.assertAlmostEqual(b[2] - b0[2], s * PM.COMPOSANTE_W_CM, places=9)
                self.assertGreater(b[2], p.epaisseur_paume / 2, f"{d} x{k} : base à w = {b[2]:.3f}")
                n += 1
        self.assertGreaterEqual(n, 9)

    def test_repere_entier_translate(self):
        """§ 20.2 : la translation emporte le repère ENTIER de la CMC — origine et axes de Crisco (les os du pouce) ET
        l'axe matériel + le bras (os virtuel `pouce_cmc_repere`). Générique, toutes les poses de l'artefact et les poses
        ouvertes : l'écart centre du manchon / centre de l'axe est celui du pivot fixe (rien n'est dû au pivot) ; avec
        l'axe laissé sur l'os `main` (§ 19), il ne l'était pas aux oppositions (l'écart de 0,87 cm)."""
        m = json.loads(ARTEFACT.read_text(encoding="utf-8"))
        arche = A.configurations()[MP.ARCHE]
        n, ecart_19 = 0, 0.0
        for conf in m["oppositions"]:
            for k in MP.LONGUEURS:
                p = MP._p(k)
                poses = [MP.pose_de({**x[f"x{k}"], "doigt": d}) for d, x in m["oppositions"][conf].items()]
                poses += list(MP.poses_ouvertes(p).values())
                PM.installer(PM.configurations(p)[conf], arche)
                try:
                    for pose in poses:
                        fixe = PM.ecart_manchon_axe(pose, p, "pivot_fixe")
                        self.assertAlmostEqual(PM.ecart_manchon_axe(pose, p, "repere"), fixe, places=9)
                        ecart_19 = max(ecart_19, PM.ecart_manchon_axe(pose, p, "axe_sur_main") - fixe)
                        D = PM.rigide_repere(pose, p)
                        for nom, o, mm in PM.pieces_posees(pose, arche, p):
                            if "pouce_cmc_axe" in nom or "pouce_cmc_bras" in nom:
                                self.assertEqual(o, nom_os(PM.REPERE_CMC, "L"))
                        self.assertEqual(D.t, PM.translation(PM.flexion_de(pose), PM.configurations(p)[conf], p))
                        n += 1
                finally:
                    PM.desinstaller()
        self.assertGreaterEqual(n, 4 * 3 * 6)
        self.assertGreater(ecart_19, 0.8)          # l'écart du § 19 existait (axe sur main), il a disparu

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
        """§ 22.1 : l'amplitude engagée est la distance de C (opposition vers l'annulaire, pivot fixe) à l'axe du 2ᵉ
        métacarpien — hypothèse (consigne Tony, alignement index) ; le 1 cm du § 20.2 reste une configuration mesurée."""
        self.assertIn("HYPOTHÈSE", PM.STATUT)
        self.assertEqual(PM.amplitude_engagee(), PM.amplitude_alignee())
        # FR3DV2-27 § 32.2 : réaligné sur la lecture au nouveau neutre — 1,116 (§ 22.1, neutre 37,6 / 23,8) -> 1,102 cm
        # (neutre 31,7 / 22,3, orientation 21,0 ; −0,014). Pose de calage figée (21,5 / 20) : le partage 35 / 18 ne
        # la déplace pas.
        self.assertAlmostEqual(PM.amplitude_engagee(), 1.102, places=3)
        self.assertEqual(PM.configurations()["pivot_1cm"], 1.0)
        self.assertEqual(PM.COMPOSANTE_W_CM, 0.2)
        c = PM.configurations()
        self.assertAlmostEqual(c["pivot_plus_5mm"] - c["pivot_mobile"], 0.5, places=12)
        self.assertAlmostEqual(c["pivot_mobile"] - c["pivot_moins_5mm"], 0.5, places=12)


if __name__ == "__main__":
    unittest.main()
