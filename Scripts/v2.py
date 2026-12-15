import unreal as u,os,glob
exec(open(os.path.join(os.path.dirname(__file__),'fbx.py')).read().replace("combine_meshes=True","vertex_color_import_option=u.VertexColorImportOption.REPLACE,combine_meshes=True"))
A=u.EditorAssetLibrary
folder='/Game/Sokak'
mat=A.load_asset(folder+'/Kumas')
setp(mat,used_with_skeletal_mesh=True,used_with_geometry_collections=True)
A.save_loaded_asset(mat,False)
for f in sorted(glob.glob(root+'/Source/V2/*.fbx')):
 name=os.path.basename(f)[:-4]
 if A.does_asset_exist(folder+'/'+name) and not os.getenv('YENILE'):continue
 if name.startswith('Insan'):
  ui=setp(u.FbxImportUI(),automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,import_mesh=True,import_materials=False,import_textures=False,import_as_skeletal=True,import_animations=True,create_physics_asset=True)
  setp(ui.skeletal_mesh_import_data,vertex_color_import_option=u.VertexColorImportOption.REPLACE,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
  task=setp(u.AssetImportTask(),filename=f,destination_path=folder,automated=True,replace_existing=True,save=True,options=ui,factory=u.FbxFactory())
  tools.import_asset_tasks([task])
  for ob in task.get_objects():
   u.log('V2 '+ob.get_path_name())
   if isinstance(ob,u.SkeletalMesh):
    slots=ob.get_editor_property('materials')
    for slot in slots:slot.material_interface=mat
    setp(ob,materials=slots)
    for sub in [ob.get_editor_property("skeleton"),ob.get_editor_property("physics_asset"),u.load_object(None,folder+"/"+name+"_Anim."+name+"_Anim")]:
     if sub:
      u.log("SUB "+sub.get_path_name())
      A.save_loaded_asset(sub,False)
    A.save_loaded_asset(ob,False)
    u.EditorLoadingAndSavingUtils.save_dirty_packages(False,True)
 else:
  mesh=fbx(f,folder)
  mesh.set_material(0,A.load_asset(folder+"/Boya") if name in ["Sasi","Surucu"] else mat)
  A.save_loaded_asset(mesh,False)
