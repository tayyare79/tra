"""t41 gerçekçilik: eski bina seviyeleri, zemin kusurları ve şantiye yerleşimi.
Çıktı: Source/Kordon/Private/T41Veri.inl. --test kurulu tablodan farklı sonuçta durur.
Girdi yalnız t38_ag.py geometrisi ve Esnaf.inl; rastgele akışları kullanmaz.
Tüm uzaklıklar metre, tablolar UE santimetre. © OpenStreetMap katkıda bulunanları, ODbL 1.0.
Python 3.13+, Shapely 2.2:  python3 Scripts/t41_sehir.py
"""
import os,sys
os.environ['T38_KONTROL']='1'
from t38_ag import *
def xy(v):return (-v[0]/100,-v[1]/100)
def zar(*k):return int(hashlib.sha256(':'.join(map(str,k)).encode()).hexdigest()[:8],16)/0xffffffff
# Atatürk Anıtı (v6city.py: Blender x=12, s=409 -> u=-12). Koruma bölgesinde
# şantiye, moloz, çukur, eksik parke ve terk edilmiş bina yok.
ANIT=(-12.,409.)
def yasak(p):return dist(p,ANIT)<200 or (p[0]<130 and 300<p[1]<520)
ANA={'primary','secondary','tertiary','primary_link','secondary_link','tertiary_link'}
hat=[street(e)for e in main];agac_hat=sh.STRtree(hat)
def sokak(p):return main[agac_hat.nearest(Point(p))]
def sinif(e):
 ad=e.get('ad') or ''
 if ad=='Kıbrıs Şehitleri':return 'yaya'
 if ad=='Kordon':return 'kordon'
 return 'ana' if e['tur'] in ANA else 'arka'
esnaf=(C/'Esnaf.inl').read_text()
def oku(txt,ad):
 m=re.search(r'constexpr int '+ad+r'\[\]\[\d+\]=\{(.*?)\n\};',txt,re.S)
 return [tuple(int(x)for x in r.split(','))for r in re.findall(r'\{([-\d,]+)\}',m.group(1))]
vitrin=oku(esnaf,'Vitrin');esya=[xy(r)for r in oku(esnaf,'Esya')];tamir=oku(esnaf,'Tamir')
dukkan=collections.Counter(v[0]for v in vitrin)
traffic_v=unary_union([gv[k]for k,e in enumerate(main) if not walk(e)])
eksen=unary_union(hat)
# ---------------------------------------------------------------- binalar
bina=[]
for no,(first,count,h,levels,typ,far) in enumerate(blocks):
 if far:bina.append(None);continue
 on=[j for j in range(first,first+count) if faces[j][4]]
 if not on:bina.append(None);continue
 j=max(on,key=lambda k:dist(xy(faces[k]),xy(faces[k][2:])))
 a,c=xy(faces[j]),xy(faces[j][2:])
 m=((a[0]+c[0])/2,(a[1]+c[1])/2)
 e=sokak(m)
 q0=nearest_points(eksen,Point(m))[0]
 bina.append(dict(no=no,m=m,a=a,c=c,L=dist(a,c),kat=levels,boy=h,tip=typ,sokak=e.get('ad') or '?',sinif=sinif(e),yasak=yasak(m),
  cephe=j,dukkan=sum(dukkan.get(k,0)for k in on),normal=angle(m,(q0.x,q0.y)),uzak=Point(m).distance(eksen),gen=width(e)))
yakin=[b for b in bina if b]
# ---------------------------------------------------------------- şantiyeler
durak=list(stops);isik=[xy(r)for r in signal];giris=[xy(r)for r in entries]+[(x,y)for x,y,t,w in gates]
istek=[
 ('gar','iskele',lambda b:dist(b['m'],(275,131))<95 and b['L']>9 and b['kat']>=5 and b['sinif']=='ana'),
 ('1469','tadilat',lambda b:b['sokak']=='1469' and b['L']>8 and b['kat']>=4),
 ('enver','restorasyon',lambda b:b['sokak']=='Enver Dündar + 1464' and b['kat']<=4 and b['L']>7),
 ('1479','kaldirim',lambda b:b['sokak']=='1479 + 1472' and b['L']>8),
 ('1476','kazi',lambda b:b['sokak'] in ('1476/1','1456') and b['m'][1]<-100 and b['L']>8)]
