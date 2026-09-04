"""Phase 0.5: consolidate the 49k-body OBJ into printable solids.

    blender -b -P phase0_5_consolidate.py

Outputs (canonical frame: mm, building base at z=0):
    canonical_facade.stl   — structural light body (block+basement+roofs+steel+base plate),
                             mast needle removed above z=210, voxel-remeshed 0.3mm
    canonical_windows.stl  — dark overlay (glass+window_elements), solidified 0.9mm,
                             voxel-remeshed 0.25mm

Validation (watertight/body-count) runs separately: phase0_5_validate.py
"""
import os
import bpy, bmesh
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))

OBJ = "13942_Chrysler_Building_V1_l1.obj"
SCALE = 0.0078125
MAST_CUT_Z = 210.0          # remove sub-nozzle needle above this (rod added in Phase 2)
PLATE = ((-34.5, 32.4), (-27.7, 27.7), (-3.0, 0.6))  # sidewalk plate x/y/z bounds
FACADE_PREFIX = ("block", "basement", "roofs", "steel")
WINDOW_PREFIX = ("glass", "window_elements")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=OBJ, forward_axis='Y', up_axis='Z', use_split_groups=True)
objs = list(bpy.context.selected_objects)
print("imported objects:", [o.name for o in objs])

# scale to mm and find global zmin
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
    # re-collect from bpy.data each time — joins invalidate earlier references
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


def remesh(obj, voxel):
    m = obj.modifiers.new("rm", "REMESH")
    m.mode = 'VOXEL'
    m.voxel_size = voxel
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier="rm")
    print(f"{obj.name}: remeshed @ {voxel}mm -> {len(obj.data.polygons)} faces")


def export(obj, path):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True)
    print("wrote", path)


SKIP_FACADE = os.environ.get("SKIP_FACADE") == "1"

# ---------- facade ----------
if not SKIP_FACADE:
    facade = join(take(FACADE_PREFIX), "FACADE")

    # drop the unprintable needle above MAST_CUT_Z
    bm = bmesh.new()
    bm.from_mesh(facade.data)
    kill = [v for v in bm.verts if v.co.z > MAST_CUT_Z]
    print(f"removing {len(kill)} mast verts above z={MAST_CUT_Z}")
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bm.to_mesh(facade.data)
    bm.free()

    # thickened sidewalk plate (replaces the 0.2mm slab, which remains inside it)
    (x0, x1), (y0, y1), (z0, z1) = PLATE
    bpy.ops.mesh.primitive_cube_add(location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    plate = bpy.context.object
    plate.scale = ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)
    bpy.ops.object.transform_apply(scale=True)
    facade = join([facade, plate], "FACADE")

    remesh(facade, 0.3)
    export(facade, os.path.join(OUT, "canonical_facade.stl"))

# ---------- windows overlay ----------
windows = join(take(WINDOW_PREFIX), "WINDOWS")
s = windows.modifiers.new("sol", "SOLIDIFY")
s.thickness = 0.9
s.offset = 1.0  # thicken outward from the pane surface
bpy.context.view_layer.objects.active = windows
bpy.ops.object.modifier_apply(modifier="sol")
remesh(windows, 0.25)
export(windows, os.path.join(OUT, "canonical_windows.stl"))

print("phase 0.5 geometry done")
