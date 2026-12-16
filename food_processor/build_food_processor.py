"""Mini Cuisinart Custom 14-cup food processor (DFP-14BCNY), ~50 mm tall.

Four parts, two filaments:
  base   black PETG   motor base, ON / OFF-PULSE paddles, brushed-steel band,
                     threaded bowl seat (female, 1.8 mm pitch, right-hand)
  logo   gray PETG    raised "Cuisinart" letters, a second part inside the base object
  blade  black PETG   S-blade with tall hub; slides onto the bowl's center post
  bowl   gray PETG    translucent work bowl with handle and center post; threaded
                     foot screws into the base (~2 turns, clockwise to tighten)
  lid    gray PETG    lid + wide feed tube; press-fits into the bowl rim. Built as
                     lid_1/2/3 with rising crush-rib interference (number under each)

Proportions are measured off Eric's front-view product photo (815 px tall ->
50 mm, so 1 px = 0.0613 mm).

Frame: X right, Y toward the back (front face at -Y), Z up. Every part is
modelled in its print orientation (upright, flat bottom on the bed) and needs
no supports: overhangs are chamfered at 45 deg or are short bridges.

Run:  python food_processor/build_food_processor.py
Out:  food_processor/{base,logo,blade,bowl,lid_1,lid_2,lid_3}.stl, food_processor.3mf
      (2 filament slots), assembled.stl (preview only). For Eric's X2D project files run
      x2d_project.py afterwards.
"""
from __future__ import annotations

import math
import sys
import tempfile
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

SEG = 96          # circular resolution
CLR = 0.3         # radial clearance for sliding / twisting fits 

# ---------------------------------------------------------------- base ------
BASE_W, BASE_D, BASE_H = 25.7, 27.0, 18.4
BASE_R = 2.0                      # vertical corner radius
BTN_RECESS = 1.2                  # paddle area set back from front face
BTN_ZONE_TOP = 4.9
BAND_Z = (5.3, 14.5)              # brushed-steel band, proud by BAND_PROUD
BAND_PROUD = 0.35
# v4: 2.3 mm text raised 0.35 printed as squiggles -> fill the band width and raise 0.7 mm
LOGO_WIDTH, LOGO_ZC = 20.5, 9.9   # logo width (mm) and vertical centre on the steel band
LOGO_RAISE = 0.7                  # underside stepped back at 45 deg so letters print cleanly
# v5: letters are their own part in translucent gray PETG (slot 1), sunk LOGO_INSET into the
# black band for colour depth. The 45-deg ramps under each letter stay black (part of the base),
# so from the front the gray letters keep their true shape.
LOGO_INSET = 0.8

# --------------------------------------------------------------- bowl -------
DROP = 2.6                        # v3: bowl extended down this much to carry the thread
SEAT_DEPTH = DROP + 1.8           # threaded bowl bottom sits this deep in the base
BOWL_R, BOWL_WALL, BOWL_FLOOR, BOWL_H = 11.35, 1.0, 1.2 + DROP, 19.3 + DROP
BOWL_IR = BOWL_R - BOWL_WALL
LIP_R = 11.65
HUB_R, HUB_TOP = 3.6, 5.5 + DROP  # solid hub under the post (blade sleeve sits over it)
POST_R, POST_TOP = 1.6, 15.3 + DROP

# screw thread: bowl bottom = male, base seat = female (right-hand, tighten clockwise)
THREAD_P, THREAD_D = 1.8, 0.6     # pitch, depth; 45-deg flanks so it prints upright cleanly
THREAD_CREST = 0.2
THREAD_LEN = BOWL_FLOOR           # threaded length on the bowl (= solid floor)
THREAD_CLR = 0.3                  # radial clearance, PETG on PETG
HANDLE_DEG = 45.0                 # back-right when screwed home

