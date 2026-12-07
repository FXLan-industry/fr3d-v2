"""Contrôles de la main B5 (FR3DV2-4, étape 7) : proportions (protocole écrit avant la mesure), butées de chaque
charnière, poing (la paume l'emporte sur les cibles), pince pouce–index bout à bout, interpénétration.

Interpénétration : deux maillages fermés qui s'intersectent (fr3d.checks.collisions : arête contre triangle, ou un
solide dans l'autre) — critère BINAIRE. Les os qui partagent un axe (phalanges adjacentes d'un même doigt, paume et
p1, chaîne du pouce) sont EXCLUS du contrôle, et la liste d'exclusions est écrite (`EXCLUSIONS`, recopiée dans
mesures_b5.json) : leur contact, s'il arrive, est la butée de la charnière, mesurée à part sur ses surfaces dédiées.

Précision : les maillages sont contrôlés en double précision ici, en simple précision (float32) dans Blender. La
limite basse assumée est `PLANCHER_CM` : une distance mesurée sous ce seuil compte comme un contact (on ne compare
jamais à zéro absolu ; à 160 cm du sol, un float32 a un pas de 1,5e-5 cm, et l'arbre BVH de Blender travaille en
float32).
"""
from __future__ import annotations

import math

from fr3d.articulations import b5_main as B5
from fr3d.checks.amplitudes import Mesure
from fr3d.checks.collisions import collision
from fr3d.conventions import nom_os
from fr3d.mesh.maillage import add, dot, norm, scale, sub

H = 160.0
ARTEFACT = "fr3d/articulations/mesures_b5.json"
PLANCHER_CM = 1e-3
PAS_DEG = 4.0
PRECISION_DEG = 0.1

# --------------------------------------------------------------------------------------------- 1. protocole
# docs/FR3DV2-4-etape7-b5.md § 1 — écrit et commité AVANT toute mesure.
PAS_TRANCHE_SILHOUETTE_CM = 0.25          # fr3d.exploration.silhouette.mesurer(pas=0.25)


def tolerance_longueur(inclinaison_bras_deg: float, pas: float = PAS_TRANCHE_SILHOUETTE_CM) -> float:
    """Incertitude de la méthode silhouette sur la longueur de la main : chacun des deux bouts (pli du poignet, bout
    du majeur) est lu sur une tranche horizontale de pas `pas` — au pire un pas chacun, rapporté à l'axe du bras
    incliné (la longueur est (z_poignet − z_bout) / cos(inclinaison))."""
    return 2.0 * pas / math.cos(math.radians(inclinaison_bras_deg))


def controle_proportions(m: dict, ref: dict) -> list[str]:
    """m : {longueur_cm, largeur_paume_cm, epaisseur_paume_cm} d'une main ; ref : {longueur_cm, tolerance_cm,
    largeur_max_cm, epaisseur_max_cm}. Liste vide = conforme au protocole."""
    e = []
    if abs(m["longueur_cm"] - ref["longueur_cm"]) > ref["tolerance_cm"]:
        e.append(f"longueur {m['longueur_cm']:.2f} cm : hors de {ref['longueur_cm']:.2f} ± {ref['tolerance_cm']:.2f} cm "
                 "(silhouette, incertitude de la méthode)")
    if m.get("largeur_paume_cm") is not None and m["largeur_paume_cm"] > ref["largeur_max_cm"]:
        e.append(f"largeur de paume {m['largeur_paume_cm']:.2f} cm > plafond {ref['largeur_max_cm']:.2f} cm")
    if m["epaisseur_paume_cm"] > ref["epaisseur_max_cm"]:
        e.append(f"épaisseur de paume {m['epaisseur_paume_cm']:.2f} cm > plafond {ref['epaisseur_max_cm']:.2f} cm")
    return e


