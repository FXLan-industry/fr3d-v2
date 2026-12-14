"""Contrôles des longueurs (FR3DV2-4, étape 2 de la feuille de route) — tous mesurés.

Le centre de hanche est mesuré sur la silhouette (fr3d.exploration.silhouette.centre_hanche) ; le fémur
est corrigé (fr3d.exploration.dummy13.CORRECTION_FEMUR_CM_160) pour que hanche ET genou tombent sur
les repères de la même source. Les contrôles :

1. hanche : centre de hanche de l'ossature contre celui de la silhouette, ≤ TOLERANCE (2 mm) ;
2. fémur  : longueur hanche -> genou de l'ossature contre celle de la silhouette, ≤ 2 mm ;
3. genou  : ne re-dérive pas, ≤ 2 mm (il était calé à 0,04 mm, FR3DV2-15 passe 2) ;
4. cheville : ≤ 2 mm ;
5. hauteur totale 160,00 cm avant et après, et le segment qui absorbe : la colonne lombaire, seule ;
6. largeur frontale du coude : silhouette au niveau du coude de l'ossature contre la chape B3 ;
   mesure puis décision (reprise si l'écart atteint SEUIL_REPRISE_COUDE_CM) — ce contrôle n'échoue
   que si la mesure manque.

Les repères de la silhouette viennent de l'artefact versionné fr3d/exploration/mesures_silhouette.json
(produit par fr3d/blender/exploration_dummy13.py) ; les mesures faites sur les maillages posés, de
l'artefact fr3d/exploration/mesures_longueurs.json (fr3d/blender/scene_longueurs.py). Les repères de
la silhouette sont ceux du côté gauche (+X), appliqués aux deux côtés de l'ossature, comme pour le
genou depuis la passe 2.

Chaque `controle_*` renvoie une liste d'erreurs (vide = conforme).
"""
from __future__ import annotations

from fr3d.exploration import dummy13 as d13

TOLERANCE = d13.TOLERANCE_REPERE_CM            # 0,2 cm = 2 mm
TOLERANCE_HAUTEUR = 1e-3                        # cm : 160,00 au centième près, et bien mieux
SEUIL_REPRISE_COUDE_CM = 0.5                    # décision de Tony : en dessous, on ne reprend pas la pièce
ARTEFACT = "fr3d/exploration/mesures_longueurs.json"
SILHOUETTE = "fr3d/exploration/mesures_silhouette.json"
REPERES = ("hanche", "genou", "cheville")
SEGMENTS = (("femur", "hanche", "genou"), ("tibia", "genou", "cheville"), ("colonne_lombaire", "torse", "hanche"))


# --------------------------------------------------------------------------------- l'ossature, en cm
def ossature(reglages: d13.Reglages = d13.REGLAGES, torse: str = "torse_feminin") -> dict:
    """Centres (hauteurs) et segments de l'ossature, cm à 1,60 m, côté gauche."""
    f = d13.figurine(torse, reglages)
    s = d13.TAILLE_REFERENCE_CM / f.hauteur
    r = f.reperes
    z = {k: r[k][2] * s for k in ("cheville", "genou", "hanche", "torse", "sommet")}
    out = {k: z[k] for k in z}
    out["hanche_x"] = r["hanche"][0] * s
    out["hauteur"] = f.hauteur * s
    for nom, a, b in SEGMENTS:
        out[nom] = z[a] - z[b]
    return out


def silhouette(mesures_cm: dict) -> dict:
    """Les repères de la silhouette utiles ici (mesures_silhouette_cm de l'artefact)."""
    return {"hanche": mesures_cm["hauteur_hanche"], "genou": mesures_cm["hauteur_genou"],
            "cheville": mesures_cm["hauteur_cheville"], "femur": mesures_cm["longueur_femur"],
            "tibia": mesures_cm["longueur_tibia"], "hanche_x": mesures_cm["ecart_centres_hanches"] / 2}


def ecart(oss: dict, sil: dict, cle: str) -> float:
    """Ossature − silhouette (positif = l'ossature est plus haute / plus longue)."""
    return oss[cle] - sil[cle]


def controle_repere(nom: str, valeur_ossature: float, valeur_silhouette: float, tolerance: float = TOLERANCE) -> list[str]:
    e = valeur_ossature - valeur_silhouette
    if abs(e) > tolerance:
        return [f"{nom} : ossature {valeur_ossature:.4f} cm, silhouette {valeur_silhouette:.4f} cm, écart "
                f"{e:+.4f} cm > {tolerance} cm"]
    return []