# ---------------------------------------------------------------- lid -------
PLUG_H = 3.5
# v4: a plain plug at 0.1 mm clearance was too loose -> slip-fit plug + crush ribs that
# overlap the bowl wall by RIB_INTERF and shave/compress on insertion (lid still seats flush)
PLUG_R = BOWL_IR - 0.15
RIB_N, RIB_W, RIB_INTERF = 8, 0.8, 0.2
# v5 printed lids at 0.10 / 0.20 / 0.30 rib interference: 0.10 went on but could not come off,
# 0.20 and 0.30 would not go on (and v3's plain plug at 0.1 clearance was loose).
# v6: three lids in finer steps around one step smaller than 0.10. The number is recessed into
# each lid's underside; 1 is loosest. Try 2 first.
LID_FITS = {1: -0.05, 2: 0.00, 3: 0.05}
LABEL_H, LABEL_DEPTH = 6.0, 0.44  # numeral height and recess depth on the lid underside
LID_TOP = PLUG_H + 2.1
TUBE_L, TUBE_W, TUBE_H = 14.7, 8.0, 11.5
TUBE_Y = 1.0
FLANGE_GROW, FLANGE_T = 0.55, 0.5


# ------------------------------------------------------------- helpers ------
def revolve(pts, seg=SEG):
    return Manifold.revolve(CrossSection([pts]), seg)


def cyl(r, z0, z1, seg=SEG, r1=None):
    return Manifold.cylinder(z1 - z0, r, r if r1 is None else r1, seg).translate((0, 0, z0))


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def rounded_rect(w, d, r):
    return CrossSection.square((w - 2 * r, d - 2 * r), center=True).offset(
        r, quality=SEG)


def stadium(l, w):
    return rounded_rect(l, w, w / 2 - 1e-3)


def ccw(pts):
    """Return the polygon counter-clockwise (manifold drops clockwise outlines)."""
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    return pts if a > 0 else pts[::-1]


def prism_yz(pts, x0, x1):
    """Extrude a polygon given in (y, z) along X from x0 to x1."""
    pts = ccw(pts)
    m = Manifold.extrude(CrossSection([pts]), x1 - x0)          # poly in XY, along Z
    # map (x,y,z)->(z,x,y): poly-x -> world Y, poly-y -> world Z, extrude -> X
    return m.transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], float))


def prism_uz(pts, half_w, deg):
    """Polygon in (radial u, z), thickness 2*half_w tangentially, rotated to deg."""
    pts = ccw(pts)
    m = Manifold.extrude(CrossSection([pts]), 2 * half_w).translate((0, 0, -half_w))
    m = m.transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0]], float))
    return m.rotate((0, 0, deg))


def sector(r, z0, z1, a0, a1, steps=24):
    pts = [(0.0, 0.0)] + [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
                          for a in np.linspace(a0, a1, steps)]
    return Manifold.extrude(CrossSection([pts]), z1 - z0).translate((0, 0, z0))


def text_xs(text, width=None, height=None) -> CrossSection:
    """Bold text outline as a CrossSection centred on the origin, scaled to width or height."""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    from shapely.geometry import Polygon
    from shapely.geometry.polygon import orient
    tp = TextPath((0, 0), text, size=10, prop=FontProperties(family="DejaVu Sans", weight="bold"))
    shape = Polygon()
    for ring in tp.to_polygons():          # glyph outlines + counters: even-odd fill
        if len(ring) >= 3:
            shape = shape.symmetric_difference(Polygon(ring).buffer(0))
    contours = []
    for poly in getattr(shape, "geoms", [shape]):
        poly = orient(poly, 1.0)           # exterior CCW, holes CW
        contours.append(list(poly.exterior.coords)[:-1])
        contours += [list(h.coords)[:-1] for h in poly.interiors]
    xs = CrossSection(contours)
    x0, y0, x1, y1 = xs.bounds()
    k = width / (x1 - x0) if width else height / (y1 - y0)
    return xs.translate((-(x0 + x1) / 2, -(y0 + y1) / 2)).scale((k, k))


