# Blender export. Share the actual source geometry of the parked cars and palms.
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]
sys.argv=['blender','--','Street','skip','16','1']
exec((R/'Scripts/scene.py').read_text().split("if name=='Saat':")[0])
folder=S/'Sokak'
def save(ob):
 bpy.ops.object.select_all(action='DESELECT')
 ob.select_set(True);bpy.context.view_layer.objects.active=ob
 bpy.ops.export_scene.fbx(filepath=str(folder/(ob.name+'.fbx')),use_selection=True,bake_anim=False,mesh_smooth_type='FACE',path_mode='STRIP',use_triangles=True,colors_type='SRGB')
def paint(mesh,colors):
 layer=mesh.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
 layer.data.foreach_set('color',np.array([(*c,1) for c in colors],dtype=np.float32).ravel())
 mesh.color_attributes.active_color=layer
 mesh.color_attributes.render_color_index=0
meshMat=mat('Yasam','ffffff')
for file in sorted((R/'work/geo').glob('*.json')):
 d=json.loads(file.read_text())
 mesh=bpy.data.meshes.new(file.stem)
 mesh.from_pydata([p[:3] for p in d['v']],[],np.array(d['i']).reshape(-1,3).tolist())
 mesh.materials.append(meshMat)
 mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
 paint(mesh,[p[3:] for p in d['v']]);mesh.update()
 ob=bpy.data.objects.new(file.stem,mesh);scene.collection.objects.link(ob);save(ob)
exec((R/'Scripts/palm.py').read_text())
exec((R/'Scripts/cars.py').read_text().split('car(5.7,')[0])
def bake(name):
 cols=[None]*len(B.v)
 for f,k in zip(B.f,B.ks):
  for i in f:cols[i]=defs['M_'+k]['color']
 B.ks=['Yasam']*len(B.ks)
 flush(name)
 ob=objects[-1]
 paint(ob.data,cols);save(ob)
palm(0,0,9,True);bake('Palmiye')
for c in ['Taksi','Denim','Inci','Visne']:
 car(0,0,c,pi)
 bake('Oto'+c)
car(0,0,'Inci',pi,True)
bake('Minibus')
