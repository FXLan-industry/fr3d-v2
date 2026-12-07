"""La tête des métatarsiens sur la silhouette de 1,60 m (FR3DV2-4, étape 6) — protocole docs/FR3DV2-4-etape6-c4.md §1.

Le protocole (méthode, incertitude maximale tolérée, règle de décision) a été commité AVANT ce fichier ; les
constantes ci-dessous en sont la recopie exécutable, un test vérifie que la doc et le code disent la même chose.

Entrée : les profils de coupe du pied, une coupe exacte du maillage par plan `y = constante` tous les `B_CM`
(fr3d/blender/mesure_pied.py les calcule dans Blender et les écrit dans l'artefact `ARTEFACT`). Tout le reste —
renflements, plateaux, incertitudes, décision — est du Python pur, rejoué par le build sans Blender.
"""
from __future__ import annotations

import math

ARTEFACT = "fr3d/exploration/mesures_pied.json"

# --- protocole (§1.2 à §1.4), commité avant la mesure
DEMI_X_CM = 6.0          # | |x| − x_cheville | < 6 cm
Z_MAX_CM = 6.0           # z < 6 cm
Z_LONGUEUR_CM = 4.0      # talon / bout des orteils relevés sous 4 cm (comme scene_jambes.pied_silhouette)
F_MIN, F_MAX = 0.45, 0.95
B_CM = 0.2               # pas des coupes
RAYON_TRANCHES = 5       # extremum local strict sur ± 1 cm
RELIEF_FENETRE_CM = 3.0  # relief cherché dans les 3 cm voisins
DELTA_CM = 0.1           # relief minimal et largeur du plateau
U_MAX_CM = 0.5           # incertitude maximale tolérée
RHO0 = 0.63 / 0.73       # rapport 5e / 1re de l'hypothèse
TOLERANCE_RHO = 0.05
# --- hypothèse source (C3, étape 5) : 73 % de 22,94 cm depuis le talon, côté gauche
F_HYPOTHESE_1 = 0.73
F_HYPOTHESE_5 = 0.63
Y_HYPOTHESE_CM = -16.71
Z_HYPOTHESE_CM = 1.8

SENS = {"medial": ("m", "min"), "lateral": ("l", "max"), "pli": ("s", "max")}


def fenetre(talon_y: float, longueur: float) -> list[float]:
    """Les y des coupes, du talon vers les orteils, entre F_MIN et F_MAX de la longueur."""
    y0, y1 = talon_y - F_MIN * longueur, talon_y - F_MAX * longueur
    n = int(math.floor((y0 - y1) / B_CM + 1e-9))
    return [round(y0 - i * B_CM, 6) for i in range(n + 1)]


def profil_de_coupe(points_xz: list[tuple[float, float]], x0: float) -> dict | None:
    """Une coupe (points (|x|, z) de l'intersection du maillage avec le plan) -> m, l, s, d du pied du côté x0."""
    sel = [(u, z) for u, z in points_xz if abs(u - x0) < DEMI_X_CM and z < Z_MAX_CM]
    if not sel:
        return None
    us, zs = [p[0] for p in sel], [p[1] for p in sel]
    return {"m": min(us), "l": max(us), "s": min(zs), "d": max(zs), "n": len(sel)}


def _valeurs(tranches: list[dict], cle: str):
    return [(t["y"], t[cle]) for t in tranches if t.get(cle) is not None]


