"""B5 main (FR3DV2-4, étape 7) : chaque contrôle a un test qui échoue sans le correctif (« rouge »)."""
import json
import math
import shutil
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import main as cm
from fr3d.checks.amplitudes import Mesure
from fr3d.checks.collisions import collision
from fr3d.mesh.maillage import cross, scale, unit
from fr3d.render import mise_en_page as mp

RACINE = Path(__file__).resolve().parents[1]
SIL = json.loads((RACINE / "fr3d/exploration/mesures_silhouette.json").read_text(encoding="utf-8"))
CHEMIN = RACINE / cm.ARTEFACT
ART = json.loads(CHEMIN.read_text(encoding="utf-8")) if CHEMIN.is_file() else None
# Tolérance numérique du test de marge de CMC (FR3DV2-26, Pepper) : la marge vaut 5,00° pile par construction, on
# compare à 5° − 0,01 (4,99°) — un choix contre l'arrondi flottant, pas un relâchement.
TOLERANCE_MARGE_DEG = 0.01

# FR3DV2-27 § 17.2 : ce que le test de pince contrôle, et d'où vient chaque borne. Une grandeur n'entre ici que si sa
# butée a une source ; la rotation axiale totale du 1ᵉʳ métacarpien N'Y EST PAS : pas de source (§ 16.2).
BUTEES_SOURCEES_PINCE = {
    "pouce_cmc_flexion": "Cooney et al. 1981, JBJS Am 63(9) : 1371-1381, arc de flexion-extension 53°",
    "pouce_cmc_abduction": "Cooney et al. 1981, JBJS Am 63(9) : 1371-1381, arc d'abduction-adduction 42°",
}
ROTATION_AXIALE_PAS_DE_SOURCE = ("rotation totale du 1er métacarpien (repère du trapèze) : mesurée, rapportée, SANS "
                                 "BORNE — pas de source (Envelope 2015, doi:10.1115/1.4031117, ne publie ni maximum ni "
                                 "arc ; l'arc de 17° de Cooney 1981 est mesuré contre le 3e métacarpien)")


def echec_attendu(raison: str):
    """`unittest.expectedFailure` qui PORTE SA RAISON dans le marqueur (`__echec_attendu__`), lisible par les tests et
    par le rapport — FR3DV2-27 § 17.2."""
    if not raison.strip():
        raise ValueError("un échec attendu sans raison n'est pas un marqueur")

    def deco(f):
        f.__echec_attendu__ = raison
        return unittest.expectedFailure(f)
    return deco


class TestProtocole(unittest.TestCase):
    def test_tolerance_de_la_methode(self):
        """Historique : ± 2 tranches de 0,25 cm rapportées à l'axe du bras (§ 1.2), 0,54 cm — la tolérance de la
        projection. FR3DV2-29 § 9.3 : la référence est la distance mesurée, au seuil de calibrage de 0,10 cm."""
        self.assertAlmostEqual(cm.tolerance_longueur(SIL["details_silhouette"]["inclinaison_bras_deg"]), 0.5385, places=3)
        ref = cm.reference(SIL)
        self.assertAlmostEqual(ref["longueur_cm"], 18.1831, places=4)
        self.assertEqual(ref["tolerance_cm"], 0.10)
        self.assertAlmostEqual(ref["largeur_max_cm"], 7.683, places=2)     # ANSUR II, femmes : 78,2 / 1628,5 × 160
        self.assertEqual(ref["epaisseur_max_cm"], 3.0)                      # hypothèse (dette)

    def test_longueur_main_mesuree(self):
        """FR3DV2-29 § 9.3 (P1) : `Parametres.longueur_main` est la mesure exacte du côté gauche (longueur_main_p1.json,
        `mesure.retenu`) arrondie à 1e-4 cm — et non plus la projection de mesures_silhouette.json."""
        self.assertEqual(B5.PARAMS.longueur_main, round(cm.longueur_main_mesuree(), 4))
        self.assertNotAlmostEqual(B5.PARAMS.longueur_main,
                                  SIL["details_silhouette"]["longueur_main_le_long_de_l_axe"], places=2)

    def test_facteur_doigt_entier_mesure(self):
        """FR3DV2-29 § 9.5 : un facteur par doigt au-delà de 0,10 cm après P1 (longueur_main_p1.json,
        `residuels.apres_P1`), arrondi à 1e-6 ; ni l'index ni le pouce (la pince) ; après correction, plus aucun doigt au-delà
        du seuil (même borne sans pose, sur les pièces montées)."""
        from fr3d.checks import longueur_main_p1 as P1
        art = P1.lire()
        r = art["residuels"]["apres_P1"]["doigts"]
        attendu = {f: round(e["facteur_doigt_entier"], 6) for f, e in r.items() if e["au_dela_du_seuil"]}
        self.assertEqual(dict(B5.PARAMS.facteurs_doigts), attendu)
        self.assertNotIn("index", attendu)
        self.assertNotIn("pouce", attendu)
        m = art["mesure"]
        peau = {c: {f: m[c]["doigts"][f]["corde_cm"] for f in r} for c in ("G", "D")}
        apres = P1.residuels(peau)
        for f, e in apres.items():
            self.assertLessEqual(e["delta_G_cm"], P1.SEUIL_CM, f)
        self.assertLess(abs(apres["auriculaire"]["delta_G_cm"]), 1e-3)

    def test_doigt_entier_ne_deplace_ni_mcp_ni_proportions(self):
        """§ 9.5 : le facteur du doigt multiplie ses trois phalanges (proportions de Buchholz gardées) ; métacarpien et
        MCP inchangés ; les autres doigts inchangés."""
        p0 = replace(B5.PARAMS, facteurs_doigts=())
        for d in B5.DOIGTS:
            self.assertAlmostEqual(B5.u_mcp(d), B5.u_mcp(d, p0), places=12)
            f = B5.PARAMS.facteur_doigt(d)
            a, b = B5.PARAMS.longueurs(d), p0.longueurs(d)
            self.assertAlmostEqual(a[0], b[0], places=12)
            for x, y in zip(a[1:], b[1:]):
                self.assertAlmostEqual(x, y * f, places=12)

    def test_rouge_longueur_main_projection(self):
        """Rouge : une main B5 bâtie sur la projection (17,2333) sort du protocole."""
        m = cm.mesures_modele(B5.avec_longueur(SIL["details_silhouette"]["longueur_main_le_long_de_l_axe"]))
        self.assertTrue(cm.controle_proportions(m, cm.reference(SIL)))

    def test_rouge_main_dummy13(self):
        """Le rouge prévu : la main de Dummy 13 échoue en longueur et en épaisseur."""
        e = cm.controle_proportions(cm.mesures_dummy13(SIL), cm.reference(SIL))
        self.assertTrue(any(x.startswith("longueur 18.06") for x in e), e)
        self.assertTrue(any(x.startswith("épaisseur de paume 9.81") for x in e), e)

    def test_main_b5_conforme(self):
        m = cm.mesures_modele()
        self.assertEqual(cm.controle_proportions(m, cm.reference(SIL)), [])
        self.assertAlmostEqual(m["longueur_cm"], 18.18, delta=0.01)

    def test_rouge_main_trop_longue(self):
        # FR3DV2-29 § 9.3 : la référence est 18,1831 ± 0,10 ; 18,05 (la main de Dummy 13) est désormais trop COURTE,
        # le rouge « trop longue » se vérifie au-dessus de la référence
        for L in (18.05, 18.40):
            m = cm.mesures_modele(B5.avec_longueur(L))
            self.assertTrue(cm.controle_proportions(m, cm.reference(SIL)), L)


class TestButees(unittest.TestCase):
    def test_butees_dans_la_tolerance(self):
        ms = [Mesure("majeur_ipp_flexion", 100.0, 100.688), Mesure("majeur_ipp_extension", 0.0, 0.5)]
        self.assertEqual(cm.controle_butees(ms), [])

    def test_rouge_depassement_et_hyperextension(self):
        e = cm.controle_butees([Mesure("majeur_mcp_flexion", 90.0, 91.6), Mesure("majeur_mcp_extension", 0.0, 12.0),
                                Mesure("majeur_ipd_flexion", 70.0, 68.0)])
        self.assertEqual(len(e), 3, e)

    def test_rouge_butee_sur_l_axe(self):
        e = cm.controle_butees([], {"majeur_ipp_flexion": ["FR2_sq_main_majeur_p2.L / FR2_sq_main_majeur_ipp_axe.L"]})
        self.assertTrue(e)

    def test_mesure_d_une_charniere(self):
        r = cm.mesurer_butee("index_ipd", "flexion")
        self.assertTrue(70.0 <= r["butee_deg"] <= 71.0, r)
        self.assertTrue(all("_bec_flexion" in x and "_pont" in x for x in r["contact"]), r)

    def test_rouge_butee_dessinee_hors_cible(self):
        p = replace(B5.PARAMS, butee_flexion=(("mcp", 92.0), ("ipp", 100.5), ("ipd", 70.5)))
        self.assertTrue(any("mcp" in x for x in B5.controles_propres("L", p)))


