"""Render a held-out archive aisle and record the camera pose for every view."""
import json
import math
from pathlib import Path

import bpy

output = Path(__file__).resolve().parents[1] / "artifacts/phase4"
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
    for bay in range(5):
        y = -1 + 1.8 * bay
        block("Upright", (side*2.2,y,1.5), (.6,.09,3), (.14,.12,.10))
        for level in range(3):
            z = .25 + level
            block("Shelf", (side*2.2,y+.85,z), (.9,1.8,.08), (.34,.24,.14))
            for item in range(3):
                block("Archive box", (side*2.16,y+.32+item*.50,z+.35),
                      (.68,.44,.62), colors[(bay+level+item)%3])
                block("Paper label", (side*1.812,y+.32+item*.50,z+.40),
                      (.02,.22,.09), (.85,.79,.62))
bpy.ops.object.text_add(location=(-1.6,7.88,2.0), rotation=(math.pi/2,0,0))
bpy.context.object.data.body = "ARCHIVE  04"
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
x,y,heading = 0.,-3.,0.
records = []
for step, action in enumerate([None]+actions):
    if action == 2:
        x += .28 * math.sin(math.radians(heading))
        y += .28 * math.cos(math.radians(heading))
    elif action is not None:
        heading += [-2,2][action]
    camera.location = (x,y,1.55)
    camera.rotation_euler = (math.pi/2,0,-math.radians(heading))
    name = f"archive_{step:02}.png"
    scene.render.filepath = str(output/name)
    bpy.ops.render.render(write_still=True)
    records.append(dict(frame=name, action_from_previous=action, x=x,y=y,heading=heading))
(output/"poses.json").write_text(json.dumps(records,indent=2))
