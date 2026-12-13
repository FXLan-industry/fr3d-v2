"""FR3DV2-31 — la garde : chaque scène qui monte B5 enregistre les paramètres de B5. Un test par scène, chacun rouge
sans le correctif (l'artefact rejoué passe ; un seul paramètre de B5 décalé d'un cran échoue, avec son nom).

Les quatre scènes qui montent B5 (`scene_colonne_cou`, `scene_jambes`, `scene_orteils`, `scene_epaule_poignet`) et
l'inventaire complet sont dans `fr3d.checks.empreinte_b5` (`SCENES`, `AUTREMENT_COUVERTS`). `mesures_b5.json` est
couvert par `fr3d.checks.main.parametres_scene`, `enveloppes.json` par FR3DV2-30.
"""
import copy
import json
import unittest
from pathlib import Path

from fr3d.checks import colonne as cc
from fr3d.checks import empreinte_b5 as eb
from fr3d.checks import epaule as ce
from fr3d.checks import jambe as cj
from fr3d.checks import main as cm

RACINE = Path(__file__).resolve().parents[1]
CRAN = 1e-4          # un cran : le dernier chiffre écrit dans mesures_b5.json
ARTEFACT_C4 = "fr3d/articulations/mesures_c4.json"


def artefact(chemin: str) -> dict:
    return json.loads((RACINE / chemin).read_text(encoding="utf-8"))


def rejoue(chemin: str, parametres: dict) -> dict:
    """L'artefact tel qu'un rejeu de la scène le laisserait : ses mesures d'aujourd'hui, ses paramètres d'aujourd'hui."""
    art = artefact(chemin)
    art["parametres"] = copy.deepcopy(parametres)
    return art


class TestEmpreinte(unittest.TestCase):
    """L'empreinte est celle de mesures_b5.json, à l'identique : une seule sérialisation dans le dépôt."""

    def test_empreinte_identique_a_mesures_b5(self):
        self.assertEqual(eb.empreinte_b5(), artefact(cm.ARTEFACT)["parametres"]["B5"])

    def test_parametres_scene_des_mains_la_reutilise(self):
        self.assertEqual(cm.parametres_scene()["B5"], eb.empreinte_b5())

    def test_pas_d_horodatage(self):
        """Une empreinte stable : deux appels donnent le même dictionnaire, aucune date."""
        self.assertEqual(eb.empreinte_b5(), eb.empreinte_b5())


class TestSceneColonneCou(unittest.TestCase):
    """mesures_a1_a4.json — fr3d/blender/scene_colonne_cou.py (A1, A4, jambes, et B5 par `elements_b5`)."""

    def test_artefact_rejoue_passe(self):
        self.assertEqual(eb.controle_empreinte(rejoue(cc.ARTEFACT, cc.parametres_scene()), cc.ARTEFACT), ([], []))

    def test_un_parametre_b5_decale_echoue_avec_son_nom(self):
        art = rejoue(cc.ARTEFACT, cc.parametres_scene())
        art["parametres"]["B5"]["longueur_main"] += CRAN
        lignes, err = eb.controle_empreinte(art, cc.ARTEFACT)
        self.assertEqual(lignes, [])
        self.assertEqual(len(err), 1, err)
        self.assertIn("longueur_main", err[0])
        self.assertIn(cc.ARTEFACT, err[0])
        self.assertIn("fr3d/blender/scene_colonne_cou.py", err[0])
        self.assertIn("périmé", err[0])

    def test_un_champ_imbrique_est_nomme(self):
        art = rejoue(cc.ARTEFACT, cc.parametres_scene())
        art["parametres"]["B5"]["charniere"]["rayon_axe"] += CRAN
        _, err = eb.controle_empreinte(art, cc.ARTEFACT)
        self.assertEqual(len(err), 1, err)
        self.assertIn("charniere.rayon_axe", err[0])

    def test_artefact_actuel_porte_l_empreinte_du_build(self):
        """FR3DV2-24 : l'artefact versionné a été rejoué ; il porte l'empreinte B5 du build, sans dérogation."""
        self.assertIn("B5", artefact(cc.ARTEFACT)["parametres"])
        self.assertEqual(eb.controle_empreinte(artefact(cc.ARTEFACT), cc.ARTEFACT), ([], []))

    def test_artefact_actuel_sans_empreinte_echoue_franchement(self):
        """Table vidée : si l'artefact reperdait son empreinte, ce serait une erreur, plus un échec attendu."""
        art = artefact(cc.ARTEFACT)
        art["parametres"] = eb.sans_b5(art["parametres"])
        lignes, err = eb.controle_empreinte(art, cc.ARTEFACT)
        self.assertEqual(lignes, [])
        self.assertEqual(len(err), 1, err)
        self.assertIn("pas d'empreinte B5", err[0])


