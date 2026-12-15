"""Transfer local motion to the original City Sample skeleton before reducing the joints."""
from pathlib import Path
import unreal as u
exec(Path(__file__).with_name('fbx.py').read_text())
A=u.EditorAssetLibrary
dst='/Game/Fab/V5IK'
base=Path(root,'Content')
def path(pattern):
 return '/Game/'+next(base.glob(pattern+'.uasset')).relative_to(base).as_posix()[:-7]
def create(n,typ,f):
 return A.load_asset(dst+'/'+n) if A.does_asset_exist(dst+'/'+n) else tools.create_asset(n,dst,typ,f())
def rig(n,m,aas=False):
 a=create('IK_'+n,u.IKRigDefinition,u.IKRigDefinitionFactory)
 c=u.IKRigController.get_controller(a)
 assert c.set_skeletal_mesh(m)
 if not c.get_retarget_chains():
  if aas:
   c.set_retarget_root('Hips')
   for k,s,e in [('Spine','Spine','Spine3'),('Neck','Neck','Neck1'),('Head','Head','Head')]+[(side+n,side+i,side+j) for side in ['Left','Right'] for n,i,j in [('Arm','Arm','Hand'),('Leg','UpLeg','Foot'),('Clavicle','Shoulder','Shoulder'),('Toe','ToeBase','ToeBase')]]:
    c.add_retarget_chain(k,s,e,'')
  else:
   c.apply_auto_generated_retarget_definition()
  A.save_loaded_asset(a,False)
 u.log('RIG5 '+n+' '+str(c.get_retarget_root())+' '+str([str(ch.chain_name) for ch in c.get_retarget_chains()]))
 return a
target=A.load_asset(path('CitySampleCrowd/**/m_tal_nrw_body'))
tr=rig('City',target)
def process(n,mesh,clips,aas=False):
 src=A.load_asset(mesh)
 r=rig(n,src,aas)
 ret=create('RT_'+n,u.IKRetargeter,u.IKRetargetFactory)
 c=u.IKRetargeterController.get_controller(ret)
 c.remove_all_ops()
 for side,asset in [(u.RetargetSourceOrTarget.SOURCE,r),(u.RetargetSourceOrTarget.TARGET,tr)]:
  c.set_ik_rig(side,asset)
 c.add_default_ops()
 c.auto_map_chains(u.AutoMapChainType.FUZZY,True)
 c.auto_align_all_bones(u.RetargetSourceOrTarget.TARGET)
 A.save_loaded_asset(ret,False)
 inputs=[A.find_asset_data(p) for p in clips]
 out=u.IKRetargetBatchOperation.duplicate_and_retarget(inputs,src,target,ret,'','','City_','',dst,False,False,True)
 for data in out:
  anim=data.get_asset()
  A.save_loaded_asset(anim,False)
  u.log('DONE5 '+anim.get_path_name())
  t=setp(u.AssetExportTask(),object=anim,filename=str(Path(root,'work/v5/raw',anim.get_name()+'.fbx')),automated=True,prompt=False,replace_identical=True,exporter=u.AnimSequenceExporterFBX(),options=u.FbxExportOption())
  u.Exporter.run_asset_export_task(t)
for pre,m,clips in [('Balance','SKM_Manny_Simple',['A_M_LoseBalance_Fwd_03_IP']),('RamsterZ','SK_Mannequin',['TalkGesture_Dramatic01']),('FreeAnimationsPack','SKM_Manny_Simple',['AS_ComboHands']),('FreeAnimationsPack2','SKM_Manny_Simple',['AS_AS_BenchConversation3']),('Moto','SKM_Manny',['AS_Mount_Left','AS_Idle_Riding','AS_Turn_V1_Left_Loop','AS_Ride_to_Mounted']),('Fab/Animation_-_Getting_Up_01','AnimUE4_GettingUp_DOWN',['AnimUE4_GettingUp_DOWN_Anim']),('Fab/Animation_-_Getting_Up_02','AnimUE4_GettingUp_UP',['AnimUE4_GettingUp_UP_Anim']),('Fab/Lying','lying_on_the_floor_v1',['lying_on_the_floor_v1_Anim'])]:
 if all(Path(root,"work/v5/raw/City_"+k+".fbx").exists() for k in clips):continue
 try:process(pre.split('/')[-1],path(pre+'*/**/'+m),[path(pre+'*/**/'+k) for k in clips],pre=='Fab/Lying')
 except Exception as e:u.log_warning('FAULT5 '+pre+' '+repr(e))
for file in Path(root,'work/v5').glob('*_v1.fbx'):
 mesh=path('Fab/*/'+file.stem)
 anim=dst+'/'+file.stem+'_Anim'
 if not A.does_asset_exist(anim):
  ui=setp(u.FbxImportUI(),automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_ANIMATION,import_mesh=False,import_as_skeletal=True,import_animations=True,skeleton=A.load_asset(mesh).get_editor_property('skeleton'))
  setp(ui.anim_sequence_import_data,snap_to_closest_frame_boundary=True)
  task=setp(u.AssetImportTask(),filename=str(file),destination_path=dst,destination_name=file.stem+'_Anim',automated=True,replace_existing=True,save=True,options=ui,factory=u.FbxFactory())
  tools.import_asset_tasks([task])
 if A.does_asset_exist(anim):process(file.stem,mesh,[anim],True)
