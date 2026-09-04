"""Phase 0.5 acceptance gate.

    python3 phase0_5_validate.py

HARD GATE (per PLAN.md): facade must be watertight with body_count == 1.
Windows overlay: every shell watertight (many separate window plates expected).
"""
import sys
import trimesh

ok = True

f = trimesh.load("canonical_facade.stl")
bodies = f.split(only_watertight=False)
big = [b for b in bodies if len(b.faces) > 50]
print(f"facade: {len(f.faces)} faces, watertight={f.is_watertight}, "
      f"bodies={len(bodies)} (>{50}f: {len(big)})")
print(f"  bounds: {f.bounds.round(1).tolist()}")
if not f.is_watertight or len(bodies) != 1:
    ok = False
    print("  FAIL: facade must be a single watertight body")

w = trimesh.load("canonical_windows.stl")
wb = w.split(only_watertight=False)
leaky = [b for b in wb if not b.is_watertight]
tiny = [b for b in wb if b.bounding_box.extents.min() < 0.5]
print(f"windows: {len(w.faces)} faces, shells={len(wb)}, "
      f"non-watertight={len(leaky)}, sub-0.5mm-thin={len(tiny)}")
print(f"  bounds: {w.bounds.round(1).tolist()}")
if leaky:
    ok = False
    print("  FAIL: all window shells must be watertight")

print("GATE:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
