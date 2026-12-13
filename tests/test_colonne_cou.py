"""FR3DV2-4, étape 4 — colonne A1 et cou A4 : un test par exigence, et pour chacun le test qui ÉCHOUE sans le
correctif (la preuve du rouge)."""
import json
import math
import unittest
from dataclasses import replace
from pathlib import Path

from fr3d.articulations import a1_lombaire as A1
from fr3d.articulations import a4_cou as A4
from fr3d.articulations import rotule_butees as rb
from fr3d.articulations.base import Mouvement, Piece
from fr3d.checks import amplitudes as am
from fr3d.checks import colonne as cc
from fr3d.checks import empreinte_b5 as eb
from fr3d.conventions import nom_os, nom_piece
from fr3d.exploration import silhouette as sil

RACINE = Path(__file__).resolve().parents[1]


def artefact():
    p = RACINE / cc.ARTEFACT
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None


class UneRotule:
    """Un module minimal : une seule rotule (os bas / os haut), pour mesurer une variante sans tout rebâtir."""
    PAS_AMPLITUDE_DEG = 2.0
    PRECISION_AMPLITUDE_DEG = 0.1
    ANGLE_MAX_DEG = 60.0

    def __init__(self, p: rb.Rotule, mouvements=("flexion",), nom="essai"):
        self.__name__ = f"essai_{nom}_{id(p)}"
        O = (0.0, 0.0, 0.0)
        self._pieces = ([Piece(nom_piece("sq", "essai", f"r1_{n}"), nom_os("bas"), m) for n, m in rb.pieces_bas(p, O)]
                        + [Piece(nom_piece("sq", "essai", f"r1_{n}"), nom_os("haut"), m) for n, m in rb.pieces_haut(p, O)])
        axes = {m.nom: m for m in A1.MOUVEMENTS}
        self.MOUVEMENTS = [Mouvement(n, axes[n].axe_gauche, axes[n].cible_deg / 4) for n in mouvements]

    def pieces(self, cote=None):
        return self._pieces

    def liaisons(self):
        return [{"nom": "r1", "centre": (0.0, 0.0, 0.0), "os_bas": "bas", "os_haut": "haut"}]


# ------------------------------------------------------------------------------------ silhouette
class TestMesuresSilhouette(unittest.TestCase):
    def test_profondeur_hanche_axe_mecanique(self):
        """y du centre de hanche = droite cheville -> genou (profil) prolongée ; épaisseur lue sur la bande."""
        pts = [(9.0 + dx, y, 81.0 + dz) for dx in (-1.0, 0.0, 1.0) for y in (-18.0, -8.0, 2.0) for dz in (-0.2, 0.2)]
        N = sil.Nuage(pts)
        r = sil.profondeur_hanche(N, 81.0, 9.0, (-7.5, 42.0), (-5.6, 8.25))
        attendu = -7.5 + (-7.5 + 5.6) * (81.0 - 42.0) / (42.0 - 8.25)
        self.assertAlmostEqual(r["y"], attendu, places=9)
        self.assertAlmostEqual(r["epaisseur"], 20.0)
        self.assertAlmostEqual(r["derriere_le_pli"], attendu + 18.0)

    def _tronc(self, z_cote: float):
        """Tronc synthétique (anneaux elliptiques) : périmètre courbe sous z_cote (taille), droit au-dessus, puis un
        sein qui fait bondir le périmètre au-dessus de z_cote + 6."""
        pts = []
        z = 90.0
        while z <= 120.0:
            # taille presque plate (creux mou), puis le cône des côtes : la pente du demi-axe passe de < 0,1 à 0,18
            a = 11.0 + 0.01 * (min(z, z_cote) - 100.0) ** 2 + (0.18 * (z - z_cote) if z > z_cote else 0.0)
            b = 8.0
            if z > z_cote + 6.0:
                b += 3.0 * (z - z_cote - 6.0)
            for k in range(72):
                t = 2 * math.pi * k / 72
                pts.append((a * math.cos(t), -10.0 + b * math.sin(t), z))
            z += 0.25
        return sil.Nuage(pts)

    def test_base_thorax_cassure_du_perimetre(self):
        N = self._tronc(103.0)
        r = sil.base_thorax(N, 118.0, 160.0, 0.25)
        self.assertLess(abs(r["z"] - 103.0), 0.6, r)
        self.assertLess(abs(r["z_taille"] - 100.0), 0.3, r)
        self.assertLess(r["z_debut_sein"], 110.0, r)

    def test_la_mesure_suit_le_relief(self):
        """Rouge : la même méthode sur un tronc dont les côtes commencent 4 cm plus haut donne 4 cm de plus."""
        self.assertGreater(sil.base_thorax(self._tronc(105.0), 118.0, 160.0, 0.25)["z"]
                           - sil.base_thorax(self._tronc(101.0), 118.0, 160.0, 0.25)["z"], 3.0)


