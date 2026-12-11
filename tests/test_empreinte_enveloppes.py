"""FR3DV2-30 : empreinte des paramètres de charnière dans enveloppes.json (fr3d.checks.enveloppes).

L'empreinte se calcule à un seul endroit (`empreinte_charnieres`) ; le contrôle (`controle_empreinte_charnieres`) la
compare à celle du build. Sur le fichier publié, il passe depuis la régénération sur 599db57 (empreinte v4, FR3DV2-27).
"""
import copy
import json
import unittest
from dataclasses import dataclass, field, fields, replace
from pathlib import Path
from unittest import mock

from fr3d.articulations import b5_main as B5
from fr3d.checks import enveloppes as ce
from fr3d.mesh.maillage import Maillage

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
        # par introspection (étape 1) : les champs déclarés et les structures, pas une liste écrite ici
        # (v4, FR3DV2-27 : plus la composante des pièces au repos, construite elle aussi sans liste)
        self.assertEqual(list(e["composantes"]), ce.champs_de_charniere(B5.PARAMS) + [ce.COMPOSANTE_OSSATURE])
        self.assertTrue({"charniere", "conges_joues", "echelles_charnieres", "butee_flexion", "butee_pouce",
                         "butee_extension_deg", "segments", "retraits_phalanges", "jeu_minimal_cm",
                         "rayons"} <= set(e["composantes"]))
        self.assertEqual(e["composantes"]["jeu_minimal_cm"], 0.03)
        self.assertEqual(e["composantes"]["retraits_phalanges"], dict(sorted(B5.PARAMS.retraits_phalanges)))
        self.assertEqual(set(e["composantes"]["charniere"]), {f.name for f in fields(B5.Charniere)})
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


def empreinte_v1(params):
    """L'empreinte v1 (446c0a9), reproduite pour la preuve : une LISTE écrite à la main (Charniere + conges_joues)."""
    ch = params.charniere
    comp = {"charniere": ce._canonique({f.name: getattr(ch, f.name) for f in fields(ch)}),
            "conges_joues": ce._canonique({str(k): float(r) for k, r in params.conges_joues if float(r) != 0.0})}
    sha = {k: ce._sha(v) for k, v in comp.items()}
    return {"version": 1, "composantes": comp, "sha256": sha, "sha256_total": ce._sha(sha)}


def empreinte_v2(params):
    """L'empreinte v2 (112041f), reproduite pour la preuve : la v3 sans les champs qu'elle ne voyait pas (les méplats,
    le jeu minimal, et le rayon des phalanges qui porte les méplats)."""
    e = ce.empreinte_charnieres(params, ossature=False)
    sha = {k: v for k, v in e["sha256"].items() if k not in ("retraits_phalanges", "jeu_minimal_cm", "rayons")}
    return {"version": 2, "sha256": sha, "sha256_total": ce._sha(sha)}


# un champ factice qui change les charnières (il décale les butées, donc les becs) — NON déclaré, puis déclaré
@dataclass(frozen=True)
class ParametresChampNonDeclare(B5.Parametres):
    jeu_factice: float = 0.0

    def butee(self, joint):
        return super().butee(joint) + self.jeu_factice


@dataclass(frozen=True)
class ParametresChampDeclare(B5.Parametres):
    jeu_factice: float = B5.champ_de_charniere(0.0)

    def butee(self, joint):
        return super().butee(joint) + self.jeu_factice


@dataclass(frozen=True)
class _Structure:
    cote_factice: float = 0.3


@dataclass(frozen=True)
class ParametresStructureNonDeclaree(B5.Parametres):
    """Une structure imbriquée (dataclass) : elle entre d'office, récursivement, sans marque."""
    structure_factice: _Structure = field(default_factory=_Structure)

    def butee(self, joint):
        return super().butee(joint) + self.structure_factice.cote_factice


