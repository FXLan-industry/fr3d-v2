"""FR3DV2-30 : empreinte des paramètres de charnière dans enveloppes.json (fr3d.checks.enveloppes).

L'empreinte se calcule à un seul endroit (`empreinte_charnieres`) ; le contrôle (`controle_empreinte_charnieres`) la
compare à celle du build. Sur le fichier publié, il est en ÉCHEC ATTENDU (FR3DV2-30) jusqu'à la régénération.
"""
import copy
import json
import unittest
from dataclasses import replace
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import enveloppes as ce

RACINE = Path(__file__).resolve().parents[1]


def artefact_tamponne(params=None, surfacique=False) -> dict:
    art = {"segments_surfaciques": {"doigts.L": {}}} if surfacique else {}
    ce.tamponner(art, ce.PRODUCTEUR_VOLUMIQUE, params)
    if surfacique:
        ce.tamponner(art, ce.PRODUCTEUR_SURFACIQUE, params)
    return art


class TestEmpreinte(unittest.TestCase):
    def test_stable(self):
        a, b = ce.empreinte_charnieres(B5.PARAMS), ce.empreinte_charnieres(replace(B5.PARAMS))
        self.assertEqual(a, b)
        self.assertEqual(ce.empreinte_charnieres(), a)   # défaut = B5.PARAMS
        # l'ordre des congés et un rayon nul explicite ne changent pas la joue, donc pas l'empreinte
        p = replace(B5.PARAMS, conges_joues=tuple(reversed(B5.PARAMS.conges_joues)) + (("pouce_mcp", 0.0),))
        self.assertEqual(ce.empreinte_charnieres(p), a)
        # survit à l'aller-retour JSON (ce que le fichier relit)
        self.assertEqual(json.loads(json.dumps(a)), a)

    def test_couvre_tous_les_champs_de_charniere(self):
        e = ce.empreinte_charnieres()
        self.assertEqual(set(e["composantes"]), {"charniere", "conges_joues"})
        self.assertEqual(set(e["composantes"]["charniere"]),
                         {"rayon_axe", "jeu_radial", "jeu_axial", "rayon_tenon", "largeur_tenon", "epaisseur_joue",
                          "depassement_axe", "rayon_pont", "rayon_bec"})
        self.assertEqual(e["composantes"]["conges_joues"],
                         {k: r for k, r in sorted(B5.PARAMS.conges_joues) if r != 0.0})

    def test_chaque_champ_change_l_empreinte(self):
        base = ce.empreinte_charnieres()
        for f in base["composantes"]["charniere"]:
            p = replace(B5.PARAMS, charniere=replace(B5.PARAMS.charniere,
                                                     **{f: getattr(B5.PARAMS.charniere, f) + 0.01}))
            e = ce.empreinte_charnieres(p)
            self.assertNotEqual(e["sha256"]["charniere"], base["sha256"]["charniere"], f)
            self.assertEqual(e["sha256"]["conges_joues"], base["sha256"]["conges_joues"], f)
        c = dict(B5.PARAMS.conges_joues)
        c["index_ipp"] = 0.19
        e = ce.empreinte_charnieres(replace(B5.PARAMS, conges_joues=tuple(sorted(c.items()))))
        self.assertNotEqual(e["sha256"]["conges_joues"], base["sha256"]["conges_joues"])
        self.assertEqual(e["sha256"]["charniere"], base["sha256"]["charniere"])
        self.assertNotEqual(ce.empreinte_charnieres(replace(B5.PARAMS, conges_joues=()))["sha256_total"],
                            base["sha256_total"])


class TestControleMord(unittest.TestCase):
    """Le contrôle regarde vraiment quelque chose : une empreinte juste passe, une empreinte faussée échoue."""

    def test_empreinte_juste_passe(self):
        for surf in (False, True):
            lignes, err = ce.controle_empreinte_charnieres(artefact_tamponne(surfacique=surf))
            self.assertEqual(err, [], surf)

    def test_champ_de_charniere_faux_echoue(self):
        art = artefact_tamponne(replace(B5.PARAMS, charniere=replace(B5.PARAMS.charniere, epaisseur_joue=0.25)))
        _, err = ce.controle_empreinte_charnieres(art)
        self.assertEqual(len(err), 1, err)
        self.assertIn("« charniere »", err[0])
        self.assertIn("charniere.epaisseur_joue : 0.25 (fichier) ≠ 0.2 (build)", err[0])
        self.assertIn("d'autres paramètres de charnière", err[0])
        self.assertIn("le régénérer", err[0])

    def test_conge_faux_echoue(self):
        # le cas réel de FR3DV2-30 : enveloppes calculées sans le congé des joues
        _, err = ce.controle_empreinte_charnieres(artefact_tamponne(replace(B5.PARAMS, conges_joues=())))
        self.assertEqual(len(err), 1, err)
        self.assertIn("« conges_joues »", err[0])
        self.assertIn("conges_joues.index_ipp : absent (fichier) ≠ 0.2 (build)", err[0])

    def test_hash_altere_echoue(self):
        art = artefact_tamponne()
        art["empreintes_charnieres"][ce.PRODUCTEUR_VOLUMIQUE]["sha256"]["charniere"] = "0" * 64
        self.assertTrue(ce.controle_empreinte_charnieres(art)[1])

    def test_sans_empreinte_echoue(self):
        _, err = ce.controle_empreinte_charnieres({})
        self.assertEqual(len(err), 1)
        self.assertIn("aucune empreinte", err[0])

    def test_version_differente_echoue(self):
        art = artefact_tamponne()
        art["empreintes_charnieres"][ce.PRODUCTEUR_VOLUMIQUE]["version"] = 0
        self.assertTrue(ce.controle_empreinte_charnieres(art)[1])

    def test_passe_surfacique_perimee_echoue(self):
        # le volumique est à jour, la passe surfacique a été faite avec d'autres charnières
        art = artefact_tamponne(surfacique=True)
        ce.tamponner(art, ce.PRODUCTEUR_SURFACIQUE, replace(B5.PARAMS, conges_joues=()))
        _, err = ce.controle_empreinte_charnieres(art)
        self.assertEqual(len(err), 1, err)
        self.assertTrue(err[0].startswith(ce.PRODUCTEUR_SURFACIQUE))
        # et une passe surfacique publiée sans empreinte échoue aussi
        del art["empreintes_charnieres"][ce.PRODUCTEUR_SURFACIQUE]
        self.assertTrue(ce.controle_empreinte_charnieres(art)[1])


class TestArtefactPublie(unittest.TestCase):
    def setUp(self):
        self.art = json.loads((RACINE / ce.ARTEFACT).read_text(encoding="utf-8"))

    @unittest.expectedFailure
    def test_enveloppes_json_porte_l_empreinte_du_build(self):
        """ÉCHEC ATTENDU (FR3DV2-30) : enveloppes.json a été calculé avant l'empreinte et sans le congé des joues
        (Parametres.conges_joues). À la régénération, ce test PASSE : retirer `expectedFailure` ici et le marqueur de
        l'étape « FR3DV2-30 — 10 » de build.py (un succès inattendu fait échouer le build)."""
        lignes, err = ce.controle_empreinte_charnieres(self.art)
        self.assertEqual(err, [], "FR3DV2-30 : " + " | ".join(err))


if __name__ == "__main__":
    unittest.main()
