"""Hanging hardware on the 6-port body: two pierced tabs for a wire bail.

    python3 phase_hanging.py   (run AFTER phase_port_sample.py)

Input:  solid_body_sampleport.stl (untouched)
Output: solid_body_hanging.stl (copy + 2 tabs under the z152 band, +/-X)
        AA_LATEST_hanging.stl  (same file, sorts-first copy)

Design (2026-09-04, user picked wire bail + snap C-clip + snug drop):
HANGING.md option 1 specified BLIND sockets O2.2 x 6mm — measured
impossible: at +/-X, y=0 the solid wall runs x 10.05 -> 7.19 (thread
crest), only ~2.4mm of safe depth before puncturing the throat. Geometry-
forced adaptation, flagged at the gate: keep the wire bail, anchor it in
two small pierced TABS that live entirely OUTSIDE the wall (option 2's
tab in option 1's role). Each tab: 6 wide x 4.4 proud x 5 tall under the
band, 45-deg chamfered underside (support-free), vertical O2.6 through-
hole. The bail's down-turned tips drop into the holes; its horizontal
end-runs bear on the tab TOPS (compression — strong direction; root
bending stress ~0.2 MPa at 650g). The holes never enter the original
wall, so the thread ring/throat is untouched by construction (asserted).
Wire: <=2.2mm (coat hanger / stainless); bail template in bail_template.pdf.
"""
import numpy as np
import trimesh
from trimesh import boolean, creation

ENG = dict(engine="manifold")

SHAFT_CX = -1.06                 # shaft/thread axis x (y=0)
FACE_OFF = 11.11                 # +/-X outer faces at SHAFT_CX +/- FACE_OFF
TAB_W = 6.0                      # y extent (centered on y=0)
TAB_PROUD = 4.4                  # protrusion past the wall face
TAB_TOP = 149.0                  # top face z (wire run at 150.2 tucks under
TAB_BOT = 144.0                  # the z151.5 band bumps)
EMBED = 0.5                      # real overlap into the wall (no tangencies)
HOLE_R = 1.3                     # O2.6 vertical through-hole
HOLE_OFF = 2.15                  # hole center, outward from the wall face


def D(a, b):
    return boolean.difference([a, b], **ENG)


def U(m):
    return boolean.union(m, **ENG)


def I(a, b):
    return boolean.intersection([a, b], **ENG)


def keep_main(m):
    bodies = sorted(m.split(only_watertight=False), key=lambda b: -len(b.faces))
    if len(bodies) > 1:
        print(f"  dropping {len(bodies)-1} debris bodies")
    return bodies[0]


def tab_and_hole(side):
    """side=+1 -> +X face, side=-1 -> -X face. Returns (tab, hole)."""
    face = SHAFT_CX + side * FACE_OFF
    # profile in (x, z): 45-deg chamfer from the wall up to the tab underside
    u0, u1 = -EMBED, TAB_PROUD
    xs = [face + side * u for u in (u0, u1, u1, u0)]
    zs = [TAB_BOT - (u1 - u0) + EMBED,   # chamfer toe at the wall (z139.1)
          TAB_BOT, TAB_TOP, TAB_TOP]
    from shapely.geometry import Polygon
    tab = creation.extrude_polygon(Polygon(list(zip(xs, zs))), TAB_W)
    tab.apply_transform(np.array([[1., 0., 0., 0.],
                                  [0., 0., 1., -TAB_W / 2],
                                  [0., 1., 0., 0.],
                                  [0., 0., 0., 1.]]))
    if tab.volume < 0:
        tab.invert()
    hole = creation.cylinder(radius=HOLE_R, height=10.1, sections=48)
    hole.apply_translation((face + side * HOLE_OFF, 0.0, 144.55))
    return tab, hole


body = trimesh.load("solid_body_sampleport.stl")
print("body:", len(body.faces), "faces")
if not body.is_volume:
    # the float32 STL round-trip leaves a few pinch edges (recipe step 4
    # warning) — manifold3d refuses them. Regenerate the port body
    # in-memory (same pipeline, watertight before export) and use that.
    print("  reloaded STL is not a volume — re-running phase_port_sample.py")
    ns = {}
    exec(open("phase_port_sample.py").read(), ns)
    body = ns["out"]
    assert body.is_volume

tabs, holes = [], []
for side in (+1, -1):
    t, h = tab_and_hole(side)
    tabs.append(t)
    holes.append(h)
    # the hole must clear the ORIGINAL body entirely (tab material only) —
    # this is the no-throat-puncture guarantee
    graze = I(body, h)
    print(f"  side {side:+d}: hole/original-body overlap {graze.volume:.4f} mm3")
    assert graze.volume < 0.01, "hole would cut the wall / thread ring"

out = keep_main(D(U([body] + tabs), U(holes)))
assert out.is_watertight
b = out.bounds
assert all(b[1] - b[0] <= 256), "exceeds P1S envelope"
out.export("solid_body_hanging.stl")
out.export("AA_LATEST_hanging.stl")
print("solid_body_hanging.stl:", len(out.faces), "faces, watertight,",
      f"z {b[0][2]:.1f}..{b[1][2]:.1f}")
