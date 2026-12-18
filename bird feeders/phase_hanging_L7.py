"""LEVEL 7 hanging lugs (2026-12-15). Run after phase_port_scoop_L7.py.

    python3 phase_hanging_L7.py

Input:  solid_body_L7.stl   Output: solid_body_L7_hang.stl

Why: a printed feeder split and broke while hanging (2026-12, pieces lost). It
hung from the 2026-09-04 tabs: 6 x 4.4 x 5mm, vertical O2.6 hole with only
~0.85mm of plastic around it, 3mm under the thread seam. A cord sawing on a
0.85mm wall in the wind is the likeliest failure. This replaces them with two
LUGS on the +/-X side faces, centred on y=0, BELOW the internal thread ring
(ring z143-152), far above the loaded centre of mass (~z60-90 with the cap), so
the feeder hangs level. Hanging puts no load on the threads. The hole never
touches the original wall (asserted): cavity and threads are untouched.

Shape history:
- 2026-12-15 v1: 10 x 9 x 15mm block, 45 deg chamfered underside, O5 hole.
- 2026-12-18 v2 (Eric: "smoother, more integrated to the tower"): rounded ear
  (head hulled to a wall pad + blend skirt), O5 hole, 10.5mm proud.
- 2026-12-18 v3 (Eric: "I'm just going to be feeding in string or a wire ...
  reduce them"): same ear, smaller: O3 teardrop hole (string or wire up to
  ~2.5mm), head 8.4 wide x 10 tall x 6 thick, 7.4mm proud, 9 x 18.5mm pad.
  Teardrop = the 45 deg point lets the hole's roof print without supports.
  Ends flared so a cord or wire bends over a bevel, not a sharp edge.
"""
import numpy as np, trimesh
from shapely.geometry import Point, Polygon
from manifold3d import CrossSection, Manifold, Mesh as MMesh, Error

to_man = lambda m: Manifold(MMesh(vert_properties=np.asarray(m.vertices, np.float32),
                                  tri_verts=np.asarray(m.faces, np.uint32)))
def to_tri(man):
    o = man.to_mesh()
    return trimesh.Trimesh(np.asarray(o.vert_properties)[:, :3], np.asarray(o.tri_verts), process=True)

FACE = {+1: 13.86, -1: -16.02}   # measured outer side faces at y=0, z120-140 (min over z)
EMBED = 0.8                      # how far the root pad sinks into the wall
HOLE_R, HOLE_Z, HOLE_U = 1.5, 133.5, 3.2     # u = distance out from the face
# EAR shape (v2 look, v3 size): a rounded head (ellipse 8.4 wide x 10 tall, 6 thick, 1.5mm
# rounded rim) around the cord hole is hulled to a 9 x 18.5mm pad on the wall, so it tapers into
# the tower with flat flanks; a short skirt round the root blends it into the wall.
HEAD_A, HEAD_B, HEAD_T, HEAD_RIM = 4.2, 5.0, 6.0, 1.5   # semi-axes out/up, thickness, rim radius
PAD_W, PAD_TOP, PAD_BOT = 9.0, 140.5, 122.0             # PAD_BOT sets the underside angle
SKIRT = 1.0                                             # root blend: extra width/height at the wall
MIN_OVERHANG_DEG = 45.0                                 # every downward face of the lug, upright

def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])

def ubox(side, u0, u1, y0, y1, z0, z1):
    f = FACE[side]
    xa, xb = sorted((f + side * u0, f + side * u1))
    return box(xa, xb, y0, y1, z0, z1)

def head(side):
    """Rounded puck around the hole axis (along y), squashed into a 2A x 2B ellipse in x-z."""
    r, h, k = HEAD_A, HEAD_T / 2, HEAD_RIM
    arc = lambda cx, cy, a0, a1: [(cx + k * np.cos(t), cy + k * np.sin(t))
                                  for t in np.linspace(a0, a1, 10)]
    prof = ([(0.0, -h)] + arc(r - k, -h + k, -np.pi / 2, 0.0)
            + arc(r - k, h - k, 0.0, np.pi / 2) + [(0.0, h)])
    puck = Manifold.revolve(CrossSection([prof]), 96)        # axis = z, profile (radius, height)
    puck = puck.rotate([90.0, 0.0, 0.0])                      # axis -> y
    puck = puck.scale([1.0, 1.0, HEAD_B / HEAD_A])
    return puck.translate([FACE[side] + side * HOLE_U, 0.0, HOLE_Z])

def lug(side):
    pad = ubox(side, -EMBED, 0.0, -PAD_W / 2, PAD_W / 2, PAD_BOT, PAD_TOP)
    ear = Manifold.batch_hull([head(side), pad])
    skirt = Manifold.batch_hull([
        ubox(side, -EMBED, 0.0, -PAD_W / 2 - SKIRT, PAD_W / 2 + SKIRT, PAD_BOT - 2 * SKIRT, PAD_TOP + SKIRT),
        ubox(side, 0.0, 1.2, -PAD_W / 2, PAD_W / 2, PAD_BOT + 0.5, PAD_TOP - 0.5)])
    body = ear + skirt
    u = lambda d: FACE[side] + side * d
    # teardrop hole along y (45 deg point up = support-free), ends flared ~40 deg so a cord or
    # wire bends over a bevel, not a sharp edge (convex hull of rings at y = 0, +-2.6, +-4.6)
    def ring(r, y):
        td = Point(u(HOLE_U), HOLE_Z).buffer(r, quad_segs=24).union(
            Polygon([(u(HOLE_U) - r / np.sqrt(2), HOLE_Z + r / np.sqrt(2)),
                     (u(HOLE_U) + r / np.sqrt(2), HOLE_Z + r / np.sqrt(2)),
                     (u(HOLE_U), HOLE_Z + r * np.sqrt(2))]))
        xy = np.array(td.convex_hull.exterior.coords)[:-1]
        return np.column_stack([xy[:, 0], np.full(len(xy), y), xy[:, 1]])
    halves = []
    for s in (-1, 1):
        pts3 = np.vstack([ring(HOLE_R, 0.0), ring(HOLE_R, s * 2.6), ring(HOLE_R + 1.3, s * 4.6)])
        halves.append(to_man(trimesh.convex.convex_hull(pts3)))
    hole = halves[0] + halves[1]
    return body, hole

def worst_overhang_deg(side, lug_man, hole_man):
    """Smallest angle from horizontal of any downward face of the lug outside the wall."""
    t = to_tri(lug_man - hole_man)
    n, c, a = t.face_normals, t.triangles_center, t.area_faces
    outside = side * (c[:, 0] - FACE[side]) > 0.05
    down = (n[:, 2] < -1e-6) & (a > 1e-4) & outside
    ang = np.degrees(np.arcsin(np.clip(np.sqrt(n[down, 0] ** 2 + n[down, 1] ** 2), 0, 1)))
    return float(ang.min()) if down.any() else 90.0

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
        worst = worst_overhang_deg(side, l, h)
        print(f"  side {side:+d}: steepest-needed overhang {worst:.1f} deg (min {MIN_OVERHANG_DEG})")
        assert worst >= MIN_OVERHANG_DEG - 0.5, "lug would need supports"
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
