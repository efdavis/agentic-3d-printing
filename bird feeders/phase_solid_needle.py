"""Graft the printable needle onto the fine-weld solid (2026-08-31).

    python3 phase_solid_needle.py

Input:  canonical_solid.stl (0.15mm weld, original mast kept to z226)
Output: chrysler_solid.stl  (one watertight piece, full 250mm silhouette)

The original needle above z226 is sub-nozzle thin (r 0.38mm), then a
17.5mm gap, then a floating tip flake — unprintable. Replacement follows
the ORIGINAL taper measured from the mast vertices (r 1.2 @ z226 -> tip),
not a fat cone: slim spike, slight tier-step at the graft is hidden
inside the kept geometry.
"""
import numpy as np
import trimesh
from trimesh import boolean, creation

MAST_XY = (-1.06, 0.0)   # measured mast axis
# follows measured original profile: r~1.3 @ 224 (overlap for fusion),
# 0.66 @ 226, 0.38 @ 227, straight slim needle to the 250 tip
NEEDLE = [(0.0, 223.5), (1.45, 223.5), (1.25, 226.0), (0.75, 228.0),
          (0.55, 234.0), (0.45, 242.0), (0.0, 250.0)]

m = trimesh.load("canonical_solid.stl")
print("body:", len(m.faces), "faces, watertight:", m.is_watertight)
bodies = sorted(m.split(only_watertight=False), key=lambda b: -len(b.faces))
if len(bodies) > 1:
    print("dropping", len(bodies) - 1, "debris bodies")
m = bodies[0]

needle = creation.revolve(NEEDLE, sections=48)
needle.apply_translation((*MAST_XY, 0))
solid = boolean.union([m, needle], engine="manifold")
bodies = sorted(solid.split(only_watertight=False), key=lambda b: -len(b.faces))
if len(bodies) > 1:
    print("dropping", len(bodies) - 1, "post-union debris bodies")
solid = bodies[0]
assert solid.is_watertight, "not watertight"

b = solid.bounds
h = b[1][2] - b[0][2]
print("bounds:", b.round(1).tolist(), f"height {h:.1f}mm")
assert h <= 256 and (b[1][0] - b[0][0]) <= 256 and (b[1][1] - b[0][1]) <= 256
solid.export("chrysler_solid.stl")
print("wrote chrysler_solid.stl:", len(solid.faces), "faces")
