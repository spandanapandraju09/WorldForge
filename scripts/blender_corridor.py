"""Build the North Studio corridor and render action-aligned RGB observations."""
import bpy, math, random, sys, argparse, json, csv
from pathlib import Path
from mathutils import Vector
from math import radians as rad

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--build-only', action='store_true')
parser.add_argument('--preview', action='store_true')
parser.add_argument('--output', type=Path, default=root/'artifacts'/'north_studio')
parser.add_argument('--samples', type=int, default=6)
parser.add_argument('--episodes', type=int, choices=range(1,4), default=1)
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
rng = random.Random(47)
s = bpy.context.scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
s.render.engine='CYCLES'
s.cycles.device='CPU'
s.cycles.samples=3 if args.preview else args.samples
s.cycles.use_denoising=True
s.render.use_persistent_data=True
s.cycles.max_bounces=3
s.cycles.diffuse_bounces=2
s.cycles.sample_clamp_indirect=5
s.render.resolution_x=3840
s.render.resolution_y=2160
s.render.resolution_percentage=20 if args.preview else 100
s.render.fps=24
s.render.use_motion_blur=False
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.color_depth='8'
s.render.image_settings.compression=15
s.world=bpy.data.worlds.new('Morning light')
s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(0.72,0.86,1,1)
bg.inputs[1].default_value=2.0
s.view_settings.exposure=.25

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio_assets import (box, ball, pole, text, plant, white, oak, slat, dark, steel,
                           tile, teal, gold, red, cream, glass, lamp, leaves, rng)

box('Grout',(0,8,-.09),(5,24,.14),dark)
for i in range(4):
    for j in range(20):
        box('Limestone',(-1.8+1.2*i,-3.4+j*1.2,-.018),(1.196,1.196,.036),tile,.002)
box('East wall',(2.48,8,1.8),(.16,24,3.6),white)
box('Skirting',(2.38,8,.065),(.05,24,.13),dark)
box('Acoustic backing',(0,8,3.64),(5,24,.1),dark)
for i in range(40):
    x=-2.34+i*.12
    box('Ceiling fin',(x,8,3.525),(.074,24,.14),slat,.005)
for x in (-1.26,1.26):
    for j in range(6):
        box('Ceiling strip',(x,-2+4*j,3.45),(.055,3.35,.035),lamp)
box('Sill',(-2.35,8,.22),(.3,24,.44),white)
box('Window ledge',(-2.32,8,.45),(.38,24,.05),slat,.012)
for y in range(-4,21,2):
    box('Mullion',(-2.35,y,1.95),(.14,.085,3.1),dark,.008)
for z in (.51,2.92,3.41):
    box('Transom',(-2.35,8,z),(.12,24,.07),dark)
box('Courtyard',(-15,8,-.12),(25,70,.2),leaves[1])
# Attach small leaf clusters to branches, using one mesh per crown.
def crown(cx,cy,cz):
    verts, faces, tones=[],[],[]
    for _ in range(1850):
        a=rng.random()*math.tau
        h=rng.uniform(-1,1)
        radius=1.3*rng.random()**.33
        d=radius*math.sqrt(1-h*h)
        c=Vector((cx+d*math.cos(a),cy+d*math.sin(a),cz+h*radius*.84))
        u=Vector((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-.6,.6))).normalized()*.15
        v=u.cross(Vector((0,0,1))).normalized()*.07
        i=len(verts)
        verts.extend((c-u,c+v,c+u,c-v))
        faces.append((i,i+1,i+2,i+3))
        tones.append(rng.choice([0,1,2,3]))
    data=bpy.data.meshes.new('Canopy')
    data.from_pydata(verts,[],faces)
    for m in leaves:
        data.materials.append(m)
    data.polygons.foreach_set('material_index',tones)
    s.collection.objects.link(bpy.data.objects.new('Canopy',data))

for i in range(18):
    x,y=rng.uniform(-13,-6),rng.uniform(-3,32)
    pole((x,y,0),(x,y,3),.105,oak)
    for j in range(6):
        tip=(x+rng.uniform(-1,1),y+rng.uniform(-1,1),rng.uniform(2.5,4.3))
        pole((x,y,1.6),tip,.055,oak,.018)
        crown(*tip)
for j in range(9):
    box('Campus block',(-18,4*j,3),(5,3.95,8),white)
    for z in (1.6,4.8):
        box('Campus window',(-15.46,4*j,z),(.1,3.45,1.7),glass)
