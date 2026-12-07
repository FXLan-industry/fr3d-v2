"""Profondeur (y) du centre de hanche — FR3DV2-4 étape 5, PR A. Un contrôle par exigence, tout mesuré.

1. recoupement : la règle de décision de Tony (fr3d.exploration.pivot_photos.decider) appliquée aux trois
   constructions de l'étape 4 et à la méthode indépendante (planches de marche) ; l'artefact des planches est à
   jour (empreintes = references/SHA256SUMS) ; la valeur retenue est une MEILLEURE ESTIMATION, son incertitude est
   écrite ; l'avancée de l'ossature est celle que la règle décide (et zéro si la correction est sous l'incertitude) ;
2. la chaîne sur la silhouette, en profondeur : centre de hanche de l'ossature au y retenu (2 mm) ; genou et
   cheville : y de l'ossature contre y mesurés sur la silhouette — écarts ÉCRITS, non corrigés ici (PR B) ;
3. segment hanche -> base du thorax : 22,91 cm (2 mm), mesuré en 3D (il valait 23,12 cm avec la hanche en
   arrière) ; hauteur totale 160,00 cm ; ce qui absorbe : aucune hauteur ne change, la cuisse et la lombaire de
   Dummy 13 s'inclinent et s'allongent le long de leur axe (valeurs écrites).
"""
from __future__ import annotations

import math

from fr3d.exploration import dummy13 as d13
from fr3d.exploration import pivot_photos as pp

TOLERANCE = d13.TOLERANCE_REPERE_CM        # 0,2 cm
TOLERANCE_HAUTEUR = 1e-3
SEGMENT_SILHOUETTE_CM = 22.91              # hanche -> base du thorax, étape 4 (mesures_a1_a4.json, `retenu`)


def sha256sums(texte: str) -> dict[str, str]:
    out = {}
    for ligne in texte.splitlines():
        if ligne.strip():
            h, nom = ligne.split(None, 1)
            out[nom.strip().lstrip("*")] = h
    return out


def chaine(reglages: d13.Reglages = d13.REGLAGES) -> dict:
    """Centres (x, y, z) de l'ossature en cm à 1,60 m, côté gauche."""
    f = d13.figurine(reglages=reglages)
    s = d13.TAILLE_REFERENCE_CM / f.hauteur
    return {k: tuple(c * s for c in v) for k, v in f.reperes.items()} | {"hauteur": f.hauteur * s}


def segment_hanche_thorax(base_thorax: tuple, reglages: d13.Reglages = d13.REGLAGES) -> float:
    """Distance 3D du milieu des centres de hanche (bassin) à la base du thorax (dernière rotule de A1)."""
    return math.dist(chaine(reglages)["bassin"], base_thorax)


