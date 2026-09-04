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
   - Cavity = per-band section polygons (UNION of filled loops — XOR breaks
     on welded meshes) eroded 2.7mm, extruded. Never boxes (courtyards).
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

## Not yet designed (add here when done)
- Railing hook/handle: C-hook for Ø13 rail, arms bearing in compression on
  molded shoulders, clearance to unscrew the cap in place.

## User preferences that carry over
- Fidelity to the original model is the supreme requirement; no decorative
  additions (sills/hoods/collars) on the facade; seams invisible.
- Gate every visual with renders; he reviews in Bambu and by photo.
- He points at geometry with cropped screenshots — ask for them, they work.
