"""FR3DV2-4, étape 3 — épaule B2 et poignet B4 : un test par exigence, et chacun échoue sans le correctif."""
import json
import types
import unittest
from pathlib import Path

from fr3d import squelette
from fr3d.articulations import b2_epaule as B2
from fr3d.articulations import b3_coude as B3
from fr3d.articulations import b4_poignet as B4
from fr3d.articulations import c1_hanche, registre
from fr3d.checks import amplitudes as am
from fr3d.checks import coude as cc
from fr3d.checks import epaule as ce
from fr3d.checks import poignet as cp
from fr3d.checks.coude import degres_de_liberte
from fr3d.checks.maillage import controler as controler_maillage
from fr3d.conventions import COTES
from fr3d.mesh.primitives import secteur_anneau, secteur_coque
from tests.outils import melange

RACINE = Path(__file__).resolve().parents[1]
ARTEFACT = json.loads((RACINE / ce.ARTEFACT).read_text(encoding="utf-8"))
BUTEES_B2 = ARTEFACT["butees_modules_deg"]["B2"]
BUTEES_B4 = ARTEFACT["butees_modules_deg"]["B4"]


def une(module, nom, cote="L"):
    return am.mesurer(module, cote, precision_deg=0.5, seulement=(nom,))[0]


class TestPrimitives(unittest.TestCase):
    def test_secteurs_fermes_orientes_exacts(self):
        for m in (secteur_coque(2.0, 2.6, 40.0, 75.0, 10.0, 170.0, 3.0), secteur_coque(2.0, 2.6, 80.0, 100.0, 0.0, 360.0),
                  secteur_anneau(1.1, 1.8, 0.0, 1.0, 97.0, 263.0)):
            self.assertEqual(controler_maillage(m), [])
            self.assertGreater(m.volume(), 0.0)
            self.assertEqual(controler_maillage(melange(m, 5)), [])

    def test_secteur_refuse_le_pole(self):
        with self.assertRaises(ValueError):
            secteur_coque(2.0, 2.6, 0.0, 30.0, 0.0, 90.0)


class TestModules(unittest.TestCase):
    def test_enregistres_os_declares(self):
        self.assertIn(B2, registre.implementes())
        self.assertIn(B4, registre.implementes())
        noms = {o.nom for o in squelette.os_du_squelette()}
        for mod in (B2, B4):
            for c in COTES:
                for p in mod.pieces(c):
                    self.assertIn(p.os, noms)
        self.assertEqual(squelette.controler(), [])
        par = {o.nom: o.parent for o in squelette.os_du_squelette()}
        self.assertEqual(par["FR2_os_humerus.L"], "FR2_os_clavicule.L")
        self.assertEqual(par["FR2_os_radius.L"], "FR2_os_avant_bras.L")
        self.assertEqual(par["FR2_os_main.L"], "FR2_os_carpe.L")

    def test_maillages_controles_propres_miroir(self):
        for mod in (B2, B4):
            for c in COTES:
                self.assertEqual(mod.controles_propres(c), [])
            g = {p.nom[:-2]: p.maillage for p in mod.pieces("L")}
            for p in mod.pieces("R"):
                with self.subTest(p.nom):
                    self.assertEqual(controler_maillage(p.maillage), [])
                    self.assertEqual(p.maillage.empreinte(), g[p.nom[:-2]].miroir_x().empreinte())

    def test_aucune_collision_au_repos(self):
        for mod in (B2, B4):
            self.assertEqual(am.collisions_repos(mod, "L"), [])

    def test_parametres_nommes(self):
        self.assertEqual(B2.CIBLES, {"flexion": 180.0, "extension": 50.0, "abduction": 180.0,
                                     "rotation_interne": 70.0, "rotation_externe": 90.0})
        self.assertEqual(B4.CIBLES, {"flexion": 80.0, "extension": 70.0, "inclinaison_radiale": 20.0,
                                     "inclinaison_cubitale": 30.0, "pronation": 80.0, "supination": 80.0})
        self.assertLess(2 * B2.PARAMS.r_ext, 7.15)          # rotule au diamètre du bras de la silhouette
        self.assertLess(2 * B4.PARAMS.j1_v, 5.44)           # chape au diamètre du poignet
        self.assertGreater(B2.PARAMS.jeu_radial, 0.0)
        self.assertGreater(B4.PARAMS.jeu_radial, 0.0)