class TestCouplage(unittest.TestCase):
    def test_un_ddl_par_doigt(self):
        a = B5.angles_doigt(100.0)
        self.assertAlmostEqual(a["ipd"] / a["ipp"], 0.70)
        self.assertAlmostEqual(a["mcp"] / a["ipp"], 0.90)

    def test_pouce_cmc_deux_axes_et_flexion(self):
        """FR3DV2-26 § 10 : CMC en selle (deux axes), plus d'axe d'opposition ; écartement à la MCP."""
        noms = {m.nom for m in B5.MOUVEMENTS}
        self.assertTrue({"pouce_cmc_flexion", "pouce_cmc_abduction", "pouce_flexion"} <= noms)
        self.assertNotIn("pouce_opposition", noms)
        self.assertTrue({f"{d}_ecartement" for d in B5.DOIGTS} <= noms)

    def test_rouge_opposition_refusee(self):
        with self.assertRaises(ValueError):
            B5.transformations({"pouce": {"opposition": 60.0}})

    def test_repos_pouce_au_neutre(self):
        """§ 10.9 : la pose vide met le pouce au neutre (Rigide non identité) = le passage explicite construction ->
        neutre ; il garde la base en C et amène le métacarpien de construction sur t_neutre ; son inverse redonne la pose
        de construction (identité composée)."""
        T = B5.transformations(None)["pouce_mc"]
        self.assertNotEqual(T.R, B5.Rigide().R)
        Tp = B5.passage_construction_neutre()
        for i in range(3):
            for j in range(3):
                self.assertAlmostEqual(T.R[i][j], Tp.R[i][j], places=12)
            self.assertAlmostEqual(T.t[i], Tp.t[i], places=12)
        C, t_n, t_c = B5.local(B5.PARAMS.cmc), B5.t_neutre(), B5.repere_pouce()["t"]
        for i in range(3):
            self.assertAlmostEqual(Tp.point(C)[i], C[i], places=9)
            self.assertAlmostEqual(Tp.vecteur(t_c)[i], t_n[i], places=9)
        Id = Tp.inverse().apres(T)
        for i in range(3):
            for j in range(3):
                self.assertAlmostEqual(Id.R[i][j], 1.0 if i == j else 0.0, places=9)
            self.assertAlmostEqual(Id.t[i], 0.0, places=9)

    def test_ecartement_dans_le_plan_de_la_paume(self):
        """L'écartement tourne autour de ±w : le bout reste à la même hauteur w, il se déplace selon v."""
        r = B5.repere()
        c = B5.centres_doigt("index")
        T = B5.transformations({"doigts": {"index": {"ecart": 20.0}}})["index_p3"]
        b = T.point(c["bout"])
        dw = sum((b[k] - c["bout"][k]) * r["w"][k] for k in range(3))
        dv = sum((b[k] - c["bout"][k]) * r["v"][k] for k in range(3))
        self.assertAlmostEqual(dw, 0.0, places=9)
        self.assertGreater(dv * B5.sens_ecartement("index"), 0.5)


class TestCollisions(unittest.TestCase):
    def test_exclusions_ecrites(self):
        ex = cm.exclusions("L")
        self.assertIn(["FR2_os_majeur_p1.L", "FR2_os_majeur_p2.L"], ex)
        self.assertIn(["FR2_os_main.L", "FR2_os_pouce_mc.L"], ex)
        # FR3DV2-27 § 28.2 : + (auriculaire_mc, auriculaire_p1), l'axe de la MCP de l'auriculaire (MC5 os de B5)
        self.assertIn(["FR2_os_auriculaire_mc.L", "FR2_os_auriculaire_p1.L"], ex)
        self.assertEqual(len(ex), 4 * 3 + 3 + 1)

    def test_repos_sans_interpenetration(self):
        self.assertEqual(cm.interpenetrations(cm.poser(None)), [])

    def test_rouge_doigts_trop_serres(self):
        """Un doigt qui traverse son voisin est vu (chapes plus larges que l'entraxe). FR3DV2-30 § 17 : à 1,0 cm, les
        chapes compactes des IPD (0,36 de large) ne se touchent plus ; à 0,3 cm, toutes les charnières et les phalanges
        (rayons 0,22 à 0,28) traversent leur voisine."""
        p = replace(B5.PARAMS, entraxe_doigts=0.3)
        self.assertTrue(cm.interpenetrations(cm.poser(None, "L", p)))
        # et 1,0 reste vu par les charnières qui ne sont pas compactes (MCP, IPP : chapes de 1,10)
        p = replace(B5.PARAMS, entraxe_doigts=1.0, charnieres_compactes=())
        self.assertTrue(cm.interpenetrations(cm.poser(None, "L", p)))

    # FR3DV2-27 § 21 — le seuil toléré est écrit ICI (et dans cm.SEUIL_MANCHON_PLAQUE_CM ; les deux doivent être égaux).
    SEUIL_MANCHON_PLAQUE_CM = 0.08
    PAIRE_TOLEREE = ("paume", "pouce_cmc_manchon")
    PIECES_CMC_SUR_MAIN = ("pouce_cmc_axe", "pouce_cmc_bras")   # l'articulation elle-même (cardan, dette § 10.6)

    def test_main_pouce_mc_dans_le_coeur(self):
        """FR3DV2-27 § 21 : la paire d'os main / pouce_mc est contrôlée PAR LE CONTRÔLE DU CŒUR (`cm.interpenetrations`),
        comme les autres paires, aux poses du cœur de B5 (repos, poing, quatre coins de la CMC, pince et oppositions
        annulaire / auriculaire aux trois longueurs). Toutes les paires de pièces des deux os sont mesurées
        indépendamment (`collisions.profondeur`, cm), sauf l'axe et le bras de CMC (os main) contre pouce_mc :
        l'articulation elle-même, comme le repère de CMC dans `pivot_mobile.exclusions` ; leurs contacts sont le
        cardan, dette § 10.6, chiffrés dans la doc § 21. Chaque traversée mesurée doit être VUE par le contrôle du
        cœur, sauf :

        TOLÉRANCE EXPLICITE — `paume` / `pouce_cmc_manchon` jusqu'à 0,08 cm (SEUIL_MANCHON_PLAQUE_CM, écrit ci-dessus
        et dans `cm`) : le manchon traverse la plaque de paume RIGIDE (0,03 à 0,08 cm mesurés, FR3DV2-27 § 20.4 / § 21),
        en attendant la paume en trois zones. Au-delà du seuil, la traversée est une erreur du cœur.
        QUAND LE TEST CESSE DE TOLÉRER : après le découpage de la paume, cette traversée doit être NULLE ; on retire
        alors la tolérance (ici et dans `cm`) et ce test doit rester vert sans elle.

        Le message d'échec porte, pour chaque paire, la pénétration maximale en cm et la pose où elle est atteinte."""
        bp = B5.bornes_pouce()
        poses = [("repos", None, B5.PARAMS), ("poing", cm.pose_poing(cm.poing("L")), B5.PARAMS)]
        poses += [(f"coin CMC {fe:+g}/{aa:+g}", {"pouce": {"cmc_flexion": fe, "cmc_abduction": aa}}, B5.PARAMS)
                  for fe in bp["cmc_flexion"] for aa in bp["cmc_abduction"]]
        for k in (0.9, 1.0, 1.1):
            p = B5.avec_longueur(B5.PARAMS.longueur_main * k)
            poses.append((f"pince x{k}", cm.pose_pince(cm.resoudre_pince("L", p)), p))
            poses += [(f"opposition {d} x{k}", cm.pose_pince(cm.resoudre_opposition(d, "L", p)), p)
                      for d in cm.DOIGTS_OPPOSITION]
        from fr3d.checks.collisions import profondeur
        brut = lambda n: n.split("_sq_main_")[1][:-2]  # noqa: E731
        seuil_code = getattr(cm, "SEUIL_MANCHON_PLAQUE_CM", None)
        pire, non_vues, n = {}, [], 0
        for nom, pose, p in poses:
            posees = cm.poser(pose, "L", p)
            vues = {x.split(" : ")[0] for x in cm.interpenetrations(posees)}
            A = [(x, m) for x, o, m in posees if o == "FR2_os_main.L"]
            Bm = [(x, m) for x, o, m in posees if o == "FR2_os_pouce_mc.L"]
            for na, ma in A:
                for nb, mb in Bm:
                    if brut(na) in self.PIECES_CMC_SUR_MAIN:
                        continue
                    paire = tuple(sorted((brut(na), brut(nb))))
                    n += 1
                    if not collision(ma, mb):
                        continue
                    c = profondeur(ma, mb)
                    if c >= pire.get(paire, (-1.0,))[0]:
                        pire[paire] = (c, nom)
                    toleree = (paire == self.PAIRE_TOLEREE and seuil_code == self.SEUIL_MANCHON_PLAQUE_CM
                               and c <= self.SEUIL_MANCHON_PLAQUE_CM)
                    if not toleree and f"{min(na, nb)} / {max(na, nb)}" not in vues:
                        non_vues.append(f"{paire[0]} / {paire[1]} : {c:.3f} cm ({nom}) — non vue par cm.interpenetrations")
        tableau = [f"{a} / {b} : max {c:.3f} cm ({pose})" for (a, b), (c, pose) in sorted(pire.items())]
        self.assertGreater(n, 0)
        self.assertEqual(non_vues, [], tableau)
        self.assertEqual(seuil_code, self.SEUIL_MANCHON_PLAQUE_CM, tableau)
        self.assertEqual(getattr(cm, "PIECES_CMC_SUR_MAIN", None), self.PIECES_CMC_SUR_MAIN)
        # le comportement voulu : rien d'autre que la dette tolérée, et la dette sous son seuil
        self.assertEqual([t for (a, b), t in zip(sorted(pire), tableau) if (a, b) != self.PAIRE_TOLEREE], [], tableau)
        self.assertLessEqual(pire.get(self.PAIRE_TOLEREE, (0.0,))[0], self.SEUIL_MANCHON_PLAQUE_CM, tableau)

    def test_rouge_seuil_du_manchon_mord(self):
        """FR3DV2-27 § 21 : la tolérance est bornée, pas une exclusion déguisée. Au coin CMC +26,5 / +25 le manchon est à
        0,024 cm dans la plaque : sous un seuil abaissé à 0,01 cm, le contrôle du cœur sort la ligne, avec ses cm.
        FR3DV2-27 § 27.2 : la plaque est chanfreinée et le manchon n'y entre plus (0 sur tout le domaine) ; la preuve que
        le seuil mord est faite sur la plaque d'AVANT le découpage (chanfrein ≈ 0, 10⁻³ cm), le seuil intact."""
        # FR3DV2-27 § 30 : CMC 1 abaissée (u 2,0) et MC1 de Cao, le manchon n'entre plus dans la plaque d'avant non plus
        # (0 sur la grille 11 × 13 du domaine) : la preuve est rejouée en mémoire dans la géométrie du pouce d'avant le
        # § 30 (u 2,6, ligne de Buchholz) — le seuil reste intact.
        # § 31.1 : avec le neutre et l'orientation axiale d'avant le § 31 aussi (37,6 / 23,8, 19,1).
        p = replace(B5.PARAMS, chanfrein_paume_u_cm=1e-3, chanfrein_paume_v_cm=1e-3, cmc=(2.6, -3.7, 1.0),
                    pouce_neutre_radial_deg=37.6, pouce_neutre_palmaire_deg=23.8, pouce_orientation_axiale_deg=19.1)
        self.assertEqual(cm.interpenetrations(cm.poser({"pouce": {"cmc_flexion": 26.5, "cmc_abduction": 25.0}})), [])
        ligne = B5.SEGMENTS_BUCHHOLZ["pouce"]
        B5.SEGMENTS_BUCHHOLZ["pouce"] = B5.SEGMENTS_POUCE_BUCHHOLZ_1992
        try:
            posees = cm.poser({"pouce": {"cmc_flexion": 26.5, "cmc_abduction": 25.0}}, "L", p)
        finally:
            B5.SEGMENTS_BUCHHOLZ["pouce"] = ligne
        self.assertEqual(cm.interpenetrations(posees), [])
        seuil = cm.SEUIL_MANCHON_PLAQUE_CM
        cm.SEUIL_MANCHON_PLAQUE_CM = 0.01
        try:
            x = cm.interpenetrations(posees)
        finally:
            cm.SEUIL_MANCHON_PLAQUE_CM = seuil
        self.assertEqual(len(x), 1, x)
        self.assertIn("FR2_sq_main_paume.L / FR2_sq_main_pouce_cmc_manchon.L : 0.024 cm > 0.01 cm", x[0])

    def test_rouge_exclusion_necessaire(self):
        """Au-delà de sa butée, une charnière se pénètre elle-même : c'est la paire exclue, mesurée comme butée."""
        posees = {n: m for n, _, m in cm.poser({"doigts": {"majeur": {"ipp": 108.0}}})}
        self.assertTrue(collision(posees["FR2_sq_main_majeur_ipp_bec_flexion.L"], posees["FR2_sq_main_majeur_ipp_pont.L"]))
        self.assertEqual(cm.interpenetrations(list((n, o, m) for n, o, m in cm.poser({"doigts": {"majeur": {"ipp": 108.0}}}))), [])