for j,y in enumerate([2.8,8.8,14.8]):
    box('Portal',(2.35,y,1.58),(.12,2.55,3.16),oak,.008)
    box('Door frame',(2.27,y,1.32),(.13,1.42,2.64),dark,.015)
    box('Door',(2.19,y,1.295),(.055,1.3,2.59),teal,.008)
    box('Vision panel',(2.15,y+.3,1.63),(.03,.32,1.34),glass,.012)
    box('Plate',(2.14,y-.48,1.05),(.045,.08,.34),steel,.01)
    pole((2.07,y-.49,1.08),(2.07,y-.25,1.08),.021,steel)
    pole((2.07,y-.48,1.08),(2.14,y-.48,1.08),.021,steel)
    text('0'+str(j+1),(2.275,y-.975,1.8),.32,cream)
    box('Blade sign',(1.85,y,2.88),(.9,.08,.32),teal,.01)
    text('STUDIO   0'+str(j+1),(1.85,y-.046,2.88),.119,cream,False)
    cy=y+2.9
    for k in range(2):
        a=cy-.55+k*1.1
        box('Art frame',(2.35,a,1.82),(.08,.98,1.42),dark,.01)
        box('Paper',(2.30,a,1.82),(.025,.92,1.36),cream)
        ball((2.278,a,2.02),(.009,.35,.35),[red,gold,teal][(k+j)%3])
        for n in range(6):
            box('Print',(2.26,a,1.58+.049*n),(.01,.76-.065*n,.029),teal)
        text(['FORM','SPACE'][k],(2.26,a,1.32),.112,dark)
    for t in (-.83,.83):
        box('Bench base',(1.95,cy+t,.22),(.52,.08,.44),dark,.01)
    for i in range(5):
        box('Bench',(1.69+i*.12,cy,.47),(.108,2.24,.09),slat,.012)
    plant(1.86,cy+1.54)
    plant(-1.81,y+1)
box('End wall',(0,19.96,1.8),(4.96,.15,3.6),teal)
text('NORTH',(0,19.86,2),.61,cream,False)
text('DESIGN   SCHOOL',(0,19.86,1.42),.18,cream,False)
box('Wayfinding',(0,9,2.94),(2.0,.1,.41),dark,.014)
text('GALLERY     /     03',(0,8.94,2.94),.17,cream,False)
for x in (-.8,.8):
    pole((x,9,3.14),(x,9,3.55),.01,dark)
bpy.ops.object.light_add(type='SUN',location=(-5,10,6))
sun=bpy.context.object
sun.data.energy=7
sun.data.color=(1,.87,.69)
sun.data.angle=rad(3)
sun.rotation_euler=Vector((1,-.68,-.86)).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add()
cam=bpy.context.object
s.camera=cam
cam.data.lens=24
cam.data.clip_start=.06
cam.name='Walkthrough'
actions={0:'turn_left',1:'turn_right',2:'move_forward'}
routes=[('train',-.55,-.65,0,[2,2,1,2,2,0,2,0,2,1,2,2]),
        ('validation',.15,4.5,0,[2,0,2,1,2,1,2,0,2,2,2,2]),
        ('test',-.45,10,0,[1,2,2,0,2,2,0,2,1,2,2,2])]
out=args.output.resolve()
out.mkdir(exist_ok=True,parents=True)
episodes=[]
rows=[]
for i,(split,x,y,yaw,seq) in enumerate(routes[:args.episodes]):
    ep=f'episode_{i:04d}'
    folder=Path(split)/ep
    poses=[]
    for frame,a in enumerate([None]+seq):
        if a==2:
            x+=.32*math.sin(rad(yaw))
            y+=.32*math.cos(rad(yaw))
        elif a is not None:
            yaw+=10 if a==1 else -10
        poses.append([x,y,1.58,yaw])
        if frame:
            rows.append([ep,split,frame-1,str(folder/f'frame_{frame-1:06}.png'),a,actions[a],str(folder/f'frame_{frame:06}.png')])
    episodes.append(dict(episode_id=ep,split=split,poses=poses,steps_recorded=len(seq),frames_directory=str(folder)))

def pose(p):
    x,y,z,yaw=p
    cam.location=(x,y,z)
    cam.rotation_euler=(rad(88),0,-rad(yaw))

for k,p in enumerate(episodes[0]['poses'],1):
    pose(p)
    for attr in ('location','rotation_euler'):
        cam.keyframe_insert(data_path=attr,frame=k)
s.frame_start=1
s.frame_end=len(episodes[0]['poses'])
s.frame_set(1)
s.render.filepath='//artifacts/blender_frames/north_'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.overlay.show_overlays=False
        area.spaces.active.shading.color_type='MATERIAL'
if not args.preview:
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'North_Studio.blend'))
if args.build_only:
    sys.exit(0)
cam.animation_data_clear()
for ep in episodes:
    directory=out/ep['frames_directory']
    directory.mkdir(parents=True,exist_ok=True)
    for k,p in enumerate(ep['poses']):
        pose(p)
        dest=directory/f'frame_{k:06}.png'
        s.render.filepath=str(dest)
        print('Rendering',dest,flush=True)
        bpy.ops.render.render(write_still=True)
        if args.preview:
            sys.exit(0)
with (out/'transitions.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow('episode_id split step frame_t action_id action_name frame_t_plus_1'.split())
    w.writerows(rows)
manifest=dict(environment='North Studio',actions=actions,episodes=episodes,transitions_recorded=len(rows),
              pose_fields=['x_m','y_m','z_m','yaw_degrees_clockwise_from_+Y'],transitions_file='transitions.csv',
              resolution=[3840,2160],samples=args.samples,renderer='Cycles CPU',format='RGB PNG 8-bit')
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
