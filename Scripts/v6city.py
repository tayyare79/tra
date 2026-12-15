"""Run with blender -b -P Scripts/v6city.py -- Izmir export 1920 1"""
from pathlib import Path
exec(Path(__file__).with_name('scene.py').read_text().split("if name=='Saat':")[0].replace("S/'Models'","S/'V6'"))
exec((R/'Scripts/v6route.py').read_text())
(S/'V6').mkdir(exist_ok=True)
exec((R/'Scripts/bench.py').read_text())
for k in 'Cam Vitrin Parke Cimen Siva0 Siva1 Siva3 Siva4 Siva5 Siva6 Gri Koyu Bordo Kiremit Kirmizi Sari Bisiklet Branda Lacivert Lif Dal0 Dal1 Dal2 Dal3 Kabuk Kiyicam Bronz Bazalt Turkuaz Patina Fildisi Ada Zeytin Golge Mermer'.split():
 mat(k,'ffffff',sz={'Parke':1.66,'Cimen':2.4}.get(k,3.5))
exec('def sign'+(R/'Scripts/kordon.py').read_text().split('def sign')[1].split("sign('Köz'")[0])
def ring(x,s,z,r,w,k,n=128):
 for i in range(n):
  face([(x+d*cos(t*2*pi/n),s+d*sin(t*2*pi/n),z) for t,d in [(i,r),(i,r+w),(i+1,r+w),(i+1,r)]],k)
for i in range(235,680):
 def strip(a,b,z,k):
  face([(a(i),i,z),(b(i),i,z),(b(i+1),i+1,z),(a(i+1),i+1,z)],k)
 def r(a):return lambda s:road(s)+a
 def c(a):return lambda s:coast(s)+a
 strip(r(-108),r(-2.61),.11,'Tas')
 strip(r(-2.61),r(5.35),0,'Parke' if i<575 else 'Tas')
 strip(r(5.35),r(15),.09,'Tas')
 strip(r(15),c(-14),.09,'Cimen' if any(a<=i<b for a,b in gardens) else 'Tas')
 strip(c(-14),c(-9),.09,'Tas')
 strip(c(-9),c(-6),.096,'Bisiklet')
 strip(c(-6),c(0),.12,'Tas')
 for t in [-2.61,5.35]:
  strip(r(t-.16),r(t+.16),.118,'Beton')
 for t in [-9,-6]:strip(c(t-.06),c(t+.06),.126,'Beyaz')
 x,y=coast(i),coast(i+1)
 box((x+y)/2,i+.5,-.36,.58,hypot(y-x,1)+.01,1.03,'Beton',-atan2(y-x,1))
 if 438<=i<570:
  if i%5<3:strip(r(.71),r(.82),.017,'Beyaz')
  for t in (-2.36,5.08):strip(r(t),r(t+.1),.015,'Beyaz')
 if i in [262,315,382,438,492,565]:
  for j in range(13):box(road(i)-2.3+j*.58,i,.021,.32,3.7,.017,'Beyaz')
 if i%6==0:
  strip(c(-7.53),c(-7.47),.115,'Beyaz')
for x,y,r in [(17,292,6),(12,409,6.4),(6.5,610,8)]:
 for rad,w in [(r,.42),(r+1,.1),(r+4,.21),(r+4.37,.11),(r+8,.44)]:
  ring(x,y,.137,rad,w,'Bazalt')
 for i in range(16):
  a=pi*i/8
  box(x+cos(a)*(r+4),y+sin(a)*(r+4),.127,7.96,.11,.013,'Mermer',a)
for i in range(18):
 box(-19+i*3,671,.48,2.96,.74,.8,'Beton')
 box(-19+i*3,671,.95,2.9,.62,.35,'Zeytin')
# Continue the skyline beyond the barrier.
for j in range(4):
 for i in range(17):
  h=U(7,16)+j*2
  x=-103+i*10;y=707+j*20
  box(x,y,h/2,10,16,h,pick(['Siva0','Siva4','Siva1']))
  if j<2:
   box(x,y,h,10.35,16.3,.38,'Kiremit')
   for t in range(2,int(h)-1,3):
    for l in [-3,0,3]:box(x+l,y-8,t,2,.12,1.7,'Cam')
    box(x,y-8,t-1,9.97,.58,.17,'Fildisi')
flush('KiyiHat')
# No statue geometry or derived crown.
# Republic Tree, stepped apron and sculptural crown.
x,s=17,292
for j in range(4):pole(x,s,.14+j*.17,.17,5.9-j*.92,'Mermer',80)
pole(x,s,.82,7.6,1.22,'Fildisi',12,1.04)
for z in [.85,1.1,2.68,2.81,4.63,4.74,7.99,8.18]:
 pole(x,s,z,.096,1.32-.018*z,'Mermer',16)
