"""Snap-on rail clip for the wire bail (print 2; the first IS the coupon).

    python3 rail_clip.py

Output: rail_clip.stl  (print orientation: lying flat, ring axis = z)

C-clip that snaps SIDEWAYS onto the O13 horizontal deck rail (user picked
snap-on for wind lift-off, 2026-09-04). Mouth faces the deck; gravity
loads the SOLID top/bottom of the ring, not the snap lips, so load never
wedges the mouth open. A plumb tab below carries a O3.0 hole (axis along
the rail) for the bail's 70mm apex run — two clips ~52mm apart lock yaw
and sideways rock. Bending-order note: form one apex corner, thread BOTH
clips onto the wire, then form the second corner (holes are closed).

Ring ID 13.6 over the O13 rail; mouth 10mm (3mm more than half the rail,
~interference snap) with 45-deg lead-in flares; wall 2.7; width 8. PETG.
Coupon test on the real railing before trusting it (HANGING.md).
"""
import trimesh
from shapely.geometry import Point, Polygon, box

R_IN, R_OUT = 6.8, 9.5           # rail O13 + 0.6 clearance; wall 2.7
MOUTH_HALF = 5.0                 # 10mm opening
WIDTH = 8.0                      # along the rail
HOLE_R = 1.5                     # O3.0 for <=2.2mm wire

# cross-section in (y, z), rail center at origin, mouth toward -y
ring = Point(0, 0).buffer(R_OUT, 128).difference(Point(0, 0).buffer(R_IN, 128))
mouth = box(-12.0, -MOUTH_HALF, -R_IN + 0.8, MOUTH_HALF)
flare_top = Polygon([(-6.0, MOUTH_HALF), (-9.6, MOUTH_HALF), (-9.6, MOUTH_HALF + 2.5)])
flare_bot = Polygon([(-6.0, -MOUTH_HALF), (-9.6, -MOUTH_HALF), (-9.6, -MOUTH_HALF - 2.5)])
tab = box(-3.0, -16.5, 3.0, -R_OUT + 0.5)
hole = Point(0, -13.0).buffer(HOLE_R, 64)

sec = ring.difference(mouth).difference(flare_top).difference(flare_bot)
sec = sec.union(tab).difference(hole)

clip = trimesh.creation.extrude_polygon(sec.simplify(0.02), WIDTH)
assert clip.is_watertight
clip.export("rail_clip.stl")
b = clip.bounds
print(f"rail_clip.stl: watertight, bbox {b[1]-b[0]} (print flat as-is)")
print(f"  ring ID {2*R_IN}, mouth {2*MOUTH_HALF}, hole O{2*HOLE_R} at 13.0 below rail axis")
