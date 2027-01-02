"""LEVEL 7 crown joint (2026-12-31): the cap screws down flush, lined up, and doesn't rock.

    python3 phase_joint_L7.py [LOCK_DEG] [SCALE]
Run last, after phase_hanging_L7.py. Rewrites solid_body_L7_hang.stl and solid_cap.stl.
SCALE is the size it will be PRINTED at (1.28 = Eric's 128% feeder): the clearances below are in
printed mm, so a build is right for one print size only.

Why: Eric's 128% feeder left a gap and toggled with the cap lined up. Its male and female threads
were drawn in phase, so lined-up the cap was 17.5 deg short of tight and free to lift 0.76 mm; and
nothing but the loose thread held it upright. That feeder is gone, so both halves are new:
  * LANDS WITH CRUSH RIBS. A plain round land above the thread and one below it. The cap's lands
    carry small ribs RIB_INT larger than the bore (the friction fit Eric confirmed on the food
    processor lid, 2026-12-16). They squash to size, so two rings ~9 mm apart hold the cap upright
    whatever the thread's looseness. They only touch in the last ~quarter turn.
  * THREAD IN STEP WITH THE FACADE. Tight comes LOCK_DEG after lined-up in the ideal model. Every
    0.05 mm of extra plastic per surface makes that ~3.3 deg earlier; wear makes it later by as much.
    Printed test (joint_test_L7.py, 2027-01-01): lock 5 went tight ~5 deg past and lock 10 ~10 deg
    past (by eye), no rocking, so this printer adds next to nothing and the number can be used as
    drawn. 2 = just past lined-up: 0 risks a cap that stops short of lined-up, which can't be fixed by
    hand, while every degree past only leaves 0.04 mm of lift. The seat prints at the same height
    within its layer on the test and on the feeder (+0.04 mm), so the test carries over.
  * TWO starts, not four. The seam is a rectangle (30.1 x 33.9), so 2 of the old 4 ways to start the
    cap ended a quarter turn off. Now both ways end lined up. Ridges are larger, same 12 mm lead.
  * The ledge touches only along its outer RIM_W; the rest sits RELIEF higher, so support marks near
    the threads can't hold the cap up. The plug's nose is chamfered against first-layer squish.
The fill throat keeps its size (O19.3 unscaled). Nothing in the tower's joint is flatter than 45 deg;
mid_air() checks that layer by layer, because the first test print (2026-12-31) broke that rule.
"""
import sys

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold, Mesh as MMesh

SHAFT_C = (-1.06, 0.0)
SEAM, LEDGE, RING_BOT = 152.25, 152.45, 143.25   # tower rim; ledge as drawn in the old cap; ring underside
LOCK_DEG, SCALE = 2.0, 1.28
LEAD, STARTS, DEPTH = 12.0, 2, 0.9               # mm per turn; ridge height
CREST = 0.5                                      # half-width of the male ridge's crest; flanks 45 deg
# printed mm
THREAD_CLR = 0.36        # radial, per side
PLAY = 1.10              # up-down room for the ridge in its groove, both sides together
LAND_CLR, RIB_INT = 0.15, 0.05
RIB_W, RIB_RAMP, RIBS = 0.8, 0.6, 9
# unscaled mm
R_LOW, R_MINOR = 9.66, 10.02                     # lower land; tops of the female ridges
R_MAJOR = R_MINOR + DEPTH                        # bottom of the female grooves
R_UP = R_MAJOR + 0.14                            # upper land: the male ridges drop through it
Z_NOSE, Z_LOW, Z_THR, Z_UP = 142.75, 144.75, 145.11, 148.90   # nose; top of lower land; thread; upper land
DROP_LOW, DROP_UP = 0.45, 0.28                   # the cap's 45 deg steps sit this far above the tower's
MOUTH, NOSE, FILLET = 0.45, 0.45, 0.05           # chamfers: tower mouth, plug nose; under the ledge
RIM_W, RELIEF, CUT = 2.2, 0.3, 0.02
CONE_R, CONE_SLOPE = 19.5, 0.9                    # cavity ceiling: reaches the corners; mm out per mm down
HOLE_R, HOLE_TOP = 2.0, 155.75                   # core hole the old plug left in the crown
N_T, DZ = 1080, 0.08


