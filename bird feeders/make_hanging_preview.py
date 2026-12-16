"""Assembly preview: tower + wire bail + 2 rail clips + O13 rail.

    python3 make_hanging_preview.py   (after phase_hanging.py + rail_clip.py)

Output: hanging_preview.stl (concatenated, render-only — NOT for print)

Bail path (this is the spec the bending template draws, coords s = x+1.06
relative to the shaft axis): tips drop into the tab holes at s=+/-13.0;
horizontal end-runs bear on the tab tops at z150.2; legs kick out to
s=+/-19 (clears the cap's 15.7mm unscrew swing radius) and rise to the
70mm apex run at z272. Hung on the rail: rail center z285, rail bottom
z278.5 -> spire tip (z250) rides 28.5mm below the rail: cap unscrews,
lifts 9mm and tilts out (+/-Y, between the bail legs) in place. Wire O2,
developed length ~342mm (cut 370, trim).
"""
import numpy as np
import trimesh
from trimesh import creation, util

CX = -1.06
RAIL_Z = 285.0
HALF = [(13.0, 143.0), (13.0, 150.2), (19.0, 150.2), (35.0, 272.0)]
PATH = HALF + [(-s, z) for s, z in reversed(HALF)]
P3 = [np.array([s + CX, 0.0, z]) for s, z in PATH]

parts = []
for a, b in zip(P3[:-1], P3[1:]):
    parts.append(creation.cylinder(radius=1.0, segment=[a, b], sections=32))
for p in P3[1:-1]:
    s = creation.icosphere(subdivisions=2, radius=1.0)
    s.apply_translation(p)
    parts.append(s)

clip = trimesh.load("rail_clip.stl")
for s in (+26.0, -26.0):
    c = clip.copy()
    c.apply_transform(np.array([[0., 0., 1., s + CX - 4.0],
                                [1., 0., 0., 0.],
                                [0., 1., 0., RAIL_Z],
                                [0., 0., 0., 1.]]))
    if c.volume < 0:
        c.invert()
    parts.append(c)

parts.append(creation.cylinder(radius=6.5, sections=64,
                               segment=[[-100, 0, RAIL_Z], [100, 0, RAIL_Z]]))

body = trimesh.load("solid_body_hanging.stl")
cap = trimesh.load("solid_cap.stl")
out = util.concatenate([body, cap] + parts)
out.export("hanging_preview.stl")
print("hanging_preview.stl:", len(out.faces), "faces (render-only)")
