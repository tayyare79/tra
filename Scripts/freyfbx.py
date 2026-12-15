import unreal as u,os
m=u.load_asset('/Game/Fab/KordonFrey/MHC_Frey_Head')
u.log('FREY '+str(m.get_bounds())+' '+str([str(a.material_slot_name) for a in m.materials]))
t=u.AssetExportTask()
t.object=m
t.filename=os.path.abspath(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())+'/work/v3/head.fbx')
t.automated=True
t.prompt=False
t.replace_identical=True
t.exporter=u.SkeletalMeshExporterFBX()
t.options=u.FbxExportOption()
t.options.set_editor_property('level_of_detail',False)
assert u.Exporter.run_asset_export_task(t)
t=u.AssetExportTask()
t.object=u.load_asset('/Game/Fab/KordonFrey/MHC_Frey_MaterialsExport/Face/Textures/T_Face_Basecolor')
t.filename=u.Paths.convert_relative_path_to_full(u.Paths.project_dir())+'/work/v3/skin.png'
t.automated=True
t.prompt=False
t.replace_identical=True
t.exporter=u.TextureExporterPNG()
assert u.Exporter.run_asset_export_task(t)
