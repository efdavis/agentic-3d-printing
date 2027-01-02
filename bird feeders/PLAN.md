# Chrysler Building Bird Feeder — Phased Plan (rev 7)

## STATUS (evergreen — read this first if resuming in a new session)

> **2027-01-01 evening (session 7): JOINT TEST PASSED, LOCK SET TO 2 DEG, FULL 128% FEEDER SENT TO THE PRINTER.**
> Eric on the reprinted base: cap 1 (lock 5) goes ~5 deg past lined-up, cap 2 (lock 10) ~10 deg (both by
> eye); cap 1 doesn't rock and is tight. So the printer adds next to nothing and LOCK_DEG is used as drawn.
> Cap 1 has no gap. Sent 10:46 PM ET: 282 g, 15h30m, translucent Polymaker PETG (not the gray PETG the
> joint was tested in), matte PLA under the cap only. NEXT: ask whether the cap closes, lines up and sits still.
> LOCK_DEG = 2 (rebuild: ALL OK, lift at lined-up 0.08 mm against 0.76 mm on the old feeder). Not 0:
> a cap that stops short can't be fixed by hand. Wear (his question): 0.05 mm off each thread face moves
> tight ~3.3 deg later; once the crush ribs are worn smooth, the thread still holds the ledge down to
> ~0.1-0.2 mm, which is why it is set tighter than either test cap.
> Checked: body identical to the one he printed 12-21 below z133; no mid-air plastic near the joint; the
> cap's mid-air spots are the ledge (on PLA supports) and the same crown arches that printed before; rim
> and ledge land at the same height within their layer as on the test. Only the cap depends on LOCK_DEG, so a
> wrong guess costs a cap, not a tower. File: `feeder_L7_v6_128pct.3mf` (Mac + project files).
>
> **2027-01-01 (session 7): JOINT TEST, FIRST TRY: CAPS GOOD, BASE BAD — REPRINT THE BASE ONLY.**
> Eric: caps 1 and 2 printed cleanly and the PLA snapped off; the tower-top base had circular strings
> inside, so neither cap went all the way on. Fit still untested. Cause: the new joint closed the bore
> to r 9.66 with a flat ring, 1.7 mm (printed) wide, over nothing: layer 11's four inner loops were
> printed in mid-air. The old tower did not have this (its thread faded in there). Supports were off for
> the base on purpose, because the real tower can't have any there, so the full feeder would have failed
> the same way. Fixed in `phase_joint_L7.py`: the cavity ceiling is now a 48 deg cone right up to the
> bore; mating surfaces unchanged, so both printed caps still fit. `mid_air()` slices the part and
> stops the build if any layer near the joint has nothing under it. Base-only file: `joint_test_L7.py
> --base-only` (now marked TOP). Peel the caps' brim ring off before testing: it is wider than the bore.
>
> **2026-12-31 (session 7): NEW CROWN JOINT — AWAITING A SMALL JOINT TEST PRINT, then the full 128% feeder.**
> Eric on the 128% print (0.16 layers): the cap stopped with a gap (his guess 1-2 mm) and toggled even
> when lined up. Cause: male and female threads were drawn in phase, so lined-up the cap was 17.5 deg
> short of tight and could lift 0.76 mm; nothing but the loose thread held it upright. That explains
> ~0.8 mm; the rest of his gap was never measured and that feeder has been given away.
> So both halves are new (`phase_joint_L7.py`): plain lands with crush ribs above and below the thread
> (the +0.05 mm friction fit from the food processor lid), a 2-start thread (either way of starting it
> ends lined up; with 4 starts, 2 of 4 ended a quarter turn off) that goes tight LOCK_DEG past lined-up,
> and a ledge that touches only along its outer 2.2 mm. Clearances are in PRINTED mm: one build per size.
> `joint_test_L7.py` = tower top + two caps (LOCK 5 and 10 deg) at 128%. Pass: a cap closes flush all
> round, stops lined up, doesn't rock. Use the lowest number that still reaches lined-up; if it goes n deg
> past, LOCK_DEG = its lock - n + 1. Then `rebuild_L7.py LOCK 1.28` (checked at 7 deg: ALL OK, 96 ml).
> Supports (Eric): PLA on the cap only, PETG on the body (`CAP_OVERRIDES` in `feeder_x2d_project.py`):
> 128% = 281 g / 15h29m (old cap) vs 322 g / 17h49m with PLA contact everywhere.
>
> **2026-12-16 (session 5): THREAD VARIANTS PRE-BUILT + STRENGTH CHECK.**
> Overnight test print (Eric, X2D): `test_ports_L7.stl` (z62-116 slice, both L3
> ports, pour test) + `thread_ladder_coupon.stl` on one plate (`test_ports_L7.3mf`).
> `rebuild_L7.py C [C ...]` = one command: `phase_solid_split_L7.py` (THREAD_CLR=C,
> thread_ladder's trapezoid profile: male crest 40%, female groove 52%) ->
> `phase_port_scoop_L7.py` -> `phase_hanging_L7.py`, in `build_L7_clrC/`, then
> checks closed meshes, body/cap collision 0, SEALED (96.4ml), and the closest
> plug-to-ring approach. Built all three: 0.30 / 0.40 / 0.50 -> min gap 0.296 /
> 0.376 / 0.438mm (old 0.25 symmetric thread: 0.096mm at the flanks). Radial
> engagement = 0.8 - C (0.5 / 0.4 / 0.3mm). Cap is identical for all three.
> Print files: `build_L7_clrC/body_L7_clrC.stl` + `cap_L7.stl`. Coupon ring with
> 1 notch = 0.30, 2 = 0.40, 3 = 0.50. Coupon is O14.4 (pre-widening), building
> O18.7, same pitch/depth/profile; if two rings feel close, take the looser.
> Rebuilt body = the session-4 file except the thread ring, plus a 0.09mm sliver
> (9mm3) on the inside of the z8-34 cavity wall (library-version noise, harmless).
> Strength: see HANGING.md "Level 7 strength check". Short version: the hanging
> load no longer passes through the threads, and worst-case stresses are 0.1-0.8
> MPa across layers at 32 N on ONE lug; the cord/wire is now the weak link.
> NEXT: read the overnight results (pour/spill test, which coupon ring spins
> free), pick the matching build, user gate -> freeze level 7.
>
> **2026-12-15 (session 4): LEVEL 7 BUILT — BIGGER SEED MOUTHS + NEW HANGING
> LUGS — AWAITING USER GATE.** Field report: a printed feeder (the OLDER narrow
> body with the 2026-09-04 tabs, not level 6) split/broke while hanging from a
> cord; pieces lost. Likely weak point: the old tabs (O2.6 vertical hole, ~0.85mm
> wall, 3mm under the seam). `phase_port_scoop_L7.py` (from level 6): each baffle
> edge now sits at lip + tan(25 deg) x run (seed pile fed at the baffle slopes down
> outward at repose, 30-38 for sunflower, and stops short of the lip) instead of
> lip - 0.75. Protrusion per level L1 9.0 / L2 6.0 / L3 7.0. Mouths 12.5 / 8.8 /
> 10.0mm tall (were ~4.3). Roof raised to cover the open tunnel up to the
> inward-moved baffle; sweep crown grown to match; L1 roof trimmed at the tier-2
> wall plane (poked onto the tier-1 ledge). DO NOT clip bosses with
> chrysler_solid_wide.stl: it differs from the body at the -X lane and opened a
> hole under the -X port. `phase_hanging_L7.py`: two lugs on +/-X, top z141 (below
> the z143-152 thread ring), 10 wide x 9 proud x 15 tall + 45 deg underside,
> horizontal O5 teardrop cord hole with flared ends, 2mm+ plastic all round.
> Gates (`gates_L7.py`, crop-based; full-mesh rays OOM at 15GB): pour 69% (L6 85%),
> channels L2 12.1 / L1 22.7 / L3 14.1mm; SPILL: steepest column-to-outside line
> descends 22-23 deg, 0 paths at >=27 deg (new criterion: level 6 blocked even
> level lines); shelf L2 0.6-0.8, L3 0.4mm2; L1 5.4mm2/port = pre-existing 0.8mm
> cavity stair treads identical in level 6, newly inside the gate window. SEALED
> (-96.4ml, was -99.7). Ceilings 0.0mm2 >1mm at 45 deg. Plastic 118.8cm3.
> Side effect: near-level sightlines now pass through the L2 ports (light visible
> through), by design. Output `solid_body_L7_hang.stl`. Level 6 files untouched.
> NEXT: user gate -> freeze as level 7; thread coupon still unprinted.
>
> **2026-09-17 (session 3f, cont.): SCOOPS FILLED UNDERNEATH — AWAITING USER
> GATE.** User cropped an L3 scoop's underside on the cutaway: "can this part
> print without support? ... instead of a overhang filled in from the
> bottom". It was the 2.2mm tunnel-floor plate's 40° underside hanging over
> the cavity (`THR=45 check_ceilings.py`: 172mm² overhanging 1.5-1.9mm, all
> six scoops). `scoop_front()` sweep now carries a full-width KEEL below the
> tunnel centre line, so each boss underside is the side profile's 50°
> under-chamfer down to the wall (L1's lands on the floor; the front drain
> channel still cuts through — cuts come after the union). Bosses L2/L1/L3
> 1975/2859/1950 → 3104/4230/3053mm³. `solid_body_6scoop.stl` (1,198,642
> tri) = AA_LATEST. Gates: pour 85%, spill 0 ×6, shelf ≤0.48mm², SEALED
> (−99.7ml void, was −103.5 → the keels cost ~4ml), ceilings 0.0mm² over
> 1mm at BOTH 30° and 45°. Exterior unchanged. NEXT: user gate → freeze as
> level 6 → re-run `phase_hanging.py` on this body.
>
> **2026-09-14 (session 3f, cont.): 6-PORT BUILD — ALL GATES PASS, 2 HIDDEN
> DEFECTS FIXED, AWAITING USER GATE.** `solid_body_6scoop.stl` (1,209,624
> tri) = `AA_LATEST_port_sample.stl`. Gates: pour 85%, channels 13.1 / 29.7
> / 17.1mm; SPILL 0 escapes on all six (signed, per-port crops); SHELF
> interior-exposed L2 0.46+0.36, L1 0+0, L3 0.27+0.27mm²; SEAL test SEALED
> (−103.5ml void); CEILINGS 0.0mm² overhanging >1mm (481mm² of ≤0.8mm
> staircase steps, by design). Fixes, in order: (a) the shelf gate counts
> only faces whose air lies INSIDE the envelope (L1's 30-39mm² was the
> tier-1 roof ledge outside); (b) sweep apex rounded 2.8 so the 55° roof
> cuts it everywhere (a 40° crown strip, ~2.5mm²/port, was the boss top
> near the wall); (c) HOLLOWING BUG, pre-existing since the widening and in
> level 5: the column cavity's back-right corner was SOLID z78-142 (back
> wall 6mm) — trimesh section loops at z120/z145 self-intersected,
> buffer(0) cracked them, the 2.7mm inset widened a crack into a 5.4mm cut.
> `cross_section_region` now uses exact manifold3d slices → cavity mirrors
> front/back (±13.98), capacity 108 → 115ml; (d) every baffle lip underside
> was a flat 2.2 × 13-15mm ceiling over its mouth (a bridge past Bambu's
> 10mm tree-support limit, inside the cavity) → chamfered 50° rising inward,
> lowest edge unchanged (spill still 0). New checkers in the folder:
> `check_seal.py`, `check_ceilings.py` — run both before showing any body.
> Exterior unchanged. Renders `renders/six_*.png`, `six_cutaway.png`.
> NEXT: user gate → freeze as level 6 → re-run `phase_hanging.py` on this
> body (HANGING is still built on the old one).
>
> **2026-09-13 (session 3f, cont.): LEVEL 5 FROZEN + 6-PORT BUILD** (the
> build log; superseded by the entry above). User approved rev3b below ("much better, save this snapshot,
> call it level 5") → `frozen/level5_2026-09-13/` (solid, both bodies, cap,
> the three scripts, README). Then: "add the ports back like the other tower"
> — the pre-widening 6-port layout (user's reference image = PORT_REDESIGN's
> keep list). `phase_port_scoop.py` now builds all six: L2 sides unchanged;
> L1 base front/back Ø18 (circle z21-39, x=0; walls 23.14/20.37) and L3
> column front/back Ø14 (z89-103, x=-1.06; walls 16.93/14.05) via
> `scoop_front()` — same scoop concept, baffle + roof derived from each
> port's own tip/apex. Pegs per the keep list (L1 z6; L3 z68 on the tier-3
> face, root 0.45mm shy of the cavity). DRAIN CHANNEL under the front L1
> boss (it sat on the front door's weep slot). Spill gate made SIGNED for
> all ports (the old |x|<4 test missed rays crossing to the far wall).
> FOUND on the first run: the signed spill test FAILED the L2 SIDE ports
> (−X 830 escapes, +X 18). L2's baffle was an absolute local y=-6.7, which
> sits past the −X tip (-7.62) on the thicker wall — no baffle at all there,
> a ~17mm open mouth; a full feeder could spill. Level 5 has this defect
> (noted in its README). Fix: L2 now built by `scoop_front()` too (baffle +
> roof relative to each tip; exterior identical). Gates now run on per-port
> crops with a cap plate past each tip (the full-mesh oblique rays took
> 2h+/23GB). Output `solid_body_6scoop.stl`; gates / seal / render: PENDING.
>
> **2026-09-13 (session 3f, cont.): rev3b — cleanups on rev 3 (user: "good!
> looks better", two fixes) — AWAITING USER GATE.**
> (1) GAP ROW ("the original has a gap in the window line where there are less
> windows"): facade maps show both original SIDE faces skip one whole row at
> z78.8-81.4 — outer strip pairs + corner groups stop, only the center strip
> pair runs through. Recreated in `phase_solid_widen.py`: the stack row between
> spandrel cuts 78.1/80.8 blanked flush to the spandrel plane (+X 13.96 /
> -X -16.09) except |y|<1.9 (center pair). Verified flat (0.000mm), center
> pair intact (0.26mm recess). Sides only — front/back had the transition
> block there in the original; offer to extend if the user wants it to wrap.
> (2) "DOUBLE CHIN" on the -X port: the -X lane is 3.93mm proud of the
> recessed tier-1 channel and its bottom (z42.4) sat 1.35mm under the port
> lip, so the 40° tunnel dipped below it and the scoop's floor wedge hung out
> as a lump (z38-42). Same spot had a REAL SEED LEAK (pre-existing in the lane
> builds): lane wall (-16.09..-13.12) and channel wall (-12.16..-9.20) didn't
> overlap; the hollowing opened a 0.4mm slit at z42.0-42.4. Fix: lanes start 2
> rows lower (TIER1_ROOF 37.6, a stack spandrel line) + split's cavity now
> WIDENS at 45° (`footprint()`; was a flat step).
> (3) Lanes clipped to the channel (y ±10.5; wing walls ±9.8) — at ±18 the
> column's corner windows poked 0.1-0.2mm through the tier-2/3 front/back.
> (4) That clip exposed a 2nd leak: the tier-3 roof is a deck ~0.7mm below
> its parapet and the column overhangs the old transition-block footprint →
> air gap under the column, reached by the cavity. DECK SEAL: column footprint
> filled z70.5-71.85, clipped 0.2mm inside the tier-3 outline.
> VERIFIED: SEAL TEST (plug throat + L2 mouths + both drainage doors, count
> surface shells; sealed = separate inward void shell) → base SEALED
> (-100.8ml), ported SEALED (-100.4ml). Breach scan (cavity − building): only
> the front drainage door (by design). Stack joints ≤50µm. Chin cutaway clean.
> 108ml, Ø19.2 throat, 0.00mm³ collision; L2 pour 86%, spill 0 escapes
> (pre-cover run, same port geometry). Lanes proven pure stack by ray
> periodicity (0 breaks, |y|<8.5, both sides); column center strips repeat to
> ≤4µm (the thin lines on the depth maps were raster artifacts). SHELF GATE
> failed at 5.7mm²: the widening chamfer's flat treads at the channel edges
> (|y| 9.2-9.9) beside the boss. Fix: 60° TREAD COVER wedges in
> `phase_port_scoop.py` → rerun: shelf 0.02mm², pour 86%, spill 0/17,820 —
> ALL GATES PASS; seal test SEALED (base −100.8ml, ported −100.3ml void).
> Promoted to `AA_LATEST_port_sample.stl` (1,237,844 tri, manifold reload OK).
> NEXT: user gate →
> L1 + L3 scoops → freeze. (Per-slice "wall ring" leak scans are unreliable —
> duplicate section loops fool them; use the shell test.)
>
> **2026-09-13 (session 3f): PATTERN-TRUE WIDEN rev 3 (SPLICE + STACK) —
> superseded by rev3b above.** User rejected rev 2 in Bambu: "windows are still
> messed up... looks like a bar code." Root causes: (a) union of offset
> translated copies lets one copy's wall fill the other's windows — this
> facade is only ~0.48 self-similar at one bay (negative at three), and rev
> 2's 0.6mm "pitch" was mesh ripple (true bay 4.03mm); (b) the z71.8-86
> "prism" and the side-lane fill were EXTRUSIONS of one slice, turning every
> window into a full-height groove (the synthetic lane-window cutters were a
> patch over that — removed). `phase_solid_widen.py` rewritten: (1) vertical
> splice at measured identical-profile planes x -5.00→+2.85 (w7.85, 0.3µm)
> and y -4.15→+4.15 (w8.30, 0.9µm) → +2 bays each way, column 30.05×33.84,
> faces exact planes (face centers constant z86-150); (2) one real window
> row z91.6-94.3 (pitch 2.70, mid-spandrel cuts, sym-diff 0.034mm²) stacked
> down to z42.4 — full column above the ledge, clipped to the side lanes
> below. Joints overlap 0.02 / 0.15mm (touching-only joints split into two
> bodies and halved the cavity — caught by the section check). Verified:
> every section z50-150 is ONE polygon, overhang past ledge 0.00mm², body
> watertight, capacity 108ml, throat Ø19.2, collision 0.00mm³. L2 scoops
> re-probed (lane faces +X 13.96 / -X 16.09, cavity 10.99 / 13.12): pour 86%,
> tip channel 13.11mm; spill 0/17,820 escape rays, shelf 1.63mm² exposed — ALL GATES
> PASS; shipped as AA_LATEST_port_sample.stl (= solid_body_L2scoop.stl). Renders:
> rev3_vs_original.png (same crop vs original, front + side), wide3_*,
> rev3port_*. Lesson → FEEDER_RECIPE "Resizing a facade". NEXT: user gate →
> L1 + L3 scoops → freeze.
>
> **2026-09-06 (session 3e): PATTERN-TRUE WIDEN rev 2 (translate-union) —
> REJECTED 2026-09-13 (barcode); superseded by rev 3 above.** The user rejected 3d's x1.3 SCALE ("messed up the window pattern"
> — it stretched every window 30%). `phase_solid_widen.py` rebuilt: the
> shaft is now the UNION OF 4 RIGID TRANSLATES of the original (offsets
> pitch-snapped: ±3.6 x = 12 grooves @0.6mm, ±4.25 y = one 4.05 bay +0.2
> flush-seat slip), so the facade relief is MOVED, not stretched; fluted
> top + crown stay scaled (1.324/1.332) to mate. Column 29.4×34.1, flush
> on the ledge in y. Split re-run: capacity 114ml, throat Ø19.2, 0.00mm³
> collision. Scoop L2 re-cut per-side (walls 13.45/15.59, cavity
> 10.28/12.35, tips keep 5.5mm protrusion → 11.6mm pour channel): ALL
> GATES PASS (pour 79% — up from 63% —, spill 0/17,820, shelf 2.95mm²).
> Scoop sliver acceptance is now LENGTH-based (<0.05mm), not location.
> Renders wide2_*, pattern_compare.png. NEXT: user gates the pattern fix →
> L1 + L3 scoops → freeze.
>
> **2026-09-06 (session 3d): SIDE-CHANNEL FILL — superseded by 3e (scale →
> translate).** The
> user rejected 3c's corbel feet ("no overhang... the middle road can just
> be one continuous lane downwards... jutting out the interior part however
> much it needs to line up"). The corbels are GONE; instead the column's
> side-strip cross-section (grooves included) extrudes straight down
> z42.4-72.2, filling the side-channel recesses flush with the column face
> (+X 13.82 / -X -15.93, symmetric about the shaft axis). Wings/tier outer
> walls untouched; front/back unchanged (they seat flush). L2 scoops are
> now built PER SIDE in phase_port_scoop.py (SIDES list, per-side wall_out)
> — thicker walls lengthen the tunnels: mouths now +X z35.9-43.0 (7.1mm),
> -X z34.1-43.0 (8.9mm) — taller than 3c's 6.3mm, strictly better. All
> gates PASS (pour 63%, spill 0/17,820, shelf 0mm2 exposed); split 0.00mm3
> collision, throat O19.2. Renders: wideAsm_* (see _left for the lane),
> straightened_streakzone, wideL2zoom_*. NEXT: user gate -> L1 + L3 scoops
> (L1 front/back z21-39 O18; L3 on the straight shaft z89-103 O14) -> freeze.
>
> **2026-09-06 (session 3c): STRAIGHT-SHAFT REBUILD — corbel feet rejected at
> user review, superseded by 3d.**
> After seeing 3b in Bambu the user rejected the graded shoulder ("why isn't
> this straight... make the face a straight line down") — his "streaks" =
> the shaft's grooved pier strips, and the bend was the z62-71.7 morph grade
> + the angled transition. User chose "Shaft straight to the ledge" from
> options: the ANGLED TRANSITION (z71.7-84, arch relief + eagles + squiggly
> corners) is GONE, replaced by the x1.3 shaft cross-section (window-row
> slice z93, deepest groove relief) extruded straight down to the tier-3
> ledge. Below z71.8 everything reverts to ORIGINAL unscaled geometry (tiers
> crisp, no shoulder, no eave, no shear artifacts; original L1/L2 wall
> coords restored). Two 45° corbel feet (z~68-71.9) catch where the shaft
> overhangs the recessed SIDE channel faces (+X face steps 12.9->10.81 above
> z66.5 — probed; front/back seat flush). phase_solid_widen.py now builds
> 3 rigid slabs via manifold3d directly (no vertex grading). Whole pipeline
> (widen/split/scoop) is manifold-direct now — trimesh's is_volume guard
> false-rejects the float32 slab-joint slivers. Split: 0.00mm3 collision,
> throat O19.2. Scoop gates PASS: pour 63%, spill 17,820 rays 0 escapes,
> shelf 0mm2 exposed. Renders: wideAsm_*, straightened_streakzone,
> wideL2zoom_*. NEXT: user gate -> L1 + L3 scoops -> freeze.
>
> **2026-09-06 (session 3b): TOWER WIDENED x1.3 + L2 SCOOPS RE-CUT — superseded
> by 3c (shoulder rejected at user review).** User direction: the tower column was too
> narrow; everything above the tiers widens 30% uniformly about the shaft
> axis (-1.06,0), crown included, height unchanged. Tier treatment chosen
> from rendered mocks: variant C "sloped shoulder" (z62-71.7 grades x1.0->
> x1.3; tiers keep crisp setbacks; grade starts ABOVE the L2 arch apex
> z60.65 so the approved ports are untouched). NOTE at gate: the flared
> shoulder overhangs tier-2's facade ~2.5mm/side — reads eave-like up close.
> Pipeline now: `phase_solid_widen.py` (frozen solid -> chrysler_solid_wide
> .stl, pure vertex morph) -> `phase_solid_split.py` (reads the WIDE solid;
> thread ring x1.3: plug core O18.7, throat O19.2, ring OD O26.6 + moat
> collar to the y-walls + Ø20.9 mouth bore because interior window-relief
> bumps hit the plug — 66mm3 collision caught by the assert; staircase steps
> now clipped to their own band's core — the widened transition is WIDER
> than tier 3, unclipped steps punched the facade; tier-3 band sampled at
> its bottom z63.6 or walls thinned <2mm) -> `phase_port_scoop.py` (L2
> scoops+pegs+doors; APPROVED pattern 2026-09-06, frozen/L2scoop_2026-09-06)
> -> renders `wideL2_*`/`wideL2zoom_*`. Split: 0.00mm3 collision, ~101ml
> (was 86). Scoop gates on the wide body ALL PASS: pour 63% (O19.2 throat),
> spill 17,820 rays 0 escapes, shelf 0mm2 exposed. GOTCHA (2026-09-06): the
> wide body STL reloads with 1-3 sub-10µm sliver edges at the seam rim
> (z152.25, float32) — trimesh is_volume/is_watertight refuse it but
> Manifold() accepts; phase_port_scoop now calls manifold3d DIRECTLY and
> tolerates ≤8 odd edges confined to z151-153 (anything else still fails).
> Old narrow body superseded; solid_body/cap.stl are now the wide ones.
> NEXT: user gate on widened build -> L1 (O18, z21-39) + L3 (O14, z89-103)
> scoops -> freeze.
>
> **2026-09-04 (session 3): L2 SCOOP SAMPLE BUILT, AWAITING USER GATE.**
> `phase_port_scoop.py` → `solid_body_L2scoop.stl` (body + both L2 angled
> scoop ports + L2 pegs z28.75 + open doors; no visors anywhere; L1/L3 not
> cut yet). Tunnel = the approved teardrop profile SHEAR-swept at 40° rising
> outward (facade opening pixel-identical); wall-hugging boss, 5.5mm
> protrusion (tips ±4.47 → 8.94mm clear pour channel), 55° shed roof, 50°
> under-chamfer, 2.2mm baffle lip putting the mouth top at z43.0 = 0.75mm
> BELOW the aperture lip (43.75) → zero downward escape rays by geometry.
> Mouth: 6.3mm tall × ~13mm wide (flagged: black-oil min dim ~4-5mm).
> Probed first: channel wall is continuous z~22-54 (inner x≈9.97, outer
> 12.90), so mouth (z36.7) + chamfer root are on real wall. GATES ALL PASS:
> pour 70% of throat rays reach the floor (blockers = shed roofs, which
> shed); spill 17,820 rays 0 escapes; shelf 0mm² exposed shallow surface
> (the 40° tunnel floors are roofed by the bore ceiling, median 13mm cover).
> Renders: `renders/l2scoop_*` (7 std views) + `l2zoom_{port,section,bowl}`
> (`render_l2zoom.py`). GOTCHA: trimesh intersects_location on this mesh
> crashes silently over ~10k rays — chunk to ≤1500 (script already does).
> NEXT: user gate on the L2 sample → then L1 (Ø18, z21-39) and L3 (Ø14,
> z89-103, face x=-1.06) scoops same pattern, then freeze to frozen/.
>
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