EPAISSEUR_MAX_HYPOTHESE_CM = 3.0          # § 1.4 : HYPOTHÈSE, source manquante (dette)
ANSUR_II_FEMMES_MM = {"stature": 1628.5, "longueur_main": 181.1, "largeur_main": 78.2}   # § 1.2, § 1.3
DRILLIS_CONTINI_MAIN = 0.108                 # § 1.2 (Winter, fig. 4.1 ; non relu dans cette session)


def reference(sil: dict) -> dict:
    """Les références du protocole, depuis l'artefact de la silhouette (mesures_silhouette.json)."""
    d = sil["details_silhouette"]
    a = ANSUR_II_FEMMES_MM
    return {"longueur_cm": round(d["longueur_main_le_long_de_l_axe"], 4),
            "tolerance_cm": round(tolerance_longueur(d["inclinaison_bras_deg"]), 4),
            "largeur_max_cm": round(a["largeur_main"] / a["stature"] * H, 4),
            "epaisseur_max_cm": EPAISSEUR_MAX_HYPOTHESE_CM,
            "controles_croises_cm": {"drillis_contini_0_108_H": round(DRILLIS_CONTINI_MAIN * H, 2),
                                     "ansur_ii_femmes": round(a["longueur_main"] / a["stature"] * H, 2)}}


def mesures_dummy13(sil: dict) -> dict:
    """La main de Dummy 13 (hand-open) à 1,60 m : longueur depuis le centre du poignet (repère bout_doigts), épaisseur
    (leviers.main, relevée à l'exploration) ; largeur aux têtes métacarpiennes : jamais mesurée (None)."""
    from fr3d.articulations import b4_poignet as B4
    from fr3d.exploration import dummy13 as d13
    return {"longueur_cm": round(d13.REPERES["hand-open-left"]["bout_doigts"][1] * B4.echelle(), 4),
            "largeur_paume_cm": None, "epaisseur_paume_cm": sil["leviers"]["main"]["epaisseur_x_cm"]}


def mesures_modele(p: B5.Parametres = B5.PARAMS) -> dict:
    """Les trois cotes du protocole sur la main construite, au repos (côté gauche ; le droit est son miroir) :
    longueur = du centre du poignet W au point le plus distal du majeur, le long de u ; largeur de paume = étendue en v
    des pièces des quatre doigts et de la paume (pouce exclu), dans la bande des têtes métacarpiennes (charnières MCP) ;
    épaisseur de paume = étendue en w des pièces de l'os main hors pouce."""
    r = B5.repere()
    W, u, v, w = r["W"], r["u"], r["v"], r["w"]
    ps = B5.pieces("L", p)
    maj = [q for x in ps if x.os.startswith(nom_os("majeur_p3", "L")[:-2]) for q in x.maillage.sommets]
    longueur = max(dot(sub(q, W), u) for q in maj)
    dp = p.charniere.distance_pont
    bande = (min(B5.u_mcp(d, p) for d in B5.DOIGTS) - dp, max(B5.u_mcp(d, p) for d in B5.DOIGTS) + dp)
    pts = [q for x in ps if "_pouce_" not in x.nom for q in x.maillage.sommets
           if bande[0] <= dot(sub(q, W), u) <= bande[1]]
    vs = [dot(sub(q, W), v) for q in pts]
    paume = [q for x in ps if x.os == nom_os("main", "L") and "_pouce_" not in x.nom for q in x.maillage.sommets]
    ws = [dot(sub(q, W), w) for q in paume]
    return {"longueur_cm": round(longueur, 4), "largeur_paume_cm": round(max(vs) - min(vs), 4),
            "epaisseur_paume_cm": round(max(ws) - min(ws), 4)}


def parametres_scene() -> dict:
    """Ce que mesures_b5.json consigne pour savoir s'il est périmé : paramètres de B5 (et couplage), de B2 à B4 et des
    jambes (la scène monte l'ossature entière)."""
    import json
    from dataclasses import asdict
    from fr3d.checks.epaule import parametres_scene as bras
    b5 = json.loads(json.dumps(asdict(B5.PARAMS)))
    b5["couplage"] = {"ipd_ipp": B5.RAPPORT_IPD_IPP, "mcp_ipp": B5.RAPPORT_MCP_IPP, "ip_mcp_pouce": B5.RAPPORT_IP_MCP_POUCE}
    return {"B5": b5, **json.loads(json.dumps(bras()))}


