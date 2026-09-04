"""ONE sample feed port on the solid-facade body, for the user gate.

    python3 phase_port_sample.py   (run AFTER phase_solid_split.py)

Input:  solid_body.stl (untouched)
Output: solid_body_sampleport.stl (copy with one port, front shaft face)
        sampleport2_preview.stl   (same + peg dowel inserted)

Sample rev 4 (user gate feedback): INTEGRAL peg — printed as part of the
building, "just coming out of the wall": no socket, no glue dowel, no
opening of any kind under the peg, and nothing protruding into the hollow
interior. Peg O7, horizontal like the reference feeder photo, ~35mm
exposed, root embedded 2mm into the wall (ends before the cavity at
y=-20.4). Port unchanged: O18 through-hole at z30, front (-Y).
NOTE: a horizontal printed peg needs a dab of slicer support when the
body prints upright.
"""
import numpy as np
import trimesh
from trimesh import boolean, creation, transformations as tf

ENG = dict(engine="manifold")
CX = 0.0              # base-block face center
WALL = -23.1          # outer wall y ( -Y face, tier 1 )
PORT_Z, PORT_R = 30.0, 9.0
PEG_Z = 6.0           # ~15mm below the hole's bottom edge (2026-09-01: user
                      # moved all pegs 4mm down for more bird breathing room)
TILT = 7.0


def D(a, b):
    return boolean.difference([a, b], **ENG)


def U(m):
    return boolean.union(m, **ENG)


def keep_main(m):
    bodies = sorted(m.split(only_watertight=False), key=lambda b: -len(b.faces))
    if len(bodies) > 1:
        print(f"  dropping {len(bodies)-1} debris bodies")
    return bodies[0]


def yrod(r, length, center, tilt_deg=0.0, sections=64):
    c = creation.cylinder(radius=r, height=length, sections=sections)
    c.apply_transform(tf.rotation_matrix(np.pi / 2, (1, 0, 0)))
    if tilt_deg:
        c.apply_transform(tf.rotation_matrix(np.radians(tilt_deg), (1, 0, 0)))
    c.apply_translation(center)
    return c


body = trimesh.load("solid_body.stl")
print("body:", len(body.faces), "faces")

# bore ends at y=-13: open into the seed well at the port's lower half,
# blind against the visor above z~31 (no direct path from the seed column).
# Teardrop top (45-deg pointed arch): the round hole's ceiling grew
# interior supports in the slicer; an arched top is self-supporting.
bore_cyl = yrod(PORT_R, 14, (CX, -20.0, PORT_Z))
tri = trimesh.creation.extrude_polygon(
    __import__("shapely.geometry", fromlist=["Polygon"]).Polygon(
        [(CX - 6.4, PORT_Z + 6.3), (CX + 6.4, PORT_Z + 6.3),
         (CX, PORT_Z + 12.75)]), 14.0)
tri.apply_transform(np.array([[1., 0., 0., 0.],
                              [0., 0., 1., -27.0],
                              [0., 1., 0., 0.],
                              [0., 0., 0., 1.]]))
if tri.volume < 0:      # axis-swap transform mirrors the mesh inside-out
    tri.invert()
bore = U([bore_cyl, tri])

# integral peg, 12 deg UP-tilt (user: "slightly upright" for printing);
# root at the wall z10, tip rises to z~17.7 — still under the hole (z21)
t = np.radians(12)
peg_c = (CX, -21.0 - 18.5 * np.cos(t), PEG_Z + 18.5 * np.sin(t))
peg = yrod(3.5, 37.0, peg_c, -12.0)

# interior hood: LEANING VISOR (v2 — the v1 ramp channeled seed INTO the
# hole; caught on the section render). Thick shield over the port's upper
# half, feed gap at the bottom: seed reaches the well behind the hole's
# lower half only from below (8mm root gap + around the 30mm-wide sides),
# at its angle of repose — no column pressure, no spill. Support-free:
# 45-deg chamfered root from the wall at z16, main face leans just 10 deg
# from vertical, shed-roof top so falling seed slides off into the cavity.
from shapely.geometry import Polygon as ShpPoly
# root chamfer steepened past 45 deg so the slicer doesn't support it;
# apex raised to keep the teardrop's arch blind against the visor
visor_poly = ShpPoly([(-21.4, 16.0), (-14.4, 25.0),
                      (-11.4, 44.0), (-21.4, 50.0)])
