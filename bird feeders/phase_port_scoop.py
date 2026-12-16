"""ANGLED SCOOP ports — all six: L2 sides (gated first), then L1 + L3 front/back.

    python3 phase_port_scoop.py        (reads solid_body.stl, untouched)

Output: solid_body_6scoop.stl  (body + 6 scoop ports + 6 pegs + open doors)

Port redesign per PORT_REDESIGN.md (2026-09-04 print test: level bores drained,
interior visors jammed the pour — both concepts dead). This build:

- OUTER OPENING UNCHANGED: the approved teardrop (circle z43.75-57.75 Ø14,
  45° arch to z60.65) on the channel faces. The tunnel is the same 2D profile
  SHEAR-SWEPT at 40° rising outward — a shear leaves every vertical
  cross-section (incl. the facade plane) exactly the drawn profile.
- TUNNEL floor climbs 40° toward the outside (black oil repose ~30-38° →
  cannot gravity-drain). Run ≈ 8.4mm (2.93 wall + 5.5 boss).
- BOSS: wall-hugging wedge = (sheared teardrop+2.2mm prism) ∩ (side-profile
  prism). 50° under-chamfer (prints support-free upright), 55° shed-roof top
  (sheds poured seed into the column — no shelf), tip at 5.5mm protrusion →
  facing tips leave an 8.94mm clear vertical channel (spec ≥8mm).
- BAFFLE: the bore stops at z43.0 for y_local > -6.7, leaving a 2.2mm-thick
  lip hanging from the roof. Mouth = z36.68-43.0 at the tip face; 43.0 is
  0.75mm BELOW the aperture's bottom lip (43.75), so every straight line from
  the seed column to outside RISES going outward. No visor anywhere.
- Probed 2026-09-04: channel wall is continuous z~22-54 (inner x 9.87-9.97,
  outer 12.90) — chamfer root (z28.4) and mouth (z36.7) are on real wall.

Gates (asserts below): pour test (throat rays reach the floor), spill test
(no downward-sloping ray from column to outside), print test (no shallow
upward faces added in the cavity), watertight.

L2 pegs (z28.75) and the open-door drainage are carried over verbatim from
phase_port_sample.py. L1/L3 scoops come after this sample passes the user gate.
"""
import numpy as np
import trimesh
from trimesh import boolean, creation, transformations as tf
from shapely.geometry import Point, Polygon as ShpPoly

from manifold3d import Manifold, Mesh as MMesh, Error

# Booleans go through manifold3d DIRECTLY (2026-09-06): the widened body's
# STL reloads with a few float32 rim slivers that trip trimesh's is_volume
# pre-flight guard in trimesh.boolean — but Manifold() itself accepts and
# welds the mesh (status NoError). Same engine, minus the false rejection.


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


TILT = 40.0                       # tunnel rise, degrees from horizontal
TAN = np.tan(np.radians(TILT))    # 0.8391
# 2026-09-06 rev2 (pattern-true translate widen): walls AND cavity are now
# per-side — see SIDES (rot, wall_out, wall_in). Boss tips keep the specced
# 5.5mm protrusion; the wider cavity leaves an 11.6mm clear pour channel.
PROTRUDE = 5.5
S_PORT_Z, S_PORT_R = 50.75, 7.0   # approved teardrop: circle z43.75-57.75
APEX_Z = 60.65
BAFFLE_Y, BAFFLE_Z = -6.7, 43.0   # bore stops above z43 inward of y=-6.7


def D(a, b):
    return _to_tri(_to_man(a) - _to_man(b))


def U(ms):
    out = _to_man(ms[0])
    for m in ms[1:]:
        out = out + _to_man(m)
    return _to_tri(out)


def I(ms):
    out = _to_man(ms[0])
    for m in ms[1:]:
        out = out ^ _to_man(m)
    return _to_tri(out)


def keep_main(m):
    bodies = sorted(m.split(only_watertight=False), key=lambda b: -len(b.faces))
    if len(bodies) > 1:
        print(f"  dropping {len(bodies)-1} debris bodies")
    return bodies[0]


def fix(m):
    if m.volume < 0:
        m.invert()
    return m


def yrod(r, length, center, tilt_deg=0.0, sections=64):
    c = creation.cylinder(radius=r, height=length, sections=sections)
    c.apply_transform(tf.rotation_matrix(np.pi / 2, (1, 0, 0)))
    if tilt_deg:
        c.apply_transform(tf.rotation_matrix(np.radians(tilt_deg), (1, 0, 0)))
    c.apply_translation(center)
    return c