# ------------------------------------------------------------------------------------ exigence : segment, hauteur
class TestSegmentEtHauteur(unittest.TestCase):
    def setUp(self):
        self.hanche = A1.hauteur_hanche()
        self.torse = A1.repere_ossature("torse")[2]
        self.sommet = A1.repere_ossature("sommet")[2]

    def test_parametres_egaux_a_la_mesure(self):
        art = artefact()
        if art is None:
            self.skipTest("artefact de scène absent")
        ret = art["silhouette"]["retenu"]
        self.assertAlmostEqual(A1.HAUTEUR_BASE_THORAX_CM, ret["base_thorax_z_cm"], delta=0.01)
        self.assertAlmostEqual(A1.PROFONDEUR_HANCHE_Y_CM, ret["profondeur_hanche_y_cm"], delta=0.01)

    def test_segment_corrige(self):
        self.assertEqual(cc.controle_segment(A1.centre()[2], A1.HAUTEUR_BASE_THORAX_CM, self.hanche), [])
        self.assertAlmostEqual(A1.centre()[2] - self.hanche, 22.91, delta=0.01)

    def test_segment_sans_correctif_echoue(self):
        """Rouge : la base du thorax de Dummy 13 (cuvette basse de la poitrine, 108,95 cm) -> 27,81 cm, +4,90 cm."""
        e = cc.controle_segment(self.torse, A1.HAUTEUR_BASE_THORAX_CM, self.hanche)
        self.assertEqual(len(e), 1)
        self.assertIn("+4.90", e[0])
        self.assertAlmostEqual(self.torse - self.hanche, 27.81, delta=0.01)

    def test_hauteur_160_le_thorax_absorbe(self):
        avant = cc.chaine_hauteur(self.hanche, self.torse, self.torse, self.sommet)
        apres = cc.chaine_hauteur(self.hanche, A1.centre()[2], self.torse, self.sommet)
        self.assertEqual(cc.controle_hauteur(avant, apres), [])
        self.assertAlmostEqual(apres["hauteur_cm"], 160.0, delta=1e-6)
        self.assertAlmostEqual(apres["segments_cm"]["thorax_equerre"] - avant["segments_cm"]["thorax_equerre"],
                               self.torse - A1.HAUTEUR_BASE_THORAX_CM, places=9)

    def test_hauteur_sans_absorption_echoue(self):
        """Rouge : colonne raccourcie SANS que le thorax s'allonge (tout le haut descend) : 155,10 cm."""
        d = self.torse - A1.HAUTEUR_BASE_THORAX_CM
        avant = cc.chaine_hauteur(self.hanche, self.torse, self.torse, self.sommet)
        faux = cc.chaine_hauteur(self.hanche, A1.HAUTEUR_BASE_THORAX_CM, self.torse - d, self.sommet - d)
        e = cc.controle_hauteur(avant, faux)
        self.assertTrue(any("hauteur après 155.09" in x for x in e), e)


# ------------------------------------------------------------------------------------ exigence : plusieurs segments
class TestPlusieursSegments(unittest.TestCase):
    def test_colonne_et_cou_repartis(self):
        for mod, n in ((A1, 4), (A4, 2)):
            with self.subTest(mod.FICHE.code):
                b = cc.butees_par_rotule(mod)
                self.assertEqual(cc.controle_plusieurs_segments(b), [])
                self.assertEqual(len(b["flexion"]), n)

    def test_une_charniere_echoue(self):
        """Rouge : toute la flexion sur une rotule (une porte, pas une colonne), ou une rotule qui porte presque tout."""
        self.assertTrue(cc.controle_plusieurs_segments({"flexion": [82.0]}))
        self.assertTrue(cc.controle_plusieurs_segments({"flexion": [70.0, 4.0, 4.0, 4.0]}))


