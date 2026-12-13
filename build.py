"""Build FR3D-v2 : une seule commande qui construit et vérifie tout.

    python build.py                    # tests + géométrie + contrôles + .blend contrôlé dans Blender
    python build.py --sans-blender     # idem sans Blender (CI GitHub)
    python build.py --rendu-controle   # + trois planches de contrôle à 16 échantillons (Cycles CPU)

Code de sortie 0 si tout passe, 1 sinon. Les produits vont dans out/ (non versionné).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import time
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent
sys.path.insert(0, str(RACINE))

from fr3d.articulations.registre import implementes, toutes_les_pieces  # noqa: E402
from fr3d.checks import amplitudes, empreinte_b5, maillage, ordre_sommets  # noqa: E402
from fr3d.conventions import COTES  # noqa: E402
from fr3d.measures import proportions  # noqa: E402
from fr3d import squelette  # noqa: E402

BLENDER_DEFAUT = r"C:\dev\blender\blender-4.5.9-windows-x64\blender.exe"
VERSION_BLENDER = "4.5.9"
OUT = RACINE / "out"


class Build:
    def __init__(self):
        self.echecs: list[str] = []

    def etape(self, titre: str, erreurs: list[str]):
        etat = "OK " if not erreurs else "ÉCHEC"
        print(f"[{etat}] {titre}")
        for e in erreurs:
            print(f"        - {e}")
        self.echecs.extend(f"{titre} : {e}" for e in erreurs)


def tests() -> list[str]:
    suite = unittest.defaultTestLoader.discover(str(RACINE / "tests"), top_level_dir=str(RACINE))
    res = unittest.TextTestRunner(verbosity=1, stream=sys.stdout).run(suite)
    out = [f"{t.id()} : échec" for t, _ in res.failures] + [f"{t.id()} : erreur" for t, _ in res.errors]
    # un échec attendu qui passe est un échec (FR3DV2-30) : il force à retirer le marqueur
    out += [f"{t.id()} : succès inattendu d'un échec attendu" for t in res.unexpectedSuccesses]
    if res.testsRun == 0:
        out.append("aucun test trouvé")
    return out


def geometrie_et_controles(b: Build) -> dict:
    rapport: dict = {"pieces": {}, "modules": {}}
    b.etape("ordre des sommets : aucun indice littéral", ordre_sommets.analyser_depot(RACINE))
    b.etape("mesures : cohérence des proportions", proportions.controler())
    b.etape("squelette : os et parents", squelette.controler())

    pieces = toutes_les_pieces()
    erreurs = []
    for p in pieces:
        e = maillage.controler(p.maillage)
        erreurs.extend(f"{p.nom} : {x}" for x in e)
        rapport["pieces"][p.nom] = {"os": p.os, "empreinte": p.maillage.empreinte(),
                                    "volume_cm3": p.maillage.volume(), "sommets": len(p.maillage.sommets)}
    b.etape(f"maillages fermés et orientés ({len(pieces)} pièces)", erreurs)

    for mod in implementes():
        f = mod.FICHE
        for c in (COTES if f.bilateral else (None,)):
            cle = f"{f.code}_{f.slug}" + (f".{c}" if c else "")
            b.etape(f"{cle} : contrôles propres", mod.controles_propres(c))
            b.etape(f"{cle} : aucune collision au repos", amplitudes.collisions_repos(mod, c))
            precision = getattr(mod, "PRECISION_AMPLITUDE_DEG", 0.5)
            # un module à plusieurs rotules (colonne, cou) mesure chaque rotule et additionne (fr3d.checks.colonne)
            mesures = (mod.mesurer_amplitudes(c, precision_deg=precision) if hasattr(mod, "mesurer_amplitudes")
                       else amplitudes.mesurer(mod, c, precision_deg=precision))
            print(f"        amplitudes mesurées ({f.statut}) :")
            for m in mesures:
                print(f"          {m.ligne()}")
            # un écart DÉCLARÉ (ECARTS_DECLARES) n'échoue pas ici s'il passe le contrôle de sa déclaration (cible,
            # butée, écart, raison, référence relue dans l'artefact) ; une déclaration fausse échoue ici même
            decl = getattr(mod, "ECARTS_DECLARES", ())
            declares = {e.mouvement for e in decl}
            ecarts = [f"{m.mouvement} : {m.butee_deg}° < cible {m.cible_deg}°" for m in mesures
                      if not m.atteint and m.mouvement not in declares]
            if decl:
                from fr3d.checks import epaule as _ep
                ecarts += [f"écart déclaré : {e}" for e in _ep.controle_ecarts_declares(
                    mesures, decl, _ep.artefacts_des_references(decl, RACINE), c or "L")]
                for m in mesures:
                    if not m.atteint and m.mouvement in declares:
                        print(f"        {m.mouvement} : {m.butee_deg}° < cible {m.cible_deg}°, écart déclaré")
            if f.statut == "livre":
                b.etape(f"{cle} : amplitudes cibles atteintes (hors écarts déclarés)", ecarts)
            elif ecarts:
                print(f"        (module provisoire : {len(ecarts)} écart(s) signalé(s), non bloquant(s))")
            rapport["modules"][cle] = {
                "statut": f.statut,
                "amplitudes": [{"mouvement": m.mouvement, "cible_deg": m.cible_deg, "butee_deg": m.butee_deg}
                               for m in mesures],
            }
    controles_coude(b, rapport)
    controles_longueurs(b, rapport)
    controles_epaule_poignet(b, rapport)
    controles_colonne_cou(b, rapport)
    controles_hanche_profondeur(b, rapport)
    controles_jambe(b, rapport)
    controles_orteils(b, rapport)
    controles_main(b, rapport)
    controles_etape8(b, rapport)
    controles_passe_pied(b, rapport)
    controles_enveloppes(b, rapport)
    return rapport


def controles_enveloppes(b: Build, rapport: dict):
    """FR3DV2-24, phase 1 (docs/FR3DV2-24-enveloppes.md § 6) : les huit propriétés de l'artefact d'enveloppes, vérifiées
    en Python pur (poses témoins recalculées depuis les DDL), et la vue générée de la carte des épaisseurs."""
    from fr3d.checks import enveloppes as ce
    rapport["enveloppes"] = []
    chemin = RACINE / ce.ARTEFACT
    if not chemin.is_file():
        b.etape("FR3DV2-24 — artefact d'enveloppes", [f"{ce.ARTEFACT} absent"])
        return
    art = json.loads(chemin.read_text(encoding="utf-8"))
    table = json.loads((RACINE / "fr3d/articulations/degagements.json").read_text(encoding="utf-8"))
    cin = ce.Cinematique(ce.ddl_depuis_artefacts(RACINE))

    def etape(titre, lignes_err):
        lignes, err = lignes_err
        for ligne in lignes:
            print(f"        {ligne}")
        b.etape(titre, err)
        rapport["enveloppes"].append({"controle": titre, "mesures": lignes, "erreurs": err})

    etape("FR3DV2-24 — 1. butées : chaque DDL borné par les butées relues dans les artefacts", ce.controle_butees(art, RACINE))
    etape("FR3DV2-24 — 2. enveloppe non vide, carte complète, pour chaque segment de coque", ce.controle_non_vide(art))
    etape("FR3DV2-24 — 3. enveloppe incluse dans la silhouette (pose de référence recalculée)",
          ce.controle_silhouette(art, cin))
    etape("FR3DV2-24 — 4. aucune pénétration d'un voisin (ossature, enveloppe) aux poses témoins recalculées",
          ce.controle_penetration(art, cin))
    etape("FR3DV2-24 — 5. cardinalité de l'échantillonnage, pas ≤ 6°, repos admissible", ce.controle_cardinalite(art, cin))
    etape("FR3DV2-24 — 6. convergence : monotonie et statut (convergé, sur preuve, poches retirées par prudence, "
          "reporté)", ce.controle_convergence(art))
    etape("FR3DV2-24 — 7. marge appliquée = marge fixe 0,175 cm (révision 5), gabarit au seuil 2 m", ce.controle_marge(art))
    etape("FR3DV2-24 — 8. recoupement avec la table des dégagements (enveloppe ≤ moitié du dégagement)",
          ce.controle_recoupement(art, table))
    etape("FR3DV2-26 — 9. main.L et doigts.L : enveloppes surfaciques (statut, poches, prudence, poses de la table)",
          ce.controle_surfacique(art, json.loads((RACINE / ce.REGLE_SURFACE["artefact_arret"]).read_text(encoding="utf-8"))
                                 if (RACINE / ce.REGLE_SURFACE["artefact_arret"]).is_file() else None))
    # FR3DV2-30 : empreinte des paramètres de charnière (v3 : charnières, méplats des phalanges, jeu minimal ; v4,
    # FR3DV2-27 : les pièces de B5 au repos — liste, os porteur, géométrie). Contrôle ordinaire depuis la régénération
    # sur 599db57 (méthode FR3DV2-27 § 6.3) : un écart est une erreur — régénérer.
    etape("FR3DV2-30 — 10. empreinte des paramètres de charnière (tous les champs de charnière de B5, par "
          "introspection, et ses pièces au repos) = celle du build", ce.controle_empreinte_charnieres(art))
    vue =(RACINE / ce.VUE).read_text(encoding="utf-8") if (RACINE / ce.VUE).is_file() else None
    etape("FR3DV2-24 — vue de la carte des épaisseurs régénérée et identique",
          ([f"{ce.VUE} : {'identique' if vue == ce.vue_texte(art) else 'DIFFÉRENTE ou absente'}"],
           [] if vue == ce.vue_texte(art) else [f"{ce.VUE} périmée : python -m fr3d.checks.enveloppes --vue"]))
    etape("FR3DV2-24 — scène du balayage sans erreur (concordance cinématique, vérification exacte)",
          ([f"concordance : écart {art['concordance_cinematique']['ecart_max']:.2e} ; vérification exacte : "
            f"{art['verification_exacte']['mesures']} mesures, min {art['verification_exacte']['distance_min_cm']} cm ; "
            f"durées {art['durees']}"],
           list(art["erreurs"]) + ([] if (art["verification_exacte"]["distance_min_cm"] or 0) > 0 else
                                   ["vérification exacte : pénétration"])))
    # FR3DV2-24 phase 2 (contrainte 4) : la passe de la sous-couche monte B5 ; chaque artefact de zone posé porte
    # `parametres.B5` = celui du build (empreinte_b5.PASSES_SOUS_COUCHE ; un artefact inscrit et absent est une erreur)
    lignes, err = [], []
    for chemin_sc, scene_sc in sorted(empreinte_b5.PASSES_SOUS_COUCHE.items()):
        if not (RACINE / chemin_sc).is_file():
            err.append(f"{chemin_sc} inscrit sous la garde B5 mais absent")
            continue
        l_, e_ = empreinte_b5.controle_empreinte(json.loads((RACINE / chemin_sc).read_text(encoding="utf-8")),
                                                 chemin_sc, scene_sc)
        lignes += l_ if (l_ or e_) else [f"{chemin_sc} ({scene_sc}) : parametres.B5 = build"]
        err += e_
    etape("FR3DV2-24 — sous-couche : empreinte B5 des artefacts de la passe Blender = celle du build", (lignes, err))


# Non-régression de la passe du pied (docs/FR3DV2-4-passe-pied.md § 7) : (libellé, artefact ou None, chemin, attendu,
# tolérance). Un chiffre qui bouge échoue ; aucune explication n'est écrite ici, donc aucun ne peut bouger.
ANCRES_PASSE_PIED = (
    ("rotation interne d'épaule, membre / tronc (scene_colonne_cou)", "fr3d/articulations/mesures_a1_a4.json",
     "epaule_rotation_interne/L/membre_tronc_cm", 0.4236, 0.0),
    ("rotation interne d'épaule, membre / torse (scene_epaule_poignet)", "fr3d/articulations/mesures_b2_b4.json",
     "epaule/L/rotation_interne/distances_cm/torse", 0.4236, 0.0),
    ("angle de port de B3 (scène pivot)", "fr3d/articulations/mesures_b5.json", "b3_scene_pivot/L/angle_port_deg",
     15.0, 0.0),
    ("main–cuisse, ancre B5 8 (main de Dummy 13)", "fr3d/articulations/mesures_b5.json",
     "repos/jeu_main_cuisse/L/avant_dummy13/cuisse_cm", 3.4416, 0.0),
    ("point le plus bas, toutes poses de scene_orteils (rien sous z = 0)", "fr3d/articulations/mesures_c4.json",
     "sol/point_bas_global/z_cm", 0.0, None),
)


def controles_passe_pied(b: Build, rapport: dict):
    """FR3DV2-4, passe du pied (docs/FR3DV2-4-passe-pied.md) : pose talonnée 4 et 5 cm (Python, puis mesurée dans la
    scène), cadres des cinq scènes vivantes calculés sur l'ossature (code, artefacts, comparaison aux vues publiées),
    caméras publiées gelées, non-régression chiffre par chiffre."""
    from fr3d.articulations import a1_lombaire as A1
    from fr3d.articulations import jambe as J
    from fr3d.checks import cadres as kc
    from fr3d.checks import colonne as ccol
    from fr3d.checks import orteils as co
    from fr3d.checks import ossature as cos
    from fr3d.render import vues
    rapport["passe_pied"] = []

    def etape(titre, lignes, erreurs):
        for ligne in lignes:
            print(f"        {ligne}")
        b.etape(titre, erreurs)
        rapport["passe_pied"].append({"controle": titre, "mesures": lignes, "erreurs": erreurs})

    lire = lambda p: json.loads((RACINE / p).read_text(encoding="utf-8")) if (RACINE / p).is_file() else None  # noqa: E731
    # --- 1. pose talonnée, Python
    lignes, err = co.controle_talon_python()
    etape("passe du pied — 1. pose talonnée 4 et 5 cm (Python) : inclinaison, translation du corps, course consommée ; "
          "repos à plat, MTP inchangée (60° / 61°, axe transverse)", lignes, err)

    # --- 2. pose talonnée, mesurée dans la scène
    c4, c13 = lire(co.ARTEFACT), lire("fr3d/articulations/mesures_c1_c3.json")
    ty = cos.valeur(c13, "reperes/L/pied_silhouette/talon_y") if c13 else None
    lignes, err = co.controle_talon_scene((c4 or {}).get("poses", {}), ty)
    etape("passe du pied — 2. pose talonnée mesurée dans la scène (scene_orteils) : assise du talon à h, avant-pied seul "
          "en bas, rien sous z = 0, aucun contact", lignes, err)

    # --- 3. cadres : code des scènes vivantes
    lignes, err = kc.analyser_code(RACINE)
    etape("passe du pied — 3. cadres des cinq scènes vivantes : aucune pièce D13_* dans les points d'une caméra (code)",
          lignes, err)

    # --- 4. cadres : artefacts, et comparaison aux vues publiées
    lignes, err = [], []
    gelees = lire(vues.CAMERAS_GELEES) or {"artefacts": {}}
    for scene, art_p in sorted(kc.SCENES_VIVANTES.items()):
        art = lire(art_p)
        err += kc.controler_artefact(art_p, art)
        for r in kc.comparer(gelees["artefacts"].get(art_p, {}), art):
            if not r["publiee"]:
                lignes.append(f"{art_p} : {r['cle']} : pas de planche publiée avec cette caméra")
                continue
            etat = "IDENTIQUE" if r["identique"] else "BOUGE"
            lignes.append(f"{art_p} : {r['cle']} : échelle {r['echelle_avant']} -> {r['echelle_apres']} cm (× "
                          f"{r['rapport']}), centre {r['decalage_horizontal_cm']:+} cm horizontal, "
                          f"{r['decalage_vertical_cm']:+} cm vertical — {etat}")
    etape("passe du pied — 4. cadres des scènes vivantes sur l'ossature (artefacts) ; chaque cadre comparé à la caméra "
          "de la vue publiée", lignes, err)

    # --- 5. caméras publiées gelées
    s = vues.sha256_cameras_gelees(RACINE) if (RACINE / vues.CAMERAS_GELEES).is_file() else None
    etape("passe du pied — 5. caméras des vues publiées gelées (provenance des passes 3 à 9)",
          [f"{vues.CAMERAS_GELEES} : sha256 {(s or 'ABSENT')[:16]}… (fixé {vues.SHA256_CAMERAS_GELEES[:16]}…), "
           f"{sum(len(v) for v in gelees['artefacts'].values())} caméras"],
          [] if s == vues.SHA256_CAMERAS_GELEES else [f"{vues.CAMERAS_GELEES} modifié ou absent"])

    # --- 6. non-régression
    lignes, err = [], []
    torse, sommet = A1.repere_ossature("torse")[2], A1.repere_ossature("sommet")[2]
    ch = ccol.chaine_hauteur(A1.hauteur_hanche(), A1.centre()[2], torse, sommet)
    for nom, v, att in (("hauteur (cm)", ch["hauteur_cm"], 160.0),
                        ("hanche -> base du thorax (cm)", ch["segments_cm"]["colonne"], 22.91),
                        ("axe du genou à la ligne hanche–cheville (mm)", J.distance_signee_genou_ligne() * 10, 2.5)):
        lignes.append(f"{nom} : {v:.4f} (attendu {att})")
        if abs(v - att) > 0.005:
            err.append(f"{nom} : {v:.4f} ≠ {att}")
    for nom, art_p, chemin, att, tol in ANCRES_PASSE_PIED:
        v = cos.valeur(lire(art_p) or {}, chemin)
        lignes.append(f"{nom} : {v} ({art_p} : {chemin})")
        if v is None or (tol is None and v < att) or (tol is not None and abs(v - att) > tol):
            err.append(f"{nom} : {v} (attendu {'>= ' if tol is None else ''}{att})")
    for cle in ("C1_hanche", "C2_genou", "C3_cheville", "C4_orteils"):
        bt = _butees(rapport, cle)
        sc = (lire("fr3d/articulations/mesures_c4.json" if cle == "C4_orteils" else
                   "fr3d/articulations/mesures_c1_c3.json") or {}).get("butees_modules_deg", {})
        sc = sc.get(cle, {})
        lignes.append(f"{cle} : butées (Python) {bt.get('L')} ; scène {sc.get('L')}")
        if bt.get("L") != sc.get("L") or bt.get("R") != sc.get("R"):
            err.append(f"{cle} : butées du module ≠ butées de la scène")
    etape("passe du pied — 6. non-régression : hauteur, hanche–thorax, axe du genou, rotation interne d'épaule, angle de "
          "port, main–cuisse, butées C1 à C4, sol", lignes, err)


def controles_etape8(b: Build, rapport: dict):
    """FR3DV2-4 étape 8, PR A (docs/FR3DV2-4-etape8-pr-a.md) : ossature montée par chaque scène, gel des scènes
    historiques, ligne de base 5c91e7a, symétrie miroir de B5, vue de chaque planche publiée, B3 dans la scène pivot."""
    from fr3d.checks import ossature as co
    from fr3d.render import vues
    rapport["etape8"] = []

    def etape(titre, lignes, erreurs):
        for ligne in lignes:
            print(f"        {ligne}")
        b.etape(titre, erreurs)
        rapport["etape8"].append({"controle": titre, "mesures": lignes, "erreurs": erreurs})

    arts = {p: (co.lire_json(RACINE / p) if (RACINE / p).is_file() else None) for p in co.SCENES}

    # --- 1. ossature montée (main, côté droit) : déclarée par l'artefact, attendue par la table
    lignes, err = [], []
    for p, att in co.SCENES.items():
        if arts[p] is None:
            err.append(f"{p} : artefact absent")
            continue
        o = arts[p].get("ossature", {})
        lignes.append(f"{p} : main « {o.get('main', 'ABSENT')} », droite « {o.get('droite', 'ABSENT')} », scène "
                      f"{o.get('statut_scene', 'ABSENT')} (attendu {att['main']} / {att['droite']} / {att['statut']})")
        err += co.controle_ossature(p, arts[p], att)
    etape("étape 8 — 1. chaque artefact déclare la main et le côté droit qu'il a montés, égaux à ceux de sa scène",
          lignes, err)

    # --- 5. scènes historiques gelées : empreinte
    lignes, err = [], []
    for p, sha in co.GELES.items():
        s = co.sha256(RACINE / p)
        lignes.append(f"{p} : sha256 {s[:16]}… (gelé : {(sha or 'NON FIXÉ')[:16]}…) — {co.SCENES[p]['script']}")
        if s != sha:
            err.append(f"{p} : l'artefact d'une scène historique a changé (sha256 {s[:16]}… ≠ {(sha or 'non fixé')[:16]}…)")
    etape("étape 8 — 5. scene_coude et scene_longueurs gelées (historiques) : artefacts inchangés", lignes, err)

    # --- 6. ligne de base (5c91e7a ; b1ea430 pour mesures_b5.json, FR3DV2-26) : copies intègres, seuls les écarts déclarés
    lignes, err = [], []
    for sha in sorted({co.LIGNE_DE_BASE, *co.LIGNES_DE_BASE.values(), *co.BASES_HISTORIQUES}):   # toutes les copies
        for p, (h, nom) in sorted(co.sommes_ligne_de_base(RACINE, sha).items()):
            if co.sha256(RACINE / "fr3d/ligne_de_base" / sha / nom) != h:
                err.append(f"copie de ligne de base {sha}/{nom} altérée")
    # l'annulaire droit de la PR A, déclaré contre 5c91e7a, est bien l'écart entre les copies 5c91e7a et b1ea430 de
    # mesures_b5.json (la base où il est entré ; FR3DV2-29 : la base courante a changé depuis)
    for p, dd in co.DELTAS_DECLARES_5C91E7A.items():
        if co.ligne_de_base(p) == co.LIGNE_DE_BASE:
            continue
        fa = dict(co._feuilles(co.lire_json(RACINE / co.DOSSIER_LIGNE_DE_BASE / p.replace("/", "__"))))
        fb = dict(co._feuilles(co.lire_json(RACINE / "fr3d/ligne_de_base" / co.BASE_ANNULAIRE_5C91E7A
                                            / p.replace("/", "__"))))
        for s, (v0, v1) in dd.items():   # pas `b` : c'est l'objet du build dans cette fonction
            c = tuple(s.split("/"))
            if (fa.get(c), fb.get(c)) != (v0, v1):
                err.append(f"{p} : {s} : {fa.get(c)} -> {fb.get(c)} entre {co.LIGNE_DE_BASE} et {co.BASE_ANNULAIRE_5C91E7A}, "
                           f"déclaré {v0} -> {v1}")
    for p in co.SCENES:
        sha = co.ligne_de_base(p)
        sums = co.sommes_ligne_de_base(RACINE, sha)
        if p not in sums:
            err.append(f"{p} : absent de la ligne de base {sha}")
            continue
        h, nom = sums[p]
        base = RACINE / co.dossier_ligne_de_base(p)
        if co.sha256(base / nom) != h:
            continue   # copie altérée : déjà signalée
        if arts[p] is None:
            continue
        # écarts déclarés : ceux de la PR A (l'annulaire), et ceux que la scène a mesurés dans le même passage (PR B :
        # section avant_apres, chacun avec sa cause) — l'« avant » doit valoir la ligne de base, l'« après » l'artefact
        deltas = dict(co.DELTAS_DECLARES.get(p, {}))
        mesures = {s: (d["avant"], d["apres"]) for s, d in (arts[p].get("avant_apres") or {}).get("deltas", {}).items()
                   if d["avant"] != d["apres"]}
        deltas.update(mesures)
        # cadrage : scènes remontées en PR B, et depuis la passe du pied toute scène vivante (cadre sur l'ossature) ;
        # jamais une scène gelée (son artefact ne bouge pas du tout : étape 8 — 5.)
        cadrage = co.CADRAGE if p not in co.GELES else ()
        r = co.ecarts_ligne_de_base(co.lire_json(base / nom), arts[p], co.AJOUTS + co.AJOUTS_PAR_ARTEFACT.get(p, ()),
                                    deltas, cadrage)
        lignes.append(f"{p} (base {sha}) : {r['ajouts']} champ(s) ajouté(s), {len(r['declares'])} écart(s) déclaré(s) (dont "
                      f"{sum(1 for s, _, _ in r['declares'] if s in mesures)} mesurés avant / après dans la scène), "
                      f"{len(r['cadrage'])} cadrage(s) de planche, {len(r['non_declares'])} non déclaré(s)")
        lignes += [f"    CADRAGE {s} : {a} -> {v} ({co.CAUSE_CADRAGE[:70]}…)" for s, a, v in r["cadrage"]]
        lignes += [f"    DÉCLARÉ {s} : {a} -> {v} ({(co.CAUSE_TALON if s.startswith('sol/point_bas') else co.CAUSE_ANNULAIRE)[:60]}…)" for s, a, v in r["declares"]
                   if s in co.DELTAS_DECLARES.get(p, {})]
        err += [f"{p} : {s} : {a} -> {v} (écart non déclaré à la ligne de base {sha})"
                for s, a, v in r["non_declares"]]
        for s in co.DELTAS_DECLARES.get(p, {}):
            if s not in {x[0] for x in r["declares"]}:
                err.append(f"{p} : écart déclaré {s} {co.DELTAS_DECLARES[p][s]} non constaté")
    bases = ", ".join(f"{sha} pour {p.rsplit('/', 1)[-1]}" for p, sha in sorted(co.LIGNES_DE_BASE.items()))
    etape(f"étape 8 — 6. ligne de base {co.LIGNE_DE_BASE} ({bases}) : aucun chiffre ne bouge hors des écarts déclarés",
          lignes, err)

    # --- 3. symétrie miroir de B5, mesure par mesure
    b5 = arts["fr3d/articulations/mesures_b5.json"]
    if b5 is not None:
        lignes, err = co.controle_symetrie_b5(b5)
        etape(f"étape 8 — 3. B5 miroir exact : mesures gauche = droite, mouvement par mouvement (tolérance de calcul "
              f"{co.TOLERANCE_SYMETRIE_CM} cm)", lignes, err)

        # --- 5bis. ce que les scènes historiques possédaient encore, mesuré dans la scène pivot
        coude = arts["fr3d/articulations/mesures_b3_coude.json"]
        lignes, err = [], []
        for c in COTES:
            ap = (b5.get("b3_scene_pivot") or {}).get(c, {}).get("angle_port_deg")
            ref = coude["angle_de_port_deg"][c]["futs_deg"]
            lignes.append(f"{c} : angle de port de B3 dans la scène pivot {ap}° ; scène historique {ref}°")
            if ap is None or abs(ap - 15.0) > 0.5:
                err.append(f"{c} : angle de port {ap}° hors de 15° ± 0,5°")
            elif abs(ap - ref) > 1e-3:
                err.append(f"{c} : angle de port {ap}° ≠ scène historique {ref}°")
        j = b5["repos"]["jeu_main_cuisse"]
        lignes.append("jeu main–hanche « avant » (main de Dummy 13) : " + ", ".join(
            f"{c} {j[c]['avant_dummy13']['cuisse_cm']} cm" for c in COTES) + " — ancre du contrôle B5 8 (scène gelée)")
        etape("étape 8 — 5bis. angle de port de B3 et jeu main–hanche mesurés dans la scène pivot (scene_mains)",
              lignes, err)

    # --- 2. vue de chaque planche publiée
    lignes, err, n = vues.controler(RACINE)
    etape(f"étape 8 — 2. vue de chaque planche publiée mesurée sur sa caméra ({n['planches']} planches, {n['passes']} "
          f"passes ; caméras relevées {n['relevees']}, reconstruites {n['reconstruites']}) : vue déclarée et légende "
          "concordent", lignes, err)
    controles_etape8_prb(etape, arts)
    controles_etape8_prc(etape)


def controles_etape8_prc(etape):
    """FR3DV2-4 étape 8, PR C (docs/FR3DV2-4-etape8-pr-c.md) : vue triée des dégagements (une vue de la table, pas une
    donnée), écarts « indéterminée » bornés sur la ligne de la table, cadre de chaque planche nouvelle calculé sur
    l'ossature (aucune pièce provisoire), planches publiées des passes 1 à 9 intactes."""
    from fr3d.checks import degagement as cd
    from fr3d.render import cadrage as cg
    from fr3d.render import publiees, vues

    # --- 11. vue triée + bornes des « indéterminée »
    lignes, err = [], []
    t = co_lire(RACINE / cd.TABLE)
    f = RACINE / cd.VUE
    if not f.is_file() or f.read_text(encoding="utf-8").replace("\r\n", "\n") != cd.vue_texte(t):
        err.append(f"{cd.VUE} absente ou différente de la table : python -m fr3d.checks.degagement --ecrire")
    lignes.append(f"{cd.VUE} : {len(list(cd.entrees(t)))} lignes, du plus serré au plus large, régénérées depuis "
                  f"{cd.TABLE} (une vue, pas une donnée)")
    lignes.append(f"règle de la borne : {cd.REGLE_BORNE}")
    feuilles_table = {}
    for e in cd.entrees(t):
        if isinstance(e["avant_apres"], dict):
            for m, d in e["avant_apres"].items():
                if isinstance(d, dict):
                    feuilles_table[f"degagement/{e['module']}/{e['cote']}/{e['mouvement']}/{cd.FEUILLE_MESURE[m]}"] = d
    for x in cd.indeterminees(RACINE):
        dans = feuilles_table.get(x["feuille"])
        ou = (f"ligne de la table : « {dans['libelle']} »" if dans else "hors de la table (pas une section degagement)")
        lignes.append(f"{x['artefact']} : {x['feuille']} : {x['avant']} -> {x['main_b5']} -> {x['apres']} (main "
                      f"{x['part_main']:+.4f}, miroir {x['part_miroir']:+.4f}) — {x['libelle']} ; {ou}")
        if x["feuille"].startswith("degagement/") and (dans is None or dans.get("libelle") != x["libelle"]):
            err.append(f"{x['feuille']} : la ligne de la table ne porte pas « {x['libelle']} »")
    etape("étape 8 — 11. vue triée des dégagements (une vue de la table) ; chaque écart « indéterminée » écrit avec "
          "sa borne, sur la ligne de la table", lignes, err)

    # --- 12. cadre des planches : calculé sur l'ossature, jamais sur une pièce provisoire
    lignes, err = [], []
    n_hist, n_ok = 0, 0
    for passe, (art, cles) in sorted(vues.CAMERAS.items()):
        if passe in cg.PASSES_HISTORIQUES:
            n_hist += len(cles)
            continue
        for fichier, cle in sorted(cles.items()):
            if isinstance(cle, tuple) and cle[0] == vues.ENSEMBLE:
                lignes.append(f"{passe}/{fichier} : ensemble de {len(cle[1])} vues, cadre de chacune contrôlé")
                continue
            a_, k_ = cle if isinstance(cle, tuple) else (art, cle)
            cam = (co_lire(RACINE / a_).get("cameras", {}) if a_ and (RACINE / a_).is_file() else {}).get(k_)
            e_ = cg.controler_camera(f"{passe}/{fichier}", cam)
            err += e_
            if cam and not e_:
                n_ok += 1
                c = cam["cadre"]
                lignes.append(f"{passe}/{fichier} : cadre sur l'ossature ({c['sources']} sources, {c['points']} points, "
                              f"aucune pièce provisoire), échelle {c['echelle_cm']} cm, figure à "
                              f"{c['marge_figure_px']['min']} px du bord (>= {cg.MARGE_MIN_PX})")
    lignes.insert(0, f"règle : {cg.REGLE}")
    lignes.insert(1, f"{n_hist} planches des passes 1 à 9 et FR3DV2-15 : cadre historique (pièces de Dummy 13), "
                     f"publiées et gelées, jamais re-rendues ; {n_ok} planches nouvelles cadrées sur l'ossature")
    etape("étape 8 — 12. cadre de chaque planche nouvelle calculé sur l'ossature, marge minimale mesurée ; aucun cadre "
          "ne dépend d'une pièce provisoire", lignes, err)

    # --- 13. planches publiées des passes 1 à 9 : intactes (empreinte de chaque PNG et de chaque -web.jpg)
    lignes, err = publiees.controler(RACINE)
    etape("étape 8 — 13. planches publiées des passes 1 à 9 intactes (aucun re-rendu en place)", lignes, err)


