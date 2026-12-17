"""F2: F1'de onaylanan yerleşimden sürüş, yapı, zemin ve akış tabloları.
Python 3.13, Shapely 2.2 ve NetworkX. © OpenStreetMap katkıda bulunanları, ODbL 1.0.
Koordinatlar bu dosyada u,s metre. C++ kayıtları UE X,Y santimetre.
"""
from pathlib import Path
from math import *
from itertools import pairwise,permutations
import os,sys,random,json,re,collections,hashlib,runpy
import networkx as nx
import shapely as sh
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union,nearest_points,substring
from shapely.affinity import rotate,translate
R=Path(__file__).resolve().parents[1]
O=R/'Source/Maps/t38'
if not O.is_dir():O=R/'Kaynak/Referans/genis-izmir/osm'
W=R/'work/t38-f3';W.mkdir(parents=True,exist_ok=True)
C=R/'Source/Kordon/Private'
q,a,b=[json.load(open(O/(x+'.json'))) for x in ('kurye','yerlesim','adaylar')]
# t41 | İki geçiş. İlk geçiş eski geometriye bağlı nesneleri (ağaç, fener, durak, yürüyüş
# hattı, baba, bekleyen yaya, ışık direği) toplar; ikinci geçiş yuvarlatmayı bunlara göre
# sınırlar ki hiçbiri asfaltta kalmasın. Tablolar yalnız ikinci geçişte yazılır.
IKINCI='KORUNAN' in globals()
if not IKINCI:_cikti=sys.stdout;sys.stdout=open(os.devnull,'w')
rng=random.Random(38117)
d={int(k):tuple(v) for k,v in q['dugum'].items()}
nodes=list(d);idx={v:i for i,v in enumerate(nodes)}
edges=list(q['kenar'])
out=['// Scripts/t38_ag.py | © OpenStreetMap contributors, ODbL 1.0 | https://osm.org/copyright']
def table(name,data):
 data=list(data);assert data and len(set(map(len,data)))==1,name
 out.append('constexpr int '+name+'[]['+str(len(data[0]))+']={')
 for i in range(0,len(data),6):
  out.append(''.join('{'+','.join(map(str,row))+'},'for row in data[i:i+6]))
 out.append('};')
def pos(p):return tuple(round(-100*t)for t in p)
def parts(g,kind='Polygon'):
 if g.is_empty:return
 if g.geom_type==kind:yield g
 elif hasattr(g,'geoms'):
  for x in g.geoms:yield from parts(x,kind)
def points(p):
 return list(p.coords)
def lines(g):return parts(g,'LineString')
def ab(p):return tuple(p.coords[0])
def shift(p,angle,x,y=0):
 c,s=cos(angle),sin(angle)
 return (p[0]+x*c-y*s,p[1]+x*s+y*c)
def angle(p,r):return atan2(r[1]-p[1],r[0]-p[0])
def street(e):
 v=[d[e['a']],*e['ara'],d[e['b']]]
 if e['way']=='L1':
  p,r=v
  v=[p,*[shift(p,angle(p,r),dist(p,r)*t,1.4*sin(pi*t))for t in (.25,.5,.75)],r]
 return LineString(v).simplify(.075)
def width(e):
 return {'primary':3.35,'secondary':3.15,'tertiary':3.05,'pedestrian':3.65,'service':2.15,'turn':2.5,'living_street':2.3}.get(e['tur'],2.65)
def coastal(e):return e['way']==762695316
def old(e):return coastal(e) and min(d[e['a']][1],d[e['b']][1])>=-65
def walk(e):return e['tur']=='pedestrian'
g=nx.DiGraph();v=nx.DiGraph()
for e in edges:
 i,j=e['a'],e['b']
 l=street(e)
 g.add_edge(i,j,m=l.length,t=l.length*3.6/e['hiz'],line=l,edge=e)
 if not walk(e) and not coastal(e):v.add_edge(i,j,m=l.length)
assert nx.is_strongly_connected(g) and len(g)==523
main=[e for e in edges if (e['a']<e['b'] or not g.has_edge(e['b'],e['a'])) and not old(e)]
# t41 | Görsel geometri. Mantık (bina, durak, ağaç, yaya, rota) yukarıdaki
# kırık eksenleri ve ribbon() çıktısını kullanmayı sürdürür; rastgele akış
# değişmez. Zemin, bordür ve şerit çizgisi aşağıdaki yuvarlatılmış takımdan
# üretilir. Ayrıntı: docs/GENIS_IZMIR.md, t41 gerçekçilik.
def _sapma(e,f,n):
 a=points(street(e));c=points(street(f))
 pa=a[-2] if e['b']==n else a[1]
 pb=c[1] if f['a']==n else c[-2]
 t=degrees(angle(pa,d[n])-angle(d[n],pb))
 return abs((t+180)%360-180)
def zincirler(esik=50.):
 komsu=collections.defaultdict(list)
 for i,e in enumerate(main):
  komsu[e['a']].append(i);komsu[e['b']].append(i)
 es={}
 for n,ids in komsu.items():
  aday=[]
  for x in range(len(ids)):
   for y in range(x+1,len(ids)):
    e,f=main[ids[x]],main[ids[y]]
    if walk(e)!=walk(f):continue
    k=_sapma(e,f,n)
    if k<esik:aday.append((k-(8 if e['way']==f['way'] else 0),ids[x],ids[y]))
  dolu=set()
  for k,x,y in sorted(aday):
   if x in dolu or y in dolu:continue
   dolu|={x,y};es[(x,n)]=y;es[(y,n)]=x
 gorulen=set();sonuc=[]
 for i in range(len(main)):
  if i in gorulen:continue
  bas,n=i,main[i]['a'];iz={i}
  while (bas,n) in es and es[(bas,n)] not in iz:
   bas=es[(bas,n)];iz.add(bas)
   n=main[bas]['a'] if main[bas]['b']==n else main[bas]['b']
  sira=[];k=bas
  while True:
   e=main[k];ters=e['b']==n
   sira.append((k,ters));gorulen.add(k)
   n=e['a'] if ters else e['b']
   if (k,n) not in es or es[(k,n)] in gorulen:break
   k=es[(k,n)]
  sonuc.append(sira)
 return sonuc
