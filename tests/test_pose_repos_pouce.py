"""FR3DV2-26 — angle mort du banc de mesure : CHAQUE scène qui monte la main B5 la monte-t-elle au repos ?

Depuis la CMC en selle, le pouce au repos n'est plus la pose de construction de ses pièces. Une scène qui prend
`B5.pieces` sans la transformation de repos met le pouce dans la pose de construction, et rien ne le voyait :
scene_epaule_poignet l'a fait (3dbff94), le constructeur commun `scene_colonne_cou.elements_b5` aussi (colonne-cou,
jambes, orteils, enveloppes, planches).

Ce test lit, pour chaque scène, les transformations que la scène applique vraiment aux pièces du pouce (sans
Blender : bpy / bmesh / mathutils sont remplacés par des simulacres le temps de l'import, et les maillages Blender par
des maillages vides), en tire les angles du pouce (`B5.angles_pouce_lus` : CMC flexion / abduction, rotation axiale
résiduelle, MCP, IP) et les compare à la pose de repos, `B5.ANGLES_REPOS_POUCE`, à 0,01° près. Le message d'échec dit
la scène, le côté, l'angle et l'écart.

Un second test empêche une scène nouvelle d'échapper au premier : tout module de fr3d/blender qui monte B5 doit être
dans SCENES, et seul le constructeur `scene_epaule_poignet.pieces_b5` prend `B5.pieces` directement.

numpy : les modules de scène l'importent (le Python de Blender le fournit) et le premier test en a besoin ; le CI
« sans Blender » ne l'installe pas. Comme `test_hanche_profondeur`, les tests qui en ont besoin sont ignorés sans lui
(ils tournent au build local) ; le test de couverture, en Python pur, tourne partout.
"""
import importlib
import importlib.util
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

from fr3d.articulations import b5_main as B5

NUMPY = importlib.util.find_spec("numpy") is not None
if NUMPY:
    import numpy as np

RACINE = Path(__file__).resolve().parents[1]
TOLERANCE_DEG = 0.01
SIMULACRES = ("bpy", "bpy_extras", "bpy_extras.object_utils", "bmesh", "mathutils", "mathutils.bvhtree",
              "mathutils.kdtree", "mathutils.geometry")

# Chaque scène qui monte B5 -> le chemin par lequel elle obtient les pièces de la main (voir SCENES ci-dessous).
COMMUN = "constructeur commun (scene_colonne_cou.elements_b5)"
SCENES = {
    "scene_colonne_cou": COMMUN,
    "scene_jambes": COMMUN,
    "scene_orteils": COMMUN,
    "enveloppes": COMMUN,
    "planche_ossature": COMMUN,
    "planche_pied": COMMUN,
    "planche_repos_bras": COMMUN,
    "scene_epaule_poignet": "scene_epaule_poignet.elements_b5",
    "scene_mains": "scene_mains.elements_b5 + matrices_mains (pose vide)",
    # FR3DV2-29 passe 2 : la mesure du contact doigt / cuisse monte B5 par scene_mains (elements_b5, poser)
    "contact_doigts_cuisse": "scene_mains.elements_b5 + matrices_mains (pose vide)",
    # FR3DV2-29 passe 3 : l'abduction d'épaule qui dégage le majeur monte B5 par la même voie
    "abduction_degagement_majeur": "scene_mains.elements_b5 + matrices_mains (pose vide)",
}
# Modules qui montent B5 HORS de la pose de repos, À DESSEIN : exclus nommément, chacun avec sa raison. Ils ne peuvent pas
# entrer dans SCENES (le premier test y exigerait le pouce au repos, ce qu'ils contredisent par construction). Un module
# n'y entre que s'il est un rendu seul : aucune mesure, aucun artefact lu par le build ou les tests.
HORS_REPOS = {
    # FR3DV2-27 § 17.3 : planche des trois oppositions. Le pouce y est posé en opposition (poses lues dans
    # mesures_axes_publies.json, posées par mesure_arche._ORIGINAL sur B5.pieces) : c'est l'objet même de la planche.
    "planche_oppositions_arche": "rendu seul des oppositions pouce -> index / annulaire / auriculaire (pouce posé, "
                                 "pas au repos)",
}
ANGLES = tuple(B5.ANGLES_REPOS_POUCE) + ("cmc_rotation_axiale",)
ATTENDU = {**B5.ANGLES_REPOS_POUCE, "cmc_rotation_axiale": 0.0}