def controler(art_a1_a4: dict, art_photos: dict, art_silhouette: dict, sums: dict, base_thorax: tuple,
              reglages: d13.Reglages = d13.REGLAGES, avant: d13.Reglages = d13.ETAPE_4):
    out = []
    # --- 1. recoupement et décision
    trois = pp.trois_constructions(art_a1_a4)
    y_oss = d13.y_ossature_cm_160()
    dec = pp.decider(trois, art_photos.get("y_independant_cm"), y_oss)
    lignes = [f"trois constructions : " + ", ".join(f"{k} {v:.2f} cm" for k, v in trois.items())]
    for p in art_photos["planches"]:
        lignes.append(f"{p['planche']} : anneau ({p['anneau_px']['cx']}, {p['anneau_px']['cy']}) r {p['anneau_px']['r']} px ; "
                      f"t = {p['t']} -> y {p['y_cm']} cm ; contour libre {p['contour_libre']} (saut max "
                      f"{p['saut_max_px']} px) ; sensibilité {p['sensibilite_y_cm']} cm ; retenue {p['retenue']}")
    lignes.append(f"méthode indépendante : {dec['y_independant_cm']} ; règle : {dec['regle']}")
    lignes.append(f"retenu : MEILLEURE ESTIMATION y = {dec['y_retenu_cm']:.2f} cm, incertitude ± {dec['incertitude_cm']:.2f} cm ; "
                  f"ossature {y_oss:.2f} cm ; correction {dec['correction_cm']:+.2f} cm ; "
                  f"{'déplacer la jambe' if dec['deplacer_la_jambe'] else 'NE PAS déplacer la jambe (correction < incertitude)'}")
    err = []
    for p in art_photos["planches"]:
        if sums.get(p["planche"]) != p["sha256"]:
            err.append(f"artefact {pp.ARTEFACT} périmé : {p['planche']} a changé, relancer pivot_photos")
    attendu = -dec["correction_cm"] if dec["deplacer_la_jambe"] else 0.0
    if abs(reglages.avancee_hanche_cm_160 - attendu) > 0.01:
        err.append(f"avancée de la hanche {reglages.avancee_hanche_cm_160} cm != décision {attendu:.4f} cm")
    if abs(d13.PROFONDEUR_HANCHE_Y_CM_160 - dec["y_retenu_cm"]) > 0.01:
        err.append(f"PROFONDEUR_HANCHE_Y_CM_160 {d13.PROFONDEUR_HANCHE_Y_CM_160} != retenu {dec['y_retenu_cm']:.4f}")
    if abs(y_oss - d13.PROFONDEUR_HANCHE_Y_CM_160 - d13.AVANCEE_HANCHE_CM_160) > 1e-4:
        err.append("AVANCEE_HANCHE_CM_160 != y de l'ossature − PROFONDEUR_HANCHE_Y_CM_160")
    out.append(("1. profondeur de hanche : recoupement indépendant, règle de décision, meilleure estimation", lignes, err))

    # --- 2. la chaîne en profondeur
    o0, o1 = chaine(avant), chaine(reglages)
    lignes, err = [], []
    for cote, cle in (("L", "details_silhouette"), ("R", "details_silhouette_cote_droit")):
        dd = art_silhouette[cle]
        lignes.append(f"silhouette {cote} : genou y {dd['genou_xyz'][1]:.2f} cm (z {dd['genou_xyz'][2]:.2f}), cheville y "
                      f"{dd['cheville_xyz'][1]:.2f} cm (z {dd['cheville_xyz'][2]:.2f})")
    dl = art_silhouette["details_silhouette"]
    for k, sil_y in (("hanche", dec["y_retenu_cm"]), ("genou", dl["genou_xyz"][1]), ("cheville", dl["cheville_xyz"][1])):
        e = o1[k][1] - sil_y
        lignes.append(f"{k} : ossature y {o0[k][1]:.2f} -> {o1[k][1]:.2f} cm ; silhouette {sil_y:.2f} cm ; écart {e:+.2f} cm"
                      + ("" if k == "hanche" else " — À CORRIGER EN PR B (genou, cheville), non bloquant ici"))
        if k == "hanche" and abs(e) > TOLERANCE:
            err.append(f"centre de hanche : ossature y {o1[k][1]:.4f} cm, retenu {sil_y:.4f} cm, écart {e:+.4f} > {TOLERANCE}")
    for k in ("genou", "cheville", "torse", "sommet", "epaule", "cou", "tete"):
        if math.dist(o0[k], o1[k]) > 1e-6:
            err.append(f"{k} a bougé ({o0[k]} -> {o1[k]}) : seuls le bassin et les centres de hanche avancent")
    out.append(("2. chaîne en profondeur : hanche au y retenu ; genou et cheville mesurés (écarts écrits, PR B)", lignes, err))

    # --- 3. segment, hauteur, ce qui absorbe
    seg0, seg1 = segment_hanche_thorax(base_thorax, avant), segment_hanche_thorax(base_thorax, reglages)
    ic, il = d13.inclinaison_cuisse(reglages=reglages), d13.inclinaison_lombaire(reglages=reglages)
    s = d13.TAILLE_REFERENCE_CM / d13.hauteur_figurine()
    lignes = [f"segment hanche -> base du thorax (3D) : avant {seg0:.2f} cm, après {seg1:.2f} cm ; silhouette "
              f"{SEGMENT_SILHOUETTE_CM:.2f} cm",
              f"hauteur avant {o0['hauteur']:.4f} cm, après {o1['hauteur']:.4f} cm ; aucune hauteur de centre ne change",
              f"ce qui absorbe l'avancée : la cuisse s'incline de {ic['angle_deg']:.2f}° autour de la hanche et s'allonge de "
              f"{ic['allongement'] * s:.4f} cm le long de son axe (le genou ne bouge pas) ; la taille + l'abdomen de Dummy 13 "
              f"(scènes des étapes 2 et 3) s'inclinent de {il['angle_deg']:.2f}° et s'allongent de {il['allongement'] * s:.4f} cm "
              f"(la poitrine ne bouge pas) ; la colonne A1 (étape 4) ne change pas : son équerre de bassin devient verticale"]
    err = []
    if abs(seg1 - SEGMENT_SILHOUETTE_CM) > TOLERANCE:
        err.append(f"segment hanche -> base du thorax {seg1:.4f} cm, silhouette {SEGMENT_SILHOUETTE_CM} cm, "
                   f"écart {seg1 - SEGMENT_SILHOUETTE_CM:+.4f} > {TOLERANCE}")
    for nom, o in (("avant", o0), ("après", o1)):
        if abs(o["hauteur"] - d13.TAILLE_REFERENCE_CM) > TOLERANCE_HAUTEUR:
            err.append(f"hauteur {nom} {o['hauteur']:.4f} cm != 160")
    for k in o0:
        if k != "hauteur" and abs(o0[k][2] - o1[k][2]) > TOLERANCE_HAUTEUR and k != "taille":
            err.append(f"hauteur de {k} changée : {o0[k][2]:.4f} -> {o1[k][2]:.4f} cm")
    out.append(("3. segment hanche -> base du thorax 22,91 cm (3D), hauteur 160,00 cm, ce qui absorbe", lignes, err))
    return out