def _yay(a,b,c,r,step):
 t1,t2=angle(a,b),angle(b,c)
 th=(t2-t1+pi)%(2*pi)-pi
 h=abs(th)/2;sgn=1 if th>0 else -1
 p0=shift(b,t1,-r*tan(h));cen=shift(p0,t1,0,sgn*r)
 m=max(2,ceil(abs(th)/step))
 return [(cen[0]+r*cos(t1-sgn*pi/2+th*k/m),cen[1]+r*sin(t1-sgn*pi/2+th*k/m))for k in range(m+1)]
def yuvarla(v,kapali=False,rmax=24.,step=radians(3.),cut=.6):
 """İç köşeleri daire yayıyla yuvarlar. Açık zincirde uçlar sabit kalır.
 cut: eksenin eski köşeden en çok uzaklaşabileceği mesafe (m)."""
 n=len(v)
 if n<3:return list(v)
 out=[] if kapali else [v[0]]
 for i in (range(n) if kapali else range(1,n-1)):
  a,b,c=v[i-1],v[i],v[(i+1)%n]
  th=(angle(b,c)-angle(a,b)+pi)%(2*pi)-pi
  if abs(th)<radians(1.):out.append(b);continue
  h=abs(th)/2
  la=dist(a,b)*(.5 if kapali or i>1 else .92)
  lc=dist(b,c)*(.5 if kapali or i<n-2 else .92)
  r=min(rmax,min(la,lc)/tan(h),cut/(1/cos(h)-1))
  out.extend(_yay(a,b,c,r,step))
 return out+[out[0]] if kapali else out+[v[-1]]
zincir=zincirler()
yol_eski=unary_union([street(e).buffer(width(e),quad_segs=4)for e in main if not walk(e)])
korunan=unary_union([sh.MultiPoint(KORUNAN['nokta']).buffer(.42),*[LineString(l).buffer(.3)for l in KORUNAN['cizgi']]]) if IKINCI else Polygon()
if IKINCI:sh.prepare(korunan)
def parcala(line,sira,kapali):
 r={}
 for k,ters in sira:
  l=street(main[k])
  u0,u1=line.project(Point(l.coords[0])),line.project(Point(l.coords[-1]))
  lo,hi=min(u0,u1),max(u0,u1)
  if hi-lo<.01:r[k]=line
  elif kapali and hi-lo>line.length/2:r[k]=unary_union([substring(line,hi,line.length),substring(line,0,lo)])
  else:r[k]=substring(line,lo,hi)
 return r
gv=[None]*len(main);zhat=[];zuye=[None]*len(main);kisilan=0
for no,sira in enumerate(zincir):
 pts=[]
 for k,ters in sira:
  c=points(street(main[k]))
  if ters:c=c[::-1]
  pts.extend(c if not pts else c[1:])
 kapali=len(sira)>2 and dist(pts[0],pts[-1])<.01
 # Eksen kayması korunan bir nesneyi asfalta düşürüyorsa payı küçült; gerekirse kırık eksende kal.
 for cut in (.6,.3,.12,0.):
  if cut:line=LineString(yuvarla(pts[:-1],True,cut=cut) if kapali else yuvarla(pts,cut=cut))
  else:line=LineString(pts)
  parca=parcala(line,sira,kapali)
  if korunan.is_empty or walk(main[sira[0][0]]):break
  kazanc=unary_union([parca[k].buffer(width(main[k]),quad_segs=8)for k,_ in sira]).difference(yol_eski)
  if not kazanc.intersects(korunan):break
  kisilan+=cut==.6
 zhat.append(line)
 for k,ters in sira:gv[k]=parca[k];zuye[k]=no
print('t41 zincir',len(zincir),'kapalı',sum(z.is_ring for z in zhat),'payı kısılan',kisilan,'en büyük eksen kayması',round(max(gv[k].hausdorff_distance(street(e))for k,e in enumerate(main)),3))
def ribbon_v(pad,mode=None,segs=16):
 return unary_union([gv[k].buffer(width(e)+pad,quad_segs=segs)for k,e in enumerate(main) if mode is None or walk(e)==mode])
def kose_yuvarla(yol,rmax=2.4,segs=16):
 """Yol dışındaki adaların keskin dışbükey köşelerini tek tek yuvarlar. Genel açma
 kullanılmaz: dar refüj, ada ucu ve iki yol arasındaki yaya boynu olduğu gibi kalır.
 Köşe en çok 0,6 m (dik açıda 1,0 m) geri çekilir; sivri uçta yarıçap küçülür.
 Dilim korunan bir nesneye değiyorsa yarıçap yarıya iner, gerekirse köşe keskin kalır.
 Dönüş: yola eklenecek dilimler, yuvarlanan ve keskin bırakılan köşe sayısı."""
 dolgu=[];yuvarlanan=keskin=0
 for p in parts(yol.envelope.buffer(60).difference(yol)):
  # Kırıntılar ile üstünde nesne olmayan 8 m²'den küçük ya da iğne (iç yarıçapı 30 cm altı) adalar yola katılır.
  if p.area<1.5 or (not p.intersects(korunan) and (p.area<8 or (p.area<40 and sh.maximum_inscribed_circle(p).length<.3))):dolgu.append(p);continue
  # Köşeler 3 cm sadeleştirilmiş halkada aranır (çift köşe tek sayılsın); kesim özgün adada yapılır.
  ps=sh.orient_polygons(p.simplify(.03))
  for ring in [g0 for q1 in parts(ps)for g0 in [q1.exterior,*q1.interiors]]:
   c=points(ring)[:-1];n=len(c)
   boy=[dist(c[i],c[(i+1)%n])for i in range(n)]
   sap=[((degrees(angle(c[i],c[(i+1)%n])-angle(c[i-1],c[i]))+180)%360-180)for i in range(n)]
   sert=[i for i in range(n) if sap[i]>25 and min(boy[i-1],boy[i])>.02]
   for j,i in enumerate(sert):
    # Komşu keskin köşeye kadar olan kenar boyu: iki köşe aynı kenarı paylaşmasın.
    once=sert[j-1];sonra=sert[(j+1)%len(sert)]
    k=i;geri=0.
    while k!=once or geri==0:
     k=(k-1)%n;geri+=boy[k]
     if k==once or geri>30:break
    k=i;ileri=0.
    while True:
     ileri+=boy[k];k=(k+1)%n
     if k==sonra or ileri>30:break
    d=radians(sap[i]);ic=pi-d
    # Geri çekilme payı: dik köşede 1,0 m, sivrildikçe 0,6 m. İğne uçta, ucun 35 cm'den
    # dar kısmı kadar (en çok 2,5 m) daha kesilebilir; 5 dereceden sivri uç keskin kalır.
    pay=max(min(1.,max(.6,.6+.4*(degrees(ic)-60)/30)),min(2.5,.35/(2*tan(ic/2))))
    pay=min(pay,max(.6,.25*sqrt(p.area)))  # küçük adada uçlar adanın boyuna göre daha az kesilir
    r=min(rmax,pay/(1/sin(ic/2)-1),.48*min(geri,ileri)/tan(d/2))
    v=Point(c[i]);tamam=False
    while r>=.12:
     tl=r*tan(d/2)
     yerel=p.intersection(v.buffer(tl+2*r+.8))
     acik=yerel.buffer(-r,quad_segs=segs).buffer(r,quad_segs=segs)
     # Dilim köşe çevresinde aranır; yerel dairenin kenarındaki açma artıkları dışarıda kalır.
     dilim=[q0 for q0 in parts(p.intersection(v.buffer(tl+.6*r+.35)).difference(acik)) if q0.distance(v)<.05]
     if not dilim:break
     dilim=unary_union(dilim)
     # Dilim, ideal köşe diliminden (r²(tan(d/2)-d/2)) belirgin büyükse yarıçap yerel
     # genişliğe sığmıyor demektir: dar dil ya da küçük ada yenmesin, yarıçapı küçült.
     if dilim.area>1.6*r*r*(tan(d/2)-d/2)+.05:r*=.7;continue
     if not korunan.is_empty and dilim.intersects(korunan):r*=.5;continue
     dolgu.append(dilim);tamam=True;break
    yuvarlanan+=tamam;keskin+=not tamam
 return unary_union(dolgu),yuvarlanan,keskin
