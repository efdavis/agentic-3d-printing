"""Widen the tower column (user directions 2026-09-06) — PATTERN-TRUE rev 3.

    python3 phase_solid_widen.py

Input:  frozen/solid_2026-08-31/chrysler_solid.stl  (approved solid baseline)
Output: chrysler_solid_wide.stl  (new canonical solid; feed to phase_solid_split)

Gated history: 3b graded shoulder -> 3c straight shaft to the ledge -> 3d
side-lane fill -> rev 2 translate-union (BARCODE, rejected 2026-09-13) ->
rev 3 (this file).

Why rev 2 and the old prism/fill read as a barcode: both MANUFACTURED facade
instead of copying it. Unioning overlapping translated copies lets one copy's
wall fill the other's windows (this facade is only ~0.48 self-similar at one
bay and negative at three — copies never line up). Extruding ONE horizontal
slice downward turns every window in that slice into a full-height groove.
The synthetic lane-window cutters were a patch over that extrusion; gone too.

Rev 3 = splice + stack. Nothing below the cap is scaled, stretched, extruded
or unioned over itself: every visible surface is an unmodified piece of the
original, and every joint sits on a plane where both sides MEASURE identical.
  1. WIDEN (vertical-plane splice): cut the shaft on two planes with equal
     full-height depth profiles on both opposing faces and re-insert the band
     between them:  x -5.00 -> +2.85 (w 7.85, RMS 0.3um, +2 bays front/back)
                    y -4.15 -> +4.15 (w 8.30, RMS 0.9um, +2 bays both sides)
     Shaft face centers are constant z86-150 (y +/-12.77, x -12.16/+10.04):
     the widened column faces are exact planes, 30.05 x 33.84.
  2. EXTEND DOWN (horizontal-plane stack): one window row z91.6-94.3 (row
     pitch 2.70; both cuts mid-spandrel, section constant +/-0.3mm) stacked
     down to the tier-1 roof. Above the tier-3 ledge that IS the column (3c's
     continuous lane); below the ledge it is clipped to the side-channel zones
     where it fills the recess flush with real facade (3d's lane).
Joint overlaps: 0.02mm on the vertical splices (profiles agree to <30um
within +/-0.02) and 0.15mm on the row stack (mid-spandrel). Butt joints with
NO overlap came back as separate bodies after float32 rounding — which also
halved the hollowing cavity. Always overlap.
Fluted top + crown (cap zone, z>=152.5) stay scaled 1.353/1.324: splicing a
taper would flatten the dome.
"""
import numpy as np
import trimesh
from shapely.geometry import Polygon
from shapely.ops import unary_union
from manifold3d import Manifold, Mesh as MMesh, Error

AXIS = np.array([-1.06, 0.0])
LEDGE = 71.8                 # tier-3 ledge top; transition block above is replaced
# side lanes start here — a stack spandrel line (91.6 - 20*2.70). Was 42.4
# (the tier-1 roof), which on -X left the lane wall (-16.09..-13.12) NOT
# overlapping the channel wall below it (-12.16..-9.20): the hollowing then
# opened a 0.4mm slit to the outside at z42.0-42.4, and the L2 tunnel dipped
# below the lane's bottom edge (its support wedge hung out as a "double
# chin"). Two rows lower, the lane overlaps solid wall through the whole port
# zone on both sides.
TIER1_ROOF = 37.6
XCUT, YCUT = (-5.00, 2.85), (-4.15, 4.15)
WX, WY = XCUT[1] - XCUT[0], YCUT[1] - YCUT[0]
SPLICE_OV = 0.02
ZB, ROW_H, STACK_OV = 91.6, 2.70, 0.15


def to_man(m):
    man = Manifold(MMesh(vert_properties=np.asarray(m.vertices, np.float32),
                         tri_verts=np.asarray(m.faces, np.uint32)))
    assert man.status() == Error.NoError and not man.is_empty()
    return man


def to_tri(man):
    o = man.to_mesh()
    return trimesh.Trimesh(np.asarray(o.vert_properties)[:, :3],
                           np.asarray(o.tri_verts), process=True)