# ============================================================================== ÉPAULE
class TestE1Rotule(unittest.TestCase):
    def test_translations_bloquees_trois_rotations(self):
        tr = ce.translations_libres(B2, "L")
        self.assertEqual(ce.controle_rotule(tr, BUTEES_B2["L"]), [])
        self.assertTrue(all(v is not None and v < 0.05 for v in tr.values()), tr)

    def test_echoue_si_la_cuvette_ne_tient_pas_la_bille(self):
        # cuvette réduite à ses pièces hautes (sans calotte, sans bandes, sans fût) : elle ne retient plus la bille
        ouverte = ce.variante(B2, retirer=("cuvette_calotte", "cuvette_bande_avant", "cuvette_bande_arriere", "fut_humerus"))
        tr = ce.translations_libres(ouverte, "L")
        self.assertIsNone(tr["+Z"])      # la coque mobile monte : rien ne retient plus la bille par le bas
        self.assertTrue(any("n'est pas retenue" in e for e in ce.controle_rotule(tr, BUTEES_B2["L"])))

    def test_echoue_sur_une_charniere(self):
        self.assertTrue(any("bloquée" in e for e in ce.controle_rotule({}, {"flexion": 145.0, "abduction": 0.0})))


class TestE2Butees(unittest.TestCase):
    LIMITES = {mv: r["premiere_collision_corps_deg"] for mv, r in ARTEFACT["epaule"]["L"].items()}

    def test_butees_mesurees(self):
        ms = [am.Mesure(m.nom, m.cible_deg, BUTEES_B2["L"][m.nom], B2.ANGLE_MAX_DEG) for m in B2.MOUVEMENTS]
        self.assertEqual(ce.controle_butees(ms, self.LIMITES), [])

    def test_rotation_interne_ecart_justifie_par_le_corps(self):
        m = am.Mesure("rotation_interne", 70.0, BUTEES_B2["L"]["rotation_interne"])
        self.assertLess(m.butee_deg, 70.0)
        self.assertTrue(ce.ecart_justifie(m, self.LIMITES))
        # sans la mesure du corps, l'écart n'est pas justifié : le contrôle échoue
        self.assertTrue(any("< amplitude visée" in e for e in ce.controle_butees([m])))
        # une butée posée trop tôt (bride pour rien) n'est pas justifiée non plus
        tot = am.Mesure("rotation_interne", 70.0, self.LIMITES["rotation_interne"] - 10.0)
        self.assertTrue(ce.controle_butees([tot], self.LIMITES))

    def test_mesure_rotation_interne(self):
        m = une(B2, "rotation_interne")
        self.assertAlmostEqual(m.butee_deg, BUTEES_B2["L"]["rotation_interne"], delta=0.5)

    def test_echoue_sans_butee_de_flexion(self):
        sans = ce.variante(B2, retirer=("butee_flexion", "bras_butee_flexion"))
        m = une(sans, "flexion")
        self.assertIsNone(m.butee_deg)  # libre jusqu'à 200° : pas de butée propre
        self.assertTrue(any("aucune butée" in e for e in ce.controle_butees([m])))

    def test_echoue_avec_une_cuvette_sans_lumiere_d_abduction(self):
        p = B2.PARAMS
        bouchon = secteur_coque(p.r_int, p.r_ext, p.colatitude_disque_deg, p.theta_bande_bas, -31.0, 31.0)
        pleine = ce.variante(B2, ajouter=[("cuvette_bouchon", "humerus", bouchon.translate(B2.centre("L")))])
        m = une(pleine, "abduction")
        self.assertLess(m.butee_deg, 150.0)
        self.assertTrue(any("< amplitude visée" in e for e in ce.controle_butees([m])))


class TestE3E4Jeux(unittest.TestCase):
    def test_jeux_non_nuls_constants(self):
        j = ce.jeux(B2, "L", BUTEES_B2["L"], mouvements=("rotation_externe",))
        self.assertEqual(ce.controle_jeux(j, ce.tolerance_constance(B2), ce.seuil_lumiere(B2)), [])
        self.assertGreater(j["radial"]["min_cm"], 0.02)

    def test_echoue_sans_jeu_radial(self):
        serre = ce.variante(B2, jeu_radial=0.0)
        j = ce.jeux(serre, "L", {"rotation_externe": 10.0}, mouvements=("rotation_externe",))
        self.assertTrue(any("bille / coque nul" in e for e in ce.controle_jeux(j, ce.tolerance_constance(B2), ce.seuil_lumiere(B2))))

    def test_echoue_sans_jeu_de_lumiere(self):
        serre = ce.variante(B2, jeu_lumiere=0.0)
        j = ce.jeux(serre, "L", {"rotation_externe": 30.0}, mouvements=("rotation_externe",))
        self.assertTrue(any("tige / lumière nul" in e for e in ce.controle_jeux(j, ce.tolerance_constance(B2), ce.seuil_lumiere(B2))))