# The end of the current 235-680 m shoreline continues on the same grid.
uz=[tuple(float(n)/100 for n in re.findall(r'-?\d+\.\d+',s)) for s in (C/'Uzanti.inl').read_text().splitlines() if s.startswith('{') and '.' in s]
last=1664363263
for s in list(range(316,671,5))+[670]:
 n=-s;d[n]=(-uz[s-235][0],s);idx[n]=len(nodes);nodes.append(n)
 for i,j in [(last,n),(n,last)]:
  edges.append(dict(a=i,b=j,way=762695316,ara=[],tur='residential',hiz=25))
 last=n
table('Dugum',(pos(d[n]) for n in nodes))
rows=[];via=[]
for e in edges:
 l=street(e)
 rows.append((idx[e['a']],idx[e['b']],e['hiz'],round(100*width(e)),len(via),len(l.coords)-2,round(l.length*100),int(coastal(e))))
 via.extend(pos(p) for p in points(l)[1:-1])
table('Kenar',rows);table('Ara',via)
stops=[]
for i,z in enumerate(q['durak']):
 n=z['id'];p=d[n];e=next(iter(g[n].values()))['edge']
 theta=angle(p,points(street(e))[1])
 # T1 and T6 are junctions. Use the shoulder beyond the crossing.
 r={6:(115.4,-124.6),11:(300.5,401.5),12:(279.9,454.6),13:(353.65,562.15)}.get(i,shift(p,theta,0,(width(e)+.24)*(-1 if i in [2,7]else 1)))
 stops.append(r)
 print(z['kod'],z['ad'],tuple(round(k,2)for k in r),round(dist(r,p),2))
table('Durak',((*pos(r),idx[z['id']]) for r,z in zip(stops,q['durak'])))
assert all(nx.has_path(g,p['id'],r['id'])for p,r in permutations(q['durak'],2))
print('durak 182, sipariş',sum(dist(p,r)>60 for p in stops[:6]for r in stops[6:]))
# Physical curb-to-curb sections. Alongside a median, use the OUTER edges
# of both carriageways. Approach poles stay on the correct side of the road.
signal=[]
def crossing(i,arm,p,t,lo,hi,both=False):
 center=shift(p,radians(t),0,(hi+lo)/2)
 w=round(50*(hi-lo))
 for reverse in range(1+both):
  print('ışık',i,arm,t+180*reverse,center,w)
  signal.append((*pos(center),round((t+180*reverse)*100),w,i-1,arm,reverse))
crossing(1,0,(280.86,78.68),-83,-3.35,3.35)
crossing(2,0,(271.04,115.65),73,-3.35,3.35)
crossing(3,0,(291.60,280.80),-2,-6.24,3.18,True)
crossing(4,0,(226.70,294.80),-23,-5.36,3.16,True)
crossing(5,0,(298.50,336.06),9,-2.65,2.65)
crossing(5,1,(303.48,330.55),82,-3.35,3.35)
crossing(6,0,(315.60,385.00),-38,-9.10,3.80,True)
crossing(6,1,(338.70,377.50),4.6,-3.05,3.05,True)
crossing(7,0,(265.08,442.31),111,-3.35,3.35)
table('Isik',signal)
# Separate directed rings for vehicles. No pedestrian-only segments.
v=v.subgraph(max(nx.strongly_connected_components(v),key=len)).copy()
def circuit(p,r):
 def near(x):return min(v,key=lambda n:dist(d[n],x))
 j,k=near(p),near(r)
 path=nx.shortest_path(v,j,k,weight='m')+nx.shortest_path(v,k,j,weight='m')[1:]
 pts=[]
 for u,h in pairwise(path):
  e=g[u][h]['edge']
  assert not walk(e)
  pts.extend(points(street(e))[:-1])
 return LineString(pts+[pts[0]]),path
cycles=[];flow=[]
for origin,target,count in [
 ((275,131),(305,337),7),((300,395),(354,566),6),((275,131),(385,-42),6),
 ((227,295),(128,1),6),((115,-154),(172,1),4)]:
 l,path=circuit(origin,target)
 print('çevrim',round(l.length),len(set(path)),len(path)-1)
 cycles.append((len(flow),len(l.coords),count))
 flow.extend(pos(z)for z in points(l))
table('Cevrim',cycles);table('AkisNokta',flow)
# Reference pilots are independent of the player's live routing.
tests=[];steps=[]
for z in q['deneme']:
 ids=z['id']
 tests.append((len(steps),len(ids)))
 steps.extend((idx[k],)for k in ids)
