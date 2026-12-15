# Mini Cuisinart Custom 14 food processor

50 mm tall display model of the Cuisinart Custom 14-cup (DFP-14BCNY), two filaments.
Proportions were measured off a front-view product photo (1 px = 0.0613 mm).

| Part  | Filament (slot)          | Notes |
|-------|--------------------------|-------|
| base  | black matte PETG            | raised logo, chamfered top edge, ON / OFF-PULSE paddles, raised "brushed steel" band, bowl seat, drive spigot with 2 bayonet pins |
| blade | black matte PETG            | S-blade + tall hub, slides onto the bowl's center post |
| bowl  | translucent gray TPU | handle, center post, bayonet socket underneath |
| lid   | translucent gray TPU | lid + wide feed tube with pusher detail, front latch tab, press-fits into the bowl rim |

Assembly: drop the blade onto the bowl post, press the lid in, set the bowl in
the base seat with the handle pointing straight back, push down and twist about
60 deg clockwise (seen from above) until the handle sits at the back-right.

Every part prints upright as modelled, no supports (45 deg chamfers / short bridges).
Fits use 0.3 mm radial clearance; tune `CLR` if the twist is too tight or loose.

v2 checks (2026-12-15): every overhang is 45 deg or a bridge of 2 mm or less; the bowl was
swept down onto the pins and through the full 60 deg twist with zero overlap against the
base; once locked the pins are captured (lifting collides); blade and lid seat with zero overlap.

Files: `build_food_processor.py` -> `base/bowl/blade/lid.stl`, `food_processor_petg.3mf` (base + blade)
and `food_processor_tpu.3mf` (bowl + lid), built via `../multipart.py`, `assembled.stl` (preview only), `preview.png`.

`multipart.py` imports `maxs_dagger/multi_object_3mf.py`, which is not in the public repo;
build the 3MF from the local checkout that still has `maxs_dagger/`.
No part mixes materials, so print two single-filament plates (no tool changes or purge,
and PETG ~70 C bed vs TPU ~35-45 C bed don't have to share a plate). Use the X2D's left
(direct-drive) nozzle for both. The 3MFs carry the P1S template: switch the printer to the
X2D and pick the PETG / TPU filament preset in Bambu Studio.
