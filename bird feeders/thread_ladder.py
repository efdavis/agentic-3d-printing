"""Thread clearance LADDER coupon — find the free-spinning fit before
re-printing the big pieces.

    python3 thread_ladder.py  ->  thread_ladder_coupon.stl

One male plug (same Ø14.4/Ø16, 4-start, lead 12 as the building) + THREE
female rings at per-side radial clearances 0.30 / 0.40 / 0.50, notched on
the rim (1/2/3 notches) for identification.

Changes vs the shipped thread (research-driven, 2026-09-01):
  1. Radial clearance was 0.25/side — at/below the PETG floor (guides say
     0.15-0.25 for PLA, PETG needs more; blobs+sag eat the gap).
  2. FLANK clearance now explicit: the old female was a pure radial offset
     of the male surface, so flanks only cleared ~0.17mm; the new female
     groove is axially WIDENED (+0.18mm per flank) via separate trapezoid
     profiles (male crest 40% of pitch, female groove 52%).
  3. Male crest narrowed (50% -> 40% of pitch): less rubbing area.
  4. 1mm 45-deg chamfer lead-ins on the plug nose and each ring mouth.
Print: upright as oriented, 0.12mm layers, scarf seam ON, 4+ walls.

v2 (2026-12-16): the v1 rings came loose overnight on the X2D (Textured PEI,
70C, brim on Auto): the mouth chamfer left each ring only a ~2mm-wide band
on the plate. v2 adds a 2.5mm grip flange round each ring's base (more than
3x the footprint, and a better grip for twisting), and uses the LEVEL 7
building's real thread size (O18.7 core 9.36, ring OD 26.6; v1 was the
pre-widening O14.4), so the winning clearance transfers 1:1. Print with a
forced outer brim. Also fixes v1's plug nose (a 0.2mm ring printed floating
in mid-air above the plug) and its upside-down ring mouth chamfer (a flat
ledge over the bore). Output: thread_ladder_coupon_v2.stl.

v3 (2026-12-17): v2's flanged rings still came loose (plate washed). Rings are
now cups: thread turned mouth-up on a solid O34 x 2.8mm base, so each ring's
first layer is a full ~900mm2 disk like the plug's base, which always stuck.
Screw the plug (nose down) into the cup from the top.
Output: thread_ladder_coupon_v3.stl.

v4 (2026-12-17): the REAL cause of every ring failure (v1, v2, v3): the plug's
base disk ran z -3..0.5 while the rings started at z 0. The STL is one object,
so Bambu Studio dropped its lowest point (the plug) onto the plate and the three
rings started 3mm up in the air. They were printed onto nothing from layer ~25
and became spaghetti by layer 29 (both v2 and v3 stopped at layer 29/xx). It was
never adhesion. v4 lifts the plug so every part sits on z=0, and the script now
asserts that each part touches the plate with a full first layer.
Output: thread_ladder_coupon_v4.stl.
"""
import numpy as np
import trimesh
from trimesh import boolean, creation, transformations as tf

ENG = dict(engine="manifold")
PITCH, DEPTH, STARTS = 3.0, 0.8, 4
CORE_R = 9.36                     # male core O18.72 = level 7 PLUG_CORE_R (v1: 7.2, pre-widening)
SHAFT_C = (-1.1, 0.0)             # kept so the winner drops into the models
RING_OUTER_R = 13.3                # = level 7 RING_OUTER_R
FLANGE_R, FLANGE_H = 17.0, 2.5    # v2 grip flange on each ring's base
SPACING = 40.0                    # centre-to-centre, room for flanges + brims
CLEARANCES = [0.30, 0.40, 0.50]


def U(m):
    return boolean.union(m, **ENG)


def D(a, b):
    return boolean.difference([a, b], **ENG)


def trap_wave(p, rise_start, crest_start):
    """Trapezoid 0->1 profile over one pitch: 0 until rise_start, ramps to 1
    at crest_start, plateau to (1-crest_start), ramps down, 0 after."""
    p = p % 1.0
    p = np.minimum(p, 1.0 - p)                      # symmetric half
    return np.clip((p - rise_start) / max(crest_start - rise_start, 1e-6), 0, 1)


def threaded_tube(core_r, depth, pitch, height, starts, rise, crest,
                  inner_r=None, outer_r=None, z0=0.0, lead_frac=0.6,
                  n_t=180, dz=0.2, female=False):
    n_z = max(int(height / dz), 8)
    theta = np.linspace(0, 2 * np.pi, n_t, endpoint=False)
    zs = np.linspace(0, height, n_z)
    T, Z = np.meshgrid(theta, zs)
    w = trap_wave((Z + z0) / pitch - T * starts / (2 * np.pi), rise, crest)
    lead = lead_frac * pitch
    f = np.clip(np.minimum(Z, height - Z) / lead, 0, 1)
    if female:
        r = core_r + depth * (1 - (1 - w) * f)      # fades OPEN the bore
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
    b0 = len(verts)
    ring = lambda rr, z: np.column_stack([rr * np.cos(theta),
                                          rr * np.sin(theta), np.full(n_t, z)])
    verts = np.vstack([verts, ring(other_r, z0), ring(other_r, z0 + height)])
    for j in range(n_t):
        j2 = (j + 1) % n_t
        q(b0 + j, b0 + j2, b0 + n_t + j2, b0 + n_t + j)
        q(j, j2, b0 + j2, b0 + j)
        q((n_z - 1) * n_t + j, b0 + n_t + j, b0 + n_t + j2, (n_z - 1) * n_t + j2)
    m = trimesh.Trimesh(vertices=verts, faces=np.array(faces), process=True)
    trimesh.repair.fix_normals(m)
    assert m.is_watertight
    if m.volume < 0:
        m.invert()
    return m