def logo(text, width, y_face, z_centre):
    """Raised bold text on a front (-Y facing) face: returns (letters, ramps).

    letters: the true glyphs, from LOGO_INSET inside the face to LOGO_RAISE proud of it (gray part).
    ramps:   stacked copies, each 0.1 mm shallower and 0.1 mm lower, minus the letters, so every
             downward-facing letter edge sits on a 45-deg black ramp (no droopy overhangs)."""
    xs = text_xs(text, width=width)

    def place(m, y_start):
        # text-x -> X, text-y -> Z, extrude -> -Y (out of the face), starting at y_start
        return m.transform(np.array([[1, 0, 0, 0], [0, 0, -1, y_start], [0, 1, 0, z_centre]], float))

    letters = place(Manifold.extrude(xs, LOGO_INSET + LOGO_RAISE), y_face + LOGO_INSET)
    steps = max(1, int(round(LOGO_RAISE / 0.1)))
    ramps = None
    for i in range(1, steps):
        depth = LOGO_RAISE * (1 - i / steps)
        drop = LOGO_RAISE * i / steps
        layer = place(Manifold.extrude(xs.translate((0, -drop)), depth + 0.1), y_face + 0.1)
        ramps = layer if ramps is None else ramps + layer
    return letters, ramps - letters


def thread_section(r_root, seg=180):
    """Cross-section of a V thread at z=0 (root radius r_root); extrude with twist for the helix."""
    d, P, crest = THREAD_D, THREAD_P, THREAD_CREST
    flank = d                         # 45-deg flanks: axial run = depth
    def prof(t):                      # tooth height vs axial position within one pitch
        t %= P
        if t < flank:
            return d * t / flank
        if t < flank + crest:
            return d
        if t < 2 * flank + crest:
            return d * (2 * flank + crest - t) / flank
        return 0.0
    pts = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        r = r_root + prof(-P * a / (2 * math.pi))
        pts.append((r * math.cos(a), r * math.sin(a)))
    return CrossSection([pts])


def thread(r_root, z0, length, z_ref=0.0):
    """Right-hand helical thread solid (root disc + teeth) from z0 to z0+length.

    The helix phase is measured from z_ref, so a female thread cut with z_ref = seat height
    meshes with a male thread built at z_ref = 0 when the bowl sits home unrotated."""
    n = max(8, int(length / THREAD_P * 96))
    m = Manifold.extrude(thread_section(r_root), length, n_divisions=n,
                         twist_degrees=360.0 * length / THREAD_P)
    return m.rotate((0, 0, 360.0 * (z0 - z_ref) / THREAD_P)).translate((0, 0, z0))


def to_trimesh(m: Manifold) -> trimesh.Trimesh:
    mesh = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3],
                           np.asarray(mesh.tri_verts), process=True)