def en_h(m: dict) -> dict:
    return {k.replace("_cm", "_H"): round(v / H, 5) for k, v in m.items() if v is not None and k.endswith("_cm")}


# --------------------------------------------------------------------------------------------- poses et collisions
def exclusions(cote: str = "L") -> list[list[str]]:
    """Paires d'os qui partagent un axe : exclues du contrôle d'interpénétration (écrites dans le JSON)."""
    out = []
    for d in B5.DOIGTS:
        chaine = ["main"] + [f"{d}_{ph}" for ph in B5.PHALANGES]
        out += [[nom_os(a, cote), nom_os(b, cote)] for a, b in zip(chaine, chaine[1:])]
    chaine = ["main"] + list(B5.POUCE_OS)
    out += [[nom_os(a, cote), nom_os(b, cote)] for a, b in zip(chaine, chaine[1:])]
    return sorted(out)


def poser(pose: dict | None, cote: str = "L", p: B5.Parametres = B5.PARAMS, pieces=None) -> list:
    """Pièces de la main posées : [(nom, os, maillage)]."""
    T = B5.transformations(pose, p, cote)
    out = []
    for x in pieces or B5.pieces(cote, p):
        os_ = x.os.split("_os_")[1][:-2]
        out.append((x.nom, x.os, T[os_].maillage(x.maillage)))
    return out


def interpenetrations(posees: list, cote: str = "L", filtre=None) -> list[str]:
    """Paires de pièces d'os différents, non exclus, qui s'intersectent (triées). `filtre(nom_a, nom_b)` : True =
    contrôler la paire."""
    excl = {tuple(sorted(x)) for x in exclusions(cote)}
    boites = [(n, o, m, m.boite()) for n, o, m in posees]
    out = []
    for i, (na, oa, ma, ba) in enumerate(boites):
        for nb, ob, mb, bb in boites[i + 1:]:
            if oa == ob or tuple(sorted((oa, ob))) in excl:
                continue
            if any(ba[1][k] < bb[0][k] or bb[1][k] < ba[0][k] for k in range(3)):
                continue
            if filtre is not None and not filtre(na, nb):
                continue
            if collision(ma, mb):
                out.append(f"{min(na, nb)} / {max(na, nb)}")
    return sorted(out)


def _contact(fixes, mobiles) -> list[str]:
    out = []
    for nm, mm in mobiles:
        bm = mm.boite()
        for nf, mf in fixes:
            bf = mf.boite()
            if any(bm[1][k] < bf[0][k] or bf[1][k] < bm[0][k] for k in range(3)):
                continue
            if collision(mm, mf):
                out.append(f"{nm} / {nf}")
    return sorted(out)


def _recherche(contact, fin: float, pas: float = PAS_DEG, precision: float = PRECISION_DEG):
    """Dernier angle sans contact sur [0, fin] (balayage puis dichotomie) ; None si aucun contact."""
    libre, a = 0.0, pas
    while a <= fin + 1e-9:
        if contact(a):
            while a - libre > precision:
                mi = (libre + a) / 2
                if contact(mi):
                    a = mi
                else:
                    libre = mi
            return round(libre, 3)
        libre = a
        a += pas
    return None


def _pose_joint(joint: str, angle: float) -> dict:
    if joint.startswith("pouce"):
        if joint == "pouce_cmc":
            return {"pouce": {"opposition": angle}}
        return {"pouce": {joint: angle}}
    d, j = joint.rsplit("_", 1)
    return {"doigts": {d: {j: angle}}}


def joints() -> list[str]:
    return [f"{d}_{j}" for d in B5.DOIGTS for j in B5.JOINTS] + ["pouce_mcp", "pouce_ip"]


