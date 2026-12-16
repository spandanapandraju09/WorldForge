"""Shared geometry and materials for World-Forge Blender environments."""
import bpy, math, random
from mathutils import Vector
from math import radians as rad
s = bpy.context.scene
rng = random.Random(47)

def color(h):
    return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)

def mat(name,h,rough=.55,metal=0,grain=None,glow=0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=color(h)
    m.use_nodes=True
    tree=m.node_tree
    p=tree.nodes.get('Principled BSDF')
    def setin(n,v): p.inputs[n].default_value=v
    setin('Base Color',color(h))
    setin('Roughness',rough)
    setin('Metallic',metal)
    if glow:
        setin('Emission Color',color(h))
        setin('Emission Strength',glow)
    if grain:
        low,scale,stretch=grain
        def node(kind,x,y):
            a=tree.nodes.new('ShaderNode'+kind)
            a.location=(x,y)
            return a
        tex=node('TexCoord',-1250,20)
        mult=node('VectorMath',-1060,20)
        mult.operation='MULTIPLY'
        mult.inputs[1].default_value=stretch
        noise=node('TexNoise',-840,20)
        noise.inputs['Scale'].default_value=scale
        ramp=node('ValToRGB',-600,20)
        for e,c,pos in zip(ramp.color_ramp.elements,[low,h],[.28,.72]):
            e.color=color(c)
            e.position=pos
        bump=node('Bump',-340,-245)
        bump.inputs['Strength'].default_value=.18
        bump.inputs['Distance'].default_value=.004
        link=tree.links.new
        link(tex.outputs['Object'],mult.inputs[0])
        link(mult.outputs[0],noise.inputs[0])
        link(noise.outputs['Fac'],ramp.inputs[0])
        link(ramp.outputs[0],p.inputs['Base Color'])
        link(noise.outputs['Fac'],bump.inputs['Height'])
        link(bump.outputs[0],p.inputs['Normal'])
    return m

white=mat('Plaster','f2eee6',grain=('d4d2cb',9,(1,1,1)))
oak=mat('Oak veneer','dfa76c',grain=('895130',3,(5,15,.36)))
slat=mat('Ash','f2c48c',grain=('9e6236',4,(8,.3,8)))
dark=mat('Graphite','253339',.32,.38)
steel=mat('Brushed steel','bac3c3',.26,.8)
tile=mat('Honed limestone','d5d1c7',.28,grain=('a59e96',32,(1,1,1)))
teal=mat('Studio green','165459',.42)
gold=mat('Ochre','eaa331')
red=mat('Vermilion','d75133')
cream=mat('Ivory','fff5dd')
glass=mat('Smoked inset','1e3740',.13,.5)
lamp=mat('Linear LED','fff1cd',glow=7)
leaves=[mat('Leaf',c) for c in ['295232','568042','86a74d','35633d']]
mesh=bpy.data.meshes.new('Unit box')
mesh.from_pydata([(x,y,z) for x in (-1,1) for y in (-1,1) for z in (-1,1)],[],
 [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
mesh.update()
def box(name,pos,size,m,b=0):
    o=bpy.data.objects.new(name,mesh.copy())
    s.collection.objects.link(o)
    o.location=pos
    for v in o.data.vertices:
        v.co=tuple(a*d/2 for a,d in zip(v.co,size))
    o.data.materials.append(m)
    if b:
        mod=o.modifiers.new('Edge','BEVEL')
        mod.width=b
        mod.segments=2
    return o

def ball(pos,scale,m):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,location=pos)
    o=bpy.context.object
    o.scale=scale
    o.data.materials.append(m)
    return o

def pole(a,b,r,m,r2=None):
    d=Vector(b)-Vector(a)
    bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=r,radius2=r if r2 is None else r2,
                                     depth=d.length,location=Vector(a)+d/2)
    o=bpy.context.object
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    o.data.materials.append(m)

def text(label,pos,size,m,side=True):
    font=bpy.data.curves.new(label,'FONT')
    font.body=label
    font.size=size
    font.align_x='CENTER'
    font.align_y='CENTER'
    font.extrude=.001
    font.materials.append(m)
    o=bpy.data.objects.new(label,font)
    s.collection.objects.link(o)
    o.location=pos
    o.rotation_euler=(rad(90),0,rad(-90) if side else 0)

def plant(x,y):
    pole((x,y,0),(x,y,.55),.20,cream,.27)
    pole((x,y,.55),(x,y,.56),.25,dark)
    for _ in range(21):
        a=rng.random()*6.28
        v=Vector((math.cos(a),math.sin(a),rng.uniform(.4,3))).normalized()
        start=Vector((x,y,.54))
        end=start+v*rng.uniform(.30,.65)
        pole(start,end,.008,leaves[0])
        leaf=ball(end+v*.14,(.095,.018,.26),rng.choice(leaves))
        leaf.rotation_euler=v.to_track_quat('Z','Y').to_euler()
