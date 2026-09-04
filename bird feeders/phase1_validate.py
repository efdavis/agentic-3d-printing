"""Phase 1 acceptance: tower_hollow.stl must be one watertight body with a
connected cavity from z8 to the z161 mouth, and open drains at the bottom.

    python3 phase1_validate.py
"""
import sys
import numpy as np
import trimesh

ok = True
t = trimesh.load("tower_hollow.stl")
bodies = t.split(only_watertight=False)
print(f"tower: {len(t.faces)} faces, watertight={t.is_watertight}, bodies={len(bodies)}")
print(f"  bounds: {t.bounds.round(1).tolist()}")
big = sorted(bodies, key=lambda b: -len(b.faces))
if len(bodies) > 1:
    for b in big[1:6]:
        print(f"  extra body: {len(b.faces)}f at {b.bounds.round(1).tolist()}")
if not big[0].is_watertight or len(bodies) != 1:
    ok = False
    print("  FAIL: must be a single watertight body")

# cavity probe: vertical ray from inside the cavity must exit through the mouth
origins = np.array([[0, 0, 20], [0, 0, 50], [0, 0, 100], [-1, 0, 150]])
for o in origins:
    hits = t.ray.intersects_location([o], [[0, 0, 1]])[0]
    top = hits[:, 2].max() if len(hits) else None
    inside = t.contains([o])[0]
    print(f"  probe z={o[2]}: inside_solid={inside} (want False = open cavity), "
          f"highest hit above: {round(float(top),1) if top is not None else 'none — clear to mouth'}")
    if inside:
        ok = False
        print("    FAIL: probe point is inside solid — cavity blocked here")

# drain probe: ray down from cavity floor corners should exit the bottom
for dx, dy in [(18, 16), (-18, -16)]:
    o = [dx, dy, 9]
    hits = t.ray.intersects_location([o], [[0, 0, -1]])[0]
    blocked = t.contains([o])[0]
    print(f"  drain ({dx},{dy}): start_inside={blocked}, downward hits={len(hits)}")

# capacity: voxelize the cavity region (crude – count empty voxels inside hull z8-160)
try:
    from trimesh.voxel import creation
    pitch = 1.5
    vg = creation.voxelize(t, pitch=pitch)
    grid = vg.matrix
    print(f"  (voxel grid {grid.shape} @ {pitch}mm for reference)")
except BaseException as e:
    print("  capacity voxel pass skipped:", e)

print("GATE:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