def to_man(m):
    man = Manifold(MMesh(vert_properties=np.asarray(m.vertices, np.float32),
                         tri_verts=np.asarray(m.faces, np.uint32)))
    assert man.status().name == "NoError" and not man.is_empty(), man.status()
    return man


def to_tri(man):
    o = man.to_mesh()
    return trimesh.Trimesh(np.asarray(o.vert_properties)[:, :3], np.asarray(o.tri_verts), process=True)


def ridge(th, z, half, shift=0.0):
    """0..1 height of a 45-deg ridge, `half` wide each side at its crest, running up with +theta."""
    pitch = LEAD / STARTS
    d = (z - shift - th / (2 * np.pi) * LEAD + pitch / 2) % pitch - pitch / 2
    return np.clip(1.0 - (np.abs(d) - half) / DEPTH, 0.0, 1.0)


def female(th, z, scale=SCALE):
    """Radius of the tower's bore."""
    # the groove is the male ridge plus PLAY, all of it drawn below the seated ridge: turning the cap
    # LOCK_DEG past lined-up then brings the ridge up against the groove's roof
    play, clr = PLAY / scale, THREAD_CLR / scale
    extra = DEPTH - clr                          # radial overlap: play is measured on the 45 deg flanks
    half = CREST + play / 2 - clr
    r = R_MINOR + DEPTH * ridge(th, z, half, -play / 2)
    r = np.where(z < Z_THR, np.clip(R_MINOR - (Z_THR - z), R_LOW, R_MINOR), r)
    r = np.where(z > Z_UP, np.maximum(r, np.minimum(R_UP, R_MINOR + (z - Z_UP))), r)
    assert extra > 0.4
    return np.maximum(r, R_UP + MOUTH - (SEAM - z))


def male(th, z, lock=LOCK_DEG, scale=SCALE, ribs=True):
    """Radius of the cap's plug, cap seated and lined up."""
    clr, land = THREAD_CLR / scale, LAND_CLR / scale
    core = R_MINOR - clr
    t = th - np.radians(lock)                    # ridge drawn lock degrees short of the groove's roof
    r = core + DEPTH * ridge(t, z, CREST)
    low, up = R_LOW - land, R_UP - land
    r = np.minimum(r, np.maximum(low, low + (z - Z_LOW - DROP_LOW)))   # 45 deg growth out of the lower land
    r = np.where(z > Z_UP + DROP_UP, np.maximum(r, np.minimum(up, core + (z - Z_UP - DROP_UP))), r)
    if ribs:
        a = (th * RIBS / (2 * np.pi)) % 1.0
        for rad, z0, z1, off in ((low, Z_NOSE + 0.6, Z_LOW - 0.05, 0.0), (up, Z_UP + DROP_UP + up - core, SEAM - MOUTH + 0.1, 0.5)):
            arc = np.abs((a + off) % 1.0 - 0.5) * 2 * np.pi * rad / RIBS * scale       # printed mm from rib centre
            h = np.clip((RIB_W / 2 + RIB_RAMP - arc) / RIB_RAMP, 0, 1) * (LAND_CLR + RIB_INT) / scale
            h = np.minimum(h, np.clip(np.minimum(z - z0, z1 - z + 0.25), 0, None))     # 45 deg lead-in
            r = np.where(h > 0, np.maximum(r, rad + h), r)
    r = np.maximum(r, np.where(z > SEAM - FILLET, up + (z - SEAM + FILLET), 0))        # fillet under the ledge
    return np.minimum(r, low - NOSE + np.maximum(z - Z_NOSE, 0))


