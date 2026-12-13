"""FR3DV2-37 — les témoins des contraintes 1 et 2 bis et les poses de la table confrontés aux quatre zones
(`fr3d.checks.temoins_dans_zones`, § 9.2 de docs/FR3DV2-24-sous-couche.md).

(1) LA RÈGLE, figée : un témoin dans une zone met son entrée dans M6 au verdict ; un témoin dehors ne l'y met pas ;
    un témoin sans position l'y met (prudence). Vérifiée sur des cas écrits en dur ET sur chaque témoin de l'artefact.
(2) Sans le cache : l'artefact porte la lecture publiée, la règle non touchée, un recoupement réussi, le périmètre
    nommé complet, et des poses de la passe qui ne font bouger que J.
(3) Avec le cache (le dossier que l'artefact déclare) : tout est refait et doit être égal à l'artefact ; le cache
    absent, ces tests se SAUTENT (jamais un faux vert)."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from fr3d.checks import enveloppes as ce
from fr3d.checks import temoins_dans_zones as tz
from fr3d.checks import zones_sous_couche as zsc

ART = json.loads(tz.ARTEFACT.read_text(encoding="utf-8"))
CACHE = Path(ART["cache"]["dossier"])
TABLE = json.loads(tz.TABLE.read_text(encoding="utf-8"))


def tous_les_temoins(art):
    for n in art["temoins_nommes"].values():
        yield n["temoins"], n["m6_au_verdict"]
    for z in art["poses_par_zone"].values():
        for p in z["poses"]:
            for e in p["entrees"]:
                yield e["temoins_sur_A_ou_B"], e["m6_au_verdict"]
        for e in z["entrees_exclues"]:
            yield e["temoins_sur_A_ou_B"], e["m6_au_verdict"]


class RegleM6(unittest.TestCase):
    """La règle de ce ticket, écrite en dur : la changer demande une décision, pas une retouche du module."""

    def test_dedans_implique_m6(self):
        self.assertTrue(tz.m6_au_verdict({"dans_la_zone": True}))
        self.assertTrue(tz.entree_au_verdict([{"dans_la_zone": False}, {"dans_la_zone": True}]))

    def test_dehors_n_y_est_pas(self):
        self.assertFalse(tz.m6_au_verdict({"dans_la_zone": False}))
        self.assertFalse(tz.entree_au_verdict([{"dans_la_zone": False}, {"dans_la_zone": False}]))

    def test_sans_position_y_est_par_prudence(self):
        self.assertTrue(tz.m6_au_verdict({"dans_la_zone": None}))

    def test_chaque_entree_de_l_artefact_suit_la_regle(self):
        n = 0
        for temoins, m6 in tous_les_temoins(ART):
            self.assertEqual(m6, any(t["dans_la_zone"] is not False for t in temoins))
            n += 1
        self.assertGreater(n, 0)

    def test_marge_signee_coherente(self):
        # positif dedans, négatif dehors (dans la zone de chaque témoin qui a une peau au-dessus)
        for temoins, _ in tous_les_temoins(ART):
            for t in temoins:
                for r in (t.get("par_zone") or {}).values():
                    if "dans_la_zone_le_long_de_la_normale" not in r:
                        continue
                    for x, d in ((r, r["dans_la_zone_le_long_de_la_normale"]),
                                 (r["variante_peau_la_plus_proche"], r["variante_peau_la_plus_proche"]["dans_la_zone"])):
                        if d:
                            self.assertGreater(x["marge_signee_cm"], 0)
                        else:
                            self.assertLess(x["marge_signee_cm"], 0)
                            self.assertEqual(x["distance_a_la_zone_cm"], -x["marge_signee_cm"])
                    # prudence : dedans si l'une des deux lectures l'est
                    self.assertEqual(r["dans_la_zone"], r["dans_la_zone_le_long_de_la_normale"]
                                     or r["variante_peau_la_plus_proche"]["dans_la_zone"])


class Artefact(unittest.TestCase):
    def test_lecture_et_regle_non_touchees(self):
        self.assertEqual(ART["lecture"], "attribuee")
        self.assertEqual(ART["lecture"], zsc.LECTURE_PUBLIEE)
        self.assertEqual(ART["regle"]["marge_fixe_cm"], 0.175)
        self.assertEqual(ART["regle"]["marge_fixe_cm"], ce.REGLE["marge_fixe_cm"])
        self.assertEqual(ART["regle"]["seuil_cm"], ce.seuil_fixe())

    def test_recoupements_reussis(self):
        self.assertTrue(ART["recoupement"]["ok"])
        self.assertTrue(ART["recoupement"]["cuisse_niveau_5"]["egal"])
        self.assertEqual(ART["recoupement"]["cuisse_niveau_5"]["noeuds_publies"], 6365)
        self.assertTrue(ART["recoupement_zones"]["ok"])
        self.assertTrue(all(z["plages_egales"] for z in ART["recoupement_zones"]["zones"].values()))

    def test_perimetre_nomme_relu_dans_la_table(self):
        jeux = {"contrainte_1/paume_thenar": 0.5746, "contrainte_2bis/majeur_bout": -1.0,
                "contrainte_2bis/annulaire_bout": 0.123, "contrainte_2bis/index_bout": 0.5344,
                "contrainte_2bis/paume_thenar": 0.5746}
        self.assertEqual(sorted(ART["temoins_nommes"]), sorted(jeux))
        for nom, cm in jeux.items():
            m, c, mv, p = tz.NOMMES[nom]
            self.assertEqual(TABLE["table"][m][c][mv][p]["cm"], cm, nom)
            self.assertEqual(ART["temoins_nommes"][nom]["jeu_cm"], cm, nom)

    def test_poses_de_la_passe_position_relative_ne_depend_que_de_J(self):
        for zone, z in ART["poses_par_zone"].items():
            for p in z["poses"]:
                self.assertTrue(set(p["q"]) & set(z["ddl_J"]), zone)
                self.assertLessEqual(set(p["q"]) & set(z["ddl_chemin"]), set(z["ddl_J"]), zone)
                self.assertTrue(tz.position_relative_ne_depend_que_de_J(p["q"], z["ddl_chemin"], z["ddl_J"]))
                for e in p["entrees"]:
                    sites = {t["site"] for t in e["temoins_sur_A_ou_B"]}
                    self.assertTrue(sites & set(z["paire"].split(" / ")), e["entree"])

    def test_temoins_dedans_hors_de_la_passe_publies(self):
        # un témoin dans une zone dont la pose ne fait pas bouger que J : M6 au verdict par la règle, pose absente de la
        # passe (§ 4) — publié en tête pour décision, et chaque élément de la liste l'est vraiment
        exclues = {(zn, e["entree"]): e for zn, z in ART["poses_par_zone"].items() for e in z["entrees_exclues"]}
        for x in ART["temoins_dedans_hors_passe"]:
            e = exclues[(x["zone"], x["entree"])]
            self.assertTrue(any(t["dans_la_zone"] for t in e["temoins_sur_A_ou_B"]), x)
            self.assertTrue(e["m6_au_verdict"], x)
        n = sum(1 for (zn, _), e in exclues.items() if any(t["dans_la_zone"] for t in e["temoins_sur_A_ou_B"]))
        self.assertEqual(n, len(ART["temoins_dedans_hors_passe"]))

    def test_poses_distinctes_des_quatre_poseurs(self):
        # recoupement de la table (deux côtés) : B2 70 entrées -> 14 poses, B3 24 -> 6, C1 22 -> 12, C2 6 -> 4
        for mod, (n, k) in {"B2_epaule": (70, 14), "B3_coude": (24, 6), "C1_hanche": (22, 12),
                            "C2_genou": (6, 4)}.items():
            es = [(c, e) for m, c, mv, p, e in tz.entrees(TABLE) if m == mod]
            self.assertEqual(len(es), n, mod)
            self.assertEqual(len({(c, json.dumps(e["pose"], sort_keys=True)) for c, e in es}), k, mod)

    def test_lecture_des_poses_c1_c2(self):
        ddls = ce.ddl_depuis_artefacts(tz.RACINE)
        self.assertEqual(tz.pose_q("C2_genou", "L", {"pose": {"genou": 141.0}}, ddls), {"C2.L.flexion": 141.0})
        self.assertEqual(tz.pose_q("C1_hanche", "L", {"pose": {"hanche": [["extension", 20.625]]}}, ddls),
                         {"C1.L.flexion": -20.625})
        self.assertEqual(tz.pose_q("C1_hanche", "L", {"pose": {"genou": 90.0, "hanche": [["rotation_interne", 35.906]]}},
                                   ddls), {"C1.L.rotation": 35.906, "C2.L.flexion": 90.0})


DECISION_2 = ("FR3DV2-37, décision 2 de Pepper (13/12/2026) : la condition est « la position relative des deux "
              "segments ne dépend que de J », pas « la pose ne fait bouger que J » ; une exclusion ne se justifie que "
              "par la géométrie, jamais par la difficulté")


class PositionRelative(unittest.TestCase):
    """Décision 2, figée sur la cinématique réelle (aucune valeur recopiée)."""

    @classmethod
    def setUpClass(cls):
        cls.cin = ce.Cinematique(ce.ddl_depuis_artefacts(tz.RACINE))

    def regle(self, a, b, arts, q):
        chemin = self.cin.chemin(a, b)[1]
        return tz.position_relative_ne_depend_que_de_J(q, chemin, ce.ddl_de_paire(self.cin, a, b, arts))

    def test_un_ddl_hors_du_chemin_n_exclut_pas(self):
        # rotation d'épaule coude à 90° : le coude n'est pas sur le chemin thorax–bras, T_AB ne dépend que de B2
        q = {"B2.L.rotation": -91.969, "B3.L.flexion": 90.0}
        self.assertTrue(self.regle("thorax", "bras.L", None, q), DECISION_2)
        self.assertTrue(self.regle("thorax", "bras.L", None, {"B2.L.rotation": 61.969, "B3.L.flexion": 90.0}),
                        DECISION_2)

    def test_un_ddl_du_chemin_hors_de_J_exclut(self):
        # bras contre bassin (zone bras_hanche, J = A1) : B2 est sur le chemin main–bassin et n'est pas J
        self.assertTrue(self.regle("main.L", "bassin", ("A1",), {"A1.flexion": 10.0}))
        self.assertFalse(self.regle("main.L", "bassin", ("A1",), {"A1.flexion": 10.0, "B2.L.flexion": 30.0}),
                         DECISION_2)

    def test_J_non_actionne_ou_pose_hors_modele_exclut(self):
        self.assertFalse(self.regle("thorax", "bras.L", None, {"B3.L.flexion": 90.0}))
        self.assertFalse(self.regle("thorax", "bras.L", None, {}))
        self.assertFalse(tz.position_relative_ne_depend_que_de_J(None, ["B2.L.flexion"], ["B2.L.flexion"]))

    def test_la_regle_porte_la_decision(self):
        self.assertIn("position relative des deux segments ne dépend que de J", tz.DECISION_POSITION_RELATIVE)
        self.assertIn("13/12/2026", tz.DECISION_POSITION_RELATIVE)
        self.assertEqual(ART["regle"]["decision_position_relative"], tz.DECISION_POSITION_RELATIVE)

    def test_les_rotations_d_epaule_a_90_entrent_dans_l_aisselle(self):
        z = ART["poses_par_zone"]["aisselle.L"]
        jeux = {e["entree"]: e["jeu_cm"] for p in z["poses"] for e in p["entrees"]}
        self.assertEqual(jeux["B2_epaule/L/rotation_externe/D13_upper_arm.L / D13_chest"], 0.4228, DECISION_2)
        self.assertEqual(jeux["B2_epaule/L/rotation_interne/D13_upper_arm.L / D13_chest"], 0.4236, DECISION_2)
        self.assertEqual(min(jeux.values()), 0.4228)   # les plus serrés de la zone
        self.assertFalse([e for e in z["entrees_exclues"] if e["module"] == "B2_epaule"
                          and "D13_upper_arm.L / D13_chest" in e["entree"]], DECISION_2)


DECISION_1 = ("FR3DV2-37, décision 1 de Pepper (13/12/2026) : majeur_bout reste dans la passe ; témoin à mesurer, "
              "statut « estime » visible dans l'artefact et au verdict jusqu'à la mesure ; préalable : B5 posé dans la "
              "scène (garde d'empreinte) ; porte : dedans confirmé -> arrêt sur l'aine, retour vers Pepper")


class TemoinsAMesurer(unittest.TestCase):
    def test_majeur_bout_est_a_mesurer_avec_son_chiffre_estime(self):
        x = {t["temoin"]: t for t in ART["temoins_a_mesurer"]}
        self.assertEqual(sorted(x), ["contrainte_2bis/majeur_bout"], DECISION_1)
        m = x["contrainte_2bis/majeur_bout"]
        self.assertEqual((m["statut"], m["zone"], m["phase"]), ("estime", "aine.L", "aine"), DECISION_1)
        n, p = m["chiffre_actuel"]["le_long_de_la_normale"], m["chiffre_actuel"]["peau_la_plus_proche"]
        self.assertEqual((n["dans_la_zone"], n["marge_signee_cm"], n["secteur"]["secteur"]), (True, 1.239, 12))
        self.assertEqual((p["dans_la_zone"], p["marge_signee_cm"]), (False, -4.848))
        self.assertEqual(m["poses"]["module"], "B5_main")

    def test_prealable_B5_et_porte(self):
        m = ART["temoins_a_mesurer"][0]
        for mot in ("B5", "garde d'empreinte", "FR3DV2-31", "parametres.B5"):
            self.assertIn(mot, m["prealable"], DECISION_1)
        self.assertIn("s'arrête", m["porte"], DECISION_1)
        self.assertIn("aucun élargissement", m["porte"], DECISION_1)
        hg = ART["poses_par_zone"]["aine.L"]["poses_hors_grille"]
        self.assertEqual([(h["temoin"], h["statut"]) for h in hg], [("contrainte_2bis/majeur_bout", "estime")])

    def test_le_statut_estime_est_visible_au_verdict(self):
        v = [x for x in ART["verdict_m6"] if x.get("temoin") == "contrainte_2bis/majeur_bout"]
        self.assertEqual([x["statut"] for x in v], ["estime"], DECISION_1)
        self.assertEqual(ART["temoins_nommes"]["contrainte_2bis/majeur_bout"]["statut"], "estime", DECISION_1)

    def test_les_dehors_ne_sont_pas_a_mesurer_ni_au_verdict(self):
        for nom in ("contrainte_1/paume_thenar", "contrainte_2bis/index_bout", "contrainte_2bis/annulaire_bout"):
            self.assertFalse(ART["temoins_nommes"][nom]["m6_au_verdict"], nom)
            self.assertFalse([x for x in ART["verdict_m6"] if x.get("temoin") == nom], nom)


@unittest.skipUnless((CACHE / "cache.json").is_file(), f"cache du balayage absent ({CACHE})")
class AvecLeCache(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = json.loads(json.dumps(tz.calculer(CACHE), ensure_ascii=False))

    def test_egal_a_l_artefact(self):
        self.assertEqual(self.out, ART)


if __name__ == "__main__":
    unittest.main()
