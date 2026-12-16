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
 if not far:
  local=node('PreSkinnedPosition',-990,1230)
  v=node('VertexInterpolator',-630,1230)
  link(local,v)
  values['RestPos']=v
  values['TypeK']=node('ScalarParameter',-630,1410,parameter_name='TypeK',default_value=0.)
 # Green is the cloth tag in the source mesh, not a display color.
 # Never run palette colors through skin or hair classification.
 code="""
 float3 c=Col.rgb;
 float3 dye=float3(RedK,GreenK,BlueK);
 bool cloth=c.g>c.r*4. && c.g>.18;
 """
 if not far:
  code+="""
 float3 p=RestPos.xyz;
 bool man=TypeK==0. || TypeK==2.;
 if(cloth){
    float z=p.z+(man?0.:11.);
    float rib=smoothstep(0.,1.,abs(z-105.)-1.5);
    float cuff=smoothstep(35.,41.,abs(p.y));
    float3 yarn=dye*(.35+1.2*c.g)*lerp(.66,1.,rib)*(1.-.26*cuff);
    float trim=1.-smoothstep(.3,1.1,abs(z-132.));
    float contrast=step(.045,BlueK-RedK)+step(.07,RedK-BlueK);
    return lerp(yarn,float3(.71,.72,.67),trim*.45*saturate(contrast));
 }
 // Fade the short cuts across the temples and back of the head.
 // The rig bind space stays fixed while walking, sitting and leaning.
 if(man && p.z>157. && c.r>.46) {
    float edge=160.+smoothstep(-5.,3.,p.x)*8.+smoothstep(3.,8.,p.x)*7.;
    float ear=smoothstep(7.9,8.9,abs(p.y))*(1.-smoothstep(169.4,171.8,p.z));
    float fade=smoothstep(edge-1.,edge+2.,p.z)*(1.-ear);
    if(fade>.001) return lerp(c*float3(.52,.37,.28),float3(.038,.023,.018)*(.44+1.45*HairK),fade);
 }
 bool skinRegion=p.z>(man?142.:132.) || (abs(p.y)>32. && p.z<110.);
 """
 else:
  code+="""
 if(cloth)return dye*(.35+1.2*c.g);
 bool skinRegion=true;
 """
 code+="""
 // Source FBX uses sRGB bytes. All four hair meshes stay below .42 red.
 if(skinRegion && c.r>.46 && c.g<c.r*.82 && c.b<c.r*.78) {
    float3 tint=float3(.75,.515,.41)*(.16+.68*SkinK);
    float3 detail=saturate(1.42*c-.42*float3(.49,.28,.2));
    return max(c*.125,detail*tint);
 }
 if(c.r<=.46 && c.g<c.r*.95 && c.b<c.r*.94) return c*c*(.44+HairK*1.45);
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
