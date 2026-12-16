"""LEVEL 7 variant (2026-12-15): THREAD_CLR from the environment + the
thread_ladder improved profile. Otherwise identical to phase_solid_split.py.

Hollow the solid building + ONE hidden twist-off seam at the crown step.

    python3 phase_solid_split.py   (run AFTER phase_solid_widen.py)

Input:  chrysler_solid_wide.stl (2026-09-06: the x1.3-widened solid — user
        direction; run phase_solid_widen.py first. Was
        frozen/solid_2026-08-31/chrysler_solid.stl)
Output: solid_body.stl  z[-3,183.3]  hollow tower, internal female thread
                        ring in the mouth (nothing shows outside)
        solid_cap.stl   z[183.5,250] solid crown+spire, male threaded plug
        (thread_coupon.stl from phase 2 still matches these thread specs)

User spec (2026-08-31): seam "where the triangular tower top turns into the
rectangular body", twist components INSIDE the tower, seam hidden. Measured:
the 22.2mm-square shaft tops out at z=183.3; the crown's first setback is at
z=184. The seam line sits in that step corner.

Thread = the approved rev-8 internal 4-start design (jar-lid: ~3/4 turn,
4 stop positions all square-aligned): pitch 3, depth 0.8, clearance 0.25,
plug core O14.4 / major O16, ring OD O20.5 embedded into the 2.7mm walls.
Fill throat = ring bore ~O14.9 (same as the previously accepted design).
"""
import numpy as np
import trimesh
from trimesh import creation, transformations as tf
from manifold3d import Manifold, Mesh as MMesh, Error

# Booleans go through manifold3d DIRECTLY (2026-09-06): the widened solid is
# composed from boolean slabs and reloads with sub-10µm float32 slivers that
# trip trimesh.boolean's is_volume pre-flight — but Manifold() itself accepts
# and welds the mesh. Same engine, minus the false rejection.


def _to_man(m):
    man = Manifold(MMesh(vert_properties=np.asarray(m.vertices, np.float32),
                         tri_verts=np.asarray(m.faces, np.uint32)))
    assert man.status() == Error.NoError and not man.is_empty(), \
        f"manifold rejected mesh: {man.status()}"
    return man


def _to_tri(man):
    o = man.to_mesh()
    return trimesh.Trimesh(np.asarray(o.vert_properties)[:, :3],
                           np.asarray(o.tri_verts), process=True)
SHAFT_C = (-1.06, 0.0)
# rev 3 (2026-08-31): seam moved back UP to z152.25 — the top edge of the
# band molding below the fluted upper shaft. The user wants FEED PORTS in
# the transition/arch section (z~72-150), so that section must stay hollow
# and below the seam. Accepted tradeoff: throat back to O14.9 (the shaft is
# 22.2 wide, same limit as rev-8). Thread ring = the approved rev-8 design.
SEAM = 152.25
GAP = 0.2
RING_Z = (143.25, 152.25)    # female ring in the shaft mouth, OD embeds walls
PLUG_Z = (143.75, 155.75)    # top 3.3mm plain core welds into the cap's foot
PITCH, TDEPTH, STARTS = 3.0, 0.8, 4
import os
THREAD_CLR = float(os.environ.get("THREAD_CLR", "0.40"))   # per side; set from the thread_ladder coupon (0.30/0.40/0.50)
# 2026-09-06 widening: shaft interior is now ~23.5 x 27.9, so the ring scales
# x1.3 with it. Plug core O18.7, major O20.3; throat O19.2 (was O14.9 — much
# easier fill). Thread pitch/depth/clearance stay print-scale (unchanged);
# the thread_ladder coupon clearance verdict transfers per-side.
PLUG_CORE_R = 9.36
RING_OUTER_R = 13.3          # embeds 1.57mm into the x walls; the y walls sit
                             # 0.64mm beyond — a collar (below) welds that moat

INSET = 2.7
# cavity bands: (z0, z1, [sample z's]) — the cavity footprint per band is the
# INTERSECTION of the real cross-sections at the sample heights, eroded by
# INSET. Rectangular boxes are WRONG here: the base tiers have deep courtyard
# light-well channels that boxes cut straight through (caught in render
# 2026-08-31 — a corner of the facade was sliced open).
CAVITY_BANDS = [
    (8.0, 42.0, [15, 25, 38]),        # tier 1 (courtyard channels!)
    (42.0, 63.5, [45, 52, 63]),       # tier 2
    (63.5, 71.7, [63.6, 65, 68]),     # tier 3 — now inside the z62-71.7
    # shoulder grade: sections widen with z, so sample the BAND BOTTOM (63.6)
    # or the intersection is too wide and the z63.5 walls go under 2mm
    (71.7, 84.0, [74, 78, 82]),       # transition block (eagles at z81)
    (84.0, 153.0, [90, 120, 145]),    # lower shaft — port zone, stays hollow
]


