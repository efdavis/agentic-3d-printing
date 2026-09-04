"""Phase 1: carve the seed cavity, add the sealing liner, cut drains.

    python3 phase1_hollow.py            (pure trimesh + manifold3d booleans)

Input:  canonical_facade.stl (Phase 0.5)
Output: tower_hollow.stl — facade ∪ 1.8mm inner liner, seed cavity z8->161,
        4x Ø5mm bottom drains. Windows overlay untouched (panes sit within
        0.9mm of the skin; the cavity is inset 2.7mm).

Geometry (mm, canonical frame; outer faces from TIERS.md):
  tier1 z0-45   x[-25.4,25.3] y[-23.1,23.1]
  tier2 z45-61  x[-21.3,21.2] y[-19.1,19.1]
  tier3 z62-72  x[-19.2,17.4] y[-17.0,17.0]
  shaft z84-160 x[-12.2,10.0] y[-12.8,12.8]
Cavity boxes inset 2.7 from outer, ceilings stop 3mm under each setback ledge.
Liner boxes inset 0.9 (1.8mm wall between liner and cavity).
"""
import numpy as np
import trimesh
from trimesh import boolean, creation, transformations as tf

INSET_L, INSET_C = 0.9, 2.7

TIERS = {
    "t1": (-25.4, 25.3, -23.1, 23.1),
    "t2": (-21.3, 21.2, -19.1, 19.1),
    "t3": (-19.2, 17.4, -17.0, 17.0),
    "sh": (-12.2, 10.0, -12.8, 12.8),
}
LINER_Z = {"t1": (3, 45), "t2": (42, 61), "t3": (58, 71.5), "sh": (69, 161)}
CAVITY_Z = {"t1": (8, 42), "t2": (42, 58), "t3": (58, 69), "sh": (69, 161)}
DRAINS = [(18, 16), (18, -16), (-18, 16), (-18, -16)]


def box(x0, x1, y0, y1, z0, z1):
    b = creation.box(extents=(x1 - x0, y1 - y0, z1 - z0))
    b.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return b


def inset(t, d):
    x0, x1, y0, y1 = TIERS[t]
    return (x0 + d, x1 - d, y0 + d, y1 - d)


def U(meshes):
    return boolean.union(meshes, engine="manifold")


def D(a, b):
    return boolean.difference([a, b], engine="manifold")


liner_solid = U([box(*inset(t, INSET_L), *LINER_Z[t]) for t in TIERS])
cavity = U([box(*inset(t, INSET_C), *CAVITY_Z[t]) for t in TIERS])

facade = trimesh.load("canonical_facade.stl")
print(f"facade: {len(facade.faces)} faces, vol {facade.volume:.0f}mm3")

tower = U([facade, liner_solid])
print(f"union: {len(tower.faces)} faces, vol {tower.volume:.0f}mm3")

tower = D(tower, cavity)
print(f"after cavity: {len(tower.faces)} faces, vol {tower.volume:.0f}mm3")

drains = U([creation.cylinder(radius=2.5, height=24,
                              transform=tf.translation_matrix((dx, dy, 2)))
            for dx, dy in DRAINS])
tower = D(tower, drains)
print(f"after drains: {len(tower.faces)} faces, vol {tower.volume:.0f}mm3")

# cavity volume for the capacity number: cavity minus what solid remains inside it
leftover = boolean.intersection([tower, cavity], engine="manifold")
cap_ml = (cavity.volume - leftover.volume) / 1000.0
print(f"seed capacity ≈ {cap_ml:.0f} ml")

tower.export("tower_hollow.stl")
print("wrote tower_hollow.stl:", len(tower.faces), "faces, watertight:", tower.is_watertight)