class TestEmpreinteGenerique(unittest.TestCase):
    """FR3DV2-30 étape 1 : tout champ de charnière de `Parametres` entre dans l'empreinte, par construction. Ce qu'est un
    champ de charnière est jugé SANS la marque : un champ qui change la forme d'une charnière dans son repère."""

    def test_tout_champ_de_charniere_entre_dans_l_empreinte(self):
        hors, non_sondes = ce.champs_hors_empreinte()
        self.assertEqual(hors, [], "paramètres de charnière hors de l'empreinte : déclarer le champ avec "
                                   "b5_main.champ_de_charniere")
        self.assertEqual(non_sondes, [], "champs que la sonde n'a pas pu changer : la garantie ne les couvre pas")

    def test_le_test_mord_sur_un_champ_non_declare(self):
        """La preuve : un champ factice qui change les charnières, non déclaré -> nommé hors de l'empreinte ; le même
        champ déclaré -> dans l'empreinte, rien hors."""
        hors, _ = ce.champs_hors_empreinte(ParametresChampNonDeclare())
        self.assertEqual(hors, ["jeu_factice"])
        p = ParametresChampDeclare()
        self.assertEqual(ce.champs_hors_empreinte(p)[0], [])
        self.assertIn("jeu_factice", ce.empreinte_charnieres(p)["composantes"])

    def test_structure_imbriquee_entre_d_office(self):
        p = ParametresStructureNonDeclaree()
        self.assertEqual(ce.empreinte_charnieres(p)["composantes"]["structure_factice"], {"cote_factice": 0.3})
        self.assertEqual(ce.champs_hors_empreinte(p)[0], [])

    def test_l_empreinte_v1_avait_le_trou(self):
        """Sans la correction (la liste écrite à la main de la v1), le même test nomme les champs oubliés : butées,
        résolution — et, tant qu'il existait, reductions_axes (le trou que FR3DV2-30 ferme)."""
        hors, _ = ce.champs_hors_empreinte(empreinte=empreinte_v1)
        self.assertTrue({"butee_flexion", "butee_pouce", "butee_extension_deg", "segments"} <= set(hors), hors)
        if hasattr(B5.PARAMS, "reductions_axes"):
            self.assertIn("reductions_axes", hors)

    def test_l_empreinte_v2_avait_le_trou_des_plats_et_de_l_alesage(self):
        """FR3DV2-30 (plats, alésage) : l'empreinte v2 (112041f) ne voyait ni les méplats des phalanges ni le jeu
        minimal. Reproduite (la v3 sans ces composantes), le test générique les NOMME hors de l'empreinte : l'oracle
        les voit désormais, un champ de ce genre qui sortirait de l'empreinte fait échouer
        `test_tout_champ_de_charniere_entre_dans_l_empreinte`."""
        hors, _ = ce.champs_hors_empreinte(empreinte=empreinte_v2)
        self.assertTrue({"retraits_phalanges", "jeu_minimal_cm"} <= set(hors), hors)

    def test_plats_et_alesage_font_bouger_l_empreinte(self):
        """Le protocole de la preuve : sans les retraits de phalange, et avec le jeu minimal à zéro, l'empreinte bouge
        — par la composante du champ, et seulement par elle."""
        base = ce.empreinte_charnieres()
        for nom, p in (("retraits_phalanges", replace(B5.PARAMS, retraits_phalanges=())),
                       ("jeu_minimal_cm", replace(B5.PARAMS, jeu_minimal_cm=0.0))):
            e = ce.empreinte_charnieres(p)
            self.assertNotEqual(e["sha256_total"], base["sha256_total"], nom)
            # la composante du champ, et (v4) celle des pièces au repos : la géométrie a bougé avec lui
            self.assertEqual([k for k in base["sha256"] if e["sha256"][k] != base["sha256"][k]],
                             [nom, ce.COMPOSANTE_OSSATURE])
            # et la forme des charnières a vraiment bougé (ce n'est pas l'empreinte seule)
            self.assertNotEqual(ce.signature_charnieres(p), ce.signature_charnieres(B5.PARAMS), nom)
        # la signature lit chaque phalange à méplat, sous le nom de sa charnière
        s = ce.signature_charnieres(B5.PARAMS)
        self.assertEqual(sorted(k[:-len("/phalange")] for k in s if k.endswith("/phalange")),
                         sorted({n for n, _, _ in B5.PARAMS.retraits_lus()}))

    def test_facteur_d_echelle_dans_l_empreinte(self):
        base = ce.empreinte_charnieres()
        self.assertIn("echelles_charnieres", base["composantes"])
        p = replace(B5.PARAMS, echelles_charnieres=tuple(sorted(dict(B5.PARAMS.echelles_charnieres,
                                                                     index_ipp=0.5).items())))
        self.assertNotEqual(ce.empreinte_charnieres(p)["sha256"]["echelles_charnieres"],
                            base["sha256"]["echelles_charnieres"])
        # une échelle 1 explicite = une charnière non mise à l'échelle : même empreinte
        q = replace(B5.PARAMS, echelles_charnieres=B5.PARAMS.echelles_charnieres + (("pouce_mcp", 1.0),))
        self.assertEqual(ce.empreinte_charnieres(q), base)

    def test_signature_ignore_position_pas_forme(self):
        s0 = ce.signature_charnieres(B5.PARAMS)
        self.assertEqual(ce.signature_charnieres(replace(B5.PARAMS, longueur_main=19.0)), s0)
        # FR3DV2-30 § 17 : les charnières compactes ont leurs propres cotes (charniere_compacte), les autres celles de
        # `charniere` — chaque famille change avec ses cotes, et seulement avec elles
        # (une phalange à méplat, « <charnière>/phalange », ne bouge jamais avec les cotes de l'AUTRE famille ; avec
        # celles de la sienne, seulement si le méplat en dépend — le rayon de l'axe ne fixe pas la portée latérale)
        compactes = {n for n, v in B5.PARAMS.charnieres_compactes if v}
        pieces = [k for k in s0 if "/" not in k]
        phalanges = [k for k in s0 if "/" in k]
        s1 = ce.signature_charnieres(replace(B5.PARAMS, charniere=replace(B5.PARAMS.charniere, rayon_axe=0.11)))
        self.assertTrue(all((s1[k] != s0[k]) == (k not in compactes) for k in pieces))
        self.assertFalse([k for k in phalanges if s1[k] != s0[k] and k.split("/")[0] in compactes])
        s2 = ce.signature_charnieres(replace(B5.PARAMS, charniere_compacte=replace(B5.PARAMS.charniere_compacte,
                                                                                    rayon_axe=0.06)))
        self.assertTrue(all((s2[k] != s0[k]) == (k in compactes) for k in pieces))
        self.assertFalse([k for k in phalanges if s2[k] != s0[k] and k.split("/")[0] not in compactes])