def zbox(z0, z1):
    return Manifold.cube([500.0, 500.0, z1 - z0], True) \
                   .translate([0.0, 0.0, (z0 + z1) / 2.0])


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0], True).translate(
        [(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0])


def section_region(mesh, z):
    sec = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    polys = []
    for loop in sec.discrete:
        p = Polygon(loop[:, :2])
        polys.append(p if p.is_valid else p.buffer(0))
    return unary_union(polys)


def _half(man, axis, val, low, big=600.0):
    off = [0.0, 0.0, 0.0]
    off[axis] = val - big / 2 if low else val + big / 2
    return man ^ Manifold.cube([big, big, big], True).translate(off)


def splice(man, axis, c1, c2, ov=SPLICE_OV):
    """Duplicate the band [c1,c2]: everything below c2 stays, everything above
    c1 slides out by (c2-c1); the two overlap by 2*ov across the joint."""
    t = [0.0, 0.0, 0.0]
    t[axis] = c2 - c1
    return (_half(man, axis, c2 + ov, True)
            + _half(man, axis, c1 - ov, False).translate(t))


src = trimesh.load("frozen/solid_2026-08-31/chrysler_solid.stl")
src_man = to_man(src)
print("src:", len(src.faces), "faces")

# ---- pre-flight: the row-stack cuts must be clean, matching spandrels
r_lo, r_hi = section_region(src, ZB), section_region(src, ZB + ROW_H)
row_sd = r_lo.symmetric_difference(r_hi).area
bx = r_lo.bounds
print(f"row cuts z{ZB}/z{ZB + ROW_H}: sym-diff {row_sd:.3f}mm2, "
      f"section {bx[2] - bx[0]:.2f} x {bx[3] - bx[1]:.2f}")
assert row_sd < 1.0, "row-stack cut planes don't match"
assert abs(bx[2] - bx[0] - 22.22) < 0.1 and abs(bx[3] - bx[1] - 25.58) < 0.1, \
    "row cut lands on a molding"

# ---- 1. widen: splice the shaft slab in x, then y, recenter on the axis
S = src_man ^ zbox(85.0, 153.5)
S = splice(S, 0, *XCUT)
S = splice(S, 1, *YCUT)
S = S.translate([-WX / 2.0, -WY / 2.0, 0.0])

# ---- 2. extend down: stack one real window row to the tier-1 roof
band = S ^ zbox(ZB - STACK_OV, ZB + ROW_H + STACK_OV)
stack, span = band.translate([0.0, 0.0, -ROW_H]), 1
need = int(np.ceil((ZB - TIER1_ROOF) / ROW_H))
while span < need:                                   # doubling: 5 unions
    stack = stack + stack.translate([0.0, 0.0, -span * ROW_H])
    span *= 2
print(f"row stack: {span} rows built ({need} needed)")

# side-channel lanes (3d): the only places the column shows below the ledge.
# y limited to the channel (wing inner walls at |y|~9.8) + 0.7 overlap into
# the wings: at the old +/-18 the column's corner window groups poked
# 0.1-0.2mm through the tier-2/3 FRONT and BACK faces (facade-map catch).
LANES = (box(8.5, 17.5, -10.5, 10.5, TIER1_ROOF, LEDGE + 0.4)
         + box(-18.0, -8.5, -10.5, 10.5, TIER1_ROOF, LEDGE + 0.4))

# ---- cap zone stays scaled to mate the crown foot to the new column top
SX_UP = (22.22 + WX) / 22.22         # 1.353
SY_UP = (25.58 + WY) / 25.58         # 1.324
scaled = src.copy()
v = scaled.vertices.copy()
v[:, 0] = AXIS[0] + SX_UP * (v[:, 0] - AXIS[0])
v[:, 1] = SY_UP * v[:, 1]
scaled.vertices = v

out = src_man ^ zbox(-4.0, LEDGE + 0.05)             # original tiers 1-3
out = out + (stack ^ zbox(LEDGE, ZB + STACK_OV))     # column, ledge -> ZB
out = out + (stack ^ LANES)                          # lanes, roof -> ledge
# DECK SEAL (2026-09-13, caught by the cavity-breach test): the original
# tier-3 roof is a deck ~0.7mm below its parapet (z~71.07 vs 71.8), and the
# column's bottom (71.8) overhangs the old transition-block footprint by
# 1.7-3.5mm. That left an air gap under the column which the hollowing
# connected to the cavity — a seed leak onto the open deck. Fill the column's
# footprint down into the deck, clipped 0.2mm inside the tier-3 outline so
# nothing new shows (and no relief pokes through the tier-3 faces).
ledge_sec = section_region(src, 71.5)
col_fp = section_region(to_tri(S ^ zbox(99.9, 100.1)), 100.0)
deck_fp = col_fp.intersection(ledge_sec.buffer(-0.2))
for g in (deck_fp.geoms if deck_fp.geom_type == "MultiPolygon" else [deck_fp]):
    if g.area < 5.0:
        continue
    slab = trimesh.creation.extrude_polygon(g.simplify(0.02), LEDGE + 0.05 - 70.5)
    slab.apply_translation((0.0, 0.0, 70.5))
    out = out + to_man(slab)
out = out + (S ^ zbox(ZB, 152.6))                    # spliced original shaft
out = out + (to_man(scaled) ^ zbox(152.5, 251.0))    # cap zone (scaled)

# GAP ROW (user 2026-09-13: "the original has a gap in the window line where
# there are less windows"). Facade maps of the original: on BOTH side faces
# one whole row is missing at z78.8-81.4 — the outer strip pairs and the
# corner window groups stop, only the CENTER strip pair runs through. The
# stacked column has a row at exactly that height, between spandrel cuts
# 78.1 / 80.8: blank it flush to the spandrel plane, sparing the center pair
# (strips at y +/-0.8). Anything proud of the plane (window frames) is
# trimmed first so the band is truly flat, like the original.
GAP_Z = (78.1, 80.8)
GAP_SPARE = 1.9              # keep |y| < 1.9: the center strip pair
GAP_EDGE = 16.93             # corner edge (front/back planes at +/-16.92)
SIDE_PLANES = [(13.96, 1.0), (-16.09, -1.0)]   # +X / -X spandrel planes
for fx, sgn in SIDE_PLANES:
    for y0, y1 in [(-GAP_EDGE, -GAP_SPARE), (GAP_SPARE, GAP_EDGE)]:
        proud = box(*sorted([fx, fx + 2.0 * sgn]), y0, y1, *GAP_Z)
        fill = box(*sorted([fx - 1.5 * sgn, fx]), y0, y1, *GAP_Z)
        out = (out - proud) + fill
res = to_tri(out)

# ---- verification
b = res.bounds
print(f"result: {len(res.faces)} faces; bounds x[{b[0][0]:.1f},{b[1][0]:.1f}] "
      f"y[{b[0][1]:.1f},{b[1][1]:.1f}] z[{b[0][2]:.1f},{b[1][2]:.1f}]")
assert b[1][2] - b[0][2] <= 256
for z in [50.0, 66.0, 78.0, 90.0, 100.0, 130.0, 150.0]:
    r = section_region(res, z)
    print(f"  z{z:5.1f}: {r.geom_type:12s} area {r.area:7.1f}  "
          f"box {r.bounds[2] - r.bounds[0]:.2f} x {r.bounds[3] - r.bounds[1]:.2f}")
    assert r.geom_type == "Polygon", f"z{z}: solid is in pieces — joint didn't fuse"
col = section_region(res, 80.0)
ledge = section_region(src, 71.5)
lane_2d = unary_union([Polygon([(8.5, -10.5), (17.5, -10.5), (17.5, 10.5), (8.5, 10.5)]),
                       Polygon([(-18, -10.5), (-8.5, -10.5), (-8.5, 10.5), (-18, 10.5)])])
stray = col.difference(ledge.buffer(0.05)).difference(lane_2d)
print(f"column overhang past the ledge (outside lanes): {stray.area:.2f}mm2")
# gap row: flat to the spandrel plane off-center, center strip pair intact
yy = np.arange(-16.6, 16.61, 0.05)
for fx, sgn in SIDE_PLANES:
    o = np.column_stack([np.full(len(yy), 60.0 * sgn), yy, np.full(len(yy), 79.45)])
    d = np.tile([-sgn, 0.0, 0.0], (len(yy), 1))
    loc, ir, _ = res.ray.intersects_location(o, d, multiple_hits=False)
    hx = np.full(len(yy), np.nan)
    hx[ir] = loc[:, 0]
    dev = np.nanmax(np.abs(hx[np.abs(yy) > 2.1] - fx))
    ctr = np.nanmax(np.abs(hx[np.abs(yy) < 1.3] - fx))
    print(f"  gap row {'+X' if sgn > 0 else '-X'}: off-center max deviation "
          f"{dev:.3f}mm (want flat), center-pair recess {ctr:.3f}mm (want > 0.1)")
    assert dev < 0.06 and ctr > 0.1, "gap row not formed as intended"
res.export("chrysler_solid_wide.stl")
print("chrysler_solid_wide.stl exported")