def U(ms):
    out = _to_man(ms[0])
    for m in ms[1:]:
        out = out + _to_man(m)
    return _to_tri(out)


def D(a, b):
    return _to_tri(_to_man(a) - _to_man(b))


def I(a, b):
    return _to_tri(_to_man(a) ^ _to_man(b))


def box(x0, x1, y0, y1, z0, z1):
    b = creation.box(extents=(x1 - x0, y1 - y0, z1 - z0))
    b.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return b


def zslab(mesh, z0, z1):
    return I(mesh, box(-60, 60, -60, 60, z0, z1))


def keep_main(m):
    bodies = sorted(m.split(only_watertight=False), key=lambda b: -len(b.faces))
    if len(bodies) > 1:
        print(f"  dropping {len(bodies)-1} debris bodies")
    return bodies[0]


# ---------- thread generator: thread_ladder.py's improved profile ----------
# (2026-12-15, level 7) Trapezoid profiles instead of the old symmetric 50%
# crest: male crest 40% of pitch, female groove 52% => +0.18mm axial flank
# clearance on top of the radial THREAD_CLR. This is exactly the geometry the
# thread_ladder coupon tests, so its winning ring's clearance transfers 1:1.
MALE = dict(rise=0.10, crest=0.30)
FEM = dict(rise=0.04, crest=0.24)


def trap_wave(p, rise_start, crest_start):
    p = p % 1.0
    p = np.minimum(p, 1.0 - p)
    return np.clip((p - rise_start) / max(crest_start - rise_start, 1e-6), 0, 1)


def threaded_tube(core_r, depth, pitch, height, starts=1, inner_r=None,
                  outer_r=None, z0=0.0, lead_frac=0.6, n_t=180, dz=0.2,
                  rise=0.125, crest=0.25):
    n_z = max(int(height / dz), 8)
    theta = np.linspace(0, 2 * np.pi, n_t, endpoint=False)
    zs = np.linspace(0, height, n_z)

    def fade(z):
        lead = lead_frac * pitch
        return np.clip(np.minimum(z, height - z) / lead, 0, 1)

    T, Z = np.meshgrid(theta, zs)
    w = trap_wave((Z + z0) / pitch - T * starts / (2 * np.pi), rise, crest)
    f = fade(Z)
    if outer_r is not None:
        r = core_r + depth * (1 - (1 - w) * f)
    else:
        r = core_r + depth * w * f
    verts = np.column_stack([(r * np.cos(T)).ravel(),
                             (r * np.sin(T)).ravel(), (Z + z0).ravel()])
    faces = []

    def q(a, b, c, d):
        faces.extend([[a, b, c], [a, c, d]])

    for i in range(n_z - 1):
        for j in range(n_t):
            j2 = (j + 1) % n_t
            q(i * n_t + j, i * n_t + j2, (i + 1) * n_t + j2, (i + 1) * n_t + j)
    other_r = inner_r if inner_r is not None else outer_r
    base_i = len(verts)
    ring = lambda rr, z: np.column_stack([rr * np.cos(theta),
                                          rr * np.sin(theta), np.full(n_t, z)])
    verts = np.vstack([verts, ring(other_r, z0), ring(other_r, z0 + height)])
    for j in range(n_t):
        j2 = (j + 1) % n_t
        q(base_i + j, base_i + j2, base_i + n_t + j2, base_i + n_t + j)
        q(j, j2, base_i + j2, base_i + j)
        q((n_z - 1) * n_t + j, base_i + n_t + j,
          base_i + n_t + j2, (n_z - 1) * n_t + j2)
    m = trimesh.Trimesh(vertices=verts, faces=np.array(faces), process=True)
    trimesh.repair.fix_normals(m)
    assert m.is_watertight, "thread tube not watertight"
    if m.volume < 0:
        m.invert()
    return m


print("loading widened solid ...")
solid = trimesh.load("chrysler_solid_wide.stl")

# ---------- hollow ----------
print("hollowing ...")
from shapely.geometry import Polygon
from shapely.ops import unary_union


_SLICE_MAN = {}