santiye=[]
for ad,tur,kosul in istek:
 aday=[]
 for b in yakin:
  # Cephe sokağa bakmalı ve önünde olağan kaldırım olmalı (yaya sokağında eksene 3-8 m).
  if not kosul(b) or b['yasak'] or not b['gen']+1.2<b['uzak']<b['gen']+3.6:continue
  m=b['m']
  if min(dist(m,p)for p in durak)<18 or min(dist(m,p)for p in isik)<22 or min(dist(m,p)for p in giris)<18:continue
  if any(dist(m,s['m'])<90 for s in santiye) or Point(m).distance(gar)<6:continue
  aday.append((min(b['L'],16)-3*sum(dist(m,p)<7 for p in esya)-2*b['dukkan'],-b['no'],b))
 assert aday,ad
 b=max(aday)[2]
 santiye.append(dict(b,ad=ad,tur=tur,aday=len(aday)))
 print('şantiye',ad,tur,'bina',b['no'],'u,s',tuple(round(v,1)for v in b['m']),'cephe %.1f m'%b['L'],b['kat'],'kat','sokak',b['sokak'],
  'eksen %.1f m'%b['uzak'],'açı %.0f'%degrees(angle(b['a'],b['c'])),'normal %.0f'%degrees(b['normal']),'dükkan',b['dukkan'],
  'durak %.0f m'%min(dist(b['m'],p)for p in durak),'Anıt %.0f m'%dist(b['m'],ANIT),'aday',len(aday))
# ---------------------------------------------------------------- eski binalar
# Seviye: 0 bakımlı, 1 yıpranmış, 2 eski püskü, 3 terk edilmiş. Karma sabit tohumludur.
ORAN=dict(arka=(.33,.10),yaya=(.12,0.),ana=(.08,0.),kordon=(.05,0.))
for b in yakin:
 e2,e3=ORAN[b['sinif']];z=zar('eskilik',b['no'])
 b['sev']=3 if z<e3 and b['kat']<=4 and not b['yasak'] else 2 if z<e2 else 1 if z<e2+.35 else 0
 if b['yasak'] and b['sev']>1:b['sev']=1
for s0 in santiye:
 if s0['tur']=='restorasyon':bina[s0['no']]['sev']=3
 elif bina[s0['no']]['sev']==3:bina[s0['no']]['sev']=2
# İki komşu bina birlikte terk edilmiş olmaz; ikincisi eski püsküye iner.
terk=[b for b in yakin if b['sev']==3]
for i,b in enumerate(terk):
 if b['sev']==3 and any(k['sev']==3 and dist(b['m'],k['m'])<26 for k in terk[:i]) and not any(s0['no']==b['no'] for s0 in santiye):b['sev']=2
say=collections.Counter((b['sinif'],b['sev'])for b in yakin)
for k in ORAN:
 n=sum(v for (c,_),v in say.items() if c==k)
 print('eski bina %-6s n=%3d E0=%3d E1=%3d E2=%3d E3=%2d eski püskü %%%.1f'%(k,n,*[say[(k,j)]for j in range(4)],100*(say[(k,2)]+say[(k,3)])/n))
arka_oran=(say[('arka',2)]+say[('arka',3)])/sum(v for (c,_),v in say.items() if c=='arka')
assert .25<=arka_oran<=.35,arka_oran
assert not any(b['yasak'] and b['sev']>1 for b in yakin)
def bakis(ad,b,yan=14,sag=1):
 t=angle(b['a'],b['c']);g=shift(shift(b['m'],b['normal'],b['uzak']+b['gen']+.9),t,sag*yan)
 return '%s %.1f %.1f 2.1 %.1f %.1f %.1f 86 -.38'%(ad,*g,*b['m'],min(4.5,b['boy']/260))
if '--yer' in sys.argv:
 for s0 in santiye:
  print(bakis('santiye-'+s0['ad'],s0));print(bakis('santiye-'+s0['ad']+'-b',s0,11,-1))
 for b in sorted((b for b in yakin if b['sev']==3),key=lambda b:-b['L'])[:6]:
  print(bakis('terk-%d'%b['no'],b,12),'#',b['sokak'],b['kat'],'kat',round(b['L'],1))
 sys.exit()
