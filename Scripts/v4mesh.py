"""Bake selected Fab geometry in centimetres. Raw files stay under work."""
import bpy,bmesh,numpy as np,os
from pathlib import Path
from mathutils import Vector as V,Matrix as M
from math import pi,sin,cos,radians
W=Path(__file__).resolve().parents[1]/'work/v4'
raw=W/'raw'
out=W/'out'
I=M.Identity(4)
T=M.Translation
def rot(axis,a):return M.Rotation(radians(a),4,axis)
front=rot('Z',90)
def clear():
 global scene
 bpy.ops.wm.read_factory_settings(use_empty=True)
 scene=bpy.context.scene
 scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=.01
 scene.render.fps=30
def read(n,lod=0):
 bpy.ops.object.select_all(action='DESELECT')
 bpy.ops.import_scene.fbx(filepath=str(raw/(n+'.fbx')),use_anim=True)
 obs=list(bpy.context.selected_objects)
 rig=next((o for o in obs if o.type=='ARMATURE'),None)
 mesh=next((o for o in obs if o.type=='MESH' and ('_LOD' not in o.name or '_LOD'+str(lod) in o.name or 'Helmet' in o.name)),None)
 return mesh,rig
def keep(o,test):
 b=bmesh.new();b.from_mesh(o.data)
 bmesh.ops.delete(b,geom=[f for f in b.faces if not test(f)],context='FACES')
 b.to_mesh(o.data);b.free();o.data.update()
def reduce(o,target):
 if len(o.data.polygons)<=target:return
 bpy.context.view_layer.objects.active=o
 m=o.modifiers.new('Budget','DECIMATE');m.ratio=target/len(o.data.polygons)
 bpy.ops.object.modifier_apply(modifier=m.name)
def rgb(h):return np.array([((a/255+.055)/1.055)**2.4 for a in bytes.fromhex(h)])
def pixels(n,size):
 im=bpy.data.images.load(str(next(raw.glob(n+'.png'))))
 im.scale(size,size)
 a=np.empty(size*size*4,dtype=np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im)
 return a.reshape(size,size,4)[:,:,:3]
def data(o):
 m=o.data
 p=np.array([o.matrix_world @ v.co for v in m.vertices])
 faces=[tuple(f.vertices) for f in m.polygons]
 mat=np.zeros(len(p),int);uv=np.zeros((len(p),2))
 inds=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',inds)
 if m.uv_layers.active:
  tex=np.empty(len(inds)*2,np.float32);m.uv_layers.active.data.foreach_get('uv',tex);uv[inds]=tex.reshape(-1,2)
 for f in m.polygons:mat[list(f.vertices)]=f.material_index
 return p,faces,mat,uv
def sample(tex,uv):
 a=(uv%1*(len(tex)-1)).astype(int)
 return tex[a[:,1],a[:,0]]
def geo(n,p,faces,colors,smooth=True):
 m=bpy.data.meshes.new(n);m.from_pydata(p,[],faces);m.update()
 m.materials.append(bpy.data.materials.get('Tint') or bpy.data.materials.new('Tint'))
 if smooth:m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool))
 layer=m.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
 layer.data.foreach_set('color',np.column_stack((np.clip(colors,.001,1),np.ones(len(p)))).astype(np.float32).ravel())
 o=bpy.data.objects.new(n,m);scene.collection.objects.link(o)
 return o
def save(n,o,rig=None):
 bpy.ops.object.select_all(action='DESELECT')
 o.select_set(True);bpy.context.view_layer.objects.active=o
 if rig:rig.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(n+'.fbx')),use_selection=True,bake_anim=bool(rig),add_leaf_bones=False,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0,mesh_smooth_type='FACE',use_triangles=True,colors_type='SRGB',path_mode='STRIP')
