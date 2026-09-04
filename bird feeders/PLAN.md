# Chrysler Building Bird Feeder — Phased Plan (rev 7)

## STATUS (evergreen — read this first if resuming in a new session)

> **2026-09-04 PRINT TEST FAILED → PORT REDESIGN. Read `PORT_REDESIGN.md`**
> — the user printed the ported body: seed poured out of the level bores on
> filling, and the interior visor hoods jammed the pour (worst at L2 where
> facing visors shelve across the ~20mm cavity). The level-bore + visor
> concept is dead. New direction (user-chosen): ANGLED SCOOP PORTS, 35-40°
> rising tunnels, wall-hugging, steep shed-roof tops, no visors — full
> brief, research, and validation gates in PORT_REDESIGN.md. Port layout
> and pegs KEEP their positions. Intended for a fresh agent session.
>
> **2026-09-04: NEEDLE REMOVED (user: "it would just break off — make it
> pointy").** `solid_cap.stl` now ends in a stout cone (base Ø4.2 at z218
> swallowing the mast tiers, apex z229). Assembled height is now ~229mm,
> not 250 — which also buys extra rail clearance for unscrewing the cap.
> The slim-needle version survives in `frozen/pegs4_2026-09-01/solid_cap.stl`
> and `chrysler_solid.stl` if ever wanted again.
>
> **USER TODO (remind at EVERY prompt until done):** print
> `thread_ladder_coupon.stl` (~30 min, upright, 0.12mm, scarf seam ON) and
> report which ring spins free — 1 notch = 0.30mm/side, 2 = 0.40, 3 = 0.50.
> The winner gets baked into solid_body/solid_cap threads.

> **DIRECTION CHANGE (2026-08-31, session 2): the open-lattice + 3-piece
> design below is SUPERSEDED.** The user pivoted to the SOLID-FACADE look
> (windows filled, reads like the original model — he compared in Bambu and
> rejected the lattice/dot look). New baseline: `chrysler_solid.stl` (one
> watertight piece, 253mm, frozen in `frozen/solid_2026-08-31/` with its
> scripts `phase0_5_solid.py` + `phase_solid_needle.py`; 0.15mm weld, planar
> decimate, original tiered mast kept to z226, measured-profile needle to
> z250). **APPROVED by user 2026-08-31 ("Looks good!").** Next: hollow it +
> ONE hidden twist-off seam at the crown-to-shaft transition (user spec:
> "where the triangular tower top turns into a rectangular body", internal
> threads, seam hidden — no bayonet, no exterior collar). The rev-8 internal
> 4-start thread design and the phase2 `threaded_tube()` generator carry
> over; the z45 bayonet and z155 seam do NOT. Ports: postponed by user
> ("don't care about the ports right now") — the window-grid sample port
> (`phase3_sample_port.py`, built on the OLD lattice base) is parked.
> BUILT rev 3 (awaiting gate): rev-2's low seam (z71.7, Ø22 throat) was
> REJECTED — the user wants FEED PORTS in the transition/arch section
> (z~72-150), which must stay hollow below the seam. Seam moved to
> **z152.25**, the top edge of the band molding under the fluted upper
> shaft. Throat back to Ø14.9 (accepted: ports > funnel width).
> `phase_solid_split.py` → `solid_body.stl` (z-3..152.25, all tiers + shaft
> hollow ~86ml, 4×Ø5 drains, rev-8-style female ring z143.25-152.25) +
> `solid_cap.stl` (z152.45..250 = fluted shaft + crown, solid, male plug
> Ø14.4/Ø16). Collision 0.00mm³, both watertight. Old `thread_coupon.stl`
> (phase 2) matches THESE thread specs again. Cavity regions: union of
> filled section loops (NOT XOR — coincident loops cancel; z145 collapsed),
> eroded 2.7mm, extruded per band; boxes cut the tier-1 courtyards.
> NEXT: gate these renders, then design ports in the z72-150 shaft section.
> PORTS (2026-09-01, `phase_port_sample.py` → `solid_body_sampleport.stl` =
> `AA_LATEST_port_sample.stl`): 6 total, all teardrop (45° arch top —
> support-free) with interior visor hoods + integral 12°-up pegs 11mm below
> each hole. L1: front/back Ø18, circle z21-39. L2: sides Ø14 on the
> recessed CHANNEL faces (outer x +12.9/−12.16, flat only ~16mm wide — NOT
> the ±21.3 wings), circle z43.75-57.75. L3: shaft front/back Ø14, circle
> z97-111, peg z86, face center x=−1.06. User printed the 1-port version
> successfully (threads seat fine). Slicer must show NO interior supports;
> pegs each take one small external tree.
> 2026-09-01 rev: ALL PEGS 4mm DOWN (user: bird breathing room). L1 peg
> axis z10→6 (root now sits over the storefront band), L2 z32.75→28.75,
> then L2 →22.75, then REVERTED to 28.75 — the user's "middle looks less
> lower" note was about the interior HOOD LINE, not the peg. Actual fix:
> L2 bore shortened 16.9→16.45 (end y-3.55) — the visor face slopes only
> 2mm/13.75mm there, so hood-line height is hyper-sensitive to bore depth.
> Measured hood lines now: L1 72%, L2 70%, L3 66% up their circles
> (ray-verified straight-on; was 93% on L2).
> L3 could NOT drop on the block face (0.3mm ledge clearance) — re-rooted
> on the wider tier-3 face below the ledge: axis z68, root y≈-14.5,
> embedded 2.55, root circle z64.5-71.5; gap grew 13.5→21mm (user asked
> ~4 more = 17.5; flagged at gate; alternative = move that port up 4mm).
> DOORS-AS-DRAINAGE (2026-09-01, user): the building's TWO street doors
> (front −Y arch x−8..−4.5, left −X narrow arch y±1.5, both z~1-8.6,
> recessed to ~0.3mm of the cavity) are now CUT OPEN in
> phase_port_sample.py: dark alcoves below the z8 cavity floor + ~0.45mm
> weep slots where the arch tops (z8.45) overlap the floor — water drains
> out the doorways at floor level, sunflower can't pass. No bottom holes
> (user had removed those). Drain path ray-verified clear.

