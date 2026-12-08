"""FR3DV2-26 — contrôle 9 (enveloppes surfaciques de main.L et des doigts) : un vert, et un rouge par vérification."""
import copy
import unittest

from fr3d.checks import enveloppes as ce


def pas_(lmax, p99, bouge=0):
    return {"pas": "x", "l_variation_max_cm": lmax, "champ_p99_cm": p99, "champ_max_cm": p99,
            "noeuds_suivis": 10, "volume_ecart_relatif": 0.0, "echantillons_qui_bougent": bouge}


def seg_jouet(nom, convergé=True):
    e = {"pas_peau_cm": ce.REGLE_SURFACE["pas_peau_cm"][nom], "pas_radial_cm": 0.05, "marge_cm": ce.marge(),
         "seuil_cm": ce.seuil_fixe(), "echantillons": 3, "niveau_retenu": 2,
         "convergence": [pas_(0.1, 0.01), pas_(0.0, 0.0)], "statut": "convergé", "prudence_appliquee": "aucune",
         "poches": [], "poses_hors_balayage": {"entrees": []}, "classement_table": [],
         "peau": {"l_cm": [0.5, 0.3, 0.2], "l_dernier_cm": [0.5, 0.3, 0.2], "l_avant_table_cm": [0.5, 0.3, 0.2]}}
    if not convergé:
        e.update({"niveau_retenu": 3, "convergence": [pas_(0.6, 0.01, 1), pas_(0.4, 0.02, 1)],
                  "statut": ce.STATUT_NON_CONVERGE, "prudence_appliquee": ce.PRUDENCE_POCHES,
                  "poches": [{"echantillon": 1, "l_precedent_cm": 0.7, "l_dernier_cm": 0.3, "statut": ce.POCHE_PRUDENCE,
                              "noeuds": 6}]})
        e["peau"]["l_cm"] = [0.5, 0.0, 0.2]
    return e


def art_jouet(convergé=True):
    return {"segments_surfaciques": {"doigts.L": seg_jouet("doigts.L", convergé), "main.L": seg_jouet("main.L")}}


class ControleSurfacique(unittest.TestCase):
    def vert(self, art):
        _, err = ce.controle_surfacique(art)
        self.assertEqual(err, [])

    def rouge(self, art, motif):
        _, err = ce.controle_surfacique(art)
        self.assertTrue(any(motif in e for e in err), err)

    def test_vert_convergé_et_poches(self):
        self.vert(art_jouet())
        self.vert(art_jouet(convergé=False))

    def test_regle(self):
        self.assertEqual(ce.REGLE_SURFACE["pas_peau_cm"], {"main.L": 0.5, "doigts.L": 0.1})
        self.assertAlmostEqual(ce.seuil_fixe(), 0.35)

    def test_rouge_segment_absent(self):
        a = art_jouet()
        del a["segments_surfaciques"]["main.L"]
        self.rouge(a, "main.L : enveloppe surfacique absente")

    def test_arret_justifie_vert_sinon_rouge(self):
        a = art_jouet()
        del a["segments_surfaciques"]["main.L"]
        a["segments"] = {"main.L": {"statut": "reporté"}}
        arr = {"arretes": {"main.L": {"pas_qui_arretent": [{"pas": "1 -> 2", "volume_ecart_relatif": -1.0,
                                                             "l_variation_max_cm": 1.0, "champ_p99_cm": 1.0}]}}}
        lignes, err = ce.controle_surfacique(a, arr)
        self.assertEqual(err, [])
        self.assertTrue(any("ARRÊTÉ" in x for x in lignes))
        arr["arretes"]["main.L"]["pas_qui_arretent"][0]["volume_ecart_relatif"] = 0.005   # sous 1 % : pas un arrêt
        self.rouge(a, "sans arrêt justifié")
        arr["arretes"]["main.L"]["pas_qui_arretent"][0]["volume_ecart_relatif"] = -1.0
        a["segments"]["main.L"]["statut"] = "convergé"
        _, err = ce.controle_surfacique(a, arr)
        self.assertTrue(any("publié en volumique" in x for x in err), err)

    def test_rouge_pas(self):
        a = art_jouet()
        a["segments_surfaciques"]["doigts.L"]["pas_peau_cm"] = 0.5
        self.rouge(a, "≠ règle")

    def test_rouge_seuil(self):
        a = art_jouet()
        a["segments_surfaciques"]["doigts.L"]["seuil_cm"] = 0.5
        self.rouge(a, "seuil fixe")

    def test_rouge_statut_menteur(self):
        a = art_jouet(convergé=False)
        a["segments_surfaciques"]["doigts.L"]["statut"] = "convergé"
        self.rouge(a, "la règle donne")

    def test_rouge_champ_instable(self):
        a = art_jouet(convergé=False)
        a["segments_surfaciques"]["doigts.L"]["convergence"][1]["champ_p99_cm"] = 0.3
        self.rouge(a, "champ instable")

    def test_rouge_poche_gardee(self):
        a = art_jouet(convergé=False)
        a["segments_surfaciques"]["doigts.L"]["peau"]["l_cm"][1] = 0.3
        self.rouge(a, "gardée")

    def test_rouge_poche_statut(self):
        a = art_jouet(convergé=False)
        a["segments_surfaciques"]["doigts.L"]["poches"][0]["statut"] = ce.POCHE_CONTACT
        self.rouge(a, "statut")

    def test_rouge_poches_manquantes(self):
        a = art_jouet(convergé=False)
        a["segments_surfaciques"]["doigts.L"]["convergence"][1]["echantillons_qui_bougent"] = 2
        self.rouge(a, "échantillons qui bougent")

    def test_rouge_prudence_tue(self):
        a = art_jouet(convergé=False)
        a["segments_surfaciques"]["doigts.L"]["prudence_appliquee"] = "aucune"
        self.rouge(a, "prudence")

    def test_rouge_noeud_table_incoherent(self):
        a = art_jouet()
        e = a["segments_surfaciques"]["doigts.L"]
        e["poses_hors_balayage"]["entrees"] = [{"entree": "x", "statut": ce.POCHE_TABLE, "noeuds": [[0, 2]]}]
        e["prudence_appliquee"] = ce.PRUDENCE_TABLE
        self.rouge(copy.deepcopy(a), "hors de ]ℓ publié")
        e["peau"]["l_cm"][0] = 0.05     # rang 0,10 cm retiré : ℓ publié 0,05, ℓ d'avant 0,5 -> cohérent
        self.vert(a)

    def test_rouge_cas0_qui_retire(self):
        a = art_jouet()
        a["segments_surfaciques"]["main.L"]["classement_table"] = [{"entree": "y", "cas": 0, "noeuds_retires": 3}]
        self.rouge(a, "cas 0 qui retire")


if __name__ == "__main__":
    unittest.main()