def solid(fn, z0, z1):
    """Closed solid r <= fn(theta, z) about the shaft axis."""
    n_z = int(np.ceil((z1 - z0) / DZ)) + 1
    th, zs = np.linspace(0, 2 * np.pi, N_T, endpoint=False), np.linspace(z0, z1, n_z)
    T, Z = np.meshgrid(th, zs)
    R = fn(T, Z)
    v = np.column_stack([(R * np.cos(T)).ravel(), (R * np.sin(T)).ravel(), Z.ravel()])
    v = np.vstack([v, [0, 0, z0], [0, 0, z1]])
    i, j = np.meshgrid(np.arange(n_z - 1), np.arange(N_T), indexing='ij')
    a, b = (i * N_T + j).ravel(), (i * N_T + (j + 1) % N_T).ravel()
    c, d = b + N_T, a + N_T
    k = np.arange(N_T); k2 = (k + 1) % N_T; top = (n_z - 1) * N_T
    f = np.vstack([np.column_stack([a, b, c]), np.column_stack([a, c, d]),
                   np.column_stack([k2, k, np.full(N_T, len(v) - 2)]),
                   np.column_stack([top + k, top + k2, np.full(N_T, len(v) - 1)])])
    m = to_man(trimesh.Trimesh(v, f, process=False))
    assert m.volume() > 0
    return m.translate([*SHAFT_C, 0.0])


def slab(z0, z1, r=100.0):
    return Manifold.cylinder(z1 - z0, r, r, 128).translate([*SHAFT_C, z0])


def main_part(man, lost=0.01):
    parts = sorted(man.decompose(), key=lambda m: -m.volume())
    assert sum(abs(m.volume()) for m in parts[1:]) < lost, [round(m.volume(), 3) for m in parts[:5]]
    return parts[0]


def new_body(body, scale=SCALE):
    """Fill the old thread and cut the new bore. The filler stays inside the old ring (O26.6)."""
    fill = slab(RING_BOT + 0.02, SEAM, 12.4)
    # Ceiling of the seed cavity: a cone that closes in at 48 deg all the way to the lower land. The old
    # funnel stops at r 10.99; the first joint test (2026-12-31) ran a flat ring from there to r 9.66,
    # so its four innermost loops were printed in mid-air and hung down as strings in the bore.
    z_low = RING_BOT - (CONE_R - R_LOW) / CONE_SLOPE
    block = Manifold.cube([2 * 13.3, 2 * 15.2, RING_BOT + 0.1 - z_low]).translate([SHAFT_C[0] - 13.3, -15.2, z_low])
    r_at = lambda z: R_LOW + (RING_BOT - z) * CONE_SLOPE
    cone = Manifold.revolve(CrossSection([[(0, z_low - 1), (r_at(z_low - 1), z_low - 1), (R_LOW, RING_BOT), (R_LOW, RING_BOT + 1),
                                           (0, RING_BOT + 1)]]), 256).translate([*SHAFT_C, 0])
    ceiling = block - cone
    rim = body.slice(SEAM - 0.4).offset(-0.5).extrude(0.4).translate([0, 0, SEAM - 0.4])   # was 0.15 low in places
    return main_part((body + fill + rim + ceiling) - solid(lambda t, z: female(t, z, scale), RING_BOT - 0.5, SEAM + 0.5))


def new_cap(cap, lock=LOCK_DEG, scale=SCALE):
    """Crown of the old cap (moved down onto the rim) on a new plug."""
    crown = (cap - slab(0, LEDGE + CUT)).translate([0, 0, SEAM - LEDGE - CUT])
    hole = slab(SEAM - 0.1, HOLE_TOP, HOLE_R + 0.5)
    outline = crown.slice(SEAM + 0.1)
    keep = CrossSection.circle(R_UP + MOUTH, 256).translate(list(SHAFT_C))
    pocket = (outline.offset(-RIM_W) - keep).extrude(RELIEF + 1.0).translate([0, 0, SEAM - 1.0])
    plug = solid(lambda t, z: male(t, z, lock, scale), Z_NOSE, SEAM + RELIEF + 0.3)
    return main_part((crown - pocket) + hole + plug)