class TestE5Scene(unittest.TestCase):
    def test_distances_positives_a_chaque_butee(self):
        self.assertEqual(ce.controle_scene(ARTEFACT["epaule"], BUTEES_B2), [])
        for c in COTES:
            for mv, r in ARTEFACT["epaule"][c].items():
                self.assertGreater(r["distances_cm"]["torse"], 0.0)
                self.assertGreater(r["distances_cm"]["tete"], 0.0)

    def test_echoue_sur_un_contact(self):
        casse = json.loads(json.dumps(ARTEFACT["epaule"]))
        casse["L"]["rotation_interne"]["distances_cm"]["torse"] = ce.CONTACT
        self.assertTrue(any("contact membre / torse" in e for e in ce.controle_scene(casse, BUTEES_B2)))

    def test_echoue_si_le_corps_arrete_le_bras_avant_la_butee(self):
        casse = json.loads(json.dumps(ARTEFACT["epaule"]))
        casse["R"]["extension"]["premiere_collision_corps_deg"] = casse["R"]["extension"]["butee_deg"] - 5.0
        self.assertTrue(any("avant la butée" in e for e in ce.controle_scene(casse, BUTEES_B2)))

    def test_echoue_si_la_scene_n_est_pas_a_la_butee(self):
        autre = json.loads(json.dumps(BUTEES_B2))
        autre["L"]["flexion"] += 3.0
        self.assertTrue(any("au lieu de la butée" in e for e in ce.controle_scene(ARTEFACT["epaule"], autre)))


# ============================================================================== POIGNET
class TestP1DeuxDDL(unittest.TestCase):
    def test_deux_ddl(self):
        self.assertEqual(cp.controle_deux_ddl(cp.degres_de_liberte_poignet(B4, "L")), [])

    def test_echoue_sur_une_rotule(self):
        # une rotule nue (tête sphérique dans un cotyle à lèvre) : l'ancienne hanche d'essai de FR3DV2-3
        from fr3d.mesh.primitives import calotte, sphere
        ddl = {"rotule": degres_de_liberte([calotte(2.25, 2.75, 100.0)], [sphere(2.2)], (0.0, 0.0, 0.0), (0.0, 1.0, 0.0))}
        self.assertTrue(any("plus d'un degré" in e for e in cp.controle_deux_ddl(ddl)))


class TestP2Butees(unittest.TestCase):
    def test_butees_mesurees(self):
        ms = [am.Mesure(m.nom, m.cible_deg, BUTEES_B4["L"][m.nom]) for m in B4.MOUVEMENTS]
        self.assertEqual(ce.controle_butees(ms), [])

    def test_mesure_inclinaison_cubitale(self):
        self.assertAlmostEqual(une(B4, "inclinaison_cubitale").butee_deg, BUTEES_B4["L"]["inclinaison_cubitale"], delta=0.5)

    def test_echoue_sans_ergot_de_prono_supination(self):
        sans = ce.variante(B4, retirer=("ergot",))
        m = une(sans, "pronation")
        self.assertIsNone(m.butee_deg)
        self.assertTrue(ce.controle_butees([m]))

    def test_echoue_sans_barre_de_flexion(self):
        sans = ce.variante(B4, retirer=("butee_flexion", "bras_butee_flexion_radial", "bras_butee_flexion_cubital"))
        m = une(sans, "flexion")
        self.assertTrue(m.butee_deg is None or m.butee_deg > 85.0)
        self.assertTrue(ce.controle_butees([m]))


class TestP3Jeux(unittest.TestCase):
    def test_jeux(self):
        j = cp.jeux(B4, "L", BUTEES_B4["L"])
        self.assertEqual(cp.controle_jeux(j, cp.tolerance_constance(B4)), [])

    def test_echoue_sans_jeu(self):
        serre = ce.variante(B4, jeu_radial=0.0)
        j = cp.jeux(serre, "L", BUTEES_B4["L"])
        self.assertTrue(any("jeu nul" in e for e in cp.controle_jeux(j, cp.tolerance_constance(B4))))


