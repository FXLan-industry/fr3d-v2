"""FR3DV2-24, phase 2, § 9.1 — l'étendue des zones de la sous-couche lue dans le cache (`fr3d.checks.zones_sous_couche`).

(1) Sans le cache : l'artefact publié porte les quatre zones de la méthode, leurs paires (relues dans
`zones_de_compression`), la règle non touchée (m = 0,175, seuil 0,35) et un recoupement réussi.
(2) Avec le cache (le dossier que l'artefact déclare) : le recoupement est REFAIT et l'anneau recalculé est égal à
l'artefact. Le cache absent, ces tests se SAUTENT (jamais un faux vert)."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from fr3d.checks import enveloppes as ce
from fr3d.checks import zones_sous_couche as zs

ART = json.loads(zs.ARTEFACT.read_text(encoding="utf-8"))
CACHE = Path(ART["cache"]["dossier"])


class Artefact(unittest.TestCase):
    def test_les_quatre_zones_et_leurs_paires(self):
        self.assertEqual(sorted(ART["zones"]), sorted(zs.ZONES))
        self.assertEqual(sorted(zs.ZONES), ["aine.L", "aisselle.L", "coude.L", "genou.L"])
        for zone, z in ART["zones"].items():
            self.assertEqual(z["paire"], zs.cle_de_zone(zone))
            for lecture in zs.LECTURES:
                self.assertEqual(sorted(z[lecture]["cotes"]), sorted(z["paire"].split(" / ")))

    def test_regle_non_touchee(self):
        self.assertEqual(ART["regle"]["marge_fixe_cm"], ce.REGLE["marge_fixe_cm"])
        self.assertEqual(ART["regle"]["marge_fixe_cm"], 0.175)
        self.assertEqual(ART["regle"]["seuil_cm"], ce.seuil_fixe())
        self.assertEqual(ART["regle"]["seuil_cm"], 0.35)

    def test_recoupement_publie(self):
        r = ART["recoupement"]
        self.assertTrue(r["ok"])
        self.assertTrue(r["gabarit"]["plages_egales"])
        for p in r["paires"].values():
            self.assertTrue(p["poses_evaluees_egales"] and p["temoins_egaux"])

    def test_la_regle_d_etendue_ne_mord_pas_sur_sa_propre_enveloppe(self):
        # s_AB < 2 m exclut un nœud de E_A par construction : 0 nœud de la zone dans l'enveloppe publiée de son côté
        for z in ART["zones"].values():
            for lecture in zs.LECTURES:
                for c in z[lecture]["cotes"].values():
                    self.assertEqual(c["dans_enveloppe_publiee_propre"], 0)

    def test_la_lecture_attribuee_est_incluse_dans_la_litterale(self):
        for z in ART["zones"].values():
            for c in z["litterale"]["cotes"]:
                lit, att = z["litterale"]["cotes"][c], z["attribuee"]["cotes"][c]
                self.assertTrue(ce.de_rle(att["plages"]) <= ce.de_rle(lit["plages"]))
                self.assertEqual(att["noeuds_zone_attribues_a_l_autre_au_repos"], 0)


DECISION = ("FR3DV2-24 § 9.1 bis, décision de Pepper du 13/12/2026 : la lecture PUBLIÉE est la lecture attribuée "
            "(d_B − d_A ≥ 0 à la pose de référence), pour les quatre zones, genou compris ; la lecture littérale reste "
            "dans l'artefact comme DIAGNOSTIC SEULEMENT (diagnostic: true)")


class DecisionDeLecture(unittest.TestCase):
    """Figée ici, écrite en dur : la changer demande une nouvelle décision, pas une retouche du module."""

    def test_la_regle_porte_la_lecture_attribuee(self):
        self.assertEqual(zs.LECTURE_PUBLIEE, "attribuee", DECISION)
        self.assertIn("13/12/2026", zs.DECISION_LECTURE, DECISION)
        self.assertIn("diagnostic seulement", zs.DECISION_LECTURE, DECISION)

    def test_l_artefact_publie_l_attribuee_et_marque_la_litterale_diagnostic(self):
        self.assertEqual(ART["lecture_publiee"], "attribuee", DECISION)
        self.assertEqual(ART["lectures_diagnostic"], ["litterale"], DECISION)
        for zone, z in ART["zones"].items():
            self.assertEqual(z["lecture_publiee"], "attribuee", f"{zone} : {DECISION}")
            self.assertIs(z["attribuee"].get("diagnostic"), False, f"{zone} : {DECISION}")
            self.assertIs(z["litterale"].get("diagnostic"), True, f"{zone} : {DECISION}")

    def test_largeur_minimale_par_niveau_des_zones_etroites(self):
        # contrainte 5 (§ 6) : genou et coude, chaque niveau du cache depuis 2, dans la lecture publiée
        lp = ART["largeur_min_par_niveau"]
        self.assertEqual(sorted(lp), ["coude.L", "genou.L"])
        for zone, zl in lp.items():
            self.assertEqual(zl["lecture"], "attribuee", DECISION)
            kp = ART["zones"][zone]["niveau_publie"]
            self.assertEqual([n["k"] for n in zl["niveaux"]], list(range(2, kp + 1)))
            dernier = zl["niveaux"][-1]
            self.assertEqual(dernier["largeur_min_cm"], ART["zones"][zone]["attribuee"]["anneau"]["largeur_min_cm"])


@unittest.skipUnless((CACHE / "cache.json").is_file(), f"cache du balayage absent ({CACHE})")
class AvecLeCache(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = zs.calculer(CACHE)

    def test_recoupement_refait(self):
        self.assertTrue(self.out["recoupement"]["ok"])
        pub = {k: v for k, v in ART["recoupement"].items() if k != "cuisse_niveau_5"}
        self.assertEqual(self.out["recoupement"], pub)

    def test_anneaux_egaux_a_l_artefact(self):
        self.assertEqual(json.loads(json.dumps(self.out["zones"], ensure_ascii=False)), ART["zones"])

    def test_largeurs_par_niveau_egales_a_l_artefact(self):
        self.assertEqual(json.loads(json.dumps(self.out["largeur_min_par_niveau"], ensure_ascii=False)),
                         ART["largeur_min_par_niveau"])


if __name__ == "__main__":
    unittest.main()