table('Pilot',tests);table('Adim',steps)
# Public streets and a continuous kerb. All building cuts use the same union.
def ribbon(pad,mode=None):
 return unary_union([street(e).buffer(width(e)+pad,quad_segs=4) for e in main if mode is None or walk(e)==mode]).simplify(.055)
road=ribbon(0,False);ped=ribbon(0,True).difference(road)
side=ribbon(2.25);limit=ribbon(2.5)
road_v=ribbon_v(0,False)
dolgu,yuvarlanan,keskin=kose_yuvarla(road_v)
road_v=unary_union([road_v,dolgu.buffer(.002)]).simplify(.008)
print('t41 köşe yuvarlanan',yuvarlanan,'keskin bırakılan',keskin)
allroad=unary_union([street(e)for e in main]);pointsOfInterest=sh.MultiPoint(stops)
dis=Polygon(a['dis']).buffer(0).simplify(.08)
park=Polygon(a['park']).buffer(0).difference(limit.buffer(.65)).simplify(.4)
# Gar wings, canopies and clock are measured in their local facade coordinates.
def station(x,y):return shift((295.7,130),radians(-10),-x,y)
gar=Polygon([station(x,y)for x,y in [(.9,-47),(-25,-47),(-25,67),(-5,67),(-1,46),(.9,18)]]).buffer(.4)
port=LineString([(301.88,15.66),(310.37,8.81),(329.29,-8.79),(332.65,-12.46),(341.71,-21.36),(380.09,-54.54)])
quay=Polygon([*port.coords,(415,-92),(270,-117),(274,12)])
port_v=LineString(yuvarla(points(port)))
portwalk=port_v.offset_curve(-2.32)

coast=[(-51.38,-65),(-51.38,-87),(-45,-128),(-30,-167),(-9,-194),(31,-216),(78,-227),(111,-228),(154,-219),(196,-199),(232,-175),(311,-149),(402,-119),(581,-82),(790,-71),(1540,-60)]
shore=LineString(coast)
north=Polygon(coast+[(1540,1100),(-51.38,1100)])
oldArea=unary_union([box(-110,-65,12,235),box(-110,235,12,670)])
# Open lots. Place bays in oriented rows with a clear centre aisle and keep a
# separate connector to the closest non-pedestrian road even for point features.
traffic=unary_union([street(e)for e in main if not walk(e)])
lots=[];cars=[];entries=[];spaces=[];barriers=[];connect=[];booths=[]
for k,(p,goal) in enumerate(zip(a['otopark'],[20,16,30,18,5,5,4,8])):
 z=Polygon(p['alan']).buffer(0) if p['alan'] else box(p['us'][0]-8,p['us'][1]-7,p['us'][0]+8,p['us'][1]+7)
 z=max(parts(z.difference(side)),key=lambda m:m.area)
 center=z.representative_point()
 exitPt,foot=nearest_points(traffic,center)
 gate=LineString([exitPt,foot])
 gate=LineString([ab(exitPt),ab(gate.interpolate(min(gate.length,gate.distance(z)+gate.length)))])
 inter=gate.intersection(z)
 entry=ab(next(lines(inter)).interpolate(0))
 theta=angle(ab(exitPt),entry)
 s=shift(entry,theta,1.5)
 conn=LineString([ab(exitPt),s,ab(center)]).buffer(2.9)
 connect.append(conn);lots.append(z)
 entries.append((*pos(s),round(degrees(theta)*100),k))
 best=[];angle0=0
 for deg in range(0,180,10):
  area=rotate(z.difference(conn),-deg,origin=ab(center))
  prep=sh.prepare(area);x,y=center.x,center.y
  l,bottom,h,top=area.bounds
  for offset in (-4,0,4):
   sample=[]
   for j in range(floor((bottom-y)/16)-1,ceil((top-y)/16)+1):
    for sign in (-1,1):
     yy=y+j*16+offset+5.5*sign
     if not bottom+2.3<yy<top-2.3:continue
     for m in range(floor((l-x)/2.55),ceil((h-x)/2.55)+1):
      xx=x+m*2.55
      if area.contains(box(xx-1.24,yy-2.47,xx+1.24,yy+2.47)) and z.covers(Point(shift(ab(center),radians(deg),xx-x,yy-y-5.5*sign))):
       sample.append((shift(ab(center),radians(deg),xx-x,yy-y),deg+90*sign))
   if len(sample)>len(best):best=sample;angle0=deg
 rng.shuffle(best)
 for j,(r,t) in enumerate(best[:goal+4]):
  spaces.append((*pos(r),t))
  if j<goal:cars.append((*pos(r),t+(180 if rng.random()<.45 else 0),rng.randrange(4),k))
 print('P'+str(k+1),'alan',round(z.area),'araç',min(goal,len(best)),'giriş',tuple(round(v,1)for v in s),'yol',ab(exitPt))
table('Araba',cars);table('Goz',spaces);table('Giris',entries)
# Paved surface and pavements are triangulated once, including holes at bends.
tarmac=unary_union(lots+connect).difference(road).simplify(.04)
public=unary_union([side,unary_union(lots+connect).buffer(.55)]).simplify(.065)
walkway=public.difference(unary_union([road,ped,tarmac]))
# t41 | Görsel karşılıklar. Kaldırımın bina tarafı eski sınırı da kapsar.
public_v=unary_union([public,ribbon_v(2.25)]).simplify(.01)
ped_v=ribbon(0,True).difference(road_v)
tarmac_v=unary_union(lots+connect).difference(road_v).simplify(.02)
walkway_v=public_v.difference(unary_union([road_v,ped_v,tarmac_v]))
triangles=[];rails=[]
def tris(z):
 for p in parts(z):
  if p.area<.002:continue
  for t in sh.constrained_delaunay_triangles(p).geoms:
   if t.area>.0001:
    yield tuple(k for pt in list(sh.orient_polygons(t).exterior.coords)[:3] for k in pos(pt))
def floorzone(area,mat):
 for tri in tris(area.buffer(0)):
  triangles.append((*tri,mat))
def stroke(line,kind,gap=0):
 for p,r in pairwise(line.coords):
  if dist(p,r)>.04:rails.append((*pos(p),*pos(r),kind))
