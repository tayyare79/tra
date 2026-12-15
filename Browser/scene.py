import unreal as u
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
assert L.save_current_level()
u.log('TRA scene OK')
