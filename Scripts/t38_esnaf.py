"""F3 yerleşimi. F2 alanına, simgelere ve akışa dokunmadan sokak parçaları seç.
--test kurulu tablodan farklı bir sonuçta durur. Tüm uzaklıklar metre.
"""
import os,sys
os.environ['T38_KONTROL']='1'
from t38_ag import *
def xy(v):return (-v[0]/100,-v[1]/100)
def rect(p,t,l,w):
 return Polygon([shift(p,t,x*l,y*w)for x,y in [(-1,1),(1,1),(1,-1),(-1,-1)]])
def heading(t):return int(round(degrees(t)*100))
z=random.Random(380326)
# A shared band for the pilot and a separate reserve on the traffic side.
yaya=unary_union([LineString([xy(k),xy(k[2:])])for k in walkers])
pedAxis=unary_union([street(e)for e in main if walk(e)])
prom=unary_union([street(e)for e in main if e.get('ad')=='Kıbrıs Şehitleri'])
access=unary_union([LineString([p,d[k['id']]])for p,k in zip(stops,q['durak'])])
fixed=unary_union([dis,park,gar,*connect,*lots,pointsOfInterest.buffer(1.6),access.buffer(.91),yaya.buffer(.41),
 road.buffer(1.81),pedAxis.buffer(3.57),sh.MultiPoint([xy(k)for k in lamps+trees]).buffer(.47),
 *[rect(xy(b),radians(.01*b[2]),1.32,.58)for b in boxes],*[LineString([xy(k),xy(k[2:])]).buffer(.23)for k in rails if k[4]]])
for poly in [mass,fixed,walkway,public,ped,road,apron,zone]:sh.prepare(poly)
front=[];stalls=[];taken=[];loc=[];signs=[]
for bno,(first,count,h,levels,typ,far) in enumerate(blocks):
 if far:continue
 for j in range(first,first+count):
  f=faces[j]
  if not f[4]:continue
  a0,a1=xy(f),xy(f[2:])
  t=angle(a0,a1);yaw=t+pi/2 # UE X,Y both negated. Local +X is outwards.
  normal=t-pi/2
  L=dist(a0,a1)
  n=max(1,min(40,floor(L/(3.06 if typ>=4 else 3.41)+.5)))
  for i in range(n):
   center=shift(a0,t,(i+.5)*L/n)
   P=Point(center)
   cafe=P.distance(ped)<5.2
   ks=P.distance(prom)<9.7
   front.append((j,i,center,normal,yaw,L/n,cafe,ks,n,typ))
# Place the signed premises that can be attached to the actual pick-up sites.
assigned={}
# Count a physical board once, including two-sided blades. Text on counters
# and product labels is not a second storefront. Coordinates in game metres.
letters=collections.defaultdict(list)
def label(key,p,required=True):
 if any(dist(p,q)<10.02 for q in letters[key]):
  if required:raise AssertionError(('10 m içinde ikinci tabela',key,p))
  return False
 letters[key].append(p)
 return True
for i,k in enumerate([18,17,19,0]):
 nearest=min((dist(row[2],stops[i]),no)for no,row in enumerate(front)if no not in assigned)
 if nearest[0]<16:
  assigned[nearest[1]]=k
  print('A'+str(i+1),'tabela',k,'kapı uzaklığı %.2f'%nearest[0])
for no,(j,i,p,norm,yaw,width0,cafe,ks,n,typ) in enumerate(front):
 names=[1,4,8,14,15,16,2,0,17,18,19] if cafe else [2,4,3,1,7,0,5,6,9,8,15]
 # Shop, entrance and spill bay; do not repeat names across property lines.
 near={k for x,y,k in signs if abs(p[0]-x)<21 and hypot(p[0]-x,p[1]-y)<21}
 options=[k for k in names if k not in near]
 shop=assigned.get(no)
 if shop is None:
  if n>=3 and i==n//2 and (n>3 or not ks):shop=10
  elif i%2 and not ks and z.random()<(.33 if cafe else .64):shop=z.choice([11,12,13])
  elif typ==6 and not ks and z.random()<.43:shop=13
  else:
   if cafe and not ks and z.random()<.41:options+=[k for k in [5,6,7,9,3]if k not in near]
   if ks and z.random()<.27:options=[k for k in [3,5,6,7,9]if k not in near] or options
   shop=z.choice(options or [10,11,12])
 signs.append((*p,shop))
 food=shop in (1,4,8,14,15,16,17,18,19)
 def fit(name,x,y,l,w,angle0=0,street=False):
  at=shift(p,norm,x,y)
  shape=rect(at,norm+angle0,l+.016,w+.016)
  if fixed.intersects(shape) or mass.intersects(shape) or not public.covers(shape):return False
  if street and not ped.contains(shape):return False
  if any(shape.intersects(kk) for kk in taken[-35:]):return False
  loc.append((*pos(at),heading(yaw+angle0),name,18 if walkway.contains(Point(at)) else 14))
  taken.append(shape)
  return True
 blade={1:0,4:1,9:2,2:3,6:4,8:0,14:1,16:1,17:0,18:3,19:1}.get(shop,-1)
 if (i>0 and i%2) or not cafe and z.random()<.67:blade=-1
 if shop not in (10,11,12,13):label(('vitrin',shop),shift(p,norm,.656))
 if blade>=0 and not label(('askı',blade),shift(p,norm,1.267,-min(width0,3.72)*.436),False):blade=-1
 stalls.append((j,i,shop,blade))
 if not cafe:continue
 if food and width0>2.62:
  seat=9 if shop in (4,14,16,19) else 10 if shop in (1,17) else 0
  ok=fit(seat,1.365,0,.436,.964)
  if ok:
   fit(1,2.324,(-1 if i%2 else 1)*.836,.255,.38,radians(46 if i%2 else -46))
   fit(2,1.024,(1 if i%2 else -1)*1.138,.332,.32)
   continue
 if i%2==0 and z.random()<.58:fit(2,1.036,.846,.335,.335)
 elif z.random()<.6:
  if not fit(3,1.225,0,1.004,.35,pi/2):fit(4,1.15,0,.62,.345,pi/2)