def fence(z,kind):
 # Bordür zincirleri birleşik gider; C++ ardışık satırları gönyeli örer.
 if kind==0:z=sh.line_merge(z)
 for line in lines(z):stroke(line,kind)
# Cut pavement where the existing Kordon streets take over. Leave the ramps
# flush across all five junctions. The meadows, dock and sea share a long seam.
clip=unary_union([box(-150,-65,2.6,235),box(-150,235,3.5,680)])
for kind,z in enumerate([road_v,ped_v,tarmac_v,walkway_v]):floorzone(z.difference(clip),kind)
fence(road_v.boundary.difference(clip.buffer(.1)).intersection(walkway_v.buffer(.035)).difference(unary_union(connect)),0)
floorzone(park,4)
floorzone(portwalk.buffer(.81,cap_style=2,quad_segs=16).intersection(road_v),9)
for off in [-.81,.81]:
 floorzone(portwalk.offset_curve(off).buffer(.055,cap_style=2,quad_segs=16).intersection(road_v),10)
# Forecourt paving ends flush with the three gates and station curb.
apron=Polygon([station(x,y)for x,y in [(1,-46),(22,-46),(23,23),(14,56),(-4,56)]]).union(gar)
floorzone(apron.difference(public),6)
floorzone(box(-67.1,116.5,-42.6,141.5),11)

# Gates on the inset fence. Orient local +X toward the street.
gates=[]
for origin,outside,span in [((303.14,400.07),(288,389),22),((286,455.46),(268,454),19),((365.75,562.33),(367,581),34)]:
 p=nearest_points(park.boundary,Point(origin))[0]
 t=angle(ab(p),outside)
 # Check full projecting wings against both roads turning around the park.
 reserve=[7.5,1.55,9.5][len(gates)]
 p=Point(shift(ab(p),t,-reserve))
 gates.append([*ab(p),degrees(t),span])
 print('kapı',gates[-1])
cuts=unary_union([LineString([(x,y),shift((x,y),radians(t),14)]).buffer(w/2+1)for x,y,t,w in gates])
fence(park.boundary.difference(cuts),2)
for x,y,t,w in gates:
 path=LineString([shift((x,y),radians(t),z) for z in [-46,15]])
 floorzone(path.buffer(w*.42,cap_style=2).difference(public),6)

# Only the combined exterior (no site detail).
gate=dis.exterior.interpolate(dis.exterior.project(Point(38,344)))
fence(dis.boundary.difference(gate.buffer(2.45)),3)
dg=angle(ab(dis.exterior.interpolate(dis.exterior.project(gate)-2)),ab(dis.exterior.interpolate(dis.exterior.project(gate)+2)))
print('kapalı kapı',ab(gate),degrees(dg))
# Quay paving and remote ground. The original water covers the bay west of u=-10.
floorzone(north.difference(box(-140,-65,2.55,680)),5)
# Roll the southern promenade behind Konak. Keep the old ground untouched.
south=LineString([(-61,680),(-65,702),(-71,725),(-87,746),(-133,794),(-195,877),(-226,1100)])
tail=Polygon([*south.coords,(-51.38,1100),(-51.38,680)])
floorzone(tail,5);stroke(south,4)
floorzone(south.buffer(9).intersection(tail),6)
floorzone(south.buffer(32).difference(south.buffer(9)).intersection(tail),4)
continuation=LineString([(0,680),(-.3,689),(-2,698),(-5,711),(-14,728),(-55,765),(-78,807),(-125,885)])
floorzone(continuation.buffer(3.3,cap_style=2),0)
floorzone(continuation.buffer(5.8,cap_style=2).difference(continuation.buffer(3.3)),3)

floorzone(shore.buffer(45).intersection(north).difference(box(-150,-65,100,0)),4)
floorzone(shore.buffer(8).intersection(north).difference(box(-150,-65,100,0)),6)
floorzone(shore.buffer(11.25).difference(shore.buffer(8.15)).intersection(north).difference(box(-150,-65,100,0)),7)
stroke(shore,4)
# A second copy of the existing bay material underlies the entire coast.
# Decorative commercial service entrance beyond the L1 loop.
outside=LineString([(380.09,-54.54),(398,-66),(427,-72),(465,-72),(512,-65),(551,-58)])
floorzone(outside.buffer(4).difference(public),0)
floorzone(outside.buffer(6).difference(outside.buffer(4)).difference(public),3)
# A continuous setback for sidewalk, loading access and trees, also on the
# non-driveable continuation. Keep the rest of the seeded parcels stable.
service_clear=outside.buffer(8.6,join_style=2)
stores=[]
for j in range(4):
 origin=(401+34*j,-106+7*j)
 a0=atan2(7,34)
 stores.append(Polygon([shift(origin,a0,x,y)for x,y in [(0,0),(31,0),(31,8.7),(0,8.7)]]))
table('Ambar',((*pos(t.exterior.coords[0]),*pos(t.exterior.coords[1]))for t in stores))
# Additional pedestrian side paths and loading bays.
blocks=[];faces=[];roofs=[];built=[];catalog=[]
def building(p,osm=0,levels=None,far=0):
 if not p.is_valid or p.interiors or p.area<21 or p.buffer(-1.45).is_empty:return False
 if not far and built:
  blockers=[k for k in built if p.intersects(k)]
  if blockers:
   p=max(parts(p.difference(unary_union(blockers).buffer(.05))),key=lambda r:r.area,default=None)
   if p is None or p.interiors or p.area<21 or p.buffer(-1.45).is_empty:return False
 if p.intersects(service_clear):
  p=max(parts(p.difference(service_clear)),key=lambda r:r.area,default=None)
  if p is None or p.interiors or p.area<21 or p.buffer(-1.45).is_empty:return False
 z=sh.orient_polygons(p)
 pts=list(z.exterior.coords)
 if len(pts)>24:return False
 typ=rng.choices(range(8),[23,16,17,8,9,7,6,14])[0]
 if levels and int(levels)==2:typ=rng.choice([4,5,6])
 if levels and int(levels)>10:typ=1
 n=int(levels or rng.choice(((5,6,7),(5,6,7),(4,5,6),(6,7),(2,),(2,3),(2,3),(2,3,4))[typ]))
 # Keep the random stream fixed. Clipped remnant plots cannot support the
 # proportions of a broad, seven-storey bay with blank 3 m party walls.
 pitch=0 if n==26 else rng.randint(291,313)
 if not far and not levels:
  slim=2*z.area/z.length
  if slim<2.85 or z.area<46:n=min(n,2 if z.area<37 else 3)
  elif slim<3.6:n=min(n,4)
 height=7815 if n==26 else 395+(n-1)*pitch
 base=len(faces)
 for u,s in pairwise(pts):
  theta=angle(u,s)
  mid=shift(u,theta,dist(u,s)*.5)
  # A shorter line to a street outside the polygon marks an exposed face.
  outside=Point(shift(mid,theta,0,-.6))
  clear=outside.distance(public)
  front=(not far and clear<9 and Point(mid).distance(public)>clear and dist(u,s)>2.35)
  faces.append((*pos(u),*pos(s),int(front)))
 blocks.append((base,len(faces)-base,height,n,typ,far))
 roofs.extend((*t,height)for t in tris(z))
 built.append(z)
 catalog.append(dict(osm=osm,kat=n,tahmin=not levels,tip=chr(65+typ),uzak=far,iz=pts))
 return True
