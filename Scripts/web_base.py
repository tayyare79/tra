import unreal as u,os,json,math
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
E=u.get_editor_subsystem(u.EditorActorSubsystem)
A=u.EditorAssetLibrary
info=json.load(open(os.path.join(u.Paths.project_dir(),'Source','Kordon.json')))
def spawn(typ,label,pos=(0,0,0),yaw=0,pitch=0):
 a=E.spawn_actor_from_class(typ,u.Vector(*pos),u.Rotator(roll=0,pitch=pitch,yaw=yaw))
 assert a,label
 a.set_actor_label(label)
 return a
def setp(a,**kw):
 for k,v in kw.items():a.set_editor_property(k,v)
path='/Game/Maps/KordonWeb'
if A.does_asset_exist(path):
 assert L.load_level(path)
 for a in E.get_all_level_actors():
  if a.get_actor_label().startswith('IZ_'):E.destroy_actor(a)
else:assert L.new_level(path)
for n in info['meshes']:
 if n in ['KarsiyakaUfuk','TenteKafe','IskeleVapur','Palmiyeler','Araclar','CimDetay']:continue
 mesh=A.load_asset('/Game/Modeller/'+n)
 assert mesh,n
 if n=='IzmirKorfezi':
  mesh.set_material(0,A.load_asset('/Game/Malzeme/M_Deniz'))
  assert A.save_loaded_asset(mesh,False)
 a=spawn(u.StaticMeshActor,'IZ_'+n)
 a.static_mesh_component.set_static_mesh(mesh)
 a.static_mesh_component.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 if n in ('KordonZemin','IzmirKorfezi'):a.static_mesh_component.set_cast_shadow(False)
dome=spawn(u.StaticMeshActor,'IZ_WebSky',(0,-8500,0))
dc=dome.static_mesh_component
dc.set_static_mesh(u.load_object(None,'/Engine/EngineSky/SM_SkySphere.SM_SkySphere'))
dc.set_material(0,u.load_object(None,'/Engine/EngineSky/M_SimpleSkyDome.M_SimpleSkyDome'))
assert dc.static_mesh and dc.get_material(0).get_name()=='M_SimpleSkyDome'
dc.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
dc.set_cast_shadow(False)
dome.set_actor_scale3d(u.Vector(4000,4000,4000))
cam=info['camera'];x,y,z=cam['loc'];az,el=cam['sun']
a=spawn(u.CameraActor,'IZ_Kamera',(100*x,-100*y,100*z),cam['yaw']-90,cam['pitch'])
setp(a.camera_component,constrain_aspect_ratio=False,field_of_view=math.degrees(2*math.atan(math.tan(math.radians(cam['vfov']/2))*cam['aspect'])))
sun=spawn(u.DirectionalLight,'IZ_Gunes',(0,0,1500),151,-12)
c=sun.get_component_by_class(u.DirectionalLightComponent)
c.set_mobility(u.ComponentMobility.MOVABLE)
setp(c,intensity=44000.,use_temperature=True,temperature=4900.,atmosphere_sun_light=True,light_source_angle=1.45,dynamic_shadow_distance_movable_light=4700.,dynamic_shadow_cascades=2)
spawn(u.SkyAtmosphere,'IZ_Atmosfer')
fog=spawn(u.ExponentialHeightFog,'IZ_Pus',(0,0,-100))
setp(fog.get_component_by_class(u.ExponentialHeightFogComponent),fog_density=.012,fog_height_falloff=.18,enable_volumetric_fog=False,start_distance=2650.)
sky=spawn(u.SkyLight,'IZ_Gok',(0,0,700))
sc=sky.get_component_by_class(u.SkyLightComponent);sc.set_mobility(u.ComponentMobility.MOVABLE)
setp(sc,real_time_capture=False,intensity=1.75)
assert L.save_current_level()
assert L.load_level(path)
u.log('KORDON WEB OK '+str(len(E.get_all_level_actors())))
