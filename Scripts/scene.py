import os,sys,bpy,json,random,math,numpy as np
from math import sin,cos,pi,atan2,hypot,radians
from mathutils import Vector,Matrix
from pathlib import Path
R=Path(__file__).resolve().parents[1]
S=R/'Source'
args=sys.argv[sys.argv.index('--')+1:]
name,stage=args[:2]
export='export' in args
random.seed(352)
U=random.uniform
pick=random.choice
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.render.threads_mode='FIXED'
scene.render.threads=12
scene.cycles.samples=int(args[3])
scene.cycles.max_bounces=5
scene.cycles.diffuse_bounces=3
scene.cycles.use_denoising=True
scene.cycles.sample_clamp_indirect=6
scene.render.resolution_x=int(args[2])
scene.render.resolution_y=round(int(args[2])*(1099/1920 if name=='Kordon' else 1.25))
scene.render.resolution_percentage=100
scene.render.filepath=str(R/'renders'/f'{name.lower()}-{stage}.png')
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
materials={}
defs={}
objects=[]
def color(h):
 if type(h)!=str:return tuple(h)
 def c(n):
  v=int(n,16)/255
  return ((v+.055)/1.055)**2.4 if v>.04045 else v/12.92
 return tuple(c(h[i:i+2]) for i in (0,2,4))
def mat(key,h,rough=.65,metal=0,tex=None,sz=2,bump=.65):
 m=bpy.data.materials.new('M_'+key)
 m.use_nodes=True
 materials[key]=m
 c=color(h)
 defs[m.name]=dict(color=c,rough=rough,metal=metal,tex=tex,bump=bump)
 m.diffuse_color=(*c,1)
 nt=m.node_tree
 n=nt.nodes.new
 link=nt.links.new
 bs=nt.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*c,1)
 bs.inputs['Metallic'].default_value=metal
 bs.inputs['Roughness'].default_value=rough
 if tex:
  for suf in ('d','n','r') if tex!='wave' else ['n']:
   t=n('ShaderNodeTexImage')
   t.image=bpy.data.images.load(str(S/'Textures'/(tex+'_'+suf+('.jpg' if tex!='wave' else '.png'))),check_existing=True)
   if suf!='d':t.image.colorspace_settings.name='Non-Color'
   if suf=='n':
    v=n('ShaderNodeNormalMap');v.inputs['Strength'].default_value=bump
    link(t.outputs[0],v.inputs['Color']);link(v.outputs[0],bs.inputs['Normal'])
   elif suf=='d':
    v=n('ShaderNodeMixRGB');v.blend_type='MULTIPLY';v.inputs[0].default_value=1;v.inputs[2].default_value=(*c,1)
    link(t.outputs[0],v.inputs[1]);link(v.outputs[0],bs.inputs['Base Color'])
   else:link(t.outputs[0],bs.inputs['Roughness'])
 m['scale']=sz
 return m
def uv(mesh):
 # Metric box projection, independent of face orientation and object boundaries
 n=len(mesh.loops); f=len(mesh.polygons)
 idx=np.empty(n,np.int32);mesh.loops.foreach_get('vertex_index',idx)
 xyz=np.empty(len(mesh.vertices)*3,np.float32);mesh.vertices.foreach_get('co',xyz)
 pos=xyz.reshape(-1,3)[idx]
 normals=np.empty(f*3,np.float32);mesh.polygons.foreach_get('normal',normals)
 mi=np.empty(f,np.int32);mesh.polygons.foreach_get('material_index',mi)
 count=np.empty(f,np.int32);mesh.polygons.foreach_get('loop_total',count)
 ax=np.repeat(np.abs(normals.reshape(-1,3)).argmax(axis=1),count)
 sc=np.repeat(np.array([m['scale'] for m in mesh.materials])[mi],count)
 coords=np.stack((np.where(ax==0,pos[:,1],pos[:,0]),np.where(ax==2,pos[:,1],pos[:,2])),1)/sc[:,None]
 layer=mesh.uv_layers.new(name='Metre')
 layer.data.foreach_set('uv',coords.astype(np.float32).ravel())
 mesh.update()
def add(ob):
 objects.append(ob)
 if export:
  bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
  bpy.ops.export_scene.fbx(filepath=str(S/'Models'/(ob.name+'.fbx')),use_selection=True,bake_anim=False,mesh_smooth_type='FACE',path_mode='STRIP',use_triangles=True)
class Batch:
 def __init__(self):self.v=[];self.f=[];self.ks=[];self.smooth=[]
 def push(self,vs,fs,k,smooth=False):
  o=len(self.v);self.v.extend(vs);self.f.extend(tuple(o+j for j in f) for f in fs);self.ks.extend([k]*len(fs));self.smooth.extend([smooth]*len(fs))
 def flush(self,label,bevel=0):
  if not self.f:return
  me=bpy.data.meshes.new(label);me.from_pydata(self.v,[],self.f);me.update()
  idx={k:i for i,k in enumerate(dict.fromkeys(self.ks))}
  for k in idx:me.materials.append(materials[k])
  me.polygons.foreach_set('material_index',np.array([idx[k] for k in self.ks],dtype=np.int32))
  me.polygons.foreach_set('use_smooth',np.array(self.smooth,dtype=bool))
  uv(me)
  ob=bpy.data.objects.new(label,me);scene.collection.objects.link(ob)
  if bevel:
   mod=ob.modifiers.new('Kenar','BEVEL');mod.width=bevel;mod.segments=2;mod.harden_normals=True;mod.use_clamp_overlap=False
  add(ob);self.__init__()
