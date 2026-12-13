"""FR3DV2-39 A1 — diagnostic du secteur 13 et porte 2 sans le secteur 13 (MESURE seule, sans nouvelle résolution).

    python fr3d/blender/chair_deformable_coude_a1_diag13.py --sortie <dossier de la résolution A1> [--ecrire]

Relit les positions posées de la résolution A1 (`<sortie>/a1_final/*.npz`, celles de l'artefact
chair_deformable_coude_a1.json) et :
1. décrit le secteur 13 (bande, voisins, coupe 10-12, segments rigides, bords ouverts du remaillage du pilote) ;
2. liste les triangles inversés (det J ≤ 0) au premier angle de casse de chaque sens (25° et 2°) : secteur, poids,
   sommets libres / rigides / îlots (posés par le DQS), distance au bord ouvert du remaillage, à la ligne de coupe, à la
   limite rigide ; « sur le bord » ou « à l'intérieur » ;
3. refait la porte 2 sur tout le balayage (−1° → 145°) en EXCLUANT le secteur 13 : premier angle de casse par secteur
   (ou « tient »).
Écrit fr3d/articulations/chair_deformable_coude_a1_diag13.json (`--ecrire`, jamais par-dessus un fichier existant).
Sans Blender (numpy) ; la vue rapprochée de la carte det J est faite par
`chair_deformable_coude_a1.py --mode carte_det` (1 Blender).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

from fr3d.checks import chair_a1 as a1  # noqa: E402
from fr3d.checks import chair_coude as cc  # noqa: E402
from fr3d.checks import chair_deformable as cd  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402

DDL = "B3.L.flexion"
SITES = ("bras.L", "avant_bras.L", "radius.L")
SITES_B = SITES[1:]
SECTEUR = 13
ARTEFACT = RACINE / "fr3d/articulations/chair_deformable_coude_a1_diag13.json"
BORD_CM = 0.5        # « sur le bord » : à moins de 2 arêtes du remaillage (0,25 cm) d'un bord ou de la coupe


class Peau:
    """La même peau que la passe A1 (fr3d/blender/chair_deformable_coude_a1.py, classe Peau), sans Blender."""

    def __init__(self, sortie: Path):
        self.prep = json.loads((sortie / "prep.json").read_text(encoding="utf-8"))
        self.rap = json.loads((sortie / "deformable.json").read_text(encoding="utf-8"))
        d = np.load(sortie / "deformable.npz", allow_pickle=False)
        X0, self.T0 = d["peau_X"], d["peau_T"].astype(np.int64)
        w0, kb0, s0 = d["peau_w"], d["peau_kb"], d["peau_secteur"]
        self.c = a1.decouper_volets(self.T0, w0, s0)
        o = self.c["orig"]
        self.V0, self.T = X0[o], self.c["T"]
        self.w, self.kb, self.sect = w0[o], kb0[o], s0[o]
        self.n = len(self.V0)
        base = a1.libres_de_base(self.w, self.c["volet"])
        self.libre, self.exclus = a1.libres_ancres(self.n, self.T, base)
        self.ilot = base & ~self.libre                      # dans la bande, sans ancre : posé par le DQS du pilote
        self.cin = ce.Cinematique(ce.ddl_depuis_artefacts(RACINE))
        self.q_ref = self.prep["q_ref"]
        self.T_ref = {s: np.array(self.cin.monde(s, self.q_ref), float) for s in SITES}
        self.tw = self.w[self.T].mean(1)
        self.tkb = (self.kb[self.T].mean(1) > 0.5).astype(int)
        self.tsect = self.sect[self.T[:, 0]]
        self.tc0 = self.V0[self.T].mean(1)
        b = self.rap["bande"]
        self.axe, self.lo, self.hi = b["axe"], np.array(b["lo_cm"]), np.array(b["hi_cm"])
        self.Td_inv = cc.inv(self.T_ref["avant_bras.L"])

    def M(self, angle):
        q = dict(self.q_ref)
        q[DDL] = float(angle)
        return {s: np.array(self.cin.monde(s, q), float) @ cc.inv(self.T_ref[s]) for s in SITES}

    def det(self, X, angle):
        return a1.det_triangles(X, self.V0, self.T, a1.rotations_dqs(self.tw, self.tkb, self.M(angle), SITES_B))

    def coord(self, X):
        return cd.coordonnees(cc.appliquer(self.Td_inv, X), self.axe)


def aretes_de_bord(T):
    """Arêtes utilisées par un seul triangle (bords ouverts)."""
    e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1)
    u, cnt = np.unique(e, axis=0, return_counts=True)
    return u[cnt == 1]


def dist_points_segments(P, A, B):
    """Distance de chaque point P à l'ensemble des segments [A, B] (min)."""
    out = np.full(len(P), np.inf)
    AB = B - A
    L2 = np.maximum((AB ** 2).sum(1), 1e-15)
    for i in range(0, len(P), 256):
        p = P[i:i + 256, None, :]
        t = np.clip(((p - A[None]) * AB[None]).sum(2) / L2[None], 0, 1)
        d = np.linalg.norm(p - (A[None] + t[..., None] * AB[None]), axis=2)
        out[i:i + 256] = d.min(1)
    return out


