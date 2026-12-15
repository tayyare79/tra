from pathlib import Path
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
content=root/'Content'
dest=root/'work/v4/raw'
dest.mkdir(parents=True,exist_ok=True)
(dest.parent/'out').mkdir(exist_ok=True)
def export(pattern,alias=None):
 for f in sorted(content.glob(pattern+'.uasset')):
  name=alias or f.stem
  if (dest/(name+'.fbx')).exists() or (dest/(name+'.png')).exists():continue
  path='/Game/'+f.relative_to(content).as_posix()[:-7]
  a=u.load_asset(path)
  if not a:continue
  t=u.AssetExportTask()
  t.object=a
  t.filename=str(dest/(name+'.fbx'))
  t.automated=True
  t.prompt=False
  t.replace_identical=True
  if isinstance(a,u.StaticMesh):t.exporter=u.StaticMeshExporterFBX()
  elif isinstance(a,u.SkeletalMesh):t.exporter=u.SkeletalMeshExporterFBX()
  elif isinstance(a,u.AnimSequence):t.exporter=u.AnimSequenceExporterFBX()
  elif isinstance(a,u.Texture2D):
   t.filename=str(dest/(name+'.png'))
   t.exporter=u.TextureExporterPNG()
  else:continue
  if t.filename.endswith('fbx'):
   t.options=u.FbxExportOption()
   t.options.set_editor_property('level_of_detail',isinstance(a,u.SkeletalMesh) and 'FaceMesh' not in name)
   t.options.set_editor_property('collision',False)
  if hasattr(a,'get_bounds'):u.log('V4 '+name+' '+str(a.get_bounds()))
  u.log('EXPORT4 '+path+' '+str(u.Exporter.run_asset_export_task(t)))
c='CitySampleCrowd/Character/'
for sex,folder,shirt,ids in [('m','Male','crewneck',[2,4]),('f','Female','scoopneck',[3,5])]:
 base=c+folder+'/'
 for item in [shirt,'jeans','body','oxfords','buttonOpen']:
  export(base+'NormalWeight/Meshes/'+sex+'_tal_nrw_'+item)
 for i in ids:
  hero=base+sex+'_00'+str(i)
  export(hero+'/Face/*FaceMesh')
  export(hero+'/Hair/Helmets/Hair*LOD5',sex+str(i)+'hair')
for x in ['Motor_Vespa/Motor','Motorcycle*/**/StaticMeshes/*','Coffee*/Coffee','Tea*/**/StaticMeshes/*','Cafe*/**/StaticMeshes/*','Italian*/SwandwichLOW','Dirty*/white-blanket_fbx','Dirty*/white-blanket','Picnic*/picnic','Lying*/*Anim']:
 export('Fab/'+x)
export('cafe*/Meshes/SM_cafe_stool_1')
export('cafe*/Meshes/SM_cafe_table')
export(c+'Anims/Loco/FTN_Set/FTN_N_Walk_F')
export('CitySampleBuildings/**/SM_PROP_NYA_A_Door_01_N1')
for x in ['*Bench*','Folded*']:export('Fab/Megascans/3D/'+x+'/**/StaticMeshes/*')
export(c+'Shared/Textures/Atlases/FaceColorAtlas')
for x in ['Italian*/*Diffuse*sharp','Coffee*/*BaseColor','Picnic*/food_paint','Picnic*/patterm','Cafe*/**/*BaseColor','Megascans/3D/*Bench*/**/*8k_B','Megascans/3D/Fold*/**/*8K_B']:
 export('Fab/'+x)
export('cafe*/Textures/*BaseColor')
export(c+'Anims/Loco/MTN_N_Walk_F')
