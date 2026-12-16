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
