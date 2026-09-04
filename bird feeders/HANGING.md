# Hanging the Chrysler feeder — brainstorm (2026-09-01, pre-implementation)

Status: BRAINSTORM ONLY. User will pick a direction; implement on the
current 6-port body (`solid_body_sampleport.stl` state, seam z152.25).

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
