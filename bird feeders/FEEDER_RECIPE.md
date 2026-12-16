# Building → Bird Feeder: the repeatable recipe

Distilled from the Chrysler Building feeder (2026-08/09). Use this to make
feeders from other landmark models (Empire State, etc.). The scripts named
here live in this folder and are the reference implementations.

## Pipeline (per building)

1. **Consolidate solid** (`phase0_5_solid.py`): import OBJ, scale to ~250mm,
   solidify glass 0.9mm INWARD (outward erases the window recesses), join
   ALL groups, cut the mast where it drops below ~Ø1.4 (measure per-z radial
   profile first), voxel remesh **0.15mm** (0.3 rounds ~1.5mm windows into
   dots), planar-decimate ~2°. Graft a needle following the ORIGINAL
   measured taper (`phase_solid_needle.py`). Gate the look vs the raw model
   — the user compares in Bambu and will catch any detail loss.

2. **Probe before placing anything**: z-sections for tier table + seam
   candidates; multi-hit rays for wall/faces (facades lie — Chrysler's side
   faces were recessed 8mm into a channel; walls varied 2.7–5.4mm).

3. **Hollow + hidden twist-off** (`phase_solid_split.py`):
   - Cavity = per-band section polygons (EXACT manifold3d slices, union of
     outer loops — trimesh loops can self-intersect, XOR breaks on welded
     meshes) eroded 2.7mm, extruded. Never boxes (courtyards).
   - Seam hides at a setback corner or band molding. **Throat Ø is capped
     by the narrowest section dimension at seam height** — surface this
     tradeoff to the user before building (ports below the seam vs wide
     fill opening are usually in tension).
   - Thread: internal 4-start, pitch 3, depth 0.8, clearance 0.25/side
     (`threaded_tube`, global-z phase). Female ring OD embeds ≥0.25 into
     walls; verify assembled collision == 0.00mm³. Print a thread coupon
     before the big pieces.

4. **Support-free interiors (closed cavity ⇒ no trees, ever)**:
   - Tier ceilings → staircase chamfers (10×0.8mm steps ≈ 45°).
   - Ring underside → ≤45° funnel cone (doubles as pour funnel).
   - Round holes → teardrop (45° arch top).
   - NO tangent surfaces: every union needs ≥0.25mm real overlap, else the
     float32 STL round-trip makes non-manifold seams. Always reload the
     exported STL and re-verify `is_volume`.

5. **Ports/pegs/hoods** (`phase_port_sample.py`): per port —
   - Teardrop bore, sized to the face (Ø18 base tier, Ø14 narrow faces).
   - Interior **leaning visor**: shields the hole's upper ~40%, seed
     reaches a well behind the lower half only from below (8mm root gap +
     side gaps) at repose. NOT a ramp above the hole (it channels seed OUT
     — verified failure). Root chamfer >45°, face ~10° lean, shed-roof top.
     In narrow cavities slim the visors so facing pairs leave ≥5–7mm flow.
   - Integral peg Ø7×35 exposed, 12° up, ~11mm below the hole's lower lip,
     root embedded ~2mm, NEVER reaching the cavity. One small external tree
     per peg is accepted.
   - Build ONE sample port → render → user gate → replicate.

6. **Package**: both pieces flat on z=0 side by side (`make_flat_plate.py`),
   keep an `AA_LATEST_*.stl` copy so the newest file sorts first. PETG,
   3 walls, 15% infill, upright; cap needs a brim (stands on its plug).

## Resizing a facade (e.g. widening the column) — learned 2026-09-13
Never scale, extrude, or union-over-itself a patterned facade. All three
were tried here and all three were rejected by eye:
- **Scaling** stretches every window (x1.3 = 30% fatter windows).
- **Union of offset copies** → barcode: one copy's wall fills the other's
  window recesses. Real facades are NOT clean tiles (Chrysler shaft: 0.48
  self-similar at one bay, negative at three), so copies never align.
- **Extruding one horizontal slice** turns every window in it into a
  full-height groove → barcode.

Do **splice + stack** instead; every visible surface stays a rigid copy:
- **Widen**: cut on two vertical planes whose full-height ray-depth profiles
  match on BOTH opposing faces (search 0.05mm candidates; accept RMS ≲1µm)
  and re-insert the band between them. Adds whole bays; window size and
  spacing are untouched.
- **Extend down/up**: stack one real window row, cut mid-spandrel where the
  sections match (sym-diff <1mm², section constant ±0.3mm).
- **Overlap every joint** (0.02mm vertical splices, 0.15mm mid-spandrel).
  Touching-only butt joints came back as SEPARATE bodies after float32
  rounding, and hollowing then carved each half on its own (capacity
  halved). Assert every z-section is ONE polygon after assembly.
- Check face-center positions vs z before stacking — section-box wobble is
  often corner moldings, not taper.
- Gate with a same-crop render against the ORIGINAL model (front + side).
- **Compare with FACADE MAPS, not just renders**: rasterize z-sections (union
  of filled loops, 0.05mm) into a per-face depth map and hillshade original
  vs new side by side, with a z ruler. This caught what full renders hid: a
  missing window row the user remembered ("gap in the window line"), lane
  fill poking through the neighboring faces, and joint-step questions (answer
  those by differencing the map just above/below each joint — ≤50µm = clean).