# ------------------------------------------------------------------------------------------------ FR3DV2-27 : v4
# Ce que la v3 ne voit pas (méthode FR3DV2-27 § 2.5) : l'arche palmaire change l'OS PORTEUR des pièces des rayons 4 et
# 5, COUPE la plaque de paume et AJOUTE des pièces (charnières CMC) — sans toucher un champ de charnière. Les trois cas
# sont simulés sur les pièces que B5 construit (`b5_main._pieces_gauche`), parcourues telles qu'elles sont : aucune pièce
# n'est nommée ici, une pièce ajoutée demain est couverte sans toucher à ce test.

def _pieces():
    return B5._pieces_gauche(B5.PARAMS)


def _empreinte_avec(pieces):
    """L'empreinte du build si B5 construisait `pieces` (mêmes paramètres)."""
    with mock.patch.object(B5, "_pieces_gauche", lambda p: list(pieces)):
        return ce.empreinte_charnieres(B5.PARAMS)


def os_porteur_change(pieces, i):
    """La pièce i passe sur un autre os de B5 (le suivant, dans l'ordre, parmi ceux qui portent des pièces)."""
    tous = sorted({o for _, o, _ in pieces})
    nom, os_, m = pieces[i]
    return pieces[:i] + [(nom, tous[(tous.index(os_) + 1) % len(tous)], m)] + pieces[i + 1:]


def plan_de_coupe():
    """Le plan de coupe de la plaque de paume (méthode § 2.2) : normal à v. Jusqu'au § 18.3 : entre le rayon 3 et le
    rayon 4 ; la paume y est désormais coupée (zone centrale / bande de l'annulaire, `pli_paume_cm`), aucune pièce n'y
    est plus traversée — le plan passe donc entre le rayon 2 et le rayon 3, dans la zone centrale `paume`.
    FR3DV2-27 § 27.2 : la zone centrale est chanfreinée au coin radial-proximal ; le bout du chanfrein (v = −demi-largeur
    + `chanfrein_paume_v_cm`) passe au-delà du milieu des rayons 2 | 3 (deux sommets se confondaient une fois ramenés sur
    le plan). Le plan est au milieu du bout du chanfrein et du bord radial de la chape de la MCP du majeur (v_majeur −
    j1) — toujours entre les rayons 2 et 3, ne traverse que la plaque."""
    p = B5.PARAMS
    v = B5.repere()["v"]
    bout_chanfrein = -(1.5 * p.entraxe_doigts + p.charniere.j1) + p.chanfrein_paume_v_cm
    milieu = (bout_chanfrein + B5.v_doigt("majeur", p) - p.charniere.j1) / 2
    return v, milieu


def _cote(p, v, origine):
    return sum((p[k] - origine[k]) * v[k] for k in range(3))