def mesurer_butee(joint: str, sens: str, cote: str = "L", p: B5.Parametres = B5.PARAMS) -> dict:
    """Une charnière seule (les autres au repos) : premier contact entre ce qu'elle porte et tout le reste de la main.
    Renvoie la butée (dernier angle sans contact) et les paires au contact (0,3° plus loin)."""
    pieces = B5.pieces(cote, p)
    aval = {nom_os(o, cote) for o in B5.os_aval(B5.os_du_joint(joint))}
    sg = 1.0 if sens == "flexion" else -1.0

    def etat(angle):
        T = B5.transformations(_pose_joint(joint, sg * angle), p, cote)
        mob = [(x.nom, T[x.os.split("_os_")[1][:-2]].maillage(x.maillage)) for x in pieces if x.os in aval]
        fix = [(x.nom, x.maillage) for x in pieces if x.os not in aval]
        return _contact(fix, mob)
    fin = 180.0 if sens == "flexion" else 60.0
    b = _recherche(lambda a: bool(etat(a)), fin)
    return {"butee_deg": b, "contact": etat(b + 0.3) if b is not None else []}


def mesurer_amplitudes(cote: str, precision_deg: float = PRECISION_DEG, p: B5.Parametres = B5.PARAMS) -> list[Mesure]:
    """Pour build.py : chaque charnière, en flexion et en extension (cible de l'extension : 0°, la butée explicite)."""
    out = []
    cibles = {**B5.CIBLES_FLEXION, **B5.CIBLES_POUCE}
    for j in joints():
        base = j if j.startswith("pouce") else j.rsplit("_", 1)[1]
        for sens in ("flexion", "extension"):
            r = mesurer_butee(j, sens, cote, p)
            out.append(Mesure(f"{j}_{sens}", cibles[base] if sens == "flexion" else 0.0, r["butee_deg"], 180.0))
    return out


def controle_butees(mesures: list[Mesure], contacts: dict | None = None) -> list[str]:
    """Flexion : cible <= butée <= cible + 1° (tolérance en dépassement) ; extension : 0 < butée <= 1° ; le contact
    porte sur les becs et le pont (surfaces dédiées), jamais sur l'axe ni sur une phalange."""
    e = []
    tol = B5.TOLERANCE_DEPASSEMENT_DEG
    for m in mesures:
        if m.butee_deg is None:
            e.append(f"{m.mouvement} : aucune butée")
            continue
        if m.mouvement.endswith("_extension"):
            if not 0.0 < m.butee_deg <= tol:
                e.append(f"{m.mouvement} : {m.butee_deg}° hors de ]0 ; {tol}°] (pas d'hyperextension)")
        elif not m.cible_deg <= m.butee_deg <= m.cible_deg + tol:
            e.append(f"{m.mouvement} : {m.butee_deg}° hors de [{m.cible_deg} ; {m.cible_deg + tol}]°")
    for nom, paires in sorted((contacts or {}).items()):
        for x in paires:
            a, b = x.split(" / ")
            if not (("_bec_" in a and "_pont" in b) or ("_bec_" in b and "_pont" in a)):
                e.append(f"{nom} : la butée porte sur {x}, pas sur un bec contre son pont")
    return e


# --------------------------------------------------------------------------------------------- 4. poing
def t_max_couplage(p: B5.Parametres = B5.PARAMS, butees: dict | None = None) -> float:
    """Le plus grand t (angle de l'IPP) que permettent les trois butées sous le couplage."""
    b = butees or {j: p.butee(j) for j in B5.JOINTS}
    return min(b["mcp"] / B5.RAPPORT_MCP_IPP, b["ipp"], b["ipd"] / B5.RAPPORT_IPD_IPP)