def rz(m, deg):
    m2 = m.copy()
    m2.apply_transform(tf.rotation_matrix(np.radians(deg), (0, 0, 1)))
    return m2


def ymirror(m):
    m2 = m.copy()
    m2.apply_transform(np.diag([1.0, -1.0, 1.0, 1.0]))
    return fix(m2)


def yprism(poly, y0, length):
    """Extrude a shapely poly drawn in (x, z) along +y from y0."""
    p = trimesh.creation.extrude_polygon(poly, length)
    p.apply_transform(np.array([[1., 0., 0., 0.],
                                [0., 0., 1., y0],
                                [0., 1., 0., 0.],
                                [0., 0., 0., 1.]]))
    return fix(p)


def xprism(poly, x0, length):
    """Extrude a shapely poly drawn in (y, z) along +x from x0."""
    p = trimesh.creation.extrude_polygon(poly, length)
    p.apply_transform(np.array([[0., 0., 1., x0],
                                [1., 0., 0., 0.],
                                [0., 1., 0., 0.],
                                [0., 0., 0., 1.]]))
    return fix(p)


body = trimesh.load("solid_body.stl")
_to_man(body)      # proves manifold3d accepts it; raises otherwise
print("body:", len(body.faces), "faces (manifold-verified)")

# ---- teardrop profile (identical outline to the approved ports)
teardrop = Point(0.0, S_PORT_Z).buffer(S_PORT_R, quad_segs=24).union(
    ShpPoly([(-4.95, 55.70), (4.95, 55.70), (0.0, APEX_Z)]))

# Per-side walls (2026-09-06 side-channel fill): the straight column's side
# faces sit at +X 13.82 / -X -15.93 (symmetric about the shaft axis -1.06).
# Each side gets its own local frame (wall_out differs); the thicker walls
# LENGTHEN the tunnels — the mouth drops lower and gets taller. Cavity-side
# geometry (tip, roof, baffle, protrusion) is unchanged from the approved
# pattern. rz(+90) puts the local -Y face on +X; rz(-90) on -X.
TAN50 = np.tan(np.radians(50.0))
# wall planes = MEASURED on the rev-3 body (ray probes 2026-09-13, real
# spliced/stacked facade; outermost pier face, z44-60): lane faces
# +X 13.96 / -X -16.09, cavity walls 10.99 / -13.12 (wall 2.97 both sides)
TAN55 = np.tan(np.radians(55.0))