B=Batch()
flush=B.flush
def box(x,y,z,w,d,h,k,a=0):
 c=cos(a);s=sin(a)
 B.push([(x+i*w*c/2-j*d*s/2,y+i*w*s/2+j*d*c/2,z+l*h/2) for l in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k)
def rod(p,q,r,k,n=10,r2=None):
 p=Vector(p);q=Vector(q);w=(q-p).normalized();a=w.orthogonal().normalized();b=w.cross(a)
 ring=[cos(i*2*pi/n)*a+sin(i*2*pi/n)*b for i in range(n)]
 B.push([p+r*v for v in ring]+[q+(r if r2==None else r2)*v for v in ring],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))],k)
def pole(x,y,z,h,r,k,n=12,r2=None):rod((x,y,z),(x,y,z+h),r,k,n,r2)
def face(v,k):B.push(v,[tuple(range(len(v)))],k)
def lightcam(loc,yaw,pitch,vfov,az,el,strength):
 w=bpy.data.worlds.new('Ege');scene.world=w;w.use_nodes=True;nt=w.node_tree
 sky=nt.nodes.new('ShaderNodeTexSky');sky.sun_elevation=radians(el);sky.sun_rotation=radians(-az);sky.sun_disc=False;sky.aerosol_density=1.35
 bg=nt.nodes.get('Background');nt.links.new(sky.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.36
 sun=bpy.data.lights.new('Gunes','SUN');sun.energy=strength;sun.angle=.028;sun.color=(1,.89,.73)
 o=bpy.data.objects.new('Gunes',sun);scene.collection.objects.link(o)
 o.rotation_euler=(radians(90-el),0,radians(180-az))
 cam=bpy.data.cameras.new('Lens');cam.sensor_fit='VERTICAL';cam.sensor_height=24;cam.lens=12/math.tan(radians(vfov/2));cam.clip_end=22000;cam.clip_start=.08
 o=bpy.data.objects.new('Kamera',cam);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(radians(90+pitch),0,-radians(yaw));scene.camera=o
 global camera
 camera=dict(loc=loc,yaw=yaw,pitch=pitch,vfov=vfov,sun=[az,el],aspect=scene.render.resolution_x/scene.render.resolution_y)
mat('Beyaz','e8e5db',.47);mat('Grafit','272c32',.36,.65);mat('Krom','acb1b2',.28,.78)
mat('Tas',(1.18,1.12,1.04),tex='concrete_pavers_02',sz=3.2)
mat('Beton',(1,1,1),tex='brushed_concrete',sz=2.8)
if name=='Saat':
 bpy.ops.import_scene.gltf(filepath=str(S/'Models/SaatAcik.glb'))
 ob=bpy.context.selected_objects[0];ob.name='SaatKulesi'
 bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 for i,m in enumerate(ob.data.materials):
  c=m.name
  if c in ['F9EAD2','E3CBA3','B6956C']:
   t=mat('KesmeTas'+str(i),tuple(v*1.68 for v in color(c)),tex='brushed_concrete',sz=1.85,bump=.48)
  else:t=mat('Saat'+c,c,.29 if c in ['D5A552','278B99'] else .58,.72 if c in ['D5A552','278B99'] else .04)
  ob.data.materials[i]=t
 uv(ob.data);add(ob)
 box(0,0,-.105,110,56,.2,'Tas')
 for r in [9,9.3,13,18]:
  for j in range(128):
   a=j*pi/64;box(r*cos(a),r*sin(a),-.004,.12,r*.0492,.01,'Beton',a)
 flush('KonakMeydan')
 exec((R/'Scripts'/'palm.py').read_text())
 for x,y in [(-22,14),(-24,8),(-9,25),(2,26),(8,25),(17,16),(-25,0)]:
  palm(x,y,U(6,10),True)
  pole(x,y,0,.21,1.2,'Beton',32)
  pole(x,y,.21,.02,1.1,'Lif',32)
 flush('MeydanPalmiye')
 exec((R/'Scripts'/'bench.py').read_text())
 mat('Uzak','97a7b2');mat('Kiyi','ced2d5');mat('Mavi','527f95',.22,.37,'wave',16)
 box(-70,140,-.34,1100,690,.15,'Mavi')
 for j in range(350):
  x=-430+j*1.6
  h=12+4*sin(x*.059)+6*sin(x*.014)+U(-1,1)
  box(x,265,h/2,1.7,2,h,'Uzak')
  box(x,209,1,1.5,2,U(3,10),'Kiyi')
 for x in range(-38,25,6):
  seat(x,19)
  pole(x,20,0,3.75,.059,'Grafit')
  pole(x,20,3.74,.25,.22,'Grafit',12,.1)
  pole(x,20,3.99,.09,.09,'Krom')
 flush('MeydanCevre')
 lightcam((14,-28,2.1),-26.565,15.5,48,101,32,9)
 scene.view_settings.exposure=-.43
else:
 exec((R/'Scripts'/'kordon.py').read_text())
if export or 'blend' in args:
 json.dump(dict(meshes=[o.name for o in objects],materials={m.name:defs[m.name] for o in objects for m in o.data.materials},camera=camera),open(S/(name+'.json'),'w'),indent=1)
 bpy.ops.wm.save_as_mainfile(filepath=str(S/(name+'.blend')),compress=True)
if 'skip' not in args:bpy.ops.render.render(write_still=True)