# ---------------------------------------------------------------- şantiye ögeleri
# Yerel eksen: x cephe boyunca (a -> c), y cepheden sokağa. z: kaldırım 18, yol ve yaya sokağı 14 cm.
P_ISKELE,P_CIT,P_BARIYER,P_KONI,P_DUBA,P_KONTEYNER,P_YIGIN,P_LEVHA,P_PARKE,P_TORBA,P_BETON,P_KAZI,P_ARABA,P_PAYANDA,P_KALAS,P_BANT=range(16)
akis=unary_union([LineString([xy(v)for v in flow[a0:a0+n]])for a0,n,_ in cycles])
yaya_yolu=unary_union([LineString([xy(k),xy(k[2:])])for k in walkers])
oge=[];alanlar=[]
yol_p=road_v;sh.prepare(yol_p)
for s0 in santiye:
 t=angle(s0['a'],s0['c']);n=s0['normal'];L=s0['L'];m=s0['m']
 # Normal, cepheye dik ve sokağa bakan yön olsun.
 n=t+pi/2 if cos(n-(t+pi/2))>0 else t-pi/2
 t=n-pi/2  # yerel +y = t + 90 derece: C++ tarafında Sag(X) sokağa bakar
 D=s0['uzak']-s0['gen']  # cepheden bordüre (yaya sokağında döşeme kenarına)
 def yer(x,y):return shift(shift(m,t,x),n,y)
 def koy(tur,x,y,aci=0,a=0,b=0,c=0):
  p=yer(x,y)
  z=14 if yol_p.contains(Point(p)) or ped_v.contains(Point(p)) else 18
  oge.append((*pos(p),z,round(degrees(t+aci)*100)%36000,tur,round(a),round(b),round(c),len(alanlar)))
 kat=s0['boy']
 # Yaya çizgisi cepheden kaç metre açıkta: katı ögeler bunun en az 40 cm gerisinde kalır.
 cizgi=LineString([yer(-L/2,0),yer(L/2,0)]);yw=min(D+9,yaya_yolu.intersection(cizgi.buffer(D+4,cap_style=2)).distance(cizgi)) if not yaya_yolu.intersection(cizgi.buffer(D+4,cap_style=2)).is_empty else D+9
 if s0['tur']=='iskele':
  # Ana cadde: tüm cephe, yeşil file. İskele 2,5 m yukarıda başlar; altında kaldırım
  # boyunca yaya tüneli, bordür tarafında sac paravan. Yaya çizgisi tünelin içinden geçer.
  dis=D-.3
  koy(P_ISKELE,-L/2+.4,.45,0,(L-.8)*100,kat-40,0+4+(round((dis-.45)*100)<<4))
  koy(P_LEVHA,-L/2-.25,dis-.05,pi/2,0,0,0);koy(P_LEVHA,L/2+.25,dis-.05,-pi/2,0,0,1)
  koy(P_TORBA,L/2-1.8,.62,0);koy(P_KALAS,-L/2+2.3,.6,0)
  for x in (-L/2-.4,0,L/2+.4):koy(P_DUBA,x,D+.35)
  assert .45+.25<yw<dis-.25,(yw,dis)
  solid=0
 if s0['tur']=='tadilat':
  # Yaya sokağı: her şey cepheden 2,1 m içinde; geçiş açık kalır.
  koy(P_ISKELE,-L/2+.3,.3,0,(L-4.1)*100,min(kat-40,3*310),1)
  koy(P_KONTEYNER,L/2-1.95,1.15,0,0,0,1)
  koy(P_YIGIN,-L/2+1.2,1.72,0,52,34,0);koy(P_TORBA,-.4,1.72,.2);koy(P_ARABA,-L/2+2.6,1.8,.9)
  koy(P_LEVHA,-L/2-.25,1.9,pi/2,0,0,0)
  koy(P_BANT,-L/2-.1,2.18,0,(L-3.7)*100);koy(P_KONI,-L/2-.1,2.18);koy(P_KONI,L/2-3.8,2.18);koy(P_KONI,L/2+.25,2.1)
  koy(P_KALAS,-L/2+1.4,.75,0)
  solid=2.12
 if s0['tur']=='restorasyon':
  cy=min(D-.55,yw-.5)
  for x in (-L*.3,0,L*.3):koy(P_PAYANDA,x,.1,0,min(kat-60,620))
  koy(P_CIT,-L/2-.3,cy,0,(L+.6)*100,200,0)
  koy(P_CIT,-L/2-.3,.1,pi/2,(cy-.1)*100,200,0);koy(P_CIT,L/2+.3,.1,pi/2,(cy-.1)*100,200,0)
  koy(P_LEVHA,-L*.2,cy+.13,-pi/2,0,0,0);koy(P_LEVHA,L*.25,cy+.13,-pi/2,0,0,1)
  koy(P_YIGIN,L*.18,.8,0,55,36,1);koy(P_YIGIN,-L*.33,.75,0,46,30,1)
  koy(P_DUBA,-L/2-.5,D+.35);koy(P_DUBA,L/2+.5,D+.35)
  solid=cy+.08
 if s0['tur']=='kaldirim':
  koy(P_KAZI,-.5,D/2+.05,0,(L-3)*100,(D-.5)*100,1)
  koy(P_PARKE,L/2-.9,.75,0);koy(P_PARKE,L/2-.9,1.75,.1);koy(P_YIGIN,-L/2+.9,1.2,0,80,46,0)
  for j in range(int((L-2)/1.25)):koy(P_BARIYER,-L/2+1.6+j*1.25,D-.22,0,0,0,j%2)
  koy(P_BARIYER,-L/2+.9,D/2,pi/2,0,0,1);koy(P_BARIYER,L/2-1.9,D/2+.4,pi/2,0,0,0)
  for x in (-L/2+.3,-1,L/2-2.3):koy(P_KONI,x,D+.42)
  koy(P_LEVHA,-L/2+.55,D-.3,pi/2,0,0,2);koy(P_ARABA,.8,.9,2.4)
  solid=D-.05
 if s0['tur']=='kazi':
  koy(P_KAZI,0,D+.42,0,700,70,0)
  koy(P_YIGIN,-1.8,D-.95,0,105,55,2);koy(P_YIGIN,1.3,D-1.1,0,75,40,3)
  for j in range(6):koy(P_BARIYER,-3.3+j*1.25,D+.98,0,0,0,j%2)
  koy(P_BARIYER,-3.95,D+.45,pi/2,0,0,1);koy(P_BARIYER,3.95,D+.45,pi/2,0,0,0)
  for x in (-5.6,-4.7,4.7,5.6):koy(P_DUBA,x,D+.75)
  koy(P_LEVHA,-4.6,D-.3,pi/2,0,0,2);koy(P_LEVHA,4.6,D-.3,-pi/2,0,0,0)
  koy(P_KALAS,3.2,D-.6,0)
  solid=D+1.2
 if s0['tur']=='iskele':iz=Polygon([yer(-L/2-.9,dis-.15),yer(L/2+.9,dis-.15),yer(L/2+.9,dis+.2),yer(-L/2-.9,dis+.2)])
 else:iz=Polygon([yer(-L/2-.9,-.2),yer(L/2+.9,-.2),yer(L/2+.9,solid),yer(-L/2-.9,solid)])
 s0['iz']=iz;alanlar.append(iz)
 s0['akis_m']=iz.distance(akis);s0['eksen_m']=iz.distance(traffic_v)
 print('şantiye %-6s kaldırım %.2f m, iz %.0f m², taşıt eksenine %.2f m, trafik akışına %.1f m, yaya çizgisine %.2f m'%(s0['ad'],D,iz.area,s0['eksen_m'],s0['akis_m'],iz.distance(yaya_yolu)))
 assert not yasak(m) and min(dist(m,p)for p in durak)>=18
 assert s0['eksen_m']>.9,(s0['ad'],s0['eksen_m'])
 assert solid<=yw-.3 or s0['tur'] in ('kaldirim','kazi'),(s0['ad'],solid,yw)
