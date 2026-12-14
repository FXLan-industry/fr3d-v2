"""FR3DV2-39 — planche « marche Δr » (secteurs 4, 5, 13) : rendu Blender seul, sans annotation (Cycles CPU).

    blender -b --factory-startup --python-exit-code 1 --python docs/FR3DV2-39-planche-marche-dr/rendu_marche_dr.py -- \
        --sortie C:/Sessions/_workdirs/fr3dv2-39-a1-arep-20261213_223744_cecce8/sortie --dossier <dossier>

Une VUE, rien n'est modifié ni mesuré à nouveau : la peau de U du cache de la passe A1 (celle d'où `chiffrage.json`
tire les bords de coque), posée par la cinématique publiée (cdc.poser), coude à 0° (tendu) et 140° (fléchi).
- coque du bras (w = 0) gris-bleu, coque de l'avant-bras (w = 1) beige ; la bande de transition (0 < w < 1) n'est PAS
  dessinée : c'est l'ouverture que lames, soufflet ou peau doivent franchir, et ses deux bords sont les bords de coque ;
- aux secteurs 4, 5 et 13, les sommets rigides voisins de la bande (le bord de coque) sont teintés de la couleur du
  repère du secteur ;
- contexte : la silhouette publiée du corps (scene_ref.npz, co_sil) sans le bras gauche (faces à moins de 0,6 cm de
  la peau du cache), la main gauche suivant l'avant-bras (même transformation rigide).
Sorties : <vue>-<pose>.png + projections.json (points 2D des bords par secteur, visibles ou non) pour l'annotation.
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
from mathutils.kdtree import KDTree  # noqa: E402

from fr3d.blender import chair_deformable_coude as cdc  # noqa: E402
from fr3d.checks import chair_coude as cc  # noqa: E402

DDL = "B3.L.flexion"
POSES = {"tendu": 0.0, "flechi": 140.0}
# direction caméra -> sujet = fr3d.render.planches.VUES (face ; trois-quarts avant, côté gauche du personnage). Les
# secteurs 4 et 5 (médial) se voient au bord intérieur du bras dans les deux vues. Une vue « face intérieure, torse
# retiré » a été essayée (SANS_CORPS) puis retirée : illisible (vue le long de ω, bras raccourci).
CHIFFRAGE = RACINE / "docs/FR3DV2-39-chiffrage-architectures-brutes/chiffrage.json"
_CH = json.loads(CHIFFRAGE.read_text(encoding="utf-8"))["charniere"]
OMEGA, P_OMEGA = np.array(_CH["omega"]), np.array(_CH["point"])  # axe de charnière ω (monde), sens médial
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
    bande = (w > 0) & (w < 1)
    T_coque = T[~bande[T].any(1)]
    # bord de coque = sommet rigide qui partage une face avec un sommet de la bande
    bord = np.zeros(len(X), bool)
    tb = T[bande[T].any(1)]
    bord[tb.ravel()] = True
    bord &= ~bande & du_bras
    col = np.where((w <= 0)[:, None], np.array(C_BRAS), np.array(C_AVB))
    idx_bord = {}
    for k, c in SECTEURS.items():
        m = bord & (sec == k)
        # bande teintée de ~1 cm autour du bord, pour qu'elle se lise sur un téléphone
        kd = KDTree(int(m.sum()))
        for i, j in enumerate(np.where(m)[0]):
            kd.insert(Vector(X[j]), i)
        kd.balance()
        for j in np.where((sec == k) & ~bande)[0]:
            if kd.find(Vector(X[j]))[2] <= 1.3:
                col[j] = c
        idx_bord[k] = {"bras": np.where(m & (w <= 0))[0], "avant_bras": np.where(m & (w >= 1))[0]}
        print(f"[marche] secteur {k} : bord bras {len(idx_bord[k]['bras'])}, avant-bras "
              f"{len(idx_bord[k]['avant_bras'])} sommets", flush=True)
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
