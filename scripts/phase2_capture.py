"""Capture level, wide-angle source images in Blender Cycles."""
import bpy, sys, math, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from phase2_routes import ROOT, routes, SCENES

name=Path(bpy.data.filepath).stem
assert name in SCENES
s=bpy.context.scene
cam=s.camera
cam.animation_data_clear()
cam.data.lens=18.5625  # 264 px at width 512 and 36 mm sensor
cam.data.sensor_width=36
cam.data.sensor_fit='HORIZONTAL'
s.render.engine='CYCLES'
s.render.use_persistent_data=True
s.render.resolution_x=512
s.render.resolution_y=288
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.color_depth='8'
s.render.use_motion_blur=False
s.cycles.samples=3
s.cycles.use_denoising=True
s.cycles.max_bounces=2
s.cycles.device='CPU'
prefs=bpy.context.preferences.addons['cycles'].preferences
if sys.platform=='darwin':
    prefs.compute_device_type='METAL'
    prefs.refresh_devices()
    if any(d.type=='METAL' and d.use for d in prefs.devices):
        s.cycles.device='GPU'
print('Capture', name, s.cycles.device,flush=True)
for route in routes(name):
    folder=ROOT/'sources'/route['episode_id']
    folder.mkdir(parents=True,exist_ok=True)
    for k,p in enumerate(route['anchors']):
        path=folder/f'{k:02}.png'
        if path.exists():
            continue
        cam.location=(p['x'],p['y'],p['z'])
        cam.rotation_euler=(math.pi/2,0,-math.radians(p['heading']))
        temp=path.with_suffix('.partial.png')
        s.render.filepath=str(temp)
        bpy.ops.render.render(write_still=True)
        temp.replace(path)
