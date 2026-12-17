import os
import unreal as u
profile=os.environ.get("TRA_VERSION","t38")
if profile not in ("t38","t38-anitli"):
 raise ValueError(profile)
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
E=u.get_editor_subsystem(u.EditorActorSubsystem)
A=u.EditorAssetLibrary
assert L.load_level('/Game/Maps/KordonWeb')
for a in E.get_all_level_actors():
 if a.get_actor_label().startswith('WEB_'):E.destroy_actor(a)
def place(asset,x=0,y=0,z=0,yaw=0):
 a=E.spawn_actor_from_class(u.StaticMeshActor,u.Vector(x,y,z),u.Rotator(roll=0,pitch=0,yaw=yaw))
 a.set_actor_label('WEB_'+asset.split('/')[-1])
 a.set_editor_property('can_be_damaged',False)
 c=a.static_mesh_component
 c.set_static_mesh(A.load_asset('/Game/'+asset))
 c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 if asset=='V6/KiyiHat':c.set_cast_shadow(False)
 assert c.static_mesh
place('V6/CumhuriyetAgaci')
place('V6/KiyiHat')
place('Modeller/SaatKulesi',650,-61000,15,30.4)
place('Sokak/Yali',-1500,-60150,11,180)
place('Sokak/Konak',9150,-62300,-6)
# The Wasm renderer uses the fallback mesh. One error budget over an
# entire neighbourhood collapses window frames, canopies and street trees.
for district in ('Gundogdu','Cumhuriyet','Bulvar','Konak'):
 mesh=A.load_asset('/Game/V6/Blok'+district)
 settings=mesh.get_editor_property('nanite_settings')
 u.log('TRA before '+district+' '+str(settings)+' vertices='+str(mesh.get_num_vertices(0)))
 settings.set_editor_property('fallback_target',u.NaniteFallbackTarget.RELATIVE_ERROR)
 settings.set_editor_property('fallback_relative_error',0.035)
 mesh.set_editor_property('nanite_settings',settings)
 assert A.save_loaded_asset(mesh,False)
 u.log('TRA after '+district+' vertices='+str(mesh.get_num_vertices(0)))

# All five private assets are local. The base already uses world coordinates.
parts=['V6/AtliAnit','Anit/Suvari','Anit/R_front','Anit/R_sag','Anit/R_sol']
present=[A.does_asset_exist('/Game/'+part) for part in parts]
if any(present) and not all(present):
 raise RuntimeError('Incomplete monument assets')
if profile=='t38-anitli':
 if not all(present):
  raise RuntimeError('Local review requires all five pieces')
 for part in parts:
  base=part==parts[0]
  mesh=A.load_asset('/Game/'+part)
  # WebGPU draws LOD 0. Preserve the lettering, prioritize the face and
  # reins, and give each relief its own share of the web download budget.
  settings=mesh.get_editor_property('nanite_settings')
  source=mesh.get_num_nanite_triangles()
  before=mesh.get_num_triangles(0)
  ratio=1.0 if base else (0.42 if part=='Anit/Suvari' else 0.24)
  settings.set_editor_property('fallback_target',u.NaniteFallbackTarget.PERCENT_TRIANGLES)
  settings.set_editor_property('fallback_percent_triangles',ratio)
  mesh.set_editor_property('nanite_settings',settings)
  assert A.save_loaded_asset(mesh,False)
  u.log(f'TRA triangles {part} source={source} before={before} fallback={mesh.get_num_triangles(0)} target={ratio}')
  u.log('TRA monument '+part+' '+str(mesh.get_bounds())+' vertices='+str(mesh.get_num_vertices(0)))
  if base:
   place(part)
  else:
   place(part,1200,-40900,9)
labels=[a.get_actor_label() for a in E.get_all_level_actors()]
for part in parts:
 assert labels.count('WEB_'+part.split('/')[-1])==int(profile=='t38-anitli')
assert labels.count('WEB_CumhuriyetAgaci')==1
assert L.save_current_level()
u.log('TRA scene OK '+profile)