> **New agent? Read `HANDOFF.md` first** — it carries the user's intent in his
> own words, the taste lessons from two rejected port attempts, and the process
> rules. This file is the design spec; HANDOFF.md is the context.

**Current state (2026-08-30): Phase 2 rev-8 COMPLETE (hidden threads — user
approved direction). Working STLs = phase-2 rev-8: no exterior collar; 4-start
internal thread (female ring inside the mid's mouth z146-155, male plug under
the cap, seam hidden at the z155 band; 4-start = cap always stops 90°-aligned
with the square tower). Fill throat ≈ Ø14.9 — accepted tradeoff for the clean
silhouette. Phase 3 (ports) attempted TWICE and rejected both times (attempt 1:
bulky sills/marquee/diamond perches; attempt 2: minimal round ports + visors —
round holes still read as damage on this facade). Rejected attempts preserved in
frozen/phase3_rejected*_2026-08-30/. User approved the window-grid direction
(2026-08-30, session 2): ports = rectangular "enlarged windows" aligned to the
facade grid. SAMPLE BUILT, AWAITING GATE: `phase3_sample_port.py` cuts one
15.4×17.7 opening (4 bays × 7 rows, x −7.7..+7.7, z 18.2..35.9, ≈Ø18.6 equiv)
on the base front face from `frozen/phase2/tower_base.stl` →
`tower_base_sampleport.stl` + `sampleport_preview.stl` (with peg). Hidden seed
dam: bottom 2mm keeps rear 1.6mm of liner (face at window-recess depth — reads
as spandrel shadow, no exterior sill). Perch socket per rev-7 pattern, boss
pulled fully inside the wall (no facade ring). Renders: sampleport_*/sampleb_*
+ sampleport_zoom.png + sampleport_seedpath.png. Do NOT cut the other five
ports until the user approves the sample.**

