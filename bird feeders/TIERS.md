# Phase 0 measurements — Chrysler OBJ, canonical frame

**Scale:** `0.0078125` (= 250mm / 32000 model units). All numbers below are mm in the
canonical frame: model scaled, translated so **building base = z0, sidewalk excluded from
footprint numbers**. Source of truth: `phase0_analyze.py` (re-run to regenerate).

## Axes / orientation

- File is **Z-up** (Blender import needs `forward_axis='Y', up_axis='Z'` — handled in `render.py`).
- **Front = −Y face** (has the street entrance door; widest faces are ±Y at 50.7mm).
- Shaft is slightly off-center in X: shaft x∈[−12.2, +10.0] vs base x∈[−25.4, +25.3].
  Center booleans on the *shaft* centroid (x≈−1.1), not the base.

## Material → color groups (two-tone)

| group | materials | faces | role |
|---|---|---|---|
| FACADE (light) | block, basement, roofs, steel, sidewalk† | 63,962 | structure + crown |
| WINDOWS (dark) | glass, window_elements | 54,268 | color overlay |

† sidewalk = a 0.2mm-thin plaza slab at z≈0, footprint 67×55mm (this was mistaken for a
"plinth" in early plan revs — the building's true base is 50.9×46.4). Decision needed at
gate: keep as decorative base plate or drop it.

## Tiers (building only, from 1mm vertex bands)

| z range | cross-section | notes |
|---|---|---|
| 0–45 | 50.7 × 46.3 | tier 1 — the only face tall+wide enough for Ø25 ports |
| 46–61 | 42.5 × 38.2 | tier 2 — face only ~15mm tall |
| 62–72 | 36.6 × 34.1 | tier 3 — face only ~10mm tall |
| 73–83 | varies 22–34 | setback transition; **eagle gargoyles at corners z≈81** |
| 84–152 | 22.2 × 25.6 | main shaft |
| 153–174 | 22.2 × 22.2 | upper shaft |
| 175–183 | ~18–22 | crown base |
| 184–227 | 18.2 → 0.9 taper | crown arches (steel material), ornament spikes |
| 228–250 | — | needle: sub-nozzle width + 17.5mm gap + floating tip fragment. Replace with integral Ø4→2mm printed rod from z≈210 |

## Port map (LOCKED at Phase 0 gate, rev-5)

User chose 2 base + 4 tower, graduated sizes (tier-2/3 faces are too short for ports;
the shaft is too narrow for Ø25):

- Base block (−Y front face, Ø25): staggered pair at **z≈13** and **z≈30**
- Tower shaft front (−Y, Ø14): vertical pair at **z≈95** and **z≈115**
- Tower shaft sides (±X, Ø16): one each at **z≈105**, shifted toward the −Y (deck) edge
- Cavity floor: z≈8 (just below lowest lip); continuous seed column z8→160

## Seams (LOCKED at Phase 0 gate, rev-5) — three-piece tower

- **z=45 ledge — bayonet** (cleaning/emptying): mouth 42.5×38.2
- **z≈160 upper-shaft line — screw cap** (daily refill): section is 22.2×22.2 there,
  throat ≥16mm; crown cap = z160–250 incl. integral spire rod
- Pieces: base 45mm, mid 115mm, cap 90mm — all print upright, all far under 256

## Interior construction (from section render)

The model has real floor slabs + curtain walls inside — dozens of thin shells. Voxel
remesh will union it all; expect the interior to become solid. Hollowing (Phase 1) carves
the seed cavity fresh, so interior slabs are irrelevant after remesh.

## Render harness

`render.py` (adapted from vitamin_tripod): 7 views — iso, front(−Y), back(+Y), left(−X),
right(+X), top, section (cuts −Y half).

```bash
cd renders && blender -b -P ../render.py -- <model> <prefix> [scale]
# raw OBJ needs scale 0.0078125; pipeline STLs are mm, omit scale
```

Reference photos (PNG): `refs/IMG_1455.png` (concept sketch), `refs/IMG_1456_railing.png`
(mount site), `refs/IMG_1458_pegs_bars.png` (peg/bar concept).
