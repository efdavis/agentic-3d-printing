# Mini Cuisinart Custom 14 food processor

50 mm tall display model of the Cuisinart Custom 14-cup (DFP-14BCNY), two filaments.
Proportions were measured off a front-view product photo (1 px = 0.0613 mm).

| Part  | Filament (slot)          | Notes |
|-------|--------------------------|-------|
| base  | black matte PETG            | chamfered top edge, ON / OFF-PULSE paddles, raised "brushed steel" band, threaded bowl seat |
| logo  | translucent gray PETG | raised "Cuisinart" letters, a second part inside the base object |
| blade | black matte PETG            | S-blade + tall hub, slides onto the bowl's center post |
| bowl  | translucent gray PETG | handle, center post, threaded foot that screws into the base |
| lid_1/2/3 | translucent gray PETG | lid + wide feed tube with pusher detail, front latch tab, 3.5 mm plug with crush ribs; the three differ only in rib interference |

Assembly: drop the blade onto the bowl post, push a lid in (friction fit), then screw the
bowl into the base clockwise (about 2 turns, right-hand 1.8 mm pitch, 45-deg flanks) until the
handle sits at the back-right.

v3 (2026-12-16, after Eric's first print): the bayonet pins snapped, so the bowl now screws into
the base on a full-diameter thread (0.3 mm radial clearance, PETG). Lid plug is 2 mm deeper with
0.1 mm radial clearance for a friction fit. Checked by sweeping the bowl down the helix into the
base (zero overlap at every step) and by an overhang audit.

v4 (2026-12-16, after the v3 print): the 2.3 mm logo printed as squiggles, so it now fills the band
(20.5 mm wide, ~3.8 mm font) and is raised 0.7 mm with a 45-deg stepped underside. The lid was still
loose, so the plug is a 0.15 mm slip fit carrying 8 crush ribs that overlap the bowl wall by 0.2 mm.

v5 (2026-12-16): the logo is printed in translucent gray: the letters are their own part, sunk
0.8 mm into the band and raised 0.7 mm, while the 45-deg ramps under them stay black so the gray
letters keep their true shape from the front. The X2D project files switch the plate to
"0.12mm High Quality @BBL X2D" (Studio's prime tower needs one layer height for every object on a
two-nozzle plate, so the lids go 0.12 too). To get the lid right in one print there are three
lids with 0.10 / 0.20 / 0.30 mm rib interference, numbered on the underside: try 1, then 2, then 3,
and keep the first that holds when the bowl is tipped over (don't force a tight one, the bowl rim
is only 1 mm thick).

`food_processor_x2d.3mf` (every part) and `food_processor_x2d_reprint_base_lid.3mf` (base + gray
logo and the three lids; the v3 bowl and blade are fine) are built by `x2d_project.py` from a
Studio-saved X2D project, so they keep Eric's printer, PETG filaments and AMS mapping.

v6 (2026-12-16, after the v5 print): lid 1 (0.10 interference) went on but would not come off and
lids 2/3 would not go on, so the lids are now -0.05 / 0.00 / +0.05 (lid 2 = one step smaller than the
one that fit). Every part stayed down but the prime tower came loose and fell over, so the X2D files set
the textured PEI bed to 80 C for both PETGs and put a 5 mm brim on the prime tower.

Every part prints upright as modelled, no supports (45 deg chamfers / short bridges).
Thread clearance is `THREAD_CLR` (0.3 mm); lid grip is `LID_FITS` (rib interference per lid).


Files: `build_food_processor.py` -> `base/logo/bowl/blade/lid_1/lid_2/lid_3.stl`, `food_processor.3mf` (one plate,
slot 1 = translucent gray PETG, slot 2 = black matte PETG, via `../multipart.py`),
`assembled.stl` (preview only), `preview.png`.

`multipart.py` imports `maxs_dagger/multi_object_3mf.py`, which is not in the public repo;
build the 3MF from the local checkout that still has `maxs_dagger/`.
The 3MF carries the P1S/PLA template settings: in Bambu Studio switch the printer to the X2D,
set both slots to PETG (or sync from the AMS), and slice.
