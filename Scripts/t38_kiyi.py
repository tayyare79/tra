"""Kıyıdaki açıklıkları özgün üreticilerden yeniden kur. Çıktı yalnız work altında."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]
out=R/'work/t38-f2/kiyi'
out.mkdir(parents=True,exist_ok=True)
def src(n):return (R/'Scripts'/(n+'.py')).read_text()
exec(src('street_mesh').split('for file in sorted')[0])
folder=out
exec('def bake'+src('street_mesh').split('def bake')[1].split('palm(0,0')[0])
def add(ob):
 objects.append(ob)
 save(ob)
# Add only the first waterfront row. The new OSM parcels take over behind it.
k=src('kordon')
exec(k[:k.index('# ground strips')])
D['buildings']=json.loads((out.parent/'ilk.json').read_text())
k=src("kordon")
b=k[k.index('# actual OSM'):k.index('# awnings')]
b=b.replace('if j%7==6','if j in (6,13)').replace("flush('CepheSon')","flush('Cephe20')")
exec(b)
k=src("kordon")
exec(k[k.index('for j in range(-36,130)'):k.index('for y in [-52')].replace(' pole(x,y,.109',' if any(abs(y-a)<5.1 for a in (-32,48.3,127.4)):continue\n pole(x,y,.109').replace(' if y==4:continue',' if y==4:continue\n if y in (-30,55,123):continue'))
s=src('awnings')
exec(s[s.index('src=(R/'):s.index('for k,h')])
for key,h in dict(Ahsap='946138',Keten='ffebc1').items():mat(key,h)
s=src[src.index('# awnings'):src.index("flush('TenteKafe')")]
s=s.replace('  for f in range(3):','  if t==5:continue\n  for f in range(3):').replace(' x=road((lo',' if j in (1,7,11):continue\n x=road((lo').replace('(-24,-9)','(-20,-9)').replace('(31.3,43)','(31.3,42)').replace('(133,149)','(138,149)')
exec(s)
exec((R/'Scripts/awnings.py').read_text().split('exec(s)\n')[-1])
# Gündoğdu waterfront only. Reuse the original material slots and generation logic.
v=(R/'Scripts/v6city.py').read_text()
exec((R/'Scripts/v6route.py').read_text().split('def write():')[0])
exec(v[v.index("for k in 'Cam"):v.index('def ring')].replace(" mat(k,"," if k not in materials:mat(k,"))
v=v[v.index('# Use measured'):v.index("(R/'Source/Kordon/Private/Blok.inl')")]
v=v.replace("(236,278,0,'cafe'),(284,320,0,'cafe'),(326,359,0,'cafe')","(236,256,0,'cafe'),(271,296,0,'cafe'),(319,338,0,'cafe'),(340,359,0,'cafe')").replace(' for b in blocks:'," if region!='Gundogdu':continue\n for b in blocks:").replace('  box(x-10,s,h/2,20,w,h,k)','  depth=20 if y<339 else 6\n  box(x-depth/2,s,h/2,depth,w,h,k)').replace('x-9,s,h+.18,19','x-depth*.475,s,h+.18,depth*.95').replace('x-11,s,h+1.1,7','x-depth*.55,s,h+1.1,depth*.4').replace('  box(x-33','  if y<339:box(x-33').replace('range(6):box(x-1.8','range(6 if y<339 else 2):box(x-1.8').replace('  x=road(y)-3.53','  if y in (258,309):continue\n  x=road(y)-3.53')
exec(v)
f=R/'Source/Kordon/Private/Blok.inl'
old=f.read_text().splitlines()
f.write_text('\n'.join(old[:2]+['{%.2f,%.2f,%.2f},'%(x*100,-a*100,-b*100) for x,a,b in walls]+[s for s in old[2:] if s.startswith('};') or float(s.split(',')[1])<=-35900])+'\n')
