"""t41 kıvrım ve yerleşim ölçütleri. Üretilmiş tabloları yeniden hesaplayıp karşılaştırır.
python3 Scripts/t41_test.py   (Python 3.13+, Shapely 2.2)
"""
import os,sys,subprocess
os.environ['T38_KONTROL']='1'
from t38_ag import *
def xy(v):return (-v[0]/100,-v[1]/100)
def sapmalar(g):
 for p in parts(g):
  for ring in [p.exterior,*p.interiors]:
   r=list(ring.coords)[:-1];n=len(r)
   for i in range(n):
    a,b,c=r[i-1],r[i],r[(i+1)%n]
    t=degrees(angle(b,c)-angle(a,b));yield abs((t+180)%360-180),b,min(dist(a,b),dist(b,c))
eski=[t for t,_,_ in sapmalar(road)];yeni=list(sapmalar(road_v))
# Görünür köşe: iki kenarı da 25 cm'den uzun. Sivri refüj uçlarındaki 12-30 cm yarıçaplı
# yaylar birkaç kısa parçadan oluşur; bunlar köşe sayılmaz.
gor=[(t,b)for t,b,l in yeni if l>.25]
s30=[(round(t,1),tuple(round(v,1)for v in b))for t,b in gor if t>30]
s20=sum(20<t<=30 for t,_ in gor)
print('KIVRIM yol köşesi önce %d sonra %d | görünür 20 derece üstü önce %d sonra %d | 45 üstü önce %d sonra %d | en sert görünür köşe önce %.1f sonra %.1f | keskin bırakılan %d'%(
 len(eski),len(yeni),sum(t>20 for t in eski),sum(t>20 for t,_ in gor),sum(t>45 for t in eski),sum(t>45 for t,_ in gor),max(eski),max(t for t,_ in gor),keskin))
print('KIVRIM 30 derece üstü görünür köşeler',s30[:12])
assert len(s30)<=keskin+3,s30
assert s20<=15,s20
# Geri çekilme: dik köşe en çok 1,0 m, iğne uç en çok 2,5 m (35 cm'den dar kısmı) geri çekilir;
# yuvarlatma refüj ucunu ya da iki yol arasındaki yaya boynunu silmez.
disi=road_v.envelope.buffer(60).difference(road_v)
# Üstünde nesne olan ya da 8 m²'den büyük (iğne olmayan) her eski ada ve yaya boynu yerinde durmalı.
adalar=[p for p in parts(road.envelope.buffer(60).difference(road)) if p.area>=8 and sh.maximum_inscribed_circle(p).length>=.3]
kayip=[round(p.area,1)for p in adalar if p.intersection(disi).area<.6*p.area]
print('KIVRIM eski ada ve yaya boynu %d, yuvarlatmada kaybolan %d %s'%(len(adalar),len(kayip),kayip));assert not kayip
cekilme=[Point(b).distance(disi)for t,b,l in sapmalar(unary_union(adalar)) if t>25 and l>.6]
print('KIVRIM köşe geri çekilmesi en çok %.2f m, ortanca %.2f m (%d köşe)'%(max(cekilme),sorted(cekilme)[len(cekilme)//2],len(cekilme)))
assert max(cekilme)<=2.55,max(cekilme)
print('KIVRIM yuvarlatmanın yola kattığı en büyük tek parça %.1f m²'%max((p.area for p in parts(road_v.difference(road))),default=0))
korunan_oran=1-road.difference(road_v).area/road.area
print('KIVRIM eski yol alanının korunan oranı %.4f, eklenen %.1f m², çıkan %.1f m²'%(korunan_oran,road_v.difference(road).area,road.difference(road_v).area))
assert korunan_oran>=.995
ic=road_v.buffer(.05)
assert all(ic.contains(street(e))for e in main if not walk(e)),'eksen yol dışında'
print('KIVRIM taşıt ekseni yol içinde',sum(not walk(e)for e in main),'/',sum(not walk(e)for e in main))
# Şerit kesikleri yuvarlatılmış eksenden sapmasın.
eks=unary_union(zhat)
en=max(eks.distance(Point(xy(r)))for r in serit)
print('KIVRIM şerit kesiği %d, eksenden en büyük sapma %.3f m'%(len(serit),en));assert en<=.05
# Bordür zinciri: ardışık satırlar uç uca.
bordur=[r for r in rails if r[4]==0]
bagli=sum(a[2:4]==b[:2] for a,b in pairwise(bordur))
print('KIVRIM bordür parçası %d, uç uca bağlı %d, zincir %d'%(len(bordur),bagli,len(bordur)-bagli))
yol_ic=road_v.buffer(-.05);sh.prepare(yol_ic)
# Eski geometriye bağlı nesneler asfaltta kalmasın.
esn=(C/'Esnaf.inl').read_text()
esya=[xy(tuple(int(x)for x in r.split(',')))for r in re.findall(r'\{([-\d,]+)\}',esn.split('int Esya[][5]={')[1].split('};')[0])]
bekle=[];direk=[]
for x,y,t,w,*_k in signal:
 cx,cy=-x/100,-y/100;t0=radians(t/100);vx,vy=-sin(t0),cos(t0)
 direk.append((cx+vx*(w/100+.41)-cos(t0)*2.38,cy+vy*(w/100+.41)-sin(t0)*2.38))
 if not _k[-1]:bekle.append((cx+vx*(w/100+.65),cy+vy*(w/100+.65)))
sayim={'ağaç':[xy(r)for r in trees if -r[0]/100>4],'fener':[xy(r)for r in lamps],'durak':list(stops),'saksılık':[xy(r)for r in boxes],
 'bekleyen yaya':bekle,'ışık direği':direk,'esnaf eşyası (bank, çöp kutusu, pano)':esya}
for ad,pts in sayim.items():
 n=sum(yol_ic.contains(Point(q0))for q0 in pts);print('KIVRIM yol içinde %s %d / %d'%(ad,n,len(pts)));assert n==0,ad
for ad,rows in [('yürüyüş hattı',walkers),('baba, çit ve korkuluk parçası',[r for r in rails if r[4]])]:
 n=sum(yol_ic.intersects(LineString([xy(r),xy(r[2:])]))for r in rows);n0=sum(road.buffer(-.05).intersects(LineString([xy(r),xy(r[2:])]))for r in rows)
 print('KIVRIM yol içinde %s %d / %d (t38 zemininde %d)'%(ad,n,len(rows),n0));assert n<=n0,ad
assert len(trees)==1246 and len(lamps)==188,'ağaç ya da fener eksildi'
print('KIVRIM PASS')
r=subprocess.run([sys.executable,'-B',os.path.join(os.path.dirname(__file__),'t41_sehir.py'),'--test'],capture_output=True,text=True)
for l in r.stdout.splitlines():
 if l.startswith(('eski bina','şantiye ','kusur toplam','desen','sürüş','T41')):print(l)
assert r.returncode==0 and 'T41 YERLEŞİM PASS' in r.stdout,r.stderr[-800:]
print('T41 STATİK PASS')