def controle_hauteur(avant: dict, apres: dict) -> list[str]:
    """160,00 cm avant et après ; seuls fémur et colonne lombaire changent, de quantités opposées."""
    out = []
    for nom, o in (("avant", avant), ("après", apres)):
        if abs(o["hauteur"] - d13.TAILLE_REFERENCE_CM) > TOLERANCE_HAUTEUR:
            out.append(f"hauteur {nom} : {o['hauteur']:.4f} cm != {d13.TAILLE_REFERENCE_CM}")
    if abs(apres["sommet"] - avant["sommet"]) > TOLERANCE_HAUTEUR:
        out.append(f"le sommet a bougé : {avant['sommet']:.4f} -> {apres['sommet']:.4f} cm")
    df = apres["femur"] - avant["femur"]
    dc = apres["colonne_lombaire"] - avant["colonne_lombaire"]
    if abs(df + dc) > TOLERANCE_HAUTEUR:
        out.append(f"fémur {df:+.4f} cm et colonne lombaire {dc:+.4f} cm ne se compensent pas")
    for k in ("tibia", "cheville", "genou", "torse"):
        if abs(apres[k] - avant[k]) > TOLERANCE_HAUTEUR:
            out.append(f"{k} a changé : {avant[k]:.4f} -> {apres[k]:.4f} cm (seule la colonne lombaire doit absorber)")
    return out


# --------------------------------------------------------------------------------- coude, largeur frontale
def largeur_frontale_b3(module=None, cote: str = "L", sans_amincissement: bool = False) -> dict:
    """Largeur frontale (selon X, bras le long du corps, extension) de la charnière B3, mesurée sur les
    sommets de ses pièces : goupille, joues, tenon, bras de chape, pont (les fûts sont plus minces).
    `sans_amincissement` : la joue latérale pleine (avant l'amincissement local du secteur 10, FR3DV2-39), celle
    que la scène gelée de `mesures_longueurs.json` a enregistrée."""
    if module is None:
        from fr3d.articulations import b3_coude as module
    xs = []
    for p in (module.pieces(cote, amincissement=None) if sans_amincissement else module.pieces(cote)):
        nom = p.nom.split("_coude_")[1].rsplit(".", 1)[0]
        if nom in ("axe", "joue_laterale", "joue_mediale", "tenon", "bras_chape_lateral", "bras_chape_medial", "pont"):
            xs += [v[0] for v in p.maillage.sommets]
    return {"largeur_frontale_cm": max(xs) - min(xs), "x_min": min(xs), "x_max": max(xs)}


def decision_coude(largeur_silhouette: float, largeur_b3: float, seuil: float = SEUIL_REPRISE_COUDE_CM) -> dict:
    e = largeur_b3 - largeur_silhouette
    return {"ecart_cm": e, "seuil_cm": seuil, "au_dela_du_seuil": abs(e) >= seuil,
            "sens": "B3 plus étroite que le coude de la silhouette" if e < 0 else "B3 plus large que le coude de la silhouette",
            "depasse_la_peau": e > 0}


