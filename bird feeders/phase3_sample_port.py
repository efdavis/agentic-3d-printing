"""Phase 3 (rev 8, window-grid styling): ONE SAMPLE PORT for the user gate.

    python3 phase3_sample_port.py

Input:  frozen/phase2/tower_base.stl (read-only; working STLs untouched)
Output: tower_base_sampleport.stl  (base with one port, front face)
        sampleport_preview.stl     (same + dowel peg inserted, for renders)

Styling (user-approved direction 2026-08-30): the port is an "enlarged
window" — a rectangle spanning whole bays/rows of the facade's own window
grid, every edge on an existing jamb/head line. No sills, hoods, visors,
or any added exterior geometry.

Measured grid on the -Y (front) tier-1 face (fine ray raster, 0.1mm):
  bays  : paired lights, pair spans 3.2mm, pier 1.0mm between bays,
          symmetric about x=0; 4-bay span = x -7.7 .. +7.7
  rows  : window h 1.7mm on 2.7mm pitch; head/sill lines at
          z 18.2 (sill r2) and z 35.9 (head r8)
Port  : 15.4w x 17.7h (area ~= O18.6 circle ~ the O19 spec), center z27.05
Wall  : facade outer y=-23.14, window/liner recess -22.2, cavity -20.4

Seed retention: the bottom 2.0mm of the opening keeps the rear 1.6mm of
the liner as a hidden dam (face at y=-22.0, same depth as the window
recess) — reads as recessed spandrel shadow, holds the seed bed.

Perch: same approved glue-in dowel pattern as the rev-7 map — O7.4 socket
+ internal O10.4 boss, 5.5mm below the opening (z=12.7), 10 deg up-angle.
Peg O7 x 47, 12mm in socket.
"""
import numpy as np
import trimesh
from trimesh import boolean, creation, transformations as tf

ENG = dict(engine="manifold")

# ---- grid-locked port rectangle (front face, -Y) ----
X0, X1 = -7.7, 7.7          # 4 bays, jamb to jamb
Z0, Z1 = 18.2, 35.9         # sill row2 to head row8
DAM_H = 2.0                 # hidden liner dam height above Z0
DAM_FACE_Y = -22.0          # dam face depth (window-recess plane)
Y_OUT, Y_IN = -30.0, -15.0  # through-cut extents (into cavity)
WALL_OUT = -23.14

PEG_Z = Z0 - 5.5            # socket axis height (solid band, verified)
TILT = 10.0                 # degrees up


def D(a, b):
    return boolean.difference([a, b], **ENG)


def U(m):
    return boolean.union(m, **ENG)


def keep_main(m):
    bodies = sorted(m.split(only_watertight=False), key=lambda b: -len(b.faces))
    if len(bodies) > 1:
        print(f"  dropping {len(bodies)-1} debris bodies "
              f"({sum(len(b.faces) for b in bodies[1:])} faces)")
    return bodies[0]


def box(x0, x1, y0, y1, z0, z1):
    (x0, x1), (y0, y1), (z0, z1) = sorted((x0, x1)), sorted((y0, y1)), sorted((z0, z1))
    b = creation.box(extents=(x1 - x0, y1 - y0, z1 - z0))
    b.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return b


def yrod(r, length, center, tilt_deg=0.0, sections=64):
    c = creation.cylinder(radius=r, height=length, sections=sections)
    c.apply_transform(tf.rotation_matrix(np.pi / 2, (1, 0, 0)))
    if tilt_deg:
        c.apply_transform(tf.rotation_matrix(np.radians(tilt_deg), (1, 0, 0)))
    c.apply_translation(center)
    return c


base = trimesh.load("frozen/phase2/tower_base.stl")
print("loaded frozen phase2 base:", len(base.faces), "faces")

# opening: full rect through facade+liner, but the bottom DAM_H band only
# down to the dam face — the remaining liner strip is the seed dam
cut_full = box(X0, X1, Y_OUT, Y_IN, Z0 + DAM_H, Z1)
cut_bottom = box(X0, X1, Y_OUT, DAM_FACE_Y, Z0, Z0 + DAM_H)

# perch socket (same numbers as the rev-7 approved pattern)
# boss fully inside the wall: outer end embeds in the wall's inner face
# (y=-20.4) without crossing the facade plane — no ring on the street front
boss = yrod(5.2, 13, (0.0, WALL_OUT + 7.8, PEG_Z), TILT)
sock = yrod(3.7, 26, (0.0, WALL_OUT + 1.0, PEG_Z), TILT)

base = U([base, boss])
base = keep_main(D(base, U([cut_full, cut_bottom, sock])))
assert base.is_watertight, "sample base not watertight"
assert len(base.split(only_watertight=False)) == 1
base.export("tower_base_sampleport.stl")
print("tower_base_sampleport.stl:", len(base.faces), "faces, watertight")

# ---- preview with peg inserted ----
axis = np.array([0.0, -np.cos(np.radians(TILT)), np.sin(np.radians(TILT))])
p0 = np.array([0.0, WALL_OUT + 1.0, PEG_Z])          # point on socket axis
t_face = (WALL_OUT - p0[1]) / axis[1] * (1 if axis[1] else 0)
t_face = (WALL_OUT - p0[1]) / axis[1]
peg_center = p0 + (t_face - 12 + 23.5) * axis        # 12mm in socket
peg = yrod(3.5, 47, peg_center, TILT)
preview = trimesh.util.concatenate([base, peg])
preview.export("sampleport_preview.stl")
print("sampleport_preview.stl written (base + peg)")

# sanity prints
area = (X1 - X0) * (Z1 - Z0)
print(f"opening {X1-X0:.1f} x {Z1-Z0:.1f} = {area:.0f}mm^2 "
      f"(O19 = {np.pi*9.5**2:.0f}mm^2); dam top z={Z0+DAM_H}")
