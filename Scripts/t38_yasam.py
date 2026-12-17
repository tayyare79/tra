"""F4. Kapı, tezgah, yürüyüş, istasyon ve araç kapısı için bağımsız açıklık denetimi."""
import sys
check='--test' in sys.argv
sys.argv.append('--test')
from t38_esnaf import *
import shapely.ops as so
adim=[]
fixed0=unary_union([mass,*taken,dis,pointsOfInterest.buffer(1.3),sh.MultiPoint([xy(k)for k in lamps+trees]).buffer(.41),*[rect(xy(b),radians(.01*b[2]),1.32,.58)for b in boxes]])
sh.prepare(fixed0)
places=[]
def add(kind,start,end,yaw=0,k=0):
 adim.append((kind,*pos(start),*pos(end),round(degrees(yaw)*100),k))
def clear(v):return not fixed0.intersects(v) and public.covers(v)
# Approach the middle of the actual door, or stop in front of a side window.
for row,s in zip(front,stalls):
 j,i,p,norm,yaw,width0,cafe,ks,n,typ=row
 shop=s[2]
 if not cafe or shop in (10,11,12,13):continue
 if not ks and Point(p).distance(prom)>39:continue
 if any(dist(p,m)<3.7 for m in places):continue
 counter=shop in (2,15) and ks
 window=not counter and (i+j)%3==0
 X=.67 if not (window or counter) else 1.21
 Y=(.83 if i%2 else -.83) if window else 0
 end=shift(p,norm,X,Y)
 start=shift(p,norm,2.58 if counter else 3.8,Y if counter else (-1.9 if i%2 else 1.9))
 mid=shift(p,norm,1.5,Y)
 if not clear(LineString([start,mid,end]).buffer(.35)) or not ped.buffer(2.9).covers(Point(start)):continue
 if Point(end).distance(road)<2.25:continue
 add(5 if counter else 3 if window else 4,start,end,yaw,shop)
 places.append(p)
# Side-by-side walking parties. Neither member starts in the cafe strip.
for l in lines(so.linemerge(prom)):
 for u in range(0,int(l.length)-12,22):
  a0=ab(l.interpolate(u+.5));b0=ab(l.interpolate(min(l.length-.5,u+20.5)))
  if dist(a0,b0)<12:continue
  t=angle(a0,b0)
  a0,b0=shift(a0,t,0,1.12),shift(b0,t,0,1.12)
  g=LineString([a0,b0]).buffer(1.02)
  if clear(g) and ped.covers(g):add(12,a0,b0,t)
# Find a free edge of each parking row. Leave the through-lane open.
parking=unary_union([rect(xy(v),radians(v[2]),2.14,.893) for v in cars])
used=set()
for i,(x,y,t,col,lot) in enumerate(cars):
 if lot in used:continue
 p=xy((x,y));yaw=radians(t)
 for side in [-1,1]:
  start=shift(p,yaw,3.57,2.21*side);end=shift(p,yaw,.44,1.32*side)
  zone0=LineString([start,end]).buffer(.31)
  if parking.intersects(zone0) or not clear(zone0) or not lots[lot].covers(zone0):continue
  swing=rect(shift(p,yaw,.12,side*1.32),yaw,.72,.43)
  if any(swing.intersects(rect(xy(row),radians(row[2]),2.15,.91))for h,row in enumerate(cars)if h!=i):continue
  # pos() negates both axes. Check the hinge and passenger in UE space.
  hand=-side
  a,b=pos(end)
  dot=(a-x)*cos(yaw)+(b-y)*sin(yaw)
  cross=(b-y)*cos(yaw)-(a-x)*sin(yaw)
  assert abs(dot+44)<1 and abs(cross*hand-132)<1
  hinge=shift((x,y),yaw,.92*100,hand*87)
  assert dist((a,b),hinge)>102+32
  add(11,start,end,yaw,hand*(col+1));used.add(lot);break
# A line of suitcases following the arcades, on the forecourt side of the benches.
for i in range(15):
 u=6.3+i%4*1.23
 a0,b0=station(u,-23+i*3.2),station(u,-5+i*3.2)
 if clear(LineString([a0,b0]).buffer(.62)):add(10,a0,b0)
out.clear()
out.append('// Scripts/t38_yasam.py | © OpenStreetMap contributors, ODbL 1.0 | https://osm.org/copyright')
table('Gunluk',adim)
result='\n'.join(out)+'\n'
dest=C/'Gunluk.inl'
if check:assert dest.read_text()==result
else:dest.write_text(result)
print('F4 YERLER',collections.Counter(v[0] for v in adim))
for k in [3,4,5,10,11,12]:
 at={10:(-27600,-13210),11:(-12400,16100)}.get(k,(-9550,-11600))
 print(k,sorted([v for v in adim if v[0]==k],key=lambda v:dist(v[1:3],at))[:2])
