"""FR3DV2-39 passe 2 — bande lissée angulairement, porte du jacobien (puis contact, si la porte passe).

    python fr3d/blender/chair_deformable_coude_p2_lancer.py --sortie <dossier> --env-cache <env_cache phase 1> \
        --refs <refs Dummy 13> --bundle <human_base_meshes_bundle.blend> [--pente 9.0] [--ecrire]

1. `prep_rigide` : la prep de § 9.5 (chair_coude.py --mode prep), si absente du dossier — 1 Blender ;
2. `prep_deformable` : la prep du pilote (chair_deformable_coude.py --mode prep) avec la bande LISSÉE
   (FR3D_PENTE_LISSAGE = --pente ; cd.lisser_bornes : réduction seule) — 1 Blender ;
3. **porte a** (numpy, sans Blender) : det DΦ sur tout le balayage de la flexion (−1° → 145°, pas de 1°, autres DDL à la
   référence), en chaque point de la peau dense, de l'interface w_B = ½ hors des os et des nœuds de la grille δ_U dans U,
   pris dans la bande (0 < w < 1). Minimum par secteur publié. Un seul secteur négatif : ARRÊT (étape de contact non
   lancée), rapporté avec le secteur, l'angle et la valeur ;
4. l'artefact fr3d/articulations/chair_deformable_coude_p2.json (`--ecrire`, jamais par-dessus un fichier existant).
Blender : BelowNormal, registre <sortie>/lots/<étape>_processus.json, vérification qu'aucun PID ne vit encore.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

from fr3d.blender import sous_couche_lancer as sl  # noqa: E402
from fr3d.checks import chair_coude as cc  # noqa: E402
from fr3d.checks import chair_deformable as cd  # noqa: E402
from fr3d.checks import empreinte_b5 as eb  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402
from fr3d.checks import sous_couche_passe as sp  # noqa: E402

DDL = "B3.L.flexion"
SITES = ("bras.L", "avant_bras.L", "radius.L")
SITES_B = ("avant_bras.L", "radius.L")
ANGLES = list(range(-1, 146))


def journal(msg):
    print(f"[chair_deformable_p2 {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def executer(script, lots, etiquette, sortie):
    sl.SCRIPT = script
    return sl.executer(lots, etiquette, sortie)


def registre_relu(sortie, etape):
    f = sortie / "lots" / f"{etape}_processus.json"
    reg = json.loads(f.read_text(encoding="utf-8"))
    lots = reg.get("lots", [])
    return {"registre": str(f.relative_to(sortie)), "lots": lots, "deja_fait": True,
            "pid_encore_vivants_apres": [e["pid"] for e in lots if sl.pid_vivant(e["pid"])]}


class Bande:
    """La bande lissée, relue dans deformable.json (celle que la prep a réellement utilisée)."""

    def __init__(self, rap, T_ref_d):
        b = rap["bande"]
        self.axe = b["axe"]
        self.lo, self.hi = np.array(b["lo_cm"]), np.array(b["hi_cm"])
        self.Td_inv = cc.inv(T_ref_d)

    def w(self, X):
        return cd.poids_B(cc.appliquer(self.Td_inv, X), self.axe, self.lo, self.hi)

    def secteur(self, X):
        return cd.coordonnees(cc.appliquer(self.Td_inv, X), self.axe)[2]


def echantillons_porte(d, bd):
    """(X, kb, type, secteur) des points de la bande (0 < w < 1) où det DΦ est testé."""
    parts = []
    hors_os = ~d["interface_dans_os"]
    parts.append(("peau_dense", d["dense_X"], d["dense_kb"]))
    parts.append(("interface_hors_os", d["interface_X"][hors_os], d["interface_kb"][hors_os]))
    g = d["delta_U"]
    lo, h = d["grille_lo"], float(d["grille_h"])
    idx = np.argwhere(g > 0)
    Xg = lo + idx * h
    parts.append(("grille_dans_U", Xg, np.zeros(len(Xg), int)))
    out = []
    for nom, X, kb in parts:
        w = bd.w(X)
        m = (w > 0) & (w < 1)
        out.append((nom, X[m], np.asarray(kb)[m], bd.secteur(X[m])))
    return out


def porte_jacobien(sortie, rap, prep, cin):
    q_ref = prep["q_ref"]
    T_ref = {s: np.array(cin.monde(s, q_ref), float) for s in SITES}
    bd = Bande(rap, T_ref["avant_bras.L"])
    d = dict(np.load(sortie / "deformable.npz", allow_pickle=False))
    ech = echantillons_porte(d, bd)
    par_type = {nom: {"points": int(len(X)), "min_par_secteur": {}, "angle_du_min_par_secteur": {},
                      "premier_angle_negatif_par_secteur": {}} for nom, X, _, _ in ech}
    par_angle = []
    t0 = time.perf_counter()
    for a in ANGLES:
        q = dict(q_ref)
        q[DDL] = float(a)
        M = {s: np.array(cin.monde(s, q), float) @ cc.inv(T_ref[s]) for s in SITES}
        ligne = {"flexion_deg": a}
        for nom, X, kb, sect in ech:
            det = np.empty(len(X))
            for k, s in enumerate(SITES_B):
                mk = kb == k
                if mk.any():
                    det[mk], _ = cd.jacobien(X[mk], bd.w, M["bras.L"], M[s])
            pt = par_type[nom]
            mins = {}
            for s_ in range(cd.N_SECTEURS):
                ms = sect == s_
                if not ms.any():
                    continue
                v = float(det[ms].min())
                mins[s_] = v
                k_ = str(s_)
                if k_ not in pt["min_par_secteur"] or v < pt["min_par_secteur"][k_]:
                    pt["min_par_secteur"][k_] = v
                    pt["angle_du_min_par_secteur"][k_] = a
                if v <= 0 and k_ not in pt["premier_angle_negatif_par_secteur"]:
                    pt["premier_angle_negatif_par_secteur"][k_] = a
            ligne[nom] = {"det_min": float(det.min()) if len(det) else None,
                          "secteurs_negatifs": {str(k): round(v, 4) for k, v in mins.items() if v <= 0},
                          "points_negatifs": int((det <= 0).sum())}
        par_angle.append(ligne)
        if a % 10 == 0:
            journal(f"porte : {a}° fait ({time.perf_counter() - t0:.0f} s) ; peau dense det min "
                    f"{ligne['peau_dense']['det_min']:.4f}")
    for pt in par_type.values():
        pt["min_par_secteur"] = {k: round(v, 5) for k, v in
                                 sorted(pt["min_par_secteur"].items(), key=lambda x: int(x[0]))}
    chair = ("peau_dense", "interface_hors_os")
    negatifs = []
    for nom in chair:
        for k, v in par_type[nom]["min_par_secteur"].items():
            if v <= 0:
                negatifs.append({"type": nom, "secteur": int(k), "det_min": v,
                                 "angle_du_min_deg": par_type[nom]["angle_du_min_par_secteur"][k],
                                 "premier_angle_negatif_deg": par_type[nom]["premier_angle_negatif_par_secteur"][k]})
    pire = min(negatifs, key=lambda x: x["det_min"]) if negatifs else None
    min_chair = {}
    for s_ in range(cd.N_SECTEURS):
        v = [par_type[n]["min_par_secteur"].get(str(s_)) for n in chair]
        v = [x for x in v if x is not None]
        if v:
            min_chair[str(s_)] = min(v)
    return {"passe": not negatifs, "regle": "det DΦ > 0 en chaque point de la peau dense et de l'interface hors des os, "
                                           "dans la bande (0 < w < 1), à chaque angle du balayage ; la grille δ_U dans U "
                                           "(os compris) est publiée à part",
            "angles_deg": [ANGLES[0], ANGLES[-1], 1], "min_par_secteur_chair": min_chair,
            "secteurs_negatifs": sorted(negatifs, key=lambda x: (x["secteur"], x["type"])), "pire": pire,
            "par_type": par_type, "par_angle": par_angle, "duree_s": round(time.perf_counter() - t0, 1)}


PENTES_SENSIBILITE = (None, 12.0, 10.0, 9.0, 8.5, 8.0, 7.7)
ANGLES_SENSIBILITE = list(range(-1, 146, 4)) + [145]


def sensibilite_pente(sortie, rap, prep, cin):
    """Information (ne décide rien) : det DΦ min par secteur sur la PEAU DENSE (indépendante de la bande, contrairement
    à l'interface) pour d'autres bornes de pente, balayage au pas de 4°. None = la bande du pilote (pas de lissage)."""
    q_ref = prep["q_ref"]
    T_ref = {s: np.array(cin.monde(s, q_ref), float) for s in SITES}
    b = rap["bande"]
    lo0, hi0 = np.array(b["lo_pilote_cm"]), np.array(b["hi_pilote_cm"])
    d = np.load(sortie / "deformable.npz", allow_pickle=False)
    X0, kb0 = d["dense_X"], d["dense_kb"]
    Ms = []
    for a in ANGLES_SENSIBILITE:
        q = dict(q_ref)
        q[DDL] = float(a)
        Ms.append((a, {s: np.array(cin.monde(s, q), float) @ cc.inv(T_ref[s]) for s in SITES}))
    out = {}
    for S in PENTES_SENSIBILITE:
        lo, hi = (lo0, hi0) if S is None else cd.lisser_bornes(lo0, hi0, S)
        rb = {"bande": {"axe": b["axe"], "lo_cm": lo.tolist(), "hi_cm": hi.tolist()}}
        bd = Bande(rb, T_ref["avant_bras.L"])
        w = bd.w(X0)
        m = (w > 0) & (w < 1)
        X, kb, sect = X0[m], kb0[m], bd.secteur(X0[m])
        mins = {}
        for a, M in Ms:
            det = np.empty(len(X))
            for k, s in enumerate(SITES_B):
                mk = kb == k
                if mk.any():
                    det[mk], _ = cd.jacobien(X[mk], bd.w, M["bras.L"], M[s])
            for s_ in range(cd.N_SECTEURS):
                ms = sect == s_
                if ms.any():
                    v = float(det[ms].min())
                    if str(s_) not in mins or v < mins[str(s_)][0]:
                        mins[str(s_)] = (v, a)
        cle = "pilote" if S is None else f"S={S:g}"
        out[cle] = {"largeurs_cm": (hi - lo).round(4).tolist(),
                    "det_min_global": round(min(v for v, _ in mins.values()), 4),
                    "secteurs_negatifs_min_et_angle": {k: [round(v, 4), a] for k, (v, a) in sorted(
                        mins.items(), key=lambda x: int(x[0])) if v <= 0}}
        journal(f"sensibilité {cle} : det min {out[cle]['det_min_global']}")
    return {"objet": "information : det DΦ min sur la peau dense dans la bande, pour d'autres bornes de pente S ; "
                     "angles −1 → 145° au pas de 4°", "par_pente": out}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--sortie", required=True)
    p.add_argument("--env-cache", dest="env_cache", required=True)
    p.add_argument("--refs", required=True)
    p.add_argument("--bundle", required=True)
    p.add_argument("--pente", type=float, default=cd.PENTE_LISSAGE_CM)
    p.add_argument("--ecrire", action="store_true")
    a = p.parse_args(argv)
    sortie = Path(a.sortie).resolve()
    (sortie / "lots").mkdir(parents=True, exist_ok=True)
    registres = {}
    if not (sortie / "prep.json").is_file():
        registres["prep_rigide"] = executer("fr3d/blender/chair_coude.py",
                                            [["--mode", "prep", "--sortie", str(sortie), "--env-cache", a.env_cache,
                                              "--refs", a.refs, "--bundle", a.bundle]], "prep_rigide", sortie)
    if not (sortie / "deformable.json").is_file():
        os.environ["FR3D_PENTE_LISSAGE"] = repr(a.pente)
        registres["prep_deformable"] = executer("fr3d/blender/chair_deformable_coude.py",
                                                [["--mode", "prep", "--sortie", str(sortie)]], "prep_deformable", sortie)
    for etape in ("prep_rigide", "prep_deformable"):
        if etape not in registres and (sortie / "lots" / f"{etape}_processus.json").is_file():
            registres[etape] = registre_relu(sortie, etape)
    prep = json.loads((sortie / "prep.json").read_text(encoding="utf-8"))
    rap = json.loads((sortie / "deformable.json").read_text(encoding="utf-8"))
    b = rap["bande"]
    if b.get("pente_lissage_cm_par_secteur") != a.pente:
        raise SystemExit(f"deformable.json : pente {b.get('pente_lissage_cm_par_secteur')} != --pente {a.pente}")
    lo0, hi0 = np.array(b["lo_pilote_cm"]), np.array(b["hi_pilote_cm"])
    lo1, hi1 = np.array(b["lo_cm"]), np.array(b["hi_cm"])
    s_star, (i_, j_) = cd.pente_min_faisable(lo0, hi0)
    reduits = [{"secteur": k, "pilote_cm": [round(lo0[k], 4), round(hi0[k], 4)],
                "largeur_pilote_cm": round(hi0[k] - lo0[k], 4), "lisse_cm": [round(lo1[k], 4), round(hi1[k], 4)], "largeur_lissee_cm": round(hi1[k] - lo1[k], 4)}
               for k in range(cd.N_SECTEURS) if abs(lo1[k] - lo0[k]) > 1e-9 or abs(hi1[k] - hi0[k]) > 1e-9]
    assert np.all(lo1 >= lo0 - 1e-9) and np.all(hi1 <= hi0 + 1e-9), "la bande lissée sort de la bande du pilote"
    pente_pilote = max(float(np.max(np.abs(np.roll(x, -1) - x))) for x in (lo0, hi0))
    lissage = {"regle": "λ⁻'_k = max_j (λ⁻_j − S·d(k,j)), λ⁺'_k = min_j (λ⁺_j + S·d(k,j)), d = distance en secteurs sur "
                        "le cercle : la plus petite réduction qui borne la pente à S entre secteurs voisins ; fenêtre = "
                        "tout le cercle (enveloppe lipschitzienne, équivaut à propager la borne de voisin en voisin) ; "
                        "bords : aucun en φ (périodique), en λ les plafonds (demi-distance au joint suivant) inchangés "
                        "puisque chaque bande est contenue dans celle du pilote ; interpolation linéaire en angle "
                        "entre centres de secteurs ensuite, comme le pilote",
               "pente_S_cm_par_secteur": a.pente, "pente_max_du_pilote_cm_par_secteur": round(pente_pilote, 4),
               "pente_min_faisable_par_reduction_cm_par_secteur": round(s_star, 4),
               "pente_min_fixee_par": {"secteur_lambda_moins": i_, "secteur_lambda_plus": j_,
                                       "explication": f"λ⁻ du secteur {i_} ({lo0[i_]:.3f}) est au-dessus de λ⁺ du "
                                                      f"secteur {j_} ({hi0[j_]:.3f}) : les deux bandes sont disjointes ; "
                                                      "aucune réduction ne rapproche leurs bornes"},
               "secteurs_reduits": reduits, "nombre_de_secteurs_reduits": len(reduits),
               "lo_cm": lo1.round(4).tolist(), "hi_cm": hi1.round(4).tolist()}
    journal(f"lissage : S = {a.pente}, S* = {s_star:.4f}, {len(reduits)} secteurs réduits")
    cin = ce.Cinematique(ce.ddl_depuis_artefacts(RACINE))
    porte = porte_jacobien(sortie, rap, prep, cin)
    journal(f"porte a : {'PASSE' if porte['passe'] else 'ÉCHOUE'} ; pire {porte['pire']}")
    sensib = sensibilite_pente(sortie, rap, prep, cin)
    vivants = [pid for reg in registres.values() for pid in reg.get("pid_encore_vivants_apres", [])]
    out = {
        "ticket": "FR3DV2-39", "objet": "passe 2 du pilote coude de la chair déformable : bande lissée angulairement "
                                        "(réduction seule), porte du jacobien, puis étape de contact si la porte passe ; "
                                        "MESURE SEULE (aucune enveloppe, butée, seuil ni poids existant modifié)",
        "note": "docs/FR3DV2-39-chair-deformable.md, partie 4",
        "lanceur": "fr3d/blender/chair_deformable_coude_p2_lancer.py",
        "module": "fr3d/checks/chair_deformable.py", "parametres": {"B5": eb.empreinte_b5()},
        "bundle_sha256": prep["bundle_sha256"], "q_ref": prep["q_ref"],
        "flexion_reference_deg": float(prep["q_ref"][DDL]),
        "e_min_cm": sp.e_min_cm(), "tolerance_cm": cc.TOL_CM,
        "bande_lissee": lissage, "bande_prep": b,
        "porte_a_jacobien": porte, "sensibilite_a_la_pente": sensib,
        "arret": None if porte["passe"] else {
            "porte": "a (det J > 0 partout sur le balayage)", "etape_b_contact": "non lancée",
            "mesures_c_d_e": "non lancées (la porte a échoue avant)"},
        "prep_deformable": {k: v for k, v in rap.items() if k != "bande"},
        "processus": registres, "pid_encore_vivants_apres_toutes_les_etapes": vivants,
    }
    cible = cd.ARTEFACT_P2 if a.ecrire else sortie / "chair_deformable_coude_p2.json"
    if a.ecrire and cible.exists():
        raise SystemExit(f"{cible} existe : la passe n'écrase aucun artefact")
    cible.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    journal(f"écrit : {cible}")
    if not porte["passe"]:
        journal("ARRÊT : porte a échouée, l'étape de contact n'est pas lancée")
        return 2
    journal("porte a passée : l'étape de contact (b) reste à lancer")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
