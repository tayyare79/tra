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
    t=degrees(angle(b,c)-angle(a,b));yield abs((t+180)%360-180),b
eski=[t for t,_ in sapmalar(road)];yeni=list(sapmalar(road_v))
s30=[(round(t,1),tuple(round(v,1)for v in b))for t,b in yeni if t>30]
s20=sum(20<t<=30 for t,_ in yeni)
print('KIVRIM yol köşesi önce %d sonra %d | 20 derece üstü önce %d sonra %d | 45 üstü önce %d sonra %d | en sert önce %.1f sonra %.1f'%(
 len(eski),len(yeni),sum(t>20 for t in eski),sum(t>20 for t,_ in yeni),sum(t>45 for t in eski),sum(t>45 for t,_ in yeni),max(eski),max(t for t,_ in yeni)))
assert not s30,s30
assert s20<=15,s20
# Kavşak köşesi yarıçapı: yapı adalarında en küçük eğrilik yarıçapı.
kucuk=1e9
for p in parts(road_v.envelope.buffer(60).difference(road_v)):
 if p.area<400:continue
 r=list(p.exterior.coords)[:-1];n=len(r)
 for i in range(n):
  a,b,c=r[i-1],r[i],r[(i+1)%n]
  t=abs((degrees(angle(b,c)-angle(a,b))+180)%360-180)
  if t>4:kucuk=min(kucuk,min(dist(a,b),dist(b,c))/radians(t))
print('KIVRIM yapı adası köşesi en küçük yarıçap %.2f m'%kucuk)
assert kucuk>=1.5,kucuk  # plan 2,0 m hedeflemişti; dar yapı adalarında yarıçap adanın iç yarıçapıyla sınırlı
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
yol_ic=road_v.buffer(-.05)
for ad,tab in [('ağaç',trees),('fener',lamps)]:
 n=sum(yol_ic.contains(Point(xy(r)))for r in tab if -r[0]/100>4);print('KIVRIM yol içinde',ad,n);assert n==0
assert not any(yol_ic.contains(Point(p))for p in stops)
print('KIVRIM PASS')
r=subprocess.run([sys.executable,'-B',os.path.join(os.path.dirname(__file__),'t41_sehir.py'),'--test'],capture_output=True,text=True)
for l in r.stdout.splitlines():
 if l.startswith(('eski bina','şantiye ','kusur toplam','desen','sürüş','T41')):print(l)
assert r.returncode==0 and 'T41 YERLEŞİM PASS' in r.stdout,r.stderr[-800:]
print('T41 STATİK PASS')
