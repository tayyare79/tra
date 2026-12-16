"""Yerleşimi yeniden hesapla. Denetimde diske yazma ve kurulu tabloları karşılaştır."""
from pathlib import Path
import os
os.environ['T38_KONTROL']='1'
from t38_ag import *
import numpy as np

def m(p):return tuple(-v*.01 for v in p[:2])
def rect(p,t,h,w):
 return Polygon([shift(p,radians(t),u*h,v*w)for u,v in [(-1,1),(1,1),(1,-1),(-1,-1)]])
def px(p):return '%.2f,%.2f'%p

assert len(q['dugum'])==523 and len(q['kenar'])==714 and nx.is_strongly_connected(g)
assert sum(dist(p,z)>60 for p in stops[:6]for z in stops[6:])==48
assert min(r.distance(public) for r in built)>0
assert len(built)==len(blocks) and abs(sum(r.area for r in built)-mass.area)<.001
assert all(r.is_valid and r.exterior.is_ccw and not r.interiors for r in built)
assert all(b0[2]>390 and b0[3]>=2 and b0[1]>=3 for b0 in blocks)
assert abs(sum(abs((t[2]-t[0])*(t[5]-t[1])-(t[4]-t[0])*(t[3]-t[1]))/20000 for t in roofs)-mass.area)/mass.area<.0002
row=unary_union([Polygon([(-x,y)for x,y in f['xy']])for f in json.load(open(R/'work/t38-f2/ilk.json'))])
assert row.distance(allroad)>5.3 and not row.intersects(road)
assert not dis.intersects(unary_union([mass,row,public,gar,park]))
assert not gar.intersects(public)
depolar=unary_union(stores)
assert depolar.distance(mass)>.4 and depolar.within(north)
for l in [outside,continuation]:
 for engel in [depolar,mass]:
  print('dekor yolunun bina payı %.2f m'%l.distance(engel))
  assert l.distance(engel)>6.2
assert all(Point(m(t)).distance(outside)>4 for t in trees)
assert all(Point(m(t)).distance(mass)>.4 for t in trees if Point(m(t)).distance(outside)<8)
assert all(Point(m(t)).distance(outside)>9 for t in cargo)
yukler=[rect(m(t),t[2],4.86,1.44)for t in cargo]
for i,alan in enumerate(yukler):
 assert not alan.intersects(depolar)
 assert all(not alan.intersects(diger)for diger in yukler[i+1:]),i
for i,(x,y,t,w) in enumerate(gates):
 # Largest full cross-section, including projecting roof wings.
 front=[4,2.55,2.85][i]
 p=rect(shift((x,y),radians(t),(front-5.5)*.5),t,(front+5.5)*.5,[12,13,19][i])
 print('kapı',i+1,'taşıt ekseni',round(p.distance(allroad),2),'yaya alanı',round(p.distance(public),2))
 assert p.distance(public)>.4
par=[rect(m(r),r[2],2.06,.86)for r in cars]
for x,y,t,k in entries[:4]:
 par.append(rect(shift(m((x,y)),radians(.01*t),.55,-3.91),t*.01,1.08,1.13))
fences=unary_union([LineString([m(r),m(r[2:])])for r in rails if r[4]])
posts=[Point(m(x))for x in trees+lamps]
for x,y,t,w,no,arm,inverse in signal:
 p=m((x,y));theta=radians(t*.01)
 for s in [-1,1]:
  pt=Point(shift(p,theta,0,s*(w*.01+.65)))
  assert pt.distance(road)>.25 and pt.distance(mass)>.32,(p,pt)
 pole=Point(shift(p,theta,-2.38,w*.01+.41))
 assert pole.distance(road)>.12 and pole.distance(mass)>.12,(p,pole)
 posts.append(pole)
assert set(s[4]for s in signal)==set(range(7))
assert not sh.MultiPoint(posts).intersects(dis)
for n,r in enumerate(par):
 assert not r.intersects(mass) and not r.intersects(fences),(n,r.centroid)
 assert all(not r.intersects(b0) for b0 in par[n+1:])
pots=[rect(m(r),r[2]*.01,1.23,.49) for r in boxes]
obstacles=unary_union([mass,row,gar,dis,fences,*posts,*par,*pots])
print('yapı alan çakışması %.4f m2, yol çakışması %.4f m2'%(sum(r.area for r in built)-mass.area,mass.intersection(public).area))
print('en dar aks açıklığı',round(obstacles.distance(allroad),3),'m')
assert obstacles.distance(allroad)>=1.96
assert zone.buffer(.01).covers(allroad)
for i,entry in enumerate(entries):
 o=Point(m(entry));link=LineString([nearest_points(traffic,o)[0],o,lots[i].representative_point()])
 width0=2*link.distance(obstacles)
 print('P%d merkez koridoru %.2f m'%(i+1,width0))
 assert width0>=3.5 and zone.covers(link)
