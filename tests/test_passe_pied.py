"""FR3DV2-4, passe du pied : pose talonnée (Python et scène), cadres des scènes vivantes sur l'ossature, caméras
publiées gelées. Chaque contrôle a ses tests rouges (`test_rouge_*`) : le contrôle neutralisé, ils échouent
(docs/FR3DV2-4-passe-pied.md § 9)."""
from __future__ import annotations

import copy
import json
import math
import unittest
from pathlib import Path
from unittest import mock

from fr3d.articulations import c4_orteils as C4
from fr3d.checks import cadres as kc
from fr3d.checks import orteils as co
from fr3d.checks import ossature as cos
from fr3d.render import cadrage as cg
from fr3d.render import vues

RACINE = Path(__file__).resolve().parents[1]


def _lire(p):
    return json.loads((RACINE / p).read_text(encoding="utf-8"))


# ------------------------------------------------------------------------------------------------ pose talonnée
class PoseTalon(unittest.TestCase):
    def test_inclinaison_et_assise(self):
        L = C4.levier_talon_cm()
        self.assertAlmostEqual(L, C4.TALON_ARRIERE_Y + 16.71, places=9)
        for h in (4.0, 5.0):
            p = C4.pose_talon(h)
            self.assertAlmostEqual(p["inclinaison_deg"], math.degrees(math.asin(h / L)), places=4)
            self.assertAlmostEqual(p["talon_semelle"][2], h, places=3)          # l'assise monte à h
            self.assertEqual(p["appui_avant"][2], 0.0)                          # l'appui reste au sol
            self.assertGreater(p["translation_cm"][2], 0.0)                     # le corps monte
            self.assertLess(p["translation_cm"][2], h)                          # moins que le talon
            self.assertEqual(p["jambe"]["cheville"], [["flexion_plantaire", p["inclinaison_deg"]]])
            self.assertEqual(p["jambe"]["orteils"], [["extension", p["inclinaison_deg"]]])
        self.assertLess(C4.pose_talon(4.0)["inclinaison_deg"], C4.pose_talon(5.0)["inclinaison_deg"])

    def test_repos_inchange(self):
        self.assertEqual(C4.INCLINAISON_PIED_REPOS_DEG, 0.0)
        self.assertEqual(C4.pose_talon(0.0)["jambe"], {})
        self.assertEqual(C4.pose_talon(0.0)["translation_cm"], [0.0, 0.0, 0.0])
        self.assertAlmostEqual(C4.hauteur_talon(0.0), 0.0, places=9)
        self.assertGreater(C4.hauteur_talon(10.0), 2.0)

    def test_course(self):
        c4, c5 = C4.pose_talon(4.0)["course"], C4.pose_talon(5.0)["course"]
        self.assertTrue(c4["mtp"]["minimum_tenu"])           # 61 − 13,8 ≈ 47,2 ≥ 45
        self.assertFalse(c5["mtp"]["minimum_tenu"])          # 61 − 17,4 ≈ 43,6 < 45
        self.assertAlmostEqual(c4["mtp"]["reste_a_la_butee_deg"], 61.0 - c4["inclinaison_deg"], places=4)
        self.assertAlmostEqual(c4["cheville"]["reste_a_la_butee_deg"], 51.0 - c4["inclinaison_deg"], places=4)

    def test_hors_levier(self):
        with self.assertRaises(ValueError):
            C4.inclinaison_talon_deg(C4.levier_talon_cm() + 1)

    def test_vert_python(self):
        self.assertEqual(co.controle_talon_python()[1], [])

    def test_rouge_repos_incline(self):
        with mock.patch.object(C4, "INCLINAISON_PIED_REPOS_DEG", 13.8):
            self.assertTrue(co.controle_talon_python()[1])

    def test_rouge_butee_mtp_deplacee(self):
        with mock.patch.object(C4, "PARAMS", C4.Parametres(butee_extension_deg=75.0)):
            self.assertTrue(co.controle_talon_python()[1])

    def test_rouge_sept_cm(self):
        with mock.patch.object(C4, "HAUTEURS_TALON_CM", (4.0, 5.0, 7.0)):
            self.assertTrue(co.controle_talon_python()[1])


def _poses_scene() -> dict:
    """Section « poses » telle que la scène l'écrit, reconstruite depuis le Python (pour les tests sans Blender)."""
    out = {}
    for h in C4.HAUTEURS_TALON_CM:
        p = C4.pose_talon(h)
        pied = {"assise_talon_z": h, "appui_avant_z": 0.0, "talon": {"dessous_z": h - 0.5},
                "point_bas": {"z": 0.5, "piece": "FR2_sq_orteils_bout.L"}}
        out[f"talon_{h:g}cm"] = {"translation_cm": p["translation_cm"], "course": p["course"],
                                 "contacts_inattendus": [],
                                 "sol": {"point_bas_cm": 0.5, "piece_la_plus_basse": "FR2_sq_orteils_bout.L",
                                         "pieds": {"L": copy.deepcopy(pied), "R": copy.deepcopy(pied)}}}
    return out


