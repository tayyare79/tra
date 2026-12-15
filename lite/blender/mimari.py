"""Metric architecture primitives. Local front is -Y (+Z after glTF export)."""
import bpy, math, sys, os
from math import pi, sin, cos, sqrt, atan2, tau
from mathutils import Vector, Matrix
from contextlib import contextmanager
from pathlib import Path
base=Path(__file__).resolve().parents[1]
stone='E3CBA3'; ivory='F9EAD2'; trim='B6956C'; red='995348'; dark='433B34'
slate='506271'; brass='D5A552'; glass='254251'; wood='79412D'; blue='16559C'
bronze='3B4842'; teal='278B99'; roof='A14B33'; white='F4F2EA'; black='20262B'
M=Matrix.Identity(4)
@contextmanager
def frame(x=0,y=0,z=0,a=0,rx=0,ry=0,scale=1):
    global M
    prev=M
    M=prev @ Matrix.Translation((x,y,z)) @ Matrix.Rotation(a,4,'Z') @ Matrix.Rotation(ry,4,'Y') @ Matrix.Rotation(rx,4,'X') @ Matrix.Scale(scale,4)
    try:yield
    finally:M=prev

def material(key):
    m=bpy.data.materials.new(key)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF').inputs
    p['Base Color'].default_value=tuple((v/255)**2.2 for v in bytes.fromhex(key))+(1,)
    p['Roughness'].default_value=.21 if key==glass else .39 if key in (brass,bronze,slate) else .79
    p['Metallic'].default_value=.66 if key in (brass,bronze) else .27 if key in (glass,slate) else 0
    return m

def mesh(c,v,f,smooth=False):
    vs,fs,ms,sm=buffer
    n=len(vs)
    vs.extend(M @ Vector(p) for p in v)
    fs.extend([tuple(i+n for i in face) for face in f])
    ms.extend([colors.setdefault(c,len(colors))]*len(f))
    sm.extend([smooth]*len(f))

def box(c,x,y,z,w,d,h):
    mesh(c,[(x+i*w/2,y+j*d/2,z+k*h/2) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],
         [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])

def lathe(c,x,y,profile,n=16,soft=None,caps=True):
    vertices=[(x+r*cos(tau*(i+.5)/n),y+r*sin(tau*(i+.5)/n),z) for z,r in profile for i in range(n)]
    faces=[(i+k*n,(i+1)%n+k*n,(i+1)%n+(k+1)*n,i+(k+1)*n) for k in range(len(profile)-1) for i in range(n)]
    if caps:
        faces.extend([tuple(reversed(range(n))),tuple(range(len(vertices)-n,len(vertices)))])
    mesh(c,vertices,faces,n>10 if soft is None else soft)
    if caps:buffer[3][-2:]=[False,False]
def cyl(c,x,y,z,r,h,n=16,rt=None):
    lathe(c,x,y,[(z,r),(z+h,r if rt==None else rt)],n)
def bar(c,a,b,r,n=6,rt=None):
    v=Vector(b)-Vector(a)
    with frame(*a,a=atan2(v.y,v.x),ry=atan2(math.hypot(v.x,v.y),v.z)):cyl(c,0,0,0,r,v.length,n,rt)
def orb(c,x,y,z,w,d,h,n=12):
    mesh(c,[(x+w*cos(i*tau/n)*sin(j*pi/8),y+d*sin(i*tau/n)*sin(j*pi/8),z-h*cos(j*pi/8)) for j in range(9) for i in range(n)],
         [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(8) for i in range(n)],True)