class TestSceneJambes(unittest.TestCase):
    """mesures_c1_c3.json — fr3d/blender/scene_jambes.py (C1 à C4, et B5 par `elements_b5`)."""

    def test_artefact_rejoue_passe(self):
        self.assertEqual(eb.controle_empreinte(rejoue(cj.ARTEFACT, cj.parametres_scene()), cj.ARTEFACT), ([], []))

    def test_un_parametre_b5_decale_echoue_avec_son_nom(self):
        art = rejoue(cj.ARTEFACT, cj.parametres_scene())
        art["parametres"]["B5"]["charniere"]["jeu_radial"] += CRAN
        lignes, err = eb.controle_empreinte(art, cj.ARTEFACT)
        self.assertEqual(lignes, [])
        self.assertEqual(len(err), 1, err)
        self.assertIn("charniere.jeu_radial", err[0])
        self.assertIn(cj.ARTEFACT, err[0])
        self.assertIn("fr3d/blender/scene_jambes.py", err[0])

    def test_artefact_actuel_porte_l_empreinte_du_build(self):
        """FR3DV2-24 : l'artefact versionné a été rejoué ; il porte l'empreinte B5 du build, sans dérogation."""
        self.assertIn("B5", artefact(cj.ARTEFACT)["parametres"])
        self.assertEqual(eb.controle_empreinte(artefact(cj.ARTEFACT), cj.ARTEFACT), ([], []))

    def test_artefact_actuel_sans_empreinte_echoue_franchement(self):
        """Table vidée : si l'artefact reperdait son empreinte, ce serait une erreur, plus un échec attendu."""
        art = artefact(cj.ARTEFACT)
        art["parametres"] = eb.sans_b5(art["parametres"])
        lignes, err = eb.controle_empreinte(art, cj.ARTEFACT)
        self.assertEqual(lignes, [])
        self.assertEqual(len(err), 1, err)
        self.assertIn("pas d'empreinte B5", err[0])


class TestSceneOrteils(unittest.TestCase):
    """mesures_c4.json — fr3d/blender/scene_orteils.py (C4, et B5 par `elements_b5`)."""

    def test_artefact_rejoue_passe(self):
        self.assertEqual(eb.controle_empreinte(rejoue(ARTEFACT_C4, cj.parametres_scene()), ARTEFACT_C4), ([], []))

    def test_un_parametre_b5_decale_echoue_avec_son_nom(self):
        art = rejoue(ARTEFACT_C4, cj.parametres_scene())
        art["parametres"]["B5"]["cmc"] = [art["parametres"]["B5"]["cmc"][0] + CRAN,
                                          art["parametres"]["B5"]["cmc"][1], art["parametres"]["B5"]["cmc"][2]]
        lignes, err = eb.controle_empreinte(art, ARTEFACT_C4)
        self.assertEqual(lignes, [])
        self.assertEqual(len(err), 1, err)
        self.assertIn("cmc.0", err[0])
        self.assertIn(ARTEFACT_C4, err[0])
        self.assertIn("fr3d/blender/scene_orteils.py", err[0])

    def test_artefact_actuel_porte_l_empreinte_du_build(self):
        """FR3DV2-24 : l'artefact versionné a été rejoué ; il porte l'empreinte B5 du build, sans dérogation."""
        self.assertIn("B5", artefact(ARTEFACT_C4)["parametres"])
        self.assertEqual(eb.controle_empreinte(artefact(ARTEFACT_C4), ARTEFACT_C4), ([], []))

    def test_artefact_actuel_sans_empreinte_echoue_franchement(self):
        """Table vidée : si l'artefact reperdait son empreinte, ce serait une erreur, plus un échec attendu."""
        art = artefact(ARTEFACT_C4)
        art["parametres"] = eb.sans_b5(art["parametres"])
        lignes, err = eb.controle_empreinte(art, ARTEFACT_C4)
        self.assertEqual(lignes, [])
        self.assertEqual(len(err), 1, err)
        self.assertIn("pas d'empreinte B5", err[0])