alan_tum=unary_union(alanlar)
# ---------------------------------------------------------------- zemin kusurları
K_YAMA,K_KAZI,K_CATLAK,K_CUKUR,K_SU,K_YAG,K_EKSIK,K_COKUK,K_KIRIK,K_SAKIZ=range(10)
clip_eski=unary_union([box(-150,-65,4,235),box(-150,235,5,680)])
korunan=unary_union([Point(ANIT).buffer(200),box(-200,300,130,520)])
temiz=unary_union([sh.MultiPoint(isik).buffer(6.5),sh.MultiPoint(durak).buffer(4),sh.MultiPoint(giris).buffer(5),alan_tum.buffer(1.5),*[Polygon([shift(shift(s0['m'],angle(s0['a'],s0['c']),x),s0['normal'],y)for x,y in [(-s0['L']/2-1,-.3),(s0['L']/2+1,-.3),(s0['L']/2+1,s0['uzak']-s0['gen']+1.6),(-s0['L']/2-1,s0['uzak']-s0['gen']+1.6)]])for s0 in santiye],clip_eski,korunan])
yol_a=road_v.difference(temiz).buffer(0)
kal_a=unary_union([walkway_v,ped_v]).difference(temiz).buffer(0)
bordur=road_v.boundary.intersection(walkway_v.buffer(.05)).difference(temiz)
for g in (yol_a,kal_a,walkway_v,ped_v):sh.prepare(g)
rog=sh.MultiPoint([xy(r)for r in tamir]).buffer(1.1)
kusur=[]
def yogunluk(p):
 # 40-90 m ölçekli kümelenme: bazı sokak parçaları belirgin bakımsız.
 g=.5+.5*sin(p[0]*.071+1.3)*cos(p[1]*.083-.4)+.35*sin(p[0]*.019+p[1]*.027)
 return max(.12,min(1.,g))*dict(arka=1.,ana=.42,yaya=.55,kordon=.3)[sinif(sokak(p))]