def mid_air(man, scale=SCALE, layer=0.16, first=0.2, min_mm2=1.0):
    """Plastic that would be printed with nothing under it: [(z, mm2, how far it reaches)], printed mm.
    Slices like the printer does; anything more than 0.25 mm past the layer below counts. Flat areas
    that are meant to sit on supports (the cap's ledge) show up too."""
    man = man.scale([scale] * 3)
    z, top, prev, found = man.bounding_box()[2], man.bounding_box()[5], None, []
    while z < top - 1e-6:
        t = layer if prev is not None else first
        now = man.slice(z + t / 2)
        if prev is not None:
            for p in (now - prev.offset(0.25)).offset(-0.03).offset(0.03).decompose():
                if p.area() > min_mm2:
                    reach = 0.3
                    while not (p - prev.offset(reach)).is_empty() and reach < 10:
                        reach += 0.1
                    found.append((round(z / scale, 2), round(p.area(), 1), round(reach, 1)))
        prev, z = now, z + t
    return found


def fit(lock=LOCK_DEG, scale=SCALE, extra=0.0):
    """Seat in printed mm / deg with `extra` mm of surplus plastic on every thread surface
    (ribs left out: they squash; the lands' clearance is a printed, proven one). None = it never reaches the rim."""
    th, zs = np.linspace(0, 2 * np.pi, 720, endpoint=False), np.arange(Z_NOSE, SEAM, 0.02)
    T, Z = np.meshgrid(th, zs)
    e = extra / scale

    def grow(R):
        rz = np.gradient(R, zs, axis=0)
        return e * np.sqrt(1 + np.minimum(rz ** 2, 1.0)) * ((Z > Z_THR) & (Z < Z_UP + 0.1))
    F = female(T, Z, scale)
    F = np.where(Z < RING_BOT, 99.0, F - grow(F))

    def hits(turn, dz):                                          # turn = deg clockwise past lined-up
        M = lambda z: male(T + np.radians(turn), z, lock, scale, ribs=False)
        R = np.where(Z - dz > Z_NOSE, M(Z - dz), 0.0)
        return bool((R + grow(R) * (R > 0) > F + 1e-3).any())

    def travel(blocked, step, limit):
        x = 0.0
        while x < limit and not blocked(x + step):
            x += step
        return x
    if hits(0, 0):
        back = next((a for a in np.arange(0.5, 40, 0.5) if not hits(-a, 0)), None)
        return dict(stops_short_deg=back)
    return dict(tight_past_deg=round(travel(lambda a: hits(a, 0), 0.25, 60), 2),
                lift_mm=round(travel(lambda d: hits(0, d), 0.01, 2) * scale, 2),
                droop_room_mm=round(travel(lambda d: hits(0, -d), 0.01, 2) * scale, 2))


if __name__ == "__main__":
    lock = float(sys.argv[1]) if len(sys.argv) > 1 else LOCK_DEG
    scale = float(sys.argv[2]) if len(sys.argv) > 2 else SCALE
    b = to_tri(new_body(to_man(trimesh.load("solid_body_L7_hang.stl")), scale))
    c = to_tri(new_cap(to_man(trimesh.load("solid_cap.stl")), lock, scale))
    for name, m in (("body", b), ("cap", c)):
        assert m.is_watertight and len(m.split(only_watertight=False)) == 1, f"{name}: not one closed body"
    loose = mid_air(to_man(b).trim_by_plane([0, 0, 1], 120.0), scale)
    assert not loose, f"tower prints in mid-air near the joint: {loose}"
    b.export("solid_body_L7_hang.stl"); c.export("solid_cap.stl")
    print(f"joint for {scale * 100:.0f}%: tight {lock:g} deg past lined-up, {fit(lock, scale)}")
