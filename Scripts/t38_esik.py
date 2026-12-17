"""İlk sıra için yeni ara sokakların kesit payını OSM izinden çıkar."""
from pathlib import Path
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union
import json
root=Path(__file__).resolve().parents[1]
out=root/'work/t38-f2'
a=json.load(open(root/'Source/Maps/Alsancak.json'))
out.mkdir(parents=True,exist_ok=True)
o=root/'Source/Maps/t38'
if not o.is_dir():o=root/'Kaynak/Referans/genis-izmir/osm'
q=json.load(open(o/'kurye.json'))
d=q['dugum']
cut=unary_union([LineString([(-u,s)for u,s in [d[str(e['a'])],*e['ara'],d[str(e['b'])]]]).buffer(5.4,quad_segs=3)for e in q['kenar'] if e['way']!=762695316])
row=[]
for b in a['buildings']:
 g=Polygon(b['xy'])
 if g.bounds[2]<-21:continue
 p=g.intersection(box(-34,-65,0,235)).difference(cut)
 for z in getattr(p,'geoms',[p]):
  if z.area<30 or z.bounds[2]<-18:continue
  xy=list(z.simplify(.04).exterior.coords)[:-1]
  row.append(dict(b,xy=xy))
print('kıyı',len(row))
(out/'ilk.json').write_text(json.dumps(row))
f=root/'Source/Kordon/Private/Kiyi.inl'
lines=f.read_text().splitlines()[:4]
for b in row:
 pts=b['xy']
 for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]):
  lines.append('    {'+', '.join(str(round(q*100))for q in [x,-y,u,-v])+'},')
f.write_text('\n'.join(lines+['};'])+'\n')
