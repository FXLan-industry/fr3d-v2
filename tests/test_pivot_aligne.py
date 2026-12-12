"""FR3DV2-27 § 22 : le pivot du pouce va jusqu'à l'axe du 2ᵉ métacarpien (consigne Tony, alignement index — HYPOTHÈSE).

Le test de l'alignement est GÉNÉRIQUE : il lit l'axe du 2ᵉ métacarpien dans la géométrie de B5 (`pivot_mobile.axe_mc2`),
les poses d'opposition dans l'artefact (configuration engagée du code) et calcule C (la base du 1ᵉʳ métacarpien,
emportée par `pouce_mc`) avec le code ; les oppositions retenues sont celles vers un doigt cubital (v du doigt > v du
majeur), aucune pose n'est nommée dans une liste écrite à la main."""
import json
import sys
import unittest
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import mesure_pivot_mobile as MP
from fr3d.checks import pivot_mobile as PM

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_pivot_mobile import _base  # noqa: E402  (base calculée avec la configuration installée)
from test_main import echec_attendu  # noqa: E402

RACINE = Path(__file__).resolve().parents[1]
ARTEFACT = RACINE / "fr3d/articulations/mesures_pivot_mobile.json"
TOLERANCE_AXE_CM = 0.2      # § 22.3 : C se projette sur l'axe du 2ᵉ métacarpien à 0,2 cm près (consigne)


class TestPivotAligne(unittest.TestCase):

    def test_c_sur_l_axe_du_2e_metacarpien(self):
        """§ 22.3 : en opposition vers un doigt cubital, C (emporté par `pouce_mc`, configuration engagée) est à au plus
        0,2 cm de la droite de l'axe du 2ᵉ métacarpien, dans le plan de la paume. Le défaut sort avec sa distance."""
        m = json.loads(ARTEFACT.read_text(encoding="utf-8"))
        conf = PM.AMPLITUDE_ENGAGEE
        self.assertIn(conf, m["oppositions"], "l'artefact n'a pas la configuration engagée du code")
        hors, n = [], 0
        for k in MP.LONGUEURS:
            p = MP._p(k)
            amp = PM.configurations(p)[conf]
            for d, x in m["oppositions"][conf].items():
                if B5.v_doigt(d, p) <= B5.v_doigt("majeur", p):
                    continue
                n += 1
                b = _base(amp, MP.pose_de({**x[f"x{k}"], "doigt": d}), p)
                e = PM.distance_axe_mc2(b, p)
                if e > TOLERANCE_AXE_CM:
                    hors.append(f"opposition {d} x{k} : C à {e:.3f} cm de l'axe du 2e métacarpien "
                                f"(tolérance {TOLERANCE_AXE_CM} cm)")
        self.assertGreaterEqual(n, 6)
        self.assertEqual(hors, [])

    def test_axe_mc2_lu_dans_b5(self):
        """L'axe est celui de la barre `index_mc` de B5 : tous ses sommets sont à au plus son rayon (+ 1e-6) de la
        droite, dans le plan de la paume, et la droite est parallèle à u (métacarpiens parallèles dans B5)."""
        for k in MP.LONGUEURS:
            p = MP._p(k)
            mc = [x for x in B5.pieces("L", p) if x.nom.endswith("_sq_main_index_mc.L")]
            self.assertEqual(len(mc), 1, [x.nom for x in B5.pieces("L", p) if "index_mc" in x.nom])
            d = [PM.distance_axe_mc2(PM.uvw(q), p) for q in mc[0].maillage.sommets]
            self.assertLessEqual(max(d), p.rayon_mc + 1e-6)
            self.assertAlmostEqual(PM.axe_mc2(p)[1][1], 0.0, places=12)

    @echec_attendu("FR3DV2-27 § 31.6 : mesures_pivot_mobile.json a été calculé avec le neutre 37,6 / 23,8 ; avec le "
                   "neutre remesuré, l'amplitude alignée lue vaut 1,099 cm contre 1,112 dans l'artefact (× 0,9) — "
                   "artefact non régénéré (pivot mobile intouché), à trancher")
    def test_amplitude_lue_sur_l_annulaire_a_pivot_fixe(self):
        """§ 22.1 : la pose de CMC de l'opposition vers l'annulaire à pivot fixe, dans l'artefact, est `pose_plafond`
        (coin du domaine) aux trois longueurs ; l'amplitude alignée est la distance de C à l'axe dans cette pose."""
        m = json.loads(ARTEFACT.read_text(encoding="utf-8"))
        for k in MP.LONGUEURS:
            p = MP._p(k)
            s = m["oppositions"]["pivot_fixe"]["annulaire"][f"x{k}"]
            pp = PM.pose_plafond(p)["pouce"]
            self.assertAlmostEqual(s["cmc_flexion_deg"], pp["cmc_flexion"], places=3)
            self.assertAlmostEqual(s["cmc_abduction_deg"], pp["cmc_abduction"], places=3)
            self.assertAlmostEqual(PM.amplitude_alignee(p), PM.distance_axe_mc2(s["base"]["base_uvw_cm"], p), places=3)
            self.assertIn("alignement index", PM.STATUT_ALIGNEMENT)


if __name__ == "__main__":
    unittest.main()