def yon(p):
 l=hat[agac_hat.nearest(Point(p))];u0=l.project(Point(p))
 a0,a1=l.interpolate(max(0,u0-.6)),l.interpolate(min(l.length,u0+.6))
 return angle((a0.x,a0.y),(a1.x,a1.y))
def ekle(tur,p,aci,a,b=0,tohum=0):kusur.append((*pos(p),round(degrees(aci))%360,tur,round(a),round(b),tohum))
def sac(alan,adet,aralik,tuz,kabul):
 """Poisson disk: reddederek örnekle. kabul(p,z) ögeyi yazar ve True döner."""
 z=random.Random(tuz);l,b0,r,t0=alan.bounds;izgara={};n=0
 for _ in range(adet*600):
  if n>=adet:break
  p=(z.uniform(l,r),z.uniform(b0,t0))
  if z.random()>yogunluk(p) or not alan.contains(Point(p)):continue
  h=(int(p[0]/aralik),int(p[1]/aralik))
  if any(dist(p,q0)<aralik for i in (-1,0,1)for j in (-1,0,1)for q0 in izgara.get((h[0]+i,h[1]+j),[])):continue
  if kabul(p,z):izgara.setdefault(h,[]).append(p);n+=1
 return n
def dikdortgen(p,aci,L,W):return Polygon([shift(p,aci,x*L/2,y*W/2)for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])
def yama(p,z):
 L=z.uniform(1.1,4.6);W=min(L,z.uniform(.8,2.3));a=yon(p)+z.choice([0,0,0,pi/2])
 if not yol_a.contains(dikdortgen(p,a,L+.2,W+.2)) or rog.intersects(Point(p)):return False
 ekle(K_YAMA,p,a,L*100,W*100,z.randrange(1<<16));return True
def kazi(p,z):
 a=yon(p)
 if z.random()<.55:
  # Yola dik: bordürden bordüre altyapı hendeği.
  c=LineString([shift(p,a+pi/2,-9),shift(p,a+pi/2,9)]).intersection(road_v)
  c=min(lines(c),key=lambda g:g.distance(Point(p)),default=None)
  if c is None or not 3.6<c.length<11:return False
  q0=c.interpolate(.5,normalized=True);L=c.length-.12;a+=pi/2;p=(q0.x,q0.y)
 else:L=z.uniform(5,14)
 W=z.uniform(.5,.82)
 if not yol_a.contains(dikdortgen(p,a,L-.4,W)):return False
 ekle(K_KAZI,p,a,L*100,W*100,z.randrange(1<<16));return True
def catlak(p,z):
 b=z.uniform(1.6,4.4);a=yon(p)+z.choice([0,0,0,pi/2])+z.uniform(-.3,.3)
 if not yol_a.contains(Point(p).buffer(b*.36)):return False
 ekle(K_CATLAK,p,a,b*100,z.randrange(5),z.randrange(1<<16));return True