for i,p in enumerate(stops):
 k=q['durak'][i];link=LineString([p,d[k['id']]])
 u=link.distance(obstacles)
 assert zone.covers(link) and u>.85,(k['kod'],u)
 print(k['kod'],px(p),'engelsiz',round(u,2),'m')
for w in walkers:
 path=LineString([m(w),m(w[2:])])
 assert path.distance(allroad)>1.70 and path.distance(dis)>.5
print('14 durak, 182 yönlü çift, 48 alım teslim, %d ışık kolu, %d açık park yeri, %d park etmiş araç'%(len(signal),len(lots),len(cars)))
print('YERLEŞİM PASS')

# Reconstruct the permitted coastline, then verify the actual triangulated land
# and two 6,580 x 14,400 m bay tiles from below the horizon at all headings.
old=[(-float(x)/100,-65+2*i)for i,x in enumerate(re.findall(r'-?\d+',(C/'Kiyi.inl').read_text().splitlines()[2]))]
west=old+[(-v[1],236+i)for i,v in enumerate(uz[1:])]
base=Polygon(west+[(94,680),(94,-65)])
drive=zone.intersection(unary_union([base,box(-100,-400,900,-65),box(94,-65,900,680)]))
sample=[]
def iz(line):
 count=ceil(line.length/20)
 if count:sample.extend([ab(line.interpolate(i/count,normalized=True))for i in range(count)])
for section in parts(drive):
 for ln in lines(section.boundary):iz(ln)
for e in main:iz(street(e))
sample+=stops+[m(r)for r in entries]+[(x,y)for x,y,*_ in gates]+[(96.4,153),(273.4,132.1),(295.9,398.4)]
sample+=[(0,s)for s in [0,269,387,582]]
sample=np.unique(np.array(sample),axis=0)
land=unary_union([base]+[Polygon([m(p),m(p[2:]),m(p[4:])])for p in triangles if p[6] in (0,1,2,3,4,5,6)])
# Körfez düzleminin kapatabileceği boşlukları da yakala. Burada yalnız kara
# üçgenlerine bakılır. Dış kıyıdaki ortak sınırın alanı sıfırdır.
for ad,yuzey in [('sürüş',drive),('kaldırım ve yol',public),('yapı',mass),
                 ('sürüş ekseni',allroad.buffer(1.95)),('liman devamı',outside.buffer(3.85)),
                 ('Konak devamı',continuation.buffer(3.1))]:
 eksik=yuzey.difference(land)
 print(ad,'altında eksik kara %.6f m2'%eksik.area)
 assert eksik.area<1e-6,(ad,eksik.bounds)
bay=box(-6570,-7200,6590,7200)
for z in [land,bay]:sh.prepare(z)
# Project top, middle and bottom rays at both pitch limits, the default and
# rear view. A ray below zero can strike a roof first, but it must have a floor.
result=collections.Counter()
P=sample[:,None,:]
for pitch,height,offset in [(-35,5.9,5.19),(-10,3.11,6.23),(20,.85,6.22),(-10,3.11,-6.23)]:
 for yaw in range(0,360,30):
  Y=np.radians(yaw+np.array([-52,-26,0,26,52]))
  vec=np.stack((np.cos(Y),np.sin(Y)),axis=-1)
  origin=P-offset*vec[2]
  for angle0 in (pitch-36,pitch,pitch+36):
   if angle0>=0:
    result['gök']+=len(P)*len(vec);continue
   q0=origin+height/np.tan(np.radians(-angle0))*vec
   q1=origin+(height+.695)/np.tan(np.radians(-angle0))*vec
   ground=sh.contains_xy(land,q0[...,0],q0[...,1])
   ocean=sh.contains_xy(bay,q1[...,0],q1[...,1])
   result['kara']+=int(ground.sum());result['su']+=int((~ground & ocean).sum())
   result['açık']+=int((~ground & ~ocean).sum())
assert not result['açık']
print('tarama',len(sample),'konum, en çok 20 m aralık, 12 yön, 4 kamera, 15 ışın',sum(result.values()),dict(result))
print('SINIR GEOMETRİ PASS')