# ----------------------------------------------------------------- parts ----
def make_base() -> tuple[Manifold, Manifold]:
    """Returns (black base body, gray logo letters)."""
    body = Manifold.extrude(rounded_rect(BASE_W, BASE_D, BASE_R), BASE_H)
    # brushed-steel band wrapping all four sides
    band_xs = rounded_rect(BASE_W + 2 * BAND_PROUD, BASE_D + 2 * BAND_PROUD, BASE_R + BAND_PROUD)
    band = Manifold.extrude(band_xs, BAND_Z[1] - BAND_Z[0] - BAND_PROUD).translate(
        (0, 0, BAND_Z[0] + BAND_PROUD))
    band = band + Manifold.extrude(rounded_rect(BASE_W, BASE_D, BASE_R), BAND_PROUD,
                                   scale_top=((BASE_W + 2 * BAND_PROUD) / BASE_W,
                                              (BASE_D + 2 * BAND_PROUD) / BASE_D)
                                   ).translate((0, 0, BAND_Z[0]))
    body = body + band
    # softened top edge: 0.4 mm 45-deg chamfer all round
    ch = 0.4
    top_cut = Manifold.extrude(rounded_rect(BASE_W + 4, BASE_D + 4, BASE_R), ch + 1) - \
        Manifold.extrude(rounded_rect(BASE_W, BASE_D, BASE_R), ch,
                         scale_top=((BASE_W - 2 * ch) / BASE_W, (BASE_D - 2 * ch) / BASE_D))
    body = body - top_cut.translate((0, 0, BASE_H - ch))
    # raised logo on the front of the steel band: gray letters sit in a pocket, black ramps under them
    letters, ramps = logo("Cuisinart", LOGO_WIDTH, -BASE_D / 2 - BAND_PROUD, LOGO_ZC)
    body = body + ramps - letters
    # set-back paddle zone at the bottom front, 45-deg chamfer into the band
    yf = -BASE_D / 2
    cut = prism_yz([(yf - 2, -1), (yf + BTN_RECESS, -1),
                    (yf + BTN_RECESS, BTN_ZONE_TOP - BTN_RECESS),
                    (yf, BTN_ZONE_TOP), (yf - 2, BTN_ZONE_TOP)],
                   -BASE_W / 2 + 1.6, BASE_W / 2 - 1.6)
    body = body - cut
    # ON / OFF-PULSE paddles
    for x0, x1 in ((-9.6, -0.3), (0.3, 9.6)):
        y_out = yf + 0.4
        body = body + prism_yz([(y_out, 2.3 + 0.8), (yf + BTN_RECESS + 0.05, 2.3),
                                (yf + BTN_RECESS + 0.05, 4.4), (y_out, 4.4)], x0, x1)
        body = body - prism_yz([(y_out - 0.1, 3.55), (y_out + 0.25, 3.75), (y_out - 0.1, 3.95)],
                               x0 + 0.6, x1 - 0.6)   # V finger groove
    # threaded bowl seat (female): male thread grown by THREAD_CLR, run past both ends
    seat_z = BASE_H - SEAT_DEPTH
    r_root_f = BOWL_R - THREAD_D + THREAD_CLR
    body = body - cyl(r_root_f + 0.01, seat_z, BASE_H + 1)
    body = body - thread(r_root_f, seat_z - THREAD_P, SEAT_DEPTH + 2 * THREAD_P, z_ref=seat_z)
    # clear the bowl's 45-deg thread run-out collar (offset by the clearance), then a plain
    # bore to the top (the bowl's chamfered foot is the lead-in)
    off = THREAD_CLR * math.sqrt(2)
    z_col = seat_z + THREAD_LEN - THREAD_D
    body = body - cyl(BOWL_R - THREAD_D + off, z_col, z_col + THREAD_D, r1=BOWL_R + off)
    body = body - cyl(BOWL_R + off, z_col + THREAD_D - 0.01, BASE_H + 0.01)
    return body, letters


def make_bowl() -> Manifold:
    shell = revolve([(0, THREAD_LEN), (BOWL_R, THREAD_LEN), (BOWL_R, 18.0 + DROP),
                     (LIP_R, 18.3 + DROP), (LIP_R, BOWL_H),
                     (BOWL_IR, BOWL_H), (BOWL_IR, BOWL_FLOOR), (0, BOWL_FLOOR)])
    hub = revolve([(0, BOWL_FLOOR - 0.01), (HUB_R, BOWL_FLOOR - 0.01), (HUB_R, HUB_TOP),
                   (POST_R, HUB_TOP + HUB_R - POST_R),
                   (POST_R, POST_TOP - 0.4), (POST_R - 0.4, POST_TOP), (0, POST_TOP)])
    # threaded foot (male), with a 45-deg lead-in chamfer at the bottom
    foot = thread(BOWL_R - THREAD_D, 0, THREAD_LEN)
    lead = revolve([(0, -0.01), (BOWL_R - THREAD_D - 0.01, -0.01), (BOWL_R + 0.1, THREAD_D + 0.1),
                    (BOWL_R + 1, THREAD_D + 0.1), (BOWL_R + 1, THREAD_LEN + 1), (0, THREAD_LEN + 1)])
    foot = foot ^ lead
    # 45-deg collar where the thread runs out under the wall (no flat overhang)
    collar = cyl(BOWL_R - THREAD_D, THREAD_LEN - THREAD_D, THREAD_LEN, r1=BOWL_R)
    bowl = shell + hub + foot + collar
    # handle (lower strut rises at 45 deg so it prints without support)
    hz = [(u, z + DROP) for u, z in [(BOWL_R - 0.35, 3.0), (15.0, 7.0), (15.0, 17.5),
                                      (BOWL_R - 0.35, 17.5), (BOWL_R - 0.35, 16.0), (13.5, 16.0),
                                      (13.5, 7.6), (BOWL_R - 0.35, 5.1)]]
    handle = prism_uz(hz, 1.25, HANDLE_DEG)
    return bowl + handle