def cross_section_region(mesh, z):
    """World-coordinate filled region of the mesh's section at z.

    EXACT manifold3d slice (2026-09-14), union of its counter-clockwise
    (outer) loops. The old trimesh section returned the widened solid's
    z120/z145 outlines as 11-12 self-intersecting loops; buffer(0) left
    hairline cracks, and the 2.7mm inset opened one into a 5.4mm cut that
    chopped the column cavity's back-right corner off (solid wedge z78-142,
    back wall 6mm instead of 2.9, ~5ml lost). Before that, even-odd XOR of
    duplicate loops collapsed z145 to a sliver. No section of this building
    has true interior holes — courtyards are notches in the outer boundary —
    so filling the outer loops (ignoring CW void loops) is correct."""
    if id(mesh) not in _SLICE_MAN:
        _SLICE_MAN[id(mesh)] = _to_man(mesh)
    polys = []
    for loop in _SLICE_MAN[id(mesh)].slice(z).to_polygons():
        x, y = loop[:, 0], loop[:, 1]
        if np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y) > 0:      # CCW = outer
            poly = Polygon(loop)
            polys.append(poly if poly.is_valid else poly.buffer(0))
    return unary_union(polys)


def band_core(mesh, samples):
    region = None
    for z in samples:
        r = cross_section_region(mesh, z)
        region = r if region is None else region.intersection(r)
    return region.buffer(-INSET)


def extrude_region(core, z0, z1):
    geoms = list(core.geoms) if core.geom_type == "MultiPolygon" else [core]
    out = []
    for g in geoms:
        if g.area < 20:
            continue
        ext = trimesh.creation.extrude_polygon(g.simplify(0.1), z1 - z0)
        ext.apply_translation((0, 0, z0))
        out.append(ext)
    return out


# Interior ceilings must be self-supporting (the slicer grew tree supports
# INSIDE the sealed cavity — unremovable; caught by the user in Bambu).
# Where the cavity narrows band-to-band, the last CHAMFER_H mm become a
# staircase: each thin slab's footprint = (upper core) UNION (lower core
# eroded progressively) — an effective ~45 deg internal chamfer.
CHAMFER_H, CHAMFER_N, CHAMFER_W = 8.0, 10, 8.0
DZ = CHAMFER_H / CHAMFER_N
SLAB_OV = 0.01               # slabs overlap upward: no touching-only joints

cores = [band_core(solid, b[2]) for b in CAVITY_BANDS]


def footprint(i, z_top):
    """Cavity footprint of band i for a slab whose top is at z_top."""
    z0, z1, _ = CAVITY_BANDS[i]
    F = cores[i]
    # WIDENING (2026-09-13): where this band's core reaches past the band
    # below, grow outward at 45 deg from the lower core instead of stepping
    # out flat. The flat step left the -X lane wall hanging OUTBOARD of the
    # channel wall under it (no overlap — a 0.4mm slit from the cavity to the
    # outside at z42.0-42.4) plus a 3mm dead-seed shelf inside.
    if i > 0:
        F = F.intersection(cores[i - 1].buffer(z_top - z0))
    # NARROWING: the last CHAMFER_H of a band steps in toward the core above,
    # so no interior ceiling needs support (a sealed cavity can't have any).
    # Clipped to this band's own core, so it never pokes through a facade.
    if i + 1 < len(cores) and z_top > z1 - CHAMFER_H:
        d = z_top - (z1 - CHAMFER_H)
        F = F.intersection(cores[i + 1].union(
            cores[i].buffer(-CHAMFER_W * d / CHAMFER_H)))
    return F


parts = []
for i, (z0, z1, _) in enumerate(CAVITY_BANDS):
    L = cores[i]
    print(f"  band z{z0}-{z1}: core area {L.area:.0f}mm2, "
          f"bounds {[round(v,1) for v in L.bounds]}")
    lo = z0 + CHAMFER_H if i > 0 else z0                 # widening zone top
    hi = z1 - CHAMFER_H if i + 1 < len(cores) else z1    # narrowing zone bottom
    if lo < hi:
        parts += extrude_region(L, lo, hi + SLAB_OV)
        zones = [(z0, lo), (hi, z1)]
    else:                              # short band: both zones overlap
        zones = [(z0, z1)]
    for za, zb in zones:
        n = int(round((zb - za) / DZ))
        for k in range(n):
            s0 = za + k * (zb - za) / n
            s1 = za + (k + 1) * (zb - za) / n
            parts += extrude_region(footprint(i, s1), s0, s1 + SLAB_OV)

cavity = U(parts)
hollow = D(solid, cavity)
# (drain holes removed 2026-08-31 — user request: no holes in the bottom)
leftover = I(hollow, cavity)
print(f"  seed capacity ~= {(cavity.volume - leftover.volume)/1000:.0f} ml")

# ---------- body ----------
print("body ...")
# female ring unioned into the hollow shaft mouth (rev-8 pattern): OD 20.5
# embeds ~1.85mm into the x walls (interior 16.8 x 20.2 here — rectangular
# lower shaft, no corner chamfers, so no mouth bore needed).
ring = threaded_tube(PLUG_CORE_R + THREAD_CLR, TDEPTH, PITCH,
                     RING_Z[1] - RING_Z[0], starts=STARTS,
                     outer_r=RING_OUTER_R, z0=RING_Z[0], **FEM)