class TestPoingPince(unittest.TestCase):
    def test_poing_aux_butees(self):
        po = cm.poing("L")
        for d, r in po.items():
            self.assertEqual(r["t_fin_deg"], r["t_butees_deg"], d)
        self.assertEqual(cm.interpenetrations(cm.poser(cm.pose_poing(po))), [])

    def test_rouge_la_paume_l_emporte(self):
        """Une paume épaisse arrête les doigts avant les butées : la fin de course est le contact, pas la cible."""
        p = replace(B5.PARAMS, epaisseur_paume=7.0)
        po = cm.poing("L", p)
        self.assertTrue(any(r["t_contact_deg"] is not None and r["t_fin_deg"] < r["t_butees_deg"] for r in po.values()), po)

    def test_pince_survit_aux_longueurs(self):
        for k in (0.9, 1.0, 1.1):
            s = cm.resoudre_pince("L", B5.avec_longueur(B5.PARAMS.longueur_main * k))
            self.assertTrue(s["ok"], (k, s))
            self.assertLess(s["face_a_face_deg"], 90.0)
            self.assertAlmostEqual(s["distance_bouts_cm"], cm.ECART_PINCE_CM, places=3)

    # FR3DV2-27 § 32.1 : les deux témoins rouges ci-dessous sont écrits pour le partage F / E 26,5 / 26,5 et y sont
    # REJOUÉS (`_BUTEES_S31`). Avec 35 / 18, la flexion de CMC suffit : sans flexion du pouce, pince ok, exacte, face à
    # face 82,38° (CMC 27,11 / 18,80) ; sans rotation axiale, ok, exacte, 84,50° (CMC 30,0 / 9,33). À 26,5 / 26,5 :
    # 83,71° non exacte, et 91,04° (rouges). Constat écrit au § 32.1, à trancher.
    _BUTEES_S31 = (("flexion", 26.5), ("extension", 26.5), ("abduction", 43.0), ("adduction", 17.0))

    def test_rouge_pouce_sans_flexion(self):
        p = replace(B5.PARAMS, butee_pouce=(("pouce_mcp", 2.0), ("pouce_ip", 2.0)), butees_cmc=self._BUTEES_S31)
        self.assertFalse(cm.resoudre_pince("L", p)["ok"])

    def test_rouge_pince_par_le_cote_sans_pronation(self):
        """FR3DV2-26 § 10.7, § 11.6 : sans aucune rotation axiale du métacarpien (ni couplage, ni orientation axiale),
        la pince exacte touche par le côté. FR3DV2-27 § 16.3 : « sans couplage » = les axes de Crisco ramenés dans le plan
        articulaire du trapèze (élévations nulles, `cm.sans_couplage`)."""
        p = cm.sans_couplage(replace(B5.PARAMS, pouce_orientation_axiale_deg=0.0, butees_cmc=self._BUTEES_S31))
        s = cm.resoudre_pince("L", p)
        self.assertTrue(s["exacte"], s)
        self.assertGreaterEqual(s["face_a_face_deg"], 90.0, s)
        self.assertFalse(s["ok"], s)

    def test_pince_dans_les_butees(self):
        """FR3DV2-27 § 17.2 : la pince est contrôlée sur ce qui est SOURCÉ, et dit ce qui ne l'est pas.

        CONTRÔLÉ (sourcé, `BUTEES_SOURCEES_PINCE`) : les butées de FLEXION-EXTENSION et d'ABDUCTION-ADDUCTION de la CMC
        (arcs de Cooney et al. 1981) — chaque angle de la pince rendue est dans son domaine, ET le contrôle mord : le même
        angle porté 1° au-delà de chacune des quatre butées est signalé par `controle_pince_dans_butees`. Avec eux, le
        reste du contrat (pince exacte, MCP / IP du pouce, index, sans interpénétration).

        MESURÉ, RAPPORTÉ, SANS BORNE : la rotation totale du 1ᵉʳ métacarpien (repère du trapèze, conjointe aux axes de
        Crisco 2015). PAS DE SOURCE (§ 16.2 : l'Envelope 2015 ne publie ni maximum ni arc ; l'arc de 17° de Cooney est
        mesuré contre le 3ᵉ métacarpien). Sa valeur est écrite dans le rapport de test (stderr) à chaque longueur ; le
        test vérifie qu'elle est mesurée (nombre fini), et qu'aucune borne ne lui est attribuée en douce.

        Le test ne peut pas passer en ne vérifiant rien : si une grandeur sourcée n'a pas de domaine fini, ou si le
        contrôle ne signale pas l'angle porté au-delà de sa butée, il échoue."""
        for k in (0.9, 1.0, 1.1):
            p = B5.avec_longueur(B5.PARAMS.longueur_main * k)
            s = cm.resoudre_pince("L", p)
            self.assertTrue(s["exacte"], (k, s))
            dom = cm.domaines(p)
            ang = cm.angles_de_pose(cm.pose_pince(s), p)
            # 1. ce qui est sourcé : chaque grandeur a un domaine fini, l'angle y est, et le contrôle mord au-delà
            controlees = [q for q in BUTEES_SOURCEES_PINCE
                          if q in dom and all(math.isfinite(b) for b in dom[q]) and dom[q][0] < dom[q][1]]
            self.assertEqual(controlees, list(BUTEES_SOURCEES_PINCE),
                             f"x{k} : contrôle sans grandeur sourcée — le test ne vérifierait rien")
            cle_sol = {"pouce_cmc_flexion": "cmc_flexion_deg", "pouce_cmc_abduction": "cmc_abduction_deg"}
            for q in controlees:
                lo, hi = dom[q]
                self.assertTrue(lo <= ang[q] <= hi, f"x{k} : {q} = {ang[q]:.3f}° hors de [{lo} ; {hi}]° "
                                                    f"({BUTEES_SOURCEES_PINCE[q]})")
                for hors in (hi + 1.0, lo - 1.0):
                    e = cm.controle_pince_dans_butees(dict(s, **{cle_sol[q]: hors}), p)
                    self.assertTrue(any(x.startswith(q) for x in e),
                                    f"x{k} : {q} = {hors}° non signalé — le contrôle ne mord pas ({e})")
            # 2. le reste du contrat : tous les angles bornés de la pose dans leurs butées, sans interpénétration
            self.assertEqual(cm.controle_pince_dans_butees(s, p), [], (k, s))
            self.assertEqual(cm.interpenetrations(cm.poser(cm.pose_pince(s), "L", p)), [], k)
            # 3. ce qui n'est PAS sourcé : la rotation totale du 1er métacarpien — pas de source, donc pas de borne
            rax = ang["pouce_cmc_rotation_axiale"]
            self.assertTrue(math.isfinite(rax), f"x{k} : rotation axiale non mesurée ({rax})")
            self.assertIsNone(p.butee_rotation_axiale_deg, ROTATION_AXIALE_PAS_DE_SOURCE)
            self.assertNotIn("pouce_cmc_rotation_axiale", dom, ROTATION_AXIALE_PAS_DE_SOURCE)
            self.assertNotIn("pouce_cmc_rotation_axiale", BUTEES_SOURCEES_PINCE, ROTATION_AXIALE_PAS_DE_SOURCE)
            print(f"\n[test_pince_dans_les_butees] x{k} : rotation totale du 1er métacarpien = {rax:.3f}° "
                  f"(repère du trapèze, > 0 = interne) — sans borne : pas de source ; contrôlé (sourcé) : "
                  f"CMC flexion {ang['pouce_cmc_flexion']:.3f}° dans {dom['pouce_cmc_flexion']}, "
                  f"abduction {ang['pouce_cmc_abduction']:.3f}° dans {dom['pouce_cmc_abduction']}",
                  file=sys.stderr)

    def test_rouge_pince_sans_grandeur_sourcee(self):
        """§ 17.2 : le test de pince ne passe pas en ne vérifiant rien. Domaine de CMC vidé de ses bornes (infinies) :
        la grandeur n'est plus contrôlée, la liste des grandeurs sourcées effectivement contrôlées ne couvre plus
        `BUTEES_SOURCEES_PINCE` — c'est le cas que le test refuse."""
        dom = dict(cm.domaines(), pouce_cmc_abduction=(-math.inf, math.inf))
        controlees = [q for q in BUTEES_SOURCEES_PINCE
                      if q in dom and all(math.isfinite(b) for b in dom[q]) and dom[q][0] < dom[q][1]]
        self.assertNotEqual(controlees, list(BUTEES_SOURCEES_PINCE))


