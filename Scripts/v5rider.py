"""Explicitly import the take since a mesh reimport retains its previous animation."""
from pathlib import Path
import unreal as u
exec(Path(__file__).with_name('fbx.py').read_text())
folder='/Game/Fab/V5'
A=u.EditorAssetLibrary
skeleton=A.load_asset(folder+'/KuryeV5_Skeleton')
ui=setp(u.FbxImportUI(),automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_ANIMATION,import_mesh=False,import_as_skeletal=True,import_animations=True,skeleton=skeleton)
setp(ui.anim_sequence_import_data,snap_to_closest_frame_boundary=True)
t=setp(u.AssetImportTask(),filename=str(Path(root,'work/v5/out/KuryeV5.fbx')),destination_path=folder,destination_name='KuryeV5_Anim',automated=True,replace_existing=True,save=True,options=ui,factory=u.FbxFactory())
tools.import_asset_tasks([t])
u.log('SURUCU5 '+str(t.get_objects()))
assert any(a.get_name()=='KuryeV5_Anim' for a in t.get_objects())