class TestP4CoudeIntact(unittest.TestCase):
    def test_b3_reste_une_charniere(self):
        r = cp.b3_intact(B3, B4, "L", 145.0, pas_deg=29.0)
        self.assertEqual(cp.controle_b3_intact(r), [])
        self.assertAlmostEqual(r["angle_port_deg"], 15.0, places=6)
        for c in COTES:
            for k in ("extension_deg", "pronation_deg", "supination_deg"):
                self.assertAlmostEqual(ARTEFACT["b3_dans_la_scene"][c][k], 15.0, delta=0.5)

    def test_echoue_si_la_prono_supination_est_au_coude(self):
        # un coude assez lâche pour laisser l'avant-bras pivoter sur son axe : jeux radial 5 mm et axial 6 mm
        pivot = cc.variante(B3, jeu_radial=0.5, jeu_axial=0.6)
        r = cp.b3_intact(pivot, B4, "L", 145.0, pas_deg=145.0)
        self.assertTrue(any("pivote" in e for e in cp.controle_b3_intact(r)))

    def test_echoue_si_la_prono_supination_entraine_l_avant_bras(self):
        casse = types.SimpleNamespace(**{k: getattr(B4, k) for k in ("FICHE", "centre", "pieces", "repere_gauche")})
        casse.MOUVEMENTS = [m if m.nom not in ("pronation", "supination")
                            else type(m)(m.nom, m.axe_gauche, m.cible_deg, ("avant_bras",) + m.os_mobiles)
                            for m in B4.MOUVEMENTS]
        r = cp.b3_intact(B3, casse, "L", 145.0, pas_deg=145.0)
        self.assertTrue(any("entraîne" in e for e in cp.controle_b3_intact(r)))


class TestP5Scene(unittest.TestCase):
    def test_distances_positives(self):
        self.assertEqual(cp.controle_scene(ARTEFACT["poignet"], BUTEES_B4), [])

    def test_echoue_sur_un_contact_main_avant_bras(self):
        casse = json.loads(json.dumps(ARTEFACT["poignet"]))
        casse["R"]["flexion"]["distances_cm"]["main_avant_bras"] = ce.CONTACT
        self.assertTrue(any("contact main_avant_bras" in e for e in cp.controle_scene(casse, BUTEES_B4)))


class TestP5PoignetCorps(unittest.TestCase):
    """FR3DV2-4 étape 5, PR A : la mesure poignet / corps mesure le poignet (main + avant-bras contre torse, bassin,
    cuisse ; clavicule exclue) ; l'ancienne mesure « membre / corps » (bras entier, clavicule comprise) est rouge."""

    # L'ancienne mesure, telle que main (e902859) la versionnait dans mesures_b2_b4.json : 0,5406 cm, même paire
    # (cuvette d'épaule / clavicule) dans les six poses et des deux côtés.
    @staticmethod
    def ancienne():
        out = {}
        for c in COTES:
            out[c] = {mv: {"butee_deg": BUTEES_B4[c][mv],
                           "distances_cm": {"main_avant_bras": 1.0, "membre_corps": 0.5406},
                           "paires_les_plus_proches": {"main_avant_bras": "x / y",
                                                       "membre_corps": f"FR2_sq_epaule_cuvette_calotte.{c} / D13_clavicle.{c}"}}
                      for mv in BUTEES_B4[c]}
        return out

    def test_ancienne_mesure_rouge(self):
        e = cp.controle_scene(self.ancienne(), BUTEES_B4)
        self.assertEqual(sum("mesure poignet / corps absente" in x for x in e), 12, e)

    def test_ancienne_paire_rouge_meme_sous_le_nouveau_nom(self):
        # l'ancienne valeur renommée « poignet_corps » sans changer la mesure : la paire la trahit
        anc = self.ancienne()
        for c in COTES:
            for r in anc[c].values():
                r["distances_cm"]["poignet_corps"] = r["distances_cm"].pop("membre_corps")
                r["paires_les_plus_proches"]["poignet_corps"] = r["paires_les_plus_proches"].pop("membre_corps")
        e = cp.controle_scene(anc, BUTEES_B4)
        self.assertTrue(any("n'est ni la main ni l'avant-bras" in x for x in e), e)
        self.assertTrue(any("clavicule exclue" in x for x in e), e)

    def test_nouvelle_mesure_verte_paire_nommee(self):
        self.assertEqual(cp.controle_scene(ARTEFACT["poignet"], BUTEES_B4), [])
        for c in COTES:
            for mv, r in ARTEFACT["poignet"][c].items():
                a, _, b = r["paires_les_plus_proches"]["poignet_corps"].partition(" / ")
                self.assertNotIn("clavicle", a + b, f"{c} {mv}")
                self.assertEqual(set(r["poignet_corps_par_cible"]), {"torse", "bassin", "cuisse"})
        # la main seule suit la pose du poignet : sa distance au corps n'est pas la même dans les six poses
        self.assertGreater(len({r["distances_cm"]["main_corps"] for r in ARTEFACT["poignet"]["L"].values()}), 1)

    def test_echoue_sur_un_contact_poignet_bassin(self):
        casse = json.loads(json.dumps(ARTEFACT["poignet"]))
        casse["L"]["flexion"]["poignet_corps_par_cible"]["bassin"]["cm"] = ce.CONTACT
        self.assertTrue(any("contact poignet / bassin" in x for x in cp.controle_scene(casse, BUTEES_B4)))


