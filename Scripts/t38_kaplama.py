"""F3 ortak malzemeleri ve tek yuvalı renkli örgüler. T38_PARCA=modul veya deniz."""
from pathlib import Path
import unreal as u,os
exec(Path(__file__).with_name('v4.py').read_text().split('for far in')[0].replace('/Game/Fab/V4','/Game/Genis'))
def custom(code,inputs,y=0):
 h=node('Custom',-210,y,code=code,inputs=[setp(u.CustomInput(),input_name=k) for k in inputs])
 for key,(n,label) in inputs.items():link(n,h,key,label)
 return h
def setup(name):
 m=material(name)
 setp(m,two_sided=True,used_with_instanced_static_meshes=True)
 return node('VertexColor',-940,0)
noise="""
struct Secim {
 float hash(float2 x) {
  float3 t=frac(x.xyx*float3(.1031,.103,.0973));
  t+=dot(t,t.yzx+33.33);
  return frac((t.x+t.y)*t.z);
 }
 float value(float2 x) {
  float2 f=frac(x);f=f*f*(3.-2.*f);
  float2 a=floor(x);
  return lerp(lerp(hash(a),hash(a+float2(1,0)),f.x),
              lerp(hash(a+float2(0,1)),hash(a+1.),f.x),f.y);
 }
};
Secim s;
"""
if not os.getenv('T38_PARCA') or 'modul' in os.getenv('T38_PARCA'):
 v=setup('Yuzey')
 code=noise+"""
 float2 uv=U.xy;
 float fade=1.-smoothstep(.013,.073,max(fwidth(uv.x),fwidth(uv.y)));
 float grain=s.hash(floor(uv*34.))-.5;
 float shade=1.+grain*.21*fade;
 if(Tag<.2) {
  // Coarse aggregate, repair marks and mottled bitumen.
  float tar=s.value(uv*.79)*.46+s.value(uv*3.5)*.34+s.value(uv*13.)*.20;
  shade=(.69+.56*tar)*(1.+.39*grain*fade);
  shade*=1.-.15*smoothstep(.52,.66,s.value(uv*.41)+.06*grain*fade);
 } else if(Tag<.6) {
  float2 p=uv*float2(1.38,2.17);
  p.x+=.5*frac(floor(p.y)*.5)*2.;
  float2 r=abs(frac(p+.5)-.5);
  float2 k=smoothstep(float2(.003,.005),.017+fwidth(p),r);
  shade*=1.-.6*(1.-min(k.x,k.y))*(1.-smoothstep(.06,.32,length(fwidth(p))));
  shade*=.82+.27*s.hash(floor(p))+.21*(s.value(uv*.58)-.5);
  shade*=1.-.18*smoothstep(.65,.73,s.value(uv*2.4)+grain*fade*.13);
 } else if(Tag<.94) {
  float wear=saturate((Tag-.59)*3.17);
  float coarse=s.value(uv*.76);
  float dry=s.value(uv*5.2);
  float streak=s.value(uv*float2(10.,.69)+dry*.074);
  float band=1.-smoothstep(.02,.54,frac(-uv.y/3.));
  float seep=smoothstep(.51,.81,.58*streak+.22*dry+.2*coarse);
  float flake=smoothstep(.63,.72,.57*coarse+.24*dry+.19*s.value(uv*22.));
  shade*=1.-wear*(.32*(1.-coarse)+.23*flake+.52*seep*(.32+.68*band)+.14*band);
  return lerp(C.rgb,float3(.25,.209,.156),wear*flake*.48)*shade;
 }
 return C.rgb*shade;
 """
 output(custom(code,{'C':(v,''),'U':(node('TextureCoordinate',-860,320),''),'Tag':(v,'A')}),'BASE_COLOR')
 output(node('Constant',-260,510,r=.83),'ROUGHNESS');save(mat)
 v=setup('Dograma')
 code=noise+"""
 float2 uv=U.xy;
 float salt=s.value(uv*float2(19.,1.7)+Rand*42.);
 float dirt=s.value(uv*5.+Rand*28.);
 float mask=smoothstep(.46,.82,salt*.57+dirt*.43);
 float3 tint=lerp(float3(.86,.92,.99),float3(1.,.94,.83),Rand);
 return tint*C.rgb*(.91+.21*Rand-.31*mask-.12*(1.-dirt));
 """
 output(custom(code,{'C':(v,''),'U':(node('TextureCoordinate',-800,240),''),'Rand':(node('PerInstanceRandom',-810,470),'')}),'BASE_COLOR')
 output(node('Constant',-190,515,r=.56),'ROUGHNESS')
 # Only the two reserved vertex colours represent light strips.
 output(custom("""float lamp=step(.92,C.r)*(1.-step(.065,C.b))*step(.7,C.g);
 return lamp*float3(1.,.36+C.g*.51,.18+C.g*.31)*clamp(1.14/max(E,.0001),2.,6300.);
 """,{'C':(v,''),'E':(node('EyeAdaptation',-730,-260),'')},-330),'EMISSIVE_COLOR');save(mat)
if not os.getenv('T38_PARCA') or 'deniz' in os.getenv('T38_PARCA'):
 v=setup('Pruva')
 setp(mat,blend_mode=u.BlendMode.BLEND_MASKED,two_sided=False,opacity_mask_clip_value=.42)
 uv=node('TextureCoordinate',-850,350)
 ins={'C':(v,''),'U':(uv,'')}
 output(custom(noise+"""
 float a=s.value(U.xy*3.72),b=s.hash(floor(U.xy*23.));
 float k=saturate((.42+C.r*.57)*(.86+.34*a+.48*b));
 return lerp(float3(.055,.28,.32),float3(.93,.966,.97),k);
 """,ins),'BASE_COLOR')
 output(custom(noise+"""
 float v=s.value(U.xy*2.41)*.44+s.value(U.xy*7.93)*.34+s.hash(floor(U.xy*27.))*.22;
 float a=abs(C.g*2.-1.);
 return float3((v+.38*C.r-.35*a)*saturate(C.r*8.),0.,0.);
 """,ins,300),'OPACITY_MASK')
 output(node('Constant',-280,620,r=.41),'ROUGHNESS')
 save(mat)
for part in os.getenv('T38_PARCA','modul deniz').split():
 for f in sorted(Path(root,'work/t38-f3',part).glob('*.fbx')):
  name=f.stem
  target='Sokak' if name=='IskeleYeni' else 'Genis'
  mesh=fbx(str(f),'/Game/'+target)
  assert len(mesh.static_materials)==1
  mesh.set_material(0,load('/Game/Genis/Dograma' if part=='modul' else '/Game/Sokak/Kumas'))
  ns=mesh.get_editor_property('nanite_settings')
  setp(ns,enabled=False)
  setp(mesh,nanite_settings=ns);save(mesh)
  u.log('F3 OK '+name+' '+str(mesh.get_num_triangles(0)))
