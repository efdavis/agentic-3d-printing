"""Assembly grading render: three pieces colored, assembled + exploded views.

    blender -b -P render_assembly.py
Outputs renders/assembly_{assembled,exploded}.png
"""
import os, math
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)

PARTS = [("tower_base.stl", (0.72, 0.68, 0.60, 1)),
         ("tower_mid.stl", (0.62, 0.66, 0.72, 1)),
         ("tower_cap.stl", (0.76, 0.62, 0.55, 1))]
objs = []
for path, color in PARTS:
    bpy.ops.wm.stl_import(filepath=os.path.join(HERE, path))
    o = bpy.context.selected_objects[0]
    m = bpy.data.materials.new(path)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = 0.5
    o.data.materials.append(m)
    objs.append(o)

R = 260.0
target = Vector((0, 0, 120))
for loc, e in [((0.6 * R, -0.9 * R, 1.2 * R), 40 * R ** 2),
               ((-1.0 * R, -0.5 * R, 0.7 * R), 16 * R ** 2),
               ((0.5 * R, 1.0 * R, 0.8 * R), 14 * R ** 2)]:
    bpy.ops.object.light_add(type="AREA", location=loc)
    L = bpy.context.object
    L.data.energy = e
    L.data.size = 0.7 * R
    L.rotation_euler = (target - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 800
scene.render.resolution_y = 1200
scene.world = bpy.data.worlds.new("w")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.05, .05, .06, 1)
bpy.ops.object.camera_add()
cam = bpy.context.object
scene.camera = cam


def shoot(name, dist, tz):
    t = Vector((0, 0, tz))
    a, e = math.radians(-65), math.radians(14)
    cam.location = t + Vector((dist * math.cos(e) * math.cos(a),
                               dist * math.cos(e) * math.sin(a),
                               dist * math.sin(e)))
    cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = 70
    scene.render.filepath = os.path.join(HERE, "renders", f"assembly_{name}.png")
    bpy.ops.render.render(write_still=True)


shoot("assembled", 620, 118)
objs[1].location.z += 25   # mid up
objs[2].location.z += 60   # cap up more
shoot("exploded", 760, 155)
print("done")
