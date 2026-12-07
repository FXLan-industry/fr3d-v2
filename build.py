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
    return rapport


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
