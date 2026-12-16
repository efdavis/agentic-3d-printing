"""Gates for solid_body_L7.stl (level 7 bigger seed mouths). Run after phase_port_scoop_L7.py.
    FILE=solid_body_L7.stl python3 gates_L7.py
Memory-lean: every ray test runs on a manifold3d crop (full-mesh trimesh rays OOM)."""
import os, json, numpy as np, trimesh
from manifold3d import Manifold, Mesh as MMesh
os.chdir(os.path.dirname(os.path.abspath(__file__)))
FILE = os.environ.get("FILE", "solid_body_L7.stl")
J = json.load(open(os.environ.get("PORTS", "ports_L7.json")))
to_man = lambda m: Manifold(MMesh(vert_properties=np.asarray(m.vertices, np.float32),
                                  tri_verts=np.asarray(m.faces, np.uint32)))
def to_tri(man):
    o = man.to_mesh()
    return trimesh.Trimesh(np.asarray(o.vert_properties)[:, :3], np.asarray(o.tri_verts), process=True)
cube = lambda lo, hi: Manifold.cube([hi[i] - lo[i] for i in range(3)]).translate(lo)
OUT = to_man(trimesh.load(FILE))

if os.environ.get("SKIP1") != "1":
  print("--- GATE 1: pour test (vertical rays from the throat, z140) ---", flush=True)
  crop = to_tri(OUT ^ cube([-10.6, -9.6, 6.0], [8.8, 9.6, 141.0]))
  pts = np.array([(gx, gy, 140.5) for gx in np.arange(-10.0, 8.2, 0.7) for gy in np.arange(-8.9, 9.0, 0.7)
  if (gx + 1.1) ** 2 + gy ** 2 <= 8.8 ** 2])
  loc, ridx, _ = crop.ray.intersects_location(pts, np.tile((0., 0., -1.), (len(pts), 1)), multiple_hits=False)
  fz = np.full(len(pts), 999.0); fz[ridx] = loc[:, 2]
  frac = float(((fz < 15.0)).mean())
  print(f"  {len(pts)} rays, {frac:.0%} reach the floor (level 6: 85%)")
  tips = J["tips"]
  print(f"  L2 clear channel {tips[0] + tips[1]:.1f}mm (spec >= 8; level 6 13.1)")
  for p in J["ports"][2::2]:
    print(f"  {p['name'].split()[0]} clear channel {2 * abs(p['tip']):.1f}mm")
  assert frac >= 0.5 and tips[0] + tips[1] >= 8.0

def box_m(p, a0, a1, half, z0, z1):
    lo, hi = [0.0, 0.0, z0], [0.0, 0.0, z1]
    lo[p["A"]], hi[p["A"]] = sorted([p["s"] * a0, p["s"] * a1])
    lo[p["L"]], hi[p["L"]] = p["lc"] - half, p["lc"] + half
    return cube(lo, hi)

G = J["spill_gate"]
print(f"\n--- GATE 2: spill test: no straight path from the column to outside that descends "
      f"outward at >= {G:.0f} deg (seed slides at 30-38) ---", flush=True)
fails = 0
for p in J["ports"]:
    ta = abs(p["tip"])
    z0, z1 = p["mouth"][0] - 4.0, p["apex"] + 8.0
    cm = to_tri((OUT ^ box_m(p, ta - 1.0, p["wout"] + 2.0, p["r"] + 5.0, z0, z1))
                + box_m(p, ta - 1.0, ta - 0.9, p["r"] + 5.0, z0, z1))
    o_, d_, el_ = [], [], []
    for a in np.arange(-p["r"], p["r"] + 0.01, 1.0):
        for zz in np.arange(p["lip"] - 1.0, p["apex"] + 0.5, 1.0):
            for el in np.arange(0.0, 61.0, 1.0):
                for az in (-30.0, 0.0, 30.0):
                    e, aa = np.radians(el), np.radians(az)
                    o, d = [0.0, 0.0, zz], [0.0, 0.0, np.sin(e)]
                    o[p["A"]] = p["s"] * (p["wout"] + 0.7); o[p["L"]] = p["lc"] + a
                    d[p["A"]] = -p["s"] * np.cos(e) * np.cos(aa); d[p["L"]] = np.cos(e) * np.sin(aa)
                    o_.append(o); d_.append(d); el_.append(el)
    o_, d_, el_ = np.array(o_), np.array(d_), np.array(el_)
    escaped = []
    for k in range(0, len(o_), 4000):
        loc, ridx, _ = cm.ray.intersects_location(o_[k:k + 4000], d_[k:k + 4000], multiple_hits=False)
        escaped.append(ridx[p["s"] * loc[:, p["A"]] < ta - 0.85] + k)
    escaped = np.concatenate(escaped)
    steep = int((el_[escaped] >= G).sum())
    mx = el_[escaped].max() if len(escaped) else 0.0
    fails += steep
    print(f"  {p['name']:9s}: {len(o_)} rays; steepest path from column to outside descends "
          f"{mx:.0f} deg -> {steep} at >= {G:.0f} deg", flush=True)
assert fails == 0, f"spill gate failed ({fails} steep escape paths)"

print("\n--- GATE 3: shelf test (shallow upward faces exposed to the pour) ---", flush=True)
ENV = to_man(trimesh.load("chrysler_solid_wide.stl"))
tot = {}
for p in J["ports"]:
    ta = abs(p["tip"])
    z_lo = max(p["cham_root"] - 2.0, 8.5); z_hi = p["roof_w"] + 3.0
    bx = box_m(p, ta - 2.0, p["win"] + 1.0, p["r"] + 4.0, z_lo - 0.5, z_hi + 31.0)
    cm = to_tri(OUT ^ bx)
    cen, nrm, areas = cm.triangles_center, cm.face_normals, cm.area_faces
    u = p["s"] * cen[:, p["A"]]
    sel = ((u > ta - 1.5) & (u < p["win"] + 0.5) & (np.abs(cen[:, p["L"]] - p["lc"]) < p["r"] + 3.5) &
           (cen[:, 2] > z_lo) & (cen[:, 2] < z_hi) & (nrm[:, 2] > np.cos(np.radians(50.0))))
    idx = np.where(sel)[0]; exposed = 0.0
    if len(idx):
        orig = cen[idx] + np.array([0.0, 0.0, 0.15])
        loc, ridx, _ = cm.ray.intersects_location(orig, np.tile((0., 0., 1.), (len(idx), 1)), multiple_hits=False)
        dist = np.full(len(idx), 1e9); dist[ridx] = loc[:, 2] - orig[ridx][:, 2]
        exp = idx[dist > 30.0]
        if len(exp):
            inside = to_tri(ENV ^ bx).contains(cen[exp] + 0.3 * nrm[exp])
            exposed = float(areas[exp][inside].sum())
    lvl = p["name"].split()[0]; tot[lvl] = tot.get(lvl, 0.0) + exposed
    print(f"  {p['name']:9s}: {exposed:.2f}mm² exposed shelf inside", flush=True)
for lvl, a in tot.items():
    assert a < 5.0, f"{lvl} shelf test failed: {a:.1f}mm²"
print("\nALL GATES PASSED")
