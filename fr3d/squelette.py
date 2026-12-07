"""Os de l'armature : nom, parent, tête et queue au repos (cm, repère squelette).

Seuls les os des modules déjà implémentés sont déclarés ; chaque nouveau module
ajoute les siens ici. Un os n'est jamais désigné autrement que par son nom.
"""
from __future__ import annotations

from dataclasses import dataclass

from fr3d.articulations import (a1_lombaire, a4_cou, b2_epaule, b3_coude, b4_poignet, b5_main, c1_hanche, c2_genou,
                                 c3_cheville, c4_orteils)
from fr3d.conventions import COTES, nom_os
from fr3d.measures.proportions import cote as mesure
from fr3d.mesh.maillage import Vec


@dataclass(frozen=True)
class Os:
    nom: str
    parent: str | None
    tete: Vec
    queue: Vec


def os_du_squelette() -> list[Os]:
    h = mesure("hauteur_hanche")
    out = [Os(nom_os("bassin"), None, (0.0, 0.0, h), (0.0, 0.0, h + 10.0))]
    # Tronc (FR3DV2-4, étape 4) : A1 colonne bassin -> lombaire_1..3 -> thorax ; A4 cou thorax -> cervicales -> tête.
    parent = "bassin"
    for nom, (t, q) in sorted(a1_lombaire.os_du_module().items(), key=lambda kv: a1_lombaire.os_des_etages().index(kv[0])):
        out.append(Os(nom_os(nom), nom_os(parent), t, q))
        parent = nom
    for nom, (t, q) in sorted(a4_cou.os_du_module().items(), key=lambda kv: a4_cou.os_des_etages().index(kv[0])):
        out.append(Os(nom_os(nom), nom_os(parent), t, q))
        parent = nom
    for c in COTES:
        # Membre inférieur (FR3DV2-4 étape 5, PR B) : C1 hanche bassin -> fémur ; C2 genou fémur -> tibia ;
        # C3 cheville tibia -> talus (talo-crurale) -> pied (sous-talienne) ; C4 pied -> orteils.
        f = c1_hanche.os_du_module(c)["femur"]
        out.append(Os(nom_os("femur", c), nom_os("bassin"), f[0], f[1]))
        t = c2_genou.os_du_module(c)["tibia"]
        out.append(Os(nom_os("tibia", c), nom_os("femur", c), t[0], t[1]))
        parent = "tibia"
        for nom in ("talus", "pied"):
            t = c3_cheville.os_du_module(c)[nom]
            out.append(Os(nom_os(nom, c), nom_os(parent, c), t[0], t[1]))
            parent = nom
        # C4 orteils (étape 6) : pied -> orteils (métatarso-phalangienne, axe transverse des 1re et 2e têtes)
        t = c4_orteils.os_du_module(c)["orteils"]
        out.append(Os(nom_os("orteils", c), nom_os("pied", c), t[0], t[1]))
        # Membre supérieur, posé sur l'ossature retenue (Dummy 13 réglée). La clavicule est portée par le thorax
        # (étape 4) ; le module clavicule / omoplate (B1) n'est pas construit : elle y est fixe.
        # B2 épaule : clavicule -> humérus ; B3 coude : humérus -> avant-bras ; B4 : avant-bras -> radius
        # (prono-supination dans l'avant-bras) -> carpe (croisillon) -> main.
        cl = b2_epaule.os_du_module(c)["clavicule"]
        out.append(Os(nom_os("clavicule", c), nom_os("thorax"), cl[0], cl[1]))
        h, ab = b3_coude.os_du_module(c)["humerus"], b3_coude.os_du_module(c)["avant_bras"]
        out.append(Os(nom_os("humerus", c), nom_os("clavicule", c), h[0], h[1]))
        out.append(Os(nom_os("avant_bras", c), nom_os("humerus", c), ab[0], ab[1]))
        parent = "avant_bras"
        for nom, (t, q) in sorted(b4_poignet.os_du_module(c).items(), key=lambda kv: ("radius", "carpe", "main").index(kv[0])):
            out.append(Os(nom_os(nom, c), nom_os(parent, c), t, q))
            parent = nom
        # B5 main (étape 7) : main (B4) -> p1 -> p2 -> p3 pour chaque doigt ; main -> métacarpien du pouce -> p1 -> p2
        for nom, (t, q, par) in sorted(b5_main.os_du_module(c).items()):
            out.append(Os(nom_os(nom, c), nom_os(par, c), t, q))
    return sorted(out, key=lambda o: o.nom)


def controler() -> list[str]:
    erreurs = []
    tous = os_du_squelette()
    noms = {o.nom for o in tous}
    if len(noms) != len(tous):
        erreurs.append("noms d'os en double")
    for o in tous:
        if o.parent is not None and o.parent not in noms:
            erreurs.append(f"{o.nom} : parent inconnu {o.parent}")
        if o.tete == o.queue:
            erreurs.append(f"{o.nom} : os de longueur nulle")
    return erreurs
