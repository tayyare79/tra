"""Run under Unreal Python. The two cooks use separate asset roots."""
import os
from pathlib import Path
import unreal as u

web = os.getenv('T49_TARGET') == 'web'
folder = '/Game/Genis/'+('T49Web' if web else 'T49')
root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'work/t49'/('web' if web else 'mac')
assets = u.EditorAssetLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
lib = u.MaterialEditingLibrary

def texture(name,kind):
    task = u.AssetImportTask()
    for key,value in dict(filename=str(root/(name+'.png')),destination_path=folder,destination_name=name,
                          automated=True,replace_existing=True,save=True,factory=u.TextureFactory()).items():
        task.set_editor_property(key,value)
    tools.import_asset_tasks([task])
    t=assets.load_asset(folder+'/'+name)
    assert t, name
    t.set_editor_property('compression_settings',getattr(u.TextureCompressionSettings,'TC_'+kind))
    t.set_editor_property('srgb',kind=='DEFAULT')
    t.set_editor_property('max_texture_size',2048 if web else 1024)
    t.set_editor_property('lod_group',u.TextureGroup.TEXTUREGROUP_WORLD)
    if kind=='NORMALMAP':
        t.set_editor_property('flip_green_channel',False)
    assert assets.save_loaded_asset(t,False)
    return t

def build(name):
    color=texture(name+'_D','DEFAULT')
    surface=texture(name+'_ORM','MASKS')
    if not web:
        normal=texture(name+'_N','NORMALMAP')
    path=folder+'/M_'+name
    mat=assets.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset('M_'+name,folder,u.Material,u.MaterialFactoryNew())
    lib.delete_all_material_expressions(mat)
    if not web:
        mat.set_editor_property('used_with_nanite',True)
    def node(kind,x,y,**kw):
        expr=lib.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),x,y)
        for key,v in kw.items():
            expr.set_editor_property(key,v)
        return expr
    def sample(tex,kind,y):
        return node('TextureSample',-1050,y,texture=tex,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind))
    def link(expr,pin,prop):
        assert lib.connect_material_property(expr,pin,getattr(u.MaterialProperty,'MP_'+prop))
    def shader(prop,code,y,**args):
        inputs=[]
        for k in args:
            v=u.CustomInput()
            v.set_editor_property('input_name',k)
            inputs.append(v)
        typ=u.CustomMaterialOutputType.CMOT_FLOAT3 if prop in ('NORMAL','BASE_COLOR') else u.CustomMaterialOutputType.CMOT_FLOAT1
        h=node('Custom',-430,y,code=code,inputs=inputs,output_type=typ)
        for k,v in args.items():
            src,pin=v if isinstance(v,tuple) else (v,'')
            assert lib.connect_material_expressions(src,pin,h,k)
        link(h,'',prop)
    tint=node('VertexColor',-1050,-380)
    camera=node('CameraVectorWS',-1050,-585)
    diffuse=sample(color,'COLOR',-130)
    orm=sample(surface,'MASKS',210)
    if web:
        # RGB masks hold tangent XY and roughness, occlusion baked into diffuse.
        shader('NORMAL','float2 n=M.rg*2-1;return normalize(float3(n,sqrt(saturate(1-dot(n,n)))));',240,M=orm)
        link(orm,'B','ROUGHNESS')
        shader('BASE_COLOR','return D*C*(1.0f-0.16f*(1-A))+smoothstep(.31f,.12f,R)*float3(.047,.072,.10)*saturate(.42-V.z);',
               -170,D=diffuse,C=tint,A=(tint,'A'),R=(orm,'B'),V=camera)
    else:
        link(sample(normal,'NORMAL',530),'','NORMAL')
        for pin,prop in [('R','AMBIENT_OCCLUSION'),('G','ROUGHNESS'),('B','METALLIC')]:
            link(orm,pin,prop)
        shader('BASE_COLOR','''float3 base=C*D*1.515f*(1-.23f*(1-A));
          float sky=saturate(.39f-1.6f*V.z);
          return '''+('base*(.62f+.55f*sky)+float3(.065f,.108f,.17f)*sky;' if name=='Cam' else 'base;'),
          -200,C=tint,D=diffuse,A=(tint,'A'),V=camera)
    lib.recompile_material(mat)
    assert assets.save_loaded_asset(mat,False)
    u.log('T49 PBR '+path)

for label in (['Atlas'] if web else 'Siva Boya Tas Mermer Beton Cam Metal Ahsap'.split()):
    build(label)
