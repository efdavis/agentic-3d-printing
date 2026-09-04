"""Phase 0.5 cleanup: drop debris bodies + trim windows above the mast cut.

    python3 phase0_5_cleanup.py

Rewrites canonical_facade.stl (largest body only) and canonical_windows.stl
(shells fully below Z_TRIM). Then re-run phase0_5_validate.py.
"""
import trimesh

Z_TRIM = 206.0  # windows shells must stay below the facade's crown top (208.5)

f = trimesh.load("canonical_facade.stl")
bodies = sorted(f.split(only_watertight=False), key=lambda b: -len(b.faces))
main = bodies[0]
dropped = sum(len(b.faces) for b in bodies[1:])
print(f"facade: keeping {len(main.faces)} faces, dropping {len(bodies)-1} debris bodies ({dropped} faces)")
main.export("canonical_facade.stl")

w = trimesh.load("canonical_windows.stl")
shells = w.split(only_watertight=False)
keep, cut = [], []
for s in shells:
    (cut if s.bounds[1][2] > Z_TRIM else keep).append(s)
print(f"windows: keeping {len(keep)} shells, dropping {len(cut)} above z={Z_TRIM} "
      f"(z-tops: {[round(s.bounds[1][2],1) for s in cut]})")
out = trimesh.util.concatenate(keep)
out.export("canonical_windows.stl")
print("done")