- Done: Phase 0 (scale/harness/TIERS.md) → 0.5 (canonical watertight mesh) →
  1 (hollow + liner + drains, `tower_hollow.stl`) → 2 (3-piece split:
  `tower_base/mid/cap.stl` + `bayonet_coupon.stl` + `thread_coupon.stl`, all
  collision-checked at 0.00mm³).
- Next: Phase 3 REDO with the rev-7 port map below, keeping the building's look
  (minimal, architectural features). Then Phase 4 (handle), Phase 5 (package).
- Every phase gate freezes to `frozen/phaseN/`. `frozen/phase3_rejected_2026-08-30/`
  holds the rejected attempt for reference — do not resume from it.
- Pipeline: pure-Python trimesh + manifold3d booleans (`phase*_*.py`); Blender
  headless only for voxel remesh and renders (`render.py`, 7 views incl. section).
  Blender's EXACT boolean solver silently corrupts this lattice — never use it.
- User cadence: **review at every phase gate with renders; do not proceed past a
  gate without explicit approval.**

**Source model:** `13942_Chrysler_Building_V1_l1.obj` — NOT a solid: 22 groups, **49,754 disconnected bodies**, zero watertight sub-meshes (includes thin glass/window panes). Proportions ≈ 8.5 : 7 : 32 (W:D:H), Z-up.
**Sketches/photos:** `IMG_1455.HEIC` — tower concept with ports, perch dowels, hanger. `IMG_1456_railing.HEIC` — the mounting site (see below). `IMG_1458_pegs_bars.HEIC` — front view of pegs overlapping the railing bars (dimensions not to be trusted, concept only).
**Printer:** Bambu P1S (256³ envelope), 0.4mm nozzle.

