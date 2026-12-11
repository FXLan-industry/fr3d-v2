"""FR3DV2-27 § 14.4 : les deux oppositions (annulaire, auriculaire) aux trois longueurs, dans trois cas, et la pince
(index) dans le cas 1 pour la règle de décision du § 14.5. LECTURE SEULE : B5 n'est pas modifié ; les axes et l'arche
sont posés dans CE processus seulement (comme `mesure_arche.installer_arche`).

    python -m fr3d.checks.mesure_axes_publies [--processus N] [--axes-du-code]

FR3DV2-27 § 15 : `AXES_PUBLIES` = « crisco » — les axes de Crisco et al. 2015 (JHSA), convertis dans la main par le
repère du trapèze de Halilaj 2013 sous les hypothèses H1-H4 (`fr3d.checks.axes_crisco`). Avec les axes publiés, la loi
est COUPÉE : le couplage publié est porté par l'élévation des axes eux-mêmes (Envelope 2015 : θ sin(ele)) ; l'ajouter
le compterait deux fois. Le cas 2 (« arche seule ») est B5 tel quel : axes du code, couplage publié en loi (§ 15.3). `--axes-du-code` : LECTURE DE CONTRÔLE, les cas 1 et 3 avec les axes DU CODE (loi
coupée) à la place des axes publiés -> `mesures_axes_du_code_loi_coupee.json` ; ce ne sont pas les axes publiés.

Cas :
1. `axes_publies_seuls` : les axes de la CMC remplacés par les axes publiés (`AXES_PUBLIES`, voir le doc § 14.2), loi
   de couplage COUPÉE (k_f = k_a = 0), sans arche ;
2. `arche_seule` : B5 tel quel (axes actuels, loi actuelle), arche β = 90° posée à la borne haute de son domaine de
   recherche (Buffi 2013, marge comprise : CMC 4 3,44°, CMC 5 22,30° — `mesure_arche`) ;
3. `les_deux` : 1 et 2 ensemble.
Pour chaque pose : résidu (cm), vecteur, face à face, lecture des bornes (`mesure_arche.lecture_kkt` : le degré de
liberté qui bloque), rotation conjointe produite par les axes (`axes_cmc_pouce.rotation_conjointe`) et sa marge à ±8,5°.
Écrit `fr3d/articulations/mesures_axes_publies.json`.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from dataclasses import replace
from multiprocessing import Pool
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import axes_cmc_pouce as AX
from fr3d.checks import axes_crisco as CR
from fr3d.checks import main as cm
from fr3d.checks import mesure_arche as ma

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "fr3d/articulations/mesures_axes_publies.json"
LONGUEURS = (0.9, 1.0, 1.1)
CAS = ("axes_publies_seuls", "arche_seule", "les_deux")

# Axes publiés, dans le repère de la main (u, v, w), main gauche : remplis au § 14.2 depuis la source ; None = pas de
# source, le cas 1 n'est pas calculable et n'est pas inventé.
AXES_PUBLIES: str | dict | None = "crisco"

_AXES_ORIGINAL = B5.axes_cmc


def _axes_publies(p: B5.Parametres = B5.PARAMS) -> dict:
    if AXES_PUBLIES == "crisco":
        return CR.axes_b5(p)
    a = dict(_AXES_ORIGINAL(p))
    fe = B5.direction(AXES_PUBLIES["fe"])
    aa = B5.direction(AXES_PUBLIES["aa"])
    a["fe"], a["aa"] = fe, aa
    return a


def installer_axes(publies: bool):
    B5.axes_cmc = _axes_publies if publies and (isinstance(AXES_PUBLIES, dict) or AXES_PUBLIES == "crisco")         else _AXES_ORIGINAL


def parametres(cas: str, k: float) -> B5.Parametres:
    p = B5.avec_longueur(B5.PARAMS.longueur_main * k)
    if cas in ("axes_publies_seuls", "les_deux"):
        p = replace(p, pronation_par_flexion=0.0, pronation_par_abduction=0.0)
    return p


def tache(arg):
    global AXES_PUBLIES
    cas, doigt, k, AXES_PUBLIES = arg     # les processus du Pool réimportent le module : la variante passe par l'argument
    t0 = time.time()
    p = parametres(cas, k)
    installer_axes(cas in ("axes_publies_seuls", "les_deux"))
    if cas in ("arche_seule", "les_deux") and doigt != "index":
        a = cm.bornes_arche({doigt: ma.BUTEES_ARCHE_BUFFI_DEG[doigt]})[doigt][1]
        ma.installer_arche(doigt, ma.BETA_COMBINEE_DEG, a, "buchholz")
    else:
        a = 0.0
        ma.installer_arche(None)
    s = cm.resoudre_pince("L", p) if doigt == "index" else cm.resoudre_opposition(doigt, "L", p)
    s.update(ma.diagnostic(s, p))
    s["bornes_pouce"] = ma.lecture_kkt(s, p)
    s["arche_posee_deg"] = round(a, 4)
    R = B5.rigide_cmc(s["cmc_flexion_deg"], s["cmc_abduction_deg"], p, pronation=False)   # axes du cas
    Rt = B5.rigide_cmc(s["cmc_flexion_deg"], s["cmc_abduction_deg"], p, pronation=True)   # axes du cas + loi du cas
    installer_axes(False)
    conj = AX.rotation_conjointe(s["cmc_flexion_deg"], s["cmc_abduction_deg"], p, R=R)
    installer_axes(cas in ("axes_publies_seuls", "les_deux"))
    psi = B5.pronation_cmc(s["cmc_flexion_deg"], s["cmc_abduction_deg"], p)
    # rotation axiale totale lue sur la pose (axes + loi) : la conjointe des axes plus ψ (même axe, même signe)
    s["rotation_axiale"] = {"conjointe_des_axes_deg": conj["cardan_deg"], "swing_twist_deg": conj["swing_twist_deg"],
                            "loi_psi_deg": round(psi, 4), "totale_deg": round(conj["cardan_deg"] + psi, 4),
                            "borne_deg": p.butee_pronation_deg,
                            "marge_deg": round(p.butee_pronation_deg - abs(conj["cardan_deg"] + psi), 4),
                            # § 15 : la même pose lue dans le repère articulaire de Halilaj 2013 (H1-H2), axes + loi
                            "repere_halilaj": CR.rotation_interne_jcs(Rt, p)}
    s["controle_dans_butees"] = [e for e in cm.controle_pince_dans_butees(s, p) if not e.startswith("pince non")]
    installer_axes(False)
    ma.installer_arche(None)
    s["duree_s"] = round(time.time() - t0, 1)
    return (cas, doigt, f"x{k}"), s


def taches(axes) -> list:
    """`axes` : AXES_PUBLIES (dict), « code » (les axes de B5, loi coupée : lecture de contrôle) ou None (pas de
    source : seul le cas 2 est calculable)."""
    T = [(c, d, k, axes) for c in CAS for d in cm.DOIGTS_OPPOSITION for k in LONGUEURS]
    T += [(c, "index", k, axes) for c in ("axes_publies_seuls", "arche_seule") for k in LONGUEURS]
    if axes is None:
        T = [t for t in T if t[0] == "arche_seule"]
    return T


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    n = int(sys.argv[sys.argv.index("--processus") + 1]) if "--processus" in sys.argv else 8
    t0 = time.time()
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RACINE, capture_output=True, text=True).stdout.strip()
    out = {"ticket": "FR3DV2-27", "section": "docs/FR3DV2-27-arche-palmaire-methode.md § 14.4",
           "commande": "python -m fr3d.checks.mesure_axes_publies --processus N", "b5_au_commit": sha,
           "axes_publies_uvw": AXES_PUBLIES, "axes_code": AX.axes(B5.PARAMS), "resultats": {},
           "axes_crisco": CR.tableau(B5.PARAMS), "loi_b5": {"kf": B5.PARAMS.pronation_par_flexion,
                                                             "ka": B5.PARAMS.pronation_par_abduction}}
    axes = "code" if "--axes-du-code" in sys.argv else AXES_PUBLIES
    sortie = SORTIE.with_name("mesures_axes_du_code_loi_coupee.json") if axes == "code" else SORTIE
    out["variante_axes"] = axes
    with Pool(n) as pool:
        for (c, d, k), s in pool.imap_unordered(tache, taches(axes)):
            out["resultats"].setdefault(c, {}).setdefault(d, {})[k] = s
            bl = [f"{nm} {e['sur_borne']} {e['valeur_deg']}" for nm, e in s["bornes_pouce"].items() if e.get("bloque")]
            print(c, d, k, s["residu_cm"], s["face_a_face_deg"], s["cmc_flexion_deg"], s["cmc_abduction_deg"], bl,
                  s["rotation_axiale"], flush=True)
    out["duree_s"] = round(time.time() - t0, 1)
    sortie.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"écrit {sortie} ({out['duree_s']} s)")


if __name__ == "__main__":
    main()