# Clearance envelope includes the existing row, forecourt and gates.
reserved=unary_union([box(-130,-65,34.5,235),box(-130,235,59,680),dis.buffer(.65),park,gar,public.buffer(.2),shore.buffer(12),cuts,box(305,-185,800,-83),quay,apron])
allowed=north.difference(reserved)
sh.prepare(public)
for f in sorted(b['aday'],key=lambda x:not x['kat']):
 p=Polygon(f['iz'])
 if not p.is_valid:continue
 for z in sorted(parts(p.intersection(allowed)),key=lambda x:-x.area):
  if z.area<.34*p.area or z.distance(public)>12:continue
  if building(z.buffer(-.035,join_style=2).simplify(.10),f['way'],f['kat']):break
print('OSM',len(blocks),sum(not f['tahmin']for f in catalog))
# Respect cadastral cuts first. Fill gaps with separate, scaled row houses.
def occupied():return unary_union(built).buffer(.18,quad_segs=1)
occupied0=occupied()
void=allowed.difference(occupied0).intersection(public.buffer(24,quad_segs=2))
near=[]
for p in parts(void):
 if p.area<30:continue
 near.append(p)
void=unary_union(near)
for line in lines(public.boundary):
 for u,r in pairwise(line.simplify(1.2).coords):
  length=dist(u,r)
  if length<6:continue
  t=angle(u,r)
  for j in range(max(1,round(length/13))):
   k=max(1,round(length/13))
   orig=shift(u,t,(j+.5)*length/k)
   if orig[0]<8 and orig[1]>-80:continue
   if orig[0]<130 and orig[1]<-166 or orig[0]<40 and orig[1]<-130:continue
   for sideSign in [1,-1]:
    if not void.intersects(Point(shift(orig,t,0,sideSign*3))):continue
    depth=rng.uniform(9,17)
    cand=Polygon([shift(orig,t,i*(length/k-.15)/2,sideSign*h)for i,h in [(-1,.36),(1,.36),(1,depth),(-1,depth)]])
    cut=max(parts(cand.intersection(void)),key=lambda x:x.area,default=None)
    if cut is None or cut.area<45:continue
    if building(cut.simplify(.13)):void=void.difference(cut.buffer(.08,quad_segs=1))
print('yakın toplam',len(blocks))
# Low cost solid second row and distant skyline. No geometry inside the exterior.
mass=occupied()
zone=north.difference(unary_union([mass,reserved,public.buffer(6),box(-200,-330,270,-170),box(-250,-200,-7,-65)]))
sh.prepare(zone)
# A second and third depth of non-playable buildings follow the direction
# of the nearest long block. Keep a courtyard and a service gap per group.
sky=random.Random(1919)
for x in range(-10,1100,81):
 for y in range(-190,970,78):
  az=sky.choice([5,7,9,11]) if y<367 else sky.choice([-12,-7,-4]) if x<290 else sky.choice([-4,0,7])
  for m0 in range(3):
   for n0 in range(3):
    if (m0==1 and n0==1 and sky.random()<.8) or sky.random()<.05:continue
    xx=x+m0*22.4;yy=y+n0*21
    r=box(xx+.25,yy+.25,xx+sky.uniform(17,22),yy+sky.uniform(16,21))
    r=rotate(r,az,origin=(x+33.6,y+31.5))
    if zone.contains(r) and r.bounds[0]>0:
     building(r,far=2 if r.distance(public)<42 else 1)
print('uzak',sum(bool(f['uzak']) for f in catalog))
# Remove balconies on partition walls, retain glazing at lane ends.
adj=sh.STRtree(built)
for i,(first,n,*_) in enumerate(blocks):
 for j in range(first,first+n):
  x,y,x1,y1,f=faces[j]
  if not f:continue
  l=LineString([(-x*.01,-y*.01),(-x1*.01,-y1*.01)])
  wall=substring(l,.07,.93,normalized=True).offset_curve(-.82)
  if any(i!=k for k in adj.query(wall,predicate='intersects')):
   faces[j]=(x,y,x1,y1,0)
table('Yapi',blocks);table('Cephe',faces);table('Cati',roofs)
if not os.getenv('T38_KONTROL'):(W/'binalar.json').write_text(json.dumps(catalog))
# Natural end treatments. Where the public pavement reaches an open garden,
# bound it with a low hedge or dock fence instead of an invisible wall.
mass=unary_union(built)
openings=unary_union([box(-120,-65,13.95,235),box(-130,235,14,680)])
dock=Polygon([(-130,-300),(780,-300),(780,-50),(430,-65),(310,-112),(210,-113),(115,-143),(-130,-71)]).union(quay)
# Port frontage sits outside the cycle path. Low brick piers along the public road.
fence(port_v.offset_curve(-5.98),9)
fence(outside.offset_curve(-6.1),9)
# Only the small number of public stretches adjacent to this approach are planted.

ends=public_v.boundary.difference(openings).difference(port.buffer(6.8).intersection(quay)).difference(apron).difference(mass.buffer(.55)).simplify(.18)
fence(ends.difference(dock).difference(park.buffer(1.4)).difference(cuts),1)
fence(ends.intersection(cuts),8)
fence(ends.intersection(dock).difference(outside.buffer(4.7)),5)
fence(ends.intersection(dock).intersection(outside.buffer(4.7)),8)
# A line of bollards separates the station drop-off from the concourse.
fence(public_v.boundary.intersection(apron).difference(cuts),8)
for aLot,link in zip(lots,connect):
 fence(aLot.boundary.difference(link.buffer(.65)).simplify(.06),10)

