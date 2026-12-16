"""Interior CEILING scan (v2): plug every intended opening (as seal_test.py),
take the sealed cavity's own skin shell, and find downward faces flatter than
the slicer's support threshold (30° from horizontal, Bambu default). For each,
measure its OVERHANG WIDTH = horizontal distance to the body's material 0.15mm
below it (exact manifold slice). Staircase-chamfer steps are 0.8mm ledges by
design; anything wider than MAXW overhangs enough to grow a support tree
inside the sealed cavity. Plug surfaces are excluded.
    FILE=solid_body_6scoop.stl MAXW=1.0 [THR=45] python3 check_ceilings.py"""
import os, numpy as np, trimesh
from shapely.geometry import Polygon, Point
from manifold3d import Manifold, Mesh as MMesh
os.chdir(os.path.dirname(os.path.abspath(__file__)))
FILE = os.environ.get("FILE", "solid_body_6scoop.stl")
MAXW = float(os.environ.get("MAXW", "1.0"))
THR = float(os.environ.get("THR", "30"))   # support threshold, deg from horizontal
to_man = lambda m: Manifold(MMesh(vert_properties=np.asarray(m.vertices, np.float32),
                                  tri_verts=np.asarray(m.faces, np.uint32)))
def to_tri(man):
    o = man.to_mesh()
    return trimesh.Trimesh(np.asarray(o.vert_properties)[:, :3], np.asarray(o.tri_verts), process=True)
B = [(12.96, 15.46, -8, 8, 43.0, 61.5), (-17.59, -15.09, -8, 8, 43.0, 61.5),          # L2
     (-11.5, 11.5, -24.64, -22.14, 20.0, 43.5), (-11.5, 11.5, 22.14, 24.64, 20.0, 43.5),  # L1
     (-10.56, 8.44, -18.43, -15.93, 88.0, 106.7), (-10.56, 8.44, 15.93, 18.43, 88.0, 106.7),  # L3
     (-8.4, -4.1, -24.5, -18.0, 0.2, 8.9), (-27.0, -19.2, -1.7, 1.7, 0.2, 8.9)]      # doors
box = lambda b: Manifold.cube([b[1] - b[0], b[3] - b[2], b[5] - b[4]]).translate([b[0], b[2], b[4]])
plugs = Manifold.cylinder(12.0, 11.0, 11.0, 128).translate([-1.06, 0.0, 141.0])
for b in B:
    plugs = plugs + box(b)
body = trimesh.load(FILE)
bman = to_man(body)
sealed = to_tri(bman + plugs)
shells = sorted(sealed.split(only_watertight=False), key=lambda c: -len(c.faces))
cav = [s for s in shells[1:] if len(s.faces) > 200 and s.volume < -50000]
assert cav, "no sealed cavity shell (leak?)"
cav = cav[0]
c, n, a = cav.triangles_center, cav.face_normals, cav.area_faces
on_plug = np.zeros(len(c), bool)
for b in B:
    lo, hi = np.array(b[0::2]) - 0.05, np.array(b[1::2]) + 0.05
    on_plug |= np.all((c >= lo) & (c <= hi), axis=1)
on_plug |= (np.hypot(c[:, 0] + 1.06, c[:, 1]) < 11.05) & (c[:, 2] > 140.95)
sel = np.where((n[:, 2] < -np.cos(np.radians(THR))) & ~on_plug)[0]
print(f"{FILE}: cavity skin {len(cav.faces)} faces, {abs(cav.volume)/1000:.1f}ml; "
      f"{a[sel].sum():.1f}mm² of ceiling flatter than {THR:.0f}° in {len(sel)} faces")

_cache = {}
def material(z):
    k = round(z, 2)
    if k not in _cache:
        reg = None
        for loop in bman.slice(k).to_polygons():
            p = Polygon(loop).buffer(0)
            reg = p if reg is None else reg.symmetric_difference(p)
        _cache[k] = reg
    return _cache[k]

# sample each face at its centroid + its 3 vertex-centroid midpoints (long thin
# staircase triangles have their centroid over the ledge, which is what matters)
width = np.zeros(len(sel))
tri = cav.triangles[sel]
for j, (f, t) in enumerate(zip(sel, tri)):
    reg = material(c[f, 2] - 0.15)
    pts = [c[f]] + [(c[f] + v) / 2 for v in t]
    width[j] = max(reg.distance(Point(p[0], p[1])) for p in pts) if reg is not None else 99
bad = width > MAXW
print(f"  overhang width <= {MAXW}mm (staircase steps, small corners): {a[sel][~bad].sum():7.1f}mm²")
print(f"  overhang width  > {MAXW}mm (would need support):          {a[sel][bad].sum():7.1f}mm²")
if bad.any():
    cs, aa, ww = c[sel][bad], a[sel][bad], width[bad]
    cell = np.floor(cs / 3.0).astype(int)
    keys = {tuple(k): i for i, k in enumerate(np.unique(cell, axis=0))}
    lab = np.array([keys[tuple(k)] for k in cell])
    parent = list(range(len(keys)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for k, i in keys.items():
        for d in np.ndindex(3, 3, 3):
            jj = keys.get((k[0] + d[0] - 1, k[1] + d[1] - 1, k[2] + d[2] - 1))
            if jj is not None:
                parent[find(i)] = find(jj)
    root = np.array([find(l) for l in lab])
    for r in sorted(set(root), key=lambda r: -aa[root == r].sum())[:16]:
        m = root == r
        lo, hi = cs[m].min(0), cs[m].max(0)
        print(f"    {aa[m].sum():7.2f}mm²  max overhang {ww[m].max():5.2f}mm  x[{lo[0]:6.1f},{hi[0]:6.1f}] "
              f"y[{lo[1]:6.1f},{hi[1]:6.1f}] z[{lo[2]:6.2f},{hi[2]:6.2f}]")