def scoop_front(zc, r, wout, win, x_c):
    """Scoop on the FRONT (-Y) face; ymirror() it for the back. Local = world."""
    lip, apex, s45 = zc - r, zc + r * np.sqrt(2.0), r / np.sqrt(2.0)
    td = Point(0.0, zc).buffer(r, quad_segs=24).union(
        ShpPoly([(-s45, zc + s45), (s45, zc + s45), (0.0, apex)]))
    tip = -(win - PROTRUDE)
    sh = np.eye(4)
    sh[2, 1] = -TAN
    sh[2, 3] = -TAN * wout                      # z' = z - TAN*(y + wout)
    bore = yprism(td, -(wout + 0.9), (wout + 0.9) - (abs(tip) - 2.7))
    bore.apply_transform(sh)
    bore = fix(bore)
    baffle_y, baffle_z = tip - 2.2, lip - 0.75   # 2.2mm lip hanging at the tip
    # lip underside chamfered 50°, rising INWARD from its outer edge
    # (2026-09-14): flat, it was a 2.2 x 13-15mm ceiling over the mouth —
    # a bridge longer than Bambu's 10mm tree-support limit, inside the
    # cavity (ceiling scan: 4.4-6.4mm overhang). The lowest edge, which the
    # seed must pass under, stays at lip - 0.75, so the spill geometry holds.
    keep = xprism(ShpPoly([(baffle_y, baffle_z), (baffle_y + 5.0, baffle_z + 5.0 * TAN50),
                           (baffle_y + 5.0, apex + 12.0), (baffle_y, apex + 12.0)]),
                  -(r + 4.0), 2 * r + 8.0)
    bore = D(bore, keep)
    # apex rounded 2.8 (not 2.2) so the 55° roof cuts the sweep everywhere;
    # at 2.2 the sweep's rounded crown (~40°) was the boss top for the first
    # ~0.5mm off the wall — a ~2.5mm² seed shelf on every port.
    # KEEL (2026-09-17, user: "instead of an overhang, filled in from the
    # bottom"): full-width solid below the tunnel's centre line, so the boss
    # underside is the side profile's 50° under-chamfer running down to the
    # wall — a solid corbel — not the 2.2mm floor plate's 40° underside
    # hanging over the cavity.
    keel = ShpPoly([(-(r + 2.2), zc - 40.0), (r + 2.2, zc - 40.0),
                    (r + 2.2, zc), (-(r + 2.2), zc)])
    sweep = yprism(td.buffer(2.2, quad_segs=16).union(
        Point(0.0, apex).buffer(2.8, quad_segs=16)).union(keel),
        -(wout - 0.7), (wout - 0.7) - (abs(tip) - 1.1))
    sweep.apply_transform(sh)
    sweep = fix(sweep)
    mouth_bot = lip - TAN * (wout - abs(tip))
    tip_bot = mouth_bot - 1.72
    cham_root = tip_bot - (win - abs(tip)) * TAN50
    root_y = wout - 1.4
    root_bot = cham_root - (root_y - win) * TAN50
    roof_w = apex - TAN * (wout - win) + 2.4     # 2.4 over the tunnel apex at the wall
    roof_t = roof_w - TAN55 * (win - abs(tip))   # 55° shed roof down to the tip
    side = xprism(ShpPoly([(-root_y, root_bot), (-win, cham_root), (tip, tip_bot),
                           (tip, roof_t), (-win, roof_w), (-root_y, roof_w)]),
                  -(r + 2.2), 2.0 * (r + 2.2))
    boss = I([sweep, side])
    for m in (boss, bore):
        m.apply_translation((x_c, 0.0, 0.0))
    return boss, bore, dict(lip=lip, apex=apex, tip=tip, mouth=(mouth_bot, baffle_z),
                            cham_root=cham_root, roof_w=roof_w)


SIDES = [(90.0, 13.96, 10.99, 9.86), (-90.0, 16.09, 13.12, 9.20)]
# 4th value: the tier-1 cavity wall under the lane (probed z36/40) — where the
# body's 45° widening chamfer starts stepping out toward the lane wall

adds, cuts, tips, SP_INFO = [], [], [], []
for rot, wout, win, core1 in SIDES:
    WALL_IN = -win
    TIP = -(win - PROTRUDE)
    tips.append(abs(TIP))
    # 2026-09-13: L2 now uses scoop_front() like L1/L3. The old absolute
    # baffle (bore stopped above z43 only inward of local y=-6.7) sat PAST the
    # -X tip (-7.62) on the thicker -X wall — no baffle at all there, a ~17mm
    # tall open mouth, and 830 escape rays once the spill test was made signed.
    # The outer aperture is identical (same teardrop, shear and wall plane).
    boss, bore, info = scoop_front(S_PORT_Z, S_PORT_R, wout, win, 0.0)
    SP_INFO.append(info)
    print(f"  side rz{rot:+.0f} (wall {wout}/{win}): boss {boss.volume:.0f}mm3, "
          f"mouth z{info['mouth'][0]:.1f}-{info['mouth'][1]:.1f}, tip at {info['tip']:.2f}")
    adds.append(rz(boss, rot))
    cuts.append(rz(bore, rot))
    # TREAD COVERS (2026-09-13): the body's widening chamfer (split,
    # footprint()) steps the cavity out from the tier-1 wall to the lane wall
    # in 0.8mm stairs; beside the boss (|y| 9.2-9.9, the channel edges) the
    # flat treads were exposed shelves (shelf gate 5.7mm2). A 60° wedge over
    # those strips: its sloped top sheds seed (nz 0.5, not a shelf) and it
    # only adds material inside the cavity — invisible, can't open a leak.
    tip_y, wall_y = -(core1 - 0.1), WALL_IN - 0.15
    top_z = 41.8 + (abs(wall_y) - abs(tip_y)) * np.tan(np.radians(60.0))
    tread_cover = ShpPoly([(wall_y, 41.8), (wall_y, top_z), (tip_y, 41.8)])
    for x0 in (-10.4, 8.8):
        adds.append(rz(xprism(tread_cover, x0, 1.6), rot))