def rigide(M) -> B5.Rigide:
    M = np.asarray(M, dtype=float)
    return B5.Rigide(tuple(tuple(float(x) for x in r) for r in M[:3, :3]), tuple(float(x) for x in M[:3, 3]))


def charger():
    """Importe les modules de scène sous simulacres ; rend {module: objet module}. sys.modules est restauré après."""
    simul = {n: mock.MagicMock(name=n) for n in SIMULACRES}
    simul["mathutils"].bvhtree = simul["mathutils.bvhtree"]
    avant = {n: m for n, m in sys.modules.items() if n.startswith("fr3d.blender")}
    with mock.patch.dict(sys.modules, simul):
        for n in list(avant):
            del sys.modules[n]
        mods = {n: importlib.import_module(f"fr3d.blender.{n}") for n in SCENES}
        mods["sep"] = importlib.import_module("fr3d.blender.scene_epaule_poignet")
        mods["scc"] = importlib.import_module("fr3d.blender.scene_colonne_cou")
    for n in [n for n in sys.modules if n.startswith("fr3d.blender")]:
        del sys.modules[n]
    sys.modules.update(avant)
    return mods


def transformations_montees(mods) -> dict:
    """{scène: {côté: {os du pouce: Rigide}}} : ce que chaque scène applique aux pièces du pouce dans la main au repos
    (dans le repère de l'os `main` de B4 : la matrice du bras, commune à toute la main, est laissée de côté)."""
    sep, scc, sm = mods["sep"], mods["scc"], mods["scene_mains"]
    vide = lambda nom, maillage: mock.MagicMock(name=nom)  # noqa: E731 — maillage Blender vide (0 sommet)
    with mock.patch.object(sep, "maillage_blender", vide):
        commun = scc.elements_b5(mock.MagicMock())
        ep = sep.elements_b5(mock.MagicMock())
        mains = sm.elements_b5(mock.MagicMock())
    Th = sm.matrices_mains(None)

    os_par_nom = {p.nom: B5.os_de_piece(p) for c in ("L", "R") for p in B5.pieces(c)}

    def par_cote(els, matrice):
        out = {}
        for e in els:
            o = os_par_nom[e.nom]
            if o in B5.POUCE_OS:
                out.setdefault(e.cote, {})[o] = rigide(matrice(e))
        return out
    t = {COMMUN: par_cote(commun, lambda e: e.base),
         SCENES["scene_epaule_poignet"]: par_cote(ep, lambda e: e.base),
         SCENES["scene_mains"]: par_cote(mains, lambda e: Th[e.cote][e.os_b5] @ e.base)}
    return {s: t[chemin] for s, chemin in SCENES.items()}


def ecarts(montees: dict) -> list[str]:
    """Les écarts à la pose de repos, un message par (scène, côté, angle) hors tolérance."""
    out = []
    for scene, cotes in montees.items():
        for c in ("L", "R"):
            lus = B5.angles_pouce_lus(cotes[c], cote=c)
            for a in ANGLES:
                d = lus[a] - ATTENDU[a]
                if abs(d) > TOLERANCE_DEG:
                    out.append(f"{scene} ({SCENES[scene]}), côté {c}, angle {a} : lu {lus[a]:.4f}°, repos "
                               f"{ATTENDU[a]:.4f}°, écart {d:+.4f}°")
    return out


