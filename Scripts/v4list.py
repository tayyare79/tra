import unreal as u
A=u.EditorAssetLibrary
folder='/Game/Fab/V4'
tools=u.AssetToolsHelpers.get_asset_tools()
def load(n):
 a=A.load_asset(n)
 assert a,n
 return a
def save(a):assert A.save_loaded_asset(a,False)
# Only these legacy runtime references and their dependencies are needed.
factory=u.DataAssetFactory()
cl=u.load_class(None,'/Script/Kordon.KordonAssets')
factory.set_editor_property('data_asset_class',cl)
data=load(folder+'/Liste') if A.does_asset_exist(folder+'/Liste') else tools.create_asset('Liste',folder,cl,factory)
parts=[load('/Game/Fab/KordonRuntime/'+x) for x in ['Fleet','FreyPortre','FreySac']]
parts.extend(load('/Game/Sokak/'+x) for x in 'Cicek Cop GC_Koli GC_Saksi IskeleYeni KiyiDetay Koli Konak KordonTente KorfezEvleri Kumas OtoLake Palmiye RihtimIsik Saksi Semsiye Sirtlar Skuter Telefon Yali'.split())
data.set_editor_property('parts',parts);save(data)