class TestSceneEpaulePoignet(unittest.TestCase):
    """mesures_b2_b4.json — fr3d/blender/scene_epaule_poignet.py (B2, B4, et B5 depuis FR3DV2-27)."""

    def test_artefact_rejoue_passe(self):
        self.assertEqual(eb.controle_empreinte(rejoue(ce.ARTEFACT, ce.parametres_scene()), ce.ARTEFACT), ([], []))

    def test_un_parametre_b5_decale_echoue_avec_son_nom(self):
        art = rejoue(ce.ARTEFACT, ce.parametres_scene())
        art["parametres"]["B5"]["couplage"]["ipd_ipp"] += CRAN
        lignes, err = eb.controle_empreinte(art, ce.ARTEFACT)
        self.assertEqual(lignes, [])
        self.assertEqual(len(err), 1, err)
        self.assertIn("couplage.ipd_ipp", err[0])
        self.assertIn(ce.ARTEFACT, err[0])
        self.assertIn("fr3d/blender/scene_epaule_poignet.py", err[0])

    def test_artefact_actuel_porte_l_empreinte_du_build(self):
        """FR3DV2-24 : l'artefact versionné a été rejoué ; il porte l'empreinte B5 du build, sans dérogation."""
        self.assertIn("B5", artefact(ce.ARTEFACT)["parametres"])
        self.assertEqual(eb.controle_empreinte(artefact(ce.ARTEFACT), ce.ARTEFACT), ([], []))

    def test_artefact_actuel_sans_empreinte_echoue_franchement(self):
        """Table vidée : si l'artefact reperdait son empreinte, ce serait une erreur, plus un échec attendu."""
        art = artefact(ce.ARTEFACT)
        art["parametres"] = eb.sans_b5(art["parametres"])
        lignes, err = eb.controle_empreinte(art, ce.ARTEFACT)
        self.assertEqual(lignes, [])
        self.assertEqual(len(err), 1, err)
        self.assertIn("pas d'empreinte B5", err[0])