@unittest.skipUnless(NUMPY, "numpy absent (CI sans Blender) : les modules de scène l'importent")
class TestPoseReposPouce(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mods = charger()
        cls.montees = transformations_montees(cls.mods)

    def test_lecteur_d_angles(self):
        """Le lecteur rend les angles d'une pose connue, et la pose de construction n'est pas lue comme le repos."""
        pose = {"pouce": {"cmc_flexion": 12.0, "cmc_abduction": -7.0, "pouce_mcp": 25.0, "pouce_ip": 33.0}}
        for c in ("L", "R"):
            lus = B5.angles_pouce_lus(B5.transformations(pose, cote=c), cote=c)
            for a, v in pose["pouce"].items():
                self.assertAlmostEqual(lus[a], v, delta=1e-6, msg=(c, a))
            self.assertAlmostEqual(lus["cmc_rotation_axiale"], 0.0, delta=1e-6)
            lus = B5.angles_pouce_lus({o: B5.Rigide() for o in B5.POUCE_OS}, cote=c)
            self.assertGreater(max(abs(lus[a] - ATTENDU[a]) for a in ANGLES), 1.0)

    def test_chaque_scene_monte_le_pouce_au_repos(self):
        """Chaque scène qui monte la main : CMC, rotation axiale, MCP, IP du pouce = pose de repos, à 0,01°."""
        self.assertEqual(set(self.montees), set(SCENES))
        e = ecarts(self.montees)
        self.assertEqual(e, [], "pouce hors de la pose de repos :\n" + "\n".join(e))


class TestCouvertureDesScenes(unittest.TestCase):
    """Python pur (lecture des sources) : tourne aussi sans numpy."""

    def test_toute_scene_qui_monte_b5_est_couverte(self):
        """Aucune scène ne monte B5 hors de ce test : un module de fr3d/blender qui appelle elements_b5, B5.pieces ou
        un constructeur avec main=<autre chose que « dummy13 »> doit être dans SCENES ; B5.pieces n'est pris que par
        scene_epaule_poignet.pieces_b5. Seule dérogation : les rendus seuls de HORS_REPOS, nommés avec leur raison."""
        monte, pieces = set(), set()
        for f in sorted((RACINE / "fr3d/blender").glob("*.py")):
            src = f.read_text(encoding="utf-8")
            if re.search(r"B5\.pieces\(", src):
                pieces.add(f.stem)
            if re.search(r"elements_b5\(|B5\.pieces\(|\belements\([^)]*\bmain\s*=\s*(?!\"dummy13\")", src):
                monte.add(f.stem)
        self.assertEqual(pieces - set(HORS_REPOS), {"scene_epaule_poignet"})
        self.assertEqual(monte - set(SCENES) - set(HORS_REPOS), set(), "scène qui monte B5 sans être vérifiée")
        self.assertEqual(set(SCENES) - monte, set(), "SCENES cite un module qui ne monte pas B5")

    def test_exclusions_hors_repos_tenues(self):
        """Une exclusion de HORS_REPOS n'est pas une porte ouverte : elle a sa raison écrite, elle cite un module qui
        monte vraiment B5 (sinon elle est périmée), elle n'est pas aussi dans SCENES, et le module est un rendu seul :
        pas d'option --mesures (celle des scènes qui écrivent un artefact versionné), et toute écriture va dans le
        dossier de sortie passé en argument (--dossier), jamais sous fr3d/."""
        for n, raison in HORS_REPOS.items():
            with self.subTest(n):
                self.assertTrue(raison.strip())
                src = (RACINE / "fr3d/blender" / f"{n}.py").read_text(encoding="utf-8")
                self.assertRegex(src, r"elements_b5\(|B5\.pieces\(")
                self.assertNotIn(n, SCENES)
                self.assertNotIn("--mesures", src)
                ecritures = re.findall(r"\(([^()]*)\)\.write_text\(", src)
                self.assertTrue(ecritures)
                self.assertTrue(all(e.strip().startswith("dossier /") for e in ecritures), ecritures)


if __name__ == "__main__":
    unittest.main()
