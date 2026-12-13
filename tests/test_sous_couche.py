"""FR3DV2-24, phase 2 — la règle de la sous-couche (docs/FR3DV2-24-sous-couche.md, `fr3d.checks.sous_couche`).

Trois familles : (1) le document et le code disent la même chose ; (2) les contraintes nommées de Pepper (13/12) sont
RELUES dans la table des dégagements à chaque exécution — si un rang, une valeur ou une nature bouge, un test rougit ;
(3) la règle ne recopie aucune grandeur : elle suit sa source (tests rouges par source décalée)."""
from __future__ import annotations

import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from fr3d.checks import enveloppes as ce
from fr3d.checks import sous_couche as sc

RACINE = Path(__file__).resolve().parents[1]
DOC = (RACINE / "docs/FR3DV2-24-sous-couche.md").read_text(encoding="utf-8")


def _nombre(motif: str) -> float:
    m = re.search(motif, DOC)
    if m is None:
        raise AssertionError(f"motif absent du document : {motif}")
    return float(m.group(1).replace(",", ".").replace("−", "-"))


class DocumentEtCode(unittest.TestCase):
    def test_les_constantes_du_document_sont_celles_de_la_regle(self):
        for motif, v in ((r"`b = h` = ([\d,]+) cm", sc.bande_cm()),
                         (r"`ℓ = h` = ([\d,]+) cm", sc.arete_cm()),
                         (r"`revision2.marge_cm` = ([\d,]+) cm", sc.e_min()),
                         (r"`marge_fixe_cm = ([\d,]+)`", sc.marge()),
                         (r"seuil d'appartenance `2 m = ([\d,]+) cm`", sc.seuil_etendue()),
                         (r"`seuil_carte_cm` = ([\d,]+) cm", sc.seuil_convergence_cm()),
                         (r"g ≥ 2 \(m \+ e_min\) = 2 × \(0,175 \+ 0,21\) = ([\d,]+) cm", sc.jeu_minimal_pour_couvrir()),
                         (r"0,5746 / 2 − 0,175 = \*\*([\d,]+) cm", round(sc.place_par_cote(0.5746), 4))):
            self.assertAlmostEqual(_nombre(motif), v, places=6, msg=motif)

    def test_niveaux_et_mesures(self):
        self.assertIn("**Niveaux : 2 (pas ≤ 6°) puis 3 (pas ≤ 3°)**", DOC)
        self.assertEqual(sc.REGLE_SOUS_COUCHE["niveaux"], (2, 3))
        for m in sc.REGLE_SOUS_COUCHE["mesures"]:
            self.assertIn(f"| {m} |", DOC, m)
        self.assertIn("**0** paire de triangles", DOC)
        self.assertEqual(sc.REGLE_SOUS_COUCHE["auto_intersections_max"], 0)
        self.assertEqual(sc.REGLE_SOUS_COUCHE["poids_bandes"], 1.0)

    def test_les_zones_du_document_sont_celles_du_code(self):
        zones = sc.zones_sous_couche()
        self.assertEqual(len(zones), 8)   # 4 zones × 2 côtés
        attendu = {"aisselle": ("thorax", "bras"), "coude": ("bras", "avant_bras"), "aine": ("bassin", "cuisse"),
                   "genou": ("cuisse", "tibia")}
        for z, (a, b) in attendu.items():
            self.assertIn(f"| {z}", DOC)
            for c in ce.COTES:
                paire = {s.split(".")[0] for s in zones[f"{z}.{c}"]}
                self.assertEqual(paire, {a, b}, f"{z}.{c}")

    def test_une_zone_est_une_paire_voisine_d_une_seule_articulation(self):
        cin = ce.Cinematique(ce.ddl_depuis_artefacts(RACINE))
        for cle, (a, b) in sc.zones_sous_couche().items():
            ids = cin.chemin(a, b)[1]
            arts = {cin.ddls[i]["articulation"] for i in ids}
            z, c = cle.split(".")
            self.assertEqual(arts, {f"{sc.REGLE_SOUS_COUCHE['articulation'][z]}.{c}"}, cle)
            self.assertLessEqual(len(ids), ce.REGLE["dim_max_grille"], cle)   # grille (§ 3.2), pas R_d

    def test_rouge_une_zone_a_plusieurs_paires_est_refusee(self):
        faux = dict(ce.zones_de_compression())
        faux["coude.L"] = ([("bras.L", "avant_bras.L"), ("bras.L", "radius.L")], None)
        with mock.patch.object(ce, "zones_de_compression", return_value=faux):
            with self.assertRaises(ValueError):
                sc.zones_sous_couche()