wedge = trimesh.creation.extrude_polygon(visor_poly, 30.0)
M = np.array([[0., 0., 1., CX - 15.0],
              [1., 0., 0., 0.],
              [0., 1., 0., 0.],
              [0., 0., 0., 1.]])
wedge.apply_transform(M)

# mirror the whole port assembly onto the back (+Y) face — the base
# block is symmetric in y (walls at ±23.1, cavity ±20.4, port at x=0)
def ymirror(m):
    m2 = m.copy()
    m2.apply_transform(np.diag([1.0, -1.0, 1.0, 1.0]))
    if m2.volume < 0:      # invert only if the mirror left it inside-out
        m2.invert()
    return m2

# ---- level-2 side ports (rev 2 after probing): the side faces' centers
# are RECESSED into the big vertical channel (outer face x=+12.9/-12.16,
# wall ~2.9 thick, flat width only ~16mm between the wings) — the first
# attempt anchored the visor to the wrong wall and blew through the
# facade. O14 teardrop on the channel face: bottom lip z43.75 = 1mm above
# the level-1 teardrop tips (user rule); peg 11mm below on the same face;
# visor slimmed (20 wide, shallow) so the two facing visors leave seed
# paths through the middle and sides of the narrow upper cavity.
# Local frame = -Y convention, wall_out -12.9, cavity wall -9.97.
S_PORT_Z, S_PORT_R = 50.75, 7.0       # circle z43.75-57.75, apex z60.65
# bore end at y=-3.55 (was -3.1): the visor face slopes only 2mm over 13.75mm
# of height here, so the visible hood line is hyper-sensitive to bore depth —
# 0.45mm shallower moves it from 93% up the circle to ~68%, matching L1's 72%
# (user 2026-09-01: middle hood line sat much higher than the others)
s_bore_cyl = yrod(S_PORT_R, 16.45, (0.0, -11.775, S_PORT_Z))
s_tri = trimesh.creation.extrude_polygon(
    ShpPoly([(-4.95, 55.70), (4.95, 55.70), (0.0, 60.65)]), 16.45)
s_tri.apply_transform(np.array([[1., 0., 0., 0.],
                                [0., 0., 1., -20.0],
                                [0., 1., 0., 0.],
                                [0., 0., 0., 1.]]))
if s_tri.volume < 0:
    s_tri.invert()
s_bore = U([s_bore_cyl, s_tri])

s_visor = trimesh.creation.extrude_polygon(
    ShpPoly([(-11.0, 38.75), (-4.5, 46.75), (-2.5, 60.5), (-11.0, 64.5)]),
    20.0)
s_visor.apply_transform(np.array([[0., 0., 1., -10.0],
                                  [1., 0., 0., 0.],
                                  [0., 1., 0., 0.],
                                  [0., 0., 0., 1.]]))

s_peg_z = 28.75                       # 15mm below the side hole's bottom lip
                                      # (2026-09-01: pegs 4mm down; the later
                                      # "middle looks less lower" note was about
                                      # the HOOD LINE, not the peg — reverted)
s_peg_c = (0.0, -10.9 - 18.5 * np.cos(t), s_peg_z + 18.5 * np.sin(t))
s_peg = yrod(3.5, 37.0, s_peg_c, -12.0)


def rz(m, deg):
    m2 = m.copy()
    m2.apply_transform(tf.rotation_matrix(np.radians(deg), (0, 0, 1)))
    return m2


# ---- level-3 ports (user 2026-09-01): front/back of the skinny shaft.
# Shaft walls y=+/-12.79, cavity +/-10.1, face center x=-1.06 (shaft is
# off-center). O14 teardrop: circle z97-111, apex z113.9; peg axis z86,
# 2mm above the z84 setback so its root lands on the shaft face (the z90
# band molding sits between peg and port like a string course). Facing
# visors slimmed: tips leave a 7.2mm front-back gap + root gaps for flow.
SX = -1.06
# rev 2 (user, with screenshots): dropped ~8mm — port circle z89-103 near
# the shaft's base, peg on the WIDER transition block below (axis z78,
# root face ~y-15.6, embedded 2.5mm through the arch relief), same 11mm gap
u_bore_cyl = yrod(7.0, 15.5, (SX, -12.25, 96.0))
u_tri = trimesh.creation.extrude_polygon(
    ShpPoly([(SX - 4.95, 100.95), (SX + 4.95, 100.95), (SX, 105.9)]), 15.5)
