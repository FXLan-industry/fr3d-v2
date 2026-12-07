"""Déshabillage de Dummy 13 : importer les fichiers, retirer les coques, ne garder que l'ossature.

Fonction réutilisable, appelée par fr3d/blender/exploration_dummy13.py :

    objets = importer_stl(dossier_refs, cles)      # chaque objet porte sa clé de catalogue
    ossature, retirees = deshabiller(objets)       # coques supprimées de bpy.data, pas cachées

Le classement se fait par la clé exacte du fichier source (propriété `fr3d_source`), contre le
catalogue de fr3d/exploration/dummy13.py. Un objet sans clé, ou dont la clé n'est ni coque ni
ossature au catalogue, fait échouer l'appel (ObjetInclassable) : aucun nom approché, aucun
objet passé sous silence.
"""
from __future__ import annotations

from pathlib import Path

import bpy
from mathutils import Matrix

from fr3d.exploration.dummy13 import COQUE, OSSATURE, ObjetInclassable, chemin_source, classer, trier

PROPRIETE_SOURCE = "fr3d_source"
MM_VERS_CM = 0.1  # les STL de la figurine sont en mm ; le projet est en cm (CONVENTIONS §1)


def importer_stl(dossier_refs: Path, cles: list[str]) -> list:
    """Importe chaque STL du catalogue, en cm, et marque l'objet de sa clé source."""
    objets = []
    for cle in sorted(cles):
        chemin = Path(dossier_refs) / chemin_source(cle)
        if not chemin.is_file():
            raise FileNotFoundError(f"{cle} : fichier introuvable {chemin}")
        avant = set(bpy.data.objects)
        bpy.ops.wm.stl_import(filepath=str(chemin))
        nouveaux = sorted(set(bpy.data.objects) - avant, key=lambda o: o.name)
        if len(nouveaux) != 1:
            raise RuntimeError(f"{cle} : {len(nouveaux)} objets importés, 1 attendu")
        o = nouveaux.pop()
        o.data.transform(Matrix.Scale(MM_VERS_CM, 4))
        o.data.update()
        o[PROPRIETE_SOURCE] = cle
        objets.append(o)
    return objets


def _maillage_python(o):
    me = o.data
    co = [tuple(v.co) for v in me.vertices]
    me.calc_loop_triangles()
    tri = [tuple(t.vertices) for t in me.loop_triangles]
    return co, tri


def retirer_attaches(objets) -> dict:
    """Retire les attaches à boucle de chaque pièce (critère : fr3d/exploration/attaches.py).

    Pour chaque attache : coupe des seules faces qui touchent la boucle par le plan de coupe
    (bmesh.bisect_plane, partie extérieure supprimée), puis fermeture du contour de coupe par une
    face. Le maillage doit rester fermé ; on redétecte ensuite : il ne doit plus rester aucune
    attache. Renvoie, par clé de pièce, le compte avant / après et le détail de chaque attache.
    """
    import bmesh
    from fr3d.exploration import attaches as at

    rapport = {}
    for o in sorted(objets, key=lambda o: o[PROPRIETE_SOURCE]):
        cle = o[PROPRIETE_SOURCE]
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=at.SOUDURE)
        ouvertes_origine = sum(1 for e in bm.edges if not e.is_manifold)
        bm.to_mesh(o.data)
        bm.free()
        co, tri = _maillage_python(o)
        trouvees, _ = at.detecter(co, tri)
        sommets_avant = len(o.data.vertices)
        for a in trouvees:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            cibles = {v for v in bm.verts if at.cle(tuple(v.co)) in a.sommets}
            faces = list({f for v in cibles for f in v.link_faces})
            geom = faces + list({e for f in faces for e in f.edges}) + list({v for f in faces for v in f.verts})
            n = a.normale
            co_plan = tuple(n[k] * a.coupe for k in range(3))
            res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co_plan, plane_no=n, clear_outer=True)
            bords = [e for e in bm.edges if e.is_boundary]
            if bords:
                bmesh.ops.holes_fill(bm, edges=bords, sides=0)
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
            # rien ne doit dépasser du plan de coupe dans la fenêtre de l'attache
            restes = [v for v in bm.verts if sum(v.co[k] * n[k] for k in range(3)) > a.coupe + 1e-5
                      and at.cle(tuple(v.co)) in a.sommets]
            ouvertes = [e for e in bm.edges if not e.is_manifold]
            bm.to_mesh(o.data)
            bm.free()
            o.data.update()
            del res
            if restes or len(ouvertes) > ouvertes_origine:
                raise RuntimeError(f"{cle} : attache {a.direction} mal retirée "
                                   f"({len(restes)} sommet(s) au-delà, {len(ouvertes)} arête(s) non fermée(s))")
        co, tri = _maillage_python(o)
        apres, _ = at.detecter(co, tri)
        rapport[cle] = {"attaches_avant": len(trouvees), "attaches_apres": len(apres),
                        "aretes_non_fermees_origine": ouvertes_origine,
                        "sommets_avant": sommets_avant, "sommets_apres": len(o.data.vertices),
                        "detail": [a.resume() for a in trouvees]}
        if apres:
            raise RuntimeError(f"{cle} : {len(apres)} attache(s) encore détectée(s) après retrait")
    return rapport


def deshabiller(objets) -> tuple[list, list[str]]:
    """Supprime les coques, garde l'ossature. Échoue bruyamment sur tout objet inclassable.

    Renvoie (objets d'ossature gardés, noms des coques supprimées).
    """
    sans_cle = sorted(o.name for o in objets if PROPRIETE_SOURCE not in o.keys())
    if sans_cle:
        raise ObjetInclassable(f"objets sans clé source {PROPRIETE_SOURCE!r} : {sans_cle}")
    trier(sorted({o[PROPRIETE_SOURCE] for o in objets}))  # lève sur la première clé inconnue
    garde, retirees = [], []
    for o in sorted(objets, key=lambda o: o.name):
        if classer(o[PROPRIETE_SOURCE]) == COQUE:
            retirees.append(o.name)
            bpy.data.objects.remove(o, do_unlink=True)
        else:
            garde.append(o)
    restantes = [o.name for o in bpy.data.objects
                 if PROPRIETE_SOURCE in o.keys() and classer(o[PROPRIETE_SOURCE]) != OSSATURE]
    if restantes:
        raise RuntimeError(f"coques encore présentes après déshabillage : {restantes}")
    return garde, retirees
