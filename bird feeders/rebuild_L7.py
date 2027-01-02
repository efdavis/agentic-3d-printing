"""One-command level-7 rebuild.

    python3 rebuild_L7.py [LOCK_DEG] [SCALE]      # default 2 deg, 1.28

SCALE is the size it will be PRINTED at. The crown joint's clearances are in printed mm, so each
print size needs its own build. LOCK_DEG is the winner of the joint test print (joint_test_L7.py).
Makes build_L7_sSCALE/ next to this script and runs, in that folder:
    phase_solid_split_L7.py  -> solid_body.stl + solid_cap.stl (with the old 4-start thread)
    phase_spire_L7.py        -> solid_cap.stl, needle trimmed (2026-12-21)
    phase_port_scoop_L7.py   -> solid_body_L7.stl (6 scoop ports)
    phase_hanging_L7.py      -> solid_body_L7_hang.stl (cord lugs)
    phase_joint_L7.py        -> both, with the crown joint replaced (2026-12-31)
then checks the result and writes print-ready copies, still drawn at 100% (scale them in the
project: feeder_x2d_project.py TEMPLATE build_L7_s128 OUT 1.28):
    body_L7_s128.stl, cap_L7.stl

Checks (any failure exits non-zero):
  * body and cap are closed manifolds
  * seated and lined up, body and cap touch only at the crush ribs
  * seal: with the throat, the six port mouths and the two doors plugged, the
    seed cavity is its own closed shell (>= 50 ml), i.e. no leak paths
  * joint: reaches the rim lined up, >= 0.4 printed mm of room under the ridges

Needs chrysler_solid_wide.stl (licensed, Mac only) in this folder, plus
python3 with numpy, trimesh, manifold3d, shapely. About a minute, peak ~2.9 GB RAM.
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
STEPS = ["phase_solid_split_L7.py", "phase_spire_L7.py", "phase_port_scoop_L7.py",
         "phase_hanging_L7.py", "phase_joint_L7.py"]
sys.path.insert(0, HERE)
import phase_joint_L7 as joint  # noqa: E402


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


def build(lock, scale):
    tag = f"s{scale * 100:.0f}"
    out = os.path.join(HERE, f"build_L7_{tag}")
    os.makedirs(out, exist_ok=True)
    src = os.path.join(HERE, "chrysler_solid_wide.stl")
    dst = os.path.join(out, "chrysler_solid_wide.stl")
    if not os.path.exists(dst):
        os.symlink(src, dst)
    env = dict(os.environ, THREAD_CLR="0.30")   # the old thread, replaced by the last step
    for step in STEPS:
        print(f"[{tag}] {step}", flush=True)
        args = [f"{lock}", f"{scale}"] if step.startswith("phase_joint") else []
        subprocess.run([sys.executable, os.path.join(HERE, step), *args], cwd=out, env=env, check=True)

    body_t = trimesh.load(os.path.join(out, "solid_body_L7_hang.stl"))
    cap_t = trimesh.load(os.path.join(out, "solid_cap.stl"))
    body, cap = to_man(body_t), to_man(cap_t)
    rep = dict(lock_deg=lock, scale=scale)
    rep["body_watertight"] = bool(body_t.is_watertight) and body.status().name == "NoError"
    rep["cap_watertight"] = bool(cap_t.is_watertight) and cap.status().name == "NoError"
    rep["rib_squash_mm3"] = round((body ^ cap.translate([0, 0, 0.01])).volume(), 3)   # 0.66 = the 18 ribs alone
    rep["plastic_cm3"] = round(body.volume() / 1000, 1)
    rep["cap_cm3"] = round(cap.volume() / 1000, 1)

    sealed = to_tri(body + PLUGS)
    shells = sorted(sealed.split(only_watertight=False), key=lambda c: -len(c.faces))
    big = [s for s in shells if len(s.faces) > 200]
    rep["seed_void_ml"] = round(-big[1].volume / 1000, 1) if len(big) > 1 else 0.0
    rep["sealed"] = bool(len(big) >= 2 and big[1].volume < -50000)

    rep.update(joint.fit(lock, scale))

    shutil.copyfile(os.path.join(out, "solid_body_L7_hang.stl"),
                    os.path.join(out, f"body_L7_{tag}.stl"))
    shutil.copyfile(os.path.join(out, "solid_cap.stl"), os.path.join(out, "cap_L7.stl"))
    rep["ok"] = bool(rep["body_watertight"] and rep["cap_watertight"] and 0.4 < rep["rib_squash_mm3"] < 0.8
                     and rep["sealed"] and rep.get("droop_room_mm", 0) >= 0.4)
    json.dump(rep, open(os.path.join(out, "rebuild_report.json"), "w"), indent=1)
    print(json.dumps(rep), flush=True)
    return rep


if __name__ == "__main__":
    given = [float(a) for a in sys.argv[1:3]]
    lock_deg, print_scale = given + [joint.LOCK_DEG, joint.SCALE][len(given):]
    ok = build(lock_deg, print_scale)["ok"]
    print("ALL OK" if ok else "FAILED")
    sys.exit(0 if ok else 1)