u_tri.apply_transform(np.array([[1., 0., 0., 0.],
                                [0., 0., 1., -20.0],
                                [0., 1., 0., 0.],
                                [0., 0., 0., 1.]]))
if u_tri.volume < 0:
    u_tri.invert()
u_bore = U([u_bore_cyl, u_tri])

u_visor = trimesh.creation.extrude_polygon(
    ShpPoly([(-11.1, 84.0), (-5.6, 91.5), (-3.6, 103.5), (-11.1, 108.0)]),
    14.0)
u_visor.apply_transform(np.array([[0., 0., 1., SX - 7.0],
                                  [1., 0., 0., 0.],
                                  [0., 1., 0., 0.],
                                  [0., 0., 0., 1.]]))

# 2026-09-01 "pegs 4mm down": the old root (z75.5) cleared the z71.7 ledge
# by only 0.3mm — 4mm lower is impossible on the block face. Re-rooted on the
# WIDER tier-3 face below the ledge (outer y≈-17.05, root embedded 2.55mm,
# root circle z64.5-71.5 fits the z62-71.7 band): peg axis z68 → port-to-peg
# gap grows 13.5 → 21mm. Flagged at gate: more than the requested 4.
u_peg_c = (SX, -14.5 - 18.5 * np.cos(t), 68.0 + 18.5 * np.sin(t))
u_peg = yrod(3.5, 37.0, u_peg_c, -12.0)

# ---- open doors as drainage (user 2026-09-01): the building has TWO street
# doors — front (−Y, arch x−8..−4.5) and left (−X, narrow arch y±1.5), both
# z~1-8.6, already recessed to within ~0.3mm of the seed cavity. Cutting them
# open (inset 0.1-0.15 inside the relief outline) gives each doorway a dark
# alcove below the cavity floor (z8.0) and a ~0.45mm weep slot where the arch
# top (to z8.45) overlaps the floor — water drains out the doors at floor
# level, sunflower seed (min dim ~5mm) cannot pass. No bottom holes.
door_front_poly = ShpPoly([(-8.1, 0.5), (-4.4, 0.5), (-4.4, 6.3),
                           (-4.9, 8.0), (-6.25, 8.45), (-7.6, 8.0),
                           (-8.1, 6.3)])
door_front = trimesh.creation.extrude_polygon(door_front_poly, 5.5)
door_front.apply_transform(np.array([[1., 0., 0., 0.],
                                     [0., 0., 1., -24.0],
                                     [0., 1., 0., 0.],
                                     [0., 0., 0., 1.]]))
if door_front.volume < 0:
    door_front.invert()

door_left_poly = ShpPoly([(-1.35, 0.5), (1.35, 0.5), (1.35, 6.5),
                          (0.9, 8.1), (0.0, 8.4), (-0.9, 8.1), (-1.35, 6.5)])
door_left = trimesh.creation.extrude_polygon(door_left_poly, 6.9)
door_left.apply_transform(np.array([[0., 0., 1., -26.5],
                                    [1., 0., 0., 0.],
                                    [0., 1., 0., 0.],
                                    [0., 0., 0., 1.]]))
if door_left.volume < 0:
    door_left.invert()

adds = [wedge, ymirror(wedge), peg, ymirror(peg),
        rz(s_visor, 90), rz(s_visor, -90), rz(s_peg, 90), rz(s_peg, -90),
        u_visor, ymirror(u_visor), u_peg, ymirror(u_peg)]
cuts = [bore, ymirror(bore), rz(s_bore, 90), rz(s_bore, -90),
        u_bore, ymirror(u_bore), door_front, door_left]
out = keep_main(D(U([body] + adds), U(cuts)))
assert out.is_watertight
out.export("solid_body_sampleport.stl")
print("solid_body_sampleport.stl:", len(out.faces), "faces, watertight",
      "— peg is integral, this STL is the complete piece")
