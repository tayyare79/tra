import unreal as u,os,glob
from pathlib import Path
exec(Path(__file__).with_name('fbx.py').read_text().replace("combine_meshes=True","vertex_color_import_option=u.VertexColorImportOption.REPLACE,combine_meshes=True"))
A=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
folder='/Game/Fab/V4'
def load(n):
 a=A.load_asset(n)
 assert a,n
 return a
def save(a):assert A.save_loaded_asset(a,False)
def material(name):
 global mat
 mat=load(folder+'/'+name) if A.does_asset_exist(folder+'/'+name) else tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
 M.delete_all_material_expressions(mat)
 return mat
def node(kind,x,y,**kw):return setp(M.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),x,y),**kw)
def link(a,b,p='',out=''):assert M.connect_material_expressions(a,out,b,p)
def output(a,p,out=''):assert M.connect_material_property(a,out,getattr(u.MaterialProperty,'MP_'+p))
for far in [False,True]:
 m=material('Uzak' if far else 'Yakin')
 setp(m,used_with_skeletal_mesh=True,used_with_instanced_static_meshes=True,two_sided=True)
 values={'Col':node('VertexColor',-920,0)}
 for i,k in enumerate(['RedK','GreenK','BlueK','SkinK','HairK']):
  if far:
   v=node('PerInstanceCustomData',-940,200+i*190,data_index=i)
   t=node('VertexInterpolator',-600,200+i*190)
   link(v,t);values[k]=t
  else:values[k]=node('ScalarParameter',-600,200+i*190,parameter_name=k,default_value=.5)
 code="""
 float3 c=Col.rgb;
 if (c.g>c.r*4 && c.g>.18)
     return float3(RedK,GreenK,BlueK)*(.35+1.2*c.g);
 if (c.r>.095 && c.g<c.r*.78 && c.b<c.r*.72)
     return c*(.4+.65*SkinK);
 if (c.r<.13 && c.g<c.r*.92 && c.b<c.r*.87)
     return c*(.5+HairK*2.);
 return c;
 """
 h=node('Custom',-240,0,code=code,inputs=[setp(u.CustomInput(),input_name=k) for k in values])
 for k,v in values.items():link(v,h,k)
 output(h,'BASE_COLOR');output(node('Constant',-180,540,r=.66),'ROUGHNESS')
 save(m)
for f in sorted(glob.glob(root+'/work/v4/out/*.fbx')):
 name=Path(f).stem
 if A.does_asset_exist(folder+'/'+name) and name not in os.getenv('REBUILD','').split(','):continue
 if name.startswith(('Yaya','KuryeV4')):
  ui=setp(u.FbxImportUI(),automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,import_mesh=True,import_materials=False,import_textures=False,import_as_skeletal=True,import_animations=True,create_physics_asset=name.startswith('Yaya'))
  setp(ui.skeletal_mesh_import_data,vertex_color_import_option=u.VertexColorImportOption.REPLACE,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
  task=setp(u.AssetImportTask(),filename=f,destination_path=folder,automated=True,replace_existing=True,save=True,options=ui,factory=u.FbxFactory())
  tools.import_asset_tasks([task])
  ob=load(folder+'/'+name)
  slots=ob.get_editor_property('materials')
  for slot in slots:slot.set_editor_property('material_interface',load(folder+'/Yakin' if name.startswith('Yaya') else '/Game/Sokak/Kumas'))
  setp(ob,materials=slots)
  for sub in [ob.get_editor_property("skeleton"),ob.get_editor_property("physics_asset"),load(folder+"/"+name+"_Anim"),ob]:
   if sub:save(sub)
  u.log('RIG4 '+name+' '+str(ob.get_bounds()))
 else:
  mesh=fbx(f,folder)
  mesh.set_material(0,load('/Game/Sokak/Boya' if name in ['Vespa','Dograma','Cay','Su','Kahve'] else '/Game/Sokak/Kumas'))
  save(mesh)
# Dedicated 2K versions, preserving the source scans and the other map.
for name,code,tile in [('Arnavut','thxqebsaw',.59),('Kaldirim','sbeuj',.92)]:
 if A.does_asset_exist(folder+'/'+name) and not os.getenv('GROUND'):continue
 material(name)
 uv=node('TextureCoordinate',-940,-120,u_tiling=tile,v_tiling=tile)
 for j,suffix in enumerate(['B','N','ORM']):
  src=next(Path(root,'Content/Fab/Megascans').rglob('T_'+code+'_8K_'+suffix+'.uasset'))
  path=folder+'/'+code+'_'+suffix
  tex=load(path) if A.does_asset_exist(path) else A.duplicate_asset('/Game/'+src.relative_to(Path(root,'Content')).as_posix()[:-7],path)
  setp(tex,max_texture_size=2048,virtual_texture_streaming=False)
  save(tex)
  typ='NORMAL' if j==1 else 'COLOR' if tex.get_editor_property('srgb') else 'MASKS' if 'MASKS' in str(tex.get_editor_property('compression_settings')) else 'LINEAR_COLOR'
  u.log('TEX4 '+path+' '+str(tex.get_editor_property('compression_settings'))+' '+typ)
  v=node('TextureSample',-630,-350+j*340,texture=tex,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+typ));link(uv,v,'UVs')
  if j==0:
   mul=node('Multiply',-330,-310,const_b=1.05 if name=='Arnavut' else 1.38);link(v,mul,'A');output(mul,'BASE_COLOR')
  elif j==1:output(v,'NORMAL')
  else:output(v,'ROUGHNESS','G');output(v,'AMBIENT_OCCLUSION','R')
 save(mat)
exec(Path(__file__).with_name('v4list.py').read_text())