for i in range(32):
 a=2*pi*i/32
 for z in (1.75,3.42):
  u,v=x+1.16*cos(a),s+1.16*sin(a)
  pole(u,v,z-.54,.92,.114,'Mermer',7,.18)
  pole(u,v,z+.39,.28,.14,'Mermer',7,.11)
  rod((u,v,z+.17),(u-.21*sin(a),v+.21*cos(a),z+.51),.073,'Mermer')
for j in range(3):pole(x,s,8.28+j*.19,.21,1.18+j*.39,'Bronz',12,1.6+j*.42)
pole(27,282,.1,1.25,.76,'Mermer',32)
pole(27,282,1,26,.206,'Krom',24,.113)
pole(27,282,27,.28,.182,'Krom',24,.07)
flush('CumhuriyetAgaci')
# Use measured OSM frontage spans as modules, reserving view corridors between blocks.
shops={p['ad'] for p in osm['dukkanlar'] if p['tur'] in ('restaurant','fast_food','cafe')}
walls=[]
def block(y0,y1,area,mode):
 src=sorted(osm['binalar'],key=lambda p:math.dist(p['xy'][0],points[anchors[area][0]]))
 y=y0
 for b in src:
  if y>=y1:break
  lengths=[math.dist(p,q) for p,q in zip(b['xy'],b['xy'][1:])]
  if not lengths or not 12<max(lengths)<32:continue
  w=min(y1-y,max(lengths))
  if y1-y-w<11:w=y1-y
  s=y+w/2
  x=road(s)-U(10,13) if area!=2 else -24
  if mode=='hotel':x-=6
  walls.append((x,y,y+w))
  count=round(w/2.97)
  floor=3.18
  levels=pick([2,3,4] if mode=='market' else [9,10,11] if mode=='hotel' else [5,6,7,8])
  h=4.4+floor*levels
  k=pick(['Siva0','Siva1','Siva3','Siva4','Siva5','Siva6'])
  shade=pick(['Bordo','Branda','Turkuaz','Kiremit','Lacivert'])
  box(x-10,s,h/2,20,w,h,k)
  box(x-9,s,h+.18,19,w,.45,'Fildisi')
  box(x-11,s,h+1.1,7,w*.4,2.6,'Siva4')
  box(x-33,s,h*.39,23,w,h*.78,'Siva1')
  box(x+.04,s,2,.14,w-.28,3.9,'Vitrin')
  for j in range(count+1):
   v=y+j*w/count
   box(x+.2,v,2,.46,.25,4,k)
   for f in [.34,.68]:
    if j<count:box(x+.16,v+w*f/count,1.7,.11,.06,3.4,'Grafit')
  box(x+.32,s,3.69,.8,w,.99,shade)
  box(x+.85,s,3.17,1.76,w,.12,'Fildisi')
  if mode in ['market','cafe']:
   for j in range(count*4):
    v=y+(j+.5)*w/(count*4)
    a=shade if j%4 else 'Fildisi'
    box(x+1.45,v,2.96,2.85,w/(count*4),.085,a)
    box(x+2.84,v,2.79,.075,w/(count*4),.36,a)
  for n,(t,txt) in enumerate([(255,'Kordon Cafe'),(332,'Magro'),(377,'Kordon Büfe'),(448,'Margaux'),(512,'Lima'),(640,'Konak Sütlaç Evi'),(657,'Konak Meydan Dönercisi')]):
   if y<=t<y+w:
    assert txt in shops
    sign(txt,(x+.74,s,3.72),pi/2,min(.9,1.21*w/len(txt)))
  glass=mode=='hotel' and s<416
  for l in range(levels):
   z=4.24+l*floor
   box(x+.035,s,z+1.42,.15,w-.12,3.16 if glass else 2.12,'Kiyicam' if glass else 'Cam')
   box(x+.22,s,z+.12,.51,w,.18 if glass else .67,'Krom' if glass else k)
   for j in range(2*count+1):
    t=y+j*w/(2*count)
    box(x+.143,t,z+1.56,.11,.068,3.1,'Grafit' if mode=='office' else 'Beyaz')
    if j<2*count and not glass and U(0,1)<.44:
     a=U(.16,1.8)
     box(x+.13,t+w/(4*count),z+2.44-a/2,.035,w/(2*count)-.06,a,pick(['Gri','Panjur' if 'Panjur' in materials else 'Siva1','Siva0']))
   if mode in ['market','cafe'] and l%3!=2:
    box(x+.69,s,z,1.43,w,.18,'Beyaz')
    for u in [.18,.93,1.07]:box(x+1.34,s,z+u,.053,w,.04,'Grafit')
    for i in range(count*5):box(x+1.33,y+i*w/(count*5),z+.54,.033,.033,1.08,'Grafit')
   if not glass and l<5:
    v=y+1.4+((l*6.45)%(w-3))
    box(x+.42,v,z+2.29,.51,.94,.59,'Beyaz')
    rod((x+.68,v,z+2.29),(x+.71,v,z+2.29),.231,'Gri',16)
  for j in range(count+1):
   v=y+j*w/count
   if mode=='hotel' and not glass or j in (0,count):
    box(x+.24,v,h/2,.64,.33,h,k)
  # reveal detail around exposed corners
  for side in [-1,1]:
   for l in range(levels):
    for t in range(6):box(x-1.8-3.15*t,s+side*w*.5,5.8+l*floor,2.21,.08,1.85,'Cam')
  y+=w+.16