# The perimeter of the old drive area is opened only at connected entrances.
fence(LineString([(13.95,-65),(13.95,235),(46,235),(46,670)]).difference(public.buffer(.3)),6)
fence(LineString([(-51.38,-65),(13.95,-65)]).difference(public.buffer(.35)),7)
# Traffic islands, small squares, avenue trees and cycle route.
trees=[];lamps=[];walkers=[]
occupiedStreet=unary_union([mass,dis,gar,cuts,road,ped,pointsOfInterest.buffer(2),tarmac])
def tree(r,size,palm=0):
 trees.append((*pos(r),round(size*100),int(palm)))
for j in range(1800):
 p=Point(rng.uniform(269,558),rng.uniform(373,567))
 if park.contains(p) and p.distance(cuts)>3 and p.distance(park.boundary)>1.8 and (p.distance(park.boundary)<40 or j%3==0) and rng.random()<.36:
  # Preserve distant views of the tower from Montrö and Lozan.
  Scale=rng.uniform(1,2.35)
  if min(LineString([v,(409.15,467.32)]).distance(p)for v in [(280,439),(309,387)])<4:Scale=.59
  tree(ab(p),Scale,int(j%12==0))
for j in range(1,29):
 p=shore.interpolate(7+j*12)
 r=ab(shore.interpolate(7+j*12+1))
 tree(shift(ab(p),angle(ab(p),r),0,15),rng.uniform(.8,1.4),1)
for i in range(10):
 q0=port.offset_curve(-7.95).interpolate(5+i*10.6)
 tree(ab(q0),1.25+i%3*.29,i%4==2)
for j in range(22):
 for s in (-1,1):
  tree(ab(continuation.offset_curve(8*s).interpolate(5+j*9)),1.14+(j%4)*.14,int(j%3==2))
for j in range(14):
 tree(ab(outside.offset_curve(7).interpolate(6+j*11)),1.42+j%2*.3,0)
for j in range(11):
 tree(ab(outside.offset_curve(-7.5).interpolate(3+j*9)),1.18+j%3*.18,int(j%4==0))
for j,e in enumerate(main):
 l=street(e);wide=width(e);length=l.length
 for sign in (-1,1):
  a0=points(l)[0];a1=points(l)[-1];t=angle(a0,a1)
  if length<8:continue
  if dist(a0,a1)<length*.99:continue
  for k in range(6,int(length-3),16):
   r=shift(a0,t,k,sign*(wide+1.82))
   if r[0]<12 and r[1]>-66 or occupiedStreet.distance(Point(r))<.36:continue
   if (j+k+sign)%3==0:lamps.append((*pos(r),round(degrees(t)*100)))
   elif rng.random()<.64:tree(r,rng.uniform(.68,1.05),int(rng.random()<.19))
  # Short out-and-back pavement walks stay on one block, outside crossings.
  density=3.15 if e['ad']=='Kıbrıs Şehitleri' else 8 if walk(e) else 36 if e['ad']=='Liman' else 19
  for k in range(round((length-5)/density)):
   width0=rng.uniform(1.89,3.58) if walk(e) else wide+.78
   start=shift(a0,t,3.6,sign*width0)
   end=shift(a1,t,-3.6,sign*width0)
   way=LineString([start,end])
   if way.distance(mass)<.46 or way.distance(dis)<.55 or way.distance(gar)<.2 or way.distance(road)<.36 or min(start[0],end[0])<10 and start[1]>-65:continue
   walkers.append((*pos(start),*pos(end),int(walk(e))))
# Keep the centre clear along the full polyline, including oblique junctions.
avoid=unary_union([allroad.buffer(1.77,quad_segs=6),sh.MultiPoint([(-e[0]/100,-e[1]/100)for e in trees+lamps]).buffer(.51),sh.MultiPoint([(-x/100,-y/100)for x,y,t,k in entries]).buffer(4.25)])
def paths():
 for x,y,x1,y1,k in walkers:
  seg=LineString([(-x/100,-y/100),(-x1/100,-y1/100)])
  line=max(lines(seg.difference(avoid)),key=lambda h:h.length,default=None)
  if line and line.length>=2.8:
   yield (*pos(line.coords[0]),*pos(line.coords[-1]),k)
walkers=list(paths())
# The curb beyond each outer junction should read as a park verge or built
# yard, even with all close components culled. Never plant behind the wall.
commercial=quay.difference(public.buffer(3)).difference(shore.buffer(10)).difference(mass)
yard=LineString([(292,-14),(319,-39),(368,-80)])
cargo=[]
for j in range(9):
 for k in range(4):
  u=yard.interpolate(11+j*11.8)
  point=shift(ab(u),radians(-41),0,-4.2*k)
  slot=Polygon([shift(point,radians(-41),dx,dy)for dx,dy in [(-5,-2),(5,-2),(5,2),(-5,2)]])
  if commercial.contains(slot) and (j+2*k)%7:
   cargo.append((*pos(point),-41,1+(2*k+j)%3))
# Stagger the commercial stacks around the road bend.
for j in range(1,4):
 for k in range(4):
  p=(367+j*10.9,-70-j*4.4-k*3.75)
  if commercial.contains(Point(p).buffer(5.45)) and outside.distance(Point(p))>13:
   cargo.append((*pos(p),-8,1+(j+k)%3))
# A short last segment can push two final rows together.
clearCargo=[]
stack=[]
for t in cargo:
 point=(-t[0]*.01,-t[1]*.01)
 slot=Polygon([shift(point,radians(t[2]),dx,dy)for dx,dy in [(-5,-1.55),(5,-1.55),(5,1.55),(-5,1.55)]])
 if not any(slot.intersects(other)for other in stack+stores):
  clearCargo.append(t);stack.append(slot)
