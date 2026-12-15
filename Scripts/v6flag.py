"""Use a single two-sided cloth surface, avoiding shadowing between patches."""
from pathlib import Path
import unreal as u
exec(Path(__file__).with_name('v4.py').read_text().split('for far in')[0].replace('/Game/Fab/V4','/Game/V6'))
m=material('Bayrak')
setp(m,two_sided=True)
uv=node('TextureCoordinate',-970,0)
code="""
float2 p=(UV-float2(0,.5))*float2(1.5,1);
float outer=length(p-float2(.5,0))-.25;
float inner=length(p-float2(.5625,0))-.2;
float crescent=max(outer,-inner);
float2 q=p-float2(.84375,0);
float angle=abs(frac(atan2(q.y,-q.x)/1.25663706+.5)-.5)*1.25663706;
float d=min(crescent,length(q)*cos(angle-1.25663706)-.0386271);
float aa=max(.0008,fwidth(d));
return 1.-smoothstep(-aa,aa,d);
"""
mask=node('Custom',-660,0,code=code,inputs=[setp(u.CustomInput(),input_name='UV')],output_type=u.CustomMaterialOutputType.CMOT_FLOAT1)
link(uv,mask,'UV')
def mix(A,B,y,out):
 n=node('LinearInterpolate',-180,y)
 for i,(p,c) in enumerate(zip(['A','B'],[A,B])):
  link(node('Constant3Vector',-420,y+i*157,constant=u.LinearColor(*c,1)),n,p)
 link(mask,n,'Alpha');output(n,out)
mix((.54,.002,.017),(.95,.95,.95),-350,'BASE_COLOR')
mix((38,.2,1.1),(530,540,565),110,'EMISSIVE_COLOR')
output(node('Constant',-130,570,r=.84),'ROUGHNESS')
save(m)
