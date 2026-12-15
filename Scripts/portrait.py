import unreal as u,os
exec(open(os.path.join(os.path.dirname(__file__),'fbx.py')).read().replace("combine_meshes=True","vertex_color_import_option=u.VertexColorImportOption.REPLACE,combine_meshes=True"))
A=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
folder='/Game/Fab/KordonRuntime'
base='/Game/Fab/KordonFrey/MHC_Frey_MaterialsExport/Face/'
name='FreyTen'
mat=A.load_asset(folder+'/'+name) if A.does_asset_exist(folder+'/'+name) else tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
M.delete_all_material_expressions(mat)
for j,(n,prop,typ) in enumerate([('Basecolor','BASE_COLOR','COLOR'),('Normal','NORMAL','NORMAL')]):
 tex=A.load_asset(base+'Textures/T_Face_'+n)
 setp(tex,max_texture_size=2048,never_stream=True)
 A.save_loaded_asset(tex,False)
 u.log('PORTRE '+n+' '+str(tex.get_editor_property('srgb'))+' '+str(tex.get_editor_property('compression_settings')))
 if n=='Basecolor' and not tex.get_editor_property('srgb'):typ='LINEAR_COLOR'
 v=setp(M.create_material_expression(mat,u.MaterialExpressionTextureSample,-540,350*j),texture=tex,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+typ))
 if n=='Basecolor':
  mix=setp(M.create_material_expression(mat,u.MaterialExpressionLinearInterpolate,-200,0),const_alpha=.66)
  assert M.connect_material_expressions(v,'',mix,'A')
  assert M.connect_material_expressions(M.create_material_expression(mat,u.MaterialExpressionVertexColor,-540,-240),'',mix,'B')
  v=mix
 assert M.connect_material_property(v,'',getattr(u.MaterialProperty,'MP_'+prop))
A.save_loaded_asset(mat,False)
for name in ['FreyPortre','FreySac','FreyKazak']:
 mesh=fbx('work/v3/'+name+'.fbx',folder)
 for i,a in enumerate(mesh.static_materials):
  key=str(a.material_slot_name)
  if name=='FreyPortre':
   n=int(key.split('FreySlot')[-1].split('_')[0])
   sub={1:'Teeth',3:'Eye_Left',4:'Eye_Right',6:'Eyelashes'}.get(n)
   m=A.load_asset(base+'Materials/MI_Face_'+sub) if sub else mat
  else:m=A.load_asset('/Game/Sokak/Kumas')
  mesh.set_material(i,m)
 A.save_loaded_asset(mesh,False)
