# HANDOFF — Chrysler Building Bird Feeder

> **2026-08-31 DIRECTION CHANGE — read PLAN.md STATUS first.** The user
> pivoted away from the open-lattice look and the 3-piece split: new
> baseline is `chrysler_solid.stl` (solid facade, windows filled, looks
> like the original model — APPROVED "Looks good!"). He compared models in
> Bambu himself and rejected voxel-smoothing artifacts ("windows look like
> dots", "spire lost its tiers") — fidelity to the original mesh is now an
> explicit requirement; weld at 0.15mm, keep original geometry wherever
> printable. Current work: hollow + ONE hidden internal twist-off seam at
> the crown step (z183.3). Ports postponed. Everything below is session-1
> context — still valid for taste/process, superseded on geometry.

**Read this FIRST, then PLAN.md (design spec + status), then TIERS.md (measured
geometry). This file captures everything the user communicated across the first
session (2026-08-30), including taste feedback that isn't obvious from the spec.**

## What Eric wants (in his words, compiled)

A **hollow Chrysler Building bird feeder** built from the OBJ in this folder, that
hangs on his deck railing. Core asks from his messages:

- "6 holes with extendable dowels" → became 6 ports, each with a **glue-in round
  dowel perch** (Ø7×47, print 6 flat). His sketch `IMG_1455` shows thin round
  dowels angled slightly up under round holes.
- "3 levels" of ports, **wrapped around the building** (his final correction):
  one port per face — front+back at base level, **sides at a level in between**,
  front+back halfway up. NOT pairs on one face (that was tried and rejected).
- A **hood on each hole so feed doesn't spill** — but styling attempts so far
  were rejected as too bulky (see Taste section). Unresolved.
- A separate **lantern handle** phase: clips to the tower via molded shoulder
  bosses (compression, not spring clips), arches over the crown, ends in a
  **C-hook for the Ø13mm horizontal railing rail**. Not built yet.
- **PETG always** (explicit, ASA rejected). Single color; he prefers the **open
  window cutouts** over two-tone (windows overlay dropped — the liner behind the
  openings reads as shadow).
- **"Maintain the look of the building"** — this is the supreme requirement. He
  loved the crown/spire ("the beautiful top") and got progressively unhappy as
  feeder features cluttered the facade.

## Mounting site (from IMG_1456_railing)

Deck railing: vertical bars Ø13mm spaced 140mm; horizontal top rail of the same
stock. The feeder hangs from the horizontal rail, centered in a gap between two
vertical bars, **front face (−Y, the one with the street entrance) toward the
deck**. Free swing (no standoffs). Side dowels reach 46.7mm from centerline →
23.3mm clear of the bars. Refill in place: unscrew the crown cap while hanging
(spire tip needs ≥25mm below the rail — handle drop must provide this).

## Taste — what was REJECTED and why (do not repeat)

1. **Phase 3 attempt 1** (`frozen/phase3_rejected_2026-08-30/`): C-cup sills,
   stepped Art-Deco marquee/hoods, chunky diamond-section printed-in perches.
   Verdict: "looks really messed up… so much wrong I almost don't want to
   comment." Features merged into blobs and buried the architecture.
2. **Phase 3 attempt 2** (`frozen/phase3_rejected2_2026-08-30/`): minimal round
   bores + thin eyebrow visors + small sockets. Still rejected — **round holes
   read as damage on this rectangular-window facade**.
3. **Exterior screw collar** (phase 2 rev ≤7): the smooth thread-housing band
   below the crown. Rejected as "a weird collar." Fixed in rev 8 by moving the
   threads inside (4-start, seam hidden at the z155 band). Keep it hidden.

**Standing candidate for ports** (not yet approved, never built): rectangular
openings sized/aligned to the facade's own window grid — an "enlarged window,"
not a drilled hole. **Build ONE sample port on ONE face, render, and gate it
with Eric before cutting the other five.**

## Process rules Eric expects (he chose these explicitly)

- **Gate every phase with renders and WAIT for his explicit approval.** He
  reviews by eye. Ambiguous approval ≠ approval of the next phase's direction.
- Freeze a snapshot to `frozen/phaseN/` at each accepted gate. Never resume from
  a `*_rejected*` folder.
- One visual change per iteration; grade your own render against the original
  building before showing him (the repo CLAUDE.md visual-workflow rule).
- When geometry forces a deviation from something he asked for, STOP and surface
  it as a decision — don't substitute your own solution silently.
- He values honest tradeoff explanations ("plain terms") over jargon.

## Technical state (all verified true at handoff)

- **Working STLs in this folder = Phase 2 rev-8, APPROVED baseline**:
  `tower_base.stl` (bayonet plate, Ø34 bore, 4 L-slots), `tower_mid.stl`
  (bayonet skirt+lugs below, internal female 4-start thread ring z146–155),
  `tower_cap.stl` (male plug, solid-filled crown, revolved spire to 250mm),
  `bayonet_coupon.stl` + `thread_coupon.stl` (fit tests, unprinted as of handoff).
  Validation: `python3 phase2_validate.py` → all watertight, single-body,
  0.00mm³ assembled collisions, fill path clear. Fill throat ≈ Ø15.
- **Pipeline**: pure Python `trimesh` + `manifold3d` for ALL booleans
  (`phase*_*.py` scripts, re-runnable). Blender headless ONLY for OpenVDB voxel
  remesh and renders. **Blender's EXACT boolean solver silently corrupts this
  lattice mesh — never use it.** Boolean scripts must restore inputs from
  `frozen/` before re-running (they cut in place). Small debris bodies after
  boolean cuts are normal — `keep_main()` drops them.
- **Renders**: `cd renders && blender -b -P ../render.py -- <model.stl> <prefix>`
  → 7 views (iso/front/back/left/right/top/section). Raw OBJ needs scale arg
  0.0078125. Concatenate the three pieces into `assembled_preview.stl` to render
  the assembled tower.
- **Canonical frame**: mm, building base z=0, front = −Y, Z up, scale locked
  0.0078125 (bbox 250mm; printable roof ≈ z208; spire rebuilt to z250).
  Shaft center (thread axis) is (x=-1.1, y=0). Full tier table in TIERS.md.
- **Cavity**: continuous z8→~155, ~123ml seed. 4×Ø5 drains through the base
  plate. Hidden liner (1.8mm) seals behind the open window lattice; crown cap
  interior is solid-filled (its windows are plugged from behind).
- Reference images: `refs/*.png` (converted from the HEICs in this folder).
- Rejected phase-3 port scripts remain as `phase3_ports.py` (attempt-2 state) —
  treat as reference only; the port map inside it (one per face: −Y/+Y z26 Ø19,
  ±X z100 Ø16, −Y/+Y z122 Ø14) IS the approved layout, only the *styling* was
  rejected.

## Remaining work

1. **Phase 3 redo**: ports in the approved wrapped layout, styling TBD with Eric
   (window-grid rectangles are the standing candidate). One sample → gate → all
   six + dowel sockets (Ø7.4, internal bosses, 10° up-angle) + `peg.stl`.
2. **Phase 4**: lantern handle — shoulder bosses on the tower (compression load
   path), arms arched over the crown with clearance to unscrew the cap in place,
   Ø13mm C-hook saddle (13.5–14mm ID, ~10mm mouth) + hook coupon to test on the
   actual railing. Print handle flat.
3. **Phase 5**: envelope/manifold asserts, plain STL export (single color),
   self-review in `../stl_viewer.html`, print order coupons → base → mid → cap
   → handle → pegs.
4. Print notes: PETG, ~3 walls, 15% infill, tower pieces upright.
5. Repo housekeeping: add this project to `../CLAUDE.md`'s project map.
