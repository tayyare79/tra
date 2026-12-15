"""Blender, local east/north rotation from map.py. Read AWS Terrain Tiles Skadi HGT."""
from pathlib import Path
import gzip
R=Path(__file__).resolve().parents[1]
exec((R/'Scripts/terrace.py').read_text().split('for s in [-1,1]:')[0])
folder=S/'V3';folder.mkdir(exist_ok=True)
tiles=[np.frombuffer(gzip.open(R/f'work/v3/0{t}.hgt.gz').read(),dtype='>i2').reshape(3601,3601) for t in [26,27]]
def elevation(a,r):
 x,y=r*cos(a),r*sin(a)
 lat=38.437+(.295*x-.956*y)/111000
 lon=27.142-(.956*x+.295*y)/87300
 return max(0,int(tiles[int(lon)-26][round((39-lat)*3600),round((lon%1)*3600)]))
for j,c in enumerate(['485e73','64798b','8091a3','96a4af','b2b6c0']):
 mat('R'+str(j),c)
for i,c in enumerate(['e7c9ad','d6c8be','b5bcc1','e8ddd2','c8b6ac','9da6af','687f91','526674','a8897d','556860','d5d9d9','f7edda']):
 mat('C'+str(i),c)
# Compress depth but retain angular relief. Height sampled in 60 m increments.
angles=np.linspace(-2.02,1.77,900)
for band,(near,far,radius) in enumerate([(2100,5700,5010),(5700,8800,5490),(8800,14700,6020),(14700,22800,6540)]):
 prev=None
 for a in angles:
  z=max((elevation(a,r)-18)/r for r in range(near,far,60))*radius
  h=max(4,z)
  ridge=[(radius*cos(a),radius*sin(a),-7),(radius*cos(a),radius*sin(a),h)]
  if prev:face([prev[0],ridge[0],ridge[1],prev[1]],'R'+str(min(4,band+(h-prev[1][2]>1))))
  prev=ridge
bake('Sirtlar')
# Reconstruct the nearest opposite OSM shoreline along each view ray.
segs=json.load(open(S/'Maps/Alsancak.json'))['opposite']
points=[(atan2(y,x),hypot(x,y)) for seg in segs for x,y in seg if hypot(x,y)>1960 and x>0]
lamps=[]
for a in np.arange(-1.86,1.69,.005):
 shore=min((r for b,r in points if abs(a-b)<.035),default=4900)
 r=min(4200,shore*.79)
 for j in range(3):
  if random.random()<.1:continue
  b=a+U(-.0017,.0017);d=r+j*96+U(0,38)
  x,y=d*cos(b),d*sin(b)
  w=U(14,31);h=U(13,34)+j*9+9*sin(b*21)+max(0,cos(b*9))*j*14
  if j and random.random()<.044:h*=1.8
  k='C'+str(random.randrange(6))
  box(x,y,h/2-2,19,w,h,k,b)
  if j==0 or h>42:
   box(x,y,h-1,12,w*.54,5,'C5',b)
   for z in np.arange(5,h-2,6.8):
    box(x-9.6*cos(b),y-9.6*sin(b),z,.5,w*.87,2.65,'C6',b)
    if random.random()<.19:lamps.append((x-10*cos(b),y-10*sin(b),z,b))
  if j==0:
   box(x-16*cos(b),y-16*sin(b),1,8,w,6,'C9',b)
   if random.random()<.56:lamps.append((x-21*cos(b),y-21*sin(b),5,b))
bake('KorfezEvleri')
mat('Amber','ffc173');mat('Beyaz','ffe4c9')
for x,y,z,b in lamps:box(x,y,z,.93,U(1.6,4.2),1.75,pick(['Amber','Amber','Beyaz']),b)
bake('RihtimIsik')
