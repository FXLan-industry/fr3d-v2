"""FR3DV2-39 A1 — lanceur de la passe fr3d/blender/chair_deformable_coude_a1.py (peau continue par ARAP, volets 10-12).

    python fr3d/blender/chair_deformable_coude_a1_lancer.py --sortie <dossier des preps du pilote> --etape resolution
    python fr3d/blender/chair_deformable_coude_a1_lancer.py --sortie <dossier> --etape rendu
    python fr3d/blender/chair_deformable_coude_a1_lancer.py --sortie <dossier> --etape assembler [--ecrire]

`resolution` : 2 Blender (flexion 17° -> 145°, extension 17° -> −1°), en parallèle ; `rendu` : 1 Blender (vue latérale
large à 145°) ; `assembler` : sans Blender, l'artefact fr3d/articulations/chair_deformable_coude_a1.json (`--ecrire`,
jamais par-dessus un fichier existant). Blender : BelowNormal, registre <sortie>/lots/a1_<étape>_processus.json
(sous_couche_lancer.executer), vérification qu'aucun PID ne vit encore.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

from fr3d.blender import sous_couche_lancer as sl  # noqa: E402
from fr3d.checks import chair_a1 as a1  # noqa: E402
from fr3d.checks import chair_coude as cc  # noqa: E402
from fr3d.checks import chair_deformable as cd  # noqa: E402
from fr3d.checks import sous_couche_passe as sp  # noqa: E402

SCRIPT = "fr3d/blender/chair_deformable_coude_a1.py"
DDL = "B3.L.flexion"


def journal(msg):
    print(f"[chair_a1_lancer {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def executer(lots, etiquette, sortie):
    sl.SCRIPT = SCRIPT
    return sl.executer(lots, etiquette, sortie)


def dossier_bord(h: float) -> str:
    """Sous-dossier des résultats du bord progressif de largeur h (cm)."""
    return f"bord_h{int(round(h * 1000)):04d}"


def registre_relu(sortie, etape):
    f = sortie / "lots" / f"{etape}_processus.json"
    if not f.is_file():
        return None
    reg = json.loads(f.read_text(encoding="utf-8"))
    lots = reg.get("lots", [])
    return {"registre": str(f.relative_to(sortie)), "lots": lots,
            "pid_encore_vivants_apres": [e["pid"] for e in lots if sl.pid_vivant(e["pid"])]}


def lire_chaine(sortie, sens):
    out = []
    for f in sorted((sortie / a1.DOSSIER_RESULTATS).glob(f"{sens}_*.json")):
        out.append(json.loads(f.read_text(encoding="utf-8")))
    return sorted(out, key=lambda r: r["flexion_deg"] if sens == "flexion" else -r["flexion_deg"])


def sha(f: Path) -> str:
    return hashlib.sha256(f.read_bytes()).hexdigest()


def assembler(sortie: Path, ecrire: bool) -> int:
    prep = json.loads((sortie / "prep.json").read_text(encoding="utf-8"))
    rap = json.loads((sortie / "deformable.json").read_text(encoding="utf-8"))
    ref = float(prep["q_ref"][DDL])
    fl, ex = lire_chaine(sortie, "flexion"), lire_chaine(sortie, "extension")
    r_ref = next(r for r in fl if abs(r["flexion_deg"] - ref) < 1e-9)
    # porte 1 : à la référence, zéro croisement, zéro déformation
    porte1 = {"ecart_au_repos_max_cm": r_ref["ecart_au_dqs_cm"]["max"], "det_J_min": r_ref["det_J"]["min"],
              "paires_de_peau_coupees": r_ref["peau_peau"]["paires_coupees"],
              "os_residuel_cm": r_ref["os_residuel_cm"], "energie_arap": r_ref["energie_arap"],
              "iterations": r_ref["iterations"]}
    # « au repos exactement » : écart ≤ 1e-9 cm (arrondi flottant), pas la tolérance de mesure de 10 µm
    porte1["seuil_ecart_cm"] = 1e-9
    porte1["passe"] = (porte1["ecart_au_repos_max_cm"] <= 1e-9 and porte1["paires_de_peau_coupees"] == 0
                       and porte1["os_residuel_cm"]["hors_pont_et_fut"] <= cc.TOL_CM
                       and abs(porte1["det_J_min"] - 1) < 1e-6)
    # porte 2 : det J > 0 sur tout le balayage, ou le premier angle où il casse (chaque sens)
    def premier(chaine):
        for r in chaine:
            if r["det_J"]["min"] <= 0:
                return {"flexion_deg": r["flexion_deg"], **{k: r["det_J"][k] for k in (
                    "min", "triangle", "secteur", "centre_repos_xyz", "w_moyen", "triangles_negatifs",
                    "secteurs_negatifs")}, "iterations": r["iterations"], "dernier_pas_cm": r["dernier_pas_cm"],
                        "verification_600_iterations": r.get("verification_premier_repli")}
        return None
    p_fl, p_ex = premier(fl), premier(ex)
    det_min = min((r["det_J"]["min"], r["flexion_deg"], r["det_J"]["secteur"]) for r in fl + ex)
    porte2 = {"regle": "det J de chaque triangle de la peau (aire posée orientée par la normale au repos tournée par la "
                       "rotation DQS du triangle, sur l'aire au repos) > 0, à chaque angle de −1° à 145° (pas de 1°)",
              "passe": p_fl is None and p_ex is None, "premier_angle_casse_flexion": p_fl,
              "premier_angle_casse_extension": p_ex,
              "det_J_min_du_balayage": {"min": det_min[0], "flexion_deg": det_min[1], "secteur": det_min[2]},
              "par_angle": [{"flexion_deg": r["flexion_deg"], "det_min": r["det_J"]["min"],
                             "secteur": r["det_J"]["secteur"], "triangles_negatifs": r["det_J"]["triangles_negatifs"],
                             "secteurs_negatifs": r["det_J"]["secteurs_negatifs"]}
                            for r in sorted(fl + ex, key=lambda r: r["flexion_deg"])]}
    # recouvrement (glissement des volets), par secteur et par angle — sorti de la résolution
    rec = {}
    tout = sorted({r["flexion_deg"]: r for r in fl + ex}.values(), key=lambda r: r["flexion_deg"])
    for s_ in a1.SECTEURS_COUPES:
        k = str(s_)
        lignes = [(r["flexion_deg"], r["glissement_volets"][k]) for r in tout if k in r["glissement_volets"]]
        if not lignes:
            continue
        ouv = max(lignes, key=lambda x: x[1]["s_max_cm"])
        ins = min(lignes, key=lambda x: x[1]["s_min_cm"])
        cis = max(lignes, key=lambda x: x[1]["cisaillement_max_cm"])
        ec = max(lignes, key=lambda x: x[1]["ecart_max_cm"])
        rec[k] = {"sommets_de_la_ligne_de_coupe": lignes[0][1]["sommets"],
                  "recouvrement_necessaire_cm": round(max(0.0, ouv[1]["s_max_cm"]), 5),
                  "angle_du_recouvrement_max_deg": ouv[0],
                  "glissement_sous_l_enveloppe_max_cm": round(max(0.0, -ins[1]["s_min_cm"]), 5),
                  "angle_du_glissement_max_deg": ins[0],
                  "course_totale_cm": round(max(0.0, ouv[1]["s_max_cm"]) + max(0.0, -ins[1]["s_min_cm"]), 5),
                  "cisaillement_max_cm": cis[1]["cisaillement_max_cm"], "angle_du_cisaillement_max_deg": cis[0],
                  "ecart_max_cm": ec[1]["ecart_max_cm"], "angle_de_l_ecart_max_deg": ec[0],
                  "par_angle_cm": {f"{a:g}": [g["s_min_cm"], g["s_max_cm"], g["cisaillement_max_cm"],
                                              g["normale_min_cm"]] for a, g in lignes}}
    # essais rejetés de cette session (même lanceur, étape `resolution`, registre réécrit à chaque lancement) : PID
    # revérifiés ici
    rejetes = [
        {"essai": 1, "pid": [7816, 24956], "raison": "projection sur les os trop lente (test de rayon par sommet et par "
                                                     "itération) ; arrêté avant le premier angle"},
        {"essai": 2, "pid": [6600, 23492], "raison": "contrainte du volet : l'arrondi (1e-12 cm) poussait des sommets "
                                                     "à la référence (écart 1e-4 cm) ; arrêté à 65° en flexion",
         "registre": "lots/a1_essai2_resolution_processus.json"},
        {"essai": 3, "pid": [4324, 25140], "raison": "coupe incomplète : des sommets du volet A restaient cousus à des "
                                                     "triangles rigides du côté B hors de la bande (repli artificiel "
                                                     "au secteur 12 dès 8° en extension) ; arrêté à 26° en flexion"},
    ]
    for e in rejetes:
        e["pid_encore_vivants"] = [p for p in e["pid"] if sl.pid_vivant(p)]
    vivants = [p for e in rejetes for p in e["pid_encore_vivants"]]
    registres = {}
    for et in ("a1_resolution", "a1_rendu"):
        r = registre_relu(sortie, et)
        if r is not None:
            registres[et] = r
            vivants += r["pid_encore_vivants_apres"]
    dr = sortie / a1.DOSSIER_RESULTATS
    meta = {s: json.loads((dr / f"meta_{s}.json").read_text(encoding="utf-8")) for s in
            ("flexion", "extension") if (dr / f"meta_{s}.json").is_file()}
    r145 = next((r for r in fl if abs(r["flexion_deg"] - 145) < 1e-9), None)
    out = {
        "ticket": "FR3DV2-39", "objet": "A1 : peau continue du coude par relaxation ARAP de surface, secteurs 10, 11, 12 "
                                        "en recouvrement (volet B sous le volet A) ; portes 1 et 2, recouvrement ; "
                                        "MESURE SEULE (aucune enveloppe, butée, seuil ni poids modifié)",
        "note": "docs/FR3DV2-39-chair-deformable-a1.md", "script": SCRIPT,
        "lanceur": "fr3d/blender/chair_deformable_coude_a1_lancer.py", "module": "fr3d/checks/chair_a1.py",
        "base": "main = 844d0c6 (merge de la PR #47)", "q_ref": prep["q_ref"], "flexion_reference_deg": ref,
        "e_min_cm": sp.e_min_cm(), "tolerance_cm": cc.TOL_CM, "bundle_sha256": prep["bundle_sha256"],
        "entrees": {"preps_du_pilote": {f: sha(sortie / f) for f in ("prep.json", "deformable.json", "deformable.npz",
                                                                       "scene_ref.npz")},
                    "bande": {k: rap["bande"][k] for k in ("lo_cm", "hi_cm", "largeur_cm")}},
        "solveur": {"energie": "ARAP de surface (Sorkine & Alexa 2007), poids cotangents au repos ramenés à "
                               f"≥ {a1.COT_MIN} × médiane", "methode": "local (SVD 3×3 par sommet) / global (inverse "
                               "dense de L_FF, calculée une fois), projections après chaque pas global",
                    "iterations_max_par_angle": a1.ITER_MAX, "arret": f"plus grand pas d'un sommet libre < "
                    f"{a1.TOL_PAS_CM} cm et aucune paire peau/peau à projeter, ou {a1.ITER_MAX} itérations",
                    "continuation": "17° -> 145° et 17° -> −1°, pas de 1°, état initial transporté par le DQS "
                                    "incrémental", "secteurs_coupes": list(a1.SECTEURS_COUPES), "maillage": meta},
        "porte_1_reference": porte1, "porte_2_jacobien": porte2,
        "arret": None if porte2["passe"] else {"porte": "2 (det J > 0 sur tout le balayage)",
                                               "mesures_porte_3": "non lancées (la porte 2 casse)",
                                               "limite_utile": "non établie (porte 3 non lancée)"},
        "recouvrement_secteurs_10_11_12": {
            "definition": "sur la ligne de coupe, s = (x_B − x_A)·m, m = direction de A vers B dans la surface posée du "
                          "volet A ; s > 0 : la fente s'ouvre (il faut ce recouvrement au repos) ; s < 0 : le volet B "
                          "glisse sous le volet A de |s|. Contrainte pour la phase des coques (FR3DV2-24), ne modifie "
                          "aucune enveloppe publiée", "par_secteur": rec},
        "a_145_deg": r145, "resolution_par_angle": tout,
        "processus": registres, "essais_rejetes": rejetes,
        "blender_lances_au_total": 2 * len(rejetes) + sum(len(r["lots"]) for r in registres.values()),
        "pid_encore_vivants_apres_toutes_les_etapes": vivants,
    }
    cible = a1.ARTEFACT_A1 if ecrire else sortie / "chair_deformable_coude_a1.json"
    if ecrire and cible.exists():
        raise SystemExit(f"{cible} existe : la passe n'écrase aucun artefact")
    cible.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    journal(f"écrit : {cible} ; porte 1 {porte1['passe']} ; porte 2 {porte2['passe']} ; {p_fl} ; {p_ex}")
    return 0


ARTEFACT_BORD = RACINE / "fr3d/articulations/chair_deformable_coude_a1_bord.json"


def premiers_par_secteur(chaine):
    """{secteur: premier angle où son det min ≤ 0 (dans l'ordre de la chaîne), ou None} + det min sur la chaîne."""
    prem, mini = {}, {}
    for r in chaine:
        for s_, v in r["det_J"]["min_par_secteur"].items():
            mini[s_] = min(mini.get(s_, math.inf), v)
            if v <= 0 and s_ not in prem:
                prem[s_] = {"flexion_deg": r["flexion_deg"], "det": v, "dernier_pas_cm": r["dernier_pas_cm"],
                            "paires_peau_coupees": r["peau_peau"]["paires_coupees"]}
    return prem, mini


def porte2_chaine(fl, ex):
    out = {}
    pf, mf = premiers_par_secteur(fl)
    pe, me = premiers_par_secteur(ex)
    for s_ in sorted(set(mf) | set(me), key=int):
        out[s_] = {"flexion": pf.get(s_), "extension": pe.get(s_), "det_min_flexion": round(mf.get(s_, math.nan), 6),
                   "det_min_extension": round(me.get(s_, math.nan), 6)}
    def premier(ch):
        r = next((r for r in ch if r["det_J"]["min"] <= 0), None)
        return None if r is None else {"flexion_deg": r["flexion_deg"], **{k: r["det_J"][k] for k in (
            "min", "secteur", "triangles_negatifs", "secteurs_negatifs", "centre_repos_xyz", "w_moyen")},
            "dernier_pas_cm": r["dernier_pas_cm"], "paires_peau_coupees": r["peau_peau"]["paires_coupees"],
            "verification_600_iterations": r.get("verification_premier_repli")}
    det_min = min((r["det_J"]["min"], r["flexion_deg"], r["det_J"]["secteur"]) for r in fl + ex)
    return {"premier_angle_casse_flexion": premier(fl), "premier_angle_casse_extension": premier(ex),
            "det_J_min_du_balayage": {"min": det_min[0], "flexion_deg": det_min[1], "secteur": det_min[2]},
            "par_secteur": out}


def assembler_bord(sortie: Path, rampes, ecrire: bool) -> int:
    prep = json.loads((sortie / "prep.json").read_text(encoding="utf-8"))
    ref = float(prep["q_ref"][DDL])
    a1_pub = json.loads(a1.ARTEFACT_A1.read_text(encoding="utf-8"))
    tout_a1 = a1_pub["resolution_par_angle"]
    fl_a1 = sorted([r for r in tout_a1 if r["flexion_deg"] >= ref], key=lambda r: r["flexion_deg"])
    ex_a1 = sorted([r for r in tout_a1 if r["flexion_deg"] <= ref], key=lambda r: -r["flexion_deg"])
    variantes = {"A1 (frontière franche, publié)": porte2_chaine(fl_a1, ex_a1)}
    resolution = {}
    for h in rampes:
        d = sortie / dossier_bord(h)
        fl = [json.loads(f.read_text(encoding="utf-8")) for f in d.glob("flexion_*.json")]
        ex = [json.loads(f.read_text(encoding="utf-8")) for f in d.glob("extension_*.json")]
        fl.sort(key=lambda r: r["flexion_deg"])
        ex.sort(key=lambda r: -r["flexion_deg"])
        if not fl or not ex or fl[-1]["flexion_deg"] != 145 or ex[-1]["flexion_deg"] != -1:
            raise SystemExit(f"h = {h} : balayage incomplet ({len(fl)} flexion, {len(ex)} extension)")
        r_ref = next(r for r in fl if abs(r["flexion_deg"] - ref) < 1e-9)
        meta = {s: json.loads((d / f"meta_{s}.json").read_text(encoding="utf-8")) for s in ("flexion", "extension")}
        v = porte2_chaine(fl, ex)
        v["porte_1_reference"] = {"ecart_au_repos_max_cm": r_ref["ecart_au_dqs_cm"]["max"],
                                  "det_J_min": r_ref["det_J"]["min"],
                                  "paires_de_peau_coupees": r_ref["peau_peau"]["paires_coupees"],
                                  "passe": r_ref["ecart_au_dqs_cm"]["max"] <= 1e-9 and abs(r_ref["det_J"]["min"] - 1)
                                  < 1e-6 and r_ref["peau_peau"]["paires_coupees"] == 0}
        v["rampe"] = meta["flexion"].get("bord_progressif")
        variantes[f"bord progressif h = {h:g} cm"] = v
        resolution[f"{h:g}"] = [{"flexion_deg": r["flexion_deg"], "det_min": r["det_J"]["min"],
                                 "secteur": r["det_J"]["secteur"], "triangles_negatifs": r["det_J"]["triangles_negatifs"],
                                 "min_par_secteur": r["det_J"]["min_par_secteur"], "iterations": r["iterations"],
                                 "dernier_pas_cm": r["dernier_pas_cm"], "paires_peau_coupees":
                                 r["peau_peau"]["paires_coupees"], "os_residuel_cm": r["os_residuel_cm"]}
                                for r in sorted(fl + ex, key=lambda r: r["flexion_deg"])]
    reg = registre_relu(sortie, "bord_resolution")
    vivants = [] if reg is None else reg["pid_encore_vivants_apres"]
    out = {"ticket": "FR3DV2-39", "objet": "A1 avec bord rigide lissé (rampe de raideur vers la pose rigide sur les "
                                          "derniers millimètres avant la limite lisse λ±(φ)) : porte 2 sur tout le "
                                          "balayage, comparée à A1 — MESURE SEULE",
           "note": "docs/FR3DV2-39-bord-lisse-hybride.md", "script": SCRIPT,
           "lanceur": "fr3d/blender/chair_deformable_coude_a1_lancer.py (--etape resolution_bord, assembler_bord)",
           "module": "fr3d/checks/chair_a1.py (rampe_bord, kappa_rampe, ARAP(kappa=...))",
           "base": "main = 506527e (merge de la PR #48)",
           "entrees": {"preps_du_pilote": {f: sha(sortie / f) for f in ("prep.json", "deformable.json",
                                                                            "deformable.npz", "scene_ref.npz")},
                       "a1_publie": str(a1.ARTEFACT_A1.relative_to(RACINE))},
           "regle_porte_2": a1_pub["porte_2_jacobien"]["regle"], "variantes": variantes,
           "resolution_par_angle": resolution, "processus": reg,
           "pid_encore_vivants_apres_toutes_les_etapes": vivants}
    cible = ARTEFACT_BORD if ecrire else sortie / ARTEFACT_BORD.name
    if ecrire and cible.exists():
        raise SystemExit(f"{cible} existe : la passe n'écrase aucun artefact")
    cible.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    journal(f"écrit : {cible}")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--sortie", required=True)
    p.add_argument("--etape", required=True, choices=("resolution", "rendu", "carte_det", "assembler",
                                                      "resolution_bord", "assembler_bord"))
    p.add_argument("--ecrire", action="store_true")
    p.add_argument("--rampes", type=float, nargs="+", default=[0.25, 0.5],
                   help="étape resolution_bord : largeurs h (cm) de la rampe du bord progressif")
    a = p.parse_args(argv)
    sortie = Path(a.sortie).resolve()
    (sortie / "lots").mkdir(parents=True, exist_ok=True)
    if a.etape == "resolution_bord":
        # bord rigide lissé (14/12/2026) : 2 Blender par largeur (flexion, extension), en parallèle, ≤ 8
        lots = [["--mode", "resolution", "--sortie", str(sortie), "--sens", s, "--rampe-cm", f"{h:g}",
                 "--dossier", dossier_bord(h)] for h in a.rampes for s in ("flexion", "extension")]
        if len(lots) > sl.PROCESSUS_MAX:
            p.error(f"{len(lots)} processus > {sl.PROCESSUS_MAX}")
        executer(lots, "bord_resolution", sortie)
        return 0
    if a.etape == "assembler_bord":
        return assembler_bord(sortie, a.rampes, a.ecrire)
    if a.etape == "resolution":
        executer([["--mode", "resolution", "--sortie", str(sortie), "--sens", s] for s in ("flexion", "extension")],
                 "a1_resolution", sortie)
        return 0
    if a.etape == "carte_det":
        # diagnostic du secteur 13 : vues rapprochées de la carte det J à 25° (flexion) et 2° (extension)
        executer([["--mode", "carte_det", "--sortie", str(sortie)]], "a1_carte_det", sortie)
        return 0
    if a.etape == "rendu":
        executer([["--mode", "rendu", "--sortie", str(sortie), "--angle", "145"]], "a1_rendu", sortie)
        return 0
    return assembler(sortie, a.ecrire)


if __name__ == "__main__":
    raise SystemExit(main())
