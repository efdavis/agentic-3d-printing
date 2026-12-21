"""One-command level-7 rebuild for a chosen thread clearance.

    python3 rebuild_L7.py 0.40            # one clearance
    python3 rebuild_L7.py 0.30 0.40 0.50  # all three thread_ladder rings

For each clearance C (radial, per side) it makes build_L7_clrC/ next to this
script and runs, in that folder:
    phase_solid_split_L7.py  (THREAD_CLR=C)  -> solid_body.stl + solid_cap.stl
    phase_spire_L7.py                        -> solid_cap.stl, needle trimmed (2026-12-21)
    phase_port_scoop_L7.py                   -> solid_body_L7.stl (6 scoop ports)
    phase_hanging_L7.py                      -> solid_body_L7_hang.stl (cord lugs)
then checks the result and writes print-ready copies:
    build_L7_clrC/body_L7_clrC.stl   (the tower: ports, lugs, female thread)
    build_L7_clrC/cap_L7.stl         (crown + short spire point, male thread; same for every C)

Checks (any failure exits non-zero):
  * body and cap are closed manifolds
  * body and cap do not overlap anywhere (assembled, as printed)
  * seal: with the throat, the six port mouths and the two doors plugged, the
    seed cavity is its own closed shell (>= 50 ml), i.e. no leak paths
  * thread: closest approach between the cap's plug and the body's ring,
    sampled over the threaded band. Must be >= 0.8 * C.

Needs chrysler_solid_wide.stl (licensed, Mac only) in this folder, plus
python3 with numpy, trimesh, manifold3d, shapely. About 30 s per clearance,
peak ~2.9 GB RAM (measured 2026-12-16).
The thread_ladder coupon rings are O14.4 (pre-widening size) with the same
pitch, depth and profile as the building's O18.7 thread, so its clearance
carries over; if two rings feel close, build the looser one.
"""
import json
import os
import shutil
import subprocess
import sys

import numpy as np
import trimesh
from manifold3d import Manifold, Mesh as MMesh

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = ["phase_solid_split_L7.py", "phase_spire_L7.py", "phase_port_scoop_L7.py", "phase_hanging_L7.py"]
SHAFT_C = (-1.06, 0.0)
RING_Z = (143.25, 152.25)


def to_man(m):
    return Manifold(MMesh(vert_properties=np.asarray(m.vertices, np.float32),
                          tri_verts=np.asarray(m.faces, np.uint32)))


def to_tri(man):
    o = man.to_mesh()
    return trimesh.Trimesh(np.asarray(o.vert_properties)[:, :3],
                           np.asarray(o.tri_verts), process=True)


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


# intended openings (same plugs as check_seal.py; they cover the L7 mouths)
PLUGS = (Manifold.cylinder(12.0, 11.0, 11.0, 128).translate([-1.06, 0.0, 141.0])
         + box(12.96, 15.46, -8, 8, 43.0, 61.5) + box(-17.59, -15.09, -8, 8, 43.0, 61.5)
         + box(-11.5, 11.5, -24.64, -22.14, 20.0, 43.5) + box(-11.5, 11.5, 22.14, 24.64, 20.0, 43.5)
         + box(-10.56, 8.44, -18.43, -15.93, 88.0, 106.7) + box(-10.56, 8.44, 15.93, 18.43, 88.0, 106.7)
         + box(-8.4, -4.1, -24.5, -18.0, 0.2, 8.9) + box(-27.0, -19.2, -1.7, 1.7, 0.2, 8.9))


def thread_zone(man):
    """The threaded band around the shaft axis: keeps the proximity query small."""
    cyl = Manifold.cylinder(RING_Z[1] - RING_Z[0] + 1.0, 14.5, 14.5, 96)
    return man ^ cyl.translate([*SHAFT_C, RING_Z[0] - 0.5])


def build(clr):
    tag = f"{clr:.2f}".replace(".", "")
    out = os.path.join(HERE, f"build_L7_clr{tag}")
    os.makedirs(out, exist_ok=True)
    src = os.path.join(HERE, "chrysler_solid_wide.stl")
    dst = os.path.join(out, "chrysler_solid_wide.stl")
    if not os.path.exists(dst):
        os.symlink(src, dst)
    env = dict(os.environ, THREAD_CLR=f"{clr}")
    for step in STEPS:
        print(f"[clr {clr:.2f}] {step}", flush=True)
        subprocess.run([sys.executable, os.path.join(HERE, step)], cwd=out, env=env, check=True)

    body_t = trimesh.load(os.path.join(out, "solid_body_L7_hang.stl"))
    cap_t = trimesh.load(os.path.join(out, "solid_cap.stl"))
    body, cap = to_man(body_t), to_man(cap_t)
    rep = dict(clearance=clr)
    rep["body_watertight"] = bool(body_t.is_watertight) and body.status().name == "NoError"
    rep["cap_watertight"] = bool(cap_t.is_watertight) and cap.status().name == "NoError"
    rep["collision_mm3"] = round((body ^ cap).volume(), 3)
    rep["plastic_cm3"] = round(body.volume() / 1000, 1)
    rep["cap_cm3"] = round(cap.volume() / 1000, 1)

    sealed = to_tri(body + PLUGS)
    shells = sorted(sealed.split(only_watertight=False), key=lambda c: -len(c.faces))
    big = [s for s in shells if len(s.faces) > 200]
    rep["seed_void_ml"] = round(-big[1].volume / 1000, 1) if len(big) > 1 else 0.0
    rep["sealed"] = bool(len(big) >= 2 and big[1].volume < -50000)

    ring = to_tri(thread_zone(body))
    plug = to_tri(thread_zone(cap))
    pts, _ = trimesh.sample.sample_surface_even(plug, 40000, seed=1)
    pts = pts[(pts[:, 2] > RING_Z[0] + 0.6) & (pts[:, 2] < RING_Z[1] - 0.2)]
    _, dist, _ = trimesh.proximity.closest_point(ring, pts)
    rep["thread_min_gap_mm"] = round(float(dist.min()), 3)
    rep["thread_median_gap_mm"] = round(float(np.median(dist)), 3)

    shutil.copyfile(os.path.join(out, "solid_body_L7_hang.stl"),
                    os.path.join(out, f"body_L7_clr{tag}.stl"))
    shutil.copyfile(os.path.join(out, "solid_cap.stl"), os.path.join(out, "cap_L7.stl"))
    rep["ok"] = bool(rep["body_watertight"] and rep["cap_watertight"] and rep["collision_mm3"] < 0.01
                     and rep["sealed"] and rep["thread_min_gap_mm"] >= 0.8 * clr)
    json.dump(rep, open(os.path.join(out, "rebuild_report.json"), "w"), indent=1)
    print(json.dumps(rep), flush=True)
    return rep


if __name__ == "__main__":
    clrs = [float(a) for a in sys.argv[1:]] or [0.40]
    reports = [build(c) for c in clrs]
    bad = [r["clearance"] for r in reports if not r["ok"]]
    print("ALL OK" if not bad else f"FAILED for clearance {bad}")
    sys.exit(1 if bad else 0)
