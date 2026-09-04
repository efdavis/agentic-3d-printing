"""Two-tone grading render: facade (light) + windows overlay (dark).

    blender -b -P render_twotone.py
Outputs renders/twotone_{front,iso}.png
"""
import os, math
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)


def load(path, color, rough):
    bpy.ops.wm.stl_import(filepath=os.path.join(HERE, path))
    o = bpy.context.selected_objects[0]
    m = bpy.data.materials.new(path)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = rough
    o.data.materials.append(m)
    return o


fac = load("canonical_facade.stl", (0.72, 0.68, 0.60, 1), 0.5)   # tan PETG
win = load("canonical_windows.stl", (0.08, 0.08, 0.10, 1), 0.3)  # near-black

size = Vector(fac.dimensions)
R = max(size)
target = Vector((0, 0, fac.location.z + size.z * 0.45))

for loc, e in [((0.6 * R, -0.9 * R, 1.2 * R), 40 * R ** 2),
               ((-1.0 * R, -0.5 * R, 0.7 * R), 16 * R ** 2),
               ((0.5 * R, 1.0 * R, 0.8 * R), 14 * R ** 2)]:
    bpy.ops.object.light_add(type="AREA", location=loc)
    L = bpy.context.object
    L.data.energy = e
    L.data.size = 0.7 * R
    d = target - Vector(loc)
    L.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 700
scene.render.resolution_y = 1100
scene.world = bpy.data.worlds.new("w")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.05, .05, .06, 1)

bpy.ops.object.camera_add()
cam = bpy.context.object
scene.camera = cam

for name, azim, elev, ortho in [("front", -90, 4, True), ("iso", -60, 22, False)]:
    a, e = math.radians(azim), math.radians(elev)
    d = R * 2.2
    cam.location = target + Vector((d * math.cos(e) * math.cos(a),
                                    d * math.cos(e) * math.sin(a),
                                    d * math.sin(e)))
    cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho:
        cam.data.ortho_scale = R * 1.15
    else:
        cam.data.lens = 60
    scene.render.filepath = os.path.join(HERE, "renders", f"twotone_{name}.png")
    bpy.ops.render.render(write_still=True)
print("done")
