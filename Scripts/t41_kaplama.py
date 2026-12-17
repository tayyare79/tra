"""t41 gerçekçilik malzemeleri. Dört CC0 dokuyu içe alır; Yuzey ve Dograma malzemelerini
yeniden kurar, ZeminHasar malzemesini ve DogramaEski örneğini ekler.
zsh Scripts/ue.sh t41_kaplama   (önce: python3 Scripts/t41_doku.py)
"""
from pathlib import Path
import unreal as u,os
src=Path(__file__).with_name('t38_kaplama.py').read_text()
exec(src[:src.index("if not os.getenv('T38_PARCA')")])
def doku(ad,srgb=True,maske=False):
 task=setp(u.AssetImportTask(),filename=os.path.join(root,'Source','Textures',ad.lower()+'.png'),destination_path='/Game/Genis',destination_name=ad,
  automated=True,replace_existing=True,save=True,factory=u.TextureFactory())
 tools.import_asset_tasks([task])
 t=load('/Game/Genis/'+ad)
 setp(t,srgb=srgb,compression_settings=u.TextureCompressionSettings.TC_MASKS if maske else u.TextureCompressionSettings.TC_DEFAULT,
  max_texture_size=1024,lod_group=u.TextureGroup.TEXTUREGROUP_WORLD,mip_gen_settings=u.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP)
 save(t)
 u.log('T41 DOKU %s %dx%d'%(ad,t.blueprint_get_size_x(),t.blueprint_get_size_y()))
 return t
asf=doku('T41_Asfalt');siv=doku('T41_Siva');has=doku('T41_Hasar');msk=doku('T41_Maske',srgb=False,maske=True)
def obje(t,x,y,tur='COLOR'):
 return node('TextureObject',x,y,texture=t,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+tur))
