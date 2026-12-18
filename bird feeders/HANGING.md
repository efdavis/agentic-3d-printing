# Hanging the Chrysler feeder — brainstorm (2026-09-01) + implementation (2026-09-04)

Status: IMPLEMENTED, awaiting render gate. User picked (2026-09-04): wire
bail + snap-on C-clip at the rail + snug drop + 1.6–2.2mm stiff wire on
hand. See "As built" at the bottom; the brainstorm below is history.

## Site + constraints (from session 1, still true)
- Deck railing: horizontal top rail Ø13mm; vertical bars Ø13 @ 140mm gaps.
- Feeder hangs centered in a gap, front (−Y, entrance face) toward deck.
- Cap (z152.45–250, ~98mm tall) must unscrew IN PLACE for refills: hanger
  must not block ¾-turn + ~9mm lift + tilt-out. ⇒ all hardware on the BODY,
  below the seam.
- Total hung weight ≈ 500–650g (body ~350g + cap ~150g + seed ≤60g).

## Placement decision (analysis)
**Under the band molding at z≈151 (just below the seam), on the ±X side
faces.** Why: above the CG (≈z60–75 loaded ⇒ hangs level, stable); the
band's shadow line absorbs hardware visually (the one spot that doesn't
interrupt the architecture); body-side of the seam; symmetric sides keep
the front facade clean. Rig: two lines to the rail tied ~100mm apart (not
one point) to stop rail-axis sway and lock rotation.
Shaft walls there: x −12.17 / +10.05 outer, cavity x −9.5..7.3; interior
z143–152 is the thread ring + funnel — DO NOT drill through-holes here
(they'd puncture the throat).

## Options (ranked)
1. **Wire bail (lantern handle in wire) — recommended.** Two blind sockets
   (Ø2.2 × 6mm deep, angled ~30° up) under the band on ±X; user bends
   ~1.6–2mm stainless wire into a tall bail arcing over the crown (needs
   ≥260mm developed length; apex ≥25mm above spire tip for rail drop),
   ends hook into the sockets. Swings aside for refills; removable;
   near-invisible; wire carries the load easily. Print cost: 2 tiny
   sockets. Test: bend a coupon bail on the real railing first.
2. **Teardrop-eye tabs.** Two printed tabs (~8×10×3mm) under the band,
   teardrop hole Ø4; string/braided steel ties through. Tabs load in
   TENSION (strong direction), support-free (45° underside), hide in the
   molding shadow. No metal work needed.
3. **Reinforced hang pegs (user idea).** Matches the port-peg language but
   loads the root in bending across layer lines — would need Ø10 + gusset,
   visually loud. Tabs (#2) are this idea in its strong orientation.
4. **String through wall holes, knotted inside (user idea) — VETO.**
   At the right height the holes would puncture the thread ring/throat;
   knots live in the seed cavity (leaks, wet string, no re-stringing).
5. (Rejected earlier eras: printed rigid handle with arms over the crown —
   heavy visual mass; spring clips — PETG creep. Compression-shoulder
   handle remains a fallback if the user wants an all-printed solution.)

## Open questions for the user
- Wire bail vs printed tabs (vs all-printed handle)?
- Hook onto the rail: plain hooks over Ø13, or a C-clip that snaps on
  (wind lift-off)? Old plan: C-hook 13.5–14 ID, ~10mm mouth + coupon test.
- Does he want the feeder snug to the rail or dropped lower on lines?

## As built (2026-09-04)

**Measured deviation from option 1, flagged at the gate:** the spec'd
blind sockets (Ø2.2 × 6mm) are impossible — ray probes show the ±X wall
at y=0 runs from the face (x 10.05 / −12.17) to the female thread CREST
at only ~2.4mm of depth (crest reaches x 7.19; the 4-start pattern means
no z placement avoids it). A 2.4mm blind socket is releasable by
spreading one leg (squirrel risk). Adaptation: keep the wire bail, anchor
it in two small PIERCED TABS (option 2's tab doing option 1's job):

- **Tabs** (`phase_hanging.py` → `solid_body_hanging.stl`, watertight):
  6w × 4.4 proud × 5 tall under the band on ±X, y=0; top z149.0; 45°
  chamfered underside (support-free); vertical Ø2.6 through-hole at
  2.15mm off the face. Holes live entirely OUTSIDE the original wall —
  0.0000mm³ overlap asserted, throat untouched by construction. Wire's
  horizontal end-runs bear on the tab TOPS in compression (root bending
  ~0.2MPa at 650g); tips drop into the holes → can only exit upward, so
  no spread-to-release failure. Wire run (z150.2) tucks under the z151.5
  band line.
- **Bail** (`bail_template.pdf`, 1:1, print 100%): flat/planar, ~342mm
  developed (cut 370). Tips ±13 → runs to ±19 (clears the cap's 15.7mm
  unscrew swing radius) → risers to a 70mm apex run at z272 (feeder
  frame). All coords s = x+1.06 about the shaft axis.
- **Clips** (`rail_clip.py` → `rail_clip.stl`, print 2, first = coupon):
  C-clip, ID 13.6 over the Ø13 rail, 10mm mouth + lead-in flares,
  8mm wide, snaps on SIDEWAYS (mouth toward deck) so gravity loads the
  solid ring, never wedges the mouth. Plumb tab below with Ø3.0 hole
  13mm under the rail axis; two clips ~52mm apart on the apex run lock
  yaw + sideways rock. Thread clips onto the wire before bending the
  second apex corner (holes are closed).
- **Drop:** rail center z285 → rail bottom z278.5 → spire tip (z250)
  rides 28.5mm below the rail: cap unscrews, lifts 9mm, tilts out ±Y
  (between the bail legs) in place. Refill needs NO bail removal.
- Preview: `make_hanging_preview.py` → `hanging_preview.stl` (render
  only); renders `renders/hangbody_*`, `hangfull_*`, `hangclip_*`.
- Note: `solid_body_sampleport.stl` reloads NON-watertight (6 pinch
  edges, float32 round-trip) — `phase_hanging.py` regenerates the port
  body in-memory via `phase_port_sample.py` before cutting.

Fallback if the tabs are rejected at the gate: 2.4mm blind sockets
(weaker retention) or a visible Ø6 boss to regain depth.

## Level 7 strength check (2026-12-16)

Lugs from `phase_hanging_L7.py` (replace the tabs above): +/-X, top z141,
10 wide x 9 proud x 15 tall, horizontal O5 teardrop hole 4.5mm off the
face with 1mm flared ends. About 2mm of plastic outboard and inboard of
the hole and about 4mm above it (teardrop point z137.0, top z141).

Weight, full, 100% infill: body 118.8cm3 + cap 34.2cm3 of PETG (1.27 g/cm3)
= ~195g, plus 96ml of seed (~40-60g) = ~250g. Design load: 32 N on ONE
lug (650g x 5 for gusts/squirrel jumps; about 13x the feeder's weight).

| Load path | Area / section | Stress | Direction |
|---|---|---|---|
| Body walls below the lugs (min section z92.5, through L3 ports) | 315 mm2 | 0.10 MPa | across layers |
| Lug bridge over the hole, both ends held (span 5, 10 x 4) | Z = 26 mm3 | 0.8 MPa | along layers |
| Same bridge as a pure cantilever (outer column cracked) | lever 4.5 | 5.5 MPa | along layers |
| Outer column beside the hole (half the load) | 2 x 10 mm | 0.8 MPa | across layers |
| Lug-to-wall joint (shear) | 10 x 15 mm | 0.2 MPa | along layers |

Section scan (horizontal cuts every 0.5mm, z9-152): min 568 mm2 in z9-44,
405 in z44-72, 315 at z92.5, 379 in z126-152. Even a poor PETG layer bond
(~5 MPa) leaves more than 6x margin at a load already 5x the design weight.
The thread ring (z143-152) sits ABOVE the lugs, so hanging puts no load on
the threads at all; they only hold the cap down.

Field failure (2026-12-15, older narrow body, pieces lost): the numbers say
bulk plastic strength was never close. The likely culprits are local: the
old tabs had ~0.9mm of plastic outside a sharp-edged O2.6 hole (a cord saws
through that), or the cord itself. Hang L7 from stainless or coated steel
wire (up to ~4mm fits the O5 hole), not string or nylon cord.

## Lug v2: smoother "ear" shape (2026-12-18)

Eric: "can we make these look better? smoother, more integrated to the tower".
`phase_hanging_L7.py` now hulls a rounded head (12 wide x 14 tall ellipse, 8mm
thick, 2mm rounded rim) around the same O5 teardrop cord hole (same place:
4.5mm out, z133.5) to a 12 x 26.5mm pad on the wall, plus a short 68 deg skirt
round the root. Underside 47 deg at its flattest (asserted >= 45: no supports).
Sticks out 10.5mm (was 9). Before/after: `renders/lugs_before_after.png`.

| Load path (32 N on ONE lug, as above) | v1 block | v2 ear |
|---|---|---|
| Plastic above the teardrop tip | 4.0 x 10 mm | 3.5 x ~8 mm, thickening to 7mm toward the wall |
| Bridge over the hole, both ends held | 0.8 MPa | ~1.3 MPa |
| Same, pure cantilever (outer side cracked) | 5.5 MPa | ~9 MPa (still ~5x under PETG along layers) |
| Column outside the hole | 2 x 10 mm, 0.8 MPa | 3.5 x 8 mm, 0.6 MPa |
| Lug-to-wall joint (shear) | 10 x 15 mm, 0.2 MPa | 12 x 26.5 mm, 0.1 MPa |

Rebuilt with `rebuild_L7.py 0.30`: closed, cap collision 0, sealed 96.4 ml,
thread min gap 0.296 mm, all OK.

## Lug v3: smaller ear for string or wire (2026-12-18)

Eric: "I'm just going to be feeding in like string or a wire. I don't think
they need to be that big ... reduce them". Same ear shape, scaled down:
O3 teardrop hole (3.2mm out, z133.5; takes string or wire up to ~2.5mm,
not paracord), head 8.4 wide x 10 tall ellipse, 6mm thick, 1.5mm rim, pad
9 x 18.5mm, 1mm skirt. Sticks out 7.4mm (v2 10.5). Adds 1.2 cm3 (v2 2.9).
Underside 47 deg at its flattest (asserted >= 45: no supports). The hole is
a teardrop because the body prints upright, so the hole lies on its side:
a round hole's roof would be flat-ish overhang; the 45 deg point prints clean.
Before/after: `renders/lugs_v2_v3.png` (Mac only).

| Load path (32 N on ONE lug, as above) | v2 ear | v3 small ear |
|---|---|---|
| Plastic above the teardrop tip | 3.5 x ~8 mm | 2.9 x ~5 mm, thickening toward the wall |
| Bridge over the hole, both ends held | ~1.3 MPa | ~1.7 MPa |
| Same, pure cantilever (outer side cracked) | ~9 MPa | ~12-14 MPa (still ~3x under PETG along layers) |
| Column outside the hole (half the load) | 3.5 x 8 mm, 0.6 MPa | 2.7 x 5 mm, 1.2 MPa (across layers) |
| Lug-to-wall joint (shear) | 12 x 26.5 mm, 0.1 MPa | 9 x 18.5 mm, 0.2 MPa |

32 N is 10x one lug's real share (~3.2 N), so v3 keeps a wide margin.
Rebuilt with `rebuild_L7.py 0.30`: closed, cap collision 0, sealed 96.4 ml,
thread min gap 0.296 mm, plastic 117.1 cm3, all OK. No new mid-air start
points (110 local minima before and after, none near the lugs).