def renflement(tranches: list[dict], quoi: str) -> dict:
    """Extremum local le plus marqué de la fenêtre, son relief, son plateau, sa position (milieu du plateau) et son
    incertitude (demi-plateau + b/2). `quoi` : medial | lateral | pli."""
    cle, sens = SENS[quoi]
    v = _valeurs(tranches, cle)
    sg = 1.0 if sens == "max" else -1.0          # on cherche un maximum de sg·valeur
    w = [sg * x for _, x in v]
    ys = [y for y, _ in v]
    r = RAYON_TRANCHES
    k_relief = int(round(RELIEF_FENETRE_CM / B_CM))
    candidats = []
    for i in range(r, len(w) - r):
        if all(w[i] > w[j] for j in range(i - r, i + r + 1) if j != i):
            gauche = w[max(0, i - k_relief):i]
            droite = w[i + 1:i + 1 + k_relief]
            relief = min(w[i] - min(gauche), w[i] - min(droite))
            candidats.append((relief, i))
    if not candidats:
        return {"trouve": False, "raison": "aucun extremum local strict dans la fenêtre (courbe monotone)"}
    relief, i = max(candidats)
    a = b = i
    while a - 1 >= 0 and w[i] - w[a - 1] <= DELTA_CM:
        a -= 1
    while b + 1 < len(w) and w[i] - w[b + 1] <= DELTA_CM:
        b += 1
    out = {"trouve": True, "y_extremum": ys[i], "valeur_cm": v[i][1], "relief_cm": round(relief, 4),
           "plateau_y": [ys[a], ys[b]], "plateau_cm": round(abs(ys[a] - ys[b]), 4),
           "y": round((ys[a] + ys[b]) / 2, 4), "u_cm": round(abs(ys[a] - ys[b]) / 2 + B_CM / 2, 4),
           "bord_de_fenetre": a == 0 or b == len(w) - 1}
    if relief < DELTA_CM:
        out.update({"trouve": False, "raison": f"relief {relief:.3f} cm < δ = {DELTA_CM} cm"})
    return out


def mesurable(r: dict) -> bool:
    return (bool(r.get("trouve")) and not r.get("bord_de_fenetre") and not r.get("tronque")
            and r["u_cm"] <= U_MAX_CM)


def tronque(r: dict, x0: float, quoi: str) -> bool:
    """Le renflement est-il la borne de la sélection en x (| |x| − x0 | < DEMI_X_CM) plutôt que le bord du pied ?
    Constaté à la première mesure : le pied de la silhouette est tourné en dehors, son bord latéral dépasse
    x0 + 6 cm ; un « renflement » à la borne n'est pas une lecture (défaut du protocole, écrit au § 2)."""
    if quoi == "lateral":
        return abs(r["valeur_cm"] - (x0 + DEMI_X_CM)) < 0.05
    if quoi == "medial":
        return abs(r["valeur_cm"] - (x0 - DEMI_X_CM)) < 0.05
    return False


def analyser_cote(p: dict, x0: float) -> dict:
    """p : {talon_y, orteils_y, longueur, tranches} d'un pied -> les trois renflements, en y et en fraction de L."""
    out = {"talon_y": p["talon_y"], "orteils_y": p["orteils_y"], "longueur": p["longueur"]}
    for quoi in SENS:
        r = renflement(p["tranches"], quoi)
        if "y" in r:
            r["f"] = round((p["talon_y"] - r["y"]) / p["longueur"], 4)
            r["tronque"] = tronque(r, x0, quoi)
            if r["tronque"]:
                r["raison"] = f"la valeur {r['valeur_cm']} cm est la borne de la sélection en x : le bord est coupé"
        r["mesurable"] = mesurable(r)
        out[quoi] = r
    return out


def epaisseur(p: dict, y: float) -> dict:
    """Dessous et dessus de l'avant-pied dans la coupe la plus proche de y."""
    t = min(p["tranches"], key=lambda t: abs(t["y"] - y))
    return {"y": t["y"], "dessous_z": t.get("s"), "dessus_z": t.get("d")}