# ---------------------------------------------------------------- Yuzey
v=setup('Yuzey')
code=noise+"""
 float2 uv=U.xy;
 float fade=1.-smoothstep(.013,.073,max(fwidth(uv.x),fwidth(uv.y)));
 float grain=s.value(uv*83.)-.5;
 float shade=1.+grain*.21*fade;
 // t41: ortak maske. R dökülme, G pas, B akıntı, A toz. İki ölçek döşeme tekrarını kırar.
 float4 m0=Texture2DSample(Msk,MskSampler,uv*.137);
 float4 m1=Texture2DSample(Msk,MskSampler,uv.yx*.031+.37);
 if(Tag<.07) {
  // Kum, toprak, moloz ve kazı tabanı.
  float g2=s.hash(floor(uv*57.))-.5;
  shade=(.84+.22*s.value(uv*4.3)+.12*s.value(uv*19.))*(1.+.5*grain*fade+.2*g2*fade);
  return C.rgb*shade;
 } else if(Tag<.2) {
  // Coarse aggregate, repair marks and mottled bitumen.
  float tar=s.value(uv*.79)*.46+s.value(uv*3.5)*.34+s.value(uv*13.)*.20;
  shade=(.69+.56*tar)*(1.+.39*grain*fade);
  shade*=1.-.15*smoothstep(.52,.66,s.value(uv*.41)+.06*grain*fade);
  // t41: asfalt dokusu (Road012B) iki ölçekte, eski yol tonu ve toz.
  float a=dot(Texture2DSample(Asf,AsfSampler,uv*.21).rgb,float3(6.4,6.4,6.4));
  float b=dot(Texture2DSample(Asf,AsfSampler,uv.yx*.053+.31).rgb,float3(6.4,6.4,6.4));
  shade*=lerp(1.,a,.7*fade)*lerp(1.,b,.5);
  float eski=s.value(uv*.047)*.62+s.value(uv*.13)*.38;
  shade*=.8+.34*eski;
  shade*=1.-.2*smoothstep(.35,.9,m1.b)-.12*m1.a;
  float3 col=C.rgb*shade;
  float toz=smoothstep(.3,.75,m0.a*.6+m1.r*.9+.25*eski);
  return lerp(col,float3(.2,.185,.16)*(.75+.5*m0.a),.2*toz);
 } else if(Tag>=.36 && Tag<.6) {
  float2 p=uv*float2(1.38,2.17);
  p.x+=.5*frac(floor(p.y)*.5)*2.;
  float2 r=abs(frac(p+.5)-.5);
  float2 k=smoothstep(float2(.003,.005),.017+fwidth(p),r);
  shade*=1.-.6*(1.-min(k.x,k.y))*(1.-smoothstep(.06,.32,length(fwidth(p))));
  shade*=.82+.27*s.hash(floor(p))+.21*(s.value(uv*.58)-.5);
  shade*=1.-.18*smoothstep(.65,.73,s.value(uv*2.4)+grain*fade*.13);
  // t41: taş başına eskime, akıntı ve derz kiri, sararmış nem lekeleri.
  float h2=s.hash(floor(p)+17.3);
  shade*=1.-.17*step(.87,h2)*fade-.09*step(h2,.08)*fade;
  shade*=1.-.24*smoothstep(.3,.85,m1.b)-.15*smoothstep(.35,1.,m0.a)*fade;
  float3 col=C.rgb*shade;
  col=lerp(col,col*float3(.8,.75,.66),.55*smoothstep(.3,.7,m1.r+.35*m0.r));
  if(Tag>.46) {
   // Yaya sokağı: sakız lekeleri.
   float2 g=uv*2.7;
   float2 c=floor(g);
   float hh=s.hash(c+3.7);
   float2 o=float2(s.hash(c+1.1),s.hash(c+9.4))*.7+.15;
   float gum=step(.66,hh)*(1.-smoothstep(.03+.03*hh,.055+.03*hh,length(frac(g)-o)));
   col=lerp(col,float3(.05,.05,.052),.72*gum*fade);
  }
  return col;
 } else if(Tag<.94) {
  // Etiket .20-.36: eski püskü (E2) ve terk edilmiş (E3) cephe, kir en yüksek.
  // Etiket .60-.94: sağlam sıva; kir etiketle artar, dökülme yok.
  float harap=step(Tag,.36);
  float w=lerp((Tag-.59)*3.17,1.,harap);
  float wear=saturate(w);
  float coarse=s.value(uv*1.81);
  float dry=s.value(uv*10.9);
  float streak=s.value(uv*float2(17.,1.07)+dry*.074);
  float band=1.-smoothstep(.02,.54,frac(-uv.y/3.));
  float seep=smoothstep(.51,.81,.58*streak+.22*dry+.2*coarse);
  float flake=smoothstep(.49,.91,.32*coarse+.38*dry+.30*s.value(uv*46.));
  shade*=1.-wear*(.22*(1.-coarse)+.12*flake+.39*seep*(.32+.68*band)+.077*band);
  float3 col=lerp(C.rgb,float3(.25,.209,.156),wear*flake*.24)*shade;
  // t41: sıva dökülmesi yalnız eski püskü ve terk edilmiş cephede (old > 0).
  float old=harap*lerp(saturate(.15+.7*(Tag-.2196)/.0549),1.,step(.30,Tag));
  float4 pm=Texture2DSample(Msk,MskSampler,uv*.19);
  float4 pm2=Texture2DSample(Msk,MskSampler,uv*float2(.047,.061)+.5);
  float low=exp(-max(uv.y,0.)/1.7);
  float peelv=pm.r*.46+pm2.r*.92+.34*low+.12*(coarse-.5);
  float esik=1.08-old*.6;
  float peel=smoothstep(esik,esik+.07,peelv)*step(.001,old);
  float rim=smoothstep(esik-.09,esik,peelv)*(1.-peel)*step(.001,old);
  float3 under=Texture2DSample(Siv,SivSampler,uv*.29).rgb*(.72+.3*pm2.g);
  col=lerp(col,col*1.14+.025,rim*.55);
  col=lerp(col,under,peel);
  // Saçak, denizlik ve klima altından inen akıntı.
  float leak=Texture2DSample(Msk,MskSampler,float2(uv.x*.23,-uv.y*.085)).b;
  col*=1.-(.14+.46*old)*smoothstep(.15,.85,leak)*wear;
  // Zeminden yükselen nem bandı ve genel kir.
  float damp=(1.-smoothstep(.1,1.3,uv.y+.5*pm2.r))*(.2+.8*old);
  col=lerp(col,col*float3(.6,.65,.57),.55*damp);
  col*=1.-.2*old*pm2.a-.1*wear*pm.a;
  return col;
 } else if(Tag<.999) {
  // t41: yol boyası. Etiket 254 yeni, 241 neredeyse silinmiş. Altından asfalt görünür.
  float wp=saturate((.9965-Tag)*19.6);
  float tar=s.value(uv*.79)*.46+s.value(uv*3.5)*.34+s.value(uv*13.)*.20;
  float3 asfalt=float3(.087,.093,.102)*(.69+.56*tar)*(1.+.39*grain*fade)*.9;
  float e=s.value(uv*6.3)*.5+s.value(uv*27.)*.3+m0.a*.35;
  float kal=1.-smoothstep(1.04-wp*1.02-.13,1.04-wp*1.02+.13,e);
  return lerp(asfalt,C.rgb*shade*(1.-.3*wp-.1*m0.a),kal);
 }
 return C.rgb*shade;
 """