ring.apply_translation((*SHAFT_C, 0))
# funnel chamfer under the ring: replaces its flat underside (an interior
# 90-deg overhang) with a 28-deg cone — also guides poured seed downward
# buffered +0.3 into the walls and extended 1.5 up into the ring's thread
# fade zone: real volumetric overlaps, no tangent surfaces (tangencies
# degenerate into non-manifold seams on the float32 STL round-trip)
sh_core = cores[-1].buffer(0.3)
# radii x1.3 for the widened shaft; height also x1.3 so the cone keeps its
# ~48-deg self-supporting slope (interior ceiling, no supports possible)
funnel_void = creation.revolve([(0.0, 0.0), (17.16, 0.0),
                                (10.99, 6.85), (10.99, 8.35),
                                (0.0, 8.35)], sections=96)
funnel_void.apply_translation((*SHAFT_C, RING_Z[0] - 6.85))
chamfer = extrude_region(sh_core, RING_Z[0] - 6.85, RING_Z[0] + 1.5)
funnel_fill = D(U(chamfer), funnel_void) if chamfer else None
# moat collar: ring OD 26.6 reaches the x walls but sits 0.64mm shy of the
# y walls — fill the annular crevice from the funnel top to the seam mouth,
# overlapping the ring OD by 0.4mm radial so everything welds solid
collar_cyl = creation.cylinder(radius=RING_OUTER_R - 0.4, height=12.0,
                               sections=128)
collar_cyl.apply_translation((*SHAFT_C, (RING_Z[0] + 1.0 + SEAM) / 2))
# collar z: bottom sunk 0.5 into the funnel fill (no face-to-face tangency),
# top 0.15 below the seam rim (a triple-coplanar junction with the ring and
# slab tops left ONE non-manifold edge after the float32 STL round-trip —
# caught 2026-09-06 when the port script refused the reloaded body)
collar = D(U(extrude_region(sh_core, RING_Z[0] + 1.0, SEAM - 0.15)),
           collar_cyl)
# mouth bore (2026-09-06): the widened shaft's interior mirrors the facade's
# window-strip recesses as inward bumps; at x1.3 they reach inside the plug's
# O20.3 envelope (caught by the collision assert — 66mm3 plug/wall overlap).
# Bore the ring pocket clean at plug crest + 0.3 before the ring goes in.
mouth_bore = creation.cylinder(radius=PLUG_CORE_R + TDEPTH + 0.3, height=9.6,
                               sections=128)
mouth_bore.apply_translation((*SHAFT_C, (RING_Z[0] - 0.25 + SEAM + 0.35) / 2))
pieces = [D(zslab(hollow, -4, SEAM), mouth_bore), ring] + \
    ([funnel_fill] if funnel_fill else []) + \
    ([collar] if collar.volume > 1.0 else [])
body = keep_main(U(pieces))
_to_man(body)   # manifold must accept it; float32 rim slivers are tolerated
body.export("solid_body.stl")
print("  solid_body.stl:", len(body.faces), "faces, manifold-verified"
      f" (trimesh watertight: {body.is_watertight})")

# ---------- cap ----------
print("cap ...")
plug = threaded_tube(PLUG_CORE_R, TDEPTH, PITCH, PLUG_Z[1] - PLUG_Z[0],
                     starts=STARTS, inner_r=2.0, z0=PLUG_Z[0], **MALE)
plug.apply_translation((*SHAFT_C, 0))
cap = U([zslab(solid, SEAM + GAP, 251), plug])
cap = keep_main(cap)
_to_man(cap)    # manifold must accept it
cap.export("solid_cap.stl")
print("  solid_cap.stl:", len(cap.faces), "faces, manifold-verified"
      f" (trimesh watertight: {cap.is_watertight})")

# ---------- asserts ----------
col = I(body, cap)
print(f"assembled collision volume: {col.volume:.2f} mm3")
assert col.volume < 1.0, "body/cap collide"
for name, m, hmax in [("body", body, 256), ("cap", cap, 256)]:
    b = m.bounds
    assert b[1][2] - b[0][2] <= hmax
    print(f"  {name}: z {b[0][2]:.1f}..{b[1][2]:.1f}, "
          f"xy {b[1][0]-b[0][0]:.1f} x {b[1][1]-b[0][1]:.1f}")
throat = 2 * (PLUG_CORE_R + THREAD_CLR)
print(f"fill throat O{throat:.1f}mm — done")