def arch(c,x,y,z,r,h,b=.11,depth=.16,lobes=False):
    for i in range(20):
        def at(j,k,d):
            a=pi*j/20
            m=1+(.13*abs(sin(3*a)) if lobes else 0)
            return x+cos(a)*(r*m+k),y+d,z+sin(a)*(h*m+k)
        v=[at(j,k,d) for d in (-depth/2,depth/2) for j,k in [(i,0),(i,b),(i+1,b),(i+1,0)]]
        mesh(c if i%2==0 or c!=ivory else stone,v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
def window(x,y,z,w,h,accent=ivory,arched=True):
    r=w/2
    box(accent,x,y,z+h/2,w+.28,.16,h+.25)
    box(glass,x,y-.095,z+h/2,w,.09,h)
    if arched:
        with frame(x,y-.06,z+h,rx=pi/2):cyl(glass,0,0,0,r,.065,24)
        arch(accent,x,y-.11,z+h,r,r,.145,.16)
        for j in range(1,6):
            a=j*pi/6
            bar(wood,(x,y-.16,z+h),(x+r*cos(a),y-.16,z+h+r*sin(a)),.025)
    for u in [-.49,0,.49]:box(wood,x+w*u,y-.158,z+h/2,.063,.066,h)
    for v in [0,.65,1]:box(wood,x,y-.16,z+v*h,w,.055,.068)
    box(accent,x,y-.115,z-.09,w+.37,.37,.15)
def hip(c,x,y,z,w,d,h):
    box(ivory,x,y,z-.14,w+.07,d+.07,.27)
    mesh(c,[(x+i*w/2,y+j*d/2,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]+[(x+i*max(.04,(w-d)/2),y,z+h) for i in (-1,1)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)])
    for s in [-1,1]:
        for t in [-1,1]:bar(c,(x+s*w/2,y+t*d/2,z),(x+s*max(.04,(w-d)/2),y,z+h),.095)
def dome(x,y,z,r,h,c=slate,segments=32):
    profile=[(z+h*sin(j*pi/24),r*cos(j*pi/24)) for j in range(13)]
    lathe(c,x,y,profile,segments)
    for i in range(0,segments,2):
        a=i*tau/segments
        for (u,v),(p,q) in zip(profile,profile[1:]):
            bar(c,(x+cos(a)*v,y+sin(a)*v,u),(x+cos(a)*q,y+sin(a)*q,p),r*.011,5)
def finial(x,y,z,h):
    lathe(brass,x,y,[(z+h*f,h*r) for f,r in [(0,.07),(.25,.04),(.31,.11),(.4,.04),(.62,.031),(.66,.067),(.7,.03),(1,.002)]])
    for j in range(12):
        a,b=[-.45*pi+k*pi*1.9/12 for k in [j,j+1]]
        def pos(a):return x+h*.13*sin(a),y,z+h*(.85-.13*cos(a))
        bar(brass,pos(a),pos(b),h*.018)

def inscription(s,x,y,z,w,h,c=white):
    font=bpy.data.curves.new(s,'FONT')
    font.body=s;font.align_x='CENTER';font.align_y='CENTER';font.extrude=.012;font.resolution_u=3
    ob=bpy.data.objects.new(s,font);bpy.context.collection.objects.link(ob)
    ob.data.materials.append(material(c));ob.location=(x,y,z)
    bpy.context.view_layer.update()
    ob.scale=(w/ob.dimensions.x,h/ob.dimensions.y,1);ob.rotation_euler.x=pi/2
    bpy.context.view_layer.objects.active=ob;ob.select_set(True)
    bpy.ops.object.convert(target='MESH');ob.select_set(False)

def publish(name,build,angle=.42,alt=.27):
    global buffer,colors
    bpy.ops.wm.read_factory_settings(use_empty=True)
    colors={};buffer=([],[],[],[])
    build()
    geo=bpy.data.meshes.new(name)
    geo.from_pydata(buffer[0],[],buffer[1]);geo.update()
    for c in colors:geo.materials.append(material(c))
    geo.polygons.foreach_set('material_index',buffer[2]);geo.polygons.foreach_set('use_smooth',buffer[3])
    ob=bpy.data.objects.new(name,geo);bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=str(base/'public/assets/simgeler'/f'{name}.glb'),export_format='GLB',export_animations=False,export_yup=True,export_extras=False)
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=6;scene.cycles.use_denoising=True
    scene.cycles.max_bounces=3
    scene.render.resolution_percentage=100;scene.render.resolution_x=1056;scene.render.resolution_y=820
    scene.world=bpy.data.worlds.new('Açık gök');scene.world.color=(.62,.74,.91)
    def light(typ,xyz,power):
        bpy.ops.object.light_add(type=typ,location=xyz);l=bpy.context.object
        l.rotation_euler=(-Vector(xyz)).to_track_quat('-Z','Y').to_euler();l.data.energy=power
        return l
    sun=light('SUN',(-6,-8,11),3.1);sun.data.angle=.10
    bpy.ops.object.camera_add();cam=scene.camera=bpy.context.object
    cam.data.type='ORTHO';cam.data.clip_end=600
    direction=Vector((sin(angle)*cos(alt),-cos(angle)*cos(alt),sin(alt)))
    q=(-direction).to_track_quat('-Z','Y');cam.rotation_euler=q.to_euler()
    pts=[q.inverted() @ p for p in buffer[0]]
    mi=Vector(list(map(min,zip(*pts))));ma=Vector(list(map(max,zip(*pts))))
    cam.location=q @ ((mi+ma)/2)+direction*125
    cam.data.ortho_scale=1.17*max((ma-mi).x,(ma-mi).y*1056/820)
    bpy.ops.mesh.primitive_plane_add(size=520,location=(0,0,-.03));bpy.context.object.data.materials.append(material('B7C3C9'))
    scene.render.filepath=str(base/'kontrol'/f'blender-{name}.png')
    bpy.ops.render.render(write_still=True)
