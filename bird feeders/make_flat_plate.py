"""Two-piece print plate: body and cap side by side, both flat on z=0.

    python3 make_flat_plate.py

(The exploded preview STL had the cap hovering — user wants both pieces
on the same plane.)  Output: solid_two_pieces.stl
"""
import trimesh

body = trimesh.load("solid_body.stl")
cap = trimesh.load("solid_cap.stl")
body.apply_translation((0, 0, -body.bounds[0][2]))
cap.apply_translation((55 - cap.bounds[0][0], 0, -cap.bounds[0][2]))
plate = trimesh.util.concatenate([body, cap])
plate.export("solid_two_pieces.stl")
b = plate.bounds
print(f"solid_two_pieces.stl: xy {b[1][0]-b[0][0]:.0f} x {b[1][1]-b[0][1]:.0f}, "
      f"z {b[0][2]:.1f}..{b[1][2]:.1f} (both pieces on z=0)")
assert b[0][2] >= -0.01
