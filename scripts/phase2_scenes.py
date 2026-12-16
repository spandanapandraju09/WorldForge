"""Run with Blender factory startup and a scene name after --."""
import bpy, math, sys, random
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from phase2_routes import ROOT, SCENES
from studio_assets import (box, ball, pole, text, plant, white, oak, slat, dark, steel,
                          tile, teal, gold, red, cream, glass, lamp, mat, leaves)

name=sys.argv[-1]
assert name in SCENES[1:]
r=random.Random(234)
s=bpy.context.scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
s.render.engine='CYCLES'
s.cycles.samples=6
s.cycles.device='GPU'
s.cycles.use_denoising=True
s.render.resolution_x,s.render.resolution_y=3840,2160
s.render.resolution_percentage=100
s.render.image_settings.color_mode='RGB'
s.render.filepath='//renders/'+name+'/'
s.world=bpy.data.worlds.new('Daylight')
s.world.use_nodes=True
bg=s.world.node_tree.nodes['Background']
bg.inputs[0].default_value=(.68,.84,1,1)
bg.inputs[1].default_value=1.6
s.view_settings.exposure=.3
brick=mat('Clay','c57151',grain=('9a4c36',14,(1,1,1)))
blue=mat('Cobalt','30558c')
linen=mat('Linen','d8c7b7',grain=('a99782',60,(1,1,1)))
grey=mat('Road','565558',grain=('282d36',27,(1,1,1)))
paper=mat('Carton','c4925f')
sea=mat('Sage','679183')
screen=mat('Sky','5aa7ba',glow=.55)
def light(x,y,z,power):
    bpy.ops.object.light_add(type='AREA',location=(x,y,z))
    l=bpy.context.object.data
    l.energy=power
    l.shape='DISK'
    l.size=3.8
    l.color=(1,.88,.72)

def window_wall(x,h):
    box('Sill',(x,8,.42),(.28,26,.84),white)
    for y in range(-5,22,2):
        box('Frame',(x,y,h/2),(.16,.09,h),dark)
        box('Campus',(-13,y,2.2),(3,1.96,r.uniform(4,8)),r.choice([white,linen,brick]))
        for z in (1,3.4):
            box('Window',(-11.45,y,z),(.05,1.6,1.35),glass)
    for z in (.88,h-.55):
        box('Rail',(x,8,z),(.19,26,.075),dark)
    box('Lawn',(-8,8,-.18),(12,32,.2),leaves[1])

def end_wall(y,h,m,label):
    box('Feature wall',(0,y,h/2),(12,.25,h),m)
    text(label,(0,y-.15,h*.58),.52,cream,False)

def studio():
    office=name=='Office'
    h=3.6
    wall=4.4 if office else 3.55
    window_wall(-wall,h)
    box('Ceiling',(0,8,h),(wall*2,26,.2),white)
    box('Wall',(wall,8,h/2),(.18,26,h),white if office else brick)
    end_wall(20,h,blue if office else teal,'WORKSHOP' if office else 'ATELIER')
    for i in range(32):
        box('Floor',((i-15.5)*wall/16,8,-.06),(wall/16-.003,26,.12),tile if office else slat,.002)
    for j,y in enumerate(range(-2,19,4)):
        light(0,y,3.34,210)
        if office:
            for side in [-1,1]:
                x=side*2.75
                box('Task light',(x,y,3.25),(2.7,.15,.07),lamp)
                box('Desktop',(x,y,.79),(2.6,1.15,.08),cream,.02)
                for dx in [-1.1,1.1]:
                    box('Support',(x+dx,y,.38),(.07,.96,.76),dark)
                for dx in [-.63,.63]:
                    q=x+dx
                    box('Stand',(q,y,.99),(.1,.1,.31),steel)
                    box('Monitor',(q,y,1.29),(1,.09,.58),dark,.018)
                    box('Display',(q,y-.048,1.29),(.95,.008,.53),r.choice([screen,blue,teal]))
                    for n in range(4):
                        box('Chart',(q-.32+n*.2,y-.058,1.13+n*.035),(.105,.005,.1+n*.07),cream)
                    box('Keyboard',(q,y-.33,.85),(.48,.18,.03),dark,.01)
                    box('Chair',(q,y-.95,.49),(.56,.57,.11),blue,.04)
                    box('Chair back',(q,y-1.2,.78),(.56,.1,.67),dark,.045)
                    pole((q,y-.95,.02),(q,y-.95,.48),.065,steel)
                    box('Foot',(q,y-.95,.05),(.48,.48,.08),dark)
            plant(2.1,y+1.45)
            box('Acoustic panel',(wall-.13,y,1.7),(.12,2,1.85),sea if j%2 else blue,.04)
        else:
            box('Rug',(0,y,.014),(3.1,2.85,.024),linen)
            for i in range(7):
                box('Weave',(0,y-1.28+i*.4,.028),(3,.032,.004),teal)
            box('Sofa',(2.56,y,.33),(1.18,2.83,.52),sea,.12)
            box('Back',(3,y,.74),(.35,2.85,.89),sea,.10)
            for i in [-1,0,1]:
                box('Cushion',(2.4,y+i*.88,.63),(.91,.84,.16),linen,.065)
                box('Pillow',(2.7,y+i*.88,.94),(.24,.55,.52),[cream,red,gold][i],.10)
            box('Picture',(wall-.14,y,2.18),(.09,1.99,1.40),dark)
            box('Canvas',(wall-.20,y,2.18),(.04,1.91,1.32),cream)
            ball((wall-.24,y,2.21),(.02,.48,.48),[teal,red,gold][j%3])
            plant(-2.45,y+.9)
            pole((-2.35,y-.62,0),(-2.35,y-.62,.69),.14,oak)
            pole((-2.35,y-.62,.69),(-2.35,y-.62,.75),.60,slat)
            pole((0,y,2.85),(0,y,3.55),.015,dark)
            pole((0,y,2.67),(0,y,2.93),.34,gold,.14)
            pole((0,y,2.65),(0,y,2.67),.31,lamp)