class TestDerogations(unittest.TestCase):
    """Les dérogations nommées : une liste qui se vide d'elle-même, et qui ne couvre QUE l'absence d'empreinte."""

    def test_la_table_est_videe_apres_le_rejeu(self):
        """FR3DV2-24 a rejoué les quatre scènes : plus aucune dérogation (retirées à la main, voir empreinte_b5)."""
        self.assertEqual(eb.SANS_EMPREINTE_ATTENDU, {})

    def test_chaque_derogation_nomme_sa_raison_et_son_ticket(self):
        for chemin, d in eb.SANS_EMPREINTE_ATTENDU.items():
            self.assertIn(chemin, eb.SCENES, f"{chemin} n'est pas un artefact de scène qui monte B5")
            self.assertTrue(d["raison"])
            self.assertEqual(d["ticket"], "FR3DV2-24")

    def test_la_derogation_ne_sert_plus_quand_l_empreinte_est_la(self):
        """Le jour où FR3DV2-24 rejoue l'artefact, son B5 est présent et correct : plus de ligne « ÉCHEC ATTENDU »."""
        for chemin, params in ((cc.ARTEFACT, cc.parametres_scene), (cj.ARTEFACT, cj.parametres_scene),
                               (ARTEFACT_C4, cj.parametres_scene), (ce.ARTEFACT, ce.parametres_scene)):
            self.assertEqual(eb.controle_empreinte(rejoue(chemin, params()), chemin), ([], []), chemin)

    def test_une_derive_sur_un_artefact_deroge_echoue_franchement(self):
        """La dérogation ne couvre que l'absence d'empreinte : une empreinte présente et fausse est une erreur."""
        art = artefact(cc.ARTEFACT)
        art["parametres"] = {"A1": art["parametres"]["A1"], "A4": art["parametres"]["A4"],
                             "jambes": art["parametres"]["jambes"], "B5": eb.empreinte_b5()}
        art["parametres"]["B5"]["longueur_main"] += CRAN
        lignes, err = eb.controle_empreinte(art, cc.ARTEFACT)
        self.assertEqual(lignes, [])
        self.assertEqual(len(err), 1, err)
        self.assertIn("longueur_main", err[0])

    def test_un_artefact_hors_liste_sans_empreinte_echoue_franchement(self):
        """`mesures_b3_coude.json` ne monte pas B5 : s'il lui manquait quand même une empreinte, il n'a aucune dérogation."""
        art = {"script": "fr3d/blender/scene_coude.py", "parametres": {"angle_port_deg": 15.0}}
        lignes, err = eb.controle_empreinte(art, "fr3d/articulations/mesures_b3_coude.json")
        self.assertEqual(lignes, [])
        self.assertEqual(len(err), 1, err)
        self.assertIn("fr3d/articulations/mesures_b3_coude.json", err[0])
        self.assertIn("pas d'empreinte B5", err[0])

    def test_le_perimetre_est_l_inventaire_ecrit(self):
        """Aucune autre scène ne monte B5 sans enregistrer ses paramètres : la liste est l'inventaire complet."""
        self.assertEqual(set(eb.SCENES), {cc.ARTEFACT, cj.ARTEFACT, ARTEFACT_C4, ce.ARTEFACT})
        self.assertEqual(set(eb.AUTREMENT_COUVERTS), {cm.ARTEFACT, "fr3d/articulations/enveloppes.json"})


class TestControleDePeremption(unittest.TestCase):
    """Le contrôle de build : l'ancien message (autres paramètres) et le nouveau (B5), ensemble."""

    def test_autres_parametres_changes_gardent_leur_message(self):
        art = rejoue(cc.ARTEFACT, cc.parametres_scene())
        art["parametres"]["A1"]["rotule"]["butee_flexion_deg"] = 30.0
        _, err = eb.controle_peremption(art, cc.parametres_scene(), cc.ARTEFACT, "artefact X périmé : A1")
        self.assertIn("artefact X périmé : A1", err)

    def test_tout_va_bien_quand_l_artefact_est_rejoue(self):
        for chemin, params in ((cc.ARTEFACT, cc.parametres_scene), (cj.ARTEFACT, cj.parametres_scene),
                               (ARTEFACT_C4, cj.parametres_scene), (ce.ARTEFACT, ce.parametres_scene)):
            art = rejoue(chemin, params())
            self.assertEqual(eb.controle_peremption(art, params(), chemin, "périmé"), ([], []), chemin)