def make_blade() -> Manifold:
    z_floor = BOWL_FLOOR
    lo = HUB_TOP - z_floor            # where bore steps in (blade frame)
    shaft_top = 13.5
    outer = revolve([(0, 0), (4.4, 0), (4.4, lo), (2.6, lo + 1.8), (2.6, shaft_top - 0.3),
                     (2.3, shaft_top), (0, shaft_top)])
    bore = revolve([(0, -1), (HUB_R + CLR, -1), (HUB_R + CLR, lo),
                    (POST_R + CLR, lo + HUB_R - POST_R), (POST_R + CLR, shaft_top + 1),
                    (0, shaft_top + 1)])
    # two swept S-blade arms, 0.8 mm thick, lying on the bowl floor
    arms = None
    for base_ang in (0.0, math.pi):
        rs = np.linspace(3.8, 9.6, 14)
        lead, trail = [], []
        for r in rs:
            th = base_ang + 0.09 * (r - 3.8)
            w = 2.2 - 1.0 * (r - 3.8) / (9.6 - 3.8)
            c, s = math.cos(th), math.sin(th)
            nx, ny = -s, c
            lead.append((r * c + nx * w / 2, r * s + ny * w / 2))
            trail.append((r * c - nx * w / 2, r * s - ny * w / 2))
        poly = trail + lead[::-1]   # counter-clockwise
        arm = Manifold.extrude(CrossSection([poly]), 0.8)
        arms = arm if arms is None else arms + arm
    return (outer + arms) - bore


def make_lid(interf=RIB_INTERF, label=None) -> Manifold:
    lid = revolve([(0, 0), (PLUG_R - 0.4, 0), (PLUG_R, 0.4), (PLUG_R, PLUG_H), (BOWL_IR, PLUG_H),
                   (LIP_R, PLUG_H + (LIP_R - BOWL_IR)), (LIP_R, LID_TOP - 0.4),
                   (LIP_R - 0.4, LID_TOP), (0, LID_TOP)])
    # crush ribs with a 45-deg lead-in at the bottom
    r_out = BOWL_IR + interf
    rib = [(PLUG_R - 0.05, 0.4), (r_out, 0.4 + r_out - PLUG_R), (r_out, PLUG_H),
           (PLUG_R - 0.05, PLUG_H)]
    for k in range(RIB_N):
        lid = lid + prism_uz(rib, RIB_W / 2, 360.0 * k / RIB_N + 22.5)
    tube = Manifold.extrude(stadium(TUBE_L, TUBE_W), TUBE_H).translate((0, TUBE_Y, LID_TOP - 0.01))
    ztop = LID_TOP + TUBE_H
    fl = stadium(TUBE_L + 2 * FLANGE_GROW, TUBE_W + 2 * FLANGE_GROW)
    flange = Manifold.extrude(stadium(TUBE_L, TUBE_W), FLANGE_GROW,
                              scale_top=((TUBE_L + 2 * FLANGE_GROW) / TUBE_L,
                                         (TUBE_W + 2 * FLANGE_GROW) / TUBE_W))
    flange = flange.translate((0, TUBE_Y, ztop - FLANGE_GROW)) + \
        Manifold.extrude(fl, FLANGE_T).translate((0, TUBE_Y, ztop))
    lid = lid + tube + flange
    # latch housing at the front edge (sits on the lid, overhangs the rim on a 45-deg chamfer)
    latch = prism_yz([(-LIP_R + 2.4, LID_TOP - 0.01), (-LIP_R + 0.1, LID_TOP - 0.01),
                      (-LIP_R - 0.5, LID_TOP + 0.6), (-LIP_R - 0.5, LID_TOP + 1.3),
                      (-LIP_R + 2.4, LID_TOP + 1.3)], -4.5, 4.5)
    lid = lid + latch
    ztop += FLANGE_T
    # large pusher outline + small pusher tube on top
    lid = lid - Manifold.extrude(stadium(TUBE_L - 2.2, TUBE_W - 2.2), 1).translate((0, TUBE_Y, ztop - 0.4))
    lid = lid - cyl(1.5, ztop - 2.5, ztop + 1).translate((3.0, TUBE_Y, 0))
    if label is not None:
        # recessed numeral on the underside, mirrored so it reads when the lid is flipped over
        num = text_xs(str(label), height=LABEL_H).mirror((1, 0))
        lid = lid - Manifold.extrude(num, LABEL_DEPTH + 0.01).translate((0, 0, -0.01))
    return lid