class ContraintesRelues(unittest.TestCase):
    """§ 6 : chaque chiffre de Pepper, relu dans la table au rang de la vue."""

    def test_la_table_a_338_entrees(self):
        self.assertEqual(len(sc.vue_rangee()), 338)
        self.assertIn("338 entrées", DOC)

    def test_contrainte_1(self):
        c1 = {j["cote"] if j["cote"] != "centre" else j["mouvement"]: j for j in sc.contrainte_1()}
        self.assertEqual(set(c1), {"inclinaison_droite", "inclinaison_gauche"})
        d, g = c1["inclinaison_droite"], c1["inclinaison_gauche"]
        self.assertEqual((d["rang"], g["rang"]), (61, 62))       # 61 = droite (.R), 62 = gauche (.L), dit au § 6
        for j in (d, g):
            self.assertEqual(j["cm"], 0.5746)
            self.assertEqual(j["nature"], "locale")
        self.assertTrue(d["paire"].endswith(".R") and g["paire"].endswith(".L"))
        self.assertIn("**rang 61 = côté droit**", DOC)
        self.assertIn("**rang\n62 = côté gauche**", DOC)

    def test_contrainte_2_bis_les_quatre_plus_serres(self):
        jeux = sc.jeux_cuisse_provisoire()
        self.assertEqual(len(jeux), 40)
        self.assertIn("**40 entrées**", DOC)
        quatre = [(j["rang"], j["cm"], j["paire"].split(" / ")[0].rsplit(".", 1)[0].replace("FR2_sq_main_", ""))
                  for j in jeux[:8]]
        self.assertEqual(quatre, [(1, -1.0, "majeur_bout"), (2, -1.0, "majeur_bout"),
                                  (5, 0.123, "annulaire_bout"), (6, 0.123, "annulaire_bout"),
                                  (55, 0.5344, "index_bout"), (56, 0.5344, "index_bout"),
                                  (61, 0.5746, "paume_thenar"), (62, 0.5746, "paume_thenar")])
        suivant = jeux[8]
        self.assertEqual((suivant["rang"], suivant["cm"]), (83, 0.9104))
        self.assertTrue(all(j["cm"] >= 0.9104 for j in jeux[8:]))
        for ligne in ("| 1-2 | **contact**", "| 5-6 | **0,123 cm**", "| 55-56 | **0,5344 cm**", "| 61-62 | **0,5746 cm**",
                      "**0,9104 cm ou plus**"):
            self.assertIn(ligne, DOC)

    def test_jeux_internes_main_hors_perimetre(self):
        internes = sc.jeux_internes_main()
        valeurs = sorted({j["cm"] for j in internes})
        self.assertEqual(valeurs, [0.03, 0.1562, 0.1671, 0.1995])    # la série continue à 0,1995 (IPP du majeur), dit
        rangs_1995 = [j["rang"] for j in internes if j["cm"] == 0.1995]
        self.assertEqual(rangs_1995, [23, 24])
        self.assertIn("**0,1995 cm**\n(rangs 23-24)", DOC)

    def test_aucune_sous_couche_ne_couvre_les_jeux_de_la_cuisse_d13(self):
        """§ 7 : arithmétique de constantes — aucun des quatre jeux nommés ne laisse e_min d'un côté."""
        for j in sc.jeux_cuisse_provisoire()[:8]:
            self.assertFalse(sc.sous_couche_possible(j["cm"]), j)
        self.assertTrue(sc.sous_couche_possible(sc.jeu_minimal_pour_couvrir()))
        self.assertFalse(sc.sous_couche_possible(sc.jeu_minimal_pour_couvrir() - 1e-4))


class RienN_estRecopie(unittest.TestCase):
    """La règle suit ses sources : décaler une source décale la règle (sinon elle aurait recopié une valeur)."""

    def test_rouge_e_min_suit_l_artefact_de_fr3dv2_30(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            (tmp / "fr3d/articulations").mkdir(parents=True)
            art = json.loads((RACINE / sc.ARTEFACT_SECTIONS).read_text(encoding="utf-8"))
            art["revision2"]["marge_cm"] = 0.16
            (tmp / sc.ARTEFACT_SECTIONS).write_text(json.dumps(art), encoding="utf-8")
            self.assertEqual(sc.e_min(tmp), 0.16)
            self.assertAlmostEqual(sc.jeu_minimal_pour_couvrir(tmp), 2 * (0.175 + 0.16))
        finally:
            shutil.rmtree(tmp)

    def test_rouge_marge_et_pas_suivent_la_regle_des_enveloppes(self):
        with mock.patch.dict(ce.REGLE, {"marge_fixe_cm": 0.2, "h_cm": 0.25, "seuil_carte_cm": 0.3}):
            self.assertEqual(sc.marge(), 0.2)
            self.assertEqual(sc.seuil_etendue(), 0.4)
            self.assertEqual(sc.bande_cm(), 0.25)
            self.assertEqual(sc.arete_cm(), 0.25)
            self.assertEqual(sc.seuil_convergence_cm(), 0.3)

    def test_rouge_un_rang_qui_bouge_se_voit(self):
        """Une entrée plus serrée ajoutée avant paume_thenar décale son rang : la contrainte 1 rougirait."""
        table = json.loads((RACINE / sc.ARTEFACT_DEGAGEMENTS).read_text(encoding="utf-8"))
        e = next(iter(next(iter(next(iter(table["table"]["A1_lombaire"].values())).values())).values()))
        ajout = dict(e, paire="FR2_sq_x.L / FR2_sq_y.L", cm=0.01, mouvement="zz_essai")
        table["table"]["A1_lombaire"]["centre"]["zz_essai"] = {ajout["paire"]: ajout}
        tmp = Path(tempfile.mkdtemp())
        try:
            (tmp / "fr3d/articulations").mkdir(parents=True)
            (tmp / sc.ARTEFACT_DEGAGEMENTS).write_text(json.dumps(table), encoding="utf-8")
            rangs = sorted(j["rang"] for j in sc.contrainte_1(tmp))
            self.assertEqual(rangs, [62, 63])
        finally:
            shutil.rmtree(tmp)

    def test_cette_passe_n_ecrit_aucun_artefact(self):
        """Contrainte 4 : pas d'artefact de sous-couche tant que le calcul n'est pas fait (il portera parametres.B5)."""
        self.assertFalse((RACINE / "fr3d/articulations/sous_couche.json").exists())


if __name__ == "__main__":
    unittest.main()
