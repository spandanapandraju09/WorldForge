"""Render six held-out routes. Pass a route number from 0 through 5 after --."""
import json
import math
import sys
from pathlib import Path

import bpy

route = int(sys.argv[-1])
assert route in range(6)
environment = "ticket_hall" if route < 3 else "reading_room"
output = Path(__file__).resolve().parents[1] / f"artifacts/phase7/{environment}_{route%3}"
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
wood = (.36,.19,.09)
teal = (.10,.30,.32)
paper = (.83,.74,.51)
for side in (-1,1):
    block("Wall",(side*3.7,2,2),(.15,14,4),(.48,.55,.50))
    for bay in range(4):
        y = -1 + 2*bay
        if environment == "ticket_hall":
            block("Counter",(side*2.35,y,.68),(1.15,1.55,1.36),teal)
            block("Countertop",(side*2.35,y,1.40),(1.3,1.65,.08),paper)
            block("Display",(side*2.55,y,1.78),(.15,.72,.50),(.08,.10,.12))
            block("Queue post",(side*1.45,y,.42),(.08,.08,.84),wood)
        else:
            block("Reading table",(side*2.55,y,.85),(1.50,1.65,.10),wood)
            for corner in (-.65,.65):
                block("Table support",(side*2.55,y+corner,.41),(1.12,.09,.82),wood)
            block("Book",(side*2.25,y,.96),(.4,.55,.10),teal)
            block("Seat",(side*1.48,y,.45),(.55,.58,.10),paper)
            block("Chair base",(side*1.48,y,.22),(.28,.30,.44),wood)
            block("Backrest",(side*1.20,y,.75),(.09,.58,.60),paper)
bpy.ops.object.text_add(location=(-1.6,7.88,2.0), rotation=(math.pi/2,0,0))
bpy.context.object.data.body = environment.replace("_"," ").upper()
bpy.context.object.data.size = .43
bpy.ops.object.light_add(type="AREA",location=(0,2,4.5))
bpy.context.object.data.energy = 650
bpy.context.object.data.shape = "DISK"
bpy.context.object.data.size = 6
bpy.ops.object.camera_add()
camera = scene.camera = bpy.context.object
camera.data.sensor_fit = "HORIZONTAL"
camera.data.sensor_width, camera.data.lens = 36, 27
actions = ([2,2,0,2,2,1,2,2,0,2], [1,2,2,1,2,0,2,2,2,0], [2,0,0,2,2,1,2,1,2,2])[route%3]
x,y,heading = (-.44,0.,.44)[route%3], -3.4+.3*(route%3), (-6.,3.,6.)[route%3]
records = []
for step, action in enumerate([None]+actions):
    if action == 2:
        x += .28 * math.sin(math.radians(heading))
        y += .28 * math.cos(math.radians(heading))
    elif action is not None:
        heading += [-2,2][action]
    camera.location = (x,y,1.55)
    camera.rotation_euler = (math.pi/2,0,-math.radians(heading))
    name = f"frame_{step:02}.png"
    scene.render.filepath = str(output/name)
    bpy.ops.render.render(write_still=True)
    records.append(dict(frame=name, action_from_previous=action, x=x,y=y,heading=heading))
(output/"poses.json").write_text(json.dumps(records,indent=2))
