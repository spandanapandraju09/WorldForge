"""Render two native 1080p training routes in a gallery."""
import json
import math
import sys
from pathlib import Path

import bpy

route = int(sys.argv[-1])
assert route in (0, 1)
output = Path(__file__).resolve().parents[1] / f"artifacts/phase5/gallery_{route}"
output.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 2
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 1
scene.render.use_persistent_data = True
scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
scene.render.resolution_percentage = 100
scene.render.image_settings.color_mode = "RGB"
scene.world = bpy.data.worlds.new("Daylight")
scene.world.color = (.8, .8, .8)


def block(name, position, size, color):
    bpy.ops.mesh.primitive_cube_add(size=1, location=position)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    material = bpy.data.materials.get(str(color)) or bpy.data.materials.new(str(color))
    material.diffuse_color = (*color, 1)
    material.use_nodes = True
    material.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (*color, 1)
    obj.data.materials.append(material)


block("Floor", (0, 3, -.1), (12, 20, .2), (.33, .28, .22))
block("End wall", (0, 8, 2.2), (12, .2, 4.4), (.18, .32, .32))
colors = [(.58,.23,.10), (.16,.36,.41), (.51,.45,.26)]
for side in [-1, 1]:
    block("Gallery wall", (side*2.5,3,2), (.15,14,4), (.64,.59,.48))
    for bay in range(5):
        y = -1 + 1.7*bay
        block("Picture frame", (side*2.36,y,1.8), (.12,1.2,1.3), (.09,.07,.06))
        block("Canvas", (side*2.28,y,1.8), (.05,1.04,1.14), colors[bay%3])
        block("Canvas motif", (side*2.24,y+.2,1.9), (.04,.24,.64), colors[(bay+1)%3])
        block("Plinth", (side*1.55,y,.42), (.52,.48,.84), (.54,.54,.48))
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.30,
                                              location=(side*1.55,y,1.12))
bpy.ops.object.text_add(location=(-1.6,7.88,2.0), rotation=(math.pi/2,0,0))
bpy.context.object.data.body = "GALLERY  05"
bpy.context.object.data.size = .43
bpy.ops.object.light_add(type="AREA",location=(0,2,4.5))
bpy.context.object.data.energy = 650
bpy.context.object.data.shape = "DISK"
bpy.context.object.data.size = 6
bpy.ops.object.camera_add()
camera = scene.camera = bpy.context.object
camera.data.sensor_fit = "HORIZONTAL"
camera.data.sensor_width, camera.data.lens = 36, 27
actions = [2,2,0,2,2,1,2,2,0,2]
x,y,heading = (-.42 if route == 0 else .42), -3.+route*.34, (-5. if route == 0 else 5.)
records = []
for step, action in enumerate([None]+actions):
    if action == 2:
        x += .28 * math.sin(math.radians(heading))
        y += .28 * math.cos(math.radians(heading))
    elif action is not None:
        heading += [-2,2][action]
    camera.location = (x,y,1.55)
    camera.rotation_euler = (math.pi/2,0,-math.radians(heading))
    name = f"gallery_{step:02}.png"
    scene.render.filepath = str(output/name)
    bpy.ops.render.render(write_still=True)
    records.append(dict(frame=name, action_from_previous=action, x=x,y=y,heading=heading))
(output/"poses.json").write_text(json.dumps(records,indent=2))
