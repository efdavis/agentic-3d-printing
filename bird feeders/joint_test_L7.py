"""Small print that proves the crown joint (phase_joint_L7.py) before a 15 h feeder (2026-12-31).

    python3 joint_test_L7.py [--base-only] TEMPLATE.3mf BUILD_DIR OUT.3mf [SCALE]
--base-only prints just the tower slice, for caps that are already printed.
One slice of the real tower (its top ~10 mm) and two slices of the real cap (plug + 3.5 mm of
crown), numbered 1 and 2, at the size, layer height, filament and supports of the feeder itself.
They differ only in LOCKS: how far past lined-up the thread goes tight in the ideal model. Print
error brings that back by ~3.3 deg per 0.05 mm of extra plastic, so between them they cover 0 to
0.15 mm. Use the lowest number that still reaches lined-up; how far past it goes sets LOCK_DEG for
the full feeder.
BUILD_DIR holds the body and cap from before phase_joint (body_L7_clr*.stl, cap_L7.stl).
"""
import sys
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath

import phase_joint_L7 as J
from feeder_x2d_project import BED, CAP_OVERRIDES, write_project

LOCKS = (5.0, 10.0)
Z_CUT, CROWN = 142.0, 3.5          # tower slice starts here; crown left on each cap slice (unscaled)
DIGIT, RAISE = 13.0, 0.8           # printed mm
# the real tower gets no supports under its thread ring (they'd have to stand on the plate); without
# this the slice would, because here the plate is right below
TOWER_OVERRIDES = {"enable_support": "0"}


def digit(text, scale):
    path = TextPath((0, 0), text, size=DIGIT / 0.73 / scale, prop=FontProperties(family="DejaVu Sans", weight="bold"))
    rings = [np.asarray(p[:-1], float) for p in path.to_polygons()]
    assert len(rings) == 1                      # 1, 2, 3 are single outlines; font outlines run clockwise
    cs = CrossSection([rings[0][::-1]])
    assert cs.area() > 5
    x0, y0, x1, y1 = cs.bounds()
    return cs.translate([J.SHAFT_C[0] - (x0 + x1) / 2, -(y0 + y1) / 2])


def mark_top(tower, scale):
    """TOP sunk 0.5 mm into the rim on both long sides, so nobody has to guess which way up it goes."""
    path = TextPath((0, 0), "TOP", size=5.4 / 0.73 / scale, prop=FontProperties(family="DejaVu Sans", weight="bold"))
    cs = CrossSection([np.asarray(p[:-1], float)[::-1] for p in path.to_polygons()])
    x0, y0, x1, y1 = cs.bounds()
    word = cs.translate([-(x0 + x1) / 2, 12.0 - y0]).extrude(2.0).translate([0, 0, J.SEAM - 0.5 / scale])
    assert 12.0 + y1 - y0 < 16.5
    for a in (0, 180):
        tower = tower - word.rotate([0, 0, a]).translate([*J.SHAFT_C, 0])
    return J.main_part(tower)


def pieces(build_dir, scale):
    body = J.to_man(trimesh.load(next(iter(sorted(Path(build_dir).glob("body_L7_clr*.stl"))))))
    cap = J.to_man(trimesh.load(Path(build_dir) / "cap_L7.stl"))
    tower = J.main_part(J.new_body(body, scale) - J.slab(-10, Z_CUT), lost=5.0)
    loose = J.mid_air(tower, scale)
    assert not loose, f"tower slice prints in mid-air: {loose}"
    tower = mark_top(tower, scale)
    top = J.SEAM + CROWN
    caps = []
    for n, lock in enumerate(LOCKS, 1):
        c = J.new_cap(cap, lock, scale) ^ J.slab(100, top)
        caps.append(J.main_part(c + digit(str(n), scale).extrude(RAISE / scale + 0.2).translate([0, 0, top - 0.2])))
    return tower, caps


if __name__ == "__main__":
    base_only = "--base-only" in sys.argv
    tpl, build_dir, out, *rest = [a for a in sys.argv[1:] if a != "--base-only"]
    scale = float(rest[0]) if rest else J.SCALE
    tower, caps = pieces(build_dir, scale)
    plate = []
    caps = [] if base_only else caps
    for dx, name, man in zip((0,) if base_only else (-52, 0, 52), ["tower top", "cap 1", "cap 2"], [tower, *caps]):
        m = J.to_tri(man)
        m.apply_translation([-J.SHAFT_C[0], 0, -m.bounds[0, 2]])
        m.apply_scale(scale)
        m.export(Path(out).with_name(name.replace(" ", "_") + ".stl"))
        plate.append((name, m, name.replace(" ", "_") + ".stl", CAP_OVERRIDES if "cap" in name else TOWER_OVERRIDES,
                      BED / 2 + dx, BED / 2))
    write_project(Path(tpl), [plate], Path(out))
    for lock in LOCKS:
        print(f"cap lock {lock:g}:", {e: J.fit(lock, scale, e) for e in (0.0, 0.05, 0.1, 0.15)})
