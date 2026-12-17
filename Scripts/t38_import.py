"""F2 kütleleri ve kıyı değişiklikleri. Tüm eski varlıkları ilk aktarımdan önce yedekle."""
import unreal as u,os,shutil
from pathlib import Path
exec(Path(__file__).with_name('v4.py').read_text().split('for far in')[0].replace('/Game/Fab/V4','/Game/Genis'))
out=Path(root,'work/t38-f2')
for part in os.getenv('T38','kiyi simge').split():
 for f in sorted((out/part).glob('*.fbx')):
  n=f.stem
  target='Sokak' if n=='IskeleYeni' else 'Genis' if part=='simge' else 'Sokak' if n=='KordonTente' else 'V6' if n=='BlokGundogdu' else 'Modeller'
  asset=Path(root,'Content',target,n+'.uasset')
  backup=out/'yedek'/target/asset.name
  if target!='Genis' and not backup.exists():
   backup.parent.mkdir(parents=True,exist_ok=True)
   shutil.copy2(asset,backup)
  mesh=fbx(str(f),'/Game/'+target)
  for i,slot in enumerate(mesh.static_materials):
   name=str(slot.material_slot_name)
   v6='/Game/V6/'+name[2:]
   path='/Game/Sokak/Kumas' if target in ['Genis','Sokak'] else v6 if target=='V6' and A.does_asset_exist(v6) else '/Game/Malzeme/'+name
   mesh.set_material(i,load(path))
  ns=mesh.get_editor_property('nanite_settings')
  setp(ns,enabled=target in ('V6','Modeller') and n!='Babalar',fallback_relative_error=.035 if target=='V6' else .25)
  setp(mesh,nanite_settings=ns);save(mesh)
  u.log('F2 OK '+n+' '+str(mesh.get_num_triangles(0)))
