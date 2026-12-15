import unreal as u
A=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
folder='/Game/Sokak'
name='OtoLake'
mat=A.load_asset(folder+'/'+name) if A.does_asset_exist(folder+'/'+name) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,folder,u.Material,u.MaterialFactoryNew())
M.delete_all_material_expressions(mat)
mat.set_editor_property('used_with_nanite',True)
v=M.create_material_expression(mat,u.MaterialExpressionVectorParameter,-430,-200)
v.set_editor_property('parameter_name','BaseColor')
v.set_editor_property('default_value',u.LinearColor(.1,.16,.22,1))
assert M.connect_material_property(v,'',u.MaterialProperty.MP_BASE_COLOR)
for j,(p,f) in enumerate([('ROUGHNESS',.238),('METALLIC',.38),('SPECULAR',.62)]):
 c=M.create_material_expression(mat,u.MaterialExpressionConstant,-300,150*j)
 c.set_editor_property('r',f)
 assert M.connect_material_property(c,'',getattr(u.MaterialProperty,'MP_'+p))
assert A.save_loaded_asset(mat,False)
