# PORT REDESIGN HANDOFF — for a fresh agent session (written 2026-09-04)

Read `HANDOFF.md` (session-1 taste/process context) and `PLAN.md` STATUS first.
This file is the authoritative brief for the port redesign. **The 6-port layout
stays exactly where it is; only the port INTERNALS get redesigned.**

## Why the printed version failed (user test print, 2026-09-04)

The user printed `solid_body_sampleport.stl` and filled it from the top:

1. **Seed poured straight out of the ports while filling.** The bores are level
   through a ~3mm wall with no retention — every port below the seed level is
   just a hole in the side of a full silo. The blind-bore "seed dam" trick and
   0.45mm hood-line tuning did not hold back a live column of black oil
   sunflower.
2. **The interior visor hoods blocked the pour.** They are leaning plates that
   hang INTO the cavity; at the middle (L2) level two of them face each other
   across a ~20mm-wide cavity and formed a shelf system that caught seed poured
   from the top throat and jammed the column. The narrower the cavity, the
   worse (L2 worst, then L3).

Verdict: the "level bore + interior visor plate" port concept is DEAD. Do not
iterate on it. Design constraint from the user: **the seed column must stay
clear — "whatever works best," but nothing that shelves across the cavity.**

## Redesign direction (user-chosen: ANGLED ports) + research

**Chosen concept: angled scoop ports** — the approach commercial tube feeders
and feeder patents use:

- [US9282727 "Seed port for bird feeder"](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9282727):
  a partial tunnel with a **vertically tilted sloping floor** that gravity-fills
  with seed, plus an **inwardly projecting flow baffle** that limits the seeds'
  natural fall curve so they present at the opening without escaping.
- [US8459206 "Feed port for a bird feeder"](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8459206):
  a skirt/shroud around the inner opening acts as the anti-drain baffle.
- Recessed/tunnel ports hold seed because of **travel distance**: seed must move
  up and out along the tunnel before it can fall ([overview](https://en.wikipedia.org/wiki/Bird_feeder)).

Physics to design against: black oil sunflower's angle of repose is roughly
30–38°. A tunnel whose floor **rises toward the outside at ≥35–40°** cannot
gravity-drain — seed sits in the low inner end at repose and birds reach in.
Tilt below ~25° will still leak.

### Proposed geometry per port (for the new agent to build & iterate)

A "scoop" formed as a LOCAL internal thickening that hugs the wall — think of a
short angled tube fused to the inside of the facade, not a plate in the stream:

- **Tunnel**: Ø matching the current port (L1 Ø18, L2/L3 Ø14), axis tilted
  **35–40° upward going outward** (outer opening is the HIGH end). Outer
  opening = the existing teardrop/arch profile (keep it — it prints
  support-free and the user likes it). Inner (low) mouth opens flush near the
  cavity wall so the column refills the scoop by gravity.
- **Depth**: the tunnel needs ~8–12mm of run to get useful rise; that means a
  wall-hugging internal boss protruding ~6–9mm into the cavity at the port,
  LOW-PROFILE and rounded/wedged.
- **Pour-shedding top (critical)**: the boss's top surface must slope ≥50° from
  horizontal, shedding poured seed toward the column center — a steep
  shed-roof, never a flat shelf. This is what kills the L2 jam.
- **No separate rain visor**: the upward tunnel IS the rain protection (water
  can't run uphill; wind-blown drops hit the tunnel floor and drain back out).
  Delete the interior visor wedges entirely.
- **L2 special care**: the two side scoops face each other across ~20mm. Keep
  their inner mouths short (≤7mm protrusion) and offset the shed-roofs so the
  center of the column has a continuous clear channel ≥8mm wide top to bottom.
  Verify with a vertical clearance probe (see gates).

## What to keep (unchanged, user-approved)

- 6 port POSITIONS/levels and outer teardrop openings: L1 front/back Ø18
  (circle z21–39), L2 sides Ø14 on the channel faces (z43.75–57.75), L3
  shaft front/back Ø14 (z89–103, face center x=−1.06).
- Integral pegs exactly as they are (L1 z6, L2 z28.75, L3 z68 on the tier-3
  face). 12° up-tilt, Ø7.
- Open doors + weep-slot drainage (front −Y and left −X doors).
- Hidden 4-start thread seam; solid-facade look; everything in PLAN.md STATUS.

## Build & validation notes for the new agent

- Start from `solid_body.stl` (clean, no ports) + `phase_port_sample.py` as the
  reference for frames/transforms (its visor/blind-bore parts get deleted).
  Pipeline rules in HANDOFF.md apply (trimesh+manifold3d only; renders via
  `render.py`; watertight + keep_main after booleans).
- **Gates before showing the user** (add to the script as asserts/probes):
  1. *Pour test*: vertical ray bundle down the cavity from the throat (grid
     over the cavity cross-section) — a healthy fraction must reach the floor
     unobstructed; no scoop may span the column center.
  2. *Spill test*: from each port's outer opening, no straight downward-sloping
     ray may pass from the seed column to outside (tunnel floor ≥35° everywhere).
  3. *Print test*: no upward-facing surface inside the cavity shallower than
     50°, no overhang needing interior support; outer openings keep the
     45° arch.
- Then ONE port level first (suggest L2 — the hard case), render + section,
  user gate, then the rest. The user reviews by eye in Bambu; renders must
  show the interior (section view) as well as the facade.
- User cadence unchanged: gate everything, freeze approved states to `frozen/`.

## Standing user todo (remind every prompt)

Print `thread_ladder_coupon.stl` (upright, 0.12mm, scarf seam ON) → report
which ring spins free (1 notch = 0.30mm/side, 2 = 0.40, 3 = 0.50). Winner gets
baked into the final body/cap threads along with the improved profile
(narrower crest + flank clearance — see `thread_ladder.py`).
