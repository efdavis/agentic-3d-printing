"""Phase 0: measure the Chrysler OBJ — per-group stats, tier ledges, scale math.

Usage:  python3 phase0_analyze.py
Writes: TIERS.md (measured tier table + scale constants)
"""
import numpy as np
import trimesh

OBJ = "13942_Chrysler_Building_V1_l1.obj"
SCALE = 250.0 / 31999.9961  # bbox-height anchor: full model span -> 250mm

scene = trimesh.load(OBJ, process=False, group_material=True)
print(f"loaded {len(scene.geometry)} material groups")

groups = {}
for name, geom in scene.geometry.items():
    lo, hi = geom.bounds * SCALE
    groups[name] = (geom, lo, hi)
    print(f"  {name:18s} faces={len(geom.faces):6d}  "
          f"x[{lo[0]:7.1f},{hi[0]:7.1f}] y[{lo[1]:7.1f},{hi[1]:7.1f}] z[{lo[2]:7.1f},{hi[2]:7.1f}]")

# ---- combined mesh, z-shifted so base = 0, scaled to mm ----
combined = trimesh.util.concatenate([g for g, _, _ in groups.values()])
combined.apply_scale(SCALE)
zmin = combined.bounds[0][2]
combined.apply_translation([0, 0, -zmin])
print(f"\ncombined: {len(combined.vertices)} verts, {len(combined.faces)} faces, "
      f"bounds {np.round(combined.bounds, 1).tolist()}")

# building-only mesh (drop sidewalk plaza for footprint truth)
bldg = trimesh.util.concatenate(
    [g for n, (g, _, _) in groups.items() if "sidewalk" not in n])
bldg.apply_scale(SCALE)
bldg.apply_translation([0, 0, -zmin])

# ---- z-band cross sections (vertex extents per 1mm band) ----
v = bldg.vertices
print("\nz-band widths (building only, 1mm bands, mm):")
print(f"{'z':>6} {'xmin':>7} {'xmax':>7} {'xw':>6} {'ymin':>7} {'ymax':>7} {'yw':>6} {'nv':>7}")
bands = []
zmax = v[:, 2].max()
for z0 in np.arange(0, zmax + 1, 1.0):
    m = (v[:, 2] >= z0) & (v[:, 2] < z0 + 1.0)
    if m.sum() == 0:
        bands.append((z0, 0, 0, 0, 0, 0))
        continue
    xs, ys = v[m, 0], v[m, 1]
    bands.append((z0, xs.min(), xs.max(), xs.max() - xs.min(),
                  ys.min(), ys.max(), ys.max() - ys.min(), m.sum()))

# print only bands where width changes by >0.8mm from previous printed band
prev = None
tier_edges = []
for b in bands:
    if len(b) < 8:
        print(f"{b[0]:6.0f}  -- empty band --")
        prev = None
        continue
    z0, xmn, xmx, xw, ymn, ymx, yw, nv = b
    if prev is None or abs(xw - prev[0]) > 0.8 or abs(yw - prev[1]) > 0.8:
        print(f"{z0:6.0f} {xmn:7.1f} {xmx:7.1f} {xw:6.1f} {ymn:7.1f} {ymx:7.1f} {yw:6.1f} {nv:7d}")
        if prev is not None and (prev[0] - xw > 1.5 or prev[1] - yw > 1.5):
            tier_edges.append((z0, xw, yw))
        prev = (xw, yw)

print("\nstep-in ledges (candidate tier boundaries):")
for z0, xw, yw in tier_edges:
    print(f"  z={z0:6.1f}  ->  {xw:.1f} x {yw:.1f}")

# ---- centering: building centroid in XY ----
cx = (bldg.bounds[0][0] + bldg.bounds[1][0]) / 2
cy = (bldg.bounds[0][1] + bldg.bounds[1][1]) / 2
print(f"\nbuilding XY center: ({cx:.2f}, {cy:.2f})  (sidewalk excluded)")

# ---- mast/needle report: topmost solid z with printable width ----
print("\ntop-of-tower detail (0.5mm bands above z=200):")
for z0 in np.arange(200, zmax + 0.5, 0.5):
    m = (v[:, 2] >= z0) & (v[:, 2] < z0 + 0.5)
    if m.sum() == 0:
        continue
    xs, ys = v[m, 0], v[m, 1]
    w = max(xs.max() - xs.min(), ys.max() - ys.min())
    if w < 8.0:
        print(f"  z={z0:6.1f}  maxw={w:5.2f}  nv={m.sum()}")
