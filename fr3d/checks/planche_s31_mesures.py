"""FR3DV2-27 § 31.7 — mesures de la planche avant / après (pose 1, pose 2, poing), sur l'arbre `<racine>` (AVANT : un
worktree détaché de 5e1d2f4 ; APRÈS : ce dépôt). Ne lit que ce qui existe dans les deux arbres ; ce qui n'existe que
dans l'après (pose figée du recouvrement, P1 visé de la pose 2) est lu s'il existe.

- pose 1 : la pulpe au pli de la MCP de l'index (§ 29.2 / § 31.5), meilleure pose dans les butées de l'arbre ;
- pose 2 : `pose2_pouce_annulaire.mesurer()` de l'arbre (avant : contact le plus proche ; après : P1 visé à 54,5°) ;
- poing : les quatre doigts enroulés (90 / 100 / 70, `mesure_pouce_enroule.PLEIN`), le pouce au repos (neutre) ;
  le croisement annulaire / auriculaire du modèle retenu (`mesure_pouce_enroule.poing`) ;
- les centres du pouce posés (C, MCP, IP, bout) pour entourer la base de la CMC 1 et les segments MC1 / P1 / P2 ;
- libellés : rapport pouce / index, base u, recouvrement (avant : l'indicateur ; après : la pose figée), pince.

    python fr3d/checks/planche_s31_mesures.py <racine> <sortie.json>
"""
import json
import os
import sys

RACINE = os.path.abspath(sys.argv[1])
sys.path.insert(0, RACINE)
os.chdir(RACINE)

import numpy as np  # noqa: E402

from fr3d.articulations import b5_main as B5  # noqa: E402
from fr3d.checks import cmc1_position_s29 as CP  # noqa: E402
from fr3d.checks import eventail as E  # noqa: E402
from fr3d.checks import main as cm  # noqa: E402
from fr3d.checks import mesure_construction_s27 as M  # noqa: E402
from fr3d.checks import mesure_kapandji10_suite as S  # noqa: E402
from fr3d.checks import mesure_pouce_enroule as MP  # noqa: E402
from fr3d.checks import pose2_pouce_annulaire as P2  # noqa: E402


def centres(pose: dict, p) -> dict:
    T = B5.transformations(pose, p, "L")
    cp = B5.centres_pouce(p)
    return {"C": list(T["pouce_mc"].point(B5.local(p.cmc))), "MCP": list(T["pouce_mc"].point(cp["pouce_mcp"])),
            "IP": list(T["pouce_p1"].point(cp["pouce_ip"])), "bout": list(T["pouce_p2"].point(cp["bout"]))}


def pose1() -> dict:
    m = S.Main(cible="majeur_annulaire")
    u = CP.lecture_photo()["pli_index_hl"] * m.p.longueur_main
    m.cible = np.array(B5.local((u, B5.v_doigt("index", m.p) - m.p.rayons[0], 0.0)))
    m.cible_uvw = m.uvw(m.cible)
    r = m.meilleure()
    pose = m.pose(r[:4])
    return {"angles": [float(x) for x in r[:4]], "distance_cm": round(r[4], 4), "angle_p1_deg": round(r[5], 2),
            "pose": pose, "cible_monde": [float(x) for x in m.cible], "centres": centres(pose, m.p),
            "penetrations": m.penetrations_tout(r[:4])}


def pose2() -> dict:
    r = P2.mesurer()
    m = P2.Pose2()
    ang = [r["angles_deg"][c] for c in S.CLES]
    pose = m.pose(ang)
    cible = B5.transformations(pose, m.p, "L")["annulaire_p3"].point(B5.centres_doigt("annulaire", m.p)["bout"])
    return {"angles": ang, "distance_cm": r["distance_cm"], "angle_p1_deg": r["angle_p1_deg"], "pose": pose,
            "cible_monde": list(cible), "centres": centres(pose, m.p), "penetrations": r["penetrations"],
            "p1_vise_deg": r.get("p1_vise_deg")}


def poing() -> dict:
    p = B5.PARAMS
    pose = {"doigts": {d: dict(MP.PLEIN) for d in B5.DOIGTS}}
    k, pr = E.modele_retenu()
    r = MP.poing(k, MP.PLEIN, pr)
    mcp = B5.centres_doigt("majeur", p)["mcp"]
    return {"angles": None, "pose": pose, "cible_monde": list(mcp), "centres": centres(pose, p),
            "croisement_annulaire_auriculaire_cm": r["croisement_annulaire_auriculaire_cm"],
            "paires_controlees": r["paires_controlees"], "k_deg": k}


def libelles() -> dict:
    p = B5.PARAMS
    L = MP.longueurs()
    if hasattr(M, "t_pose_figee"):
        _, rf = M.t_pose_figee()
        rec = {"definition": "pose figée", "pose": rf["pose_pouce"], **rf["recouvrement_88"],
               "penetrations": rf["penetrations"]}
    else:
        _, ra = M.t_arche(M.RETENU_MC5)
        rec = {"definition": "meilleure pose vers la base", "pose": ra["pouce_vers_base_auriculaire"]["angles_deg"],
               **ra["recouvrement_88"], "penetrations": ra["penetrations"]}
    s = cm.resoudre_pince("L")
    return {"rapport_pouce_index": L["rapport_b5"], "pouce_p1_p2_cm": L["pouce_p1_p2_cm"],
            "base_cmc_u_cm": p.cmc[0], "segments_pouce_cm": [round(x, 3) for x in p.longueurs("pouce")],
            "neutre_deg": [p.pouce_neutre_radial_deg, p.pouce_neutre_palmaire_deg],
            "orientation_axiale_deg": p.pouce_orientation_axiale_deg, "butees_cmc": dict(p.butees_cmc),
            "recouvrement": rec, "pince": {"ok": s["ok"], "face_a_face_deg": round(s["face_a_face_deg"], 2)}}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sha = os.popen(f'git -C "{RACINE}" rev-parse --short HEAD').read().strip()
    out = {"racine_sha": sha, "pose1": pose1(), "pose2": pose2(), "poing": poing(), "libelles": libelles()}
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    print(json.dumps({k: (v if k in ("racine_sha", "libelles") else {x: v[x] for x in v if x not in ("pose", "centres")})
                      for k, v in out.items()}, ensure_ascii=False, default=str)[:3000])
