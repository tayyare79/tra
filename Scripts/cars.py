for k,h in [('Inci','ebedef'),('Visne','861128'),('Antrasit','3f4954'),('Gumus','9fa4a8'),('Denim','2f5775'),('Taksi','f5a51e')]:
 m=mat(k,h,.225,.34);m.node_tree.nodes.get('Principled BSDF').inputs['Coat Weight'].default_value=.75
mat('OtoCam','19232f',.105,.27);mat('Lastik','181818',.8);mat('Far','d2d7da',.19,.52);mat('Stop','b81113',.2,.35)
def car(x,y,k,a=0,van=False,scale=1):
 start=len(B.v)
 def shell(rows,l,material,smooth=True):
  faces=[]
  for i in range(len(rows)-1):
   for j in range(l):
    t=i*l;w=(j+1)%l
    faces.append((t+j,t+w,t+l+w,t+l+j))
  B.push([p for r in rows for p in r],faces,material,smooth)
 def ring(x,w,z,h):
  return [(x,w*math.copysign(abs(cos(i*pi/12))**.45,cos(i*pi/12)),z+h*math.copysign(abs(sin(i*pi/12))**.48,sin(i*pi/12))) for i in range(24)]
 def body(rows,m):
  rr=[ring(*r) for r in rows]
  shell(rr,24,m)
  face(rr[0][::-1],m);face(rr[-1],m)
 if van:
  body([(-3.1,.9,.76,.47),(-2.94,1.01,.78,.57),(-2.4,1.06,.79,.58),(2.8,1.06,.8,.6),(3.03,1,.82,.53)],k)
  body([(-2.55,.96,1.13,.19),(-1.78,1,1.77,.69),(-1.55,1,1.78,.77),(2.84,1.01,1.78,.8),(3.01,1,1.77,.76)],k)
  box(.65,0,2.59,4.52,1.97,.095,k)
  for side in [-1,1]:
   box(.42,side*1.018,1.8,4.85,.04,.78,'OtoCam')
   box(.5,side*1.057,.62,4.9,.045,.16,'Grafit')
   for j in [-1.23,-.27,.73,1.72,2.72]:box(j,side*1.046,1.8,.037,.045,.8,'Grafit')
   for j in range(21):box(-1.11+j*.192,side*1.069,1.31,.092,.018,.047,'Stop')
   box(-2.03,side*1.13,1.51,.15,.22,.31,'Grafit')
   box(3.04,.876*side,.96,.08,.16,.56,'Stop')
  box(3.023,0,1.83,.045,1.83,.8,'OtoCam');box(3.031,0,.53,.12,2.1,.21,'Grafit');box(3.105,0,.83,.025,.55,.155,'Beyaz')
  face([(-2.58,-.94,1.28),(-1.89,-.91,2.31),(-1.89,.91,2.31),(-2.58,.94,1.28)],'OtoCam')
  wheels=[-2.1,1.95];r=.396;W=1.053
 else:
  body([(-2.28,.57,.505,.174),(-2.23,.78,.53,.24),(-2.02,.877,.54,.311),(-1.65,.918,.546,.353),(-1,.91,.58,.39),(.1,.907,.581,.4),(1.53,.93,.603,.436),(2.045,.893,.61,.405),(2.23,.76,.623,.31),(2.27,.58,.635,.25)],k)
  body([(-1.35,.78,.90,.048),(-1.21,.82,.936,.065),(-.49,.741,1.168,.25),(-.23,.738,1.169,.296),(.6,.73,1.17,.288),(.92,.73,1.14,.261),(1.66,.77,.961,.084)],k)
  for s in (-1,1):
   def window(poly):
    verts=[(xx,s*(.866-.292*(z-.94)),z) for xx,z in poly]
    if s==1:verts.reverse()
    face(verts,'OtoCam')
    for p,q in zip(verts,verts[1:]+verts[:1]):rod(p,q,.012,'Grafit',6)
   window([(-1.123,.952),(.101,.98),(.101,1.39),(-.366,1.365),(-.62,1.272)])
   window([(.167,.982),(1.387,1.027),(.838,1.344),(.617,1.388),(.167,1.39)])
   rod((-1.19,s*.872,.94),(1.437,s*.87,1.016),.011,'Krom')
   rod((-1.066,s*.891,.285),(1.139,s*.891,.29),.025,k)
   for xx in [-.09,1.004]:box(xx,s*.897,.827,.178,.04,.032,'Krom')
   for xx in [-.99,.122,1.084]:rod((xx,s*.915,.273),(xx,s*.915,.878),.004,'Grafit',5)
   box(-.87,s*.955,1.014,.19,.236,.108,k)
   box(-.763,s*.988,1.022,.02,.16,.079,'OtoCam')
   rod((-2.278,s*.416,.674),(-2.102,s*.793,.712),.072,'Far',16,.067)
   rod((-2.283,s*.389,.663),(-2.132,s*.744,.68),.041,'Krom',12,.056)
   rod((-2.223,s*.389,.631),(-2.055,s*.785,.658),.025,'Krom',12,.033)
   rod((-1.238,s*.746,.969),(-.444,s*.672,1.412),.036,k,10)
   rod((-1.21,s*.712,.994),(-1.16,s*.03,1.035),.012,'Grafit',8)
   rod((-2.17,s*.586,.749),(-1.286,s*.665,.94),.007,'Grafit',6)
   rod((2.262,s*.45,.785),(2.12,s*.829,.802),.092,'Stop',12,.09)
   box(-2.225,s*.616,.412,.077,.195,.071,'Grafit')
   rod((-2.272,s*.625,.416),(-2.242,s*.625,.416),.032,'Far')
  face([(-1.275,-.734,.982),(-.414,-.667,1.439),(-.414,.667,1.439),(-1.275,.734,.982)],'OtoCam')
  face([(.872,-.673,1.417),(1.629,-.74,1.033),(1.629,.74,1.033),(.872,.673,1.417)],'OtoCam')
  box(-2.274,0,.647,.043,.82,.13,'Grafit');box(-2.289,0,.411,.046,.908,.102,'Lastik')
  box(-2.296,0,.532,.032,.49,.114,'Beyaz');box(2.276,0,.701,.029,.507,.12,'Beyaz')
  for z in [.618,.672]:box(-2.303,0,z,.016,.811,.008,'Krom')
  rod((-2.336,0,.655),(-2.29,0,.655),.052,'Krom',16)
  wheels=[-1.421,1.418];r=.324;W=.912
 for xx in wheels:
  for s in [-1,1]:
   def disk(offset,depth,rad,mat):rod((xx,s*(W+offset-depth),r),(xx,s*(W+offset),r),rad,mat,24)
   disk(.014,.21,r*1.083,'Lastik');disk(.043,.19,r,'Lastik');disk(.048,.02,r*.703,'Krom');disk(.053,.012,r*.61,'Grafit')
   for j in range(10):
    t=j*pi/5;rod((xx,s*(W+.059),r),(xx+.62*r*cos(t),s*(W+.059),r+.62*r*sin(t)),.019,'Krom',6,.013)
   disk(.069,.022,.067,'Krom')
 for i in range(start,len(B.v)):
  b,c,d=B.v[i];B.v[i]=(x+scale*(b*cos(a)-c*sin(a)),y+scale*(c*cos(a)+b*sin(a)),d*scale+.024)
car(5.7,4.16,'Inci',-.03)
car(5.67,6.81,'Visne',-.11,False,.961)
car(5.43,15.39,'Visne',-.035)
car(5.73,19.22,'Inci',pi,True,.905)
car(1.57,36.3,'Inci',-pi/2,True,.69)
for j in range(61):
 y=22+3.45*j
 if j%7 in [0,1,2]:continue
 car(road(y)+5.22,y,pick(['Inci','Gumus','Antrasit','Denim','Inci']),pick([pi,0])+U(-.085,.085),False,U(.9,1.04))
flush('Araclar',.006)
