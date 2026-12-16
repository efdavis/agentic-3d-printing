"""Close-up renders of the L2 scoop ports for the gate review.

    cd renders && blender -b -P ../render_l2zoom.py -- ../solid_body_L2scoop.stl l2zoom

Shots:
  <prefix>_port.png     — exterior close-up of the +X port (aperture unchanged?)
  <prefix>_section.png  — y=0 cut, camera close on z28-65: both tunnels in profile
  <prefix>_bowl.png     — high 3/4 view into the cavity from above the throat side
"""
import bpy, sys, math, os
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
model_path = os.path.abspath(argv[0])
prefix = argv[1] if len(argv) > 1 else "l2zoom"

bpy.ops.wm.read_factory_settings(use_empty=True)
try:
    bpy.ops.wm.stl_import(filepath=model_path)
except AttributeError:
    bpy.ops.import_mesh.stl(filepath=model_path)
obj = bpy.context.selected_objects[0]

mat = bpy.data.materials.new("m")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.62, 0.64, 0.68, 1)
bsdf.inputs["Roughness"].default_value = 0.45
obj.data.materials.append(mat)
obj.data.polygons.foreach_set("use_smooth", [False] * len(obj.data.polygons))

R = 60.0
for loc, e in [((60, -70, 110), 40 * R ** 2),
               ((-80, -40, 70), 16 * R ** 2),
               ((40, 80, 80), 14 * R ** 2)]:
    bpy.ops.object.light_add(type="AREA", location=loc)
    L = bpy.context.object
    L.data.energy = e
    L.data.size = 45
    d = Vector((0, 0, 48)) - Vector(loc)
    L.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in \
    [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
scene.render.resolution_x = 1000
scene.render.resolution_y = 800
scene.world = bpy.data.worlds.new("w")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.05, .05, .06, 1)

bpy.ops.object.camera_add()
cam = bpy.context.object
scene.camera = cam


def shoot(name, cam_loc, target, ortho_scale=None, lens=70):
    cam.location = Vector(cam_loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    if ortho_scale:
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = ortho_scale
    else:
        cam.data.type = 'PERSP'
        cam.data.lens = lens
    scene.render.filepath = f"//{prefix}_{name}.png"
    bpy.ops.render.render(write_still=True)


# exterior close-up of the +X port
shoot("port", (85, -45, 70), (11, 0, 51), lens=85)

# high 3/4 into the cavity (throat removed by camera angle) — shows shed roofs
shoot("bowl", (30, -55, 150), (0, 0, 48), lens=60)

# section: cut off -Y half, look straight at the x-z plane, zoomed on L2
bpy.ops.mesh.primitive_cube_add(size=300, location=(0, -150, 75))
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
shoot("section", (0, -140, 47), (0, 0, 47), ortho_scale=58)
print("done")