def pieces_coupees(pieces):
    """Les pièces de l'os fixe de la main que le plan de coupe traverse (des sommets des deux côtés) — aujourd'hui la
    plaque de paume — et ces pièces coupées : la partie cubitale (au-delà du plan) est retirée, ses sommets ramenés sur
    le plan (la partie cubitale « supprimée », l'une des deux options de la méthode)."""
    v, milieu = plan_de_coupe()
    origine = B5.local((0.0, milieu, 0.0))
    traversees, out = [], []
    for nom, os_, m in pieces:
        cotes = [_cote(p, v, origine) for p in m.sommets]
        if os_ == B5.FICHE.os_fixe and min(cotes) < -1e-6 and max(cotes) > 1e-6:
            traversees.append(nom)
            m = Maillage(tuple(tuple(p[k] - max(c, 0.0) * v[k] for k in range(3)) for p, c in zip(m.sommets, cotes)),
                         m.faces)
        out.append((nom, os_, m))
    return traversees, out


def piece_ajoutee(pieces, i):
    """Une pièce de plus : la copie de la pièce i, sous un nom nouveau, sur le même os."""
    nom, os_, m = pieces[i]
    return pieces + [(f"{nom}_ajoutee", os_, m)]


class TestEmpreinteOssature(unittest.TestCase):
    """FR3DV2-27 : l'empreinte doit voir l'os porteur de chaque pièce, la plaque de paume et la liste des pièces. Sur la
    v3, les trois cas laissent l'empreinte IDENTIQUE (elle ne lit que les champs de charnière de `Parametres`)."""

    @classmethod
    def setUpClass(cls):
        cls.pieces = _pieces()
        cls.base = _empreinte_avec(cls.pieces)["sha256_total"]

    def test_l_os_porteur_change_l_empreinte(self):
        """Chaque pièce, l'une après l'autre, portée par un autre os : l'empreinte change à chaque fois."""
        aveugles = [self.pieces[i][0] for i in range(len(self.pieces))
                    if _empreinte_avec(os_porteur_change(self.pieces, i))["sha256_total"] == self.base]
        self.assertEqual(aveugles, [], f"os porteur changé sans que l'empreinte change ({len(aveugles)} pièces "
                                       f"sur {len(self.pieces)})")

    def test_la_plaque_de_paume_coupee_change_l_empreinte(self):
        traversees, coupees = pieces_coupees(self.pieces)
        self.assertEqual(len(traversees), 1, traversees)   # la plaque, et elle seule, est traversée par la coupe
        self.assertNotEqual(_empreinte_avec(coupees)["sha256_total"], self.base,
                            f"plaque de paume coupée ({traversees[0]}) sans que l'empreinte change")

    def test_une_piece_ajoutee_change_l_empreinte(self):
        """Une pièce de plus, copie de chacune des pièces l'une après l'autre ; et une pièce de moins."""
        aveugles = [self.pieces[i][0] for i in range(len(self.pieces))
                    if _empreinte_avec(piece_ajoutee(self.pieces, i))["sha256_total"] == self.base]
        self.assertEqual(aveugles, [], f"pièce ajoutée sans que l'empreinte change ({len(aveugles)} cas)")
        retirees = [self.pieces[i][0] for i in range(len(self.pieces))
                    if _empreinte_avec(self.pieces[:i] + self.pieces[i + 1:])["sha256_total"] == self.base]
        self.assertEqual(retirees, [], f"pièce retirée sans que l'empreinte change ({len(retirees)} cas)")

    def test_chaque_cas_mord_pour_la_bonne_raison(self):
        """Ce qui change dans l'empreinte, pour chaque cas : la composante des pièces SEULE (aucun champ n'a bougé), et
        dans la bonne catégorie — l'os de la pièce, la géométrie de la plaque, la liste des pièces. Rien d'autre."""
        base = _empreinte_avec(self.pieces)
        traversees, coupees = pieces_coupees(self.pieces)
        for i in range(len(self.pieces)):
            nom, os_, _ = self.pieces[i]
            autre = os_porteur_change(self.pieces, i)[i][1]
            cas = [(os_porteur_change(self.pieces, i), [f"os porteur changé (1) : {nom} : {os_} -> {autre}"]),
                   (piece_ajoutee(self.pieces, i), [f"pièces ajoutées au build (1) : {nom}_ajoutee"]),
                   (self.pieces[:i] + self.pieces[i + 1:], [f"pièces absentes du build (1) : {nom}"])]
            if i == 0:
                cas.append((coupees, [f"géométrie changée (1) : {traversees[0]}"]))
            for pieces, attendu in cas:
                e = _empreinte_avec(pieces)
                self.assertEqual([k for k in base["sha256"] if e["sha256"].get(k) != base["sha256"][k]],
                                 [ce.COMPOSANTE_OSSATURE], attendu)
                # ce que le contrôle écrit (fichier = base, build = le cas)
                self.assertEqual(ce.ecarts_ossature(base["composantes"][ce.COMPOSANTE_OSSATURE],
                                                    e["composantes"][ce.COMPOSANTE_OSSATURE]),
                                 [f"{ce.COMPOSANTE_OSSATURE} : {x}" for x in attendu])

    def test_composante_ossature(self):
        """Une entrée par pièce que B5 construit (l'os qui la porte, la forme canonique de son maillage) ; stable."""
        o = ce.empreinte_charnieres()["composantes"][ce.COMPOSANTE_OSSATURE]
        self.assertEqual(sorted(o), sorted(n for n, _, _ in self.pieces))
        self.assertEqual({n: v["os"] for n, v in o.items()}, {n: os_ for n, os_, _ in self.pieces})
        self.assertEqual({n: v["geometrie"] for n, v in o.items()}, {n: m.empreinte() for n, _, m in self.pieces})
        self.assertEqual(ce.empreinte_charnieres(), ce.empreinte_charnieres(replace(B5.PARAMS)))
        # deux pièces de même nom : l'empreinte refuse (elle ne pourrait pas les distinguer)
        with self.assertRaises(ValueError):
            _empreinte_avec(self.pieces + [self.pieces[0]])


