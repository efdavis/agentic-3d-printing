"""LEVEL 7 cap seat (2026-12-31). Run after phase_spire_L7.py.

    python3 phase_cap_seat_L7.py [LOCK_DEG]     (rewrites solid_cap.stl in place)

Eric, on the 128% print: the cap "didn't screw in cleanly", a 1-2 mm gap stayed
open and it toggled even when it was lined up with the tower.

Cause (seat_report() on the printed STLs): the male and female threads were drawn
in phase, i.e. the male ridge sits in the MIDDLE of its groove when the cap is
square with the tower. All the clearance is then open: the cap only goes tight
17.5 deg further on, so at lined-up it can lift 0.6 mm (0.76 at 128%) and rock.
It also left just 0.2 mm (0.26) before the ridges land on the groove below, so a
little droop on the printed threads holds the cap up. The thread coupon could not
show this: its rings are round, so they were simply turned until tight.

Fix, cap only, so it fits towers that are already printed:
  * the plug is turned clockwise under the crown by LOCK_DEG, so tight = lined up.
    LOCK_DEG is how far a printed cap turns past lined-up before it locks. The ideal
    model says 17.5; every 0.05 mm of extra plastic on the thread surfaces takes off
    3 deg at 128% (3.7 at 100%), so a real pair locks at roughly 9-18. MEASURE it on
    the printed pair. The default is the middle of that range.
    The same turn moves the ridges up in their grooves, away from the flank below,
    so there is more room before droop can hold the cap up.
  * a fillet under the ledge follows the tower's flared mouth and welds plug to crown. It keeps
    the thread's own clearance (CONE_CLR), so it is never the first thing to touch.
  * the ledge touches the rim only along a RIM_W band at its outer edge; the rest is
    RELIEF higher, so support marks near the threads cannot hold the cap up.
  * a small chamfer on the plug's nose, against first-layer squish and brim burr.
"""
import sys

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold, Mesh as MMesh

SHAFT_C = (-1.06, 0.0)
SEAM, LEDGE = 152.25, 152.45      # tower rim; cap ledge (drawn 0.2 above the rim)
CORE_R, TDEPTH, BORE_CLR = 9.36, 0.8, 0.30
FADE = 1.8                        # the female thread flares open over its top 1.8 mm
LOCK_DEG = 14.0
CONE_CLR = 0.28
RIM_W, RELIEF = 2.2, 0.3
NOSE = 0.4
CUT = 0.02
HOLE_R, HOLE_TOP = 2.0, 155.75   # the plug tube's core hole


def to_man(m):
    man = Manifold(MMesh(vert_properties=np.asarray(m.vertices, np.float32),
                         tri_verts=np.asarray(m.faces, np.uint32)))
    assert man.status().name == "NoError" and not man.is_empty(), man.status()
    return man


def to_tri(man):
    o = man.to_mesh()
    return trimesh.Trimesh(np.asarray(o.vert_properties)[:, :3], np.asarray(o.tri_verts), process=True)


def below(z):
    return Manifold.cube([200.0, 200.0, z + 100.0]).translate([-100.0, -100.0, -100.0])


def revolve(profile):
    """Solid of revolution about the shaft axis; profile = closed (r, z) polygon, CCW."""
    cs = CrossSection([np.asarray(profile, np.float64)])
    return cs.revolve(256).translate([*SHAFT_C, 0.0])


