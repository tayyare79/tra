import unreal as u,os
root = os.path.abspath(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
tools=u.AssetToolsHelpers.get_asset_tools()
def setp(a,**kw):
 for k,v in kw.items():a.set_editor_property(k,v)
 return a
def fbx(path,folder):
 ui=setp(u.FbxImportUI(),automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_materials=False,import_textures=False,import_as_skeletal=False)
 setp(ui.static_mesh_import_data,combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,transform_vertex_to_absolute=True,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
 task=setp(u.AssetImportTask(),filename=os.path.join(root,path),destination_path=folder,automated=True,replace_existing=True,save=True,options=ui,factory=u.FbxFactory())
 tools.import_asset_tasks([task])
 mesh=task.get_objects()[0]
 u.log('KORDON_MESH '+mesh.get_name()+' '+str(mesh.get_bounds())+' '+str([str(v.material_slot_name) for v in mesh.static_materials]))
 return mesh