class TestControleMord(unittest.TestCase):
    """Le contrôle regarde vraiment quelque chose : une empreinte juste passe, une empreinte faussée échoue."""

    def test_empreinte_juste_passe(self):
        for surf in (False, True):
            lignes, err = ce.controle_empreinte_charnieres(artefact_tamponne(surfacique=surf))
            self.assertEqual(err, [], surf)

    def test_champ_de_charniere_faux_echoue(self):
        art = artefact_tamponne(replace(B5.PARAMS, charniere=replace(B5.PARAMS.charniere, epaisseur_joue=0.25)))
        _, err = ce.controle_empreinte_charnieres(art)
        # v4 : le champ, et la géométrie des pièces qu'il change
        self.assertEqual(len(err), 2, err)
        self.assertIn(f"« {ce.COMPOSANTE_OSSATURE} »", err[1])
        self.assertIn("géométrie changée", err[1])
        self.assertIn("« charniere »", err[0])
        self.assertIn("charniere.epaisseur_joue : 0.25 (fichier) ≠ 0.2 (build)", err[0])
        self.assertIn("d'autres paramètres de charnière", err[0])
        self.assertIn("le régénérer", err[0])

    def test_conge_faux_echoue(self):
        # le cas réel de FR3DV2-30 : enveloppes calculées sans le congé des joues
        _, err = ce.controle_empreinte_charnieres(artefact_tamponne(replace(B5.PARAMS, conges_joues=())))
        self.assertEqual(len(err), 2, err)
        self.assertIn(f"« {ce.COMPOSANTE_OSSATURE} »", err[1])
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
        self.assertEqual(len(err), 2, err)   # conges_joues et ossature_main, du seul producteur surfacique
        self.assertTrue(all(e.startswith(ce.PRODUCTEUR_SURFACIQUE) for e in err), err)
        # et une passe surfacique publiée sans empreinte échoue aussi
        del art["empreintes_charnieres"][ce.PRODUCTEUR_SURFACIQUE]
        self.assertTrue(ce.controle_empreinte_charnieres(art)[1])


class TestArtefactPublie(unittest.TestCase):
    def setUp(self):
        self.art = json.loads((RACINE / ce.ARTEFACT).read_text(encoding="utf-8"))

    def test_enveloppes_json_porte_l_empreinte_du_build(self):
        """FR3DV2-27 : enveloppes.json porte l'empreinte (v4) du build — régénéré sur 599db57 (méthode FR3DV2-27
        § 6.3). Un paramètre de charnière, une pièce de B5 (ajoutée, retirée, changée d'os ou de forme) changé sans
        régénération : rouge."""
        lignes, err = ce.controle_empreinte_charnieres(self.art)
        self.assertEqual(err, [], "FR3DV2-30 : " + " | ".join(err))


if __name__ == "__main__":
    unittest.main()