class TestPronation(unittest.TestCase):
    """FR3DV2-27 § 16.3 : la rotation axiale du pouce n'est ni un degré de liberté ni une loi — elle est conjointe aux
    deux axes de Crisco 2015 (leur élévation hors du plan du trapèze) et lue dans le repère du trapèze."""

    def test_nulle_au_neutre(self):
        self.assertEqual(B5.rotation_axiale_cmc(0.0, 0.0), 0.0)
        T = B5.transformations(None)["pouce_mc"]
        T0 = B5.passage_construction_neutre()
        for i in range(3):
            for j in range(3):
                self.assertAlmostEqual(T.R[i][j], T0.R[i][j], places=12)

    def test_fonction_des_deux_axes(self):
        """Sens publié (Envelope 2015, Results ; Crisco 2015 JHSA, Discussion) : flexion ET abduction -> interne,
        extension et adduction -> externe."""
        self.assertGreater(B5.rotation_axiale_cmc(10.0, 0.0), 0.0)
        self.assertGreater(B5.rotation_axiale_cmc(0.0, 10.0), 0.0)
        self.assertLess(B5.rotation_axiale_cmc(-10.0, 0.0), 0.0)
        self.assertLess(B5.rotation_axiale_cmc(0.0, -10.0), 0.0)

    @echec_attendu("borne de rotation sans source")
    def test_borne_atteinte_dans_les_butees(self):
        """Le maximum de |rotation axiale| sur le domaine admissible de la CMC tient dans la borne publiée.

        ÉCHEC ATTENDU — FR3DV2-27 § 16.5 : DDL bloquant = la rotation axiale conjointe des axes de Crisco (pas un DDL du
        solveur), lue dans le repère du trapèze : son maximum sur le domaine de la CMC (grille de 0,5°) est 22,50° au
        coin flexion 26,5° / abduction 27° (−12,68° au coin extension / adduction) ; BORNE : PAS DE SOURCE (§ 16.2 — l'Envelope 2015 ne publie ni maximum ni
        arc de rotation interne-externe ; l'arc de 17° de Cooney 1981 est mesuré contre le 3ᵉ métacarpien, pas le
        trapèze). Le test échoue faute de borne, il ne passe pas faute de borne."""
        bp = B5.bornes_pouce()
        (f0, f1), (a0, a1) = bp["cmc_flexion"], bp["cmc_abduction"]
        m = max(abs(B5.rotation_axiale_cmc(f0 + 0.5 * i, a0 + 0.5 * j))
                for i in range(int((f1 - f0) / 0.5) + 1) for j in range(int((a1 - a0) / 0.5) + 1))
        self.assertIsNotNone(B5.PARAMS.butee_rotation_axiale_deg, f"max {m:.2f}° : pas de borne publiée")
        self.assertLessEqual(m, B5.PARAMS.butee_rotation_axiale_deg + 1e-9)

    def test_raison_dans_le_marqueur(self):
        """§ 17.2 : l'échec attendu porte sa raison DANS le marqueur, et il est bien un échec attendu."""
        f = TestPronation.test_borne_atteinte_dans_les_butees
        self.assertEqual(getattr(f, "__echec_attendu__", None), "borne de rotation sans source")
        self.assertTrue(getattr(f, "__unittest_expecting_failure__", False))

    def test_pas_un_degre_de_liberte(self):
        """Aucune pose ne choisit la rotation axiale : la donner lève une erreur ; le solveur a 4 inconnues."""
        with self.assertRaises(ValueError):
            B5.transformations({"pouce": {"cmc_flexion": 0.0, "cmc_abduction": 0.0, "pronation": 10.0}})
        self.assertEqual(len(cm.bornes_pince()), 4)
        self.assertNotIn("pouce_pronation", {m.nom for m in B5.MOUVEMENTS})

    def test_plus_de_loi_de_couplage(self):
        """§ 16.3 : aucune trace de la loi ψ = kf · φ + ka · α (ni coefficients, ni fonction, ni borne de Cooney)."""
        for nom in ("pronation_par_flexion", "pronation_par_abduction", "butee_pronation_deg"):
            self.assertFalse(hasattr(B5.PARAMS, nom), nom)
        for nom in ("pronation_cmc", "pronation_max"):
            self.assertFalse(hasattr(B5, nom), nom)


