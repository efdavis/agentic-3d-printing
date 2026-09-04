"""Phase 0.5 variant (2026-08-30 session 2): SOLID-FACADE consolidation.

    blender -b -P phase0_5_solid.py

User direction: keep the ORIGINAL building look — windows filled (glass
included in the weld), facade reads smooth with shallow window recesses,
instead of the open-lattice cutouts of canonical_facade.stl.

Output: canonical_solid.stl — ALL material groups (block/basement/roofs/
steel/sidewalk + glass/window_elements) welded into one watertight body.
Glass panes are solidified 0.9mm outward first so they survive the 0.3mm
voxel remesh and fuse into the window reveals. Mast needle removed above
z=210 (printable rod is added by phase 2); thickened sidewalk plate added.
"""
import os
import bpy, bmesh
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))

OBJ = "13942_Chrysler_Building_V1_l1.obj"
SCALE = 0.0078125
MAST_CUT_Z = 226.0  # keep the tiered mast; only the sub-nozzle needle above is rebuilt
PLATE = ((-34.5, 32.4), (-27.7, 27.7), (-3.0, 0.6))
WINDOW_PREFIX = ("glass", "window_elements")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=OBJ, forward_axis='Y', up_axis='Z', use_split_groups=True)
objs = list(bpy.context.selected_objects)
print("imported objects:", [o.name for o in objs])

for o in objs:
    o.scale = (SCALE,) * 3
bpy.context.view_layer.update()
zmin = min((o.matrix_world @ Vector(c)).z for o in objs for c in o.bound_box)
for o in objs:
    o.location.z -= zmin
bpy.ops.object.select_all(action='DESELECT')
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def take(prefixes):
    return [o for o in bpy.data.objects
            if o.type == 'MESH' and o.name.lower().startswith(prefixes)]


def join(group, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in group:
        o.select_set(True)
    bpy.context.view_layer.objects.active = group[0]
    bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = name
    return obj


# thicken the glass so it survives remeshing, then weld EVERYTHING
windows = join(take(WINDOW_PREFIX), "WINDOWS")
s = windows.modifiers.new("sol", "SOLIDIFY")
s.thickness = 0.9
s.offset = -1.0  # thicken INWARD: pane's outer face stays at its recessed
                 # depth so windows read as insets (offset=1.0 made them
                 # flush with the facade and erased all window detail)
bpy.context.view_layer.objects.active = windows
bpy.ops.object.modifier_apply(modifier="sol")

body = join([o for o in bpy.data.objects if o.type == 'MESH'], "SOLID")

# drop the unprintable needle
bm = bmesh.new()
bm.from_mesh(body.data)
kill = [v for v in bm.verts if v.co.z > MAST_CUT_Z]
print(f"removing {len(kill)} mast verts above z={MAST_CUT_Z}")
bmesh.ops.delete(bm, geom=kill, context='VERTS')
bm.to_mesh(body.data)
bm.free()

# thickened sidewalk plate
(x0, x1), (y0, y1), (z0, z1) = PLATE
bpy.ops.mesh.primitive_cube_add(location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
plate = bpy.context.object
plate.scale = ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)
bpy.ops.object.transform_apply(scale=True)
body = join([body, plate], "SOLID")

m = body.modifiers.new("rm", "REMESH")
m.mode = 'VOXEL'
m.voxel_size = 0.15  # 0.3 rounded the ~1.5mm square windows into dots
bpy.context.view_layer.objects.active = body
bpy.ops.object.modifier_apply(modifier="rm")
print(f"remeshed @ 0.15mm -> {len(body.data.polygons)} faces")

# planar decimate: collapse coplanar wall faces so the STL stays manageable
d = body.modifiers.new("dec", "DECIMATE")
d.decimate_type = 'DISSOLVE'
import math
d.angle_limit = math.radians(2.0)
bpy.ops.object.modifier_apply(modifier="dec")
print(f"planar-decimated -> {len(body.data.polygons)} faces")

bpy.ops.object.select_all(action='DESELECT')
body.select_set(True)
bpy.ops.wm.stl_export(filepath=os.path.join(OUT, "canonical_solid.stl"),
                      export_selected_objects=True)
print("wrote canonical_solid.stl")
