from pathlib import Path
import bpy,json
from mathutils import Matrix,Vector
root=Path(__file__).resolve().parents[1]
w=root/'work/v2'
frames=json.loads((w/'poses.json').read_text())
bones=[('pelvis',None,(0,0,.94),(0,0,1.04)),('back',0,(0,0,1.04),(0,0,1.5)),('head',1,(0,0,1.51),(0,0,1.76))]
for s,j in [(-1,3),(1,8)]:
 for name,parent,x,z,h in [('thigh',0,.096,.94,.505),('calf',j,.096,.505,.104),('foot',j+1,.096,.104,.06),('arm',1,.205,1.405,1.105),('wrist',j+3,.205,1.105,.78)]:
  bones.append((name+str(j),parent,(0,s*x,z),(.16 if name=='foot' else 0,s*x,h)))
bones.append(('cup',1,(.4,0,1.2),(.4,0,1.3)))
C=Matrix(((0,0,100,0),(100,0,0,0),(0,100,0,0),(0,0,0,1)))
for i in range(4):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 scene=bpy.context.scene
 scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=.01;scene.render.fps=30
 scene.frame_start=0;scene.frame_end=len(frames)-1
 arm=bpy.data.armatures.new('Rig')
 rig=bpy.data.objects.new('Armature',arm);scene.collection.objects.link(rig)
 bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
 for name,parent,a,b in bones:
  bone=arm.edit_bones.new(name);bone.head=Vector(a)*100;bone.tail=Vector(b)*100
  if parent!=None:bone.parent=arm.edit_bones[bones[parent][0]]
 bpy.ops.object.mode_set(mode='OBJECT')
 d=json.loads((w/f'skin{i}.json').read_text());vs=d['v']
 me=bpy.data.meshes.new('Body')
 me.from_pydata([Vector(p[:3])*100 for p in vs],[],[d['i'][k:k+3] for k in range(0,len(d['i']),3)])
 me.materials.append(bpy.data.materials.new('Kumas'))
 for f in me.polygons:f.use_smooth=True
 layer=me.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
 for p,v in zip(layer.data,vs):p.color=(*v[3:6],1)
 me.update()
 ob=bpy.data.objects.new('Body',me);scene.collection.objects.link(ob)
 ob.parent=rig;ob.modifiers.new('Rig','ARMATURE').object=rig
 groups=[ob.vertex_groups.new(name=b[0]) for b in bones]
 for k,v in enumerate(vs):
  j,l,t=v[6:]
  if t<1:groups[j].add([k],1-t,'REPLACE')
  if t>0:groups[l].add([k],t,'ADD')
 for f,frame in enumerate(frames):
  matrices=[]
  for (name,parent,_,_),m in zip(bones,frame):
   rest=arm.bones[name].matrix_local
   delta=C @ Matrix([m[k:k+4] for k in range(0,16,4)]).transposed() @ C.inverted()
   if name=='cup':delta=delta @ Matrix.Translation(-rest.translation)
   matrices.append(delta)
   pb=rig.pose.bones[name];pb.matrix_basis=rest.inverted() @ (matrices[parent].inverted() if parent!=None else Matrix.Identity(4)) @ delta @ rest
   for key in ('location','rotation_quaternion'):pb.keyframe_insert(data_path=key,frame=f)
 bpy.ops.export_scene.fbx(filepath=str(root/'Source/V2'/f'Insan{i}.fbx'),add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0,mesh_smooth_type='FACE',use_triangles=True,colors_type='SRGB')