# ---- L2 pegs, verbatim from phase_port_sample.py (z28.75, 12° up)
t = np.radians(12)
s_peg_c = (0.0, -10.9 - 18.5 * np.cos(t), 28.75 + 18.5 * np.sin(t))
s_peg = yrod(3.5, 37.0, s_peg_c, -12.0)

# ---- open-door drainage, verbatim from phase_port_sample.py
door_front = yprism(ShpPoly([(-8.1, 0.5), (-4.4, 0.5), (-4.4, 6.3),
                             (-4.9, 8.0), (-6.25, 8.45), (-7.6, 8.0),
                             (-8.1, 6.3)]), -24.0, 5.5)
door_left = xprism(ShpPoly([(-1.35, 0.5), (1.35, 0.5), (1.35, 6.5),
                            (0.9, 8.1), (0.0, 8.4), (-0.9, 8.1),
                            (-1.35, 6.5)]), -26.5, 6.9)

# ============ L1 + L3 front/back scoops (2026-09-13, user: "add the ports back
# like the other tower") — the 6-port layout from PORT_REDESIGN.md's keep list:
# L1 base-block front/back Ø18 (circle z21-39, x=0), L3 column front/back Ø14
# (circle z89-103, x=-1.06). Same scoop concept as L2, but the baffle and roof
# are derived from each port's own tip and apex (L2 keeps its gated constants).


# name, circle center z, radius, wall out / in (probed 2026-09-13), face center x
FRONT_PORTS = [("L1", 30.0, 9.0, 23.14, 20.37, 0.0),
               ("L3", 96.0, 7.0, 16.93, 14.05, -1.06)]
FP = {}
for name, zc, r, wout, win, x_c in FRONT_PORTS:
    boss, bore, info = scoop_front(zc, r, wout, win, x_c)
    FP[name] = dict(info, zc=zc, r=r, wout=wout, win=win, x_c=x_c)
    print(f"  {name} front/back (wall {wout}/{win}): boss {boss.volume:.0f}mm3, "
          f"mouth z{info['mouth'][0]:.1f}-{info['mouth'][1]:.1f}, "
          f"tip at |y| {abs(info['tip']):.2f}")
    adds += [boss, ymirror(boss)]
    cuts += [bore, ymirror(bore)]

# pegs, PORT_REDESIGN "keep": L1 axis z6 (root 0.6mm shy of the cavity), L3 axis
# z68 on the tier-3 face (root 0.45mm shy of the cavity); 12° up, Ø7
l1_peg = yrod(3.5, 37.0, (0.0, -21.0 - 18.5 * np.cos(t), 6.0 + 18.5 * np.sin(t)), -12.0)
l3_peg = yrod(3.5, 37.0, (-1.06, -14.65 - 18.5 * np.cos(t), 68.0 + 18.5 * np.sin(t)), -12.0)
adds += [l1_peg, ymirror(l1_peg), l3_peg, ymirror(l3_peg)]

# front-door DRAIN CHANNEL: the front L1 boss sits on the cavity floor right over
# the front door's 0.45mm weep slot (x -7.6..-4.9, y -20.4..-18.5) and would seal
# it. A 2.7mm-wide channel with a 45° pointed roof (self-supporting) runs under
# the boss from the slot out past its tip: water still reaches the door, and the
# 2.25mm headroom keeps sunflower seed out.
drain = yprism(ShpPoly([(-7.6, 7.95), (-4.9, 7.95), (-4.9, 8.4), (-6.25, 9.75),
                        (-7.6, 8.4)]), -20.6, 7.1)
cuts.append(drain)

adds += [rz(s_peg, 90), rz(s_peg, -90)]
cuts += [door_front, door_left]
out = keep_main(D(U([body] + adds), U(cuts)))
# watertightness: manifold3d guarantees its boolean output is manifold; the
# float32 round-trip can leave a couple of sub-10µm slivers at the seam
# mouth rim (z~152.25) that flip trimesh's strict is_watertight. Accept
# ONLY that known-benign case: manifold must accept the mesh, and any odd
# edges must be few and confined to the rim ring. Real holes still fail.
_to_man(out)
if not out.is_watertight:
    eu, ec = np.unique(out.edges_sorted, axis=0, return_counts=True)
    bad = eu[ec != 2]
    # acceptance is LENGTH-based (2026-09-06): real holes have perimeter;
    # float32 round-trip slivers are sub-50µm hairlines. The translate-union
    # shaft puts them mid-shaft, not just at the seam rim, so location is
    # no longer a valid criterion. manifold3d must still accept the mesh.
    L = (np.linalg.norm(out.vertices[bad[:, 0]] - out.vertices[bad[:, 1]],
                        axis=1) if len(bad) else np.array([]))
    print(f"  note: {len(bad)} sliver edges, max length "
          f"{L.max() if len(L) else 0:.4f}mm")
    assert len(bad) <= 8 and (len(L) == 0 or L.max() < 0.05), \
        "mesh defects beyond sliver class — investigate, do not ship"
