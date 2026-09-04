"""Phase 2 (rev 8, hidden threads): split the hollow tower into three pieces.

    python3 phase2_build.py

Input:  tower_hollow.stl (Phase 1)
Output: tower_base.stl   z[-3,45]    bayonet plate w/ L-slots, Ø34 bore
        tower_mid.stl    z[45,155]   bayonet skirt+lugs below, INTERNAL female
                                     thread ring in the shaft mouth (no collar)
        tower_cap.stl    z[155,250]  crown w/ male threaded plug underneath,
                                     solid-filled interior, revolved spire
        bayonet_coupon.stl, thread_coupon.stl

Screw joint (hidden — exterior silhouette untouched, seam at the z155 band):
  4-START thread (jar-lid): axial crest spacing 3mm -> lead 12mm, ~3/4 turn to
  lock, and the four stop positions are 90°-symmetric so the square crown always
  lands aligned with the tower. Depth 0.8, clearance 0.25/side.
  Female ring inside the mid mouth: bore ~Ø14.9-16.5 (the fill throat).
  Male plug under the cap: core Ø14.4, thread major Ø16.
Bayonet @ z45 unchanged from the approved phase-2 build.
"""
import numpy as np
import trimesh
from trimesh import boolean, creation, transformations as tf

ENG = dict(engine="manifold")
SHAFT_C = (-1.1, 0.0)
BAY_BORE_R = 17.0
BAY_CLR = 0.3
SKIRT_WALL = 2.0

PITCH, TDEPTH, STARTS = 3.0, 0.8, 4
THREAD_CLR = 0.25
PLUG_CORE_R = 7.2            # male core Ø14.4, major Ø16
RING_OUTER_R = 10.25         # female ring OD — embeds into the liner walls
SEAM_LO = 45.0
SEAM_HI = 155.0              # hidden seam at the upper-shaft banding line
RING_Z = (146.0, 155.0)
PLUG_Z = (146.5, 158.5)      # top 3.5mm is plain core, welds into the cap fill


def U(m):
    return boolean.union(m, **ENG)


def D(a, b):
    return boolean.difference([a, b], **ENG)


def I(a, b):
    return boolean.intersection([a, b], **ENG)


def box(x0, x1, y0, y1, z0, z1):
    (x0, x1), (y0, y1), (z0, z1) = sorted((x0, x1)), sorted((y0, y1)), sorted((z0, z1))
    b = creation.box(extents=(x1 - x0, y1 - y0, z1 - z0))
    b.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return b


def cyl(r, z0, z1, cx=0.0, cy=0.0, sections=96):
    c = creation.cylinder(radius=r, height=z1 - z0, sections=sections)
    c.apply_translation((cx, cy, (z0 + z1) / 2))
    return c


def zslab(mesh, z0, z1):
    return I(mesh, box(-60, 60, -60, 60, z0, z1))


def keep_main(m):
    bodies = sorted(m.split(only_watertight=False), key=lambda b: -len(b.faces))
    if len(bodies) > 1:
        print(f"  dropping {len(bodies)-1} debris bodies")
    return bodies[0]


# ---------- numeric thread tube (multi-start capable) ----------
def threaded_tube(core_r, depth, pitch, height, starts=1, inner_r=None,
                  outer_r=None, z0=0.0, lead_frac=0.6, n_t=180, dz=0.2):
    """Watertight tube; threaded surface = radial displacement of a cylinder.
    Male (inner_r): thread outside core_r, plain bore. Female (outer_r): the
    displaced surface is the bore, plain outer wall; its fades OPEN the bore.
    Phase uses GLOBAL z so assemblies are deterministic."""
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


def male_plug(z0, height):
    m = threaded_tube(PLUG_CORE_R, TDEPTH, PITCH, height, starts=STARTS,
                      inner_r=2.0, z0=z0)
    m.apply_translation((*SHAFT_C, 0))
    return m


def female_ring(z0, height):
    f = threaded_tube(PLUG_CORE_R + THREAD_CLR, TDEPTH, PITCH, height,
                      starts=STARTS, outer_r=RING_OUTER_R, z0=z0)
    f.apply_translation((*SHAFT_C, 0))
    return f


# ---------- bayonet (unchanged from approved build) ----------
def bayonet_negative():
    cuts = []
    for k in range(4):
        rot = tf.rotation_matrix(np.radians(90 * k), (0, 0, 1))
        entry = box(BAY_BORE_R - 0.2, BAY_BORE_R + 2.5, -2.9, 2.9, 39.3, 45.1)
        entry.apply_transform(rot)
        leg = box(BAY_BORE_R - 0.2, BAY_BORE_R + 2.5, -2.9, 8.5, 39.3, 42.4)
        leg.apply_transform(rot)
        cuts += [entry, leg]
    return U(cuts)


