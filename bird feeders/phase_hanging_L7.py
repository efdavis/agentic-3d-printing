"""LEVEL 7 hanging lugs (2026-12-15). Run after phase_port_scoop_L7.py.

    python3 phase_hanging_L7.py

Input:  solid_body_L7.stl   Output: solid_body_L7_hang.stl

Why: a printed feeder split and broke while hanging (2026-12, pieces lost). It
hung from the 2026-09-04 tabs: 6 x 4.4 x 5mm, vertical O2.6 hole with only
~0.85mm of plastic around it, 3mm under the thread seam. A cord sawing on a
0.85mm wall in the wind is the likeliest failure. This replaces them with:

- Two LUGS on the +/-X side faces, centred on y=0, BELOW the internal thread
  ring (ring z143-152; lug top z141), still far above the loaded centre of
  mass (~z60-90 with the cap), so the feeder hangs level.
- Each lug 10mm wide (y) x 9mm proud x 15mm full-height, 45 deg chamfered
  underside down to the wall (support-free upright). Root area on the wall
  ~10 x 24mm vs the old 6 x 5mm.
- Horizontal O5 TEARDROP hole (axis along y, 45 deg point up = support-free),
  2mm of plastic on each side and 3mm above. Ends FLARED 1mm so a cord bends
  over a bevel, not a sharp 90 deg edge. Fits paracord, braided line, or
  <=4mm wire.
- The hole never touches the original wall (asserted): cavity and threads are
  untouched by construction.
"""
import numpy as np, trimesh
from shapely.geometry import Point, Polygon
from manifold3d import Manifold, Mesh as MMesh, Error

to_man = lambda m: Manifold(MMesh(vert_properties=np.asarray(m.vertices, np.float32),
                                  tri_verts=np.asarray(m.faces, np.uint32)))
def to_tri(man):
    o = man.to_mesh()
    return trimesh.Trimesh(np.asarray(o.vert_properties)[:, :3], np.asarray(o.tri_verts), process=True)

FACE = {+1: 13.86, -1: -16.02}   # measured outer side faces at y=0, z120-140 (min over z)
W, PROUD, EMBED = 10.0, 9.0, 0.8
TOP, BLOCK_BOT = 141.0, 126.0
HOLE_R, HOLE_Z, HOLE_U = 2.5, 133.5, 4.5     # u = distance out from the face
FLARE = 1.0

def xz_prism(poly_xz, y0, y1):
    p = trimesh.creation.extrude_polygon(poly_xz, y1 - y0)
    p.apply_transform(np.array([[1., 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0], [0, 0, 0, 1]]))
    if p.volume < 0: p.invert()
    return to_man(p)

def lug(side):
    f = FACE[side]
    u = lambda d: f + side * d
    toe = BLOCK_BOT - (PROUD + EMBED)            # 45 deg chamfer down to the wall
    pts = [(u(-EMBED), toe), (u(PROUD), BLOCK_BOT), (u(PROUD), TOP), (u(-EMBED), TOP)]
    body = xz_prism(Polygon(pts).buffer(0), -W / 2, W / 2)
    # teardrop hole along y, flared at both ends (convex hull of 3 rings)
    def ring(r, y):
        td = Point(u(HOLE_U), HOLE_Z).buffer(r, quad_segs=24).union(
            Polygon([(u(HOLE_U) - r / np.sqrt(2), HOLE_Z + r / np.sqrt(2)),
                     (u(HOLE_U) + r / np.sqrt(2), HOLE_Z + r / np.sqrt(2)),
                     (u(HOLE_U), HOLE_Z + r * np.sqrt(2))]))
        xy = np.array(td.convex_hull.exterior.coords)[:-1]
        return np.column_stack([xy[:, 0], np.full(len(xy), y), xy[:, 1]])
    halves = []
    for s in (-1, 1):
        pts3 = np.vstack([ring(HOLE_R, 0.0), ring(HOLE_R, s * (W / 2 - FLARE)),
                          ring(HOLE_R + FLARE + 0.3, s * (W / 2 + 0.3))])
        halves.append(to_man(trimesh.convex.convex_hull(pts3)))
    hole = halves[0] + halves[1]
    return body, hole

if __name__ == "__main__":
    src = trimesh.load("solid_body_L7.stl")
    B = to_man(src)
    assert B.status() == Error.NoError
    lugs, holes = [], []
    for side in (+1, -1):
        l, h = lug(side)
        graze = (B ^ h).volume()
        print(f"  side {side:+d}: hole vs original body overlap {graze:.4f} mm3")
        assert graze < 0.01, "hole would cut the wall"
        lugs.append(l); holes.append(h)
    out = (B + lugs[0] + lugs[1]) - (holes[0] + holes[1])
    t = to_tri(out)
    bodies = sorted(t.split(only_watertight=False), key=lambda b: -len(b.faces))
    t = bodies[0]
    bb = t.bounds
    assert all(bb[1] - bb[0] <= 256)
    t.export("solid_body_L7_hang.stl")
    print("solid_body_L7_hang.stl:", len(t.faces), "faces; added",
          f"{(out.volume() - B.volume()):.0f} mm3; bounds z {bb[0][2]:.1f}..{bb[1][2]:.1f}")
