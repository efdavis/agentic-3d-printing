"""Phase 3 (rev 7, minimal): 6 clean ports wrapped around the building,
one per face per level, thin eyebrow visors, glue-in dowel perches.

    python3 phase3_ports.py

Inputs:  tower_base.stl, tower_mid.stl (Phase 2 state — restore from
         frozen/phase2/ before re-running, the script cuts in place)
Outputs: tower_base.stl, tower_mid.stl (updated), peg.stl (print 6, flat)

Port map (rev 7 — user-specified, keeps the building's look):
  base  z26 : front (−Y) and back (+Y), Ø19, centered x=0
  mid   z100: sides (+X and −X), Ø16, centered y=0
  mid   z122: front (−Y) and back (+Y), Ø14, centered x=-1.1
Dressing per port: nothing but the opening + one thin visor ledge above
(2.5mm protrusion, 1.4mm thick) + a Ø7.4 glue socket with internal boss
5.5mm below the opening, angled 10° up. Peg: Ø7 x 47 (12 in socket).
"""
import numpy as np
import trimesh
from trimesh import boolean, creation, transformations as tf

ENG = dict(engine="manifold")


def U(m):
    return boolean.union(m, **ENG)


def D(a, b):
    return boolean.difference([a, b], **ENG)


def keep_main(m):
    """Drop sub-millimetre debris bodies left by bores clipping mullion edges."""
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


def rod(r, length, center, axis, tilt_deg=0.0, sections=64):
    """Cylinder along `axis` ('x'|'y'), optionally tilted up by tilt_deg
    (rotation about the horizontal axis perpendicular to it)."""
    c = creation.cylinder(radius=r, height=length, sections=sections)
    if axis == "y":
        c.apply_transform(tf.rotation_matrix(np.pi / 2, (1, 0, 0)))
        if tilt_deg:
            c.apply_transform(tf.rotation_matrix(np.radians(tilt_deg), (1, 0, 0)))
    else:
        c.apply_transform(tf.rotation_matrix(np.pi / 2, (0, 1, 0)))
        if tilt_deg:
            c.apply_transform(tf.rotation_matrix(np.radians(tilt_deg), (0, 1, 0)))
    c.apply_translation(center)
    return c


def port(face, wall, c1, cz, r_port):
    """One minimal port on a face. face in {'-y','+y','+x','-x'};
    wall = outer wall coordinate; c1 = the in-face horizontal center.
    Returns (adds, cuts): visor + socket boss / bore + socket hole."""
    sgn = -1 if face in ("-y", "-x") else 1
    vis_w, vis_p, vis_t = 2 * r_port + 4, 2.5, 1.4
    peg_z = cz - r_port - 5.5
    tilt = 10 * (1 if sgn < 0 else -1)   # sockets angle the peg tip UP

    if face in ("-y", "+y"):
        bore = rod(r_port, 12, (c1, wall - sgn * 2.5, cz), "y")
        visor = box(c1 - vis_w / 2, c1 + vis_w / 2,
                    wall + sgn * vis_p, wall - sgn * 2,
                    cz + r_port + 1.5, cz + r_port + 1.5 + vis_t)
        boss = rod(5.2, 13, (c1, wall - sgn * 6.0, peg_z), "y", tilt)
        sock = rod(3.7, 26, (c1, wall - sgn * 1.0, peg_z), "y", tilt)
    else:
        bore = rod(r_port, 12, (wall - sgn * 2.5, c1, cz), "x")
        visor = box(wall + sgn * vis_p, wall - sgn * 2,
                    c1 - vis_w / 2, c1 + vis_w / 2,
                    cz + r_port + 1.5, cz + r_port + 1.5 + vis_t)
        boss = rod(5.2, 13, (wall - sgn * 6.0, c1, peg_z), "x", tilt)
        sock = rod(3.7, 26, (wall - sgn * 1.0, c1, peg_z), "x", tilt)
    return [visor, boss], [bore, sock]


# ---------------- base: front + back Ø19 at z26 ----------------
print("base ports ...")
base = trimesh.load("tower_base.stl")
adds, cuts = [], []
for face, wall in [("-y", -23.1), ("+y", 23.1)]:
    a, c = port(face, wall, 0.0, 26.0, 9.5)
    adds += a
    cuts += c
base = U([base] + adds)
base = keep_main(D(base, U(cuts)))
base.export("tower_base.stl")
print("  base:", len(base.faces), "faces, watertight:", base.is_watertight)

# ---------------- mid: sides Ø16 z100, front/back Ø14 z122 ----------------
print("mid ports ...")
mid = trimesh.load("tower_mid.stl")
adds, cuts = [], []
for face, wall in [("+x", 10.0), ("-x", -12.2)]:
    a, c = port(face, wall, 0.0, 100.0, 8.0)
    adds += a
    cuts += c
for face, wall in [("-y", -12.8), ("+y", 12.8)]:
    a, c = port(face, wall, -1.1, 122.0, 7.0)
    adds += a
    cuts += c
mid = U([mid] + adds)
mid = keep_main(D(mid, U(cuts)))
mid.export("tower_mid.stl")
print("  mid:", len(mid.faces), "faces, watertight:", mid.is_watertight)

# ---------------- peg (print 6, lying flat) ----------------
peg = creation.cylinder(radius=3.5, height=47, sections=64)
peg.export("peg.stl")
print("peg.stl written: Ø7 x 47 — print SIX, lying flat")

# ---------------- asserts ----------------
peg_reach = 12.2 + 35 * np.cos(np.radians(10))
print(f"side peg tip reach from centerline: {peg_reach:.1f}mm "
      f"(railing half-gap 70 → margin {70 - peg_reach:.1f}mm)")
assert peg_reach < 60
for name, m in [("base", base), ("mid", mid)]:
    assert m.is_watertight and len(m.split(only_watertight=False)) == 1, name
print("done")
