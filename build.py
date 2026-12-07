"""Build FR3D-v2 : une seule commande qui construit et vérifie tout.

    python build.py                    # tests + géométrie + contrôles + .blend contrôlé dans Blender
    python build.py --sans-blender     # idem sans Blender (CI GitHub)
    python build.py --rendu-controle   # + trois planches de contrôle à 16 échantillons (Cycles CPU)

Code de sortie 0 si tout passe, 1 sinon. Les produits vont dans out/ (non versionné).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent
sys.path.insert(0, str(RACINE))

from fr3d.articulations.registre import implementes, toutes_les_pieces  # noqa: E402
from fr3d.checks import amplitudes, maillage, ordre_sommets  # noqa: E402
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
            mesures = amplitudes.mesurer(mod, c, precision_deg=getattr(mod, "PRECISION_AMPLITUDE_DEG", 0.5))
            print(f"        amplitudes mesurées ({f.statut}) :")
            for m in mesures:
                print(f"          {m.ligne()}")
            ecarts = [f"{m.mouvement} : {m.butee_deg}° < cible {m.cible_deg}°" for m in mesures if not m.atteint]
            if f.statut == "livre":
                b.etape(f"{cle} : amplitudes cibles atteintes", ecarts)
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
    return rapport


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
    for c in COTES:
        limites = {mv: r["premiere_collision_corps_deg"] for mv, r in art["epaule"][c].items()} if art else {}
        ms = [am.Mesure(m.nom, m.cible_deg, bt2[c][m.nom], b2_epaule.ANGLE_MAX_DEG) for m in b2_epaule.MOUVEMENTS]
        lignes += [f"{c} : " + ", ".join(
            f"{m.mouvement} {m.butee_deg}° (visée {m.cible_deg:.0f}°"
            + (f" ; ÉCART JUSTIFIÉ : le membre touche le corps à {limites[m.mouvement]}°)" if epaule.ecart_justifie(m, limites)
               else ")") for m in ms)]
        err += [f"{c} : {e}" for e in epaule.controle_butees(ms, limites)]
    etape("B2_epaule 2. butées propres, mesurées, à l'amplitude visée ou avant le corps", lignes, err)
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
    if art.get("parametres") != epaule.parametres_scene():
        err.append(f"artefact {epaule.ARTEFACT} périmé : paramètres de B2 ou B4 changés, relancer la scène")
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
    etape("B2_epaule 5. aucun contact à fond de course : membre / torse, membre / tête (scène)", lignes,
          err + epaule.controle_scene(art["epaule"], bt2))
    lignes = []
    for c in COTES:
        for mv, rr in art["poignet"][c].items():
            lignes.append(f"{c} poignet {mv} {rr['butee_deg']}° : " + ", ".join(
                f"{k} {epaule.cm_h(v)}" for k, v in sorted(rr["distances_cm"].items())))
    etape("B4_poignet 5. aucun contact à fond de course : main / avant-bras, membre / corps (scène)", lignes,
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