def seat(cap, lock_deg=LOCK_DEG):
    # cut a hair off the drawn ledge plane: cutting exactly on it leaves zero-thickness slivers
    crown = cap - below(LEDGE + CUT)
    plug = cap ^ below(LEDGE - CUT)
    assert 2000 < plug.volume() < 3500, f"plug {plug.volume():.0f} mm3: wrong ledge height?"
    plug = (plug.translate([-SHAFT_C[0], -SHAFT_C[1], 0.0]).rotate([0.0, 0.0, -lock_deg])
                .translate([*SHAFT_C, 0.0]))
    z0 = plug.bounding_box()[2]
    r_tip = CORE_R - NOSE
    plug = plug ^ revolve([(0, z0 - 1), (r_tip - 1, z0 - 1), (r_tip + 3, z0 + 3), (r_tip + 3, LEDGE + 1), (0, LEDGE + 1)])

    # mouth of the tower (seated): bore radius CORE_R + BORE_CLR up to LEDGE - FADE, flaring by TDEPTH
    bore = CORE_R + BORE_CLR
    # solid to the axis, so it also closes the hairline between the two cuts and the top of the
    # plug's O4 core hole (which ran on into the crown)
    cone = revolve([(0, LEDGE - FADE - 0.5), (CORE_R, LEDGE - FADE - 0.5),
                    (bore - CONE_CLR, LEDGE - FADE), (bore + TDEPTH - CONE_CLR, LEDGE),
                    (bore + TDEPTH - CONE_CLR, LEDGE + 1.0), (HOLE_R + 0.5, LEDGE + 1.0),
                    (HOLE_R + 0.5, HOLE_TOP + 0.2), (0, HOLE_TOP + 0.2)])

    outline = crown.slice(LEDGE + 0.1)
    keep = CrossSection.circle(bore + TDEPTH - CONE_CLR, 256).translate(list(SHAFT_C))
    pocket = (outline.offset(-RIM_W) - keep).extrude(RELIEF + 1.0).translate([0, 0, LEDGE + CUT - 1.0])
    parts = sorted(((crown - pocket) + cone + plug).decompose(), key=lambda m: -m.volume())
    assert sum(abs(m.volume()) for m in parts[1:]) < 0.01, "cap fell into pieces"
    return parts[0]                       # the rest are zero-volume specks from the pocket's edge


def seat_report(body, cap, scale=1.0, ledge=LEDGE + CUT):
    """How the cap sits on the tower at lined-up (mm at the given scale). Exact booleans on the
    thread zone; the cap is held on the rim unless stated. Pass ledge=LEDGE for a cap from
    before this step."""
    def zone(m, z0, z1):
        cyl = Manifold.cylinder(z1 - z0, 25.0, 25.0, 64).translate([0, 0, z0])
        return (m.translate([-SHAFT_C[0], -SHAFT_C[1], 0.0]) ^ cyl).scale([scale] * 3)
    b, c = zone(body, 142.5, 153.5), zone(cap, 142.5, 153.5)
    thread = c ^ Manifold.cylinder(100.0, 50.0, 50.0).translate([0, 0, 152.1 * scale - 100.0])
    down = (SEAM - ledge) * scale + 0.015                # seated on the rim (cap drawn 0.2 above it)

    def hits(m, turn=0.0, dz=0.0):
        return (b ^ m.rotate([0, 0, turn]).translate([0, 0, dz])).volume() > 0.03 * scale ** 3

    def travel(blocked, step, limit):
        x = 0.0
        while x < limit and not blocked(x + step):
            x += step
        return round(x, 2)

    return dict(flush_when_lined_up=not hits(c, 0, down),
                tight_deg_past_lined_up=travel(lambda a: hits(c, -a, down), 0.5, 45),
                lift_at_lined_up_mm=travel(lambda d: hits(c, 0, down + d), 0.02, 2),
                droop_margin_mm=travel(lambda d: hits(thread, 0, down - d), 0.02, 2))


if __name__ == "__main__":
    lock = float(sys.argv[1]) if len(sys.argv) > 1 else LOCK_DEG
    src = to_man(trimesh.load("solid_cap.stl"))
    t = to_tri(seat(src, lock))
    parts = t.split(only_watertight=False)
    assert t.is_watertight and len(parts) == 1, f"cap must be one closed body, got {len(parts)}"
    print(f"cap seat: plug turned {lock:.1f} deg clockwise under the crown; "
          f"volume {src.volume() / 1000:.1f} -> {t.volume / 1000:.1f} cm3, z {t.bounds[0, 2]:.2f}..{t.bounds[1, 2]:.2f}")
    t.export("solid_cap.stl")
