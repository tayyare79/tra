import unreal as u
c=u.load_asset('/Game/Fab/MetaHuman/MHC_Frey')
s=u.get_editor_subsystem(u.MetaHumanCharacterEditorSubsystem)
assert s.try_add_object_to_edit(c)
try:
 d='/Game/Fab/KordonFrey'
 p=u.MetaHumanGeometryExportParams()
 p.project_path=d
 p.head_skeletal_mesh=True
 p.body_skeletal_mesh=False
 p.full_body_skeletal_mesh=False
 p.overwrite_existing_assets=True
 u.MetaHumanCharacterExportBlueprintLibrary.export_geometry(c,p)
 u.EditorAssetLibrary.save_directory(d,False,True)
 m=u.MetaHumanMaterialsExportParams()
 m.project_path=d
 m.apply_as_overrides=False
 u.MetaHumanCharacterExportBlueprintLibrary.export_materials(c,m)
 u.EditorAssetLibrary.save_directory(d,False,True)
finally:
 s.remove_object_to_edit(c)