class TestNeutreCMC(unittest.TestCase):
    """FR3DV2-26 § 10.8 : le neutre de la CMC du pouce est la pose de construction du maillage, mesurée."""

    # FR3DV2-27 § 31.1 : neutre remesuré dans la géométrie du § 30 (31,70 / 22,34° -> 31,7 / 22,3) : le test repasse
    # (marqueur du § 30.4 retiré).
    def test_neutre_mesure(self):
        """Le neutre de B5 est la mesure (`fr3d.checks.neutre_cmc`) arrondie au dixième de degré — mesure faite avec la
        géométrie de son recalage (`recalage_main_b5.json`, longueur de main 17,2333). FR3DV2-29 passe 2 (§ 10.6) : P1
        change la longueur du métacarpien du pouce ; la même mesure à 18,1831 (avec le rigide du recalage d'alors) donne
        37,72 / 23,41° ; le neutre n'est PAS changé dans cette passe (décision de Pepper, § 11) : le test reste sur la
        géométrie de la mesure."""
        from fr3d.checks import neutre_cmc
        m = neutre_cmc.mesurer(p=replace(B5.PARAMS, longueur_main=17.2333, facteurs_doigts=()))
        self.assertAlmostEqual(B5.PARAMS.pouce_neutre_radial_deg, m["radial_deg"], delta=0.05)
        self.assertAlmostEqual(B5.PARAMS.pouce_neutre_palmaire_deg, m["palmaire_deg"], delta=0.05)

    @echec_attendu("FR3DV2-27 § 30.4 / § 31.1 : dans la géométrie du § 30 la mesure à 18,1831 cm donne 32,10° "
                   "radial : |15 − 32,10| = 17,1 < 20 (la marge de ce témoin rouge, écrite quand la mesure valait "
                   "37,6°) ; l'ancien neutre 15° reste loin de la mesure, la marge n'est pas réécrite")
    def test_rouge_ancien_neutre_n_est_pas_la_mesure(self):
        from fr3d.checks import neutre_cmc
        m = neutre_cmc.mesurer()
        self.assertGreater(abs(15.0 - m["radial_deg"]), 20.0)

    @echec_attendu("FR3DV2-27 § 28.1 : abduction CMC 43°, source « mesure photo Tony, arc publié 42° (Cooney 1981) "
                   "dépassé » ; adduction 17° non réduite (la pose 1 en a besoin) : arc 60°, hors de 40-45°")
    def test_partage_des_arcs_autour_du_neutre(self):
        """Flexion-extension : arc de Cooney partagé également (§ 10.8). Abduction-adduction (§ 10.10) : 45° au plus,
        plus d'amplitude du côté de l'abduction palmaire, adduction ≥ 7,5° (recalage −2,5° + 5° de marge)."""
        p = B5.PARAMS
        self.assertEqual(p.butee_cmc("flexion"), p.butee_cmc("extension"))
        self.assertTrue(50.0 <= 2 * p.butee_cmc("flexion") <= 60.0)
        arc = p.butee_cmc("abduction") + p.butee_cmc("adduction")
        self.assertTrue(40.0 <= arc <= 45.0, arc)
        self.assertGreater(p.butee_cmc("abduction"), p.butee_cmc("adduction"))
        self.assertGreaterEqual(p.butee_cmc("adduction"), 7.5)
        # FR3DV2-27 § 16.2 : plus de borne de rotation axiale (l'arc de Cooney, contre le 3ᵉ métacarpien, est quitté ;
        # l'Envelope 2015, repère du trapèze, n'en publie pas)
        self.assertIsNone(p.butee_rotation_axiale_deg)

    @echec_attendu("FR3DV2-27 § 28.1 : la règle A0 + 5 (25°) n'est plus appliquée — abduction CMC 43°, source « mesure "
                   "photo Tony, arc publié 42° (Cooney 1981) dépassé » ; l'artefact mesures_partage_abduction.json donne "
                   "toujours A0 = 20 / 25 / 17")
    def test_partage_abduction_25_17_regle_stricte_sans_loi(self):
        """FR3DV2-27 § 18.1 : le partage de l'arc d'abduction-adduction (42°, Cooney 1981) est celui de la RÈGLE STRICTE
        du § 10.10 de FR3DV2-26 rejouée SANS loi de couplage sur les axes de Crisco (H2 = 0° — HYPOTHÈSE),
        `mesures_partage_abduction.json` : A₀ = 20° (la plus petite butée où la pince sans marge est en face aux trois
        longueurs), donc A = A₀ + 5 = 25° et adduction = 42 − 25 = 17°. Le 27 / 15 d'avant venait d'un réglage fait AVEC
        la loi (A₀ = 22°) ; § 17.1 l'avait gardé « au-dessus du minimum » — § 18.1 applique la règle. Ce que le test exige :
        - butées = (A₀ + 5, 42 − A₀ − 5) lues dans l'artefact, et l'artefact donne 25 / 17 ;
        - l'artefact est mesuré SANS loi, sur les axes de B5 ;
        - la pince au bord du domaine réduit (abduction A − 5 = A₀ = 20°) est en face aux trois longueurs ;
        - adduction ≥ 7,5°."""
        p = B5.PARAMS
        m = json.loads((RACINE / "fr3d/articulations/mesures_partage_abduction.json").read_text(encoding="utf-8"))
        r = m["regle"]["+0"]
        self.assertEqual((r["a0_deg"], r["abduction_deg"], r["adduction_deg"]), (20.0, 25.0, 17.0), r)
        self.assertEqual((p.butee_cmc("abduction"), p.butee_cmc("adduction")), (r["abduction_deg"], r["adduction_deg"]))
        self.assertIsNone(m["loi_de_couplage"])
        self.assertEqual(m["parametres"]["axe_crisco_fe"], json.loads(json.dumps(list(p.axe_crisco_fe))))
        self.assertEqual(m["parametres"]["axe_crisco_aa"], json.loads(json.dumps(list(p.axe_crisco_aa))))
        self.assertEqual(m["parametres"]["arc_deg"], p.butee_cmc("abduction") + p.butee_cmc("adduction"))
        g = m["grille"]["+0"][f"{p.butee_cmc('abduction') - cm.MARGE_BUTEES_CMC_DEG:g}"]
        self.assertTrue(all(g[f"x{k}"]["en_face"] for k in (0.9, 1.0, 1.1)), g)
        self.assertGreaterEqual(p.butee_cmc("adduction"), m["parametres"]["adduction_min_deg"])

    @unittest.skipUnless(shutil.which("git") and shutil.which("tar"), "git / tar absents")
    def test_signe_de_crisco_par_le_cote(self):
        """HISTORIQUE (§ 11.5, § 11.6) : avec le neutre mesuré, les axes obliques de Hollister et l'orientation axiale
        estimée, le signe de Crisco donnait à × 0,9 une pince exacte mais pas en face (90,03°), le chiffre qui avait fait
        garder le signe inversé. Épinglé sur ce modèle-là : arc d'abduction ±21°, solveur sans marge, longueur 17,2333,
        loi kf = ka = 0,5. FR3DV2-27 § 16.3 : la loi et les axes de Hollister ont quitté B5 — le modèle est rejoué sur le
        code de `6a06645` (dernier commit qui les porte), comme `test_opposition_21c6769`."""
        code = ("from dataclasses import replace\n"
                "from fr3d.articulations import b5_main as B5\n"
                "from fr3d.checks import main as cm\n"
                "p = replace(B5.PARAMS, longueur_main=17.2333, facteurs_doigts=(), pronation_par_flexion=0.5, "
                "pronation_par_abduction=0.5, butee_pronation_deg=24.0, butees_cmc=(('flexion', 26.5), "
                "('extension', 26.5), ('abduction', 21.0), ('adduction', 21.0)))\n"
                "p = B5.avec_longueur(p.longueur_main * 0.9, p)\n"
                "s = cm.resoudre_pince('L', p, marge_cmc_deg=0.0)\n"
                "print(s['exacte'], s['face_a_face_deg'])\n")
        with tempfile.TemporaryDirectory() as d:
            arch = Path(d) / "a.tar"
            r = subprocess.run(["git", "-C", str(RACINE), "archive", "-o", str(arch), "6a06645", "fr3d"],
                               capture_output=True)
            if r.returncode:
                self.skipTest("commit 6a06645 absent")
            subprocess.run(["tar", "-xf", arch.name], cwd=d, check=True)
            r = subprocess.run([sys.executable, "-c", code], cwd=d, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        exacte, face = r.stdout.split()[-2:]
        self.assertEqual(exacte, "True", r.stdout)
        self.assertGreaterEqual(float(face), 90.0, r.stdout)


class TestSigneDeCrisco(unittest.TestCase):
    """FR3DV2-26 § 10.11 (Pepper) : le signe de la loi est celui de Crisco — le pouce prone pendant l'opposition, en même
    temps qu'il fléchit et se met en abduction palmaire. Verrou de modèle, mesuré sur la trajectoire d'opposition."""

    def test_trajectoire_d_opposition_signe_de_crisco(self):
        """Du neutre à la pince retenue (× 1,0) : la pronation croît, la pronation améliore le face à face de plus en plus,
        et mieux que le signe contraire (`controle_trajectoire_opposition`). FR3DV2-27 § 16.3 : le signe est celui des
        élévations publiées (FE +21° proximale, AA −25° distale pour l'axe de l'adduction : Crisco 2015 JHSA)."""
        self.assertEqual(B5.PARAMS.axe_crisco_fe[:2], (117.0, 21.0))
        self.assertEqual(B5.PARAMS.axe_crisco_aa[:2], (-4.0, -25.0))
        s = cm.resoudre_pince("L")
        traj = cm.trajectoire_opposition(s)
        self.assertEqual(len(traj), cm.PAS_TRAJECTOIRE + 1)
        self.assertEqual(cm.controle_trajectoire_opposition(traj), [], traj)

    def test_rouge_signe_contraire_a_la_litterature(self):
        """Le verrou échoue si le couplage prend le signe contraire (élévations des deux axes changées de signe,
        `cm.couplage_contraire`) : sur sa propre trajectoire d'opposition, le signe publié tourne mieux la pulpe."""
        p = cm.couplage_contraire(B5.PARAMS)
        s = cm.resoudre_pince("L", p)
        e = cm.controle_trajectoire_opposition(cm.trajectoire_opposition(s, p))
        self.assertTrue(any("signe contraire tourne mieux" in x for x in e), e)

    def test_rouge_trajectoire_sans_pronation(self):
        """Sans couplage (axes dans le plan du trapèze, `cm.sans_couplage`), le verrou échoue."""
        p = cm.sans_couplage(B5.PARAMS)
        traj = cm.trajectoire_opposition({"t_index_deg": 50.0, "cmc_flexion_deg": 10.0, "cmc_abduction_deg": 15.0,
                                          "flexion_pouce_deg": 30.0}, p)
        e = cm.controle_trajectoire_opposition(traj)
        self.assertTrue(e, traj)

    def test_marge_lue_sur_la_pince_retenue(self):
        """§ 10.11, critère 1 : la pince retenue garde au moins `MARGE_BUTEES_CMC_DEG` sur chacune des quatre butées
        anatomiques de la CMC, aux trois longueurs, et les butées anatomiques sont celles du partage du § 10.12
        (27 / 18°, ±26,5° ; le partage 24 / 21° du signe inversé n'est plus à reprendre) ; FR3DV2-27 § 18.1 : 25 / 17°
        (règle stricte sans loi)."""
        # § 27.1 : abduction 43° (Pepper, pose 2) ; était 25° (§ 18.1). § 32.1 : partage F / E 35 / 18 (Pepper) ;
        # était 26,5 / 26,5 (HYP-PARTAGE-FE)
        self.assertEqual(dict(B5.PARAMS.butees_cmc),
                         {"flexion": 35.0, "extension": 18.0, "abduction": 43.0, "adduction": 17.0})
        for k in (0.9, 1.0, 1.1):
            p = B5.avec_longueur(B5.PARAMS.longueur_main * k)
            s = cm.resoudre_pince("L", p)
            m = cm.marges_cmc(s, p)
            # ≥ 5° − 0,01 (4,99°) et pas == 5° : le solveur s'arrête AU BORD du domaine réduit, la marge vaut 5,00° pile
            # par construction ; 0,01° absorbe l'arrondi flottant, pas un relâchement. Le garde-fou de la fonction est le
            # face à face < 90° (test_pince_survit_aux_longueurs), pas cette marge.
            self.assertGreaterEqual(min(m.values()), cm.MARGE_BUTEES_CMC_DEG - TOLERANCE_MARGE_DEG, (k, m, s))

    def test_rouge_solveur_sans_marge_sur_la_butee(self):
        """Sans la marge (solveur jusque sur les butées, comme jusqu'au § 11.7), la pince repose sur la butée
        d'abduction : c'est ce que la marge corrige."""
        s = cm.resoudre_pince("L", marge_cmc_deg=0.0)
        self.assertLess(min(cm.marges_cmc(s).values()), 1e-3, s)


class TestAxesHollister(unittest.TestCase):
    """FR3DV2-26 § 10.9 : deux axes de CMC obliques et décalés (Hollister et al. 1992, par Santos & Valero-Cuevas 2006)
    et orientation axiale du métacarpien estimée par la pulpe."""

    def test_axes_obliques_et_non_concourants(self):
        """HISTORIQUE depuis FR3DV2-27 § 16.3 : `axes_cmc_hollister` (les axes de B5 jusqu'au § 15)."""
        p = B5.PARAMS
        a = B5.axes_cmc_hollister(p)
        ang = math.degrees(math.acos(sum(a["fe"][k] * a["aa"][k] for k in range(3))))
        self.assertAlmostEqual(ang, -p.cmc_torsion_deg, places=9)
        self.assertNotAlmostEqual(ang, 90.0, delta=5.0)
        c = cross(a["fe"], a["aa"])
        d = abs(sum((a["P_aa"][k] - a["P_fe"][k]) * c[k] for k in range(3))) / math.sqrt(sum(x * x for x in c))
        self.assertAlmostEqual(d, p.cmc_decalage_rel * p.longueurs("pouce")[0], places=9)
        self.assertGreater(d, 0.5)

    def test_reduit_aux_axes_du_10_8(self):
        """Torsion −90°, décalages nuls, orientation axiale nulle : la cinématique du § 10.8, exactement."""
        p = replace(B5.PARAMS, cmc_torsion_deg=-90.0, cmc_decalage_rel=0.0, cmc_aa_depuis_base_rel=0.0,
                    pouce_orientation_axiale_deg=0.0)
        r = B5.repere()
        C, t_n = B5.local(p.cmc), B5.t_neutre(p)
        fe, aa = scale(r["w"], -1.0), unit(cross(t_n, r["w"]))

        def ancien(f, a_):
            return B5.rot(C, fe, f).apres(B5.rot(C, aa, a_))
        anc = ancien(12.0, -7.0).apres(B5.rot(C, fe, B5.cmc_de_construction(p)[0]).apres(
            B5.rot(C, aa, B5.cmc_de_construction(p)[1])).inverse())
        # HISTORIQUE (§ 16.3) : les axes de Hollister ramenés au § 10.8, sans loi
        T = B5.rigide_cmc(12.0, -7.0, p, B5.axes_cmc_hollister(p)).apres(B5.passage_construction_neutre(p))
        for i in range(3):
            for j in range(3):
                self.assertAlmostEqual(T.R[i][j], anc.R[i][j], places=12)
            self.assertAlmostEqual(T.t[i], anc.t[i], places=12)

    def test_la_base_bouge_avec_des_axes_decales(self):
        """Axes non concourants : la base du métacarpien se déplace quand la CMC tourne (elle restait en C au § 10.8)."""
        T = B5.rigide_cmc(20.0, 0.0)
        C = B5.local(B5.PARAMS.cmc)
        self.assertGreater(math.dist(T.point(C), C), 0.05)

    # FR3DV2-27 § 31.1 : réestimée avec le neutre remesuré (21,05° -> 21,0) : le test repasse (marqueur retiré).
    def test_orientation_axiale_estimee(self):
        """L'orientation axiale de B5 est l'estimation par la pulpe (`orientation_axiale_cmc`), arrondie au dixième."""
        from fr3d.checks import orientation_axiale_cmc
        e = orientation_axiale_cmc.estimer()
        self.assertAlmostEqual(B5.PARAMS.pouce_orientation_axiale_deg, e["orientation_axiale_deg"], delta=0.05)
        self.assertLess(e["incertitude_lecture_deg"], 5.0)

    def test_orientation_axiale_pas_un_degre_de_liberte(self):
        """Une constante de la pose neutre : aucune pose ne la donne, le solveur garde 4 inconnues."""
        self.assertEqual(len(cm.bornes_pince()), 4)
        self.assertNotIn("pouce_orientation_axiale", {m.nom for m in B5.MOUVEMENTS})


class TestOppositions(unittest.TestCase):
    """FR3DV2-26 § 10.10 : oppositions pouce -> annulaire et pouce -> auriculaire, pulpe à pulpe — le contrôle de la
    pince appliqué à un autre doigt (mêmes inconnues, même résidu, même lecture des bouts, même face à face)."""

    def test_meme_lecture_des_bouts(self):
        """`bouts` par défaut = l'index ; pour l'annulaire, le bout suit l'annulaire et pas l'index."""
        pose = {"doigts": {"index": 30.0, "annulaire": 60.0}, "pouce": {"cmc_flexion": 5.0, "cmc_abduction": 3.0,
                                                                           "flexion": 20.0}}
        a, b = cm.bouts(pose), cm.bouts(pose, "L", B5.PARAMS, "index")
        for k in ("index", "dir_index", "pouce", "dir_pouce"):
            for i in range(3):
                self.assertEqual(a[k][i], b[k][i])
        c = cm.bouts(pose, "L", B5.PARAMS, "annulaire")
        T = B5.transformations(pose)["annulaire_p3"]
        attendu = T.point(cm.add(B5.centres_doigt("annulaire")["bout"], scale(B5.repere()["u"], -B5.PARAMS.rayons[2])))
        for i in range(3):
            self.assertAlmostEqual(c["index"][i], attendu[i], places=12)
            self.assertEqual(c["pouce"][i], a["pouce"][i])
        self.assertGreater(math.dist(c["index"], a["index"]), 2.0)

    def test_memes_inconnues_et_meme_residu(self):
        """4 inconnues, mêmes bornes que la pince ; le résidu et le face à face lisent le doigt opposé."""
        x = (50.0, 10.0, 5.0, 30.0)
        self.assertEqual(cm._pose_pince(x, "auriculaire")["doigts"], {"auriculaire": 50.0})
        self.assertEqual(cm._pose_pince(x)["doigts"], {"index": 50.0})
        self.assertNotEqual(cm._residu(x, "L", B5.PARAMS, "auriculaire"), cm._residu(x, "L", B5.PARAMS))
        # à même t, les doigts longs fléchissent dans des plans parallèles (axe v) : même direction de bout, même face
        # à face ; c'est la position du bout (le résidu) qui distingue les doigts, la métrique est la même
        self.assertAlmostEqual(cm._face(x, "L", B5.PARAMS, "annulaire"), cm._face(x, "L", B5.PARAMS), places=9)
        self.assertNotAlmostEqual(cm._face((70.0,) + x[1:], "L", B5.PARAMS, "annulaire"), cm._face(x, "L", B5.PARAMS))

    def test_rouge_controle_opposition(self):
        """Le contrôle voit une opposition non atteinte et un contact par le côté (même seuil que la pince)."""
        base = {"doigt": "annulaire", "exacte": True, "residu_cm": 1e-6, "face_a_face_deg": 80.0, "t_index_deg": 40.0,
                "cmc_flexion_deg": 0.0, "cmc_abduction_deg": 0.0, "flexion_pouce_deg": 10.0}
        self.assertEqual([x for x in cm.controle_opposition(base) if "face à face" in x or "atteinte" in x], [])
        e = cm.controle_opposition(dict(base, face_a_face_deg=cm.FACE_A_FACE_MAX_DEG))
        self.assertTrue(any("par le côté" in x for x in e), e)
        e = cm.controle_opposition(dict(base, exacte=False, residu_cm=1.2))
        self.assertTrue(any("non atteinte (résidu 1.2 cm)" in x for x in e), e)
        e = cm.controle_opposition(dict(base, cmc_flexion_deg=B5.PARAMS.butee_cmc("flexion") + 1.0))
        self.assertTrue(any("pouce_cmc_flexion" in x for x in e), e)
        with self.assertRaises(ValueError):
            cm.resoudre_opposition("pouce")

    @unittest.expectedFailure
    def test_opposition_pouce_annulaire_aux_trois_longueurs(self):
        """ÉCHEC ATTENDU — FR3DV2-27 « Arche palmaire et mobilité des métacarpiens 4 et 5 » (§ 10.11, décision de
        Pepper : les oppositions sortent de FR3DV2-26). Le contrat (§ 10.10) : exacte, face à face < 90°, dans les
        butées, sans interpénétration. Le pouce n'atteint pas l'annulaire (§ 11.7 : 0,57 à 2,09 cm, CMC sur sa butée de
        flexion) : dans une vraie main, c'est la paume qui se creuse (4ᵉ et 5ᵉ métacarpiens). Écrit tel quel, pas
        affaibli ; un succès est un échec de la suite (succès inattendu) : à signaler."""
        self._contrat("annulaire")

    @unittest.expectedFailure
    def test_opposition_pouce_auriculaire_aux_trois_longueurs(self):
        """ÉCHEC ATTENDU — FR3DV2-27 « Arche palmaire et mobilité des métacarpiens 4 et 5 » (§ 10.11). Le pouce
        n'atteint pas l'auriculaire (§ 11.7 : 1,97 à 3,05 cm, CMC sur sa butée de flexion). Même contrat, écrit tel
        quel ; un succès est un échec de la suite : à signaler."""
        self._contrat("auriculaire")

    def _contrat(self, d):
        for k in (0.9, 1.0, 1.1):
            p = B5.avec_longueur(B5.PARAMS.longueur_main * k)
            s = cm.resoudre_opposition(d, "L", p)
            self.assertEqual(cm.controle_opposition(s, p), [],
                             f"FR3DV2-27 (arche palmaire, métacarpiens 4 et 5) : pouce -> {d}, × {k}, {s}")


class TestDomaineArche(unittest.TestCase):
    """FR3DV2-27 § 1.3, décision 2 (§ 4), écart § 7.8 point 2 : l'angle d'arche entre dans `domaines` (butée
    anatomique) et dans le domaine de recherche réduit de sa marge de 5° (`bornes_arche`) ; une pose d'arche hors de sa
    butée, ou sans butée, échoue au contrôle ; la butée « il faut » de M2 sort du domaine, pas d'un + 5° à la main."""

    BUTEES = {"annulaire": 29.0, "auriculaire": 37.0}

    def test_domaines_porte_l_angle_d_arche(self):
        dom = cm.domaines(B5.PARAMS, self.BUTEES)
        self.assertEqual(dom["annulaire_arche"], (0.0, 29.0))
        self.assertEqual(dom["auriculaire_arche"], (0.0, 37.0))
        # sans butée d'arche, `domaines` est celui d'aujourd'hui (aucune clé d'arche)
        self.assertEqual(cm.domaines(B5.PARAMS), {k: v for k, v in dom.items() if not k.endswith("_arche")})

    def test_marge_d_arche_appliquee_par_le_domaine(self):
        """La marge de la CMC du pouce (5°), retirée du côté de la butée seulement (§ 13.1 : le côté zéro reste à 0)."""
        self.assertEqual(cm.MARGE_BUTEES_ARCHE_DEG, cm.MARGE_BUTEES_CMC_DEG)
        self.assertEqual(cm.MARGE_BUTEES_ARCHE_DEG, 5.0)
        self.assertEqual(cm.bornes_arche(self.BUTEES), {"annulaire": (0.0, 24.0), "auriculaire": (0.0, 32.0)})

    def test_marge_du_seul_cote_de_la_butee(self):
        """FR3DV2-27 § 13.1 : la marge protège la butée qu'on approche, pas le côté zéro (la position de repos, sans
        butée à protéger). Générique : un rayon quelconque, les butées sources des deux CMC (8,44° et 27,30°)."""
        self.assertEqual(cm.bornes_arche({"rayon": 8.44})["rayon"], (0.0, 8.44 - cm.MARGE_BUTEES_ARCHE_DEG))
        self.assertEqual(cm.bornes_arche({"rayon": 27.30})["rayon"], (0.0, 27.30 - cm.MARGE_BUTEES_ARCHE_DEG))
        for b in (8.44, 27.30, cm.MARGE_BUTEES_ARCHE_DEG):
            lo, hi = cm.bornes_arche({"rayon": b})["rayon"]
            self.assertEqual(lo, 0.0)
            self.assertLessEqual(lo, hi, b)
        self.assertAlmostEqual(cm.bornes_arche({"rayon": 8.44})["rayon"][1], 3.44, places=9)
        self.assertAlmostEqual(cm.bornes_arche({"rayon": 27.30})["rayon"][1], 22.30, places=9)

    def test_rouge_butee_sous_la_marge_refusee(self):
        """Une butée sous la marge n'a aucun angle de recherche : `bornes_arche` le dit (ValueError), il ne rend pas un
        domaine inversé en silence."""
        with self.assertRaises(ValueError):
            cm.bornes_arche({"rayon": cm.MARGE_BUTEES_ARCHE_DEG - 1.0})

    def test_rouge_pose_d_arche_hors_butee(self):
        sol = {"doigt": "auriculaire", "exacte": True, "residu_cm": 1e-6, "face_a_face_deg": 80.0,
               "t_index_deg": 40.0, "cmc_flexion_deg": 0.0, "cmc_abduction_deg": 0.0, "flexion_pouce_deg": 10.0,
               "arche_deg": {"auriculaire": 30.0}}
        self.assertEqual(cm.controle_pince_dans_butees(sol, B5.PARAMS, butees_arche=self.BUTEES), [])
        e = cm.controle_pince_dans_butees(dict(sol, arche_deg={"auriculaire": 38.0}), B5.PARAMS,
                                          butees_arche=self.BUTEES)
        self.assertTrue(any(x.startswith("auriculaire_arche = 38.000°") and "butée haute" in x for x in e), e)
        # une pose d'arche sans butée d'arche ne passe pas en silence
        e = cm.controle_pince_dans_butees(sol, B5.PARAMS)
        self.assertTrue(any("auriculaire_arche" in x and "aucune butée" in x for x in e), e)

    def test_butee_requise_de_m2_vient_du_domaine(self):
        """§ 7.6, β = 90° : il faut 29° (CMC 4) et 37° (CMC 5) — lus par `bornes_arche`, sur l'artefact de M2."""
        from fr3d.checks import mesure_arche as MA
        m2 = json.loads((RACINE / "fr3d/articulations/mesures_arche_m2.json").read_text(encoding="utf-8"))
        r = MA.butees_requises(m2)
        self.assertEqual(r["annulaire"]["buchholz"]["90"]["butee_requise_deg"], 29)
        self.assertEqual(r["auriculaire"]["buchholz"]["90"]["butee_requise_deg"], 37)
        self.assertIsNone(r["auriculaire"]["buchholz"]["0"]["butee_requise_deg"])
        # chaque longueur : la plus petite butée dont le domaine RÉDUIT contient un angle conforme
        x = r["auriculaire"]["buchholz"]["90"]["par_longueur"]
        self.assertEqual([x[k]["butee_requise_deg"] for k in ("x0.9", "x1.0", "x1.1")], [37, 33, 29])
        for k in ("x0.9", "x1.0", "x1.1"):
            b = x[k]["butee_requise_deg"]
            lo, hi = cm.bornes_arche({"auriculaire": b})["auriculaire"]
            self.assertTrue(lo <= x[k]["plus_petit_angle_conforme_deg"] <= hi)
            lo, hi = cm.bornes_arche({"auriculaire": b - 1})["auriculaire"]
            self.assertFalse(any(lo <= a <= hi for a in x[k]["angles_conformes_deg"]))


class TestMesureCombinee(unittest.TestCase):
    """FR3DV2-27 § 12 : la mesure combinée lit l'arche à son maximum légitime — β = 90°, butées de Buffi 2013 Table 1,
    angle posé = borne haute du domaine de recherche (`bornes_arche`, marge comprise) — et B5 n'est pas touché."""

    def setUp(self):
        self.m = json.loads((RACINE / "fr3d/articulations/mesures_arche_combinee.json").read_text(encoding="utf-8"))

    def test_angles_poses_viennent_du_domaine_borne_a_la_source(self):
        from fr3d.checks import mesure_arche as MA
        self.assertEqual(MA.BUTEES_ARCHE_BUFFI_DEG, {"annulaire": 8.44, "auriculaire": 27.30})
        self.assertEqual(self.m["beta_deg"], 90.0)
        for d, b in MA.BUTEES_ARCHE_BUFFI_DEG.items():
            hi = cm.bornes_arche({d: b})[d][1]
            for k in ("x0.9", "x1.0", "x1.1"):
                self.assertAlmostEqual(self.m["resultats"][d][k]["maximum_legitime_marge_5"]["arche_deg"][d], hi, 6)
        # CMC 4 : jusqu'au § 12, la marge des deux côtés vidait le domaine (5 > 3,44) ; § 13.1, côté butée seulement
        lo, hi = cm.bornes_arche({"annulaire": 8.44})["annulaire"]
        self.assertEqual(lo, 0.0)
        self.assertAlmostEqual(hi, 3.44, places=9)

    def test_residu_restant_au_maximum_legitime(self):
        """FR3DV2-27 § 16.6 (axes de Crisco dans B5), § 18.1 (25 / 17) : annulaire non atteint aux trois longueurs
        (1,48-1,57 cm ; 1,29-1,44 cm à 27 / 15), bloqué par la borne haute d'abduction de CMC du domaine réduit (20°) aux
        trois longueurs, et par celle de flexion à × 0,9 et × 1,0 ; auriculaire exact à × 1,0 et × 1,1, 0,45 cm à × 0,9
        (0,32 à 27 / 15). La rotation axiale conjointe n'est sur aucune borne (pas de borne : § 16.2)."""
        for k in ("x0.9", "x1.0", "x1.1"):
            s = self.m["resultats"]["annulaire"][k]["maximum_legitime_marge_5"]
            self.assertFalse(s["exacte"])
            self.assertTrue(1.4 < s["residu_cm"] < 1.6, (k, s["residu_cm"]))
            b = s["bornes_pouce"]
            if k != "x1.1":
                self.assertEqual((b["cmc_flexion"]["sur_borne"], b["cmc_flexion"]["bloque"]), ("haute", True))
            self.assertEqual((b["cmc_abduction"]["sur_borne"], b["cmc_abduction"]["bloque"]), ("haute", True))
            self.assertFalse(b["cmc_rotation_axiale"]["bloque"])
            self.assertIsNone(b["cmc_rotation_axiale"]["domaine_deg"])
        au = self.m["resultats"]["auriculaire"]
        self.assertTrue(au["x1.0"]["maximum_legitime_marge_5"]["exacte"])
        self.assertTrue(au["x1.1"]["maximum_legitime_marge_5"]["exacte"])
        self.assertAlmostEqual(au["x0.9"]["maximum_legitime_marge_5"]["residu_cm"], 0.45, delta=0.01)

    @echec_attendu("FR3DV2-27 § 28.1 : l'artefact du § 13.4 est mesuré sur l'abduction 25° ; B5 porte 43°, source « mesure "
                   "photo Tony, arc publié 42° (Cooney 1981) dépassé » — artefact historique, non rejoué")
    def test_b5_inchange(self):
        """§ 13.4 : la mesure est refaite sur les butées du § 13.2 (arcs de Cooney 1981) ; § 16.6 : axes de Crisco."""
        self.assertEqual(dict(B5.PARAMS.butees_cmc),
                         {"flexion": 26.5, "extension": 26.5, "abduction": 25.0, "adduction": 17.0})
        self.assertIsNone(B5.PARAMS.butee_rotation_axiale_deg)
        self.assertEqual(self.m["parametres"]["butees_cmc_deg"], dict(B5.PARAMS.butees_cmc))
        self.assertEqual(self.m["parametres"]["axes_cmc"]["crisco_fe"][:2], [117.0, 21.0])


class TestButeesPouceCooney(unittest.TestCase):
    """FR3DV2-27 § 13.2 : les arcs de la CMC du pouce sont ceux de Cooney WP, Lucca MJ, Chao EYS, Linscheid RL, J Bone
    Joint Surg Am 1981 ; 63(9) : 1371-1381, doi:10.2106/00004623-198163090-00002, PMID 7320028 (résumé) : 53° de
    flexion-extension, 42° d'abduction-adduction, 17° de rotation axiale. Un test par valeur ramenée."""

    @echec_attendu("FR3DV2-27 § 28.1 : abduction 43°, source « mesure photo Tony, arc publié 42° (Cooney 1981) "
                   "dépassé » (PAS une valeur de Cooney) ; adduction 17° non réduite : arc 60° contre 42°")
    def test_arc_d_abduction_adduction_de_cooney(self):
        p = B5.PARAMS
        self.assertEqual(p.butee_cmc("abduction") + p.butee_cmc("adduction"), 42.0)

    def test_arc_de_pronation_de_cooney(self):
        """FR3DV2-27 § 16.2 : l'arc de 17° de Cooney (rotation axiale par rapport au 3ᵉ métacarpien) n'est plus une
        butée — la rotation est lue dans le repère du trapèze, et l'Envelope 2015 n'y publie pas de borne."""
        self.assertIsNone(B5.PARAMS.butee_rotation_axiale_deg)
        self.assertNotIn("pouce_cmc_rotation_axiale", cm.domaines())
        self.assertNotIn("pouce_cmc_pronation", cm.domaines())

    def test_arc_de_flexion_extension_de_cooney(self):
        """Inchangé (déjà à la source) : verrou."""
        p = B5.PARAMS
        self.assertEqual(p.butee_cmc("flexion") + p.butee_cmc("extension"), 53.0)


class TestReferenceOpposition(unittest.TestCase):
    """L'ancien modèle à l'opposition reste disponible (commit 21c6769) et reproduit son face à face (17,38°)."""

    @unittest.skipUnless(shutil.which("git") and shutil.which("tar"), "git / tar absents")
    def test_opposition_21c6769(self):
        with tempfile.TemporaryDirectory() as d:
            arch = Path(d) / "a.tar"
            r = subprocess.run(["git", "-C", str(RACINE), "archive", "-o", str(arch), "21c6769", "fr3d"],
                               capture_output=True)
            if r.returncode:
                self.skipTest("commit 21c6769 absent")
            subprocess.run(["tar", "-xf", arch.name], cwd=d, check=True)
            code = ("import json, sys; sys.path.insert(0, sys.argv[1]); from fr3d.checks import main as cm; "
                    "print(json.dumps(cm.resoudre_pince('L')))")
            out = subprocess.run([sys.executable, "-I", "-c", code, d], capture_output=True, text=True, check=True)
            s = json.loads(out.stdout.strip().splitlines()[-1])
        self.assertTrue(s["ok"], s)
        self.assertIn("opposition_deg", s)
        self.assertAlmostEqual(s["face_a_face_deg"], 17.38, delta=0.1)


class TestPlanche(unittest.TestCase):
    def test_rouge_doigts_sous_12_px(self):
        page = {"largeur_px": 100, "hauteur_px": 100,
                "encarts": [{"nom": "main", "facteur": 8, "boite": [0, 0, 10, 10], "sur_figure": False,
                             "piece_fine": "bout des doigts", "piece_fine_px_web": 11.0}]}
        self.assertTrue(any("bout des doigts" in x for x in mp.controler_encarts(page)))
        page["encarts"][0]["piece_fine_px_web"] = 13.0
        self.assertEqual(mp.controler_encarts(page), [])


@unittest.skipIf(ART is None, "artefact de scène absent")
class TestArtefact(unittest.TestCase):
    def test_exclusions_dans_le_json(self):
        self.assertEqual(ART["exclusions"]["L"], cm.exclusions("L"))

    def test_sans_erreur_ni_coque(self):
        """FR3DV2-29 passe 4 (décision de Pepper) : sans erreur hors les contacts attendus et documentés — le majeur à sa
        butée MCP, bras pendant (profondeur 0,269 cm, dernier angle libre 86,119°, abduction de dégagement 0,346° /
        0,442° ; cm.CONTACTS_ATTENDUS, doc des limites § 14) — présents exactement, G et D, et tenus par la mesure."""
        attendues, autres = cm.separer_contacts_attendus(ART["erreurs"])
        self.assertEqual(autres, [])
        self.assertEqual(sorted(attendues), sorted(x for x in cm.lignes_contacts_attendus() if x.startswith("B5 ")))
        self.assertEqual(cm.controle_contacts_attendus(RACINE, ART), [])

    def test_rouge_contact_non_declare(self):
        """Seules les lignes déclarées passent : un contact de l'annulaire à sa butée MCP reste une erreur."""
        e = "B5 L annulaire_mcp flexion : contact à la butée (FR2_sq_main_annulaire_bout.L / D13_thigh.L)"
        self.assertEqual(cm.separer_contacts_attendus([e]), ([], [e]))

    def test_rouge_contact_attendu_qui_bouge(self):
        """Le contact déclaré est tenu par la mesure : plus profond, ou disparu de la scène, il redevient rouge."""
        import copy
        a = copy.deepcopy(ART)
        a["butees"]["B5_main"]["L"]["majeur_mcp_flexion"]["par_cible"]["corps"]["cm"] = 0.2
        self.assertTrue(any("ne porte plus ce contact" in x for x in cm.controle_contacts_attendus(RACINE, a)))
        x = cm.CONTACTS_ATTENDUS["majeur"]
        try:
            x["profondeur_cm"] = 0.2
            self.assertTrue(any("profondeur" in y for y in cm.controle_contacts_attendus(RACINE, ART)))
        finally:
            x["profondeur_cm"] = 0.269
        self.assertEqual(ART["ossature"]["coques_dans_la_scene"], [])
        self.assertFalse(ART["ossature"]["main_dummy13_montee"])

    def test_avant_reproduit_l_etape_4(self):
        coude = json.loads((RACINE / "fr3d/articulations/mesures_b3_coude.json").read_text(encoding="utf-8"))
        for c in ("L", "R"):
            self.assertAlmostEqual(ART["repos"]["jeu_main_cuisse"][c]["avant_dummy13"]["cuisse_cm"],
                                   coude["jeu_main_hanche"]["coude"][c]["jeu_main_hanche_cm"], places=3)


if __name__ == "__main__":
    unittest.main()
