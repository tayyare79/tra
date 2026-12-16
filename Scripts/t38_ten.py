"""Özgün F4 örgüleri ve yaya renkleri. Kaynak insan modellerini değiştirme."""
from pathlib import Path
import unreal as u,os
exec(Path(__file__).with_name('v4.py').read_text().split('for far in')[0].replace('/Game/Fab/V4','/Game/Genis'))
for name in ('Ten','UzakTen','EsikTen'):
 far=name=='UzakTen'
 m=material(name)
 setp(m,used_with_skeletal_mesh=not far,used_with_instanced_static_meshes=far,two_sided=True)
 values={'Col':node('VertexColor',-920,0)}
 for i,k in enumerate(['RedK','GreenK','BlueK','SkinK','HairK']):
  if far:
   v=node('PerInstanceCustomData',-940,200+i*190,data_index=i)
   t=node('VertexInterpolator',-600,200+i*190)
   link(v,t);values[k]=t
  else:values[k]=node('ScalarParameter',-600,200+i*190,parameter_name=k,default_value=.5)
 code="""
 float3 c=Col.rgb;
 if(c.g>c.r*4. && c.g>.18) return float3(RedK,GreenK,BlueK)*(.35+1.2*c.g);
 if(c.r>.11 && c.g<c.r*.90 && c.b<c.r*.86) {
    float3 tint=float3(.75,.515,.41)*(.16+.68*SkinK);
    float3 detail=saturate(1.42*c-.42*float3(.49,.28,.2));
    return max(c*.125,detail*tint);
 }
 if(c.r<.14 && c.g<c.r*.95 && c.b<c.r*.94) return c*(.30+HairK*1.6);
 return c;
 """
 h=node('Custom',-240,0,code=code,inputs=[setp(u.CustomInput(),input_name=k) for k in values])
 for k,v in values.items():link(v,h,k)
 output(h,'BASE_COLOR');output(node('Constant',-180,540,r=.74),'ROUGHNESS')
 output(node('Constant',-180,680,r=.27),'SPECULAR')
 if name=='EsikTen':
  setp(m,blend_mode=u.BlendMode.BLEND_MASKED)
  args={'Oran':node('ScalarParameter',-630,1250,parameter_name='Oran',default_value=1.),'UV0':node('ScreenPosition',-630,1480)}
  h=node('Custom',-240,1200,code='float2 p=floor(UV0.xy*View.ViewSizeAndInvSize.xy);return step(frac(52.982*frac(dot(p,float2(.06711,.00584))))+.0001,Oran);',output_type=u.CustomMaterialOutputType.CMOT_FLOAT1,inputs=[setp(u.CustomInput(),input_name=k)for k in args])
  for k,v in args.items():link(v,h,k)
  output(h,'OPACITY_MASK')
 save(m)
if not os.getenv('T38_TEN_ONLY'):
 os.environ['T38']='simge'
 exec(Path(__file__).with_name('t38_import.py').read_text().replace('work/t38-f2','work/t38-f4'))