def lire(sortie, sens, angle):
    return np.load(sortie / a1.DOSSIER_RESULTATS / f"{sens}_{int(round(angle * 10)):+05d}.npz")["X"]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--sortie", required=True)
    p.add_argument("--ecrire", action="store_true")
    a = p.parse_args(argv)
    sortie = Path(a.sortie).resolve()
    pz = Peau(sortie)
    art_a1 = json.loads((RACINE / "fr3d/articulations/chair_deformable_coude_a1.json").read_text(encoding="utf-8"))
    p2 = art_a1["porte_2_jacobien"]
    a_fl = p2["premier_angle_casse_flexion"]["flexion_deg"]
    a_ex = p2["premier_angle_casse_extension"]["flexion_deg"]

    # ---- bords : bords ouverts du remaillage du pilote (avant la coupe), ligne de coupe 10-12, limite rigide
    bord0 = aretes_de_bord(pz.T0)
    o = pz.c["orig"]
    V0_orig = np.zeros((int(o.max()) + 1, 3))
    V0_orig[o] = pz.V0
    bord_A, bord_B = V0_orig[bord0[:, 0]], V0_orig[bord0[:, 1]]
    ac = pz.c["aretes_coupe"]
    coupe_A, coupe_B = pz.V0[ac[:, 0]], pz.V0[ac[:, 1]]
    # limite rigide : arêtes entre un sommet libre et un sommet imposé
    E = np.sort(np.concatenate([pz.T[:, [0, 1]], pz.T[:, [1, 2]], pz.T[:, [2, 0]]]), axis=1)
    E = np.unique(E, axis=0)
    lim = E[pz.libre[E[:, 0]] != pz.libre[E[:, 1]]]
    lim_A, lim_B = pz.V0[lim[:, 0]], pz.V0[lim[:, 1]]

    lam_t, phi_t, _s, rho_t = pz.coord(pz.tc0)
    in13 = pz.tsect == SECTEUR
    # ---- 1. le secteur 13, géométriquement
    nb_bord_13 = int(np.isin(bord0, pz.T0[pz.sect[pz.T0[:, 0]] == SECTEUR]).all(1).sum())
    v13 = np.unique(pz.T[in13])
    geo = {
        "bande_cm": [float(pz.lo[SECTEUR]), float(pz.hi[SECTEUR])], "largeur_cm": float(pz.hi[SECTEUR] - pz.lo[SECTEUR]),
        "voisins": {str(k): {"bande_cm": [float(pz.lo[k]), float(pz.hi[k])],
                             "role": "coupé (volet)" if k in a1.SECTEURS_COUPES else
                             ("pli antérieur" if k in cd.SECTEURS_PLI else "continu")} for k in (12, 14)},
        "phi_deg": [round(SECTEUR * 22.5 - 11.25, 2), round(SECTEUR * 22.5 + 11.25, 2)],
        "limite_avec_la_coupe_phi_deg": 12.5 * 22.5,
        "triangles": int(in13.sum()), "sommets": int(len(v13)),
        "sommets_libres": int(pz.libre[v13].sum()), "sommets_ilots_dqs": int(pz.ilot[v13].sum()),
        "sommets_rigides_bras": int(((~pz.libre[v13]) & (pz.w[v13] <= 0)).sum()),
        "sommets_rigides_avant_bras": int(((~pz.libre[v13]) & (pz.w[v13] >= 1) & (pz.kb[v13] == 0)).sum()),
        "sommets_rigides_radius": int(((~pz.libre[v13]) & (pz.w[v13] >= 1) & (pz.kb[v13] == 1)).sum()),
        "aretes_de_bord_ouvert_du_remaillage_dans_le_secteur": nb_bord_13,
        "triangles_du_secteur_a_moins_de_0_5_cm_d_un_bord_ouvert": int(
            (dist_points_segments(pz.tc0[in13], bord_A, bord_B) < BORD_CM).sum()),
    }

    def position(Pc):
        db = dist_points_segments(Pc, bord_A, bord_B)
        dc = dist_points_segments(Pc, coupe_A, coupe_B)
        dl = dist_points_segments(Pc, lim_A, lim_B)
        pos = ["sur le bord ouvert du remaillage" if b < BORD_CM else ("contre la ligne de coupe" if c < BORD_CM else
               ("contre la limite rigide (enveloppe)" if l_ < BORD_CM else "à l'intérieur de la bande"))
               for b, c, l_ in zip(db, dc, dl)]
        return db, dc, dl, pos

    # ---- 2. triangles inversés au premier angle de casse
    def inverses(sens, angle):
        X = lire(sortie, sens, angle)
        d = pz.det(X, angle)
        idx = np.nonzero(d <= 0)[0]
        Pc = pz.tc0[idx]
        db = dist_points_segments(Pc, bord_A, bord_B)
        dc = dist_points_segments(Pc, coupe_A, coupe_B)
        dl = dist_points_segments(Pc, lim_A, lim_B)
        lam, phi, sect, rho = pz.coord(Pc)
        lo_, hi_ = cd.interp_angle(phi, pz.lo), cd.interp_angle(phi, pz.hi)
        out = []
        # pente de la limite rigide λ⁺(φ) (interpolation linéaire entre centres de secteurs) : cm de λ par cm d'arc
        pas = 2 * math.pi / cd.N_SECTEURS
        k0 = np.floor(phi / pas).astype(int) % cd.N_SECTEURS
        dhi = (pz.hi[(k0 + 1) % cd.N_SECTEURS] - pz.hi[k0]) / pas / np.maximum(rho, 1e-9)
        for j, t in enumerate(idx.tolist()):
            vs = pz.T[t]
            out.append({
                "pente_limite_rigide_cm_par_cm_d_arc": round(float(dhi[j]), 3),
                "angle_limite_rigide_axe_du_membre_deg": round(math.degrees(math.atan2(1.0, abs(float(dhi[j])))), 1),
                "secteurs_interpoles": [int(k0[j]), int((k0[j] + 1) % cd.N_SECTEURS)],
                "triangle": t, "det": round(float(d[t]), 5), "secteur": int(pz.tsect[t]),
                "centre_repos_xyz": pz.tc0[t].round(4).tolist(),
                "phi_deg": round(math.degrees(float(phi[j])), 2), "lambda_cm": round(float(lam[j]), 3),
                "bande_a_cet_angle_cm": [round(float(lo_[j]), 3), round(float(hi_[j]), 3)], "rho_cm": round(float(rho[j]), 2),
                "w_sommets": [round(float(pz.w[v]), 4) for v in vs],
                "sommets": ["libre" if pz.libre[v] else ("ilot_dqs" if pz.ilot[v] else
                            ("rigide_bras" if pz.w[v] <= 0 else ("rigide_radius" if pz.kb[v] else "rigide_avant_bras")))
                            for v in vs],
                "distance_bord_ouvert_remaillage_cm": round(float(db[j]), 3),
                "distance_ligne_de_coupe_cm": round(float(dc[j]), 3),
                "distance_limite_rigide_cm": round(float(dl[j]), 3),
                "position": "sur le bord ouvert du remaillage" if db[j] < BORD_CM else
                            ("contre la ligne de coupe" if dc[j] < BORD_CM else
                             ("contre la limite rigide (enveloppe)" if dl[j] < BORD_CM else "à l'intérieur de la bande"))})
        return {"sens": sens, "flexion_deg": angle, "triangles_inverses": len(idx), "triangles": out}

    inv = {"flexion": inverses("flexion", a_fl), "extension": inverses("extension", a_ex)}

    # ---- 3. porte 2 sans le secteur 13
    angles_fl = [float(x["flexion_deg"]) for x in p2["par_angle"] if x["flexion_deg"] >= 17]
    angles_ex = [float(x["flexion_deg"]) for x in p2["par_angle"] if x["flexion_deg"] <= 17]
    # état du solveur A1 à chaque angle : un repli qui apparaît quand le contact ne converge pas est moins sûr
    etat = {float(r["flexion_deg"]): {"paires_de_peau_coupees": r["peau_peau"]["paires_coupees"],
                                      "dernier_pas_cm": round(r["dernier_pas_cm"], 5)}
            for r in art_a1["resolution_par_angle"]}
    premier = {}
    min_sect = {}
    for sens, angles in (("flexion", sorted(angles_fl)), ("extension", sorted(angles_ex, reverse=True))):
        for ang in angles:
            X = lire(sortie, sens, ang)
            d = pz.det(X, ang)
            for k in range(cd.N_SECTEURS):
                if k == SECTEUR:
                    continue
                m = pz.tsect == k
                v = float(d[m].min())
                cle = str(k)
                min_sect.setdefault(cle, {}).setdefault(sens, (v, ang))
                if v < min_sect[cle][sens][0]:
                    min_sect[cle][sens] = (v, ang)
                if v <= 0 and (cle, sens) not in premier:
                    t = int(np.nonzero(m)[0][np.argmin(d[m])])
                    db, dc, dl, pos = position(pz.tc0[t][None, :])
                    tv = int(pz.c["tri_volet"][t])
                    premier[(cle, sens)] = {"angle_deg": ang, "det": round(v, 5), "triangle": t,
                                            "triangles_inverses": int((d[m] <= 0).sum()),
                                            "centre_repos_xyz": pz.tc0[t].round(4).tolist(),
                                            "volet": {-1: "peau continue", 0: "volet A", 1: "volet B"}[tv],
                                            "sommets": ["libre" if pz.libre[x] else ("ilot_dqs" if pz.ilot[x] else
                                                        "rigide") for x in pz.T[t]],
                                            "distance_bord_ouvert_cm": round(float(db[0]), 3),
                                            "distance_ligne_de_coupe_cm": round(float(dc[0]), 3),
                                            "distance_limite_rigide_cm": round(float(dl[0]), 3),
                                            "position": pos[0],
                                            "etat_du_solveur_a_cet_angle": etat.get(ang)}
    par_secteur = {}
    for k in range(cd.N_SECTEURS):
        if k == SECTEUR:
            continue
        cle = str(k)
        par_secteur[cle] = {
            sens: (premier[(cle, sens)] if (cle, sens) in premier else
                   {"tient": True, "det_min": round(min_sect[cle][sens][0], 5),
                    "angle_du_min_deg": min_sect[cle][sens][1]}) for sens in ("flexion", "extension")}
    casse = {s: sorted(((k, v[s]["angle_deg"]) for k, v in par_secteur.items() if "angle_deg" in v[s]),
                       key=lambda x: abs(x[1] - 17)) for s in ("flexion", "extension")}
    porte2_sans13 = {
        "regle": "det J de chaque triangle > 0 à chaque angle de −1° à 145°, secteur 13 exclu de la LECTURE (la "
                 "résolution est celle d'A1, secteur 13 compris : aucune nouvelle résolution)",
        "passe": not casse["flexion"] and not casse["extension"],
        "premier_secteur_qui_casse": {s: ({"secteur": int(casse[s][0][0]), "angle_deg": casse[s][0][1]}
                                          if casse[s] else None) for s in casse},
        "par_secteur": par_secteur}
    out = {"ticket": "FR3DV2-39", "objet": "A1 : diagnostic du secteur 13 et porte 2 sans le secteur 13 — MESURE seule "
                                           "(relecture des positions de la résolution A1, aucune nouvelle résolution, "
                                           "aucune condition aux limites appliquée)",
           "note": "docs/FR3DV2-39-chair-deformable-a1.md, partie 5", "source": "fr3d/articulations/chair_deformable_coude_a1.json "
           "(positions : <sortie>/a1_final)", "script": "fr3d/blender/chair_deformable_coude_a1_diag13.py",
           "seuil_bord_cm": BORD_CM, "sommets_exclus_de_l_arap": pz.exclus, "secteur_13": geo,
           "triangles_inverses_premier_angle": inv, "porte_2_sans_secteur_13": porte2_sans13}
    cible = ARTEFACT if a.ecrire else sortie / ARTEFACT.name
    if a.ecrire and cible.exists():
        raise SystemExit(f"{cible} existe : rien n'est écrasé")
    cible.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    print(f"écrit : {cible}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
