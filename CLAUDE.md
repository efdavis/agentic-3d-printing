# 3D Printing Projects

Working directory for designing print-ready parts. Each named model lives in its own subfolder; shared tooling and the skill definition live at the root.

## Layout

```
3d-printing/
├── SKILL.md              # The 3D-printing skill itself (Claude Code skill definition)
├── CLAUDE.md             # This file
├── stl_viewer.html       # Three.js viewer — open in browser, drop an STL on it
├── multipart.py          # ColoredModel: multi-object 3MF writer (needs local maxs_dagger/, see SKILL.md)
├── references/
│   ├── cad-patterns.md   # Reusable CAD patterns / snippets
│   └── hardware.md       # Measured dimensions of purchased parts (LED lights, etc.)
│
├── nessie/               # Loch Ness monster magnet set
├── planner_stencil/      # Planner page stencil (squares + droplets)
├── windowsill_planter/   # Reeded zinnia trough planter + catch tray (build123d loft example)
└── bird feeders/         # Chrysler Building bird feeder (NOTE: space in name — quote paths)
```

Only on Eric's Mac (`~/Projects/3D-printing`, not in git): `bambu_presets/` (Studio presets, still P1S profiles),
`bedside_power_mount/`, `bedside_powerstrip_mount/`, `devil_horns/`, `dichroic_frame/`, `food_processor/`,
`hopper_feeder/`, `light_charger_enclosure/`, `roof_rack_cap/`, `smoothie_stencil/`, `vitamin_tripod/`,
`watering_can_collar/`, plus the retired `maxs_dagger/` and `roborock/`. Most have a README.md.
The Mac copy is usually newer than git; check it before assuming a project's state.

## Per-project folders

Each project folder is self-contained: build scripts, STL/3MF outputs, reference images, and notes live together. New projects get their own folder.

- **`nessie/`** — magnet set (head, two humps, tail). **Read `nessie/README_nessie.md` first** ("fridge = waterline" concept, magnet placement), then `FINDINGS_2026-04-19_autonomous_session.md` for what not to repeat. Old handoffs are in `nessie/archive/`. Later Rodin-mesh and eye-coloring handoffs exist only on the Mac.
- **`planner_stencil/`** — `planner_stencil.py` builds `stencil.stl`. A wide variant for 7.8mm-line notebooks (1.2× scale: 7.2mm squares, 84mm wide, 9 squares) was made once but its script was never committed; rebuild from `planner_stencil.py`. **Stencil plate thickness: 2.0mm** (1.0mm was too thin).
- **`windowsill_planter/`** — `build_planter.py` builds the planter and tray; `style_variants.py` builds the style comparison in `style_sheet.png`.
- **`bird feeders/`** — Chrysler Building feeder from a licensed OBJ. **Read `PLAN.md` STATUS first**; the Mac copy is the current one. Booleans MUST use trimesh + manifold3d (Blender's EXACT solver corrupts these meshes). Only scripts and docs go in git, never the OBJ, STLs, 3MFs or renders. Quote every path (space in the name).

## Printer

**Bambu Lab X2D** (dual nozzle, AMS) — build volume 256 × 256 × 260 mm; assert fits against 256 on every axis. Default 0.4 mm nozzle. Filament on hand is mostly PETG (translucent gray; the only black is matte PETG, no black PLA), so design fits for PETG.

## Learned rules from Eric's prints

These override generic tolerance tables.

- **Raised text:** ≥ 3.5 mm bold font, raised ≥ 0.7 mm, strokes ≥ 0.6 mm wide. 2.3 mm text raised 0.35 mm printed as squiggles.
- **No tiny load-bearing features.** 1 × 0.8 mm bayonet pins snapped on the first twist. Use full-diameter screw threads (45° flanks, 0.3 mm radial clearance worked).
- **Friction fits in PETG:** a straight plug at 0.1 mm radial clearance was too loose. Use a taper, crush ribs or interference.
- **Get fits right in one print.** When a fit is uncertain, put 2–3 numbered graded variants on the same plate instead of a test-then-reprint cycle.
- **Two-color text:** letters are their own part; any support ramps under them stay in the body color.
- **Prime tower = one layer height per plate.** With two filaments, change the whole plate's process, not per-object layer height.

## Conventions

- **Build scripts** are Python (`build123d` preferred; trimesh + manifold3d for mesh booleans; `numpy-stl` for stacked primitives). See `SKILL.md`.
- **Print orientation:** export every STL already in print orientation and verify the bed face (details in `SKILL.md`).
- **Colorization:** per-extruder multi-object 3MFs via `multipart.ColoredModel`. The `paint_color` bitstream only renders in Bambu's Color Painting tool, not Prepare view.
- **Self-review** renders in `stl_viewer.html` before presenting to the user.

## Not worth iteration cycles

- **Filament hex codes.** Bambu shows numbered slots; slot N is slot N whatever hex you write. Use a sensible default and move on.
- **Sub-nozzle recesses** on parts ≥ ~50 mm long (eye recesses etc.) print fine. Raised text is the exception, see above.

## Mesh rules

- **PCA-based orient routines** pick the principal axis, not semantic up/forward. Check bounds after orienting and add a piece-specific flip step; don't edit the shared orient function.
- **Rodin AI meshes** (500k+ verts, noisy triangulation) defeat single-pass curvature, normal divergence and flood-fill. Use multi-scale curvature, image-space detection (render → detect in 2D → unproject), or geodesic distance with dihedral stops.
- **Coloring an existing feature means selecting its existing triangles**, not replacing it with a primitive.

## Visual work

When the user will grade the result by eye, compare your own renders against their reference images before shipping, and treat switching approach (not tuning one) as a decision to raise with the user.