# --------------------------------------------------------------------------------- tout
def controler(reglages: d13.Reglages, mesures_silhouette_cm: dict, artefact: dict | None,
              avant: d13.Reglages = d13.PASSE_3) -> list[tuple[str, list[str], list[str]]]:
    """Les contrôles des longueurs. Renvoie [(titre, lignes de mesure, erreurs)]."""
    sil = silhouette(mesures_silhouette_cm)
    o0, o1 = ossature(avant), ossature(reglages)
    out = []
    for i, (cle, titre) in enumerate((("hanche", "centre de hanche sur la silhouette"),
                                       ("femur", "fémur = hanche -> genou de la silhouette"),
                                       ("genou", "genou : ne re-dérive pas"),
                                       ("cheville", "cheville")), start=1):
        lignes = [f"avant {o0[cle]:.4f} cm (écart {ecart(o0, sil, cle):+.4f}) ; après {o1[cle]:.4f} cm ; "
                  f"silhouette {sil[cle]:.4f} cm ; écart {ecart(o1, sil, cle):+.4f} cm (tolérance {TOLERANCE} cm)"]
        err = controle_repere(cle, o1[cle], sil[cle])
        if artefact is not None and cle in REPERES:
            for c in ("L", "R"):
                m = artefact["apres"]["reperes"][c][cle]
                lignes.append(f"scène, {c} : ossature {m:.4f} cm, écart {m - sil[cle]:+.4f} cm")
                err += controle_repere(f"{cle} {c} (scène)", m, sil[cle])
        out.append((f"{i}. {titre}", lignes, err))

    lignes = [f"hauteur avant {o0['hauteur']:.4f} cm, après {o1['hauteur']:.4f} cm",
              f"fémur {o0['femur']:.4f} -> {o1['femur']:.4f} cm ({o1['femur'] - o0['femur']:+.4f}) ; tibia "
              f"{o0['tibia']:.4f} -> {o1['tibia']:.4f} cm ; colonne lombaire (hanche -> torse) "
              f"{o0['colonne_lombaire']:.4f} -> {o1['colonne_lombaire']:.4f} cm "
              f"({o1['colonne_lombaire'] - o0['colonne_lombaire']:+.4f}) : elle absorbe"]
    err = controle_hauteur(o0, o1)
    if artefact is not None:
        sa, sp = artefact["avant"], artefact["apres"]
        lignes.append(f"scène : ossature de {sp['etendue_z_cm'][0]:.4f} à {sp['etendue_z_cm'][1]:.4f} cm après, "
                      f"{sa['etendue_z_cm'][0]:.4f} à {sa['etendue_z_cm'][1]:.4f} cm avant ; sommet (chaîne) "
                      f"{sa['sommet_cm']:.4f} -> {sp['sommet_cm']:.4f} cm")
        # le haut ne bouge pas ; le bas change depuis l'étape 5 (PR B) : le pied de C3 remplace la pièce de cheville
        # de Dummy 13 (consigné) — il reste au-dessus du sol
        if abs(sa["etendue_z_cm"][1] - sp["etendue_z_cm"][1]) > TOLERANCE_HAUTEUR:
            err.append(f"scène : haut de l'ossature changé {sa['etendue_z_cm']} -> {sp['etendue_z_cm']}")
        if sp["etendue_z_cm"][0] <= 0.0:
            err.append(f"scène : l'ossature passe sous le sol ({sp['etendue_z_cm'][0]} cm)")
        for nom, sc in (("avant", sa), ("après", sp)):
            if abs(sc["sommet_cm"] - d13.TAILLE_REFERENCE_CM) > TOLERANCE_HAUTEUR:
                err.append(f"scène {nom} : sommet {sc['sommet_cm']} cm")
    out.append(("5. hauteur totale 160,00 cm, la colonne lombaire absorbe", lignes, err))

    lignes, err = [], []
    if artefact is None:
        err.append(f"artefact absent ({ARTEFACT}) : lancer fr3d/blender/scene_longueurs.py")
    else:
        b3 = largeur_frontale_b3()["largeur_frontale_cm"]
        # la scène est gelée (sha256 fixé) : elle a enregistré la chape à joue pleine. L'amincissement local de la
        # joue latérale (FR3DV2-39, secteur 10) est un écart DÉCLARÉ, qui ne fait que retirer de la matière : la
        # largeur enregistrée se compare à la chape sans amincissement, la décision se rejoue sur la chape actuelle.
        b3_pleine = largeur_frontale_b3(sans_amincissement=True)["largeur_frontale_cm"]
        lignes.append(f"B3 : {b3:.4f} cm avec la joue amincie du secteur 10 (FR3DV2-39), {b3_pleine:.4f} cm à joue "
                      f"pleine (enregistrée par la scène gelée : {artefact['coude_b3_largeur_cm']} cm)")
        for c in ("L", "R"):
            w = artefact["coude_largeur"][c]["largeur_frontale_cm"]
            dcs = decision_coude(w, b3)
            lignes.append(f"{c} : silhouette {w:.2f} cm au niveau du coude de l'ossature ; B3 {b3:.2f} cm ; écart "
                          f"{dcs['ecart_cm']:+.2f} cm ({dcs['sens']}) ; seuil de reprise {SEUIL_REPRISE_COUDE_CM} cm")
            if dcs["depasse_la_peau"] != decision_coude(w, b3_pleine)["depasse_la_peau"]:
                err.append(f"{c} : l'amincissement change la décision écrite du coude")
        if abs(artefact["coude_b3_largeur_cm"] - b3_pleine) > 1e-4:
            err.append(f"largeur B3 de l'artefact {artefact['coude_b3_largeur_cm']} != {b3_pleine:.4f} cm (module "
                       "changé)")
        if b3 > b3_pleine + 1e-9:
            err.append(f"l'amincissement élargit B3 ({b3_pleine:.4f} -> {b3:.4f} cm)")
    out.append(("6. largeur frontale du coude (mesure, décision écrite)", lignes, err))

    err = []
    if artefact is not None:
        if artefact["reglages_apres"] != d13.reglages_dict(reglages):
            err.append(f"artefact {ARTEFACT} périmé : réglages de l'ossature changés, relancer la scène")
        if artefact["reglages_avant"] != d13.reglages_dict(avant):
            err.append(f"artefact {ARTEFACT} périmé : état « avant » changé")
        if abs(artefact["silhouette"]["hauteur_hanche"] - sil["hanche"]) > 1e-4:
            err.append("artefact : la hanche de la silhouette diffère de mesures_silhouette.json")
        err += [f"scène : {e}" for e in artefact.get("erreurs", [])]
    out.append(("7. artefact de scène à jour", [f"{ARTEFACT}"], err))
    return out
