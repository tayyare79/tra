import unreal as u,os,glob
exec(open(os.path.join(os.path.dirname(__file__),'fbx.py')).read().replace("combine_meshes=True","vertex_color_import_option=u.VertexColorImportOption.REPLACE,combine_meshes=True"))
A=u.EditorAssetLibrary
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
E=u.get_editor_subsystem(u.EditorActorSubsystem)
M=u.MaterialEditingLibrary
folder='/Game/Sokak'
for name,rough,metal in [('Kumas',.74,0.),('Boya',.32,.24)]:
 path=folder+'/'+name
 if A.does_asset_exist(path):continue
 mat=A.load_asset(path) if A.does_asset_exist(path) else tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
 M.delete_all_material_expressions(mat)
 setp(mat,two_sided=True,used_with_instanced_static_meshes=True)
 tint=M.create_material_expression(mat,u.MaterialExpressionVertexColor,-360,-80)
 assert M.connect_material_property(tint,'',u.MaterialProperty.MP_BASE_COLOR)
 for val,p,y in [(rough,u.MaterialProperty.MP_ROUGHNESS,250),(metal,u.MaterialProperty.MP_METALLIC,410)]:
  assert M.connect_material_property(setp(M.create_material_expression(mat,u.MaterialExpressionConstant,-330,y),r=val),'',p)
 A.save_loaded_asset(mat,False)
for f in sorted(glob.glob(root+'/Source/Sokak/*.fbx')):
 name=os.path.basename(f)[:-4]
 if A.does_asset_exist(folder+'/'+name) and not os.getenv('REIMPORT'):continue
 mesh=fbx(f,folder)
 mesh.set_material(0,A.load_asset(folder+('/Boya' if name.startswith(('Kurye','Oto','Minibus')) else '/Kumas')))
 A.save_loaded_asset(mesh,False)
# Cook the Nanite shader permutations explicitly, including shared materials.
for path in A.list_assets('/Game/Modeller'):
 mesh=A.load_asset(path)
 if not mesh.get_editor_property('nanite_settings').get_editor_property('enabled'):continue
 for slot in mesh.static_materials:
  m=slot.material_interface
  if not m or not m.get_path_name().startswith('/Game/'):continue
  setp(m,used_with_nanite=True)
  A.save_loaded_asset(m,False)
for name in ['Kordon','Saat']:
 assert L.load_level('/Game/Maps/'+name)
 actors={a.get_actor_label()[3:]:a for a in E.get_all_level_actors() if a.get_actor_label().startswith('IZ_')}
 setp(actors['Kamera'],auto_activate_for_player=u.AutoReceiveInput.DISABLED)
 sun=actors['Gunes']
 sun.set_actor_rotation(u.Rotator(roll=0,pitch=-12 if name=='Kordon' else -16,yaw=151 if name=='Kordon' else -164),False)
 c=sun.get_component_by_class(u.DirectionalLightComponent)
 setp(c,intensity=44000.,light_source_angle=1.45,cast_cloud_shadows=False,use_temperature=True,temperature=4900.)
 setp(actors['Pus'].get_component_by_class(u.ExponentialHeightFogComponent),fog_density=.012,start_distance=2650.)
 setp(actors['Gok'].get_component_by_class(u.SkyLightComponent),intensity=1.75,real_time_capture=False)
 for a in actors.values():
  if isinstance(a,u.StaticMeshActor):
   a.static_mesh_component.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
   if a.get_actor_label()[3:] in ['IzmirKorfezi','KarsiyakaUfuk','KordonZemin','KonakMeydan','MeydanCevre','CimDetay']:
    a.static_mesh_component.set_cast_shadow(False)
 assert L.save_current_level()
 u.log('STREET SAVED '+name)