def lugs():
    out = []
    for k in range(4):
        rot = tf.rotation_matrix(np.radians(90 * k), (0, 0, 1))
        lug = box(BAY_BORE_R - BAY_CLR - 2.0, BAY_BORE_R + 2.0 - BAY_CLR,
                  -2.4, 2.4, 39.5, 41.9)
        lug.apply_transform(rot)
        out.append(lug)
    return out


print("loading tower_hollow.stl ...")
tower = trimesh.load("tower_hollow.stl")

# ---------- base ----------
print("base ...")
base = zslab(tower, -4, SEAM_LO)
plate = box(-22.7, 22.6, -20.4, 20.4, 38.0, SEAM_LO)
plate = D(plate, cyl(BAY_BORE_R, 37.5, 45.5))
plate = D(plate, bayonet_negative())
base = U([base, plate])
base = D(base, cyl(BAY_BORE_R, 41.8, 45.5))
base = keep_main(base)
base.export("tower_base.stl")
print("  base:", len(base.faces), "faces, watertight:", base.is_watertight)

# ---------- mid ----------
print("mid ...")
mid = zslab(tower, SEAM_LO + 0.2, SEAM_HI)
skirt = D(cyl(BAY_BORE_R - BAY_CLR, 38.6, SEAM_LO + 2.0),
          cyl(BAY_BORE_R - BAY_CLR - SKIRT_WALL, 37.0, SEAM_LO + 3.0))
collar = D(box(-18.6, 18.5, -16.4, 16.4, SEAM_LO + 0.2, SEAM_LO + 1.8),
           cyl(BAY_BORE_R - BAY_CLR - SKIRT_WALL, 37.0, SEAM_LO + 3.0))
ring = female_ring(RING_Z[0], RING_Z[1] - RING_Z[0])
mid = U([mid] + lugs() + [skirt, collar, ring])
mid = keep_main(mid)
mid.export("tower_mid.stl")
print("  mid:", len(mid.faces), "faces, watertight:", mid.is_watertight)

# ---------- cap ----------
print("cap ...")
cap_crown = zslab(tower, SEAM_HI + 0.2, 209)
plug = male_plug(PLUG_Z[0], PLUG_Z[1] - PLUG_Z[0])
# interior fill: welds plug->skin, plugs crown windows (rev 6), anchors spire
FILL = [(-11.3, 9.1, -10.2, 10.2, SEAM_HI + 0.2, 163),
        (-10.0, 7.8, -10.6, 10.6, 163, 176),
        (-8.3, 6.1, -7.8, 7.8, 176, 185),
        (-6.6, 4.4, -6.0, 6.0, 185, 196),
        (-4.9, 2.7, -4.1, 4.1, 196, 206)]
SPIRE = [(0.0, 203), (3.6, 203), (2.6, 210), (1.9, 217), (1.4, 225),
         (1.0, 234), (0.7, 243), (0.0, 250)]
spire = creation.revolve(SPIRE, sections=64)
spire.apply_translation((*SHAFT_C, 0))
cap = U([cap_crown, plug] + [box(*f) for f in FILL] + [spire])
cap = keep_main(cap)
cap.export("tower_cap.stl")
print("  cap:", len(cap.faces), "faces, watertight:", cap.is_watertight)

# ---------- coupons ----------
print("coupons ...")
cp_base = D(cyl(BAY_BORE_R + 5, 38.0, SEAM_LO), cyl(BAY_BORE_R, 37.5, 45.5))
cp_base = D(cp_base, bayonet_negative())
cp_base.apply_translation((0, 0, -38.0))
cp_mate = U([D(cyl(BAY_BORE_R - BAY_CLR, 38.6, 50.0),
               cyl(BAY_BORE_R - BAY_CLR - SKIRT_WALL, 37.0, 51.0))] + lugs())
cp_mate.apply_translation((45, 0, -38.6))
U([cp_base, cp_mate]).export("bayonet_coupon.stl")

cp_m = U([male_plug(0.5, 10),
          D(cyl(PLUG_CORE_R + 4, -3.0, 1.0, *SHAFT_C),
            cyl(2.0, -4.0, 2.0, *SHAFT_C))])
cp_f = female_ring(0, 9)
cp_f.apply_translation((32, 0, 0))
U([cp_m, cp_f]).export("thread_coupon.stl")
print("done — validate with phase2_validate.py")
