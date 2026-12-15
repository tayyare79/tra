"""Prepare the shared ground, four streamed blocks and two runtime child meshes."""
from pathlib import Path
import unreal as u,os
exec(Path(__file__).with_name('v4.py').read_text().split('for far in')[0].replace('/Game/Fab/V4','/Game/V6'))
def shader(code,src):
 f=node('Custom',-300,80,code='return '+code+';',inputs=[setp(u.CustomInput(),input_name='C')])
 link(src,f,'C');output(f,'BASE_COLOR')
def finish(r=.76,metal=0):
 output(node('Constant',-260,280,r=r),'ROUGHNESS')
 output(node('Constant',-240,440,r=metal),'METALLIC')
 save(mat)
def fresh(n):
 m=material(n)
 setp(m,used_with_nanite=True,used_with_instanced_static_meshes=True,two_sided=True)
 return m
def sample(name,normal=False):
 return node('TextureSample',-820,470 if normal else -160,texture=load('/Game/PBR/'+name+('_n' if normal else '_d')),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL if normal else u.MaterialSamplerType.SAMPLERTYPE_COLOR)
def grass():
 global mat
 fresh('Cayir')
 shader('float3(.028,.093,.033)+float3(.25,.78,.32)*saturate(dot(C.rgb,float3(.30,.60,.10))*1.45)',sample('grass_ground'))
 output(sample('grass_ground',True),'NORMAL')
 finish(.91)
 fresh('Yaprak')
 shader('float3(.019,.046,.012)+float3(.27,.74,.191)*min(.40,dot(C.rgb,float3(.38,.54,.08)))',node('VertexColor',-740,0))
 finish(.89)
 for i in range(3):
  mesh=load('/Game/Fab/V5/Ot'+str(i))
  mesh.set_material(0,mat);save(mesh)
grass()
if os.getenv('ONLYGRASS'):u.log('V6 grass saved')
else:
 for n,rgb,r,metal in [
  ('Kiyicam',(.053,.145,.218),.19,.52),('Bronz',(.121,.137,.107),.42,.74),('Bazalt',(.16,.151,.136),.72,0),('Turkuaz',(.02,.27,.32),.56,0),('Patina',(.164,.286,.18),.8,0),('Fildisi',(.79,.73,.61),.63,0),('Ada',(.073,.178,.12),.75,0),('Zeytin',(.065,.135,.022),.78,0),('Golge',(.028,.072,.016),.8,0),('Mermer',(.64,.63,.58),.49,0)]:
  fresh(n)
  col=node('Constant3Vector',-700,-300,constant=u.LinearColor(*rgb,1))
  if n in ['Bronz','Mermer','Bazalt','Fildisi']:
   mul=node('Multiply',-470,-140)
   link(col,mul,'A');link(sample('brushed_concrete'),mul,'B')
   times=node('Multiply',-255,-120,const_b=3.15);link(mul,times,'A');col=times
   output(sample('brushed_concrete',True),'NORMAL')
  output(col,'BASE_COLOR');finish(r,metal)
 fresh('CocukKumas')
 setp(mat,used_with_skeletal_mesh=True)
 output(node('VertexColor',-400,0),'BASE_COLOR');finish(.73)
 for f in sorted(Path(root,'work/v6/out').glob('Cocuk*.fbx')):
  if os.getenv('CITYONLY'):continue
  ui=setp(u.FbxImportUI(),automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,import_mesh=True,import_materials=False,import_textures=False,import_as_skeletal=True,import_animations=True,create_physics_asset=False)
  setp(ui.skeletal_mesh_import_data,vertex_color_import_option=u.VertexColorImportOption.REPLACE,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
  task=setp(u.AssetImportTask(),filename=str(f),destination_path=folder,automated=True,replace_existing=True,save=True,options=ui,factory=u.FbxFactory())
  tools.import_asset_tasks([task])
  ob=load(folder+'/'+f.stem)
  slots=list(ob.get_editor_property('materials'))
  for slot in slots:slot.set_editor_property('material_interface',mat)
  setp(ob,materials=slots)
  for sub in [ob.get_editor_property('skeleton'),load(folder+'/'+f.stem+'_Anim'),ob]:save(sub)
  u.log('Cocuk '+f.stem+' slots='+str(len(slots)))
 L=u.get_editor_subsystem(u.LevelEditorSubsystem)
 E=u.get_editor_subsystem(u.EditorActorSubsystem)
 def put(asset,label,x=0,y=0,z=0,yaw=0):
  a=E.spawn_actor_from_class(u.StaticMeshActor,u.Vector(x,y,z),u.Rotator(roll=0,pitch=0,yaw=yaw))
  a.set_actor_label('V6_'+label)
  c=a.static_mesh_component
  c.set_static_mesh(load(asset));c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
  if label=='KiyiHat':c.set_cast_shadow(False)
  assert c.static_mesh
 def clean():
  for a in E.get_all_level_actors():
   if a.get_actor_label().startswith('V6_'):E.destroy_actor(a)
 for f in sorted(Path(root,'Source/V6').glob('*.fbx')):
  if f.stem not in ('KiyiHat','CumhuriyetAgaci','BlokGundogdu','BlokBulvar','BlokCumhuriyet','BlokKonak'):continue
  if os.getenv('CITYONLY') and f.stem =='CumhuriyetAgaci':continue
  mesh=fbx(str(f),folder)
  for i,slot in enumerate(mesh.static_materials):
   n=str(slot.material_slot_name)[2:]
   path={'Parke':'/Game/Fab/V4/Arnavut','Cimen':'/Game/V6/Cayir'}.get(n,folder+'/'+n if A.does_asset_exist(folder+'/'+n) else '/Game/Malzeme/M_'+n)
   m=load(path)
   if not m.get_editor_property('used_with_nanite'):
    setp(m,used_with_nanite=True);save(m)
   mesh.set_material(i,m)
  ns=mesh.get_editor_property('nanite_settings')
  setp(ns,enabled=f.stem!='KiyiHat')
  setp(mesh,nanite_settings=ns);save(mesh)
  if f.stem.startswith('Blok'):
   path='/Game/Maps/'+f.stem
   if A.does_asset_exist(path):
    assert L.load_level(path)
    clean()
   else:assert L.new_level(path)
   put(folder+'/'+f.stem,f.stem)
   assert L.save_current_level()
 exec(Path(__file__).with_name('v6slots.py').read_text())
