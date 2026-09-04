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
"""
import numpy as np
import trimesh
from trimesh import boolean, creation, transformations as tf

ENG = dict(engine="manifold")
PITCH, DEPTH, STARTS = 3.0, 0.8, 4
CORE_R = 7.2                      # male core Ø14.4 (matches the building)
SHAFT_C = (-1.1, 0.0)             # kept so the winner drops into the models
RING_OUTER_R = 10.9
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
plug_asm = D(U([plug, base]), nose)
parts.append(plug_asm)

# three rings, increasing clearance, rim notches 1..3
for i, clr in enumerate(CLEARANCES):
    ring = threaded_tube(CORE_R + clr, DEPTH, PITCH, 9.0, STARTS, **FEM,
                         outer_r=RING_OUTER_R, female=True)
    mouth = cone_chamfer(CORE_R + clr - 0.2, CORE_R + clr + DEPTH + 0.3,
                         -0.1, 1.0)
    ring = D(ring, mouth)
    notches = []
    for k in range(i + 1):
        n = creation.box(extents=(1.6, 3.0, 1.6))
        n.apply_translation((RING_OUTER_R - 0.4, -4.0 + 4.0 * k, 8.2))
        notches.append(n)
    ring = D(ring, U(notches)) if notches else ring
    ring.apply_translation((26.0 * (i + 1), 0, 0))
    parts.append(ring)

out = U(parts)
out.export("thread_ladder_coupon.stl")
lo, hi = out.bounds
print(f"thread_ladder_coupon.stl: {len(out.faces)} faces, watertight={out.is_watertight}, "
      f"size {hi[0]-lo[0]:.0f} x {hi[1]-lo[1]:.0f} x {hi[2]-lo[2]:.0f}mm")
print("rings left->right: 1 notch = 0.30, 2 = 0.40, 3 = 0.50 per side")