# profiles: male crest 40% of pitch (rise 0.10->0.30); female groove 52%
# (rise 0.04->0.24) => +0.18mm axial clearance per flank
MALE = dict(rise=0.10, crest=0.30)
FEM = dict(rise=0.04, crest=0.24)


def cyl(r, z0, z1, cx=0.0, cy=0.0, sections=96):
    c = creation.cylinder(radius=r, height=z1 - z0, sections=sections)
    c.apply_translation((cx, cy, (z0 + z1) / 2))
    return c


def cone_chamfer(r0, r1, z0, z1, cx=0.0, cy=0.0):
    prof = [(0.0, z0), (r0, z0), (r1, z1), (0.0, z1)]
    c = creation.revolve(prof, sections=96)
    c.apply_translation((cx, cy, 0))
    return c


parts = []

# male plug on a base disk, chamfered nose
plug = threaded_tube(CORE_R, DEPTH, PITCH, 10.0, STARTS, **MALE, inner_r=2.0)
base = D(cyl(CORE_R + 4.5, -3.0, 0.5), cyl(2.0, -4.0, 1.5))
nose = cone_chamfer(CORE_R + DEPTH + 0.2, CORE_R - 0.8, 9.0, 10.6)
# v2 fix: v1 subtracted the cone itself, which cut the plug flat at z9 and
# left a 0.2mm ring floating at z9.8-10 (Studio's "floating cantilever").
# Cut what lies OUTSIDE the cone instead, so the nose gets a real chamfer.
nose_cut = D(cyl(CORE_R + DEPTH + 2.0, 9.0, 10.7), nose)
plug_asm = D(U([plug, base]), nose_cut)
# v4: the base disk starts at z=-3. Lift the plug so it stands on z=0 like the
# rings; otherwise the slicer drops the plug to the plate and the rings float.
plug_asm.apply_translation((0, 0, -plug_asm.bounds[0, 2]))
parts.append(plug_asm)

# three rings, increasing clearance, rim notches 1..3
# v3 (2026-12-17): the v2 flanged open rings still came loose on the X2D, while
# the plug's solid base disk stuck every time. So each ring is now a CUP: the
# threaded ring is turned over (180 deg about X: keeps the thread's hand) and
# stands on a solid O34 base, so its whole footprint is one disk. The plug
# screws in from the open top; the lead-in chamfer is at the top.
RING_H = 10.0                     # thread height (plug sticks out 9.5 above its base)
for i, clr in enumerate(CLEARANCES):
    ring = threaded_tube(CORE_R + clr, DEPTH, PITCH, RING_H, STARTS, **FEM,
                         outer_r=RING_OUTER_R, female=True)
    # 45-deg lead-in, widest at the mouth (v1 had this cone upside down)
    mouth = cone_chamfer(CORE_R + clr + DEPTH + 0.3, CORE_R + clr - 0.2,
                         -0.1, 1.2)
    ring = D(ring, mouth)
    ring.apply_transform(tf.rotation_matrix(np.pi, [1, 0, 0]))   # mouth up
    ring.apply_translation((0, 0, FLANGE_H + RING_H))           # z FLANGE_H..top
    top = FLANGE_H + RING_H
    base_disk = cyl(FLANGE_R, 0.0, FLANGE_H + 0.3)              # solid floor, overlaps the wall
    ring = U([ring, base_disk])
    notches = []
    for k in range(i + 1):
        n = creation.box(extents=(1.6, 3.0, 1.6))
        n.apply_translation((RING_OUTER_R - 0.4, -4.0 + 4.0 * k, top - 0.7))
        notches.append(n)
    ring = D(ring, U(notches))
    ring.apply_translation((SPACING * (i + 1), 0, 0))
    parts.append(ring)

out = U(parts)

# Plate check: the slicer treats this STL as ONE object and drops its lowest
# point onto the plate, so every separate part must start at exactly z=0 and
# have a real first layer, or it prints in mid-air.
bodies = out.split(only_watertight=False)
assert len(bodies) == len(CLEARANCES) + 1, f"expected {len(CLEARANCES) + 1} parts, got {len(bodies)}"
for b in sorted(bodies, key=lambda m: m.bounds[0, 0]):
    z_min = b.bounds[0, 2]
    sec = b.section(plane_origin=(0, 0, 0.1), plane_normal=(0, 0, 1))
    area = sec.to_2D()[0].area if sec is not None else 0.0
    print(f"  part x={b.centroid[0]:6.1f}: z {z_min:.3f}..{b.bounds[1, 2]:.2f}, first layer {area:.0f} mm2")
    assert abs(z_min) < 1e-6, f"part at x={b.centroid[0]:.1f} starts at z={z_min:.3f}, not on the plate"
    assert area > 400, f"part at x={b.centroid[0]:.1f} has only {area:.0f} mm2 on the plate"

out.export("thread_ladder_coupon_v4.stl")
lo, hi = out.bounds
print(f"thread_ladder_coupon_v4.stl: {len(out.faces)} faces, watertight={out.is_watertight}, "
      f"size {hi[0]-lo[0]:.0f} x {hi[1]-lo[1]:.0f} x {hi[2]-lo[2]:.0f}mm")
print("rings left->right: 1 notch = 0.30, 2 = 0.40, 3 = 0.50 per side")