# Independent of the previous generation order, check all neighbouring shops.
idx0=sh.STRtree(taken)
keep=[i for i,r in enumerate(taken)if not any(k<i for k in idx0.query(r,predicate='intersects'))]
loc=[loc[i]for i in keep];taken=[taken[i]for i in keep]
# Road repair, drain covers and street furniture in paved pockets.
repairs=[]
for e in main:
 l=street(e);h=l.length
 if h<9:continue
 walk0=walk(e);base=ped if walk0 else road
 for step in range(z.randint(4,9),int(h-2),z.randint(10,20)):
  p=ab(l.interpolate(step));t=angle(p,ab(l.interpolate(step+.15)))
  if p[0]<9 and p[1]>-65:continue
  v=shift(p,t,0,z.choice([-1,1])*z.uniform(.35,2.11))
  k=z.choice([0,1,1] if walk0 else [0,2,2,3])
  if base.contains(Point(v).buffer(1.63)) and Point(v).distance(portwalk)>2:
   repairs.append((*pos(v),heading(t),k))
  # Deep pavement and plazas only. Keep all furniture off the 1.8 m strip.
  for side0 in (-1,1):
   if z.random()>.37:continue
   a=t+side0*pi/2
   at=shift(p,a,4.74 if walk0 else width(e)+2.12)
   k=z.choice([3,4,5,6])
   length,depth=[(1,.35),(.64,.34),(.49,.189),(.69,.44)][k-3]
   shape=rect(at,t,length+.02,depth+.02)
   if not walkway.contains(shape) or fixed.intersects(shape) or mass.intersects(shape) or any(r.intersects(shape)for r in taken):continue
   taken.append(shape)
   loc.append((*pos(at),heading(t if k<5 else a),k,18))
# Station forecourt. Furniture stays on the apron, clear of arches and kerb.
for i in range(12):
 at=station(4.3,-37+7.1*i);angle0=radians(-10)
 r=rect(at,angle0,.54,1.98)
 if not apron.covers(r) or fixed.intersects(r) or mass.intersects(r) or any(b.intersects(r)for b in taken):continue
 taken.append(r)
 loc.append((*pos(at),-1000,7+i%2,14))
# Thin crowns at tight corners. Remove trees where even a narrow crown
# would enter a projecting bay. Keep the building and walking line intact.
canopy=[]
for i,v in enumerate(trees):
 pt=Point(xy(v))
 if 0<pt.x<240 and -205<pt.y<365:
  clearance=pt.distance(mass)-1.26
  maxsize=int(100*clearance/(2.22 if v[3] else 2.93))
  if maxsize<v[2]:canopy.append((i,maxsize if maxsize>=46 else 0))
assert len(loc)==len(taken) and not any(fixed.intersects(r) for r in taken)
idx0=sh.STRtree(taken)
assert all(len(idx0.query(r,predicate='intersects'))==1 for r in taken)
assert all(not dis.intersects(r) and not mass.intersects(r) for r in taken)
assert all(r.distance(road)>=1.8 and r.distance(pedAxis)>=3.55 for r in taken)
assert all(r.distance(access)>.85 and r.distance(yaya)>.39 for r in taken)
assert all(2.25<row[5]<5.2 for row in front)
assert len(assigned)==4 and {row[2] for row in stalls}==set(range(20))
least=min(dist(p,q) for items in letters.values() for i,p in enumerate(items) for q in items[:i])
assert least>=10
print('F3 TABELA PASS 10 m, vitrin ve askı',sum(map(len,letters.values())),'en yakın %.3f m'%least)
print('vitrin',len(stalls),'mağaza türleri',dict(collections.Counter(k for j,i,k,m in stalls)))
print('zemin',len(repairs),'eşya',len(loc),dict(collections.Counter(v[3]for v in loc)),'ağaç',len(canopy))
print('yol kenarı %.3f, yaya aksı %.3f, kurye erişimi %.3f, yaya çizgisi %.3f'%tuple(min(r.distance(g0) for r in taken)for g0 in (road,pedAxis,access,yaya)))
assert set(range(11))=={t[3] for t in loc}
out.clear();out.append('// Scripts/t38_esnaf.py | © OpenStreetMap contributors, ODbL 1.0 | https://osm.org/copyright')
for name,data in [('Vitrin',stalls),('Esya',loc),('Tamir',repairs),('Budama',canopy)]:table(name,data)
result='\n'.join(out)+'\n'
dest=C/'Esnaf.inl'
if '--test' in sys.argv:assert dest.read_text()==result
else:dest.write_text(result)
print('F3 YERLEŞİM PASS')