out.export("solid_body_6scoop.stl")
print("solid_body_6scoop.stl:", len(out.faces), "faces, manifold-verified")

# ================= GATES =================
ray = out.ray
print("\n--- GATE 1: pour test (vertical rays, throat Ø19.2 @ (-1.1,0) z140) ---")
# throat widened with the 2026-09-06 x1.3 tower widening (was Ø14.9/r7.0)
pts = []
for gx in np.arange(-10.0, 8.2, 0.7):
    for gy in np.arange(-8.9, 9.0, 0.7):
        if (gx + 1.1) ** 2 + gy ** 2 <= 8.8 ** 2:
            pts.append((gx, gy, 140.0))
pts = np.array(pts)
inside = out.contains(pts)          # keep only rays starting in cavity air
pts = pts[~inside]
loc, ridx, _ = ray.intersects_location(pts, np.tile((0., 0., -1.), (len(pts), 1)),
                                       multiple_hits=False)
first_z = np.full(len(pts), -1.0)
first_z[ridx] = loc[:, 2]
clear = (first_z >= 0) & (first_z < 15.0)     # reached the z8 floor region
frac = clear.sum() / len(pts)
print(f"  {len(pts)} throat rays, {clear.sum()} reach the floor -> {frac:.0%}")
channel = tips[0] + tips[1]
print(f"  clear channel between scoop tips: {channel:.2f}mm (spec >=8)")
assert frac >= 0.5, f"pour test failed: only {frac:.0%} of rays reach the floor"
assert channel >= 8.0
for name, info in FP.items():
    print(f"  {name} front/back tips leave a {2 * abs(info['tip']):.1f}mm clear channel")
    assert 2 * abs(info["tip"]) >= 8.0

# Spill + shelf run on per-port CROPS of the body (2026-09-13): long oblique
# rays through the full 1.2M-face mesh made trimesh's ray broad phase drag in
# most of the mesh per ray (2h+, 23GB). Each spill crop runs from outside the
# facade to 1mm past the boss tip and gets a CAP plate there, so any ray that
# gets past the tip (toward or across the column) hits the cap = escape.
OUT_MAN = _to_man(out)
ENV_MAN = _to_man(trimesh.load("chrysler_solid_wide.stl"))   # building envelope
PORTS = []
for (rot, wout, win, core1), inf in zip(SIDES, SP_INFO):
    PORTS.append(dict(inf, name=f"L2 {'+X' if rot > 0 else '-X'}", A=0,
                      s=1.0 if rot > 0 else -1.0, L=1, lc=0.0, r=S_PORT_R,
                      wout=wout, win=win))
for nm, inf in FP.items():
    for s in (-1.0, 1.0):
        PORTS.append(dict(inf, name=f"{nm} {'back' if s > 0 else 'front'}", A=1,
                          s=s, L=0, lc=inf["x_c"]))


def box_m(p, a0, a1, half, z0, z1):
    lo, hi = [0.0, 0.0, z0], [0.0, 0.0, z1]
    lo[p["A"]], hi[p["A"]] = sorted([p["s"] * a0, p["s"] * a1])
    lo[p["L"]], hi[p["L"]] = p["lc"] - half, p["lc"] + half
    return Manifold.cube([hi[i] - lo[i] for i in range(3)]).translate(lo)


print("\n--- GATE 2: spill test (no downward-sloping ray column->outside) ---",
      flush=True)
