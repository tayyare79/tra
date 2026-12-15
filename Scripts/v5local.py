"""Recover previously downloaded assets from the local FabLibrary. No network writes or downloads."""
from pathlib import Path
import shutil,os
base=Path(os.environ['TMPDIR'])/'FabLibrary'
dst=Path('work/v5')
dst.mkdir(exist_ok=True,parents=True)
for code,pattern,name in [
 ('9df1527e','scooter.glb','scooter.glb'),
 ('11b7cc43','scooter_substanced_extracted','sub'),
 ('8cfad764','es_glb_extracted/es_glb/es.glb','es.glb'),
 ('a34b6ed1','birds.glb','birds.glb'),
 ('f8322e27','a_hard_punch_v1.fbx','a_hard_punch_v1.fbx'),
 ('36f628b5','conversation_while_sit_v1.fbx','conversation_while_sit_v1.fbx'),
 ('e6d0a66a','grass_clumps_qmbr2_ue_raw_extracted',None),
 ('0b787346','tufted_grass_tdcnfcdr_ue_raw_extracted',None),
 ('5848d16a','wild_grass_vczndjqja_ue_raw_extracted',None)]:
 out=dst/(name or pattern)
 if out.exists():continue
 source=next(base.glob(code+'*/'+pattern))
 if source.is_dir():shutil.copytree(source,out)
 else:shutil.copyfile(source,out)
