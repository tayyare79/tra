import unreal as u,json,os,math
exec(open(os.path.join(os.path.dirname(__file__),'fbx.py')).read())
A=u.EditorAssetLibrary
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
E=u.get_editor_subsystem(u.EditorActorSubsystem)
M=u.MaterialEditingLibrary
def log(x):u.log('KORDON '+str(x))
def configure(a,**kw):
 for k,v in kw.items():
  try:a.set_editor_property(k,v)
  except Exception as e:log(str(e))
def spawn(typ,label,pos=(0,0,0),yaw=0,pitch=0):
 a=E.spawn_actor_from_class(typ,u.Vector(*pos),u.Rotator(roll=0,pitch=pitch,yaw=yaw))
 assert a,label
 a.set_actor_label(label)
 return a
cache={}
def texture(stem,t):
 label=stem+'_'+t
 if label in cache:return cache[label]
 task=setp(u.AssetImportTask(),filename=os.path.join(root,'Source','Textures',label+('.png' if stem=='wave' else '.jpg')),destination_path='/Game/PBR',automated=True,replace_existing=True,save=True,factory=u.TextureFactory())
 tools.import_asset_tasks([task])
 ob=task.get_objects()[0]
 if t=='n':setp(ob,compression_settings=u.TextureCompressionSettings.TC_NORMALMAP,srgb=False,flip_green_channel=True)
 if t=='r':setp(ob,compression_settings=u.TextureCompressionSettings.TC_MASKS,srgb=False)
 A.save_loaded_asset(ob,False)
 cache[label]=ob
 return ob
def material(key,d):
 if key in cache:return cache[key]
 path='/Game/Malzeme/'+key
 if A.does_asset_exist(path):
  mat=A.load_asset(path);M.delete_all_material_expressions(mat)
 else:mat=tools.create_asset(key,'/Game/Malzeme',u.Material,u.MaterialFactoryNew())
 def node(cls,x,y,**kw):return setp(M.create_material_expression(mat,cls,x,y),**kw)
 def output(n,p):assert M.connect_material_property(n,'',getattr(u.MaterialProperty,'MP_'+p)),p
 def join(a,b,p):assert M.connect_material_expressions(a,'',b,p),p
 c=node(u.MaterialExpressionConstant3Vector,-820,-340,constant=u.LinearColor(*d['color'],1))
 tex=d['tex']
 if tex:
  def sample(t,y):
   st=dict(n='NORMAL',r='MASKS',d='COLOR')[t]
   return node(u.MaterialExpressionTextureSample,-820,y,texture=texture(tex,t),sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+st))
  if tex!='wave':
   mult=node(u.MaterialExpressionMultiply,-310,-240)
   join(c,mult,'A');join(sample('d',-170),mult,'B');c=mult
   output(sample('r',135),'ROUGHNESS')
  output(sample('n',455),'NORMAL')
 if not tex or tex=='wave':output(node(u.MaterialExpressionConstant,-320,125,r=d['rough']),'ROUGHNESS')
 output(c,'BASE_COLOR');output(node(u.MaterialExpressionConstant,-320,10,r=d['metal']),'METALLIC')
 if key.startswith(('M_Dal','M_Cim','M_Kirmizi','M_Gemi')) or key in ['M_Cimen','M_Parke','M_ParkCebi','M_Tas','M_Bisiklet','M_Beton']:setp(mat,two_sided=True)
 # The graph compiles on first Metal load.
 A.save_loaded_asset(mat,False);cache[key]=mat
 return mat
def setup(name):
 info=json.load(open(os.path.join(root,'Source',name+'.json')))
 path='/Game/Maps/'+name
 if A.does_asset_exist(path):
  assert L.load_level(path)
  for ob in E.get_all_level_actors():
   if ob.get_actor_label().startswith('IZ_'):E.destroy_actor(ob)
 else:assert L.new_level(path)
 for key,d in info['materials'].items():material(key,d)
 for label in info['meshes']:
  if label=='Araclar':continue
  mesh=fbx('Source/Models/'+label+'.fbx','/Game/Modeller')
  slots=list(mesh.static_materials)
  for i,slot in enumerate(slots):
   k=str(slot.material_slot_name)
   m=cache[k]
   slot.set_editor_property("material_interface",m)
  mesh.set_editor_property("static_materials",slots)
  if label in ['Cephe6','Cephe20','Cephe13','CepheSon','SaatKulesi','Palmiyeler','OSMYapilar','TenteKafe','Araclar','MeydanPalmiye']:
   ns=mesh.get_editor_property('nanite_settings');ns.set_editor_property('enabled',True);mesh.set_editor_property('nanite_settings',ns)
  A.save_loaded_asset(mesh,False)
  a=spawn(u.StaticMeshActor,'IZ_'+label)
  a.static_mesh_component.set_static_mesh(mesh)
  assert a.static_mesh_component.static_mesh
 cam=info['camera'];x,y,z=cam['loc'];az,el=cam['sun']
 a=spawn(u.CameraActor,'IZ_Kamera',(100*x,-100*y,100*z),cam['yaw']-90,cam['pitch'])
 fov=math.degrees(2*math.atan(math.tan(math.radians(cam['vfov']/2))*cam['aspect']))
 setp(a.camera_component,aspect_ratio=cam['aspect'],constrain_aspect_ratio=True,field_of_view=fov)
 configure(a,auto_activate_for_player=u.AutoReceiveInput.PLAYER0)
 sun=spawn(u.DirectionalLight,'IZ_Gunes',(0,0,1500),90+az,-el)
 c=sun.get_component_by_class(u.DirectionalLightComponent)
 c.set_mobility(u.ComponentMobility.MOVABLE)
 configure(c,intensity=85000.,atmosphere_sun_light=True,light_source_angle=1.1,cast_cloud_shadows=True,cloud_shadow_strength=.32)
 spawn(u.SkyAtmosphere,'IZ_Atmosfer')
 fog=spawn(u.ExponentialHeightFog,'IZ_Pus',(0,0,-100))
 configure(fog.get_component_by_class(u.ExponentialHeightFogComponent),fog_density=.009,fog_height_falloff=.18,enable_volumetric_fog=True,start_distance=1800.)
 sky=spawn(u.SkyLight,'IZ_Gok',(0,0,700))
 sc=sky.get_component_by_class(u.SkyLightComponent);sc.set_mobility(u.ComponentMobility.MOVABLE)
 configure(sc,real_time_capture=True,intensity=1.2)
 cloud=spawn(u.VolumetricCloud,'IZ_Bulut',(0,0,500))
 configure(cloud.get_component_by_class(u.VolumetricCloudComponent),material=A.load_asset('/Engine/EngineSky/VolumetricClouds/m_SimpleVolumetricCloud_Inst'))
 assert L.save_current_level()
 log('SAVED '+name)
for scene in os.getenv('MAPS','Saat Kordon').split():setup(scene)