# ------------------------------------------------------------------ build ----
def main():
    base, letters = make_base()
    parts = {"base": base, "logo": letters, "bowl": make_bowl(), "blade": make_blade()}
    for n, interf in LID_FITS.items():
        parts[f"lid_{n}"] = make_lid(interf, label=n)
    meshes = {}
    for name, m in parts.items():
        tm = to_trimesh(m)
        assert tm.is_watertight, name
        assert tm.is_winding_consistent, name
        ext = tm.bounds[1] - tm.bounds[0]
        assert (ext < 256).all(), name
        print(f"{name:6s} {ext.round(2)} mm  vol {tm.volume:7.1f} mm3  "
              f"bodies {len(m.decompose())}")
        tm.export(HERE / f"{name}.stl")
        meshes[name] = tm
    assert (parts["base"] ^ parts["logo"]).volume() < 1e-3, "logo overlaps the base body"

    # assembled preview (bowl screwed home, middle lid)
    seat_z = BASE_H - SEAT_DEPTH
    asm = {
        "base": parts["base"],
        "logo": parts["logo"],
        "bowl": parts["bowl"].translate((0, 0, seat_z)),
        "blade": parts["blade"].translate((0, 0, seat_z + BOWL_FLOOR)),
        "lid": parts["lid_2"].translate((0, 0, seat_z + BOWL_H - PLUG_H)),
    }
    whole = trimesh.util.concatenate([to_trimesh(m) for m in asm.values()])
    whole.export(HERE / "assembled.stl")
    print("assembled height", round(whole.bounds[1][2], 2), "mm")
    for k, m in asm.items():
        to_trimesh(m).export(Path(tempfile.gettempdir()) / f"fp_asm_{k}.stl")  # for renders

    # One plate, two filaments: slot 1 = translucent gray PETG, slot 2 = black matte PETG.
    # The gray logo is a second part inside the base object.
    from multipart import ColoredModel
    cm = ColoredModel(palette=["#B0B5BA", "#0A0A0A"])
    cm.add("base", meshes["base"], slot=2, group="base")
    cm.add("logo", meshes["logo"], slot=1, group="base")
    cm.add("blade", meshes["blade"], slot=2)
    cm.add("bowl", meshes["bowl"], slot=1)
    for n in LID_FITS:
        cm.add(f"lid_{n}", meshes[f"lid_{n}"], slot=1)
    cm.write(HERE / "food_processor.3mf")
    print("wrote food_processor.3mf")


if __name__ == "__main__":
    main()