def warehouse():
    box('Slab',(0,8,-.1),(15,26,.2),tile)
    box('Roof',(0,8,6),(15,26,.18),grey)
    end_wall(20,6,dark,'DISPATCH')
    for side in (-1,1):
        box('Lane',(side*1.47,8,.006),(.1,26,.01),gold)
        for y in range(-4,21,3):
            for x in (2.05,3.86):
                box('Upright',(side*x,y,2.53),(.12,.12,5.06),blue)
            box('Tag',(side*2,y,2.15),(.58,.05,.34),gold)
            text(f'B{(y+4)//3:02}',(side*2,y-.035,2.15),.20,dark,False)
            if y>=19: continue
            for z in (.2,1.85,3.5):
                box('Rack',(side*3,y+1.5,z),(2,3,.16),red)
                for slot in range(3):
                    q=y+.54+.96*slot
                    h=r.uniform(.60,1.33)
                    box('Pallet',(side*3,q,z+.14),(1.78,.9,.12),oak)
                    box('Freight',(side*3,q,z+.2+h/2),(1.66,.85,h),r.choice([paper,linen,paper]),.015)
                    box('Tape',(side*2.16,q,z+.2+h/2),(.01,.09,h),gold)
                    box('Label',(side*2.15,q+.18,z+.5),(.012,.24,.18),white)
    for y in range(-3,20,4):
        box('Truss',(0,y,5.64),(13,.18,.29),dark)
        box('LED',(0,y,5.43),(2.7,.3,.07),lamp)
        light(0,y,5.3,540)

def market():
    box('Street',(0,8,-.06),(18,35,.12),grey)
    for y in range(-5,25,3):
        box('Dash',(0,y,.008),(.09,1.48,.01),cream)
    for side in (-1,1):
        box('Sidewalk',(side*4,8,.08),(3,32,.16),tile)
        for j,y in enumerate(range(-3,25,4)):
            x=side*5.1
            h=r.uniform(5.5,9)
            hue=r.choice([red,teal,blue,gold])
            box('Facade',(x+side*1.5,y,h/2),(3,3.98,h),r.choice([white,brick,linen]))
            box('Shop',(x-side*.06,y,1.52),(.14,3.65,2.7),glass)
            for dy in (-1.7,-.52,.52,1.7):
                box('Trim',(x-side*.15,y+dy,1.5),(.09,.08,2.71),hue)
            for dy in (-.9,.9):
                box('Upper',(x-side*.08,y+dy,4.63),(.18,1.27,1.6),dark)
                box('Sill',(x-side*.14,y+dy,3.83),(.32,1.38,.11),cream)
            for k in range(12):
                aw=box('Canopy',(x-side*.69,y-1.76+k*.32,3.05),(1.42,.32,.08),hue if k%2 else cream)
                aw.rotation_euler.y=-side*.27
            box('Store sign',(side*3.96,y-1.72,2.48),(1.41,.12,.54),hue)
            text(['CAFE','BOOKS','STUDIO','MARKET'][j%4],(side*3.96,y-1.79,2.49),.248,cream,False)
            pole((side*2.96,y,.1),(side*2.96,y,2.8),.096,oak)
            for k in range(8):
                ball((side*2.96+r.uniform(-.55,.55),y+r.uniform(-.55,.55),r.uniform(2.9,3.9)),
                     (.74,.82,.89),r.choice(leaves))
    for x in (-4,0,4):
        box('City',(x,28,3.5),(3.97,3,7),r.choice([white,brick]))
        for z in (1,3,5):
            box('Windows',(x,26.45,z),(3,.1,1.24),glass)

if name in ['Office','Loft']: studio()
elif name=='Warehouse': warehouse()
else: market()
bpy.ops.object.light_add(type='SUN',location=(-5,10,6))
sun=bpy.context.object
sun.data.energy=5
sun.data.color=(1,.87,.73)
sun.data.angle=.06
sun.rotation_euler=Vector((1,-.68,-.78)).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(0,0,1.58),rotation=(math.pi/2,0,0))
s.camera=bpy.context.object
s.camera.data.lens=26
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.overlay.show_overlays=False
        area.spaces.active.shading.color_type='MATERIAL'
folder=ROOT/'scenes'
folder.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.save_as_mainfile(filepath=str(folder/(name+'.blend')))
