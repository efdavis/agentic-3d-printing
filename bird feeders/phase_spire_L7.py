"""LEVEL 7 spire trim (2026-12-21). Run after phase_solid_split_L7.py.

    python3 phase_spire_L7.py          (rewrites solid_cap.stl in place)

Eric printed the full L7 feeder (2026-12-18) and found the needle at the top of
the spire "too spindly and will likely break off". Above the crown's last arch
(z~220.5) the licensed model is all fragile: a ~2 mm2 neck (z221-223), a
3.9mm bulb (z223.5-226) and a 1.3-2mm needle up to z250.

This cuts the cap flat at CUT_Z (top of the last arch, section ~4.6mm round)
and caps it with a short stubby point that carries on the crown's own taper:
a cone from the cut's inscribed radius to a rounded tip TIP_H above the cut.
The point is 1.5x as tall as it is wide, so nothing thin sticks up.
Upright, the cone's sides are ~70 deg from horizontal (no supports).
"""
import numpy as np, trimesh
from manifold3d import Manifold, Mesh as MMesh

CUT_Z = 220.2        # top of the crown's last arch; the neck starts at ~z220.5
TIP_H = 6.5          # height of the new point above the cut
TIP_R = 0.7          # rounded tip radius
EMBED = 0.6          # cone base sinks below the cut so the union is solid

to_man = lambda m: Manifold(MMesh(vert_properties=np.asarray(m.vertices, np.float32),
                                  tri_verts=np.asarray(m.faces, np.uint32)))
def to_tri(man):
    o = man.to_mesh()
    return trimesh.Trimesh(np.asarray(o.vert_properties)[:, :3], np.asarray(o.tri_verts), process=True)

if __name__ == "__main__":
    src = trimesh.load("solid_cap.stl")
    z_top = src.bounds[1, 2]
    assert z_top > CUT_Z + 5, f"cap top {z_top:.1f}: already trimmed?"
    cap = to_man(src)
    s = src.section(plane_origin=[0, 0, CUT_Z], plane_normal=[0, 0, 1])
    sec, T = s.to_2D()
    assert len(sec.polygons_full) == 1, "cut must cross one solid piece"
    poly = sec.polygons_full[0]
    c3 = trimesh.transform_points([[poly.centroid.x, poly.centroid.y, 0.0]], T)[0]
    # inscribed radius about the centroid (so the cone never overhangs the cut face)
    ring = trimesh.transform_points(np.c_[np.asarray(poly.exterior.coords), np.zeros(len(poly.exterior.coords))], T)
    r0 = 0.97 * float(np.min(np.hypot(ring[:, 0] - c3[0], ring[:, 1] - c3[1])))
    print(f"cut z{CUT_Z}: section {poly.area:.1f} mm2, centre ({c3[0]:.2f}, {c3[1]:.2f}), inscribed r {r0 / 0.97:.2f}")
    below = Manifold.cube([200.0, 200.0, CUT_Z + 100.0]).translate([-100.0, -100.0, -100.0])
    trimmed = cap ^ below
    base = Manifold.cylinder(EMBED, r0, r0, 96).translate([c3[0], c3[1], CUT_Z - EMBED])
    tip = Manifold.sphere(TIP_R, 48).translate([c3[0], c3[1], CUT_Z + TIP_H - TIP_R])
    point = Manifold.batch_hull([base, tip])
    out = trimmed + point
    t = to_tri(out)
    parts = t.split(only_watertight=False)
    assert len(parts) == 1 and t.is_watertight, "trimmed cap must be one closed body"
    side_deg = np.degrees(np.arctan2(TIP_H - TIP_R, r0 - TIP_R))
    print(f"point: base O{2 * r0:.2f} -> tip r{TIP_R}, {TIP_H}mm tall, sides {side_deg:.0f} deg")
    print(f"removed {(cap.volume() - out.volume()):.0f} mm3; cap top z{z_top:.1f} -> z{t.bounds[1, 2]:.1f}")
    t.export("solid_cap.stl")
