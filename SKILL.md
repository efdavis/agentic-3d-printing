---
name: 3d-printing
description: 'Generate print-ready 3D models as STL files from natural-language descriptions. Use this skill whenever the user wants to create a 3D-printable part — stencils, templates, nameplates, cookie cutters, organizers, enclosures, stands, mounts, tokens, keychains, brackets, adapters, or any physical object. Also trigger when the user says "3D print", "STL", "make me a part", "design a case", "parametric model", "mesh generation", or describes physical dimensions and mounting features. This skill prioritizes watertight, manifold geometry that slicers accept without repair, using proper CAD kernels over raw mesh construction.'
---

# 3D Printing Skill

Design 3D-printable parts as Python scripts that export STL (or multi-part 3MF). Default to **functional parts**: optimize for printability, dimensional accuracy, and easy parametric iteration over visual complexity.

## Tool choice

| Tool | Use for | Notes |
|---|---|---|
| **build123d** (preferred) | Anything with booleans, fillets, chamfers, lofts, sweeps, shells | OpenCascade kernel, watertight by construction. `export_stl(part, "out.stl")` |
| **CadQuery** | Same jobs, if the user prefers its fluent API | Same kernel |
| **trimesh + manifold3d** | Booleans on existing/imported meshes (OBJ, AI-generated, downloaded STLs) | Robust where Blender's EXACT solver corrupts meshes |
| **numpy-stl** | Layered/overlapping primitives (domes, groove rings, stacked cylinders), flat extrusions | No booleans. The "mesh not closed" warning on overlapping geometry is harmless; slicers repair it |
| **SolidPython2 + OpenSCAD** | Only if the user already works in OpenSCAD | |

On Apple Silicon, if `pip install build123d` fails on `cadquery-ocp`, use `conda install -c conda-forge cadquery` or fall back to trimesh/numpy-stl.

Code patterns for each tool live in `references/cad-patterns.md`. Measured dimensions of hardware Eric owns live in `references/hardware.md`; design against those instead of asking again.

## Workflow

1. **Requirements.** Get the critical dimensions, what it mates with or holds, mounting method, and material. Ask when a functional dimension is missing; don't guess it. For replicas and miniatures, get a reference photo and list its visible features before modeling, and match detail to scale (under ~40 mm, only major shapes resolve on FDM).
2. **Approach.** State the tool, the construction strategy (base shape, then what is added and cut), the print orientation, and the likely problem spots (overhangs, thin walls, bridges). For anything non-trivial, get the user's buy-in before building.
3. **Script.** Self-contained, millimeters, every dimension a named variable at the top. Print a summary at the end: bounding box, volume, triangle count, watertight, output path.
4. **Verify** (see below), then **self-review renders** in `stl_viewer.html` from at least two angles before showing the user. Serve the repo root (`python3 -m http.server 8123`), open `/stl_viewer.html?file=<path>.stl` (3MF works too and shows per-object colors), and call `window.setView(elevation, azimuth)` to change angle.
5. **Iterate** with the user. The first version is a starting point.

## Verification that renders don't catch

- **Booleans: confirm the cut removed material.** `extrude()` follows the profile's normal, and a clockwise polygon has a −Z normal, so the cutter can silently extrude the wrong way while renders and watertight checks still pass. After every cut that matters, assert the volume dropped by roughly the expected amount and the cutter's bounding box is where you intended.
- **Mating parts: interference test** (trimesh + manifold3d). The mating part in its seat must have ~zero intersection volume with each host part, and a deliberately shifted copy MUST collide (proves the engagement flanks exist, not just clearance).
- **Print orientation: export every STL already rotated into its print orientation** (bed face on z=0), never in the modeling/assembly frame. Then check it computationally:
  - The z-min face is genuinely flat with real contact area (slice the bottom 0.3 mm and measure the footprint). A curved skirt edge or a point on the bed fails even though the bounding box looks fine.
  - First-layer **contiguity**, not just area: count regions in the bottom 0.2 mm slice. A bed face cut into thin strips (e.g. by slots through it) prints as wobbling fins. Reroute the feature (e.g. top-loaded vertical slots become side-loading pockets) rather than resizing it.
  - **Island scan:** slice every ~0.6 mm; each slice polygon must overlap the slice below, or the slicer reports floating regions. Common sources: ribs between adjacent grooves, thin lips at cantilever tips. Fix with one wider groove and a 45° chamfer on the tip.
  - Remaining overhangs ≤ ~55° from horizontal.
  - If a part's only flat face carries protruding keys or pins, restructure so every part has a clean bed face (e.g. slots in both parts plus a loose spline key).
- **Envelope:** assert every part fits the printer (see CLAUDE.md) in its print orientation; split anything larger with a real joint (spigot/socket, dovetail, screw boss).

## FDM limits and fits (0.4 mm nozzle)

| Check | Rule |
|---|---|
| Wall thickness | ≥ 0.8 mm (2 × nozzle); ≥ 0.4 mm between features |
| Smallest feature | ≥ 0.5 mm; avoid small **load-bearing** features entirely (see learned rules in CLAUDE.md) |
| Unsupported overhang | ≤ 45° from vertical |
| Bridge | ≤ 20 mm |
| Clearance fit (lids, caps, sliding parts) | +0.2 to +0.4 mm per side |
| Screw threads (printed) | 45° flanks, ~0.3 mm radial clearance |
| Friction / press fit | Don't rely on a straight plug with small clearance; use a taper, crush ribs or interference. When unsure, put 2–3 numbered graded variants on one plate |
| Elephant's foot | Chamfer bottom edges 0.3–0.5 mm where precision matters |
| Resin (if asked) | walls ≥ 0.3 mm, features ≥ 0.2 mm, drain holes ≥ 2 mm in hollow parts |

PLA is brittle; keep snap-fit deflection under ~2% of beam length. PETG and TPU are more forgiving.

## Multi-color (Bambu AMS)

Use **`multipart.ColoredModel`** to write one 3MF with a separate object per color, each assigned to an AMS slot. It opens in Bambu Studio with the slots set and no "not from Bambu Lab" dialog.

```python
from multipart import ColoredModel

m = ColoredModel(palette=["#E8E8E8", "#2E2E2E"])
m.add("body",  body_mesh,  slot=1)   # trimesh.Trimesh, or anything with .vertices/.faces
m.add("trim",  trim_mesh,  slot=2)
m.write("output.3mf")
```

`multipart.py` currently imports `multi_object_3mf.py` from the local-only `maxs_dagger/` folder, so it only runs on Eric's Mac.

Design notes:
- Horizontal (Z) color boundaries are cheapest; each layer with a color change costs a purge.
- Two-color text: make the letters their own part, and keep any support ramps under them in the body color so the letters keep their shape.
- With a prime tower, every object on the plate shares one layer height.

## Don'ts

- Don't use numpy-stl for booleans.
- Don't hardcode dimensions in geometry calls.
- Don't model detail that won't print at the target scale.
- Don't over-engineer simple parts.