def poing(cote: str = "L", p: B5.Parametres = B5.PARAMS, butees: dict | None = None) -> dict:
    """Pour chaque doigt, t monte jusqu'au premier contact avec la paume ou un autre doigt (paires exclues
    écartées) ; la fin de course est le plus petit de ce contact et des butées (MESURÉES si `butees` est donné :
    {"<doigt>_<joint>_flexion": angle}, sinon dessinées). Angles rapportés face aux cibles."""
    pieces = B5.pieces(cote, p)
    out = {}
    for d in B5.DOIGTS:
        doigt = {nom_os(f"{d}_{ph}", cote) for ph in B5.PHALANGES}
        p1 = nom_os(f"{d}_p1", cote)

        def etat(t, d=d, doigt=doigt, p1=p1):
            T = B5.transformations({"doigts": {d: t}}, p, cote)
            mob = [(x.nom, T[x.os.split("_os_")[1][:-2]].maillage(x.maillage)) for x in pieces
                   if x.os in doigt and x.os != p1]   # p1 partage l'axe MCP avec la paume : exclu
            fix = [(x.nom, x.maillage) for x in pieces if x.os not in doigt]
            mob1 = [(x.nom, T[x.os.split("_os_")[1][:-2]].maillage(x.maillage)) for x in pieces if x.os == p1]
            fix1 = [(x.nom, x.maillage) for x in pieces if x.os not in doigt and x.os != nom_os("main", cote)]
            return _contact(fix, mob) + _contact(fix1, mob1)
        tm = t_max_couplage(p, None if butees is None else {j: butees[f"{d}_{j}_flexion"] for j in B5.JOINTS})
        tc = _recherche(lambda t: bool(etat(t)), tm, 2.0, 0.05)
        fin = tm if tc is None else min(tc, tm)
        out[d] = {"t_contact_deg": tc, "t_butees_deg": round(tm, 3), "t_fin_deg": round(fin, 3),
                  "arret": "butées (aucun contact paume / doigt avant)" if tc is None or tc >= tm else
                  f"contact : {', '.join(etat(tc + 0.1))}",
                  "angles_deg": {j: round(a, 2) for j, a in B5.angles_doigt(fin).items()},
                  "cibles_deg": dict(B5.CIBLES_FLEXION)}
    return out


# --------------------------------------------------------------------------------------------- 5. pince
ECART_PINCE_CM = 0.05      # jeu visé entre les deux bouts (ni contact dur, ni interpénétration)


def bouts(pose: dict, cote: str = "L", p: B5.Parametres = B5.PARAMS) -> dict:
    """Centres des sphères du bout de l'index et du pouce, et direction de leur dernière phalange, posés."""
    T = B5.transformations(pose, p, cote)
    ci, cp = B5.centres_doigt("index", p), B5.centres_pouce(p)
    ri, rp = p.rayons[2], p.rayons[1]
    r = B5.repere()
    ui = r["u"]
    up = B5.repere_pouce(p)["t"]
    if cote == "R":
        m = lambda q: (-q[0], q[1], q[2])  # noqa: E731
        ci = {k: m(v) for k, v in ci.items()}
        cp = {k: m(v) for k, v in cp.items()}
        ui, up = m(ui), m(up)
    return {"index": T["index_p3"].point(add(ci["bout"], scale(ui, -ri))), "dir_index": T["index_p3"].vecteur(ui),
            "pouce": T["pouce_p2"].point(add(cp["bout"], scale(up, -rp))), "dir_pouce": T["pouce_p2"].vecteur(up),
            "r_index": ri, "r_pouce": rp}


def _pose_pince(x) -> dict:
    t, a, b = x
    return {"doigts": {"index": t}, "pouce": {"opposition": a, "flexion": b}}


def _residu(x, cote, p) -> tuple:
    """Bout à bout : le centre du bout du pouce sur l'axe du bout de l'index, à r_i + r_p + jeu devant lui."""
    q = bouts(_pose_pince(x), cote, p)
    cible = add(q["index"], scale(q["dir_index"], q["r_index"] + q["r_pouce"] + ECART_PINCE_CM))
    return sub(q["pouce"], cible)