def agave(x,s,h):
 pole(x,s,.11,.18,.66*h,'Lif',16)
 for j in range(32):
  a=j*2.4;d=U(.77,1.15)*h;v=.4+1.4*j/31
  p=[]
  for i in range(6):
   t=i/5;r=d*t*(1.2-j/36);z=.19+d*v*t*(1.35-.4*t)
   for q in [-1,0,1]:
    o=q*d*.094*sin(pi*t**.8)
    p.append((x+r*cos(a)+o*sin(a),s+r*sin(a)-o*cos(a),z+abs(o)*.54))
  for k in range(5):
   for q in (0,1):
    m=k*3+q;face([p[m],p[m+3],p[m+4],p[m+1]],'Patina' if q else 'Ada')
def tree(x,y):
 pole(x,y,.09,4,.153,'Kabuk',12,.08)
 for j in range(11):
  a=j*2.4;d=U(.5,2.2);z=U(3.5,5.6)
  u,v=x+d*cos(a),y+d*sin(a)
  rod((x,y,2.7),(u,v,z),.088,'Kabuk',6,.04)
  for t in range(86):
   b=U(0,2*pi);r=U(.1,1.32);e=U(-1,1)
   l=u+r*cos(b);m=v+r*sin(b);h=z+e;w=U(.12,.29)
   for f in range(5):
    phi=b+f*1.257
    tip=Vector((cos(phi),sin(phi),U(-.9,.6)))*w*1.6
    side=Vector((-sin(phi),cos(phi),U(-.48,.48)))*w*.46
    base=Vector((l,m,h))
    mid=base+tip*.5
    k=pick(['Ada','Zeytin','Golge','Zeytin'])
    B.push([base,mid+side,base+tip,mid-side],[(0,1,2),(0,2,3)],k)
for region,y0,y1,blocks in [
 ('Gundogdu',235,359,[(236,278,0,'cafe'),(284,320,0,'cafe'),(326,359,0,'cafe')]),
 ('Cumhuriyet',359,481,[(359,387,1,'office'),(388,414,1,'hotel'),(420,440,1,'hotel'),(442,481,1,'office')]),
 ('Bulvar',481,571,[(481,525,1,'office'),(530,571,1,'office')]),
 ('Konak',571,680,[(572,606,2,'market'),(615,679,2,'market')])]:
 for b in blocks:block(*b)
 if region=='Konak':
  for i in range(10):tree(-18+7*i,662+U(-4,4))
 if region=='Konak':
  box(-23.6,610.5,5,1,10,1.56,'Bordo')
  sign('KEMERALTI',(-23.04,610.5,5),pi/2,1.05)
  for j in range(8):
   x=-25-j*2.9
   for e in [-1,1]:
    box(x,610.5+4.4*e,2.4,2.87,.48,4.8,'Vitrin')
    box(x,610.5+3.68*e,3.1,2.86,1.72,.35,'Bordo' if j%2 else 'Kumas' if 'Kumas' in materials else 'Sari')
  box(-47,610.5,7,2,11,14,'Siva1')
 for y in range(y0+6,y1,17):
  x=road(y)-3.53
  pole(x,y,.1,7,.095,'Grafit',12,.046)
  rod((x,y,7),(x+2,y,7.3),.051,'Grafit')
  box(x+2,y,7.26,.83,.3,.114,'Grafit')
  box(x+2,y,7.18,.74,.27,.04,'Beyaz')
  seat(coast(y)-11.55,y,pi/2)
  if y<570:tree(road(y)-6.2,y)
  else:tree(-19,y)
 for y in range(y0+2,y1,6):
  if abs(y-409)<26 or 573<y<636:agave(coast(y)-12.94,y,1.1)
 if region=='Cumhuriyet':
  for y in (393,425):
   box(22,y,.34,16,1.68,.56,'Beton')
   box(22,y,.85,15.9,1.66,.72,'Zeytin')
   for j in range(9):agave(14+j*2,y+(-1 if y<409 else 1)*2.6,1.21)
 if region in ('Bulvar','Cumhuriyet'):
  for y in range(max(y0,443),min(y1,562)):
   if abs(y-492)<4 or abs(y-526)<4:continue
   x=road(y)+5.7
   for h in (.25,.91,1.08):box(x,y,h,.055,1.03,.053,'Grafit')
   for j in range(6):pole(x,y+j/6-.5,.1,1,.022 if j else .044,'Grafit',6)
 flush('Blok'+region)
(R/'Source/Kordon/Private/Blok.inl').write_text('// Generated by Scripts/v6city.py\nconstexpr double Cepheler[][3]={\n'+''.join('{%.2f,%.2f,%.2f},\n'%(x*100,-a*100,-b*100) for x,a,b in walls)+'};\n')
