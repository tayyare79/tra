"""Deterministic metre-scale grain and paving, no external texture atlas."""
from pathlib import Path
import unreal as u
exec(Path(__file__).with_name('v4.py').read_text().split('for far in')[0].replace('/Game/Fab/V4','/Game/Genis'))
m=material('Yuzey')
setp(m,two_sided=True,used_with_instanced_static_meshes=True)
code="""
float2 uv=U.xy;
float2 i=floor(uv*26.);
float3 q=frac(float3(i.xyx)*float3(.1031,.103,.0973));
q+=dot(q,q.yzx+33.33);
float n=frac((q.x+q.y)*q.z)-.5;
float gate=1-smoothstep(.012,.06,max(fwidth(uv.x),fwidth(uv.y)));
float shade=1+n*.23*gate;
if(Tag>.2 && Tag<.7){
 float2 p=uv*float2(1.36,2.18);
 float2 r=abs(frac(p+.5)-.5);
 float2 k=smoothstep(float2(.001,.002),.012+fwidth(p),r);
 shade*=1-.43*(1-min(k.x,k.y))*(1-smoothstep(.04,.19,length(fwidth(p))));
 float2 t=frac(floor(p)*float2(.15443,.27829));
 shade*=.94+.105*frac(dot(t,float2(6.46,4.08)));
}
return C.rgb*shade;
"""
h=node('Custom',-160,0,code=code,inputs=[setp(u.CustomInput(),input_name=k) for k in ['C','U','Tag']])
v=node('VertexColor',-770,0)
link(v,h,'C');link(v,h,'Tag','A');link(node('TextureCoordinate',-750,340),h,'U')
output(h,'BASE_COLOR');output(node('Constant',-260,520,r=.81),'ROUGHNESS');save(m)
