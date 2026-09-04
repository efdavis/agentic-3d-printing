"""Headless Blender render harness (adapted from vitamin_tripod/render.py).

    blender -b -P render.py -- <model.stl|model.obj> <out_prefix> [scale]

Renders: iso, 4 elevations (front=-Y, back=+Y, left=-X, right=+X), top,
and a cut-away section (removes -Y half) — so geometry can be graded by eye
before it reaches Bambu Studio.

`scale` (optional, default 1.0) multiplies the model on import — use
0.0078125 for the raw Chrysler OBJ (250mm / 32000 units). STLs produced by
the build pipeline are already in mm; omit scale for those.
"""
import bpy, sys, math, os
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
model_path = os.path.abspath(argv[0])
prefix = argv[1] if len(argv) > 1 else "render"
scale = float(argv[2]) if len(argv) > 2 else 1.0

bpy.ops.wm.read_factory_settings(use_empty=True)

ext = os.path.splitext(model_path)[1].lower()
if ext == ".obj":
    # the Chrysler OBJ is Z-up; Blender's importer defaults to Y-up conversion
    bpy.ops.wm.obj_import(filepath=model_path, forward_axis='Y', up_axis='Z')
else:
    try:
        bpy.ops.wm.stl_import(filepath=model_path)
    except AttributeError:
        bpy.ops.import_mesh.stl(filepath=model_path)

objs = list(bpy.context.selected_objects)
for o in objs:
    o.scale = (scale, scale, scale)
bpy.context.view_layer.update()

# join multi-object imports into one for framing/section
if len(objs) > 1:
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
obj = bpy.context.view_layer.objects.active or objs[0]
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

# centre on origin, sitting on z=0
bb = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
mid = (lo + hi) / 2
obj.location = Vector((-mid.x, -mid.y, -lo.z))
bpy.context.view_layer.update()
size = hi - lo
R = max(size.x, size.y, size.z)

mat = bpy.data.materials.new("m")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.62, 0.64, 0.68, 1)
bsdf.inputs["Roughness"].default_value = 0.45
if "Metallic" in bsdf.inputs:
    bsdf.inputs["Metallic"].default_value = 0.05
obj.data.materials.clear()
obj.data.materials.append(mat)
obj.data.polygons.foreach_set("use_smooth", [False] * len(obj.data.polygons))

# ground
bpy.ops.mesh.primitive_plane_add(size=R * 12, location=(0, 0, -0.02))
gmat = bpy.data.materials.new("g")
gmat.use_nodes = True
gmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.14, .14, .16, 1)
bpy.context.object.data.materials.append(gmat)

# lights (scaled to model size — tall towers need higher key)
for loc, e in [((0.6 * R, -0.9 * R, 1.2 * R), 40 * R ** 2),
               ((-1.0 * R, -0.5 * R, 0.7 * R), 16 * R ** 2),
               ((0.5 * R, 1.0 * R, 0.8 * R), 14 * R ** 2)]:
    bpy.ops.object.light_add(type="AREA", location=loc)
    L = bpy.context.object
    L.data.energy = e
    L.data.size = 0.7 * R
    d = Vector((0, 0, size.z / 2)) - Vector(loc)
    L.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in \
    [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
scene.render.resolution_x = 700
scene.render.resolution_y = 1100  # portrait — the model is a tower
scene.render.film_transparent = False
scene.world = bpy.data.worlds.new("w")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.05, .05, .06, 1)

bpy.ops.object.camera_add()
cam = bpy.context.object
scene.camera = cam

target = Vector((0, 0, size.z * 0.45))


def shoot(name, azim, elev, dist_mul=2.2, ortho=False):
    a, e = math.radians(azim), math.radians(elev)
    d = R * dist_mul
    cam.location = target + Vector((d * math.cos(e) * math.cos(a),
                                    d * math.cos(e) * math.sin(a),
                                    d * math.sin(e)))
    cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho:
        cam.data.ortho_scale = R * 1.15
    else:
        cam.data.lens = 60
    scene.render.filepath = f"//{prefix}_{name}.png"
    bpy.ops.render.render(write_still=True)


shoot("iso",    -60, 22)
shoot("front",  -90, 4, ortho=True)   # -Y face (candidate deck-facing front)
shoot("back",    90, 4, ortho=True)   # +Y face
shoot("left",   180, 4, ortho=True)   # -X face
shoot("right",    0, 4, ortho=True)   # +X face
shoot("top",    -90, 74, dist_mul=2.0)

# cut-away: boolean off the -Y half to show interior
bpy.ops.mesh.primitive_cube_add(size=R * 4, location=(0, -R * 2, size.z / 2))
cutter = bpy.context.object
m = obj.modifiers.new("cut", "BOOLEAN")
m.operation = 'DIFFERENCE'
m.object = cutter
cutter.hide_render = True
bpy.context.view_layer.objects.active = obj
try:
    bpy.ops.object.modifier_apply(modifier="cut")
except Exception as ex:
    print("boolean failed:", ex)
shoot("section", -90, 8, ortho=True)
print("done")