output(custom(code,{'C':(v,''),'U':(node('TextureCoordinate',-860,320),''),'Tag':(v,'A'),
 'Asf':(obje(asf,-860,470),''),'Msk':(obje(msk,-860,640,'MASKS'),''),'Siv':(obje(siv,-860,810),'')}),'BASE_COLOR')
# Pürüzlülük: asfalt ve kirli yüzey mat, yeni boya ve temiz sıva biraz daha parlak.
output(node('Constant',-260,1010,r=.83),'ROUGHNESS');save(mat)
u.log('T41 OK Yuzey')
# ---------------------------------------------------------------- Dograma (+ Yas parametresi)
v=setup('Dograma')
yas=node('ScalarParameter',-810,620,parameter_name='Yas',default_value=0.)
code=noise+"""
 float2 uv=U.xy;
 float salt=s.value(uv*float2(19.,1.7)+Rand*42.);
 float dirt=s.value(uv*5.+Rand*28.);
 float mask=smoothstep(.46,.82,salt*.57+dirt*.43);
 float3 tint=lerp(float3(.86,.92,.99),float3(1.,.94,.83),Rand);
 float3 col=tint*C.rgb*(.91+.21*Rand-.31*mask-.12*(1.-dirt));
 // t41: eski püskü binada paslı demir, kirli cam ve solmuş boya. Işık şeritleri korunur.
 float lamp=step(.92,C.r)*(1.-step(.065,C.b))*step(.7,C.g);
 float r0=s.value(uv*float2(31.,2.9)+Rand*17.)*.55+s.value(uv*8.+Rand*5.)*.45;
 float rust=smoothstep(.56,.8,r0)*Yas;
 float lum=dot(col,float3(.3,.6,.1));
 col=lerp(col,lerp(col,float3(lum,lum,lum),.45)*(.74+.2*dirt),.75*Yas*(1.-lamp));
 col=lerp(col,float3(.21,.105,.055)*(.7+.7*dirt),rust*.78*(1.-lamp));
 return col;
 """
output(custom(code,{'C':(v,''),'U':(node('TextureCoordinate',-800,240),''),'Rand':(node('PerInstanceRandom',-810,470),''),'Yas':(yas,'')}),'BASE_COLOR')
output(node('Constant',-190,515,r=.56),'ROUGHNESS')
output(custom("""float lamp=step(.92,C.r)*(1.-step(.065,C.b))*step(.7,C.g);
 return lamp*float3(1.,.36+C.g*.51,.18+C.g*.31)*clamp(1.14/max(E,.0001),2.,6300.);
 """,{'C':(v,''),'E':(node('EyeAdaptation',-730,-260),'')},-330),'EMISSIVE_COLOR');save(mat)
dograma=mat
u.log('T41 OK Dograma')
yol='/Game/Genis/DogramaEski'
mic=load(yol) if A.does_asset_exist(yol) else tools.create_asset('DogramaEski','/Game/Genis',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
M.set_material_instance_parent(mic,dograma)
M.set_material_instance_scalar_parameter_value(mic,'Yas',1.)
M.update_material_instance(mic);save(mic)
u.log('T41 OK DogramaEski')
# ---------------------------------------------------------------- ZeminHasar (maskeli atlas)
m=material('ZeminHasar')
setp(m,blend_mode=u.BlendMode.BLEND_MASKED,two_sided=True,opacity_mask_clip_value=.5)
t=node('TextureSample',-760,-40,texture=has,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
vc=node('VertexColor',-760,300)
carp=node('Multiply',-420,60)
link(t,carp,'A','RGB');link(vc,carp,'B','')
iki=node('Multiply',-240,60,const_b=2.)
link(carp,iki,'A','')
output(iki,'BASE_COLOR');output(t,'OPACITY_MASK','A')
output(node('Constant',-240,360,r=.88),'ROUGHNESS');save(m)
u.log('T41 OK ZeminHasar')
u.log('T41 KAPLAMA PASS')
