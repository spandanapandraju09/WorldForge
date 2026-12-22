"""Run the three rectangular MiniWorld scenes offscreen on macOS with pyglet 1.5."""
from pathlib import Path
import ctypes as c, pyglet, sys, runpy
pyglet.options['shadow_window']=False
from pyglet import gl
from pyglet.gl.base import Context
lib=c.CDLL('/System/Library/Frameworks/OpenGL.framework/OpenGL')
fmt,ctx,n=c.c_void_p(),c.c_void_p(),c.c_int()
for flags in [(96,0),(0,)]:
    if not lib.CGLChoosePixelFormat((c.c_int*len(flags))(*flags),c.byref(fmt),c.byref(n)) and fmt: break
if not fmt: raise RuntimeError('No CGL pixel format')
if lib.CGLCreateContext(fmt,None,c.byref(ctx)): raise RuntimeError('No CGL context')
class Window:
    def __init__(self,**kwargs):
        self.switch_to()
    def switch_to(self):
        if lib.CGLSetCurrentContext(ctx): raise RuntimeError('Cannot activate CGL')
context=Context(None)
context.canvas=True
Window()
context.set_current()
pyglet.window.Window=Window

import miniworld.miniworld as mw
import numpy as np
mw.gluPerspective=lambda fov,aspect,near,far: gl.gluPerspective(fov,aspect,0.25,far)
# Smaller coplanar triangles reduce clipping artifacts on the macOS software renderer.
def render(self):
    gl.glColor3f(1,1,1)
    def surface(tex,verts,uv,norm):
        tex.bind()
        u,v=[max(1,int(np.linalg.norm(verts[j]-verts[0])*3)) for j in (1,3)]
        a,b=np.meshgrid(np.linspace(0,1,u+1),np.linspace(0,1,v+1))
        def grid(x):
            return x[0]+a[...,None]*(x[1]-x[0])+b[...,None]*(x[3]-x[0])
        xyz,st=grid(verts),grid(uv)
        gl.glBegin(gl.GL_TRIANGLES)
        gl.glNormal3f(*norm)
        for j in range(v):
            for i in range(u):
                for y,x in ((j,i),(j,i+1),(j+1,i+1),(j,i),(j+1,i+1),(j+1,i)):
                    gl.glTexCoord2f(*st[y,x])
                    gl.glVertex3f(*xyz[y,x])
        gl.glEnd()
    surface(self.floor_tex,self.floor_verts,self.floor_texcs,(0,1,0))
    if not self.no_ceiling: surface(self.ceil_tex,self.ceil_verts,self.ceil_texcs,(0,-1,0))
    for k in range(0,len(self.wall_verts),4):
        surface(self.wall_tex,self.wall_verts[k:k+4],self.wall_texcs[k:k+4],self.wall_norms[k])
mw.Room._render=render
runpy.run_path(str(Path(__file__).with_name('collect_clarity.py')), run_name='__main__')