def cukur(p,z):
 if sinif(sokak(p))!='arka' or Point(p).distance(traffic_v)<.8 or not yol_a.contains(Point(p).buffer(.6)):return False
 ekle(K_CUKUR,p,z.uniform(0,6.28),z.uniform(45,95),z.randrange(4),z.randrange(1<<16));return True
print('kusur yama',sac(yol_a,170,6.,411,yama),'kazı',sac(yol_a,76,14.,412,kazi),'çatlak',sac(yol_a,300,4.,413,catlak),'çukur',sac(yol_a,18,25.,414,cukur))
z=random.Random(415);n=0
for line in lines(bordur):
 u0=z.uniform(4,60)
 while u0<line.length-1:
  q0=line.interpolate(u0);q1=line.interpolate(u0+.5);a=angle((q0.x,q0.y),(q1.x,q1.y))
  for yan in (1,-1):
   p=shift((q0.x,q0.y),a+yan*pi/2,.55)
   if yol_a.contains(Point(p).buffer(.4)) and z.random()<yogunluk(p)*1.6:
    ekle(K_SU,p,a,z.uniform(70,190),z.uniform(34,70),z.randrange(1<<16));n+=1;break
  u0+=z.uniform(25,95)
print('kusur su izi',n)
n=0
for r in spaces:
 if z.random()<.4:ekle(K_YAG,shift(xy(r),radians(r[2]),z.uniform(-.9,.5),z.uniform(-.25,.25)),z.uniform(0,6.28),z.uniform(22,58),0,z.randrange(1<<16));n+=1
for p in isik:
 for _ in range(3):
  q0=(p[0]+z.uniform(-7,7),p[1]+z.uniform(-7,7))
  if road_v.contains(Point(q0).buffer(.5)) and not korunan.contains(Point(q0)):ekle(K_YAG,q0,z.uniform(0,6.28),z.uniform(20,50),0,z.randrange(1<<16));n+=1
print('kusur yağ lekesi',n)
# Kaldırım: gölgelendiricideki taş ızgarası (1,38 x 2,17 taş/m, sıra kaydırmalı) ile aynı hücreler.
def hucre(p):
 X,Y=-p[0],-p[1];j=floor(Y*2.17);o=.5*(j%2);i=floor(X*1.38+o);return i,j
def kutu(i,j):
 o=.5*(j%2);return box(-(i+1-o)/1.38,-(j+1)/2.17,-(i-o)/1.38,-j/2.17)
def orta(i,j):
 o=.5*(j%2);return (-(i+.5-o)/1.38,-(j+.5)/2.17)
dolu=set()
def tas(tur,i,j,aci=0,a=0,tohum=0):
 if (i,j) in dolu or not kal_a.contains(kutu(i,j).buffer(.04)):return False
 dolu.add((i,j));ekle(tur,orta(i,j),aci,a,18 if walkway_v.contains(Point(orta(i,j))) else 14,tohum);return True
kok=0
for r in trees:
 p=xy(r)
 if p[0]<5 or not walkway_v.contains(Point(p)) or temiz.contains(Point(p)) or zar('kok',r[0],r[1])>.3:continue
 kok+=1;i0,j0=hucre(p);zk=random.Random(r[0]*7919+r[1])
 for di in (-2,-1,0,1,2):
  for dj in (-3,-2,-1,0,1,2,3):
   c=orta(i0+di,j0+dj);u0=dist(c,p)
   if .45<u0<1.55 and zk.random()<.62:
    if zk.random()<.72:tas(K_COKUK,i0+di,j0+dj,angle(p,c),zk.uniform(10,25)*(1.7-u0),zk.randrange(1<<16))
    else:tas(K_KIRIK,i0+di,j0+dj,0,0,zk.randrange(1<<16))
def ogbek(p,z):
 i0,j0=hucre(p);tur=z.choices([K_KIRIK,K_COKUK,K_EKSIK],[50,33,17])[0]
 adet=1 if z.random()<.4 else z.randint(2,7);ok=False;aci=z.uniform(0,6.28)
 for k in range(adet):
  if k:i0+=z.choice([-1,0,1]);j0+=z.choice([-1,0,1])
  t1=tur if z.random()<.75 else z.choice([K_KIRIK,K_COKUK])
  ok|=tas(t1,i0,j0,aci+z.uniform(-.5,.5),z.uniform(5,17),z.randrange(1<<16))
 return ok