# ------------------------------------------------------------------------------------ exigence : amplitudes
class TestAmplitudes(unittest.TestCase):
    def test_amplitudes_mesurees_atteintes(self):
        for mod in (A1, A4):
            with self.subTest(mod.FICHE.code):
                m = cc.amplitudes_totales(mod)
                self.assertEqual(cc.controle_cibles(m), [])
                self.assertEqual(cc.controle_symetrie(m), [])

    def test_butees_sur_les_surfaces_prevues(self):
        for mod in (A1, A4):
            with self.subTest(mod.FICHE.code):
                self.assertEqual(cc.controle_contacts_prevus(cc.premiers_contacts(mod)), [])

    def test_butee_trop_courte_echoue(self):
        """Rouge : une rotule dont le doigt avant bute à 15° (au lieu de 20,5°) — quatre rotules ne font que 60°."""
        p = replace(A1.ROTULE, butee_flexion_deg=15.0)
        b = cc.butees_par_rotule(UneRotule(p))["flexion"][0]
        self.assertAlmostEqual(b, 15.0, delta=0.15)
        m = [am.Mesure("flexion", 80.0, round(4 * b, 3))]
        self.assertTrue(cc.controle_cibles(m))

    def test_doigt_sur_le_col_echoue(self):
        """Rouge : le premier cou (doigts à 1,35 cm de l'axe) — en extension le bout du doigt rentre sur le col de
        la bille à 27,9° : la butée n'est plus la surface prévue, et les contrôles propres le disent."""
        p = replace(A4.ROTULE, rayon_doigts=1.35, rayon_plots=2.0, profondeur_plateau=2.0)
        self.assertTrue(any("col de la bille" in e for e in rb.controles(p, "essai")))
        mod = UneRotule(p, ("extension",), "col")
        b = cc.butees_par_rotule(mod)["extension"][0]
        self.assertLess(b, p.butee_extension_deg - 1.0)
        e = cc.controle_contacts_prevus(cc.premiers_contacts(mod))
        self.assertTrue(e and "col_bille" in e[0], e)

    def test_jeu_et_emboitement(self):
        self.assertEqual(rb.controles(A1.ROTULE, "A1"), [])
        self.assertEqual(rb.controles(A4.ROTULE, "A4"), [])
        self.assertTrue(rb.controles(replace(A1.ROTULE, jeu_radial=0.0), "x"))
        self.assertTrue(any("pas retenue" in e for e in rb.controles(replace(A1.ROTULE, couverture_deg=90.0), "x")))

    def test_aucune_collision_au_repos(self):
        for mod in (A1, A4):
            with self.subTest(mod.FICHE.code):
                self.assertEqual(am.collisions_repos(mod, None), [])

    def test_symetrie_gauche_droite(self):
        for mod in (A1, A4):
            for p in mod.pieces():
                with self.subTest(p.nom):
                    lo, hi = p.maillage.boite()
                    if "gauche" in p.nom or "droit" in p.nom:
                        continue
                    self.assertAlmostEqual(lo[0], -hi[0], delta=1e-6)


# ------------------------------------------------------------------------------------ exigence : scène
class TestScene(unittest.TestCase):
    def test_artefact_a_jour_et_sans_erreur(self):
        art = artefact()
        if art is None:
            self.skipTest("artefact de scène absent")
        # FR3DV2-31 : cet artefact a été calculé avant la pose de l'empreinte B5 ; son absence est un échec attendu
        # nommé (levée FR3DV2-24), et tout le reste se compare comme avant.
        self.assertEqual(eb.sans_b5(art["parametres"]), eb.sans_b5(cc.parametres_scene()))
        self.assertEqual(eb.controle_empreinte(art, cc.ARTEFACT)[1], [])
        self.assertEqual(art["erreurs"], [])

    def test_distances_positives_aux_butees(self):
        art = artefact()
        if art is None:
            self.skipTest("artefact de scène absent")
        self.assertEqual(cc.controle_scene_distances(art["colonne"], cc.butees_par_rotule(A1), ("thorax_bassin",)), [])
        self.assertEqual(cc.controle_scene_distances(art["cou"], cc.butees_par_rotule(A4), ("tete_thorax", "tete_epaules")), [])

    def test_contact_ou_scene_mal_posee_echoue(self):
        """Rouge : un contact thorax / bassin à la butée, ou une scène posée ailleurs qu'aux butées mesurées."""
        b = {"flexion": [20.5, 20.5, 20.5, 20.5]}
        contact = {"flexion": {"butees_deg": [20.5] * 4, "distances_cm": {"thorax_bassin": -1.0}}}
        ailleurs = {"flexion": {"butees_deg": [10.0] * 4, "distances_cm": {"thorax_bassin": 3.0}}}
        self.assertTrue(cc.controle_scene_distances(contact, b, ("thorax_bassin",)))
        self.assertTrue(cc.controle_scene_distances(ailleurs, b, ("thorax_bassin",)))

    def test_parametres_changes_perime(self):
        """Rouge : un réglage de rotule changé -> l'artefact de scène n'est plus celui des modules."""
        art = artefact()
        if art is None:
            self.skipTest("artefact de scène absent")
        p = cc.parametres_scene()
        p["A1"]["rotule"]["butee_flexion_deg"] = 30.0
        self.assertNotEqual(art["parametres"], p)


