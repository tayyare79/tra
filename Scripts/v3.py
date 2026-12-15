import unreal as u,os
exec(open(os.path.join(os.path.dirname(__file__),'fbx.py')).read().replace("combine_meshes=True","vertex_color_import_option=u.VertexColorImportOption.REPLACE,combine_meshes=True"))
A=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
folder='/Game/Sokak'
def material(name):
 global mat
 mat=A.load_asset(folder+'/'+name) if A.does_asset_exist(folder+'/'+name) else tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
 M.delete_all_material_expressions(mat)
 setp(mat,two_sided=True,used_with_instanced_static_meshes=True)
 return mat
def node(kind,x,y,**kw):return setp(M.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),x,y),**kw)
def link(a,b,p):assert M.connect_material_expressions(a,'',b,p)
def finish():
 assert A.save_loaded_asset(mat,False)
lamp=material('Aksam')
a=node('Multiply',-220,0,const_b=17000.)
link(node('VertexColor',-500,0),a,'A')
assert M.connect_material_property(a,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
finish()
for name in ['Sirtlar','KorfezEvleri','RihtimIsik']:
 if A.does_asset_exist(folder+'/'+name) and not os.getenv('YENILE'):continue
 mesh=fbx('Source/V3/'+name+'.fbx',folder)
 mesh.set_material(0,lamp if name=='RihtimIsik' else A.load_asset(folder+'/Kumas'))
 A.save_loaded_asset(mesh,False)
# Preserve fabric shading and eye whites. Thresholds are for the four baked palettes.
for far in [False,True]:
 m=material('RenkISM' if far else 'Renk')
 setp(m,used_with_skeletal_mesh=True)
 values={'Col':node('VertexColor',-920,0)}
 for i,k in enumerate(['RedK','GreenK','BlueK','SkinK','HairK']):
  if far:
   v=node('PerInstanceCustomData',-940,200+i*190,data_index=i)
   t=node('VertexInterpolator',-600,200+i*190)
   link(v,t,'')
   values[k]=t
  else:values[k]=node('ScalarParameter',-600,200+i*190,parameter_name=k,default_value=.5)
 code="""
 float3 c=Col.rgb;
 float3 shirt=float3(RedK,GreenK,BlueK);
 if ((c.g>c.r*1.45 && c.g>.045) || (c.r>.27 && c.g<c.r*.23) ||
     (c.r>.45 && c.g>c.r*.61 && c.b<c.g*.81 && c.r<.84))
     return shirt*(.76+.3*max(c.r,max(c.g,c.b)));
 if (c.r>.16 && c.g<c.r*.6 && c.b>c.r*.15)
     return c*SkinK;
 if (c.r<.27 && c.g<c.r*.93 && c.b<c.r*.9)
     return lerp(c,float3(.26,.147,.08),HairK);
 return c;
 """
 h=node('Custom',-240,0,code=code,inputs=[setp(u.CustomInput(),input_name=k) for k in values])
 for k,v in values.items():link(v,h,k)
 assert M.connect_material_property(h,'',u.MaterialProperty.MP_BASE_COLOR)
 assert M.connect_material_property(node('Constant',-200,540,r=.73),'',u.MaterialProperty.MP_ROUGHNESS)
 finish()