class PoseTalonScene(unittest.TestCase):
    def test_vert(self):
        self.assertEqual(co.controle_talon_scene(_poses_scene(), 0.036430589854717255)[1], [])

    def test_artefact_publie(self):
        art = _lire(co.ARTEFACT)
        ty = cos.valeur(_lire("fr3d/articulations/mesures_c1_c3.json"), "reperes/L/pied_silhouette/talon_y")
        self.assertEqual(co.controle_talon_scene(art["poses"], ty)[1], [])

    def _rouge(self, f, ty=0.036430589854717255):
        p = _poses_scene()
        f(p)
        return co.controle_talon_scene(p, ty)[1]

    def test_rouge_pose_absente(self):
        self.assertTrue(self._rouge(lambda p: p.pop("talon_4cm")))

    def test_rouge_translation(self):
        self.assertTrue(self._rouge(lambda p: p["talon_4cm"].update(translation_cm=[0.0, 0.0, 4.0])))

    def test_rouge_assise(self):
        self.assertTrue(self._rouge(lambda p: p["talon_5cm"]["sol"]["pieds"]["L"].update(assise_talon_z=4.2)))

    def test_rouge_sous_le_sol(self):
        self.assertTrue(self._rouge(lambda p: p["talon_5cm"]["sol"].update(point_bas_cm=-0.01)))

    def test_rouge_talon_en_bas(self):
        self.assertTrue(self._rouge(lambda p: p["talon_4cm"]["sol"]["pieds"]["R"].update(
            point_bas={"z": 0.2, "piece": "FR2_sq_cheville_talon.R"})))

    def test_rouge_appui_decolle(self):
        self.assertTrue(self._rouge(lambda p: p["talon_4cm"]["sol"]["pieds"]["L"].update(appui_avant_z=0.4)))

    def test_rouge_talon_non_mesure(self):
        self.assertTrue(co.controle_talon_scene(_poses_scene(), 0.5)[1])


# ------------------------------------------------------------------------------------------------ cadres
SCENE_OK = '''
def camera(sc, nom, vue, points, objets):
    """doc"""
    return cs.camera(sc, nom, vue, points, objets, RES, 0.7, 1.06)


def main():
    pts, objets = {}, []
    pts.update(cs.points_ossature(objs.values()))
    pts["crane:corps_0"] = [cs.sommet_crane(Mt["tete"], dec)]
    cam = camera(sc, "n", "face", pts, objets)
'''


class CadresCode(unittest.TestCase):
    def test_vert_depot(self):
        self.assertEqual(kc.analyser_code(RACINE)[1], [])

    def test_vert_exemple(self):
        self.assertEqual(kc.analyser_code(RACINE, {"s.py": SCENE_OK})[1], [])

    def test_rouge_points_dummy13(self):
        t = SCENE_OK.replace('    cam = camera', '    pts["x"] = [q for o in objs.values() if o.get("fr3d_source_ossature") '
                                                'for q in ex.sommets_monde(o)]\n    cam = camera')
        self.assertTrue(kc.analyser_code(RACINE, {"s.py": t})[1])

    def test_rouge_points_d13_nommes(self):
        t = SCENE_OK.replace('    cam = camera', '    pts.update({"D13_head": tete})\n    cam = camera')
        self.assertTrue(kc.analyser_code(RACINE, {"s.py": t})[1])

    def test_rouge_camera_qui_ne_delegue_pas(self):
        t = SCENE_OK.replace("return cs.camera(sc, nom, vue, points, objets, RES, 0.7, 1.06)",
                             "us = [p[0] for p in points]\n    return {}")
        self.assertTrue(kc.analyser_code(RACINE, {"s.py": t})[1])

    def test_rouge_camera_historique(self):
        t = SCENE_OK.replace('cam = camera(sc, "n", "face", pts, objets)', 'cam = scc.camera_historique(sc, "n", "face", pts, 0)')
        self.assertTrue(kc.analyser_code(RACINE, {"s.py": t})[1])


def _cam_ok():
    pts = {"FR2_sq_x": [(0.0, 0.0, 0.0), (10.0, 0.0, 160.0)], "crane:corps_0": [(0.0, 0.0, 160.0)]}
    c = cg.cadre_scene(pts, (0.0, 1.0, 0.0), (2880, 1640), 0.70, 1.06)
    c["debord"] = cg.debord(c, (0.0, 1.0, 0.0), (2880, 1640), {"D13_chest": [(0.0, 0.0, 120.0)]})
    return {"objet": "REF_camera_x", "ortho_scale_cm": c["echelle_cm"], "resolution": [2880, 1640], "cadre": c,
            "vue": "face", "matrice_monde": [[1, 0, 0, c["centre"][0]], [0, 0, -1, -2000], [0, 1, 0, c["centre"][2]],
                                             [0, 0, 0, 1]]}


