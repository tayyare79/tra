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
    front=web and name=='Atlas_D'
    t.set_editor_property('max_texture_size',2048 if front else 1024)
    t.set_editor_property('lod_group',u.TextureGroup.TEXTUREGROUP_PROJECT01 if front else u.TextureGroup.TEXTUREGROUP_WORLD)
    if web:
        assert name in ('Atlas_D','Atlas_ORM')
        t.set_editor_property('never_stream',True)
        assert t.get_editor_property('never_stream')
        u.log(f"T49 atlas {name} resident={t.get_editor_property('never_stream')} group={t.get_editor_property('lod_group')} cap={t.get_editor_property('max_texture_size')}")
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
    diffuse=sample(color,'COLOR',-130)
    orm=sample(surface,'MASKS',210)
    if web:
        # RGB masks hold tangent XY and roughness, occlusion baked into diffuse.
        shader('NORMAL','float2 n=M.rg*2-1;return normalize(float3(n,sqrt(saturate(1-dot(n,n)))));',240,M=orm)
        link(orm,'B','ROUGHNESS')
        shader('BASE_COLOR','return D*C*(1.0f-0.16f*(1-A));',
               -170,D=diffuse,C=tint,A=(tint,'A'))
    else:
        link(sample(normal,'NORMAL',530),'','NORMAL')
        for pin,prop in [('R','AMBIENT_OCCLUSION'),('G','ROUGHNESS'),('B','METALLIC')]:
            link(orm,pin,prop)
        # Keep the tint in linear light. Let Lumen supply the sky.
        # Blue-green transmission through the coated glass compensates
        # for the warm direct sun without adding light in shaded window bays.
        coat='*float3(.36,.80,.97)' if name=='Cam' else ''
        shader('BASE_COLOR','return C*D*1.515f*(1-.23f*(1-A))'+coat+';',
               -200,C=tint,D=diffuse,A=(tint,'A'))
    lib.recompile_material(mat)
    assert assets.save_loaded_asset(mat,False)
    u.log('T49 PBR '+path)

for label in (['Atlas'] if web else 'Siva Boya Tas Mermer Beton Cam Metal Ahsap'.split()):
    build(label)

def paving():
    # The same two stones, 55 cm course and 21.6 cm offset as t48/esik.dock.
    # No image inputs. Both bands share the same world origin.
    path=folder+'/M_Dalga'
    mat=assets.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset('M_Dalga',folder,u.Material,u.MaterialFactoryNew())
    lib.delete_all_material_expressions(mat)
    mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property('material_domain',u.MaterialDomain.MD_DEFERRED_DECAL)
    world=lib.create_material_expression(mat,u.MaterialExpressionWorldPosition,-720,-20)
    def project(prop,typ,y,code):
        p=u.CustomInput()
        p.set_editor_property('input_name','WorldCm')
        expr=lib.create_material_expression(mat,u.MaterialExpressionCustom,-350,y)
        expr.set_editor_property('inputs',[p])
        expr.set_editor_property('output_type',typ)
        expr.set_editor_property('code','float2 m=WorldCm.xy*0.01f;\n'+code)
        assert lib.connect_material_expressions(world,'',expr,'WorldCm')
        assert lib.connect_material_property(expr,'',prop)
    project(u.MaterialProperty.MP_BASE_COLOR,u.CustomMaterialOutputType.CMOT_FLOAT3,-200,'''
        float v=sin(2.8559933*(2.0*m.y+0.432*sin(4.1*m.x)));
        float edge=clamp(fwidth(v),.015,1.0);
        return lerp(float3(.058,.058,.060),float3(.716,.651,.521),smoothstep(-edge,edge,v));
    ''')
    # Scripts/v6route.py, section() from the 409 to the 610 m anchor.
    project(u.MaterialProperty.MP_OPACITY,u.CustomMaterialOutputType.CMOT_FLOAT1,100,'''
        float s=-m.y;
        float coast=54.-10.*smoothstep(409.,479.,s)+5.*smoothstep(479.,548.,s)+12.*smoothstep(548.,610.,s);
        float d=coast-m.x;
        return ((d>.38 && d<5.89) || (d>9.11 && d<13.92)) ? .89 : 0.;
    ''')
    lib.recompile_material(mat)
    assert assets.save_loaded_asset(mat,False)
    u.log('T49 pavement '+path)
paving()