class TestE5terRotationInterneChaineActuelle(unittest.TestCase):
    """FR3DV2-4 étape 5, PR B (commit 1) : la rotation interne d'épaule rejouée contre la chaîne actuelle (A1, bassin
    avancé). L'artefact de main (8158851) mesurait 0,0345 cm contre l'abdomen de Dummy 13, retiré depuis l'étape 4."""

    @staticmethod
    def artefact_de_main():
        """La section utile de mesures_b2_b4.json tel que main (8158851) le versionnait."""
        art = json.loads(json.dumps(ARTEFACT))
        art["ossature"].pop("retires", None)
        for c in COTES:
            r = art["epaule"][c]["rotation_interne"]
            r["distances_cm"]["torse"] = 0.0345
            r["paires_les_plus_proches"]["torse"] = f"D13_forearm.{c} / D13_abdomen"
        return art

    def test_artefact_de_main_rouge(self):
        e = ce.controle_rotation_interne_chaine(self.artefact_de_main())
        self.assertTrue(any("monte encore D13_waist, D13_abdomen, D13_neck" in x for x in e), e)
        self.assertEqual(sum("hors de la chaîne actuelle" in x for x in e), 2, e)
        self.assertEqual(sum("< 0.42 cm" in x for x in e), 2, e)

    def test_marge_sous_le_minimum_rouge(self):
        art = json.loads(json.dumps(ARTEFACT))
        art["epaule"]["R"]["rotation_interne"]["distances_cm"]["torse"] = 0.41
        self.assertTrue(any(x.startswith("R : rotation interne") for x in ce.controle_rotation_interne_chaine(art)))

    def test_artefact_vert_paire_nommee(self):
        self.assertEqual(ce.controle_rotation_interne_chaine(ARTEFACT), [])
        for c in COTES:
            paire = ARTEFACT["epaule"][c]["rotation_interne"]["paires_les_plus_proches"]["torse"]
            self.assertIn(" / ", paire)
            self.assertFalse(any(p in paire for p in ce.PIECES_HORS_CHAINE), paire)


class TestArtefactEtFiches(unittest.TestCase):
    def test_artefact_a_jour(self):
        self.assertEqual(ARTEFACT["parametres"], ce.parametres_scene())
        self.assertEqual(ARTEFACT["erreurs"], [])
        self.assertEqual(ARTEFACT["ossature"]["coques_dans_la_scene"], [])
        self.assertFalse(ARTEFACT["ossature"]["piece_epaule_dummy13_montee"])

    def test_fiches_citent_les_mesures(self):
        texte = (RACINE / "docs/FR3DV2-4-epaule-poignet.md").read_text(encoding="utf-8")
        self.assertIn(ce.ARTEFACT, texte)
        for c in COTES:
            for mv, r in ARTEFACT["epaule"][c].items():
                self.assertIn(f"{r['distances_cm']['torse']:.2f}".replace(".", ","), texte, f"{c} {mv} torse")
        for mv, b in BUTEES_B2["L"].items():
            self.assertIn(f"{b:.1f}".replace(".", ","), texte, mv)
        for mv, b in BUTEES_B4["L"].items():
            self.assertIn(f"{b:.1f}".replace(".", ","), texte, mv)


if __name__ == "__main__":
    unittest.main()
