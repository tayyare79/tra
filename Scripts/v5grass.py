from pathlib import Path
import unreal as u
exec(Path(__file__).with_name('v4.py').read_text().split('for far in')[0].replace('/Game/Fab/V4','/Game/Fab/V5'))
if not A.does_asset_exist(folder+'/CimYaprak'):
 m=material('CimYaprak')
 setp(m,used_with_instanced_static_meshes=True,used_with_nanite=True,two_sided=True)
 output(node('VertexColor',-300,0),'BASE_COLOR')
 output(node('Constant',-300,250,r=.81),'ROUGHNESS')
 save(m)
m=load(folder+'/CimYaprak')
for j in range(3):
 mesh=load(folder+'/Ot'+str(j))
 mesh.set_material(0,m)
 save(mesh)
