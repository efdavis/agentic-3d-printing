"""Topological seal test (run: ONLY=6scoop BREACH=0 python3 check_seal.py): plug every INTENDED opening, then the cavity's skin
must be a surface shell separate from the outer skin. Any leak joins them.

Intended openings: fill throat (cap seats there), the six scoop port mouths
(L2 sides, L1 + L3 front/back), and the two entrance doors (open-door
drainage). Also reports cavity volume lying outside the building (BREACH=1).
"""
import os
import numpy as np
import trimesh
from manifold3d import Manifold, Mesh as MMesh

os.chdir(os.path.dirname(os.path.abspath(__file__)))
to_man = lambda m: Manifold(MMesh(vert_properties=np.asarray(m.vertices, np.float32),
                                  tri_verts=np.asarray(m.faces, np.uint32)))


def to_tri(man):
    o = man.to_mesh()
    return trimesh.Trimesh(np.asarray(o.vert_properties)[:, :3], np.asarray(o.tri_verts), process=True)


box = lambda x0, x1, y0, y1, z0, z1: Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
throat = Manifold.cylinder(12.0, 11.0, 11.0, 128).translate([-1.06, 0.0, 141.0])     # z141-153
l2 = box(12.96, 15.46, -8, 8, 43.0, 61.5) + box(-17.59, -15.09, -8, 8, 43.0, 61.5)
l1 = box(-11.5, 11.5, -24.64, -22.14, 20.0, 43.5) + box(-11.5, 11.5, 22.14, 24.64, 20.0, 43.5)
l3 = box(-10.56, 8.44, -18.43, -15.93, 88.0, 106.7) + box(-10.56, 8.44, 15.93, 18.43, 88.0, 106.7)
doors = box(-8.4, -4.1, -24.5, -18.0, 0.2, 8.9) + box(-27.0, -19.2, -1.7, 1.7, 0.2, 8.9)

targets = [("solid_body.stl", throat + doors, "throat + doors")]
for fn, plugs, what in [("solid_body_L2scoop.stl", throat + l2 + doors, "throat + L2 + doors"),
                        ("solid_body_6scoop.stl", throat + l2 + l1 + l3 + doors,
                         "throat + all 6 ports + doors")]:
    if os.path.exists(fn):
        targets.append((fn, plugs, what))
only = os.environ.get("ONLY")
for name, plugs, what in targets:
    if only and only not in name:
        continue
    sealed = to_tri(to_man(trimesh.load(name)) + plugs)
    shells = sorted(sealed.split(only_watertight=False), key=lambda c: -len(c.faces))
    big = [s for s in shells if len(s.faces) > 200]
    vols = [round(s.volume / 1000, 1) for s in big[:4]]
    ok = len(big) >= 2 and big[1].volume < -50000      # an inward-facing void shell >= 50ml
    print(f"{name} [{what} plugged]: significant shells {len(big)} faces "
          f"{[len(s.faces) for s in big[:4]]} signed ml {vols} -> "
          f"{'SEALED' if ok else 'LEAK'}", flush=True)

if os.environ.get("BREACH", "1") == "1":
    src = open("phase_solid_split.py").read()
    ns = {"__name__": "breach"}
    exec(src.split("hollow = D(solid, cavity)")[0], ns)
    br = ns["D"](ns["cavity"], ns["solid"])
    pieces = [p for p in br.split(only_watertight=False)
              if abs(p.volume) > 1e-3 and p.bounds[1][2] < 152.25]      # ignore above the seam
    print(f"[breach] cavity outside the building, below the seam: {len(pieces)} pieces")
    for p in sorted(pieces, key=lambda b: -abs(b.volume)):
        lo, hi = p.bounds
        print(f"  {abs(p.volume):8.3f}mm3  x[{lo[0]:6.2f},{hi[0]:6.2f}] y[{lo[1]:6.2f},{hi[1]:6.2f}] "
              f"z[{lo[2]:6.2f},{hi[2]:6.2f}]")
