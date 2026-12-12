"""FR3DV2-27 § 32 — les contrôles d'une variante de B5, rejoués d'un bloc, chiffres bruts :

- pose 1 : pulpe du pouce au pli de la MCP de l'index (`pose1_index_s31.mesurer`, dans les butées de la variante) ;
- poing : modèle à éventail retenu (k = 31°, MC1 48 / 39), quatre doigts enroulés 90 / 100 / 70 — paires pénétrantes
  sur paires contrôlées, croisement annulaire / auriculaire (`mesure_pouce_enroule.poing`) ;
- éventail : k retenu (`eventail.K_RETENU_DEG`) et relevés de la photo (`eventail_photo.mesure`) ;
- pince : `cm.resoudre_pince("L")` (ok, exacte, face à face) ;
- recouvrement pouce / auriculaire sur la POSE FIGÉE (`mesure_construction_s27.t_pose_figee`, 88 poses) ;
- pose 2 : `pose2_pouce_annulaire.mesurer()` (P1 visé à 54,5° sous contact).

La variante est appliquée SANS toucher au dépôt : le source de `b5_main` est lu, les lignes nommées sont remplacées,
et le module est exécuté sous son nom avant tout autre import (les valeurs par défaut `p = B5.PARAMS` des modules de
contrôle lisent donc la variante). Sans option : B5 tel qu'il est dans l'arbre.

    python fr3d/checks/controles_s32.py <sortie.json> [--butees-cmc F,E,AB,AD] [--p2-pouce-hl X] [--cmc U,V,W]
                                        [--sans pose1,poing,...]
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import sys
import time

RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, RACINE)
os.chdir(RACINE)


def _opt(nom, defaut=None):
    return sys.argv[sys.argv.index(nom) + 1] if nom in sys.argv else defaut


def charger_variante(butees_cmc: tuple | None = None, p2_pouce_hl: float | None = None, cmc: tuple | None = None):
    """Exécute `b5_main` modifié en mémoire sous le nom `fr3d.articulations.b5_main`."""
    chemin = os.path.join(RACINE, "fr3d", "articulations", "b5_main.py")
    src = open(chemin, encoding="utf-8").read()
    if cmc is not None:   # § 34.2 : le centre de la CMC 1 (u, v, w), le recul unique
        src, n = re.subn(r"    cmc: tuple = \([-\d.]+, [-\d.]+, [-\d.]+\)",
                         "    cmc: tuple = ({!r}, {!r}, {!r})".format(*cmc), src)
        assert n == 1, "ligne cmc introuvable"
    if butees_cmc is not None:
        f, e, ab, ad = butees_cmc
        src, n = re.subn(r"    butees_cmc: tuple = \(\(\"flexion\", [\d.]+\), \(\"extension\", [\d.]+\), "
                         r"\(\"abduction\", [\d.]+\), \(\"adduction\", [\d.]+\)\)",
                         f'    butees_cmc: tuple = (("flexion", {f}), ("extension", {e}), ("abduction", {ab}), '
                         f'("adduction", {ad}))', src)
        assert n == 1, "ligne butees_cmc introuvable"
    if p2_pouce_hl is not None:
        src, n = re.subn(r"SEGMENTS_POUCE_CAO_2021 = \(0\.233, 0\.179, [\d.]+\)",
                         f"SEGMENTS_POUCE_CAO_2021 = (0.233, 0.179, {p2_pouce_hl!r})", src)
        assert n == 1, "ligne SEGMENTS_POUCE_CAO_2021 introuvable"
    import fr3d.articulations as pkg  # noqa: F401
    spec = importlib.util.spec_from_loader("fr3d.articulations.b5_main", loader=None, origin=chemin)
    mod = importlib.util.module_from_spec(spec)
    mod.__file__ = chemin
    sys.modules["fr3d.articulations.b5_main"] = mod
    exec(compile(src, chemin, "exec"), mod.__dict__)
    pkg.b5_main = mod
    return mod


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    b = _opt("--butees-cmc")
    p2 = _opt("--p2-pouce-hl")
    c = _opt("--cmc")
    sans = set((_opt("--sans", "") or "").split(",")) - {""}
    B5 = charger_variante(tuple(float(x) for x in b.split(",")) if b else None, float(p2) if p2 else None,
                          tuple(float(x) for x in c.split(",")) if c else None)
    from fr3d.checks import eventail as E
    from fr3d.checks import eventail_photo as EP
    from fr3d.checks import main as cm
    from fr3d.checks import mesure_construction_s27 as M
    from fr3d.checks import mesure_pouce_enroule as MP
    from fr3d.checks import pose1_index_s31 as P1
    from fr3d.checks import pose2_pouce_annulaire as P2
    p = B5.PARAMS
    out = {"butees_cmc": dict(p.butees_cmc), "cmc_uvw_cm": list(p.cmc),"segments_pouce_cm": [round(x, 4) for x in p.longueurs("pouce")],
           "segments_pouce_hl": list(B5.SEGMENTS_BUCHHOLZ["pouce"]), "duree_s": {}}

    def etape(nom, fn):
        if nom in sans:
            return
        t0 = time.time()
        out[nom] = fn()
        out["duree_s"][nom] = round(time.time() - t0, 1)
        print(nom, json.dumps(out[nom], ensure_ascii=False, default=str)[:600], flush=True)

    def pose1():
        r = P1.mesurer()
        return {k: r[k] for k in ("distance_cm", "angle_p1_deg", "angles_deg", "pulpe_uvw", "pli_uvw", "penetrations")}

    def poing():
        k, pr = E.modele_retenu()
        r = MP.poing(k, MP.PLEIN, pr)
        return {"k_deg": k, "paires_penetrantes": len(r["paires"]), "paires_controlees": r["paires_controlees"],
                "croisement_annulaire_auriculaire_cm": r["croisement_annulaire_auriculaire_cm"],
                "paires": r["paires"][:5]}

    def eventail():
        return {"k_retenu_deg": E.K_RETENU_DEG, "k_photo_deg": [EP.mesure(1)["ecart_2_5_deg"],
                                                                 EP.mesure(2)["ecart_2_5_deg"]]}

    def pince():
        s = cm.resoudre_pince("L")
        return {"ok": s["ok"], "exacte": s.get("exacte"), "face_a_face_deg": round(s["face_a_face_deg"], 2),
                "residu_cm": s.get("residu_cm")}

    def recouvrement():
        _, r = M.t_pose_figee()
        return {"pose": r["pose_pouce"], **r["recouvrement_88"], "penetrations": r["penetrations"]}

    def pose2():
        r = P2.mesurer()
        return {k: r[k] for k in ("distance_cm", "angle_p1_deg", "ecart_p1_deg", "contact", "angles_deg",
                                  "butees_atteintes", "penetrations")}

    for nom, fn in (("pose1", pose1), ("poing", poing), ("eventail", eventail), ("pince", pince),
                    ("recouvrement", recouvrement), ("pose2", pose2)):
        etape(nom, fn)
    with open(sys.argv[1], "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1, default=str)


if __name__ == "__main__":
    main()