- **Where an element sits OUTBOARD of the wall under it** (a lane proud of a
  recessed channel), the upper and lower walls may not overlap at all: the
  hollowing then opens a slit from the cavity to the outside that watertight
  and spill checks cannot see. Make the cavity WIDEN at 45° (not a flat
  step) and start the upper element low enough to overlap real wall; verify
  with a vertical cutaway through every such step.
- **Clip every fill to the recess it fills** (+~0.7mm into the neighbors) —
  an oversized fill carries its facade relief through adjacent faces.
- **Ports need real wall below them**: a 40° tunnel descends ~2.5mm crossing
  a 3mm wall, so if the wall steps back under the port the tunnel exits
  underneath and its support wedge shows as a second "chin".
- **Leak test = plug every intended opening (fill throat, ports, drainage
  doors), then count surface shells**: sealed ⇔ the cavity skin is its own
  inward-facing shell. Locate breaches by subtracting the building from the
  cavity solid. Watertight/manifold checks and the spill gate cannot see a
  leak; per-slice "wall ring" tests get fooled by duplicate section loops.
- **Widening transitions make shelves**: where the cavity steps OUT going up,
  stair treads face up, and a staircase's treads always sum to the same flat
  plan area no matter how fine the steps — finer stairs never pass the shelf
  gate. Cover exposed treads with a ≥60° wedge (sloped top sheds seed, nz
  0.5 isn't a shelf); `phase_port_scoop.py` "TREAD COVERS" is the example.
- **The spill test must be SIGNED**: count any first hit past the port's own
  boss tip (toward or across the column). An unsigned "|coord| < k" window
  misses rays that fly straight across the cavity and hit the far wall.
- **Shelf gate counts INTERIOR faces only** (the air just above the face lies
  inside the building envelope). A port's gate window also sees exterior
  setback roofs — L1's 30-39mm² "shelf" was the tier-1 roof outside.
- **A swept boss has a crown at the sweep angle**: sweeping the buffered
  teardrop along a 40° tunnel leaves a 40° strip along its top. The 55°
  roof must cut the sweep EVERYWHERE — round the sweep's apex larger than
  the roof margin (2.8 vs 2.4 here), or the crown is the boss top for the
  first ~1mm off the wall (a ~2.5mm² seed strip per port).
- **Cavity cores from EXACT slices** (`Manifold.slice`, union of the CCW
  loops). trimesh's section loops on a boolean-assembled solid came back
  self-intersecting; `buffer(0)` left hairline cracks, and the 2.7mm inset
  widened one into a 5.4mm cut that chopped a whole corner off the column
  cavity (a 58mm-tall solid wedge, back wall 6mm, 7ml lost). Probe the
  finished cavity front vs back — it should mirror the facade.
- **Ceilings: measure OVERHANG WIDTH, not just slope** (`check_ceilings.py`):
  plug the openings, take the cavity's own shell, and for each face flatter
  than 30° measure the horizontal distance to material 0.15mm below it.
  Staircase steps (0.8mm) pass; anything over 1mm grows a tree inside. It
  caught every scoop's flat baffle lip (2.2mm deep, 13-15mm span — longer
  than Bambu's 10mm max bridge for tree supports) → chamfer lip undersides
  50°, keeping the lowest edge where the spill geometry needs it.
- **Scoops sit on solid corbels, not plates** (user's call, 2026-09-17:
  "filled in from the bottom"). A 2.2mm tunnel floor rising 40° has a 40°
  underside hanging over the cavity. Give the boss a full-width keel below
  the tunnel so its underside is a ≥50° chamfer down to the wall — sturdier,
  support-free, ~0.6ml of seed per port. Check with `THR=45
  check_ceilings.py` as well as the default 30°.
- **New interior features can seal old drainage**: the front L1 boss sat on
  the front door's weep slot. Re-check every drain path after adding bosses;
  fix with a small 45°-roofed channel under the boss (too low for seed).
Reference implementation: `phase_solid_widen.py` rev 3 (+ gap row, lanes).

## Hanging (designed 2026-09-04 — see HANGING.md "As built")
- Wire bail + pierced tabs, NOT blind sockets: at the thread-ring band the
  wall has only ~2.4mm of safe radial depth before the female thread crest
  (probe with rays first — this generalizes to any building with the rev-8
  ring). Two small tabs under the band molding on the sides, vertical
  Ø2.6 through-holes; the bail's tips drop in, its end-runs bear on the
  tab tops in compression. Snap-on C-clips grip the rail sideways (mouth
  horizontal so load never wedges it open); two clips on the apex run
  lock yaw. 1:1 bending template PDF for the wire. Cap still unscrews,
  lifts, and tilts out between the bail legs — refill in place.

## User preferences that carry over
- Fidelity to the original model is the supreme requirement; no decorative
  additions (sills/hoods/collars) on the facade; seams invisible.
- Gate every visual with renders; he reviews in Bambu and by photo.
- He points at geometry with cropped screenshots — ask for them, they work.