> **rev 7 (2026-08-30, Phase 3 REDO):** first Phase 3 build rejected at gate — sills,
> marquee, and diamond perches buried the building's look. New user-specified port map:
> **one port per face, wrapped**: front+back Ø19 at z26 (base), sides Ø16 at z100,
> front+back Ø14 at z122. Dressing minimal: thin eyebrow visor only (2.5mm), no sills,
> no hoods, no printed-in perches. **All 6 perches = Ø7×47 glue-in round dowels**
> (sockets + internal bosses 5.5mm under every port, 10° up-angle). Rejected attempt
> preserved in frozen/phase3_rejected_2026-08-30/.
> **rev 6 (2026-08-30, after Phase 1):** user prefers **open window cutouts over
> two-tone** — the dark windows overlay is dropped. Single-color print; the Phase 1
> liner shows through the openings as recessed shadow. The crown cap (Phase 2) gets a
> filled interior to plug its arch windows against rain. `canonical_windows.stl` kept
> on disk but out of the pipeline.
> **rev 5 (2026-08-30, Phase 0 gate):** measured tiers forced a port re-map, user chose:
> **2 ports on the base block (Ø25 staggered front pair) + 4 on the tower** (Ø14 front
> vertical pair + Ø16 side singles — the 22mm shaft can't take Ø25). Refill = **screw-off
> crown cap at the top** (refill in place, all ports gravity-fed); bayonet at the z=45
> ledge retained for cleaning/emptying → **three-piece tower**. Sidewalk slab kept,
> thickened to 3mm. Front = −Y (entrance face). Scale locked 0.0078125 (250mm).
> **rev 4 (2026-08-30):** hang behavior locked from IMG_1458 Q&A — tower centered in the
> railing plane, free swing, refill-in-place, and **side pegs deliberately overlap the
> vertical bars slightly**, passing in front of them. Consequence: side pegs are ~60mm
> long → printed as separate glued dowels (a 60mm horizontal cantilever can't print
> support-free on the upright tower).
> **rev 3 (2026-08-30):** the sketch's "13mm" is the **railing bar diameter**, not a port
> size. Ports use standard feeder dimensions (Ø25mm). Added the mounting-site spec and
> its two design consequences (offset side perches; rail-hook handle).
> **rev 2:** after staff-engineer review — at 250mm the shaft is only ~22×26mm, so ports
> live on the wide lower tiers and the refill split moved down the tower. Scale-up rejected.

## Mounting site (from IMG_1456)

Deck railing: **vertical bars Ø13mm, 140mm apart, horizontal top rail (same 13mm stock)**.
The feeder hangs from the horizontal rail, **in the gap between two vertical bars**, roughly
in the railing plane. The **front face (2+2 ports) faces the deck/viewer** (the direction
the photo was taken from).

Hang behavior (locked 2026-08-30, from IMG_1458 Q&A):
- **Tower centered in the railing plane**, hanging freely (no standoffs, no tie-downs —
  free swing accepted).
- **Side pegs: standard length (~40mm), printed PETG dowels** (user decision 2026-08-30 —
  "average reasonable length", no need to reach the bars). Tips end ~58mm from centerline
  vs bars at 70mm → **~12mm clearance, no interference** even before the forward offset.
  Pegs still root at the front edge of the side faces (cheap insurance against sway/rotation
  contact).
- **Peg build:** side pegs are **separately printed PETG dowels glued into angled sockets**
  (a 40mm horizontal cantilever is still marginal to print support-free on the upright
  tower, and separate pegs print flat for cross-layer strength). Functionally fixed.
- **Refill in place:** the crown cap unscrews while the feeder hangs. Hook drop is sized so
  the spire tip sits ≥25mm below the horizontal rail — enough to spin the cap, lift it off
  the threads (~8mm), and tilt it forward out of the gap.
- **Handle → rail hook:** the handle terminates in a **C-hook/saddle sized for a Ø13mm bar**
  (~13.5–14mm ID, opening ~10mm so it snaps on and doesn't lift off in wind). The hook axis
  runs along the rail, which locks rotation so the building keeps facing the deck.
- **Width budget assert:** tower body itself stays well inside the 140mm gap (widest tier
  ~50.7mm → ~45mm side clearance); only the pegs intentionally cross the bar line, and only
  in front of it.

## Measured geometry (scale = 250mm bbox; refine in Phase 0)

| z band (mm) | XY cross-section |
|---|---|
| 0–5 (plinth) | 66.9 × 55.3 |
| 10–45 (tier 1) | 50.7 × 46.3 |
| 45–65 (tier 2) | 42.5 × 38.2 |
| 65–75 (tier 3) | 36.6 × 34.1 |
| 85–165 (main shaft) | 22.2 × 25.6 |
| ~228 | printable roof top |
| 228–250 | sub-nozzle needle mast (0.27mm) + 17.5mm gap + floating fragment — **not printable as-is** |

## Locked decisions (revised)

| Decision | Choice |
|---|---|
| Material | **PETG — always** (user decision; UV tradeoff vs ASA acknowledged and accepted) |
| Colors | **Single color, open window cutouts** (rev 6 user decision — supersedes two-tone). Window openings stay open; the internal liner ~1mm behind reads as shadow. No windows overlay body, plain STL export, no multipart needed |
| Overall height | ~250mm incl. spire. Scale anchored to the **printable roof** (~228mm); mast = **Ø4mm printed rod, integral with the crown** (permanently attached — no replaceable socket, user decision) |
| Cadence | **Review at every phase gate** — each phase ends with renders presented to the user; next phase starts only on approval |
| Ports | **Graduated, one per face** (rev 7): base front+back **Ø19** at z26; sides **Ø16** at z100; upper front+back **Ø14** at z122 |
| Hole layout | **Wrapped around the building** (rev 7 user spec): base level −Y and +Y; mid level ±X ("in between"); upper level −Y and +Y. Clean bores, one thin eyebrow visor (2.5mm) above each — no sills, hoods, or marquees |
| Port geometry | **Level or slightly down-and-out** bore with retaining lip at the bottom *outer* edge (NOT an upward tunnel — seed must flow out, not climb). Validate one port on a section render before cutting six |
| Refill | **Screw-off crown cap, refill in place** (user decision at Phase 0 gate): threaded seam in the upper shaft at z≈160 (22.2×22.2 there). Crown+spire section unscrews; pour through the ~16–17mm throat with a funnel. Seed column gravity-feeds every port |
| Cleaning / emptying | **Bayonet quarter-turn at the z=45 ledge** (top of base block, 42.5×38.2 mouth) — rare-use access to fully empty and scrub. Three-piece tower: base (0–45), mid tower (45–160), crown cap (160–250 incl. integral spire rod) |
| Sidewalk base | **Keep**, thickened to ~3mm — decorative plaza plate, houses the drainage |
| Perches | **6 identical glue-in round PETG dowels, Ø7×47** (12mm in socket, 35 exposed), 10° up-angle, one under every port. Print flat. Side-peg reach 46.7mm from centerline → 23.3mm clear of each railing bar |
| Hoods | Art-Deco setback awning per port; fallback plain visor. Separate boolean op so the fallback is a one-line change |
| Handle | Separate piece; arms bear on **molded shoulder bosses in compression** (never spring-clip friction, never through the bayonet); top ends in the **Ø13mm rail C-hook** with anti-rotation saddle. Plan B: screw-eye through crown + S-hook on the rail |
| Cavity floor | At/just below the lowest port lip (no dead-seed zone). Sealed plinth below gets a through-drain to outside air. Weep drains 4–5mm or slots (3mm clogs) |
| Capacity | ~100–150ml (~40–60g) — a 1–2 day feeder. Accepted consequence of the 250mm single-piece decision |

## Phases

### Phase 0 — Canonicalize + render harness
- **Adapt, don't rebuild**: copy `../vitamin_tripod/render.py` (headless Blender: iso/front/top/section views, auto-framing) into this folder; add a `sips` HEIC→PNG step so renders can be graded against the sketch and railing photo.
- Load OBJ, verify Z-up, set scale so **printable roof = ~228mm** (assembled-with-spire ≈ 250mm); record exact tier z-heights and face widths.
- Identify which model face becomes the **front** (faces the deck) and record it in `TIERS.md`.
- Deliverable: `render.py`, `TIERS.md`, reference PNGs. *(Freeze nothing yet — no geometry produced.)*

### Phase 0.5 — Mesh consolidation gate (blocking)
- Delete the floating mast fragments. **Partition the 22 groups into the two color sets first** (facade vs windows/glass — two-tone survives only if it's preserved before remeshing). Then per color set: weld/merge → union → **OpenVDB voxel remesh in Blender** (~0.3mm voxel to keep Art-Deco ledges; do NOT use `trimesh.voxelize` at this pitch).
- **Acceptance test (hard gate): per color set, `is_watertight == True and body_count == 1`; the two sets stay aligned and the window set sits proud of / flush with the facade (per-extruder multi-object pattern needs overlap or exact contact, not gaps).**
- Structural booleans (shell, ports, split, sockets) apply to the facade body; the window body is a thin color overlay that follows along — verify it isn't orphaned by any cut.
- Grade the remesh against pre-remesh renders — confirm ledge/ornament detail survived.
- Deliverable: `canonical.stl` + render pass. Freeze to `frozen/phase0/`.

### Phase 1 — Hollow shell + seed cavity
- Shell to ~2.5–3mm walls (voxel offset). Cavity floor at the lowest port lip, funneled toward the bottom ports; through-drain from plinth void to outside; 4–5mm weeps/slots in cavity floor.
- Deliverable: `tower_hollow.stl` + **section renders proving wall thickness, floor height vs port lips, and drain path**. Freeze to `frozen/phase1/`.

### Phase 2 — Tower splits: bayonet (z=45) + screw cap (z≈160)
- **Two seams, three pieces**: base `tower_base` (0–45 + sidewalk plate), mid `tower_mid` (45–160), cap `tower_cap` (160–250, crown + integral Ø4→2mm spire rod). Seams hide in the z=45 ledge and an upper-shaft setback line (~z160).
- **Bayonet** at z=45 (42.5×38.2 mouth): female ring in base, male lugs on mid skirt. 0.3mm radial / 0.2mm vertical clearance. Rare-use (cleaning), so bias toward secure over easy.
- **Screw cap** at z≈160: male thread on the mid's neck (~Ø20, 2.5–3mm pitch, 2–3 turns), female skirt inside the cap. Clear throat ≥16mm. The collar may bulge the silhouette ~2mm at the seam — sculpt into the setback. Frequent-use: smooth action matters; PETG-on-PETG threads need ~0.25mm clearance per side.
- **Cap interior filled solid** (rev 6): plugs the crown's open arch windows against rain (no liner up there) and anchors the thread skirt + spire rod.
- **Both joint coupons first** (~15 min each) to dial clearances before any full print.
- Deliverable: `tower_base.stl`, `tower_mid.stl`, `tower_cap.stl`, `bayonet_coupon.stl`, `thread_coupon.stl`. Freeze to `frozen/phase2/`.

### Phase 3 — Ports, hoods, perches
- **One port first**: cut a single Ø25mm base port with bottom-outer lip, section-render it, sanity-check seed geometry (a 10mm-long seed must rest behind the lip but present at the opening). Then replicate per the rev-5 map: base staggered pair (Ø25, z≈13/30, −Y face), tower front vertical pair (Ø14, z≈95/115, −Y), tower side singles (Ø16, z≈105, ±X, shifted toward −Y edge). Scale the lip depth with port size.
- **Railing geometry asserts** in the build script: total lateral span (body + side pegs) ≤ 120mm (140mm gap − sway margin); side-peg axes offset toward the deck front edge.
- Awning hood boolean per port (fallback visor = one-line swap). Front perches Ø8–9mm × 30mm printed-in, teardrop + gusset. **Side pegs: Ø8–9mm × ~40mm separate printed PETG dowels + angled sockets in the tower wall (Ø+0.2mm, 12mm deep, glue)** — print pegs flat for strength; add a peg-socket fit coupon.
- Iterate one feature at a time against renders; grade vs sketch PNG.
- Deliverable: updated `tower_lower.stl` / `tower_upper.stl` + graded renders. Freeze to `frozen/phase3/`.

### Phase 4 — Handle with rail hook
- Molded shoulder bosses on the base/mid body (added here, not Phase 3) sized so handle arms **bear in compression**; arms arch over the crown with clearance to **unscrew and remove the crown cap while hanging** (cap is ~90mm tall — the arch needs ~20mm above the spire tip and a clear side exit path).
- Top of the arch: **C-hook saddle for the Ø13mm horizontal rail** (13.5–14mm ID, ~10mm mouth, short saddle flats so it doesn't walk along the rail). Orient the hook so the front face points at the deck when hung.
- **Drop length**: crown tip ≥25mm below the rail so the upper tower's bayonet lugs (~10mm lift) clear and the piece tilts forward out of the 140mm gap. Verify with a lift-path check in the render harness (upper tower translated +10mm and rotated — no collision with rail line or bars).
- PETG arm-thickness flex math; print handle flat on its side for layer orientation.
- **Hook coupon**: print just the C-hook and test it on the actual railing before the full handle.
- Deliverable: `handle.stl` + hook coupon + boss-fit coupon. Freeze to `frozen/phase4/`.
- Print order note: side-peg dowels (`peg.stl`) print with the coupons — flat on the bed for cross-layer strength.

### Phase 5 — Print package + self-review
- Envelope asserts (≤256 incl. perches), manifold checks on every part.
- Export **plain STLs** for all parts (single color; rev 6 dropped the two-tone overlay).
- Self-review in `stl_viewer.html` before handing off. Print order: coupons + pegs → lower body → upper tower → handle.

## Print notes
- PETG, ~3 walls, 15% infill; both tower parts upright.
- Folder name `bird feeders` contains a space — **always quote paths** in scripts/shell.
- Repo housekeeping: add this project to the parent `CLAUDE.md` project map when first geometry lands.

## Open items (decide during phases, not now)
- Exact split z and which ledge hides the seam (Phase 0 measurements decide).
- Whether the crown detail survives 0.3mm voxel remesh — if not, remesh crown at finer pitch as a separate body and re-union.
- Stagger distance for the front pairs (pick off renders — should read as "different floors," not a mistake).
- Whether the C-hook needs a retaining clip (wind lift-off) — decide after the hook coupon test on the real railing.
