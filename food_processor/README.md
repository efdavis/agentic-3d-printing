# Mini Cuisinart Custom 14 food processor

50 mm tall display model of the Cuisinart Custom 14-cup (DFP-14BCNY), two filaments.
Proportions were measured off a front-view product photo (1 px = 0.0613 mm).

| Part  | Filament (slot)          | Notes |
|-------|--------------------------|-------|
| base  | black matte PETG            | raised logo, chamfered top edge, ON / OFF-PULSE paddles, raised "brushed steel" band, threaded bowl seat |
| blade | black matte PETG            | S-blade + tall hub, slides onto the bowl's center post |
| bowl  | translucent gray PETG | handle, center post, threaded foot that screws into the base |
| lid   | translucent gray PETG | lid + wide feed tube with pusher detail, front latch tab, 3.5 mm friction-fit plug into the bowl rim |

Assembly: drop the blade onto the bowl post, push the lid in (friction fit), then screw the
bowl into the base clockwise (about 2 turns, right-hand 1.8 mm pitch, 45-deg flanks) until the
handle sits at the back-right.

v3 (2026-12-16, after Eric's first print): the bayonet pins snapped, so the bowl now screws into
the base on a full-diameter thread (0.3 mm radial clearance, PETG). Lid plug is 2 mm deeper with
0.1 mm radial clearance for a friction fit. Checked by sweeping the bowl down the helix into the
base (zero overlap at every step) and by an overhang audit.

v4 (2026-12-16, after the v3 print): the 2.3 mm logo printed as squiggles, so it now fills the band
(20.5 mm wide, ~3.8 mm font) and is raised 0.7 mm with a 45-deg stepped underside. The lid was still
loose, so the plug is a 0.15 mm slip fit carrying 8 crush ribs that overlap the bowl wall by 0.2 mm.

`food_processor_x2d.3mf` is the same four parts dropped into Eric's own Bambu Studio X2D project
(`x2d_project_swap.py`), so it opens ready to slice. `food_processor_x2d_reprint_base_lid.3mf` is
just the two parts that changed in v4.

Every part prints upright as modelled, no supports (45 deg chamfers / short bridges).
Thread clearance is `THREAD_CLR` (0.3 mm); lid grip is `RIB_INTERF` (0.2 mm).


Files: `build_food_processor.py` -> `base/bowl/blade/lid.stl`, `food_processor.3mf` (one plate,
slot 1 = translucent gray PETG, slot 2 = black matte PETG, via `../multipart.py`),
`assembled.stl` (preview only), `preview.png`.

`multipart.py` imports `maxs_dagger/multi_object_3mf.py`, which is not in the public repo;
build the 3MF from the local checkout that still has `maxs_dagger/`.
The 3MF carries the P1S/PLA template settings: in Bambu Studio switch the printer to the X2D,
set both slots to PETG (or sync from the AMS), and slice.
