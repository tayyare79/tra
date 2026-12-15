import unreal as u
A=u.EditorAssetLibrary
folder='/Game/Fab/KordonRuntime'
factory=u.DataAssetFactory()
factory.set_editor_property('data_asset_class',u.load_class(None,'/Script/Kordon.KordonAssets'))
data=A.load_asset(folder+'/Fleet') if A.does_asset_exist(folder+'/Fleet') else u.AssetToolsHelpers.get_asset_tools().create_asset('Fleet',folder,u.load_class(None,'/Script/Kordon.KordonAssets'),factory)
parts=[]
for n,glass in [(1,23),(2,6),(5,0),(6,2)]:
 t='Van' if n==1 else 'Car'
 base=f'/Game/CitySampleVehicles/vehicle{n:02}_{t}/'
 code=f'veh{t}_vehicle{n:02}'
 for path in ['Mesh/SM_'+code+'_No_Wheel','Mesh/SM_All_Trans_'+code,
              *['Mesh/SM_Wheel_'+x+'_'+code for x in ['Front_L','Front_R','Rear_L','Rear_R']],
              'Mesh/SM_'+code+'_LOD',f'Material/MI_{code}_{glass}_Fractured']:
  obj=u.load_asset(base+path)
  assert obj,path
  parts.append(obj)
data.set_editor_property('parts',parts)
assert A.save_loaded_asset(data,False)
