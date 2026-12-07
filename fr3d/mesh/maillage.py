"""Maillage en Python pur : sommets, faces, transformations, forme canonique.

Aucune dépendance (ni bpy, ni numpy) : tout est testable sans Blender, et le même
code tourne dans le Python de Blender pour comparer ce qui a été importé.

Règle d'or (docs/CONVENTIONS.md §6) : aucun résultat ne dépend de l'ordre des
sommets ou des faces. L'identité d'un maillage est `empreinte()`, calculée sur la
forme canonique (sommets triés par coordonnées arrondies, faces triées).
"""
from __future__ import annotations

import hashlib
import json
import math
import struct
from dataclasses import dataclass, field

from fr3d.conventions import DECIMALES_CANONIQUES

Vec = tuple[float, float, float]


# --- Vecteurs --------------------------------------------------------------
def sub(a: Vec, b: Vec) -> Vec:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def add(a: Vec, b: Vec) -> Vec:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def scale(a: Vec, k: float) -> Vec:
    return (a[0] * k, a[1] * k, a[2] * k)


def dot(a: Vec, b: Vec) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a: Vec, b: Vec) -> Vec:
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norm(a: Vec) -> float:
    return math.sqrt(dot(a, a))


def unit(a: Vec) -> Vec:
    n = norm(a)
    if n == 0.0:
        raise ValueError("vecteur nul")
    return scale(a, 1.0 / n)


def rotation(axe: Vec, angle_deg: float) -> tuple[Vec, Vec, Vec]:
    """Matrice 3x3 (lignes) de rotation autour de `axe`, sens direct (main droite)."""
    x, y, z = unit(axe)
    t = math.radians(angle_deg)
    c, s = math.cos(t), math.sin(t)
    C = 1.0 - c
    return (
        (c + x * x * C, x * y * C - z * s, x * z * C + y * s),
        (y * x * C + z * s, c + y * y * C, y * z * C - x * s),
        (z * x * C - y * s, z * y * C + x * s, c + z * z * C),
    )


def appliquer(m: tuple[Vec, Vec, Vec], v: Vec) -> Vec:
    return (dot(m[0], v), dot(m[1], v), dot(m[2], v))


def rotation_vers(depart: Vec, arrivee: Vec) -> tuple[Vec, Vec, Vec]:
    """Plus petite rotation qui amène la direction `depart` sur `arrivee`."""
    a, b = unit(depart), unit(arrivee)
    c = max(-1.0, min(1.0, dot(a, b)))
    axe = cross(a, b)
    if norm(axe) < 1e-12:
        if c > 0:
            return rotation((0.0, 0.0, 1.0), 0.0)
        # demi-tour : n'importe quel axe perpendiculaire
        perp = cross(a, (1.0, 0.0, 0.0))
        if norm(perp) < 1e-6:
            perp = cross(a, (0.0, 1.0, 0.0))
        return rotation(perp, 180.0)
    return rotation(axe, math.degrees(math.acos(c)))


# --- Maillage --------------------------------------------------------------
@dataclass(frozen=True)
class Maillage:
    sommets: tuple[Vec, ...]
    faces: tuple[tuple[int, ...], ...]  # indices, sens direct = normale sortante
    meta: dict = field(default_factory=dict, compare=False, hash=False)

    # Transformations : toujours un nouveau maillage, l'ordre est préservé.
    def transforme(self, m: tuple[Vec, Vec, Vec], centre: Vec = (0.0, 0.0, 0.0)) -> "Maillage":
        pts = tuple(add(appliquer(m, sub(p, centre)), centre) for p in self.sommets)
        return Maillage(pts, self.faces, dict(self.meta))

    def tourne(self, axe: Vec, angle_deg: float, centre: Vec = (0.0, 0.0, 0.0)) -> "Maillage":
        return self.transforme(rotation(axe, angle_deg), centre)

    def translate(self, d: Vec) -> "Maillage":
        return Maillage(tuple(add(p, d) for p in self.sommets), self.faces, dict(self.meta))

    def miroir_x(self) -> "Maillage":
        """Symétrie par le plan médian X=0 ; les faces sont retournées pour rester sortantes."""
        pts = tuple((-p[0], p[1], p[2]) for p in self.sommets)
        faces = tuple(tuple(reversed(f)) for f in self.faces)
        return Maillage(pts, faces, dict(self.meta))

    def en_float32(self) -> "Maillage":
        """Coordonnées passées en simple précision, comme Blender les stocke.

        Sert à comparer un maillage Python et le même maillage relu dans Blender :
        sans cela, l'arrondi canonique peut tomber de part et d'autre d'une limite.
        """
        def f32(x: float) -> float:
            return struct.unpack("f", struct.pack("f", x))[0]

        pts = tuple((f32(p[0]), f32(p[1]), f32(p[2])) for p in self.sommets)
        return Maillage(pts, self.faces, dict(self.meta))

    def triangles(self) -> list[tuple[Vec, Vec, Vec]]:
        """Triangulation en éventail (faces convexes planes, c'est ce que produisent les primitives)."""
        tris = []
        S = self.sommets
        for f in self.faces:
            for k in range(1, len(f) - 1):
                tris.append((S[f[0]], S[f[k]], S[f[k + 1]]))
        return tris

    def aretes(self) -> set[tuple[int, int]]:
        out = set()
        for f in self.faces:
            for k in range(len(f)):
                a, b = f[k], f[(k + 1) % len(f)]
                out.add((a, b) if a < b else (b, a))
        return out

    def boite(self) -> tuple[Vec, Vec]:
        xs, ys, zs = zip(*self.sommets)
        return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))

    def volume(self) -> float:
        """Volume signé (positif si les normales sont sortantes), arrondi : indépendant de l'ordre."""
        v = math.fsum(dot(a, cross(b, c)) for a, b, c in self.triangles()) / 6.0
        return round(v, 6)

    # --- Forme canonique ---------------------------------------------------
    def canonique(self) -> "Maillage":
        """Sommets triés par coordonnées arrondies, faces renumérotées, tournées et triées.

        Deux maillages qui ne diffèrent que par l'ordre de leurs sommets ou de
        leurs faces ont la même forme canonique.
        """
        d = DECIMALES_CANONIQUES
        arrondis = [tuple(round(c, d) + 0.0 for c in p) for p in self.sommets]
        ordre = sorted(set(arrondis))
        if len(ordre) != len(arrondis):
            raise ValueError("sommets confondus à la précision canonique : maillage dégénéré")
        nouveau = {p: i for i, p in enumerate(ordre)}
        remap = [nouveau[p] for p in arrondis]
        faces = []
        for f in self.faces:
            g = [remap[i] for i in f]
            k = g.index(min(g))  # rotation qui conserve le sens
            faces.append(tuple(g[k:] + g[:k]))
        faces.sort()
        return Maillage(tuple(ordre), tuple(faces), dict(self.meta))

    def empreinte(self) -> str:
        c = self.canonique()
        charge = json.dumps({"s": c.sommets, "f": c.faces}, separators=(",", ":"))
        return hashlib.sha256(charge.encode("ascii")).hexdigest()[:16]


def fusion(*maillages: Maillage) -> Maillage:
    sommets: list[Vec] = []
    faces: list[tuple[int, ...]] = []
    for m in maillages:
        base = len(sommets)
        sommets.extend(m.sommets)
        faces.extend(tuple(i + base for i in f) for f in m.faces)
    return Maillage(tuple(sommets), tuple(faces))