cargo=clearCargo
table('Yuk',cargo)
# Plant behind the public boundary. Preserve the old waterfront and both
# commercial road extensions. Close windows, terraces and roofs remain clear.
green=north.intersection(public.buffer(34)).difference(unary_union([public.buffer(.26),mass.buffer(.32),park,gar,apron,dis.buffer(1.1),quay,shore.buffer(14),cuts,box(-150,-65,42,235),box(-150,235,59,680),outside.buffer(8)]))
green=green.buffer(-1.25,quad_segs=2).buffer(1.25,quad_segs=2).simplify(.25)
floorzone(green,4)
season=random.Random(20590)
extra=[]
for j in range(-7,74):
 for i in range(-24,79):
  x,y=j*8+season.uniform(-2,2),i*8+season.uniform(-2,2)
  p=Point(x,y)
  if green.contains(p) and p.distance(public)>1.25 and p.distance(mass)>2.25 and season.random()<.8:
   extra.append((*pos((x,y)),season.randint(96,172),int(season.random()<.135)))
# The Ali Çetinkaya promenade has planters toward the curb, outside
# the courier line and the reserved shop entrances.
borders=unary_union([pointsOfInterest,sh.MultiPoint([(-t[0]/100,-t[1]/100)for t in trees+lamps])])
boxes=[]
for j in range(11):
 t=angle((58.82,310.71),(151.05,318.17))
 at=shift((58.82,310.71),t,8+j*7.45,4.19*(-1 if j%2 else 1))
 pt=Point(at)
 if borders.distance(pt)>2 and allroad.distance(pt)>3.9 and pt.distance(mass)>1.52 and public.contains(pt):
  boxes.append((*pos(at),round(100*degrees(t))))
table('Saksilik',boxes)
print('arka bahçe' ,len(extra),'ticari yük sırası',len(cargo))
trees.extend(extra)
trees=[r for r in trees if not (0<r[1]*-.01-420<14 and 268<r[0]*-.01<285 and not r[3])]
table('Kapi',((*pos((x,y)),round(100*t),round(100*w))for x,y,t,w in gates))
table('DuvarKapi',[(*pos(ab(gate)),round(degrees(dg)*100))])
# t41 | Yuvarlanan köşelerde yola düşen ağaç ve fenerler. Rastgele akış bitti.
yol_ic=road_v.buffer(-.05);sh.prepare(yol_ic)
n0=len(trees),len(lamps);trees_ham=list(trees);lamps_ham=list(lamps)
trees=[r for r in trees if not yol_ic.contains(Point(-r[0]/100,-r[1]/100))]
lamps=[r for r in lamps if not yol_ic.contains(Point(-r[0]/100,-r[1]/100))]
print('t41 yoldan çıkarılan ağaç, fener',n0[0]-len(trees),n0[1]-len(lamps))
# t41 | Kesik şerit çizgisi yuvarlatılmış ekseni izler. Satır: x0,y0,x1,y1,aşınma 0-12.
# Uzun kavşak kollarında 3,2 m içeriden başlar; kısa kollar (10,5 m altı) boş kalır.
serit=[];boya=random.Random(4117)
for no,line in enumerate(zhat):
 aralik=[]
 for k,e in enumerate(main):
  if zuye[k]!=no or coastal(e) or walk(e) or round(100*width(e))<305:continue
  l=street(e)
  if round(l.length*100)<1050 or gv[k].geom_type!='LineString':continue
  u0,u1=sorted((line.project(Point(gv[k].coords[0])),line.project(Point(gv[k].coords[-1]))))
  aralik.append((u0+3.2,u1-2.4))
 kume=boya.uniform(0,6.28)
 for lo,hi in sorted(aralik):
  t=lo
  while t+2.1<=hi:
   # Lastik izinde aşınma: sokak parçası boyunca yavaş değişen küme + kesik başına oynama.
   w=.5+.5*sin(kume+t*.045)+boya.uniform(-.35,.35)
   asinma=min(13,max(0,round(13*w*w)))
   if asinma<13:
    c=points(substring(line,t,t+2.1).simplify(.004))
    for p,r in pairwise(c):serit.append((*pos(p),*pos(r),asinma))
   t+=5.2
table('Serit',serit)
print('t41 şerit kesiği',len(serit))
table('Agac',trees);table('Fener',lamps);table('Yuruyus',walkers)
# Bind the motion boundary to the same layout, including parking forecourts.
zone=public_v.buffer(.1).union(box(-120,-65,13.95,235)).union(box(-120,235,46,670)).difference(dis)
bounds=[]
for ln in lines(zone.boundary.simplify(.09)):
 for p,r in pairwise(ln.coords):
  bounds.append((*pos(p),*pos(r)))
table('Alan',bounds)
table('Zemin',triangles);table('Sinir',rails)
print('ağaç, fener, yaya',len(trees),len(lamps),len(walkers),'zemin',len(triangles),'sınır',len(rails))
print('t41 zemin türleri',dict(sorted(collections.Counter(t[6]for t in triangles).items())),'bordür',sum(r[4]==0 for r in rails))
if not IKINCI:
 # Korunan nesneler yalnız eski geometriden ve rastgele akıştan gelir; görsel takıma bağlı değildir.
 def _us(r):return (-r[0]/100,-r[1]/100)
 nokta=[_us(r)for r in trees_ham+lamps_ham+boxes]+list(stops)
 for x,y,t,w,*_k in signal:
  cx,cy=-x/100,-y/100;t0=radians(t/100);vx,vy=-sin(t0),cos(t0)
  nokta.append((cx+vx*(w/100+.41)-cos(t0)*2.38,cy+vy*(w/100+.41)-sin(t0)*2.38))
  if not _k[-1]:nokta.append((cx+vx*(w/100+.65),cy+vy*(w/100+.65)))
 cizgi=[[_us(k),_us(k[2:])]for k in walkers]+[[_us(k),_us(k[2:])]for k in rails if k[4]]
 sys.stdout=_cikti
 _g=runpy.run_path(__file__,init_globals={'KORUNAN':dict(nokta=nokta,cizgi=cizgi)})
 globals().update({k:v for k,v in _g.items() if not k.startswith('__')})
elif os.getenv('T38_KONTROL'):
 assert (C/'GenisVeri.inl').read_text()=='\n'.join(out)+'\n'
else:
 (C/'GenisVeri.inl').write_text('\n'.join(out)+'\n')
 (W/'konum.json').write_text(json.dumps(dict(gates=gates,door=[*ab(gate),degrees(dg)],coast=coast,entries=entries,signal=signal,cars=cars,walkers=walkers,stops=stops)))
