"""FR3DV2-27 : rejeu restreint du balayage des enveloppes (`enveloppes_lancer --segments … --reutiliser …`). Le prep
refait est comparé à l'ancien ; un écart HORS des sites nommés refuse la réutilisation ; seules les paires qui ne
touchent aucun site nommé sont reprises (liens physiques). Caches synthétiques, sans Blender."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import numpy as np

from fr3d.blender import enveloppes_lancer as el


def ecrire_cache(d: Path, champ_main=0.0, champ_bras=0.0, exclusions=(("main.L", "doigts.L"),)):
    d.mkdir(parents=True, exist_ok=True)
    meta = {"ref": {"q": {"B2.L.flexion": 0.0}}, "concordance": {"ecart_max": 0.0}, "bundle_sha256": "x",
            "volume_silhouette_cm3": 1.0, "erreurs": [], "exclusions": [list(e) for e in exclusions],
            "sites": {s: {"elements": 1, "sommets": 3, "d13": [], "volumes": {}} for s in ("main.L", "bras.L", "doigts.L")}}
    (d / "cache.json").write_text(json.dumps(meta), encoding="utf-8")
    np.savez(d / "cache.npz", **{"champ|main.L|0.5|v": np.array([champ_main]), "champ|bras.L|0.5|v": np.array([champ_bras]),
                                 "pts_adm|main.L": np.zeros(2), "pts_adm|bras.L": np.zeros(2), "sil|v": np.ones(3)})


class RejeuRestreint(unittest.TestCase):
    def setUp(self):
        self.t = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.t, ignore_errors=True)

    def test_prep_identique_hors_segments_accepte(self):
        ecrire_cache(self.t / "a")
        ecrire_cache(self.t / "b", champ_main=1.0, exclusions=(("main.L", "bras.L"),))
        self.assertEqual(el.comparer_prep(self.t / "a", self.t / "b", {"main.L"}), [])

    def test_rouge_site_hors_segments_different(self):
        ecrire_cache(self.t / "a")
        ecrire_cache(self.t / "b", champ_bras=1.0)
        e = el.comparer_prep(self.t / "a", self.t / "b", {"main.L"})
        self.assertEqual(e, ["cache.npz/champ|bras.L|0.5|v différent"])

    def test_rouge_exclusion_hors_segments(self):
        ecrire_cache(self.t / "a", exclusions=())
        ecrire_cache(self.t / "b", exclusions=(("bras.L", "doigts.L"),))
        self.assertTrue(any("exclusions" in x for x in el.comparer_prep(self.t / "a", self.t / "b", {"main.L"})))

    def test_seules_les_paires_hors_segments_sont_reprises(self):
        ecrire_cache(self.t / "a")
        r = self.t / "a" / "resultats"
        r.mkdir()
        for n in ("bras_L__thorax__k0__t0", "main_L__radius_L__k0__t0", "bras_L__thorax__affinage__t0"):
            (r / f"{n}.json").write_text("{}", encoding="utf-8")
        specs = {"bras.L / thorax": {"a": "bras.L", "b": "thorax"}, "main.L / radius.L": {"a": "main.L", "b": "radius.L"}}
        paires, liens = el.reprendre_resultats(self.t / "a", self.t / "b", specs, {"main.L"})
        self.assertEqual((paires, liens), (1, 2))
        self.assertEqual(sorted(p.name for p in (self.t / "b" / "resultats").iterdir()),
                         ["bras_L__thorax__affinage__t0.json", "bras_L__thorax__k0__t0.json"])


class NiveauxEssai(unittest.TestCase):
    """FR3DV2-32 : l'essai d'un segment borné à 5 calcule les niveaux 4 ET 5 (emboîtés), pas le seul 5."""

    def setUp(self):
        self.specs = {"bassin / cuisse.L": {"a": "bassin", "b": "cuisse.L"},
                      "cuisse.L / main.L": {"a": "cuisse.L", "b": "main.L"},
                      "bras.L / thorax": {"a": "bras.L", "b": "thorax"}}
        self.plan0 = {c: [0, 1, 2] for c in self.specs}

    def test_tous_les_niveaux_jusqu_a_la_borne(self):
        plan = {"retenues": list(self.specs), "niveau3": ["bassin / cuisse.L"]}
        e = el.niveaux_essai(plan, self.specs, self.plan0, {"cuisse.L": 5})
        self.assertEqual(e, {"bassin / cuisse.L": [4, 5], "cuisse.L / main.L": [3, 4, 5]})

    def test_paire_non_retenue_sans_essai(self):
        plan = {"retenues": ["bassin / cuisse.L"], "niveau3": ["bassin / cuisse.L"]}
        self.assertEqual(el.niveaux_essai(plan, self.specs, self.plan0, {"cuisse.L": 4}), {"bassin / cuisse.L": [4]})


class GardeTranches(unittest.TestCase):
    """FR3DV2-32 : le garde de l'essai vérifie TOUTES les tranches de chaque niveau, pas la seule présence du niveau
    (une tranche suffit à enregistrer un niveau dans `Resultats.niveaux`). Le nombre de tranches attendu est celui du
    lanceur (`taches_niveau`) : max(1, ceil(n / TRANCHE)), numérotées 0..n-1."""

    CLE = "bassin / cuisse.L"

    def setUp(self):
        self.t = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.t, ignore_errors=True)
        # poses nouvelles par niveau (fausses, sans la cinématique) : le niveau 5 a 4 tranches pleines + 1 partielle
        n = {0: 7, 1: 30, 2: el.TRANCHE, 3: el.TRANCHE + 1, 4: 2 * el.TRANCHE, 5: 4 * el.TRANCHE + 1}
        for nom, f in (("poses_nouvelles", lambda ids, ddls, k, q, arts: [{}] * n[k]),
                       ("articulations_du_chemin", lambda cin, ids: {})):
            self.addCleanup(setattr, el.ce, nom, getattr(el.ce, nom))
            setattr(el.ce, nom, f)

        class Cin:
            ddls = {}
        sp = {"a": "bassin", "b": "cuisse.L", "ddl": ["x"]}
        self.taches = el.taches_niveau(Cin(), {"q": {}}, {self.CLE: sp}, {self.CLE: range(6)})

    def ecrire(self, garder=lambda t: True):
        for t in self.taches:
            if garder(t):
                f = self.t / f"{el.nom_fichier(t['cle'])}__k{t['k']}__t{t['tranche']}.json"
                f.write_text("{}", encoding="utf-8")

    def test_nombre_de_tranches_du_lanceur(self):
        par_k = {k: sorted(t["tranche"] for t in self.taches if t["k"] == k) for k in range(6)}
        self.assertEqual(par_k, {0: [0], 1: [0], 2: [0], 3: [0, 1], 4: [0, 1], 5: [0, 1, 2, 3, 4]})

    def test_rouge_niveau_5_avec_ses_seules_tranches_paires(self):
        self.ecrire(lambda t: t["k"] < 5 or t["tranche"] % 2 == 0)
        self.assertEqual(el.tranches_manquantes(self.t, self.taches),
                         [f"{self.CLE} niveau 5 tranche 1", f"{self.CLE} niveau 5 tranche 3"])

    def test_tout_present_rien_ne_manque(self):
        self.ecrire()
        self.assertEqual(el.tranches_manquantes(self.t, self.taches), [])
