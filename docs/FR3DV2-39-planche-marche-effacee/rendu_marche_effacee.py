"""FR3DV2-39 — planche « marche effacée » (secteurs 4, 5, 13) : variante VUE de la planche « marche Δr ».

    blender -b --factory-startup --python-exit-code 1 \
        --python docs/FR3DV2-39-planche-marche-effacee/rendu_marche_effacee.py -- \
        --sortie C:/Sessions/_workdirs/fr3dv2-39-a1-arep-20261213_223744_cecce8/sortie --dossier <dossier>

Même scène, mêmes caméras, mêmes couleurs que docs/FR3DV2-39-planche-marche-dr (branche fr3dv2-39-planche-marche-dr).
Différence : un ARTEFACT DE VUE (jamais écrit dans le cache, ni dans une enveloppe, ni dans les poids publiés) où la
marche Δr est effacée.

Pourquoi pas un épaississement : aux bords des secteurs 4, 5 et 13, la normale de la peau est presque parallèle à ω
(|n·ω| médian 0,97 / 0,85 / 0,89) : les bords sont sur les faces latérales de la charnière et Δr (écart de distance à
ω) se lit DANS le plan de ces faces. Un volume ajouté le long de la normale ne change la distance à ω que de n·u par cm
(u = direction radiale) ; le script chiffre l'épaississement qu'il faudrait (Δr / n·u) et ne le dessine pas.

Ce qui raccorde : la coque du bord le plus proche de ω (bras aux 4 et 5, avant-bras au 13) est PROLONGÉE sur la peau
publiée de la bande du même secteur, jusqu'à la distance à ω du bord opposé (médiane de chiffrage.json). Aucune
surface n'est inventée (ce sont les sommets publiés de la peau), aucun volume n'est ajouté (épaississement 0) ; la
partie prolongée suit rigidement son segment, comme une coque. Elle est dessinée en VERT (« retouché, vue »).

Flexion : balayage −1° → 145° par pas de 1° ; à chaque angle, intersections exactes (BVHTree.overlap) entre les
triangles de la coque prolongée et ceux de la coque opposée posée ; même mesure sur les coques d'origine (témoin).
Sorties : <vue>-<pose>.png + projections.json + retouche.json (chiffres de la marge).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
from mathutils.kdtree import KDTree  # noqa: E402

from fr3d.blender import chair_deformable_coude as cdc  # noqa: E402
from fr3d.checks import chair_coude as cc  # noqa: E402
from fr3d.checks import chair_deformable as cd  # noqa: E402

DDL = "B3.L.flexion"
POSES = {"tendu": 0.0, "flechi": 140.0}
# direction caméra -> sujet = fr3d.render.planches.VUES (face ; trois-quarts avant, côté gauche du personnage). Les
# secteurs 4 et 5 (médial) se voient au bord intérieur du bras dans les deux vues. Une vue « face intérieure, torse
# retiré » a été essayée (SANS_CORPS) puis retirée : illisible (vue le long de ω, bras raccourci).
CHIFFRAGE = RACINE / "docs/FR3DV2-39-chiffrage-architectures-brutes/chiffrage.json"
_CH = json.loads(CHIFFRAGE.read_text(encoding="utf-8"))["charniere"]
OMEGA, P_OMEGA = np.array(_CH["omega"]), np.array(_CH["point"])  # axe de charnière ω (monde), sens médial
_SECT = json.loads(CHIFFRAGE.read_text(encoding="utf-8"))["secteurs"]
C_EXT = (0.25, 0.68, 0.30)  # coque prolongée : retouche de VUE
THETAS = np.arange(-1.0, 145.01, 1.0)  # plage de chiffrage.py ; butée 145, non modifiée
VUES = {"face": (0.0, 1.0, 0.0), "trois-quarts": (-0.7071, 0.7071, 0.0)}
R_COUDE = 15.0
R_PERLE = 0.32
DEMI_AXE = 7.5
SANS_CORPS = ("interieur",)
SECTEURS = {4: (1.0, 0.40, 0.0), 5: (0.80, 0.0, 0.80), 13: (0.0, 0.55, 1.0)}
C_BRAS = (0.42, 0.52, 0.72)
C_AVB = (0.86, 0.62, 0.36)
C_CORPS = (0.78, 0.78, 0.78)
SITES_BRAS = ("bras.L", "avant_bras.L", "radius.L", "carpe.L", "main.L", "doigts.L")
RES = (1300, 1500)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--sortie", required=True)
    p.add_argument("--dossier", required=True)
    p.add_argument("--echantillons", type=int, default=48)
    return p.parse_args(argv)


def materiau(nom, couleur, attribut=False):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.7
    if attribut:
        att = nt.nodes.new("ShaderNodeAttribute")
        att.attribute_name = "c"
        nt.links.new(att.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = (*couleur, 1)
    return m


def objet(nom, X, T, mat, couleurs=None):
    me = bpy.data.meshes.new(nom)
    me.from_pydata(np.asarray(X).tolist(), [], np.asarray(T).tolist())
    me.update()
    if couleurs is not None:
        a = me.color_attributes.new("c", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.c_[couleurs, np.ones(len(couleurs))].ravel())
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(nom, me)
    ob.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def perles(nom, pts, mat):
    """Une petite sphère par sommet de bord de coque (le bord se lit comme un trait épais sur un téléphone)."""
    bm = bmesh.new()
    for p in pts:
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=R_PERLE, matrix=Matrix.Translation(Vector(p)))
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nom, me)
    ob.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def tige_axe(mat):
    """L'axe de charnière ω, tige noire fine de ± DEMI_AXE autour du point publié."""
    bm = bmesh.new()
    q = Vector(OMEGA).to_track_quat("Z", "Y")
    M = Matrix.Translation(Vector(P_OMEGA)) @ q.to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.12, radius2=0.12, depth=2 * DEMI_AXE, matrix=M)
    me = bpy.data.meshes.new("axe_omega")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("axe_omega", me)
    ob.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def morceaux(T, n):
    """Composantes connexes par faces (union-find sur les sommets)."""
    par = np.arange(n)

    def f(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    for a, b, c in T:
        ra, rb, rc = f(a), f(b), f(c)
        par[rb] = ra
        par[f(rc)] = ra
    return np.array([f(i) for i in range(n)])


def croisements(Y, Ta, Tb):
    """Paires de triangles (Ta × Tb) qui se coupent, test exact, sans sommet commun."""
    if not len(Ta) or not len(Tb):
        return 0
    ba = BVHTree.FromPolygons(Y.tolist(), Ta.tolist(), epsilon=0.0)
    bb = BVHTree.FromPolygons(Y.tolist(), Tb.tolist(), epsilon=0.0)
    p = np.array(ba.overlap(bb), np.int64).reshape(-1, 2)
    if not len(p):
        return 0
    commun = (Ta[p[:, 0]][:, :, None] == Tb[p[:, 1]][:, None, :]).any((1, 2))
    return int((~commun).sum())


def flexion(ctx, X, T, w, w0, kb, bande, bande0, ext, du_bras, sec, ret):
    """Flexion conservée : à chaque angle, la coque prolongée coupe-t-elle la coque opposée ? (témoin : d'origine)."""
    T = T[du_bras[T].all(1)]
    coque = T[~bande[T].any(1)]
    coque0 = T[~bande0[T].any(1)]
    A0, B0 = coque0[(w0[coque0] <= 0).all(1)], coque0[(w0[coque0] >= 1).all(1)]
    A, B = coque[(w[coque] <= 0).all(1)], coque[(w[coque] >= 1).all(1)]
    par_k = {}
    for k in SECTEURS:
        e = ext & (sec == k)
        Te = coque[e[coque].any(1)]
        oppose = B if (w[Te] <= 0).all() else A
        par_k[k] = (Te, oppose)
    res = {"thetas": THETAS.tolist(), "temoin_A_B": [], "secteurs": {str(k): [] for k in SECTEURS},
           "toute_coque_A_B": []}
    for th in THETAS:
        q = dict(ctx.q_ref)
        q[DDL] = float(th)
        _, M = cdc.transfos_pose(ctx, q)
        Y0 = cdc.poser(ctx, M, X, kb, w0)
        Y = cdc.poser(ctx, M, X, kb, w)
        res["temoin_A_B"].append(croisements(Y0, A0, B0))
        res["toute_coque_A_B"].append(croisements(Y, A, B))
        for k, (Te, opp) in par_k.items():
            res["secteurs"][str(k)].append(croisements(Y, Te, opp))
    for k in SECTEURS:
        c = np.array(res["secteurs"][str(k)])
        bad = THETAS[(c > 0) & (THETAS >= 0)]
        ret["secteurs"][str(k)]["flexion_conservee_deg"] = float(bad.min() - 1) if len(bad) else 145.0
        ret["secteurs"][str(k)]["premier_croisement_deg"] = float(bad.min()) if len(bad) else None
    tot = np.array(res["toute_coque_A_B"]) - np.array(res["temoin_A_B"])
    bad = THETAS[(tot > 0) & (THETAS >= 0)]
    ret["flexion_conservee_deg"] = min(ret["secteurs"][str(k)]["flexion_conservee_deg"] for k in SECTEURS)
    ret["flexion_conservee_toute_coque_deg"] = float(bad.min() - 1) if len(bad) else 145.0
    ret["temoin_croisements_max"] = int(max(res["temoin_A_B"]))
    ret["balayage"] = res
    print(f"[effacee] flexion conservée {ret['flexion_conservee_deg']}° ; témoin max {ret['temoin_croisements_max']}",
          flush=True)


def main():
    a = arguments()
    dossier = Path(a.dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    ctx = cdc.Contexte(argparse.Namespace(sortie=a.sortie))
    X, T, w, kb, sec = (ctx.d[k] for k in ("peau_X", "peau_T", "peau_w", "peau_kb", "peau_secteur"))
    S = np.load(Path(a.sortie) / "scene_ref.npz")
    # La peau du cache couvre une boîte autour du bras qui prend aussi un peu de torse (aisselle, flanc) ; posée, cette
    # peau-là suivrait l'avant-bras. On ne garde que les sommets dont la pièce d'ossature publiée la plus proche est
    # portée par le bras gauche ; le torse est rendu par la silhouette publiée.
    # pièces de l'épaule B2 exclues du classement : portées par le bras mais au contact du thorax, elles attireraient la
    # peau de la poitrine vers le bras
    sites_p = np.where(np.char.startswith(np.repeat(S["noms"], S["n_co"]), "FR2_sq_epaule_"), "epaule_B2",
                       np.repeat(S["sites"], S["n_co"]))
    kd_p = KDTree(len(S["co"]))
    for i, x in enumerate(S["co"]):
        kd_p.insert(Vector(x), i)
    kd_p.balance()
    du_bras = np.array([sites_p[kd_p.find(Vector(x))[1]] in SITES_BRAS for x in X])
    # la peau du bras (w = 0) ne bouge pas : loin du coude, la silhouette publiée est la même surface ; on ne garde la
    # peau du cache qu'autour du coude (toutes les bandes du pilote y sont) et partout où elle bouge (w > 0)
    du_bras &= (w > 0) | (np.linalg.norm(X - P_OMEGA, axis=1) < R_COUDE)
    T = T[du_bras[T].all(1)]
    print(f"[marche] peau du cache : {len(X)} sommets, {int(du_bras.sum())} gardés (bras gauche)", flush=True)
    w0 = w.copy()
    bande0 = (w0 > 0) & (w0 < 1)
    bord0 = np.zeros(len(X), bool)
    bord0[T[bande0[T].any(1)].ravel()] = True
    bord0 &= ~bande0 & du_bras
    # ---- retouche (VUE) : prolonger la coque proche de ω sur la bande, jusqu'au rayon du bord opposé
    v_ = X - P_OMEGA
    v_ = v_ - (v_ @ OMEGA)[:, None] * OMEGA
    r_om = np.linalg.norm(v_, axis=1)
    u_ = v_ / (r_om[:, None] + 1e-9)
    fn = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]])
    Nv = np.zeros_like(X)
    for i in range(3):
        np.add.at(Nv, T[:, i], fn)
    Nv /= np.linalg.norm(Nv, axis=1)[:, None] + 1e-12
    w = w0.copy()
    ret = {"secteurs": {}}
    ext = np.zeros(len(X), bool)
    for k in SECTEURS:
        s = _SECT[str(k)]
        rb, ra = s["r_charniere_bord_bras"], s["r_charniere_bord_avb"]
        proche = "bras" if rb < ra else "avant_bras"
        r_cible, r_proche = max(rb, ra), min(rb, ra)
        cote = (w0 <= 0) if proche == "bras" else (w0 >= 1)
        m_bord = bord0 & (sec == k) & cote
        nu = (Nv[m_bord] * u_[m_bord]).sum(1)
        m = bande0 & (sec == k) & du_bras & (r_om <= r_cible)
        # seulement la partie reliée (par les faces) au bord d'origine : au 4, un morceau de bande à ~9,7 cm, sur une
        # autre nappe de peau traversée par l'axe, passe le critère de rayon sans toucher le bord
        atteint = m_bord.copy()
        while True:
            nouv = atteint.copy()
            nouv[T[atteint[T].any(1)].ravel()] = True
            nouv &= m | atteint
            if (nouv == atteint).all():
                break
            atteint = nouv
        m &= atteint
        ext |= m
        w[m] = 0.0 if proche == "bras" else 1.0
        # longueur du prolongement le long de la peau (distance au bord d'origine, euclidienne ≈ géodésique ici)
        kd = KDTree(int(m_bord.sum()))
        for i, j in enumerate(np.where(m_bord)[0]):
            kd.insert(Vector(X[j]), i)
        kd.balance()
        prolong = max([kd.find(Vector(X[j]))[2] for j in np.where(m)[0]], default=0.0)
        ret["secteurs"][str(k)] = {
            "cote_prolonge": proche, "r_bord_proche_cm": r_proche, "r_bord_oppose_cm": r_cible,
            "marche_dr_cm": r_cible - r_proche, "epaississement_cm": 0.0,
            "sommets_prolonges": int(m.sum()), "prolongement_max_cm": float(prolong),
            "n_dot_u_median_bord": float(np.median(nu)), "n_dot_omega_median_bord": float(np.median(np.abs(Nv[m_bord] @ OMEGA))),
            "epaississement_normal_necessaire_cm": float((r_cible - r_proche) / max(np.median(nu), 1e-3))}
        print(f"[effacee] secteur {k} : {proche} prolongé, {int(m.sum())} sommets, {prolong:.2f} cm le long de la "
              f"peau ; épaississement normal qu'il faudrait {ret['secteurs'][str(k)]['epaississement_normal_necessaire_cm']:.1f} cm",
              flush=True)
    bande = (w > 0) & (w < 1)
    T_coque = T[~bande[T].any(1)]
    # là où la bande est fermée, des triangles relient un sommet du bras à un sommet de l'avant-bras : ils ne sont
    # d'aucune coque (en flexion ils s'étireraient en lanières) ; on ne les dessine pas
    T_coque = T_coque[(w[T_coque] <= 0).all(1) | (w[T_coque] >= 1).all(1)]
    # bord de coque = sommet rigide qui partage une face avec un sommet de la bande
    bord = np.zeros(len(X), bool)
    tb = T[bande[T].any(1)]
    bord[tb.ravel()] = True
    bord &= ~bande & du_bras
    # marche résiduelle, lecture de chiffrage.py (cœur du secteur |Δφ| ≤ 5,625°, par tranche de 1,5° le sommet de bord
    # le plus loin de l'axe du bras, médiane des distances à ω), même lecture avant / après la retouche
    _, phi_b, _, rho_b = cd.coordonnees(cc.appliquer(cc.inv(ctx.T_ref["avant_bras.L"]), X), ctx.rap["bande"]["axe"])
    phi_b = np.degrees(phi_b)

    def r_bord(bb, cote, k):
        dp = (phi_b - k * 22.5 + 180) % 360 - 180
        idx = np.where(bb & cote & (np.abs(dp) <= 5.625))[0]
        if not len(idx):
            return None
        bins = np.round(dp[idx] / 1.5).astype(int)
        return float(np.median([r_om[idx[bins == b_][np.argmax(rho_b[idx[bins == b_]])]] for b_ in np.unique(bins)]))
    for k in SECTEURS:
        e = ret["secteurs"][str(k)]
        for nom, bb, ww in (("avant", bord0, w0), ("apres", bord, w)):
            e[f"r_bord_bras_{nom}"] = r_bord(bb, ww <= 0, k)
            e[f"r_bord_avb_{nom}"] = r_bord(bb, ww >= 1, k)
        e["marche_lue_avant_cm"] = abs(e["r_bord_bras_avant"] - e["r_bord_avb_avant"])
        # plus de bord d'un côté au cœur du secteur : la coque prolongée y touche la coque opposée, bande fermée
        e["bande_fermee_au_coeur"] = e["r_bord_bras_apres"] is None or e["r_bord_avb_apres"] is None
        e["marche_residuelle_cm"] = (0.0 if e["bande_fermee_au_coeur"]
                                     else abs(e["r_bord_bras_apres"] - e["r_bord_avb_apres"]))
        print(f"[effacee] secteur {k} : marche lue avant {e['marche_lue_avant_cm']:.2f}, après "
              f"{e['marche_residuelle_cm']:.2f} cm", flush=True)
    np.savez_compressed(dossier / "w_vue.npz", w=w, ext=ext)
    ret["epaississement_max_cm"] = max(e["epaississement_cm"] for e in ret["secteurs"].values())
    flexion(ctx, X, T, w, w0, kb, bande, bande0, ext, du_bras, sec, ret)
    (dossier / "retouche.json").write_text(json.dumps(ret, indent=1), encoding="utf-8")
    col = np.where((w <= 0)[:, None], np.array(C_BRAS), np.array(C_AVB))
    idx_bord = {}
    for k, c in SECTEURS.items():
        m = bord & (sec == k)
        # bande teintée de ~1 cm autour du bord, pour qu'elle se lise sur un téléphone
        kd = KDTree(int(m.sum()))
        for i, j in enumerate(np.where(m)[0]):
            kd.insert(Vector(X[j]), i)
        kd.balance()
        for j in np.where((sec == k) & ~bande & ~ext)[0]:
            if kd.find(Vector(X[j]))[2] <= 1.3:
                col[j] = c
        idx_bord[k] = {"bras": np.where(m & (w <= 0))[0], "avant_bras": np.where(m & (w >= 1))[0]}
        print(f"[marche] secteur {k} : bord bras {len(idx_bord[k]['bras'])}, avant-bras "
              f"{len(idx_bord[k]['avant_bras'])} sommets", flush=True)
    col[ext] = C_EXT
    # silhouette du corps sans le bras gauche
    co, tri = S["co_sil"], S["tri_sil"]
    # sommets du bord ouvert de la peau du cache (coupe de la boîte : épaule, poignet) : la silhouette y est gardée,
    # sinon un liseré vide apparaît entre les deux
    ar = np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1)
    _, inv_, cnt = np.unique(ar, axis=0, return_inverse=True, return_counts=True)
    ouvert = np.zeros(len(X), bool)
    ouvert[ar[cnt[inv_.ravel()] == 1].ravel()] = True
    for _ in range(2):  # deux couronnes de plus
        ouvert[T[ouvert[T].any(1)].ravel()] = True
    gardes = np.where(du_bras)[0]
    kd = KDTree(len(gardes))
    for i, j in enumerate(gardes):
        kd.insert(Vector(X[j]), int(j))
    kd.balance()
    cent = co[tri].mean(1)
    pres = np.zeros(len(cent), bool)
    for i, c in enumerate(cent):
        _, j, dd = kd.find(Vector(c))
        # la silhouette est l'union des corps : bras et flanc s'y touchent ; une face du flanc proche de la peau du
        # bras reste (sa pièce la plus proche n'est pas du bras), sinon le flanc se troue quand le bras se plie
        pres[i] = (dd < 0.6 and not ouvert[j]
                   and sites_p[kd_p.find(Vector(c))[1]] in SITES_BRAS)
    tri = tri[~pres]
    used = np.unique(tri)
    remap = -np.ones(len(co), int)
    remap[used] = np.arange(len(used))
    co, tri = co[used], remap[tri]
    lab = morceaux(tri, len(co))
    # la main gauche : le morceau dont un sommet est le plus près du bas de la peau de l'avant-bras
    bas = X[w >= 1][np.argmin(X[w >= 1][:, 2])]
    main_lab = lab[np.argmin(np.linalg.norm(co - bas, axis=1))]
    est_main = lab == main_lab
    n_main = int(est_main.sum())
    print(f"[marche] silhouette : {len(co)} sommets, main gauche {n_main}, morceaux {len(np.unique(lab))}", flush=True)
    if n_main > 0.2 * len(co):
        raise SystemExit("main gauche non séparée du corps")
    tri_main = tri[est_main[tri].all(1)]
    tri_corps = tri[~est_main[tri].any(1)]

    sc = bpy.context.scene
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.echantillons
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.film_transparent = True  # fond posé par l'annotation (clair), éclairage du monde inchangé
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.45
    sc.view_settings.view_transform = "Standard"
    soleil = bpy.data.objects.new("soleil", bpy.data.lights.new("soleil", "SUN"))
    soleil.data.energy = 2.2
    soleil.rotation_euler = (0.9, 0.0, -0.6)
    sc.collection.objects.link(soleil)
    m_peau = materiau("peau", None, attribut=True)
    m_corps = materiau("corps", C_CORPS)
    ob_corps = objet("corps", co, tri_corps, m_corps)
    # la silhouette publiée est l'union des corps : là où le bras touchait le flanc, le flanc n'a pas de peau. Trous
    # bouchés à plat (contexte seulement, jamais mesuré)
    bm = bmesh.new()
    bm.from_mesh(ob_corps.data)
    bmesh.ops.holes_fill(bm, edges=bm.edges[:], sides=0)
    bm.to_mesh(ob_corps.data)
    bm.free()
    m_secteurs = {k: materiau(f"secteur_{k}", c) for k, c in SECTEURS.items()}
    tige_axe(materiau("axe", (0.02, 0.02, 0.02)))  # ω ne bouge pas : il est porté par le bras
    proj = {"poses": POSES, "vues": VUES, "resolution": RES, "images": {}}
    for pose, th in POSES.items():
        q = dict(ctx.q_ref)
        q[DDL] = th
        _, M = cdc.transfos_pose(ctx, q)
        Y = cdc.poser(ctx, M, X, kb, w)
        ob_p = objet(f"peau_{pose}", Y, T_coque, m_peau, couleurs=col)
        Ym = cc.appliquer(M["avant_bras.L"], co)
        ob_m = objet(f"main_{pose}", Ym, tri_main, m_corps)
        obs_perles = [perles(f"bord_{k}_{pose}", Y[np.r_[ib["bras"], ib["avant_bras"]]], m_secteurs[k])
                      for k, ib in idx_bord.items()]
        Yb = Y[du_bras]
        cadre_corps = np.vstack([Yb, Ym[est_main],
                                 co[(co[:, 2] > Yb[:, 2].min() - 2) & (co[:, 0] > -6) & (co[:, 2] < 142)]])
        for vue, d in VUES.items():
            d = Vector(d).normalized()
            ob_corps.hide_render = ob_corps.hide_viewport = vue in SANS_CORPS
            cadre = np.vstack([Yb, Ym[est_main]]) if vue in SANS_CORPS else cadre_corps
            cam_d = bpy.data.cameras.new(f"{vue}_{pose}")
            cam_d.type = "ORTHO"
            cam = bpy.data.objects.new(f"{vue}_{pose}", cam_d)
            sc.collection.objects.link(cam)
            droite = d.cross(Vector((0, 0, 1))).normalized()
            haut_v = droite.cross(d).normalized()
            us = cadre @ np.array(droite)
            vs = cadre @ np.array(haut_v)
            cu, cv_ = (us.min() + us.max()) / 2, (vs.min() + vs.max()) / 2
            centre = droite * cu + haut_v * cv_ + d * float(cadre.mean(0) @ np.array(d))
            larg, haut = us.max() - us.min(), vs.max() - vs.min()
            cam_d.ortho_scale = 1.15 * max(haut, larg * RES[1] / RES[0])
            cam.location = centre - d * 300
            cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
            cam_d.clip_end = 1000
            sc.camera = cam
            bpy.context.view_layer.update()
            nom = f"{vue}-{pose}"
            sc.render.filepath = str(dossier / f"{nom}.png")
            bpy.ops.render.render(write_still=True)
            dg = bpy.context.evaluated_depsgraph_get()
            zones = {}
            for k, ib in idx_bord.items():
                pts = {}
                for cote, ii in ib.items():
                    lst = []
                    for j in ii:
                        p = Vector(Y[j])
                        uv = world_to_camera_view(sc, cam, p)
                        # visible si le rayon caméra -> point ne touche rien avant lui
                        org = p - d * 300
                        hit, loc, *_ = sc.ray_cast(dg, org, d, distance=300 - 2.2 * R_PERLE)
                        lst.append([uv.x * RES[0], (1 - uv.y) * RES[1], 0 if hit else 1])
                    pts[cote] = lst
                zones[str(k)] = pts
            proj["images"][nom] = {"theta_deg": th, "zones": zones}
            print(f"[marche] rendu {nom}", flush=True)
        for ob in [ob_p, ob_m, *obs_perles]:
            bpy.data.objects.remove(ob)
    (dossier / "projections.json").write_text(json.dumps(proj, indent=1), encoding="utf-8")
    print("[marche] fini", flush=True)


if __name__ == "__main__":
    main()