class CadresArtefact(unittest.TestCase):
    def test_cadre_scene_refuse_dummy13(self):
        for src in ("D13_head", "crane:D13_head"):
            with self.assertRaises(ValueError):
                cg.cadre_scene({src: [(0, 0, 0)], "FR2_sq_x": [(0, 0, 1)]}, (0, 1, 0), (2880, 1640), 0.7, 1.06)

    def test_composition_historique(self):
        # même formule que les caméras d'avant la migration (scene_jambes.camera) : seuls les points changent
        pts = {"FR2_sq_x": [(-20.0, 0.0, 0.0), (20.0, 0.0, 150.0)]}
        c = cg.cadre_scene(pts, (0.0, 1.0, 0.0), (2880, 1640), 0.70, 1.06)
        self.assertAlmostEqual(c["echelle_cm"], round(max(1.06 * 40.0, 150.0 / 0.70 * 2880 / 1640), 3))
        self.assertAlmostEqual(c["centre"][2], 75.0 + 1.5, places=4)

    def test_vert(self):
        self.assertEqual(kc.controler_artefact("a", {"cameras": {"x": _cam_ok()}}), [])

    def test_vert_artefacts_publies(self):
        for art in kc.SCENES_VIVANTES.values():
            self.assertEqual(kc.controler_artefact(art, _lire(art)), [], art)

    def _rouge(self, f):
        cam = _cam_ok()
        f(cam)
        return kc.controler_artefact("a", {"cameras": {"x": cam}})

    def test_rouge_sans_cadre(self):
        self.assertTrue(self._rouge(lambda c: c.pop("cadre")))

    def test_rouge_famille_provisoire(self):
        self.assertTrue(self._rouge(lambda c: c["cadre"]["familles"].append("D13_chest")))

    def test_rouge_point_nomme_provisoire(self):
        self.assertTrue(self._rouge(lambda c: c["cadre"]["points_nommes"].append("repere:D13_head")))

    def test_rouge_recadrage(self):
        self.assertTrue(self._rouge(lambda c: c.update(ortho_scale_cm=c["ortho_scale_cm"] * 1.1)))

    def test_rouge_debord(self):
        self.assertTrue(self._rouge(lambda c: c["cadre"]["debord"].update(marge_min_px=-3.0)))

    def test_debord_mesure(self):
        c = _cam_ok()["cadre"]
        dehors = cg.debord(c, (0.0, 1.0, 0.0), (2880, 1640), {"D13_hand.L": [(10000.0, 0.0, 80.0)]})
        self.assertLess(dehors["marge_min_px"], 0)
        self.assertTrue(dehors["provisoire"])

    def test_comparer(self):
        cam = _cam_ok()
        self.assertTrue(kc.comparer({"x": cam}, {"cameras": {"x": cam}})[0]["identique"])
        autre = copy.deepcopy(cam)
        autre["ortho_scale_cm"] *= 1.05
        r = kc.comparer({"x": cam}, {"cameras": {"x": autre}})[0]
        self.assertFalse(r["identique"])
        self.assertAlmostEqual(r["rapport"], 1.05, places=3)


# ------------------------------------------------------------------------------------------------ caméras gelées
class CamerasGelees(unittest.TestCase):
    def test_sha(self):
        self.assertEqual(vues.sha256_cameras_gelees(RACINE), vues.SHA256_CAMERAS_GELEES)

    def test_planche_gelee_lue_dans_la_copie(self):
        cam = vues.camera_de(RACINE, "FR3DV2-4-passe-7", "profil-60-orteils.png", "profil", {})
        self.assertIn(vues.CAMERAS_GELEES, cam["source"])
        g = _lire(vues.CAMERAS_GELEES)["artefacts"]["fr3d/articulations/mesures_c4.json"]["demipointe_profil"]
        self.assertEqual(cam["matrice"], g["matrice_monde"])

    def test_rouge_planche_gelee_lue_dans_l_artefact_vivant(self):
        # sans la copie gelée, la caméra « relevée » d'une planche publiée serait celle du cadre migré : fausse
        with mock.patch.object(vues, "PASSES_GELEES", ()):
            cam = vues.camera_de(RACINE, "FR3DV2-4-passe-7", "profil-60-orteils.png", "profil", {})
        self.assertNotIn(vues.CAMERAS_GELEES, cam["source"])


class AvantApresMesuresNouvelles(unittest.TestCase):
    def _art(self):
        d = {"avant": 1.0, "main_b5": 2.0, "apres": 2.0, "cause": "main", "total": 1.0, "part_main": 1.0,
             "part_miroir": 0.0, "cote": "L"}
        return {"poses": {"talon_4cm": {"x": 2.0}}, "avant_apres": {"deltas": {"poses/talon_4cm/x": d},
                                                                    "feuilles_apres": 1}}

    def test_mesure_nouvelle_declaree(self):
        self.assertEqual(cos.controle_avant_apres("a", {}, self._art(), ("poses/talon_*",))[1], [])

    def test_rouge_mesure_nouvelle_non_declaree(self):
        self.assertTrue(cos.controle_avant_apres("a", {}, self._art(), ())[1])


if __name__ == "__main__":
    unittest.main()
