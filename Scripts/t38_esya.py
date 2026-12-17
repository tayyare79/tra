"""F4 için özgün sokak eşyaları. Ölçüler metre, +X ileri, dosyalarda Y ters."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
exec((R/'Scripts/t38_detay.py').read_text().split('def slats')[0].replace('work/t38-f3/modul','work/t38-f4/simge'))
for key,col in dict(Lastik="191919",Denim="2f5775",Visne="861128",Taksi="f5a51e",OtoCam="19232f").items():mat(key,col)
# Vertical wheels in the XZ plane and the loose spokes of the bicycle.
def hoop(x,y,z,r,wire,colour,n=24,horizontal=False):
 def p(a):
  s=sin(a)*r
  return (x+cos(a)*r,y+s if horizontal else y,z if horizontal else z+s)
 for j in range(n):rod(p(j*2*pi/n),p((j+1)*2*pi/n),wire,colour,6)
def wheel(x,y,z,r):
 hoop(x,y,z,r-.021,.024,'Lastik',32)
 hoop(x,y,z,r-.046,.012,'Gumus',24)
 for i in range(14):
  a=i*pi/7
  rod((x,y+.024*(-1)**i,z),(x+(r-.052)*cos(a),y,z+(r-.052)*sin(a)),.0033,'Celik',4)
 rod((x,y-.047,z),(x,y+.047,z),.024,'Fume',10)
for x in (-.434,.64):wheel(x,0,.348,.348)
for s in (-1,1):
 for i in [.319,.805]:line((-.434,s*.052,.348),(.114 if i<.6 else 0,s*.021,i),.014,'Petrol')
 line((.64,s*.051,.348),(.558,s*.016,.755),.019,'Kavun')
 line((.48,s*.038,.99),(.478,s*.267,1.015),.014,'Gumus')
 line((.478,s*.267,1.015),(.398,s*.269,1.023),.019,'Fume')
line((.108,0,.307),(0,0,.831),.028,'Petrol')
line((.108,0,.307),(.548,0,.739),.025,'Petrol')
line((0,0,.763),(.516,0,.789),.021,'Kavun')
line((.558,0,.705),(.48,0,.994),.019,'Fume')
line((0,0,.788),(-.017,0,.889),.016,'Gumus')
rod((-.104,0,.89),(.085,0,.894),.05,'Deri',10,.024)
rod((.106,-.095,.308),(.106,.095,.308),.08,'Celik',16)
line((-.45,-.061,.368),(.105,-.072,.38),.009,'Fume')
line((-.45,-.061,.323),(.105,-.072,.239),.008,'Fume')
box(.564,0,.843,.07,.06,.064,'Kirec')
box(-.075,0,.808,.051,.062,.055,'Nar')
bake('SehirBisikleti')
# Rotating crank, platform pedals stay close to the rider's feet.
line((-.156,-.103,0),(.156,-.103,0),.016,'Celik')
for s in (-1,1):
 line((0,.101*s,0),(.156*s,.101*s,0),.015,'Fume')
 rod((.156*s,.102*s,0),(.156*s,.198*s,0),.024,'Lastik',7)
bake('Aynakol')
for i,k in enumerate(['Petrol','Sarap','Lacivert']):
 for s in [-1,1]:
  for t in [-1,1]:rod((s*.176,.103*t,.041),(s*.176,.135*t,.041),.041,'Lastik',10)
  pole(s*.108,.074,.42,.462,.013,'Gumus')
  box(0,s*.126,.318,.369,.029,.438,k)
  for j in range(6):box(.062*j-.153,s*.144,.313,.022,.012,.408,'Gok' if i==0 else k)
 box(0,.074,.893,.245,.037,.035,'Fume')
 box(0,0,.309,.405,.242,.489,k)
 box(0,0,.312,.422,.017,.512,'Zift')
 box(0,0,.567,.165,.041,.029,'Fume')
 box(.071,-.156,.445,.082,.01,.037,'Keten')
 bake('Bavul'+str(i))
# Fishing rod, tip guides, reel, box and float.
rod((-.28,0,-.085),(.16,0,.052),.022,'Deri',8)
rod((.16,0,.052),(2.75,0,.86),.016,'Zift',7,.007)
for i in range(6):
 x=.17+i*.51
 pole(x,0,.307*x-.028,.056,.011,'Kavun',5)
line((0,0,0),(0,0,-.112),.021,'Celik')
rod((0,-.047,-.102),(0,.047,-.102),.064,'Fume',10)
line((2.72,0,.827),(3.2,0,-2.7),.003,'Gri')
bake('Olta')
pole(0,0,0,.332,.117,'Petrol',14,.16)
pole(0,0,.316,.024,.171,'Keten',14)
pole(0,0,.324,.01,.145,'Gok',14)
box(.237,.19,.12,.295,.203,.23,'Kahve')
box(.237,.19,.246,.313,.216,.058,'Hardal')
bake('Kova')
# Local gevrek cart with three rows of rings, striped canvas and a carry handle.
for s in [-1,1]:
 wheel(.075,.39*s,.238,.238)
 for t in [-1,1]:
  pole(.279*s,.622*t,.74,.713,.019,'Keten',7)
  pole(.268*s,.615*t,1.341,.406,.016,'Sarap',6)
 line((-.22,s*.686,.698),(-.22,s*.977,.69),.029,'Deri')
box(0,0,.472,.59,1.317,.53,'Sarap')
box(0,0,.767,.672,1.413,.096,'Keten')
for j in range(3):
 box(0,0,.813+.173*j,.588,1.26,.026,'Ceviz')
 for a in [-1,1]:
  for b in range(5):
   x=.134*a;y=(b-2)*.241
   hoop(x,y,.865+.173*j,.081,.029,'Tarcin' if (b+j)%2 else 'Hardal',12,True)
   for i in range(8):
    v=i*.785
    box(x+.081*cos(v),y+.081*sin(v),.894+.173*j,.016,.007,.004,'Kavun',v)
box(0,0,1.391,.673,1.374,.072,'Sarap')
for i in range(11):
 k='Keten' if i%2 else 'Sarap';y=(i-5)*.143
 for s in [-1,1]:
  face([(0,y-.072,1.958),(s*.54,y-.072,1.743),(s*.54,y+.072,1.743),(0,y+.072,1.958)],k)
  box(s*.54,y,1.715,.024,.144,.096,k)
yaz('GEVREK',.31,0,.47,.16,'Keten',w=1.15)
bake('Gevrek')
# Hinged front left/right door. Local hinge at X=0, panel extending aft.
for i,k in enumerate(['Inci','Denim','Visne','Taksi']):
 box(-.51,0,.606,1.02,.069,.592,k)
 box(-.51,0,1.074,.984,.035,.354,'OtoCam')
 for s in (-1,1):
  box(-.51+.492*s,0,1.065,.048,.045,.396,k)
  box(-.816,s*.052,.813,.163,.039,.035,'Gumus')
 box(-.507,0,1.267,1.03,.049,.036,k)
 box(-.51,0,.907,1.022,.072,.036,'Fume')
 bake('OtoKapi'+str(i))
