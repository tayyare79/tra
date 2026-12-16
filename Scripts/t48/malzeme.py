"""Editor commandlet. Generate the sole local, unreferenced material for the replay."""

import unreal as u

folder = "/Game/Developers/T48"
name = "M_T48"
e = u.EditorAssetLibrary
lib = u.MaterialEditingLibrary
path = folder + "/" + name
mat = (
    e.load_asset(path)
    if e.does_asset_exist(path)
    else u.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, u.Material, u.MaterialFactoryNew())
)
lib.delete_all_material_expressions(mat)
mat.set_editor_property("used_with_nanite", True)


def node(kind, x, y, **kw):
    n = lib.create_material_expression(mat, getattr(u, "MaterialExpression" + kind), x, y)
    for k, v in kw.items():
        n.set_editor_property(k, v)
    return n


def shader(prop, code, y, inputs, scalar=False):
    slots = []
    for key in inputs:
        p = u.CustomInput()
        p.set_editor_property("input_name", key)
        slots.append(p)
    n = node(
        "Custom",
        -430,
        y,
        code=code,
        inputs=slots,
        output_type=u.CustomMaterialOutputType.CMOT_FLOAT1 if scalar else u.CustomMaterialOutputType.CMOT_FLOAT3,
    )
    for k, (src, output) in inputs.items():
        assert lib.connect_material_expressions(src, output, n, k)
    assert lib.connect_material_property(n, "", getattr(u.MaterialProperty, "MP_" + prop))


color = node("VertexColor", -960, -220)
uv = node("TextureCoordinate", -980, 450)
world = node("WorldPosition", -980, 20)
vision = node("CameraVectorWS", -960, 250)
noise = """
struct Grain48 {
 float hash(float3 p) { p=frac(p*float3(.1031f,.11369f,.13787f)); p+=dot(p,p.yzx+19.19f); return frac((p.x+p.y)*p.z); }
 float noise(float3 p) {
   float3 q=floor(p),a=frac(p); a=a*a*(3.f-2.f*a);
   float3 x=float3(1,0,0),y=x.zxy,z=x.yzx;
   return lerp(lerp(lerp(hash(q),hash(q+x),a.x),lerp(hash(q+y),hash(q+x+y),a.x),a.y),
               lerp(lerp(hash(q+z),hash(q+z+x),a.x),lerp(hash(q+z+y),hash(q+x+y+z),a.x),a.y),a.z);
 }
};
Grain48 g;
float broad=g.noise(P*.018f);
float rain=g.noise(P*float3(.19f,.19f,.012f));
float grit=g.noise(.63f*P);
"""
shader(
    "BASE_COLOR",
    noise
    + """
float3 base=pow(max(C.rgb,.009f),2.2f);
float patina=lerp(.05f,.20f,saturate(U.x-2.f));
float dirt=.43f*broad+.12f*rain+.45f*grit;
float window=1.f-saturate(abs(U.x-1.f));
float sheen=saturate(.58f-1.32f*V.z+.09f*rain);
float3 tint=lerp(float3(.026f,.034f,.042f),float3(.40f,.45f,.50f),sheen);
return lerp(base*(1.f-patina*(1.f-dirt)*1.75f),base*(.51f+.64f*sheen)+tint*.17f,window);
""",
    0,
    {"P": (world, ""), "U": (uv, ""), "C": (color, ""), "V": (vision, "")},
)
shader("ROUGHNESS", "return U.x<.5f?.79f:U.x<1.5f?.18f:U.x<2.5f?.38f:.89f;", 280, {"U": (uv, "")}, True)
shader("METALLIC", "return U.x<.5f?0.f:U.x<1.5f?.36f:U.x<2.5f?.46f:0.f;", 480, {"U": (uv, "")}, True)
shader(
    "NORMAL",
    noise
    + """
float q = U.x<.5f?.038f:U.x<2.5f?.005f:.145f;
return normalize(float3((grit-.5f)*q,(g.noise(P*.91f)-.5f)*q,1.f));
""",
    720,
    {"U": (uv, ""), "P": (world, "")},
)
lib.recompile_material(mat)
assert e.save_loaded_asset(mat, False)
u.log("T48 material ready")