print('kusur ağaç kökü',kok,'kaldırım öbeği',sac(kal_a,430,1.6,416,ogbek),'taş',len(dolu))
def sakiz(p,z):
 if not ped_v.contains(Point(p).buffer(.9)):return False
 ekle(K_SAKIZ,p,z.uniform(0,6.28),z.uniform(120,210),0,z.randrange(1<<16));return True
yaya_a=ped_v.difference(temiz).buffer(0);sh.prepare(yaya_a)
print('kusur sakız',sac(yaya_a,70,7.,417,sakiz))
sayim=collections.Counter(k[3]for k in kusur)
print('kusur toplam',len(kusur),dict(sorted(sayim.items())))
assert not any(korunan.contains(Point(xy(k)))for k in kusur),'koruma bölgesinde kusur'
assert not any(korunan.contains(Point(xy(k)))for k in oge),'koruma bölgesinde şantiye'
# Desen denetimi: her türde en yakın komşu uzaklıklarının değişim katsayısı.
for tur in (K_YAMA,K_CATLAK,K_KAZI):
 pts=[xy(k)for k in kusur if k[3]==tur];ag=sh.STRtree([Point(p)for p in pts])
 dd=[sorted(dist(p,pts[i])for i in ag.query(Point(p).buffer(60)))[1] for p in pts if len(ag.query(Point(p).buffer(60)))>1]
 ort=sum(dd)/len(dd);cv=(sum((v-ort)**2 for v in dd)/len(dd))**.5/ort
 print('desen tür %d en yakın komşu ort %.1f m, değişim katsayısı %.2f'%(tur,ort,cv));assert cv>.35
# ---------------------------------------------------------------- sürüş testi rotaları
# Rota 0: arka sokakta yama, kazı izi, çatlak ve çukurların tam üstünden geçen yol.
# Rota 1 ve 2: kırık, çökmüş ve eksik taşların üstünden giden kaldırım hattı.
# Yaya çizgilerinden ve trafik akışından uzak parçalar seçilir; test yalnız zemini sınar.
kus_yol=[(xy(k),k)for k in kusur if k[3] in (K_YAMA,K_KAZI,K_CATLAK,K_CUKUR)]
kus_tas=[(xy(k),k)for k in kusur if k[3] in (K_EKSIK,K_COKUK,K_KIRIK)]
engel=unary_union([sh.MultiPoint([xy(r)for r in trees+lamps]).buffer(.95),sh.MultiPoint(esya).buffer(1.3) if esya else Point(0,0).buffer(.01),mass.buffer(.75),alan_tum.buffer(2.5),yaya_yolu.buffer(1.9),unary_union([LineString([xy(k),xy(k[2:])])for k in rails if k[4]]).buffer(.8)])
sh.prepare(engel)
rota=[];en=(0,None)
for no,line in enumerate(zhat):
 if line.length<140 or any(walk(main[k])for k,_ in zincir[no]):continue
 for u0 in range(0,int(line.length-130),10):
  seg=substring(line,u0,u0+130)
  if sinif(sokak(seg.interpolate(65).coords[0]))!='arka' or seg.distance(akis)<14 or seg.intersects(temiz) or seg.distance(yaya_yolu)<1.2:continue
  yakin_k=[(seg.project(Point(p)),p,k)for p,k in kus_yol if seg.distance(Point(p))<1.7]
  puan=len(yakin_k)+4*sum(k[3]==K_CUKUR for _,_,k in yakin_k)
  if puan>en[0]:en=(puan,(seg,yakin_k))
seg,yakin_k=en[1]
nokta=[(u0,seg.interpolate(u0).coords[0])for u0 in range(0,131,8)]
for u0,p,k in sorted(yakin_k,key=lambda t:(t[2][3]==K_CUKUR,t[0])):
 nokta=[(u1,q0)for u1,q0 in nokta if abs(u1-u0)>4.5]+[(u0,p)]
nokta.sort()
rota.append([p for _,p in nokta])
print('sürüş rotası 0 (yol) %.0f m, hedef kusur %d, türler %s'%(seg.length,len(yakin_k),dict(collections.Counter(k[3]for _,_,k in yakin_k))))
# Rota 1: yaya sokağının ekseninde, taş kusurlarının tam üstünden.
en=(0,None)
for no,line in enumerate(zhat):
 if line.length<110 or not all(walk(main[k])for k,_ in zincir[no]):continue
 for u0 in range(0,int(line.length-100),8):
  seg=substring(line,u0,u0+100)
  if seg.intersects(temiz) or seg.distance(alan_tum)<4:continue
  yakin_k=[(seg.project(Point(p)),p,k)for p,k in kus_tas if seg.distance(Point(p))<1.05]
  if len(yakin_k)>en[0]:en=(len(yakin_k),(seg,yakin_k))