def decider(cotes: dict) -> dict:
    """La règle du §1.4, dans l'ordre. cotes : {"L": analyser_cote, "R": ...}."""
    etapes, par_cote = [], {}
    for c, a in sorted(cotes.items()):
        m, l5 = a["medial"], a["lateral"]
        e = {"tete_1": m.get("y"), "u1": m.get("u_cm"), "tete_5": l5.get("y"), "u5": l5.get("u_cm")}
        if not m["mesurable"]:
            e["etat"] = "non mesurable"
            e["raison"] = m.get("raison") or (f"incertitude {m.get('u_cm')} cm > {U_MAX_CM} cm" if m.get("trouve")
                                                else "pas de renflement médial")
            if m.get("bord_de_fenetre"):
                e["raison"] = "le plateau touche le bord de la fenêtre"
        elif not l5["mesurable"]:
            e["etat"] = "non mesurable"
            e["raison"] = "tête du 5e non mesurable : le rapport 5e / 1re ne peut pas être contrôlé"
        else:
            rho = (a["talon_y"] - l5["y"]) / (a["talon_y"] - m["y"])
            u_rho = rho * (l5["u_cm"] / (a["talon_y"] - l5["y"]) + m["u_cm"] / (a["talon_y"] - m["y"]))
            e.update({"rho": round(rho, 4), "u_rho": round(u_rho, 4), "rho0": round(RHO0, 4)})
            if abs(rho - RHO0) > TOLERANCE_RHO + u_rho:
                e["etat"] = "non mesurable"
                e["raison"] = (f"rapport 5e / 1re {rho:.3f} loin de {RHO0:.3f} (> {TOLERANCE_RHO} + {u_rho:.3f}) : "
                               "le maillage ne sait pas")
            else:
                e["etat"] = "mesurable"
        par_cote[c] = e
    ok = [c for c, e in par_cote.items() if e["etat"] == "mesurable"]
    out = {"par_cote": par_cote, "y_hypothese": Y_HYPOTHESE_CM}
    if len(ok) < len(par_cote):
        out.update({"verdict": "non mesurable", "y_retenu": Y_HYPOTHESE_CM,
                    "texte": "non mesurable : on garde 73 % comme hypothèse source"})
        return out
    ys = [par_cote[c]["tete_1"] for c in ok]
    us = [par_cote[c]["u1"] for c in ok]
    y1 = sum(ys) / len(ys)
    u1 = max(us)
    asym = abs(max(ys) - min(ys))
    out.update({"y_mesure": round(y1, 4), "u1": u1, "asymetrie_cm": round(asym, 4),
                "asymetrie_dans_le_plateau": asym <= u1, "ecart_a_l_hypothese": round(y1 - Y_HYPOTHESE_CM, 4)})
    if abs(y1 - Y_HYPOTHESE_CM) > u1:
        out.update({"verdict": "corriger", "y_retenu": round(y1, 2),
                    "texte": f"mesuré {y1:.2f} ± {u1:.2f} cm, écart {y1 - Y_HYPOTHESE_CM:+.2f} cm > incertitude : "
                             "on corrige le paramètre de C3"})
    else:
        out.update({"verdict": "garder", "y_retenu": Y_HYPOTHESE_CM,
                    "texte": f"mesuré {y1:.2f} ± {u1:.2f} cm, écart {y1 - Y_HYPOTHESE_CM:+.2f} cm dans l'incertitude"})
    return out


def analyser(profils: dict, x0: float) -> dict:
    """profils : {"L": {...}, "R": {...}} -> {"cotes", "decision", "hauteur_tete", "pli"}.

    Après la décision : (§1.5) l'épaisseur de l'avant-pied au droit de la tête retenue, et z = 1,8 cm dedans ;
    (§1.4.5) le pli à la racine des orteils, distal à la tête retenue."""
    cotes = {c: analyser_cote(p, x0) for c, p in sorted(profils.items())}
    d = decider(cotes)
    y = d["y_retenu"]
    haut, pli = {}, {}
    for c, p in sorted(profils.items()):
        e = epaisseur(p, y)
        e["z_hypothese"] = Z_HYPOTHESE_CM
        e["z_dans_l_epaisseur"] = e["dessous_z"] is not None and e["dessous_z"] < Z_HYPOTHESE_CM < e["dessus_z"]
        haut[c] = e
        r = cotes[c]["pli"]
        pli[c] = {"mesurable": r["mesurable"], "y": r.get("y"), "u_cm": r.get("u_cm"), "f": r.get("f"),
                  "distal_a_la_tete": None if not r["mesurable"] else r["y"] < y,
                  "distance_a_la_tete_cm": None if not r["mesurable"] else round(y - r["y"], 4)}
    return {"cotes": cotes, "decision": d,
            "hauteur_tete": {"statut": "hypothèse (une peau ne dit pas où est le centre d'un os)", "par_cote": haut},
            "pli": pli}
