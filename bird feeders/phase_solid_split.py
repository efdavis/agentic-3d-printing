"""Hollow the solid building + ONE hidden twist-off seam at the crown step.

    python3 phase_solid_split.py

Input:  frozen/solid_2026-08-31/chrysler_solid.stl (approved solid baseline)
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
from trimesh import boolean, creation, transformations as tf

ENG = dict(engine="manifold")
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
THREAD_CLR = 0.25
PLUG_CORE_R = 7.2            # plug core O14.4, major O16; throat = O14.9
RING_OUTER_R = 10.25

INSET = 2.7
# cavity bands: (z0, z1, [sample z's]) — the cavity footprint per band is the
# INTERSECTION of the real cross-sections at the sample heights, eroded by
# INSET. Rectangular boxes are WRONG here: the base tiers have deep courtyard
# light-well channels that boxes cut straight through (caught in render
# 2026-08-31 — a corner of the facade was sliced open).
CAVITY_BANDS = [
    (8.0, 42.0, [15, 25, 38]),        # tier 1 (courtyard channels!)
    (42.0, 63.5, [45, 52, 63]),       # tier 2
    (63.5, 71.7, [65, 68, 70]),       # tier 3
    (71.7, 84.0, [74, 78, 82]),       # transition block (eagles at z81)
    (84.0, 153.0, [90, 120, 145]),    # lower shaft — port zone, stays hollow
]


def U(m):
    return boolean.union(m, **ENG)


def D(a, b):
    return boolean.difference([a, b], **ENG)


def I(a, b):
    return boolean.intersection([a, b], **ENG)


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


# ---------- thread generator (unchanged from approved phase2_build) ----------
def threaded_tube(core_r, depth, pitch, height, starts=1, inner_r=None,
                  outer_r=None, z0=0.0, lead_frac=0.6, n_t=180, dz=0.2):
    n_z = max(int(height / dz), 8)
    theta = np.linspace(0, 2 * np.pi, n_t, endpoint=False)
    zs = np.linspace(0, height, n_z)

    def wave(phase):
        p = phase % 1.0
        return np.clip(np.minimum(p, 1 - p) * 8 - 1, 0, 1)

    def fade(z):
        lead = lead_frac * pitch
        return np.clip(np.minimum(z, height - z) / lead, 0, 1)

    T, Z = np.meshgrid(theta, zs)
    w = wave((Z + z0) / pitch - T * starts / (2 * np.pi))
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


print("loading frozen solid ...")
solid = trimesh.load("frozen/solid_2026-08-31/chrysler_solid.stl")

# ---------- hollow ----------
print("hollowing ...")
from shapely.geometry import Polygon
from shapely.ops import unary_union


def cross_section_region(mesh, z):
    """World-coordinate filled region of the mesh's section at z.

    UNION of filled loops, not even-odd XOR: coincident/duplicate loops in
    the welded mesh cancel under XOR (z145 collapsed to a sliver). No
    section of this building has true interior holes — courtyards are
    notches in the outer boundary — so filling loops is correct."""
    sec = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    polys = []
    for loop in sec.discrete:            # 3D loops in WORLD coords
        poly = Polygon(loop[:, :2])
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

cores = [band_core(solid, b[2]) for b in CAVITY_BANDS]
parts = []
for i, ((z0, z1, _), L) in enumerate(zip(CAVITY_BANDS, cores)):
    print(f"  band z{z0}-{z1}: core area {L.area:.0f}mm2, "
          f"bounds {[round(v,1) for v in L.bounds]}")
    if i + 1 < len(cores):
        Uc = cores[i + 1]
        parts += extrude_region(L, z0, z1 - CHAMFER_H)
        for k in range(CHAMFER_N):
            zk0 = z1 - CHAMFER_H + k * CHAMFER_H / CHAMFER_N
            zk1 = zk0 + CHAMFER_H / CHAMFER_N
            step = Uc.union(L.buffer(-CHAMFER_W * (k + 1) / CHAMFER_N))
            parts += extrude_region(step, zk0, zk1)
    else:
        parts += extrude_region(L, z0, z1)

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
                     outer_r=RING_OUTER_R, z0=RING_Z[0])
ring.apply_translation((*SHAFT_C, 0))
# funnel chamfer under the ring: replaces its flat underside (an interior
# 90-deg overhang) with a 28-deg cone — also guides poured seed downward
# buffered +0.3 into the walls and extended 1.5 up into the ring's thread
# fade zone: real volumetric overlaps, no tangent surfaces (tangencies
# degenerate into non-manifold seams on the float32 STL round-trip)
sh_core = cores[-1].buffer(0.3)
funnel_void = creation.revolve([(0.0, 0.0), (13.2, 0.0),
                                (8.45, 5.25), (8.45, 6.75),
                                (0.0, 6.75)], sections=96)
funnel_void.apply_translation((*SHAFT_C, RING_Z[0] - 5.25))
chamfer = extrude_region(sh_core, RING_Z[0] - 5.25, RING_Z[0] + 1.5)
funnel_fill = D(U(chamfer), funnel_void) if chamfer else None
pieces = [zslab(hollow, -4, SEAM), ring] + ([funnel_fill] if funnel_fill else [])
body = keep_main(U(pieces))
assert body.is_watertight
body.export("solid_body.stl")
print("  solid_body.stl:", len(body.faces), "faces, watertight")

# ---------- cap ----------
print("cap ...")
plug = threaded_tube(PLUG_CORE_R, TDEPTH, PITCH, PLUG_Z[1] - PLUG_Z[0],
                     starts=STARTS, inner_r=2.0, z0=PLUG_Z[0])
plug.apply_translation((*SHAFT_C, 0))
cap = U([zslab(solid, SEAM + GAP, 251), plug])
cap = keep_main(cap)
assert cap.is_watertight
cap.export("solid_cap.stl")
print("  solid_cap.stl:", len(cap.faces), "faces, watertight")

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