# ------------------------------------------------------------------------------------ exigence : cou
class TestCou(unittest.TestCase):
    def test_pivots_sur_l_axe_du_cou_mesure(self):
        self.assertEqual(cc.controle_pivots_cou(A4.centres(), A4.pivots_dummy13(), A4.AXE_COU_Y_CM), [])
        self.assertAlmostEqual(A4.centres()[1][2], 144.99, delta=0.01)
        self.assertAlmostEqual(A4.deplacement_tete()[1], A4.AXE_COU_Y_CM - A4.pivots_dummy13()[0][1], places=9)

    def test_pivots_de_dummy13_echouent(self):
        """Rouge : les pivots de Dummy 13 laissés sur la nuque (y −6,62) sont à 4,75 cm de l'axe du cou mesuré."""
        e = cc.controle_pivots_cou(A4.pivots_dummy13(), A4.pivots_dummy13(), A4.AXE_COU_Y_CM)
        self.assertEqual(len(e), 2)
        self.assertIn("+4.75", e[0])

    def test_pivot_abaisse_echoue(self):
        c = A4.centres()
        self.assertTrue(cc.controle_pivots_cou([c[0], (c[1][0], c[1][1], c[1][2] - 1.0)], A4.pivots_dummy13(),
                                               A4.AXE_COU_Y_CM))

    def test_axe_du_cou_egal_a_la_mesure(self):
        art = artefact()
        if art is None:
            self.skipTest("artefact de scène absent")
        self.assertAlmostEqual(A4.AXE_COU_Y_CM, art["silhouette"]["retenu"]["axe_cou_y_cm"], delta=0.01)

    def test_axe_du_cou_tranche_la_plus_etroite(self):
        """Un cou synthétique (cylindres elliptiques) : l'axe est au milieu gorge / nuque de la tranche la plus fine."""
        pts = []
        for k in range(41):
            z = 130.0 + 0.25 * k
            a = 6.0 + 0.2 * abs(z - 134.0)
            for m in range(48):
                t = 2 * math.pi * m / 48
                pts.append((a * math.cos(t), -11.0 + 5.0 * math.sin(t), z))
        r = sil.axe_cou(sil.Nuage(pts), 130.0, 140.0, 0.25)
        self.assertAlmostEqual(r["z"], 134.0, delta=0.01)
        self.assertAlmostEqual(r["y_axe"], -11.0, delta=0.05)

    def test_plateau_dans_la_cuvette(self):
        """Rouge : la première version du cou (plateau 1,9 cm sous le pivot, doigts à 1,6, plots à 2,25 cm) sortait
        de la sphère de la cuvette de la tête de Dummy 13 : la scène a mesuré le contact tête / plateau en flexion."""
        self.assertEqual(A4.controles_propres(), [])
        v1 = replace(A4.ROTULE, profondeur_plateau=1.9, rayon_doigts=1.6, rayon_plots=2.25)
        self.assertTrue(any("hors de la cuvette" in e for e in A4.controles_propres(None, v1)))

    def test_regard_au_repos(self):
        art = artefact()
        if art is None:
            self.skipTest("artefact de scène absent")
        self.assertTrue(art["pivots"]["tete_au_repos_matrice_identite"])
        self.assertEqual(cc.controle_regard(art["pivots"]["regard"]), [])

    def test_regard_change_echoue(self):
        """Rouge : une tête basculée, ou abaissée, en même temps qu'avancée."""
        base = {"ecart_orientation": 0.0, "ecart_hauteur_cm": 0.0, "ecart_x_cm": 0.0}
        self.assertTrue(cc.controle_regard({**base, "ecart_orientation": 0.05}))
        self.assertTrue(cc.controle_regard({**base, "ecart_hauteur_cm": -0.5}))

    def test_chaine_du_cou_continue(self):
        """À chaque fond de course du cou, chaque bille est dans sa coque (jeu radial) et la membrure dans la tête."""
        art = artefact()
        if art is None:
            self.skipTest("artefact de scène absent")
        for mv, r in art["cou"].items():
            with self.subTest(mv):
                self.assertTrue(r["chaine"]["membrure_tete_dans_la_tete"])
                for k, v in r["chaine"].items():
                    if k.endswith("_cm"):
                        self.assertLessEqual(v, A4.ROTULE.jeu_radial + 0.01)
                        self.assertGreater(v, 0.0)


class TestMargeEpaule(unittest.TestCase):
    def test_marge_tenue(self):
        art = artefact()
        if art is None:
            self.skipTest("artefact de scène absent")
        self.assertEqual(cc.controle_marge_epaule(art["epaule_rotation_interne"]), [])

    def test_marge_de_l_etape_4_echoue(self):
        """Rouge : la première colonne (ergot devant) laissait 0,19 cm en rotation interne, moins que 0,42 cm."""
        self.assertTrue(cc.controle_marge_epaule({"L": {"butee_deg": 61.969, "membre_tronc_cm": 0.1863}}))


if __name__ == "__main__":
    unittest.main()