def resoudre_pince(cote: str = "L", p: B5.Parametres = B5.PARAMS, departs=None) -> dict:
    """Newton amorti sur (t de l'index, opposition, flexion du pouce), plusieurs départs ; renvoie la meilleure
    solution dans les bornes (butées), ou la meilleure trouvée avec `ok` False."""
    tm = t_max_couplage(p)
    bmax = min(p.butee("pouce_mcp"), p.butee("pouce_ip") / B5.RAPPORT_IP_MCP_POUCE)
    bornes = ((0.0, tm), (0.0, 120.0), (0.0, bmax))
    departs = departs or [(t, a, b) for t in (40.0, 60.0, 80.0) for a in (60.0, 90.0, 110.0) for b in (20.0, 40.0)]
    meilleur = None
    for x in departs:
        x = list(x)
        for _ in range(60):
            f = _residu(x, cote, p)
            nf = norm(f)
            if nf < 1e-6:
                break
            J = []
            for k in range(3):
                y = list(x)
                y[k] += 1e-3
                fk = _residu(y, cote, p)
                J.append([(fk[i] - f[i]) / 1e-3 for i in range(3)])
            # J[k][i] = d f_i / d x_k ; résoudre J^T dx = -f
            A = [[J[k][i] for k in range(3)] for i in range(3)]
            dx = _resoudre3(A, [-f[i] for i in range(3)])
            if dx is None:
                break
            pas = 1.0
            while pas > 1e-3:
                y = [min(max(x[k] + pas * dx[k], bornes[k][0]), bornes[k][1]) for k in range(3)]
                if norm(_residu(y, cote, p)) < nf:
                    x = y
                    break
                pas /= 2
            else:
                break
        nf = norm(_residu(x, cote, p))
        q = bouts(_pose_pince(x), cote, p)
        face = math.degrees(math.acos(max(-1.0, min(1.0, -dot(q["dir_index"], q["dir_pouce"])))))
        # une solution exacte (résidu < 1e-3 cm) l'emporte ; entre deux, la plus face à face (bout à bout)
        cle = (0 if nf < 1e-3 else 1, face if nf < 1e-3 else nf)
        if meilleur is None or cle < meilleur[0]:
            meilleur = (cle, x)
    x = meilleur[1]
    nf = norm(_residu(x, cote, p))
    q = bouts(_pose_pince(x), cote, p)
    return {"ok": nf < 1e-3, "residu_cm": round(nf, 6), "t_index_deg": round(x[0], 3), "opposition_deg": round(x[1], 3),
            "flexion_pouce_deg": round(x[2], 3),
            "angles_index_deg": {j: round(a, 2) for j, a in B5.angles_doigt(x[0]).items()},
            "angles_pouce_deg": {j: round(a, 2) for j, a in B5.angles_pouce(x[2]).items()},
            "distance_bouts_cm": round(norm(sub(q["pouce"], q["index"])) - q["r_index"] - q["r_pouce"], 4),
            "face_a_face_deg": round(math.degrees(math.acos(max(-1.0, min(1.0, -dot(q["dir_index"], q["dir_pouce"]))))), 2)}


def _resoudre3(A, b):
    import copy
    M = [list(A[i]) + [b[i]] for i in range(3)]
    for c in range(3):
        piv = max(range(c, 3), key=lambda r: abs(M[r][c]))
        if abs(M[piv][c]) < 1e-12:
            return None
        M[c], M[piv] = M[piv], M[c]
        for r in range(3):
            if r != c:
                f = M[r][c] / M[c][c]
                M[r] = [M[r][k] - f * M[c][k] for k in range(4)]
    del copy
    return [M[i][3] / M[i][i] for i in range(3)]


def pose_pince(sol: dict) -> dict:
    return {"doigts": {"index": sol["t_index_deg"]},
            "pouce": {"opposition": sol["opposition_deg"], "flexion": sol["flexion_pouce_deg"]}}


def pose_poing(res_poing: dict) -> dict:
    return {"doigts": {d: r["t_fin_deg"] for d, r in res_poing.items()}, "pouce": {"opposition": 0.0, "flexion": 0.0}}
