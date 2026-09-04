"""Phase 2 acceptance: three watertight pieces, zero assembled collisions,
open fill throat, envelope check.

    python3 phase2_validate.py
"""
import sys
import trimesh
from trimesh import boolean

ok = True
parts = {n: trimesh.load(f"{n}.stl")
         for n in ["tower_base", "tower_mid", "tower_cap"]}

for n, m in parts.items():
    bodies = len(m.split(only_watertight=False))
    lo, hi = m.bounds
    h = hi[2] - lo[2]
    print(f"{n}: {len(m.faces)}f watertight={m.is_watertight} bodies={bodies} "
          f"z[{lo[2]:.1f},{hi[2]:.1f}] h={h:.1f} xy={hi[0]-lo[0]:.1f}x{hi[1]-lo[1]:.1f}")
    if not m.is_watertight or bodies != 1:
        ok = False
        print(f"  FAIL: {n} must be a single watertight body")
    if h > 256 or (hi[0] - lo[0]) > 256 or (hi[1] - lo[1]) > 256:
        ok = False
        print(f"  FAIL: {n} exceeds P1S envelope")

# assembled collision checks (parts are modeled in place)
for a, b in [("tower_base", "tower_mid"), ("tower_mid", "tower_cap"),
             ("tower_base", "tower_cap")]:
    inter = boolean.intersection([parts[a], parts[b]], engine="manifold")
    v = 0.0 if inter.is_empty else abs(inter.volume)
    print(f"collision {a} ∩ {b}: {v:.2f} mm3")
    if v > 1.0:
        ok = False
        print("  FAIL: assembled parts overlap")

# throat: with cap removed, a ray dropped into the neck must reach the base plate bore
probe = [-1.1, 0, 200]
assembled = boolean.union([parts["tower_base"], parts["tower_mid"]], engine="manifold")
hits = assembled.ray.intersects_location([probe], [[0, 0, -1]])[0]
zs = sorted(h[2] for h in hits)
print(f"fill-path ray from z200 down at neck axis: first hit z={zs[-1]:.1f} "
      f"(want ≤45.5 = falls through neck+shaft to the base plate zone)")
if zs and zs[-1] > 46:
    ok = False
    print("  FAIL: throat blocked")

for n in ["bayonet_coupon", "thread_coupon"]:
    c = trimesh.load(f"{n}.stl")
    print(f"{n}: {len(c.faces)}f watertight={c.is_watertight} "
          f"size={[round(v,1) for v in (c.bounds[1]-c.bounds[0])]}")
    if not c.is_watertight:
        ok = False

print("GATE:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