def co_lire(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


N_LIGNES_DELTAS = 30


def controles_etape8_prb(etape, arts: dict):
    """FR3DV2-4 étape 8, PR B (docs/FR3DV2-4-etape8-pr-b.md) : avant / après dans la même scène, chaque écart avec sa
    cause ; asymétrie résiduelle après le miroir ; table des dégagements ; non-régression chiffre par chiffre. Le côté
    GAUCHE est la référence de chaque chiffre rapporté ; le droit est publié dans les artefacts."""
    from fr3d.checks import degagement as cd
    from fr3d.checks import ossature as co
    vivantes = [p for p, a in co.SCENES.items() if p in co.SECTIONS_MESUREES and arts.get(p) is not None]

    # --- 7. avant / après, dans le même passage
    lignes, err = [], []
    for p in vivantes:
        l_, e_ = co.controle_avant_apres(p, co.lire_json(RACINE / co.copie_ligne_de_base(p)), arts[p],
                                         co.AJOUTS_PAR_ARTEFACT.get(p, ()))
        lignes += l_
        err += e_
        dd = (arts[p].get("avant_apres") or {}).get("deltas", {})
        gauche = [(s, d) for s, d in sorted(dd.items()) if d["cote"] in ("L", None) and "total" in d and d["total"]]
        for s, d in gauche[:N_LIGNES_DELTAS]:
            lignes.append(f"    G {s} : {d['avant']} -> {d['apres']} ({d['cause']} ; main {d['part_main']:+.4f}, "
                          f"miroir {d['part_miroir']:+.4f})")
        if len(gauche) > N_LIGNES_DELTAS:
            lignes.append(f"    … {len(gauche) - N_LIGNES_DELTAS} autres chiffres du côté gauche / du tronc (artefact, "
                          "section avant_apres)")
        nd = sum(1 for d in dd.values() if d["cote"] == "R")
        lignes.append(f"    côté droit : {nd} feuille(s) qui bougent, publiées dans l'artefact (pas la référence)")
    etape("étape 8 — 7. avant / après mesurés dans le même passage : l'avant reproduit la ligne de base, chaque écart "
          "porte sa cause (main, miroir ou indéterminée)", lignes, err)

    # --- 8. asymétrie résiduelle (après le miroir) : seule cause admissible, le modèle (pièce centrale de Dummy 13)
    lignes, err = [], []
    for p in vivantes:
        if arts[p].get("ossature", {}).get("droite") != "miroir":
            err.append(f"{p} : côté droit en « {arts[p].get('ossature', {}).get('droite')} » : une asymétrie n'y est pas "
                       "attribuable (la figurine n'est pas symétrique)")
            continue
        asy = co.asymetrie_residuelle(p, arts[p])
        par = {k: sum(1 for x in asy if x["cause"] == k) for k in ("modèle", "indéterminée")}
        lignes.append(f"{p} : {len(asy)} mesure(s) G ≠ D au-delà de {co.TOLERANCE_SYMETRIE_CM} cm — modèle "
                      f"{par['modèle']}, indéterminée {par['indéterminée']}")
        lignes += [f"    {x['mesure']} : G {x['G']} / D {x['D']} (écart {x['ecart']}) — {x['cause']} "
                   f"({x['paire_G']} | {x['paire_D']})" for x in asy[:N_LIGNES_DELTAS]]
    etape("étape 8 — 8. asymétrie résiduelle après le miroir : chaque écart G / D porte sa cause (modèle = pièce "
          "centrale de Dummy 13 ; sinon indéterminée, valeur écrite)", lignes, err)

    # --- 9. table des dégagements (FR3DV2-24)
    lignes, err = [], []
    try:
        t = cd.construire_table(RACINE)
    except KeyError as e:
        etape("étape 8 — 9. table des dégagements", [], [f"section degagement absente : {e}"])
        return
    f = RACINE / cd.TABLE
    if not f.is_file() or co.lire_json(f) != co.normaliser(t):
        err.append(f"{cd.TABLE} périmée ou absente : python -m fr3d.checks.degagement --ecrire")
    from fr3d.articulations import a1_lombaire, a4_cou, b2_epaule, b4_poignet
    attendus = {"A1_lombaire": {"centre": [m.nom for m in a1_lombaire.MOUVEMENTS]},
                "A4_cou": {"centre": [m.nom for m in a4_cou.MOUVEMENTS]},
                "B2_epaule": {c: [m.nom for m in b2_epaule.MOUVEMENTS] for c in COTES},
                "B3_coude": {c: ["flexion"] for c in COTES},
                "B4_poignet": {c: [m.nom for m in b4_poignet.MOUVEMENTS] for c in COTES}}
    from fr3d.checks import main as cm_b5
    contacts, autres = cm_b5.separer_contacts_attendus(cd.controler(t, attendus))
    err += autres
    lignes += [f"contact attendu et documenté ({cm_b5.DOC_LIMITES}) : {e}" for e in contacts]
    r = cd.resume(t)
    lignes.append(f"{cd.TABLE} : {r['entrees']} entrées (module / côté / mouvement / paire), dont {r['etendues']} au "
                  f"format étendu (A1, A4, B2, B3, B4 : témoins, normale, course entière) ; poses combinées "
                  f"{r['combinees']} ; minimum avant la butée {r['minimum_au_milieu']}")
    lignes.append(f"nature : radiale {r['radiales']}, locale {r['locales']} ; conditionnelles {r['conditionnelles']} ; "
                  f"provisoires (pièce D13_*) {r['provisoires']} ; sous l'incertitude du centre de hanche "
                  f"(± {t['incertitude_hanche_cm']} cm) {r['sous_incertitude']}")
    lignes.append("vue triée, les 15 plus serrées du côté gauche et du tronc (une vue, pas la donnée) :")
    vue = [e for e in cd.vue_triee(t) if e["cote"] in ("L", "centre")]
    for e in vue[:15]:
        lignes.append(f"    {e['cm']} cm — {e['module']} {e['cote']} {e['mouvement']} : {e['paire']} ; {e['nature']}, "
                      f"{e['classe']}{', PROVISOIRE' if e['provisoire'] else ''}"
                      f"{', SOUS INCERTITUDE HANCHE' if e['incertitude_hanche']['sous_incertitude'] else ''} ; "
                      f"par coque {e['partage']['par_coque_cm']} cm")
    etape("étape 8 — 9. table des dégagements pour FR3DV2-24 : témoins et normale en repère d'os, nature, course "
          "entière et poses combinées, condition, provisoire, partage moitié-moitié, incertitude de hanche", lignes, err)

    # --- 10. non-régression chiffre par chiffre (côté gauche ; scène ; cause)
    from fr3d.articulations import a1_lombaire as A1
    from fr3d.articulations import jambe as J
    from fr3d.checks import colonne as ccol
    lignes, err = [], []
    torse, sommet = A1.repere_ossature("torse")[2], A1.repere_ossature("sommet")[2]
    ch = ccol.chaine_hauteur(A1.hauteur_hanche(), A1.centre()[2], torse, sommet)
    lignes.append(f"hauteur {ch['hauteur_cm']:.2f} cm ; hanche -> base du thorax {ch['segments_cm']['colonne']:.2f} cm "
                  "(Python, chaîne verticale : la main n'y entre pas) — cause : aucune")
    if abs(ch["hauteur_cm"] - 160.0) > 0.005:
        err.append(f"hauteur {ch['hauteur_cm']} cm ≠ 160,00")
    if abs(ch["segments_cm"]["colonne"] - 22.91) > 0.005:
        err.append(f"hanche -> thorax {ch['segments_cm']['colonne']} cm ≠ 22,91")
    ds = J.distance_signee_genou_ligne()
    lignes.append(f"axe du genou {ds * 10:+.2f} mm de la ligne hanche–cheville (Python) — cause : aucune")
    suivis = (("fr3d/articulations/mesures_a1_a4.json", "epaule_rotation_interne/L/membre_tronc_cm",
               "rotation interne d'épaule, membre / tronc (scene_colonne_cou)"),
              ("fr3d/articulations/mesures_b2_b4.json", "epaule/L/rotation_interne/distances_cm/torse",
               "rotation interne d'épaule, membre / torse (scene_epaule_poignet)"),
              ("fr3d/articulations/mesures_b2_b4.json", "b3_dans_la_scene/L/extension_deg",
               "angle de port de B3, extension (scene_epaule_poignet)"),
              ("fr3d/articulations/mesures_c4.json", "sol/point_bas_global/z_cm", "point le plus bas (scene_orteils)"))
    for p, s, nom in suivis:
        if arts.get(p) is None:
            continue
        a, v, cause = co.avant_apres_de(arts[p], s)
        lignes.append(f"{nom} : {a} -> {v} ({cause})")
    for mv, r in sorted((arts.get("fr3d/articulations/mesures_c1_c3.json") or {}).get("butees", {}).get("C1_hanche", {})
                        .get("L", {}).items()):
        lignes.append(f"C1 {mv} : butée {r['butee_deg']}° (module, Python : la main n'y entre pas)")
    etape("étape 8 — 10. non-régression chiffre par chiffre, côté gauche, avec sa scène et sa cause", lignes, err)


def controles_main(b: Build, rapport: dict):
    """B5 main (FR3DV2-4 étape 7) : un contrôle par exigence — protocole de proportions (et son rouge sur la main de
    Dummy 13), couplage, butées, poing, pince, interpénétration, puis l'artefact de la scène (ossature entière)."""
    from fr3d.articulations import b5_main as B5
    from fr3d.checks import epaule
    from fr3d.checks import jambe as cj
    from fr3d.checks import main as cm
    from fr3d.exploration import dummy13
    if B5 not in implementes():
        return
    rapport["main"] = []

    def etape(titre, lignes, erreurs):
        for ligne in lignes:
            print(f"        {ligne}")
        b.etape(titre, erreurs)
        rapport["main"].append({"controle": titre, "mesures": lignes, "erreurs": erreurs})

    g = {p.nom[:-2]: p.maillage.miroir_x().empreinte() for p in B5.pieces("L")}
    etape("B5_main : le côté droit est le miroir exact du gauche, chaque phalange est une pièce nommée",
          [f"{len(g)} pièces comparées par empreinte ; phalanges : "
           + ", ".join(sorted(n for n in g if n.endswith(("_p1", "_p2", "_p3")) and "pouce" not in n)[:3]) + "…"],
          [f"{p.nom} n'est pas le miroir" for p in B5.pieces("R") if p.maillage.empreinte() != g[p.nom[:-2]]]
          + [f"phalange {d}_{ph} absente" for d in B5.DOIGTS for ph in B5.PHALANGES
             if f"FR2_sq_main_{d}_{ph}" not in g])

    # --- 1. proportions : protocole commité avant la mesure (docs/FR3DV2-4-etape7-b5.md § 1)
    sil = json.loads((RACINE / "fr3d/exploration/mesures_silhouette.json").read_text(encoding="utf-8"))
    ref = cm.reference(sil)
    m, d = cm.mesures_modele(), cm.mesures_dummy13(sil)
    rouge = cm.controle_proportions(d, ref)
    hh = cm.en_h(m)
    lignes = [f"référence : longueur {ref['longueur_cm']} ± {ref['tolerance_cm']} cm (silhouette, distance mesurée centre "
              f"du poignet -> bout du majeur, FR3DV2-29 § 9.2 ; la projection "
              f"{sil['details_silhouette']['longueur_main_le_long_de_l_axe']:.4f} cm n'est plus lue) ; "
              f"largeur <= {ref['largeur_max_cm']} cm "
              f"(ANSUR II, femmes) ; épaisseur <= {ref['epaisseur_max_cm']} cm (HYPOTHÈSE, source manquante)",
              f"contrôles croisés : 0,108 H = {ref['controles_croises_cm']['drillis_contini_0_108_H']} cm ; ANSUR II "
              f"{ref['controles_croises_cm']['ansur_ii_femmes']} cm",
              f"B5 : longueur {m['longueur_cm']} cm ({hh['longueur_H']} H), largeur de paume {m['largeur_paume_cm']} cm "
              f"({hh['largeur_paume_H']} H), épaisseur {m['epaisseur_paume_cm']} cm ({hh['epaisseur_paume_H']} H)",
              f"Dummy 13 (rouge attendu) : longueur {d['longueur_cm']} cm, épaisseur {d['epaisseur_paume_cm']} cm -> "
              + " ; ".join(rouge)]
    err = cm.controle_proportions(m, ref)
    if not rouge:
        err.append("la règle ne rejette pas la main de Dummy 13 : elle ne contrôle rien")
    etape("B5 1. proportions de la main selon le protocole (longueur, largeur, épaisseur, fraction de H) ; rouge sur "
          "Dummy 13", lignes, err)

    # --- 2. couplage
    etape("B5 2. un degré de liberté par doigt : IPD/IPP 0,70 (Rijpkema & Girard), MCP/IPP 0,90 (choix de conception) ; "
          "pouce à deux degrés de liberté",
          [f"IPD = {B5.RAPPORT_IPD_IPP} IPP ; MCP = {B5.RAPPORT_MCP_IPP} IPP (choix de conception, aucun couplage "
           f"anatomique fixe) ; pouce : CMC en selle à deux axes (flexion-extension, abduction-adduction, FR3DV2-26 "
           f"§ 10) + flexion (IP = {B5.RAPPORT_IP_MCP_POUCE:.3f} MCP) ; écartement à la MCP des quatre doigts"],
          B5.controles_propres("L")
          + ([] if {m_.nom for m_ in B5.MOUVEMENTS} >= {"pouce_cmc_flexion", "pouce_cmc_abduction", "pouce_flexion"}
             else ["pouce : il faut la CMC à deux axes et la flexion"])
          + [f"{d} : pas d'écartement à la MCP" for d in B5.DOIGTS
             if f"{d}_ecartement" not in {m_.nom for m_ in B5.MOUVEMENTS}])

    # --- 3. butées mesurées (boucle générale du build : rapport["modules"]["B5_main.<côté>"])
    bt = _butees(rapport, "B5_main")
    ms = {c: [amplitudes.Mesure(a["mouvement"], a["cible_deg"], a["butee_deg"])
              for a in rapport["modules"][f"B5_main.{c}"]["amplitudes"]] for c in COTES}
    lignes = [f"{c} : " + ", ".join(f"{k.replace('_flexion', '')} {v}°" for k, v in bt[c].items() if k.endswith("flexion")
                                    and k.startswith(("majeur", "pouce"))) + " ; extensions "
              + ", ".join(sorted({f'{v}°' for k, v in bt[c].items() if k.endswith('extension')})) for c in COTES]
    err = cm.controle_butees(ms["L"]) + cm.controle_butees(ms["R"])
    err += [f"{k} : L {bt['L'][k]}° != R {bt['R'][k]}°" for k in bt["L"] if bt["L"][k] != bt["R"].get(k)]
    etape("B5 3. butées MCP 90°, IPP 100°, IPD 70° (AMA, actives) à +1° au plus ; extension à 0° (pas d'hyperextension) ; "
          "G = D", lignes, err)

    # --- 4. poing
    po = cm.poing("L", butees=bt["L"])
    inter = cm.interpenetrations(cm.poser(cm.pose_poing(po)))
    lignes = [f"{dg} : fin de course t = {r['t_fin_deg']}° ({r['arret']}) ; MCP {r['angles_deg']['mcp']}° / IPP "
              f"{r['angles_deg']['ipp']}° / IPD {r['angles_deg']['ipd']}° face aux cibles 90 / 100 / 70°"
              for dg, r in po.items()] + [f"interpénétrations au poing : {inter or 'aucune'}"]
    etape("B5 4. poing : la paume l'emporte sur les cibles (angles rapportés, pas substitués) ; aucune interpénétration",
          lignes, [f"poing : {x}" for x in inter])

    # --- 5. pince bout à bout, résolue, à trois longueurs
    lignes, err = [], []
    for k in (1.0, 0.9, 1.1):
        p = B5.avec_longueur(B5.PARAMS.longueur_main * k)
        s = cm.resoudre_pince("L", p)
        inter = cm.interpenetrations(cm.poser(cm.pose_pince(s), "L", p))
        dans = cm.controle_pince_dans_butees(s, p)
        rax = B5.rotation_axiale_cmc(s["cmc_flexion_deg"], s["cmc_abduction_deg"], p)
        lignes.append(f"longueur × {k} : résidu {s['residu_cm']} cm ; index t {s['t_index_deg']}° ; pouce CMC flexion "
                      f"{s['cmc_flexion_deg']}° / abduction {s['cmc_abduction_deg']}° (depuis le neutre), rotation "
                      f"axiale conjointe {rax:.2f}° (repère du trapèze), flexion {s['flexion_pouce_deg']}° ; bouts à {s['distance_bouts_cm']} cm, "
                      f"face à face {s['face_a_face_deg']}° ; dans les butées : {'oui' if not dans else dans} ; "
                      f"interpénétrations {inter or 'aucune'}")
        if not s["exacte"]:
            err.append(f"× {k} : pas de pince (résidu {s['residu_cm']} cm)")
        err += [f"× {k} : {x}" for x in dans if s["exacte"]]
        if s["face_a_face_deg"] >= 90.0:
            err.append(f"× {k} : contact hors des bouts (face à face {s['face_a_face_deg']}°)")
        if s["distance_bouts_cm"] <= cm.PLANCHER_CM:
            err.append(f"× {k} : bouts en contact dur")
        err += [f"× {k} : {x}" for x in inter]
    lignes.append("pince pulpe contre pulpe : impossible sous ce couplage (IPD tendue exigée) — dette FR3DV2-16")
    borne_rot = B5.PARAMS.butee_rotation_axiale_deg
    lignes.append("CMC : axes de Crisco 2015 (FR3DV2-27 § 16.3, hypothèses H1-H4), plus de loi de couplage ; rotation "
                  "axiale conjointe, butée " + ("PAS DE SOURCE (§ 16.2) : aucune" if borne_rot is None
                                                else f"±{borne_rot}°"))
    etape("B5 5. pince pouce–index bout à bout, résolue dans les butées (CMC à deux axes de Crisco), qui "
          "survit à ± 10 % de longueur", lignes, err)

    # --- 5 bis. oppositions pouce -> annulaire / auriculaire (FR3DV2-26 § 10.10), rapportées à part de la pince.
    # § 10.11 (Pepper) : rattaché à FR3DV2-27 (arche palmaire, mobilité des métacarpiens 4 et 5). L'issue de chaque cas
    # est écrite dans cm.OPPOSITIONS_ATTEINTES (échec attendu ou atteinte exigée) ; chaque manquement est écrit en
    # ligne ; un échec attendu qui PASSE et une atteinte exigée qui échoue sont tous deux des erreurs.
    lignes, err = [], []
    for d in cm.DOIGTS_OPPOSITION:
        for k in cm.LONGUEURS_OPPOSITION:
            p = B5.avec_longueur(B5.PARAMS.longueur_main * k)
            s = cm.resoudre_opposition(d, "L", p)
            manque = cm.controle_opposition(s, p)
            statut = ("atteinte exigée" if cm.OPPOSITIONS_ATTEINTES.get((d, k)) else "échec attendu") + " (FR3DV2-27)"
            lignes.append(f"pouce -> {d}, × {k} : résidu {s['residu_cm']} cm ; t {s['t_index_deg']}° ; CMC flexion "
                          f"{s['cmc_flexion_deg']}° / abduction {s['cmc_abduction_deg']}° ; flexion du pouce "
                          f"{s['flexion_pouce_deg']}° ; face à face {s['face_a_face_deg']}° ; {statut} : "
                          f"{'; '.join(manque) or 'AUCUN MANQUEMENT'}")
            e = cm.ecart_opposition_attendue(d, k, manque)
            if e:
                err.append(e)
    etape("B5 5 bis. oppositions pouce -> annulaire et pouce -> auriculaire, pulpe à pulpe (face à face < 90°) : cas "
          "attendus en échec, et cas exigés atteints (cm.OPPOSITIONS_ATTEINTES ; FR3DV2-27 « Arche palmaire et "
          "mobilité des métacarpiens 4 et 5 » ; un échec attendu qui passe ou un cas exigé qui échoue est une erreur)",
          lignes, err)

    # --- 6. interpénétration (binaire) : repos (pouce au neutre) et CMC du pouce aux quatre coins de ses butées
    lignes, err = [f"exclusions ({len(cm.exclusions('L'))} paires d'os qui partagent un axe), écrites dans "
                   f"{cm.ARTEFACT}"], []
    bp = B5.bornes_pouce()
    coins = [(f"CMC flexion {fe:+g}° / abduction {aa:+g}°", {"pouce": {"cmc_flexion": fe, "cmc_abduction": aa}})
             for fe in bp["cmc_flexion"] for aa in bp["cmc_abduction"]]
    for nom, pose in [("repos", None)] + coins:
        x = cm.interpenetrations(cm.poser(pose))
        lignes.append(f"{nom} : {x or 'aucune'}")
        err += [f"{nom} : {y}" for y in x]
    etape("B5 6. aucune interpénétration : un doigt ne traverse ni la paume ni son voisin (exclusions écrites)", lignes,
          err)

    # --- 7. scène
    chemin = RACINE / cm.ARTEFACT
    if not chemin.is_file():
        etape("B5 7. artefact de scène", [], [f"artefact absent ({cm.ARTEFACT}) : fr3d/blender/scene_mains.py"])
        return
    art = json.loads(chemin.read_text(encoding="utf-8"))
    err = []
    if art.get("parametres") != cm.parametres_scene():
        err.append(f"artefact {cm.ARTEFACT} périmé : paramètres changés, relancer la scène")
    if art.get("ossature", {}).get("reglages") != dummy13.reglages_dict():
        err.append(f"artefact {cm.ARTEFACT} périmé : réglages de l'ossature changés")
    if art.get("ossature", {}).get("coques_dans_la_scene"):
        err.append(f"coques dans la scène : {art['ossature']['coques_dans_la_scene']}")
    if art.get("exclusions") != {c: cm.exclusions(c) for c in COTES}:
        err.append("liste d'exclusions de l'artefact différente du code")
    if art.get("butees_modules_deg", {}).get("B5_main") != bt:
        err.append("butées de la scène différentes de celles du build")
    # FR3DV2-29 passe 4 : un contact attendu et documenté (cm.CONTACTS_ATTENDUS, tenu par la mesure) n'est pas une erreur
    attendues, autres = cm.separer_contacts_attendus(art.get("erreurs", []))
    err += [f"scène : {e}" for e in autres]
    err += cm.controle_contacts_attendus(RACINE, art)
    etape("B5 7. artefact de scène à jour, sans erreur, sans coque ; exclusions et butées identiques au build",
          [f"{cm.ARTEFACT}, Blender {art.get('blender')}"]
          + [f"contact attendu et documenté ({cm.DOC_LIMITES}) : {e}" for e in attendues], err)

    coude = json.loads((RACINE / "fr3d/articulations/mesures_b3_coude.json").read_text(encoding="utf-8"))
    lignes, err = [], []
    for c in COTES:
        j = art["repos"]["jeu_main_cuisse"][c]
        ref_c = coude["jeu_main_hanche"]["coude"][c]["jeu_main_hanche_cm"]
        lignes.append(f"{c} : main–cuisse avant (Dummy 13) {epaule.cm_h(j['avant_dummy13']['cuisse_cm'])} "
                      f"({j['avant_dummy13']['paire_cuisse']}), après (B5) {epaule.cm_h(j['apres_b5']['cuisse_cm'])} "
                      f"({j['apres_b5']['paire_cuisse']}) ; main–corps après {epaule.cm_h(j['apres_b5']['corps_cm'])} "
                      f"({j['apres_b5']['paire_corps']})")
        if abs(j["avant_dummy13"]["cuisse_cm"] - ref_c) > 1e-3:
            err.append(f"{c} : la mesure « avant » ({j['avant_dummy13']['cuisse_cm']}) ne reproduit pas "
                       f"mesures_b3_coude.json ({ref_c}) : avant / après non comparables")
        if j["apres_b5"]["cuisse_cm"] is None or j["apres_b5"]["cuisse_cm"] < dummy13.JEU_MAIN_HANCHE_MIN_CM:
            err.append(f"{c} : jeu main–cuisse {j['apres_b5']['cuisse_cm']} cm < {dummy13.JEU_MAIN_HANCHE_MIN_CM} cm")
    lignes.append(f"repos : contacts main / corps {art['repos']['contacts_main_corps'] or 'aucun'} ; point bas "
                  f"{art['repos']['sol']}")
    etape("B5 8. jeu main–cuisse au repos mesuré avec la nouvelle main, avant / après (la paire de l'étape 4 reproduite)",
          lignes, err + [f"repos : contact {x}" for x in art["repos"]["contacts_main_corps"]])

    # « avant » (main de Dummy 13) contre l'étape 3 telle qu'à la ligne de base (copie gelée : depuis la PR B de l'étape
    # 8, mesures_b2_b4.json publie la scène avec B5) ; « après » contre mesures_b2_b4.json rejouée avec B5 et le miroir
    from fr3d.checks import ossature as co
    b24 = co.lire_json(RACINE / co.copie_ligne_de_base(epaule.ARTEFACT))
    b24_b5 = json.loads((RACINE / epaule.ARTEFACT).read_text(encoding="utf-8"))
    lignes, err = [], []
    for c in COTES:
        for mv, r in art["poignet_b4"]["apres_b5"][c].items():
            av = art["poignet_b4"]["avant_dummy13"][c][mv]
            ref3 = b24["poignet"][c][mv]
            if b24_b5.get("ossature", {}).get("main") == "b5":
                for k in ("main_avant_bras", "poignet_corps", "main_corps"):
                    v3 = b24_b5["poignet"][c][mv]["distances_cm"][k]
                    if abs(r["distances_cm"][k] - v3) > 1e-3:
                        err.append(f"{c} {mv} {k} : scène des mains {r['distances_cm'][k]} != scène de l'étape 3 rejouée "
                                   f"avec B5 {v3}")
            lignes.append(f"{c} {mv} {r['butee_deg']}° : main / avant-bras {av['distances_cm']['main_avant_bras']} -> "
                          f"{r['distances_cm']['main_avant_bras']} cm ; poignet / corps {av['distances_cm']['poignet_corps']}"
                          f" -> {r['distances_cm']['poignet_corps']} ; main / corps {av['distances_cm']['main_corps']} -> "
                          f"{r['distances_cm']['main_corps']} ({r['paires_les_plus_proches']['main_corps']})")
            if r["butee_deg"] != b24["butees_modules_deg"]["B4"][c][mv]:
                err.append(f"{c} {mv} : butée de B4 changée")
            for k in ("main_avant_bras", "poignet_corps", "main_corps"):
                if abs(av["distances_cm"][k] - ref3["distances_cm"][k]) > 1e-3:
                    err.append(f"{c} {mv} {k} : « avant » {av['distances_cm'][k]} != étape 3 {ref3['distances_cm'][k]}")
                if r["distances_cm"][k] is None or r["distances_cm"][k] <= cm.PLANCHER_CM:
                    err.append(f"{c} {mv} {k} : contact avec la nouvelle main")
            # jeux main / avant-bras du poignet inchangés par la nouvelle main (la paume ne s'approche pas de B4)
            if abs(r["distances_cm"]["main_avant_bras"] - av["distances_cm"]["main_avant_bras"]) > 1e-3:
                err.append(f"{c} {mv} : jeu main / avant-bras {av['distances_cm']['main_avant_bras']} -> "
                           f"{r['distances_cm']['main_avant_bras']} cm ({r['paires_les_plus_proches']['main_avant_bras']})")
    etape("B5 9. poignet B4 intact : butées et jeux main / avant-bras inchangés avec la nouvelle main (avant = étape 3 "
          "reproduite)",
          lignes, err)

    lignes = [f"{nom}, {nb} : contacts main / corps {r['contacts_main_corps'] or 'aucun'} ; point bas "
              f"{r['sol']['z_cm']} cm ({r['sol']['piece']})" for nom, x in art["poses"].items() for nb, r in x["bras"].items()]
    err = [f"{nom} {nb} : {y}" for nom, x in art["poses"].items() for nb, r in x["bras"].items()
           for y in r["contacts_main_corps"]]
    err += [f"{nom} {nb} : sous le sol" for nom, x in art["poses"].items() for nb, r in x["bras"].items()
            if r["sol"]["z_cm"] < 0]
    etape("B5 10. main ouverte, poing, pince sur le corps entier (coude à 90° ; bras écartés de 20°) : aucun contact, "
          "rien sous z = 0", lignes, err)

    attendus = {"B5_main": sorted(bt["L"])}
    contacts, err = cm.separer_contacts_attendus(cj.controle_degagement(art.get("degagement", {}), attendus))
    if art.get("degagement") != cj.degagement(art["butees"], cj.H, ("B5_main",)):
        err.append("section degagement différente des mesures de butée")
    dmin = min(((e["cm"], k, e["paire"]) for k, e in art["degagement"]["B5_main"]["L"].items()
                if e["cm"] is not None and e["cm"] > 0), key=lambda x: x[0])
    etape("B5 11. dégagement par butée pour FR3DV2-24 (cm et fraction de H, paire nommée, exclusions écrites)",
          [f"{len(bt['L'])} butées par côté ; la plus serrée hors contact attendu : {dmin[1]} {dmin[0]} cm ({dmin[2]})"]
          + [f"contact attendu et documenté ({cm.DOC_LIMITES}) : {e}" for e in contacts], err)


def controles_orteils(b: Build, rapport: dict):
    """C4 orteils (FR3DV2-4 étape 6) : un contrôle par exigence, sur le module, la mesure du pied et l'artefact de la
    scène (ossature entière)."""
    from fr3d.articulations import c3_cheville as C3
    from fr3d.articulations import c4_orteils as C4
    from fr3d.articulations import jambe as J
    from fr3d.checks import jambe as cj
    from fr3d.checks import orteils as co
    from fr3d.exploration import dummy13
    from fr3d.exploration import pied as P
    from fr3d.checks.orteils import sol_pieces_au_repos_et_aux_butees
    rapport["orteils"] = []

    def etape(titre, lignes, erreurs):
        for ligne in lignes:
            print(f"        {ligne}")
        b.etape(titre, erreurs)
        rapport["orteils"].append({"controle": titre, "mesures": lignes, "erreurs": erreurs})

    g = {p.nom[:-2]: p.maillage.miroir_x().empreinte() for p in C4.pieces("L")}
    etape("C4_orteils : le côté droit est le miroir exact du gauche", [f"{len(g)} pièces comparées par empreinte"],
          [f"{p.nom} n'est pas le miroir" for p in C4.pieces("R") if p.maillage.empreinte() != g[p.nom[:-2]]])

    # --- 1. tête des métatarsiens : la décision rejouée depuis les profils de coupe
    lire = lambda p: json.loads((RACINE / p).read_text(encoding="utf-8"))  # noqa: E731
    if not (RACINE / P.ARTEFACT).is_file():
        etape("C4 1. tête des métatarsiens", [], [f"artefact absent ({P.ARTEFACT}) : fr3d/blender/mesure_pied.py"])
    else:
        ap = lire(P.ARTEFACT)
        an = P.analyser(ap["profils"], J.cheville("L")[0])
        d = an["decision"]
        textes = {f: (RACINE / f).read_text(encoding="utf-8") for f in co.TEXTES_TETE}
        lignes = [f"verdict : {d['verdict']} — {d['texte']}"]
        for c, e in sorted(d["par_cote"].items()):
            lignes.append(f"{c} : {e['etat']} ({e.get('raison') or ''}) ; renflement latéral {e['tete_5']} ± {e['u5']} cm")
        for c, p in sorted(an["pli"].items()):
            lignes.append(f"{c} : pli à la racine des orteils y {p['y']} ± {p['u_cm']} cm ({p['f']} L), "
                          f"{p['distance_a_la_tete_cm']} cm devant la tête retenue")
        lignes.append(f"C3 : tete_metatarsiens_y = {C3.PARAMS.tete_metatarsiens_y}, z = {C3.PARAMS.tete_metatarsiens_z} "
                      "(hypothèse, dans l'épaisseur de l'avant-pied : "
                      + ", ".join(f"{c} {e['dessous_z']}..{e['dessus_z']}" for c, e in sorted(an["hauteur_tete"]["par_cote"].items())) + ")")
        etape("C4 1. tête des métatarsiens : décision rejouée (protocole commité avant la mesure), paramètre de C3",
              lignes, co.controle_pied(ap, an, C3.PARAMS.tete_metatarsiens_y, C3.PARAMS.tete_metatarsiens_z, textes))

    # --- 2. amplitudes
    bt = _butees(rapport, "C4_orteils")
    etape("C4 2. extension à 60° (+ ~1°), butée de flexion explicite à 0°, G = D",
          [f"{c} : extension {bt[c]['extension']}° (cible 60° ; 45° = minimum fonctionnel de la marche), flexion "
           f"{bt[c]['flexion']}° (butée à 0°, au jeu près)" for c in COTES], co.controle_amplitudes(bt))

    # --- 4a. sol, en Python, sans Blender : pièces des jambes au repos et à chaque butée de C4
    lignes, err = [], []
    for ou, z, piece in sol_pieces_au_repos_et_aux_butees(bt):
        lignes.append(f"{ou} : point le plus bas {z:.4f} cm ({piece})")
        if z < 0.0:
            err.append(f"{ou} : {piece} à z = {z:.4f} cm, sous le sol")
    etape("C4 4a. plan du sol : rien sous z = 0 (pièces des jambes, repos et butées de C4, Python)", lignes, err)

    # --- scène
    chemin = RACINE / co.ARTEFACT
    if not chemin.is_file():
        etape("C4 0. artefact de scène", [], [f"artefact absent ({co.ARTEFACT})"])
        return
    art = json.loads(chemin.read_text(encoding="utf-8"))
    err = []
    lignes_b5, err_b5 = empreinte_b5.controle_peremption(
        art, cj.parametres_scene(), co.ARTEFACT,
        f"artefact {co.ARTEFACT} périmé : paramètres de C1 à C4 changés, relancer la scène")
    err += err_b5
    if art.get("ossature", {}).get("reglages") != dummy13.reglages_dict():
        err.append(f"artefact {co.ARTEFACT} périmé : réglages de l'ossature changés")
    if art.get("ossature", {}).get("coques_dans_la_scene"):
        err.append(f"coques dans la scène : {art['ossature']['coques_dans_la_scene']}")
    err += [f"scène : {e}" for e in art.get("erreurs", [])]
    etape("C4 0. artefact de scène à jour, scène sans erreur", [f"{co.ARTEFACT}, Blender {art.get('blender')}"]
          + lignes_b5, err)

    lignes = [f"{c} {mv} {r['butee_deg']}° : {co.cm_h(r['distance_cm'])} ({r['paire']}, paire triviale du même pied) ; "
              f"butée sur {', '.join(r['butee_contact'])}" for c in COTES
              for mv, r in art["butees"]["C4_orteils"][c].items()]
    etape("C4 3. aucun contact os contre os à la butée, paire nommée, butée sur une surface dédiée (scène)", lignes,
          co.controle_scene(art["butees"], bt))

    lignes = [f"{ou} : {z} cm ({piece})" for ou, z, piece in co.points_bas(art["sol"])]
    err = co.controle_sol(art["sol"])
    if art["sol"] != co.section_sol(art["repos"], art["butees"], art["poses"]):
        err.append("section sol différente des mesures")
    etape("C4 4b. plan du sol : rien sous z = 0, au repos, à chaque butée, dans chaque pose (scène)", lignes, err)

    bm = {cle: _butees(rapport, cle) for cle in ("C1_hanche", "C2_genou", "C3_cheville", "C4_orteils")}
    lignes = []
    for nom, r in art["poses"].items():
        lignes.append(f"{nom} ({r['instant']}) : " + ", ".join(
            f"{c} tête {p['tete_metatarsiens']['dessous_z']} cm, bout des orteils {p['bout_orteils']['dessous_z']} cm, "
            f"talon {p['talon']['dessous_z']} cm" for c, p in sorted(r["sol"]["pieds"].items()))
            + f" ; corps décalé de {r['decalage_vertical_cm']} cm ; contacts {r['contacts_inattendus'] or 'aucun'}")
    etape("C4 5. poses d'acceptation : angles sourcés, chaque articulation sous sa butée, aucun contact, sol nommé",
          lignes, co.controle_poses(art["poses"], bm))

    err = cj.controle_degagement(art.get("degagement", {}), {"C4_orteils": ["extension", "flexion"]})
    if art.get("degagement") != cj.degagement(art["butees"], cj.H, ("C4_orteils",)):
        err.append("section degagement différente des mesures de butée")
    for k in ("axe", "sol"):
        if k not in art:
            err.append(f"clé « {k} » absente (FR3DV2-24 : l'axe et le sol, à part du maillage)")
    ax = art.get("axe", {}).get("L", {})
    etape("C4 6. dégagement par butée pour FR3DV2-24, axe et sol à part (mesures_c4.json)",
          [f"axe {ax.get('direction')} en {ax.get('centre')} ; amplitude {ax.get('amplitude_deg')}",
           f"point le plus bas : {art.get('sol', {}).get('point_bas_global')}"], err)


def controles_jambe(b: Build, rapport: dict):
    """Hanche C1, genou C2, cheville C3 (FR3DV2-4 étape 5, PR B) : un contrôle par exigence, sur les modules et sur
    l'artefact de la scène (ossature entière)."""
    from fr3d.articulations import c1_hanche as C1
    from fr3d.articulations import c2_genou as C2
    from fr3d.articulations import c3_cheville as C3
    from fr3d.articulations import jambe as J
    from fr3d.checks import jambe as cj
    from fr3d.exploration import dummy13
    rapport["jambe"] = []

    def etape(titre, lignes, erreurs):
        for ligne in lignes:
            print(f"        {ligne}")
        b.etape(titre, erreurs)
        rapport["jambe"].append({"controle": titre, "mesures": lignes, "erreurs": erreurs})

    for mod in (C1, C2, C3):
        g = {p.nom[:-2]: p.maillage.miroir_x().empreinte() for p in mod.pieces("L")}
        err = [f"{p.nom} n'est pas le miroir de {p.nom[:-2]}.L" for p in mod.pieces("R") if p.maillage.empreinte() != g[p.nom[:-2]]]
        etape(f"{mod.FICHE.code}_{mod.FICHE.slug} : le côté droit est le miroir exact du gauche",
              [f"{len(g)} pièces comparées par empreinte"], err)
    chemin = RACINE / cj.ARTEFACT
    art = json.loads(chemin.read_text(encoding="utf-8")) if chemin.is_file() else None
    if art is None:
        etape("C1/C2/C3 0. artefact de scène", [], [f"artefact de scène absent ({cj.ARTEFACT})"])
        return
    err = []
    # FR3DV2-31 : le contrôle de péremption se fait en un appel (paramètres du site, puis empreinte B5 de la scène) ;
    # un artefact qui monte B5 sans l'enregistrer est un échec attendu nommé (fr3d.checks.empreinte_b5).
    lignes_b5, err_b5 = empreinte_b5.controle_peremption(
        art, cj.parametres_scene(), cj.ARTEFACT,
        f"artefact {cj.ARTEFACT} périmé : paramètres de C1, C2 ou C3 changés, relancer la scène")
    err += err_b5
    if art.get("ossature", {}).get("reglages") != dummy13.reglages_dict():
        err.append(f"artefact {cj.ARTEFACT} périmé : réglages de l'ossature changés, relancer la scène")
    err += [f"scène : {e}" for e in art.get("erreurs", [])]
    etape("C1/C2/C3 0. artefact de scène à jour, scène sans erreur", [f"{cj.ARTEFACT}, Blender {art.get('blender')}"]
          + lignes_b5, err)

    bt = {cle: _butees(rapport, cle) for cle in cj.MODULES}
    prem = {c: {mv: r["premiere_collision_corps_deg"] for mv, r in art["butees"]["C1_hanche"][c].items()} for c in COTES}
    lignes, err = [], []
    for cle, mod in (("C1_hanche", C1), ("C2_genou", C2), ("C3_cheville", C3)):
        cibles = C1.CIBLES if mod is C1 else {m.nom: m.cible_deg for m in mod.MOUVEMENTS}
        for c in COTES:
            lignes.append(f"{cle} {c} : " + ", ".join(
                f"{mv} {v}° (visée {'à mesurer' if cibles[mv] is None else f'{cibles[mv]:.0f}°'})" for mv, v in bt[cle][c].items()))
            err += [f"{c} : {e}" for e in cj.controle_amplitudes(cle, bt[cle][c], cibles, prem[c] if mod is C1 else None)]
    a = art["butees"]["C1_hanche"]["L"]["adduction"]
    lignes.append(f"adduction (protocole : autre jambe fixée au repos) : butée {a['butee_deg']}°, premier contact avec "
                  f"le corps {a['premiere_collision_corps_deg']}°")
    etape("C1/C2/C3 1. amplitudes mesurées, à la cible (adduction : avant le contact avec l'autre jambe), symétriques",
          lignes, err + cj.controle_symetrie(bt))

    lignes = []
    for cle in cj.MODULES:
        for c in COTES:
            for mv, r in art["butees"][cle][c].items():
                lignes.append(f"{cle} {c} {mv} {r['butee_deg']}° : {cj.cm_h(r['distance_cm'])} ({r['paire']}) ; butée sur "
                              f"{', '.join(r['butee_contact']) or '—'}")
    etape("C1/C2/C3 2. aucun contact os contre os à aucun fond de course, paire nommée, butée sur une surface dédiée "
          "(scène)", lignes, cj.controle_scene(art["butees"], bt))

    ds = J.distance_signee_genou_ligne()
    v = C2.valgus_deg()
    p = cj.profondeurs(J.genou("L")[1], J.cheville("L")[1],
                       json.loads((RACINE / "fr3d/exploration/mesures_silhouette.json").read_text(encoding="utf-8"))["details_silhouette"])
    etape("C2_genou 3. axe 2 à 3 mm derrière la ligne hanche–cheville ; valgus mesuré sur l'axe ; genou et cheville "
          "en profondeur après construction",
          [f"distance signée axe du genou / ligne hanche–cheville : {ds:+.4f} cm (derrière)",
           f"valgus sur l'axe de la charnière : à l'horizontale {v['axe_horizontale_deg']}°, à la perpendiculaire de "
           f"l'axe mécanique {v['axe_perpendiculaire_axe_mecanique_deg']}° (une charnière n'en a pas ; l'angle des "
           "cuisses va aux coques)",
           f"genou y : ossature {p['genou']['ossature']:.2f} cm, silhouette {p['genou']['silhouette']:.2f} cm, écart "
           f"{p['genou']['ecart']:+.2f} cm (le recul voulu de l'axe)",
           f"cheville y : ossature {p['cheville']['ossature']:.2f} cm, silhouette {p['cheville']['silhouette']:.2f} cm, "
           f"écart {p['cheville']['ecart']:+.2f} cm"],
          cj.controle_genou(ds, v) + cj.controle_profondeurs(p, J.RECUL_AXE_GENOU_CM))

    attendus = {cle: sorted(art["butees"][cle]["L"]) for cle in cj.MODULES}
    err = cj.controle_degagement(art.get("degagement", {}), attendus)
    if art.get("degagement") != cj.degagement(art["butees"]):
        err.append("section degagement différente des mesures de butée")
    etape("C1/C2/C3 4. dégagement par butée pour FR3DV2-24 (clé stable, cm et fraction de H, paire du maillage, pose)",
          [f"{sum(len(v) for x in art['degagement'].values() for v in x.values())} entrées "
           f"({', '.join(cj.MODULES)} × G / D)"], err)

    lignes = []
    for nom, r in art["poses_fonctionnelles"].items():
        lignes.append(f"{nom} : " + ", ".join(f"{c} {cj.cm_h(pj['distance_cm'])} ({pj['paire']})"
                                              for c, pj in sorted(r["par_jambe"].items())))
    etape("C1/C2/C3 5. poses fonctionnelles (assise, à genoux, fente) : aucun contact (scène)", lignes,
          cj.controle_poses(art["poses_fonctionnelles"]))


def controles_hanche_profondeur(b: Build, rapport: dict):
    """Profondeur du centre de hanche (FR3DV2-4 étape 5, PR A) : recoupement, décision, chaîne, segment, hauteur."""
    from fr3d.articulations import a1_lombaire as A1
    from fr3d.checks import hanche_profondeur as hp
    from fr3d.exploration import pivot_photos as pp
    rapport["hanche_profondeur"] = []
    lire = lambda p: json.loads((RACINE / p).read_text(encoding="utf-8"))  # noqa: E731
    if not (RACINE / pp.ARTEFACT).is_file():
        b.etape("hanche (profondeur) : artefact", [f"artefact absent ({pp.ARTEFACT}) : python -m fr3d.exploration.pivot_photos --versionner"])
        return
    sums = hp.sha256sums((RACINE / "references/SHA256SUMS").read_text(encoding="utf-8"))
    for titre, lignes, erreurs in hp.controler(lire(pp.ARTEFACT_SILHOUETTE), lire(pp.ARTEFACT),
                                               lire("fr3d/exploration/mesures_silhouette.json"), sums, A1.centre()):
        for ligne in lignes:
            print(f"        {ligne}")
        b.etape(f"hanche (profondeur) {titre}", erreurs)
        rapport["hanche_profondeur"].append({"controle": titre, "mesures": lignes, "erreurs": erreurs})


def controles_colonne_cou(b: Build, rapport: dict):
    """Colonne A1 et cou A4 (FR3DV2-4, étape 4) : un contrôle par exigence, sur les modules et sur l'artefact de
    la scène (ossature entière, silhouette)."""
    from fr3d.articulations import a1_lombaire as A1
    from fr3d.articulations import a4_cou as A4
    from fr3d.checks import colonne as cc
    from fr3d.exploration import dummy13
    mods = implementes()
    if A1 not in mods or A4 not in mods:
        return
    rapport["colonne_cou"] = []

    def etape(titre, lignes, erreurs):
        for ligne in lignes:
            print(f"        {ligne}")
        b.etape(titre, erreurs)
        rapport["colonne_cou"].append({"controle": titre, "mesures": lignes, "erreurs": erreurs})

    chemin = RACINE / cc.ARTEFACT
    art = json.loads(chemin.read_text(encoding="utf-8")) if chemin.is_file() else None
    if art is None:
        etape("A1/A4 : artefact de scène", [], [f"artefact de scène absent ({cc.ARTEFACT})"])
        return
    err = []
    lignes_b5, err_b5 = empreinte_b5.controle_peremption(
        art, cc.parametres_scene(), cc.ARTEFACT,
        f"artefact {cc.ARTEFACT} périmé : paramètres de A1 ou A4 changés, relancer la scène")
    err += err_b5
    if art.get("ossature", {}).get("reglages") != dummy13.reglages_dict():
        err.append(f"artefact {cc.ARTEFACT} périmé : réglages de l'ossature changés, relancer la scène")
    err += [f"scène : {e}" for e in art.get("erreurs", [])]
    etape("A1/A4 0. artefact de scène à jour, scène sans erreur", [f"{cc.ARTEFACT}, Blender {art.get('blender')}"]
          + lignes_b5, err)

    # --- A1 1. les deux mesures de la silhouette, et les paramètres qui en viennent
    S = art["silhouette"]
    ret, L, R = S["retenu"], S["cotes"]["L"], S["cotes"]["R"]
    H = cc.H
    lignes = [
        f"(a) profondeur du centre de hanche (axe cheville -> genou prolongé, vue de profil) : y = "
        f"{L['profondeur_hanche']['y']:.2f} cm (G) / {R['profondeur_hanche']['y']:.2f} cm (D) ; "
        f"{L['profondeur_hanche']['derriere_le_pli']:.2f} cm derrière le pli de l'aine, à "
        f"{L['profondeur_hanche']['position_dans_l_epaisseur']:.1%} de l'épaisseur du bassin "
        f"({L['profondeur_hanche']['epaisseur']:.2f} cm) ; ossature y = {A1.repere_ossature('hanche')[1]:.2f} cm",
        f"    contrôles : milieu de l'épaisseur {L['profondeur_hanche']['controle_milieu_epaisseur']:.2f} cm, axe des "
        f"tranches de cuisse {L['controle_axe_cuisse']['y']:.2f} cm",
        f"(b) base du thorax (cassure du périmètre du tronc) : {L['base_thorax']['z']:.2f} cm = "
        f"{L['base_thorax']['z'] / H:.4f} H (G = D : {R['base_thorax']['z']:.2f}) ; taille {L['base_thorax']['z_taille']:.2f}, "
        f"sein {L['base_thorax']['z_debut_sein']:.2f} ; sensibilité "
        + ", ".join(f"{v:.2f}" for v in L["base_thorax_sensibilite"].values()),
        f"paramètres : HAUTEUR_BASE_THORAX_CM = {A1.HAUTEUR_BASE_THORAX_CM}, PROFONDEUR_HANCHE_Y_CM = {A1.PROFONDEUR_HANCHE_Y_CM}",
    ]
    err = []
    if abs(A1.HAUTEUR_BASE_THORAX_CM - ret["base_thorax_z_cm"]) > 0.01:
        err.append(f"HAUTEUR_BASE_THORAX_CM {A1.HAUTEUR_BASE_THORAX_CM} != mesure {ret['base_thorax_z_cm']}")
    if abs(A1.PROFONDEUR_HANCHE_Y_CM - ret["profondeur_hanche_y_cm"]) > 0.01:
        err.append(f"PROFONDEUR_HANCHE_Y_CM {A1.PROFONDEUR_HANCHE_Y_CM} != mesure {ret['profondeur_hanche_y_cm']}")
    etape("A1 1. mesures de la silhouette : profondeur de hanche et base du thorax", lignes, err)

    # --- A1 2. segment hanche -> thorax sur la silhouette, 160 cm tenus, segment qui absorbe
    hanche = A1.hauteur_hanche()
    torse, sommet = A1.repere_ossature("torse")[2], A1.repere_ossature("sommet")[2]
    avant = cc.chaine_hauteur(hanche, torse, torse, sommet)
    apres = cc.chaine_hauteur(hanche, A1.centre()[2], torse, sommet)
    sa, sp = avant["segments_cm"], apres["segments_cm"]
    etape("A1 2. segment hanche -> thorax sur la silhouette ; hauteur 160,00 cm, le thorax absorbe", [
        f"segment hanche -> base du thorax : avant {sa['colonne']:.2f} cm, silhouette {ret['segment_hanche_thorax_cm']:.2f} cm "
        f"({ret['segment_hanche_thorax_cm'] / H:.4f} H), après {sp['colonne']:.2f} cm ; écart avant "
        f"{sa['colonne'] - ret['segment_hanche_thorax_cm']:+.2f} cm",
        f"hauteur avant {avant['hauteur_cm']:.4f} cm, après {apres['hauteur_cm']:.4f} cm ; colonne "
        f"{sp['colonne'] - sa['colonne']:+.4f} cm, thorax (équerre) {sp['thorax_equerre'] - sa['thorax_equerre']:+.4f} cm ; "
        f"sol -> hanche et poitrine -> sommet inchangés"],
        cc.controle_segment(A1.centre()[2], ret["base_thorax_z_cm"], hanche) + cc.controle_hauteur(avant, apres))

    for mod, cle in ((A1, "colonne"), (A4, "cou")):
        code = f"{mod.FICHE.code}_{mod.FICHE.slug}"
        bt = cc.butees_par_rotule(mod)
        mesures = cc.amplitudes_totales(mod)
        etape(f"{code} 3. le mouvement se répartit sur {len(mod.liaisons())} rotules (jamais une seule charnière)",
              [f"{mv} : " + " + ".join(f"{x:.2f}°" for x in v) + f" = {math.fsum(v):.2f}°" for mv, v in bt.items()],
              cc.controle_plusieurs_segments(bt))
        contacts = cc.premiers_contacts(mod)
        etape(f"{code} 4. amplitudes visées atteintes (mesurées), symétriques, chaque butée sur la surface prévue",
              [f"{m.mouvement} : visée {m.cible_deg:.0f}°, mesurée {m.butee_deg}°, écart {m.butee_deg - m.cible_deg:+.1f}°"
               for m in mesures], cc.controle_cibles(mesures) + cc.controle_symetrie(mesures)
              + cc.controle_contacts_prevus(contacts))
        groupes = ("thorax_bassin",) if cle == "colonne" else ("tete_thorax", "tete_epaules")
        lignes = []
        for mv, r in sorted(art[cle].items()):
            lignes.append(f"{mv} {r['total_deg']}° : " + ", ".join(f"{g.replace('_', ' / ')} {cc.cm_h(r['distances_cm'][g])}"
                                                               for g in groupes)
                          + ("" if cle == "cou" else f" ; haut / bas du corps {cc.cm_h(r['distances_cm']['haut_du_corps_bas_du_corps'])}"))
            if r.get("bras"):
                bb = r["bras"]
                lignes.append(f"    bras {bb['cote']} pendant : il touche la hanche / la cuisse à "
                              f"{bb['inclinaison_disponible_bras_pendant_deg']}° d'inclinaison ; à {r['total_deg']}°, "
                              f"écarté de {bb['abduction_posee_deg']}° (abduction d'épaule ; nécessaire "
                              f"{bb['abduction_necessaire_deg']}°)")
        e = cc.controle_scene_distances(art[cle], bt, groupes)
        e += [f"{mv} : contact {x}" for mv, r in sorted(art[cle].items()) for x in r["contacts_inattendus"]]
        titre = ("aucun contact thorax / bassin à fond de course" if cle == "colonne"
                 else "la tête ne touche ni le thorax ni les épaules à fond de course")
        etape(f"{code} 5. {titre} (scène)", lignes, e)

    # --- A4 6. pivots du cou sur l'axe du cou mesuré, regard au repos inchangé
    pv = art["pivots"]
    cou = S["cou"]
    e = cc.controle_pivots_cou(A4.centres(), A4.pivots_dummy13(), cou["y_axe"])
    if abs(A4.AXE_COU_Y_CM - ret["axe_cou_y_cm"]) > 0.01:
        e.append(f"AXE_COU_Y_CM {A4.AXE_COU_Y_CM} != mesure {ret['axe_cou_y_cm']}")
    if not pv["tete_au_repos_matrice_identite"]:
        e.append("scène : la tête n'est pas à sa place au repos")
    e += cc.controle_regard(pv["regard"])
    rg = pv["regard"]
    etape("A4_cou 6. pivots du cou sur l'axe du cou mesuré ; regard au repos inchangé (direction, hauteur)", [
        f"axe du cou (tranche la plus étroite, {cou['z']:.2f} cm) : gorge y {cou['y_gorge']:.2f}, nuque y {cou['y_nuque']:.2f}, "
        f"axe y {cou['y_axe']:.2f} cm ; sensibilité " + ", ".join(f"{v:.2f}" for v in cou["sensibilite_y_axe"].values()),
        f"pivots de Dummy 13 y {A4.pivots_dummy13()[0][1]:.2f} -> {A4.centres()[0][1]:.2f} cm (avancée {-A4.deplacement_tete()[1]:.2f} cm), "
        f"hauteurs {A4.centres()[0][2]:.2f} / {A4.centres()[1][2]:.2f} cm inchangées",
        f"regard avant {rg['regard_avant']}, après {rg['regard_apres']} ; écart d'orientation {rg['ecart_orientation']:.1e}, "
        f"de hauteur {rg['ecart_hauteur_cm']:+.4f} cm ; cuvette de tête z {rg['points_avant']['cuvette'][2]} -> "
        f"{rg['points_apres']['cuvette'][2]}, patte de tête z {rg['points_avant']['patte_tete'][2]} -> {rg['points_apres']['patte_tete'][2]}"], e)

    # --- non-régression de l'étape 3 (épaule) avec le nouveau tronc et la tête avancée
    ri, re_, tb = art["epaule_rotation_interne"], art["epaule_rotation_externe"], art["epaule_membre_tete"]
    etape(f"B2_epaule 5bis. rotation interne : membre / tronc >= {cc.MARGE_EPAULE_TRONC_CM} cm (FR3DV2-6) ; rotation "
          "externe et membre / tête sans contact (scène)",
          [f"{c} : rotation interne {ri[c]['butee_deg']}° -> membre / tronc {cc.cm_h(ri[c]['membre_tronc_cm'])} "
           f"({ri[c]['paire']}) ; rotation externe {re_[c]['butee_deg']}° -> {cc.cm_h(re_[c]['membre_tronc_cm'])}"
           for c in sorted(ri)] +
          [f"{c} : membre / tête à chaque butée : " + ", ".join(f"{m} {cc.cm_h(r['membre_tete_cm'])}" for m, r in tb[c].items())
           for c in sorted(tb)],
          cc.controle_marge_epaule(ri)
          + [f"{c} : contact membre / tronc en rotation externe" for c, r in sorted(re_.items())
             if r["membre_tronc_cm"] is None or r["membre_tronc_cm"] <= 0]
          + [f"{c} {m} : contact membre / tête" for c in sorted(tb) for m, r in tb[c].items()
             if r["membre_tete_cm"] is None or r["membre_tete_cm"] <= 0])


def _butees(rapport: dict, cle: str) -> dict:
    return {c: {a["mouvement"]: a["butee_deg"] for a in rapport["modules"][f"{cle}.{c}"]["amplitudes"]} for c in COTES}


def controles_epaule_poignet(b: Build, rapport: dict):
    """Épaule B2 et poignet B4 (FR3DV2-4, étape 3) : un contrôle par exigence, sur les modules et sur l'artefact
    de la scène (ossature entière). Les contrôles coûteux (jeux, degrés de liberté) sont mesurés sur le côté
    gauche ; le droit en est le miroir exact, vérifié pièce par pièce (empreintes)."""
    from fr3d.articulations import b2_epaule, b3_coude, b4_poignet
    from fr3d.checks import amplitudes as am
    from fr3d.checks import epaule, poignet
    from fr3d.exploration import dummy13
    mods = implementes()
    if b2_epaule not in mods or b4_poignet not in mods:
        return
    rapport["epaule_poignet"] = []

    def etape(titre, lignes, erreurs):
        for ligne in lignes:
            print(f"        {ligne}")
        b.etape(titre, erreurs)
        rapport["epaule_poignet"].append({"controle": titre, "mesures": lignes, "erreurs": erreurs})

    for mod in (b2_epaule, b4_poignet):
        g = {p.nom[:-2]: p.maillage.miroir_x().empreinte() for p in mod.pieces("L")}
        err = [f"{p.nom} n'est pas le miroir de {p.nom[:-2]}.L" for p in mod.pieces("R") if p.maillage.empreinte() != g[p.nom[:-2]]]
        etape(f"{mod.FICHE.code}_{mod.FICHE.slug} : le côté droit est le miroir exact du gauche",
              [f"{len(g)} pièces comparées par empreinte"], err)

    bt2, bt4 = _butees(rapport, "B2_epaule"), _butees(rapport, "B4_poignet")
    # --- ÉPAULE
    tr = epaule.translations_libres(b2_epaule, "L")
    etape("B2_epaule 1. rotule : trois rotations libres, translations bloquées (emboîtement)",
          [f"rotations mesurées : X (flexion {bt2['L']['flexion']}° / extension {bt2['L']['extension']}°), "
           f"Y (abduction {bt2['L']['abduction']}°), Z (rotation interne {bt2['L']['rotation_interne']}° / externe "
           f"{bt2['L']['rotation_externe']}°)",
           "translations libres (cm) : " + ", ".join(f"{k} {v}" for k, v in tr.items())],
          epaule.controle_rotule(tr, bt2["L"]))
    chemin = RACINE / epaule.ARTEFACT
    art = json.loads(chemin.read_text(encoding="utf-8")) if chemin.is_file() else None
    lignes, err = [], []
    declares = {e.mouvement: e for e in getattr(b2_epaule, "ECARTS_DECLARES", ())}
    for c in COTES:
        ms = epaule.mesures_du_module(b2_epaule, bt2[c])
        lignes += [f"{c} : " + ", ".join(
            f"{m.mouvement} {m.butee_deg}° (visée {m.cible_deg:.0f}°"
            + (f" ; ÉCART DÉCLARÉ {declares[m.mouvement].ecart_deg}° ({declares[m.mouvement].nature_cible}, "
               f"{declares[m.mouvement].nature_decision} de {declares[m.mouvement].decide_par} "
               f"{declares[m.mouvement].date}) : le corps arrête le geste à "
               f"{declares[m.mouvement].limite_corps_deg}°)" if m.mouvement in declares else ")") for m in ms)]
        err += [f"{c} : {e}" for e in epaule.controle_butees_epaule(b2_epaule, bt2[c], art, c)]
    for e in declares.values():
        lignes.append(f"écart déclaré {e.mouvement} : cible {e.cible_deg}°, butée {e.butee_deg}°, écart {e.ecart_deg}°, "
                      f"référence {e.reference} = {e.limite_corps_deg}° ; raison : {e.raison}")
    etape("B2_epaule 2. butées propres, mesurées, à l'amplitude visée ou écart déclaré (cible, butée, écart, raison, "
          "mesure du corps)", lignes, err)
    j = epaule.jeux(b2_epaule, "L", bt2["L"])
    tol = epaule.tolerance_constance(b2_epaule)
    etape("B2_epaule 3-4. jeux de fonctionnement : bille / coque constant, tige / lumière jamais nul",
          [f"bille / coque : {j['radial']['min_cm']}..{j['radial']['max_cm']} cm (0, mi-course, butée de chaque mouvement ; "
           f"constance à {tol:.4f} cm)"] +
          [f"tige / lumière, {k} : {v['min_cm']} cm au plus serré (de 0° à 1° de la butée, tous les 15°)"
           for k, v in sorted(j["lumiere"].items())], epaule.controle_jeux(j, tol, epaule.seuil_lumiere(b2_epaule)))

    # --- POIGNET
    ddl = poignet.degres_de_liberte_poignet(b4_poignet, "L")
    etape("B4_poignet 1. croisillon : deux degrés de liberté, un par étage",
          [f"{k} : {poignet.resume_ddl(v)}" for k, v in sorted(ddl.items())], poignet.controle_deux_ddl(ddl))
    lignes, err = [], []
    for c in COTES:
        ms = [am.Mesure(m.nom, m.cible_deg, bt4[c][m.nom]) for m in b4_poignet.MOUVEMENTS]
        lignes += [f"{c} : " + ", ".join(f"{m.mouvement} {m.butee_deg}° (visée {m.cible_deg:.0f}°)" for m in ms)]
        err += [f"{c} : {e}" for e in epaule.controle_butees(ms)]
    etape("B4_poignet 2. butées propres, mesurées, à l'amplitude visée", lignes, err)
    j = poignet.jeux(b4_poignet, "L", bt4["L"])
    tol = poignet.tolerance_constance(b4_poignet)
    etape("B4_poignet 3. jeux de fonctionnement jamais nuls, radiaux constants",
          [f"{k} : {v['min_cm']}..{v['max_cm']} cm" for k, v in sorted(j.items())] + [f"constance à {tol:.4f} cm"],
          poignet.controle_jeux(j, tol))
    butee_b3 = rapport["modules"]["B3_coude.L"]["amplitudes"][0]["butee_deg"]
    r = poignet.b3_intact(b3_coude, b4_poignet, "L", butee_b3)
    d = r["ddl_coude"]
    etape("B4_poignet 4. prono-supination dans l'avant-bras : le coude B3 reste une charnière à un degré de liberté",
          [f"os entraînés par la prono-supination : {', '.join(sorted({n for m in b4_poignet.MOUVEMENTS if m.os_mobiles and 'radius' in m.os_mobiles for n in m.os_mobiles}))} "
           f"(aucun os de B3 : {r['os_b3_entraines_par_la_prono_supination'] or 'aucun'})",
           f"angle de port mesuré sur les fûts de B3, extension : {r['angle_port_deg']:.3f}°",
           f"tenon de B3 + pièces de B4 portées par l'avant-bras : {poignet.resume_ddl(d)}",
           f"rotation du tenon autour de l'axe de l'avant-bras, au coude : bloquée à {r['pivot_coude_autour_de_f'][0]}° / "
           f"{r['pivot_coude_autour_de_f'][1]}°",
           f"chaîne B3 + B4 sur la flexion du coude 0..{butee_b3}° : contacts B4 / humérus {r['contacts_b4_humerus_deg'] or 'aucun'}"],
          poignet.controle_b3_intact(r))

    # --- SCÈNE : distances à fond de course
    chemin = RACINE / epaule.ARTEFACT
    if not chemin.is_file():
        etape("B2/B4 5. aucun contact à fond de course (scène)", [], [f"artefact de scène absent ({epaule.ARTEFACT})"])
        return
    art = json.loads(chemin.read_text(encoding="utf-8"))
    err = []
    lignes_b5, err_b5 = empreinte_b5.controle_peremption(
        art, epaule.parametres_scene(), epaule.ARTEFACT,
        f"artefact {epaule.ARTEFACT} périmé : paramètres de B2 ou B4 changés, relancer la scène")
    err += err_b5
    if art.get("ossature", {}).get("reglages") != dummy13.reglages_dict():
        err.append(f"artefact {epaule.ARTEFACT} périmé : réglages de l'ossature changés, relancer la scène")
    if art.get("erreurs"):
        err += [f"scène : {e}" for e in art["erreurs"]]
    lignes = []
    for c in COTES:
        for mv, rr in art["epaule"][c].items():
            dd = rr["distances_cm"]
            lignes.append(f"{c} épaule {mv} {rr['butee_deg']}° : torse {epaule.cm_h(dd['torse'])}, tête {epaule.cm_h(dd['tete'])} ; "
                          f"première collision avec le corps {rr['premiere_collision_corps_deg']}°")
    etape("B2_epaule 5. aucun contact à fond de course : membre / torse, membre / tête (scène)", lignes + lignes_b5,
          err + epaule.controle_scene(art["epaule"], bt2))
    etape(f"B2_epaule 5ter. rotation interne rejouée contre la chaîne actuelle (A1, bassin avancé) : membre / tronc "
          f">= {epaule.marge_requise()} cm, paire nommée (scène de l'étape 3)",
          [f"{c} : rotation interne {art['epaule'][c]['rotation_interne']['butee_deg']}° (coude 90°) -> membre / tronc "
           f"{epaule.cm_h(art['epaule'][c]['rotation_interne']['distances_cm']['torse'])} "
           f"({art['epaule'][c]['rotation_interne']['paires_les_plus_proches'].get('torse')})" for c in COTES]
          + [f"pièces retirées de la scène : {', '.join(art.get('ossature', {}).get('retires', [])) or 'aucune'}"],
          epaule.controle_rotation_interne_chaine(art))
    lignes = []
    for c in COTES:
        for mv, rr in art["poignet"][c].items():
            lignes.append(f"{c} poignet {mv} {rr['butee_deg']}° : " + ", ".join(
                f"{k} {epaule.cm_h(v)}" for k, v in sorted(rr["distances_cm"].items()))
                + " ; paires : " + ", ".join(f"{k} = {p}" for k, p in sorted(rr["paires_les_plus_proches"].items())))
    etape("B4_poignet 5. aucun contact à fond de course : main / avant-bras, poignet (main + avant-bras) / torse, "
          "bassin, cuisse — clavicule exclue, paire nommée (scène)", lignes,
          poignet.controle_scene(art["poignet"], bt4))
    lignes, err = [], []
    for c in COTES:
        a = art["b3_dans_la_scene"][c]
        lignes.append(f"{c} : angle de port sur les fûts de B3, extension {a['extension_deg']}°, pronation à fond "
                      f"{a['pronation_deg']}°, supination à fond {a['supination_deg']}°")
        for k in ("extension_deg", "pronation_deg", "supination_deg"):
            if abs(a[k] - 15.0) > 0.5:
                err.append(f"{c} : angle de port {k} {a[k]}° hors de 15° ± 0,5°")
    etape("B4_poignet 4bis. angle de port de B3 dans la scène, prono-supination à fond", lignes, err)



def controles_longueurs(b: Build, rapport: dict):
    """Centre de hanche mesuré, fémur corrigé, genou / cheville revérifiés, 160 cm, largeur du coude
    (FR3DV2-4 longueurs), sur l'ossature courante et sur l'artefact de scène."""
    from fr3d.checks import longueurs
    from fr3d.exploration import dummy13
    sil = json.loads((RACINE / longueurs.SILHOUETTE).read_text(encoding="utf-8"))["mesures_silhouette_cm"]
    chemin = RACINE / longueurs.ARTEFACT
    artefact = json.loads(chemin.read_text(encoding="utf-8")) if chemin.is_file() else None
    rapport["longueurs"] = []
    for titre, lignes, erreurs in longueurs.controler(dummy13.REGLAGES, sil, artefact):
        for ligne in lignes:
            print(f"        {ligne}")
        b.etape(f"longueurs {titre}", erreurs)
        rapport["longueurs"].append({"controle": titre, "mesures": lignes, "erreurs": erreurs})


def controles_coude(b: Build, rapport: dict):
    """Les six contrôles du coude à axe incliné (FR3DV2-4), sur le module et sur l'artefact de scène."""
    from fr3d.articulations import b3_coude
    from fr3d.checks import coude
    if b3_coude not in implementes():
        return
    butees = {c: [a["butee_deg"] for a in rapport["modules"][f"B3_coude.{c}"]["amplitudes"]
                  if a["mouvement"] == "flexion"][0] for c in COTES}
    if butees["L"] != butees["R"]:
        b.etape("B3_coude : butées de flexion symétriques", [f"L {butees['L']}° != R {butees['R']}°"])
    chemin = RACINE / coude.ARTEFACT
    artefact = json.loads(chemin.read_text(encoding="utf-8")) if chemin.is_file() else None
    rapport["coude"] = []
    for titre, lignes, erreurs in coude.controler(b3_coude, butees["L"], artefact):
        for ligne in lignes:
            print(f"        {ligne}")
        b.etape(f"B3_coude {titre}", erreurs)
        rapport["coude"].append({"controle": titre, "mesures": lignes, "erreurs": erreurs})


def trouver_blender() -> str | None:
    chemin = os.environ.get("FR3D_BLENDER", BLENDER_DEFAUT)
    return chemin if Path(chemin).is_file() else None


def blender(b: Build, exe: str, rapport_python: dict, rendu: bool):
    blend, rap = OUT / "fr3d.blend", OUT / "blender_rapport.json"
    rap.unlink(missing_ok=True)
    cmd = [exe, "-b", "--factory-startup", "--python-exit-code", "1",
           "--python", str(RACINE / "fr3d/blender/construire.py"), "--",
           "--sortie", str(blend), "--rapport", str(rap)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    erreurs = []
    if not rap.is_file():
        erreurs.append(f"pas de rapport Blender (code {r.returncode}) :\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
    else:
        rb = json.loads(rap.read_text(encoding="utf-8"))
        if not rb["blender"].startswith(VERSION_BLENDER):
            erreurs.append(f"Blender {rb['blender']}, attendu {VERSION_BLENDER}")
        erreurs.extend(rb["erreurs"])
        if r.returncode != 0 and not rb["erreurs"]:
            erreurs.append(f"Blender a quitté avec le code {r.returncode}")
    b.etape(f"Blender : .blend construit et contrôlé ({blend.relative_to(RACINE).as_posix()})", erreurs)
    if erreurs or not rendu:
        return
    dossier = OUT / "rendus"
    cmd = [exe, "-b", str(blend), "--python-exit-code", "1", "--python", str(RACINE / "fr3d/blender/rendu.py"),
           "--", "--dossier", str(dossier), "--sujet", "hanche", "--echantillons", "16", "--largeur", "960"]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    faits = sorted(p.name for p in dossier.glob("*.png")) if dossier.is_dir() else []
    e = [] if r.returncode == 0 and len(faits) == 3 else [f"code {r.returncode}, planches {faits}\n{r.stderr[-1500:]}"]
    b.etape(f"rendu de contrôle 16 échantillons : {', '.join(faits)}", e)


def main() -> int:
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sans-blender", action="store_true", help="ne lance pas Blender (CI)")
    ap.add_argument("--rendu-controle", action="store_true", help="rend face / trois-quarts / profil à 16 échantillons")
    args = ap.parse_args()

    t0 = time.time()
    b = Build()
    print("== tests (sans Blender) ==")
    b.etape("tests unitaires", tests())
    print("== géométrie et contrôles ==")
    rapport = geometrie_et_controles(b)
    OUT.mkdir(exist_ok=True)
    (OUT / "controles.json").write_text(json.dumps(rapport, indent=2, ensure_ascii=False), encoding="utf-8")
    print("== Blender ==")
    if args.sans_blender:
        print("[--  ] Blender ignoré (--sans-blender)")
    else:
        exe = trouver_blender()
        if exe is None:
            b.etape("Blender", [f"introuvable ({BLENDER_DEFAUT} ou FR3D_BLENDER) ; --sans-blender pour l'ignorer"])
        else:
            blender(b, exe, rapport, args.rendu_controle)

    print(f"== {'ÉCHEC' if b.echecs else 'SUCCÈS'} en {time.time() - t0:.1f} s : {len(b.echecs)} erreur(s) ==")
    return 1 if b.echecs else 0


if __name__ == "__main__":
    sys.exit(main())