seg,yakin_k=en[1]
nokta=[(u0,seg.interpolate(u0).coords[0])for u0 in range(0,101,8)]
for u0,p,k in sorted(yakin_k):
 nokta=[(u1,q0)for u1,q0 in nokta if abs(u1-u0)>4.]+[(u0,p)]
nokta.sort();rota.append([p for _,p in nokta])
print('sürüş rotası 1 (yaya sokağı) %.0f m, hedef taş %d, türler %s'%(seg.length,len(yakin_k),dict(collections.Counter(k[3]for _,_,k in yakin_k))))
# Rota 2: düz bir kaldırım parçası, bordürden 1,05 m içeride. Işıklardan en az 30 m uzak.
aday=[]
isik_a=sh.MultiPoint(isik).buffer(22)
for line in lines(bordur):
 if line.length<36:continue
 for yan in (1.05,-1.05):
  ofs=line.offset_curve(yan)
  if ofs.is_empty or ofs.geom_type!='LineString' or ofs.length<36:continue
  for u0 in range(0,int(ofs.length-34),3):
   # Hattın iki ucunda 4 m boşluk: pilot durana kadar engele yaklaşmasın.
   genis=substring(ofs,u0,u0+34);seg=substring(ofs,u0+4,u0+30)
   if not walkway_v.contains(genis) or engel.intersects(genis) or genis.intersects(temiz) or genis.intersects(isik_a):continue
   if dist(genis.coords[0],genis.coords[-1])<genis.length*.99:continue
   n1=sum(seg.distance(Point(p))<.36 for p,k in kus_tas)
   aday.append((n1,seg))
aday.sort(key=lambda t:-t[0])
print('kaldırım rotası adayı',len(aday),[a0[0]for a0 in aday[:5]])
if aday and aday[0][0]>=5:
 n1,seg=aday[0]
 rota.append([seg.interpolate(u0).coords[0]for u0 in range(0,27,2)])
 print('sürüş rotası 2 (kaldırım) %.0f m, üstünden geçilen taş %d'%(seg.length,n1))
assert len(rota)>=2
out.clear();out.append('// Scripts/t41_sehir.py | © OpenStreetMap contributors, ODbL 1.0 | https://osm.org/copyright')
table('Eskilik',[(b['sev'] if b else 0,)for b in bina])
table('Kusur',kusur);table('Santiye',oge)
table('T41Rota',[(*pos(p),no)for no,r in enumerate(rota)for p in r])
table('SantiyeYer',[(*pos(s0['m']),round(degrees(angle(s0['a'],s0['c']))*100),round(s0['L']*100),s0['no'])for s0 in santiye])
result='\n'.join(out)+'\n';dest=C/'T41Veri.inl'
if '--test' in sys.argv:assert dest.read_text()==result
else:
 dest.write_text(result)
 W41=R/'work/t41';W41.mkdir(exist_ok=True)
 (W41/'yerlesim.json').write_text(json.dumps(dict(
  santiye=[dict(ad=s0['ad'],tur=s0['tur'],bina=s0['no'],us=s0['m'],ue=pos(s0['m']),cephe_m=s0['L'],kat=s0['kat'],sokak=s0['sokak'],
   durak_m=min(dist(s0['m'],p)for p in durak),anit_m=dist(s0['m'],ANIT),eksen_m=s0['eksen_m'],akis_m=s0['akis_m'],bakis=[bakis('santiye-'+s0['ad'],s0),bakis('santiye-'+s0['ad']+'-b',s0,11,-1)])for s0 in santiye],
  eski={k+':E%d'%j:say[(k,j)]for k in ORAN for j in range(4)},arka_oran=arka_oran,kusur=dict(sayim),
  terk=[dict(bina=b['no'],us=b['m'],sokak=b['sokak'],kat=b['kat'])for b in yakin if b['sev']==3]),ensure_ascii=False,indent=1,default=str))
print('T41 YERLEŞİM PASS',len(result))