fails = 0
for p in PORTS:
    ta = abs(p["tip"])
    z0, z1 = p["mouth"][0] - 4.0, p["apex"] + 5.0
    cm = _to_tri((OUT_MAN ^ box_m(p, ta - 1.0, p["wout"] + 2.0, p["r"] + 5.0, z0, z1))
                 + box_m(p, ta - 1.0, ta - 0.9, p["r"] + 5.0, z0, z1))
    origins, dirs = [], []
    for a in np.arange(-p["r"], p["r"] + 0.01, 1.0):
        for zz in np.arange(p["lip"] - 1.0, p["apex"] + 0.5, 1.0):
            for el in np.arange(0.0, 51.0, 5.0):
                for az in (-30.0, 0.0, 30.0):
                    e, aa = np.radians(el), np.radians(az)
                    o, d = [0.0, 0.0, zz], [0.0, 0.0, np.sin(e)]
                    o[p["A"]] = p["s"] * (p["wout"] + 0.7)
                    o[p["L"]] = p["lc"] + a
                    d[p["A"]] = -p["s"] * np.cos(e) * np.cos(aa)
                    d[p["L"]] = np.cos(e) * np.sin(aa)
                    origins.append(o)
                    dirs.append(d)
    origins, dirs = np.array(origins), np.array(dirs)
    loc, ridx, _ = cm.ray.intersects_location(origins, dirs, multiple_hits=False)
    esc = int((p["s"] * loc[:, p["A"]] < ta - 0.85).sum())
    nohit = len(origins) - len(set(ridx.tolist()))
    fails += esc
    print(f"  {p['name']:9s}: {len(origins)} rays, {esc} escape paths "
          f"({nohit} left the crop without a hit)", flush=True)
assert fails == 0, f"spill test failed: {fails} escape rays"
print(f"  tunnel floors rise {TILT:.0f}° (spec >=35°); every mouth top sits "
      "0.75mm below its aperture's bottom lip")

print("\n--- GATE 3: shelf test (shallow upward faces EXPOSED to the pour) ---",
      flush=True)
# The 40° tunnel floor is intentionally <50° but sits under the tunnel ceiling
# — only faces a falling seed can actually land on count as shelves.
tot = {}
for p in PORTS:
    ta = abs(p["tip"])
    z_lo = max(p["cham_root"] - 2.0, 8.5)             # the cavity floor is not a shelf
    z_hi = p["roof_w"] + 3.0
    bx = box_m(p, ta - 2.0, p["win"] + 1.0, p["r"] + 4.0, z_lo - 0.5, z_hi + 31.0)
    cm = _to_tri(OUT_MAN ^ bx)
    cen, nrm, areas = cm.triangles_center, cm.face_normals, cm.area_faces
    u = p["s"] * cen[:, p["A"]]
    sel = ((u > ta - 1.5) & (u < p["win"] + 0.5) &
           (np.abs(cen[:, p["L"]] - p["lc"]) < p["r"] + 3.5) &
           (cen[:, 2] > z_lo) & (cen[:, 2] < z_hi) &
           (nrm[:, 2] > np.cos(np.radians(50.0))))
    idx = np.where(sel)[0]
    exposed = outside_a = 0.0
    if len(idx):
        orig = cen[idx] + np.array([0.0, 0.0, 0.15])
        loc, ridx, _ = cm.ray.intersects_location(
            orig, np.tile((0., 0., 1.), (len(idx), 1)), multiple_hits=False)
        dist = np.full(len(idx), 1e9)
        dist[ridx] = loc[:, 2] - orig[ridx][:, 2]
        exp = idx[dist > 30.0]
        if len(exp):
            # count only INTERIOR faces (the air above them lies inside the
            # building envelope): L1's window reached the tier-1 roof ledge
            # OUTSIDE the building — 30-39mm² of "shelf" that holds no seed
            inside = _to_tri(ENV_MAN ^ bx).contains(cen[exp] + 0.3 * nrm[exp])
            exposed = float(areas[exp][inside].sum())
            outside_a = float(areas[exp][~inside].sum())
    lvl = p["name"].split()[0]
    tot[lvl] = tot.get(lvl, 0.0) + exposed
    print(f"  {p['name']:9s}: shallow upward faces {areas[idx].sum():6.1f}mm², "
          f"{exposed:.2f}mm² exposed inside (+{outside_a:.2f} on the exterior)", flush=True)
for lvl, a in tot.items():
    assert a < 5.0, f"{lvl} shelf test failed: {a:.1f}mm² exposed"
print("  roofs 55°, under-chamfers 50°, baffle lips 2.2mm — by construction")
print("\nALL GATES PASSED")
