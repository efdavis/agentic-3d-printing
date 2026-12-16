"""LEVEL 7 port TEST PIECE (2026-12-15): a ~25cm3 slice of solid_body_L7_hang.stl
with the two L3 front/back scoop ports, their pegs, and a 2mm floor, so the new
bigger seed mouths can be checked with real seed before printing the whole body.

    python3 make_test_ports_L7.py  ->  test_ports_L7.stl (sits on z=0)

Slice z62-116 of the body: below the L3 pegs (z~64.5 at the root) and above the
L3 roofs (z108.7). L3 uses the same repose rule as L1/L2 (mouth 10.0mm; L2 8.8).
Test: fill from the top to the brim, tap/shake it, check nothing runs out of
either port and that seed sits within finger/beak reach of the opening.
"""
import trimesh, numpy as np
from manifold3d import Manifold, Mesh as MMesh, CrossSection
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

Z0, Z1, FLOOR = 62.0, 116.0, 2.0
m = trimesh.load("solid_body_L7_hang.stl")
M = Manifold(MMesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))
piece = M ^ Manifold.cube([200, 200, Z1 - Z0]).translate([-100, -100, Z0])
polys = [Polygon(p).buffer(0) for p in M.slice(Z0 + 0.01).to_polygons() if len(p) > 2]
outer = orient(Polygon(max(polys, key=lambda p: p.area).exterior).buffer(-0.05), 1.0)
slab = Manifold.extrude(CrossSection([np.array(outer.exterior.coords)[:-1]]), FLOOR).translate([0, 0, Z0])
assert slab.volume() > 500, "floor slab empty"
piece = (piece + slab).translate([0, 0, -Z0])
parts = sorted(piece.decompose(), key=lambda c: -c.volume())
print("dropping", len(parts) - 1, "debris bits", [round(p.volume(), 2) for p in parts[1:]])
piece = parts[0]
# seal check: plug both L3 apertures + a lid on the open top -> the cavity must be a separate void
box = lambda x0, x1, y0, y1, z0, z1: Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
plugs = (box(-10.56, 8.44, -18.43, -15.93, 88.0 - Z0, 106.7 - Z0) + box(-10.56, 8.44, 15.93, 18.43, 88.0 - Z0, 106.7 - Z0)
         + box(-30, 30, -30, 30, Z1 - Z0 - 0.5, Z1 - Z0 + 2))
air = box(-60, 60, -60, 60, -1, Z1 - Z0 + 3) - (piece + plugs)
voids = sorted([c.volume() for c in air.decompose()], reverse=True)
assert len(voids) >= 2 and voids[1] > 10000, f"test piece leaks: {voids[:3]}"
o = piece.to_mesh()
t = trimesh.Trimesh(np.asarray(o.vert_properties)[:, :3], np.asarray(o.tri_verts))
t.export("test_ports_L7.stl")
b = t.bounds
print(f"test_ports_L7.stl: {piece.volume() / 1000:.1f}cm3 plastic, holds {voids[1] / 1000:.0f}ml, "
      f"{b[1][0] - b[0][0]:.0f} x {b[1][1] - b[0][1]:.0f} x {b[1][2] - b[0][2]:.0f}mm, sealed apart from ports + top")