class TestListeFigeeEtInventaire(unittest.TestCase):
    """Complément FR3DV2-31 : la liste des dérogations ne peut que se vider (exigence de Pepper), l'inventaire est
    recoupé contre la table de ce que les scènes montent, et rejouer une scène ne bascule pas la ligne de base."""

    # La liste FIGÉE (2026-12-13). Retirer une entrée (artefact rejoué par FR3DV2-24) est permis ; en AJOUTER une casse
    # test_la_liste_ne_peut_que_se_vider : c'est voulu.
    FIGEE = {"fr3d/articulations/mesures_a1_a4.json", "fr3d/articulations/mesures_c1_c3.json",
             "fr3d/articulations/mesures_c4.json", "fr3d/articulations/mesures_b2_b4.json"}

    def test_la_liste_ne_peut_que_se_vider(self):
        self.assertLessEqual(set(eb.SANS_EMPREINTE_ATTENDU), self.FIGEE)
        for chemin in eb.SANS_EMPREINTE_ATTENDU:
            lignes, err = eb.controle_empreinte({"parametres": {}}, chemin)
            self.assertEqual(err, [], chemin)
            self.assertIn("FR3DV2-27", lignes[0])
            self.assertIn("à rejouer par FR3DV2-24", lignes[0])

    def test_un_ajout_a_la_liste_est_refuse(self):
        """Démonstration du garde-fou : une cinquième entrée sort de FIGEE."""
        plus = dict(eb.SANS_EMPREINTE_ATTENDU)
        plus["fr3d/articulations/mesures_b5.json"] = {"raison": "x", "ticket": "FR3DV2-24"}
        self.assertFalse(set(plus) <= self.FIGEE)

    def test_inventaire_recoupe_la_table_des_scenes(self):
        """Toute scène qui monte B5 d'après fr3d.checks.ossature.SCENES (main = b5) est gardée ici ou déjà couverte :
        une scène qui se mettrait à monter B5 sans entrer dans SCENES casse ce test."""
        from fr3d.checks import ossature as co
        montent_b5 = {a for a, s in co.SCENES.items() if s["main"] == "b5"}
        self.assertEqual(montent_b5, set(eb.SCENES) | (montent_b5 & set(eb.AUTREMENT_COUVERTS)))
        self.assertLessEqual(set(eb.SCENES), montent_b5)

    def test_rejouer_ne_bascule_pas_la_ligne_de_base(self):
        """FR3DV2-24 rejouera ces scènes : leur nouveau `parametres.B5` est un champ qui ne mesure rien, déclaré dans
        ossature.AJOUTS_PAR_ARTEFACT ; il n'ajoute AUCUN écart non déclaré à l'étape « étape 8 — 6. ligne de base »."""
        from fr3d.checks import ossature as co
        for chemin, params in ((cc.ARTEFACT, cc.parametres_scene), (cj.ARTEFACT, cj.parametres_scene),
                               (ARTEFACT_C4, cj.parametres_scene), (ce.ARTEFACT, ce.parametres_scene)):
            base = co.lire_json(RACINE / co.copie_ligne_de_base(chemin))
            ajouts = co.AJOUTS + co.AJOUTS_PAR_ARTEFACT.get(chemin, ())
            # FR3DV2-24 : l'artefact versionné porte déjà B5 (rejoué) ; la référence « avant rejeu » est lui sans B5
            avant = artefact(chemin)
            avant["parametres"] = eb.sans_b5(avant["parametres"])
            tel_quel = co.ecarts_ligne_de_base(base, avant, ajouts, {}, co.CADRAGE)["non_declares"]
            r = co.ecarts_ligne_de_base(base, rejoue(chemin, params()), ajouts, {}, co.CADRAGE)
            self.assertEqual(r["non_declares"], tel_quel, chemin)
            self.assertGreater(r["ajouts"], co.ecarts_ligne_de_base(base, avant, ajouts, {},
                                                                     co.CADRAGE)["ajouts"], chemin)
            # et l'artefact rejoué tel que versionné n'ajoute aucun écart non déclaré à ce « avant »
            self.assertEqual(co.ecarts_ligne_de_base(base, artefact(chemin), ajouts, {}, co.CADRAGE)["non_declares"],
                             tel_quel, chemin)
            # sans la déclaration, les feuilles parametres/B5/* seraient des écarts non déclarés
            sans = co.ecarts_ligne_de_base(base, rejoue(chemin, params()), co.AJOUTS + tuple(
                x for x in co.AJOUTS_PAR_ARTEFACT.get(chemin, ()) if x != "parametres/B5"), {}, co.CADRAGE)
            self.assertTrue(any(s.startswith("parametres/B5/") for s, _, _ in sans["non_declares"]), chemin)


if __name__ == "__main__":
    unittest.main()
