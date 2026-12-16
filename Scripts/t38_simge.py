"""zsh Scripts/blend.sh -P Scripts/t38_simge.py
Özgün geometri. Yerel fotoğraflar yalnız oran incelemesi içindir.
Blender yüz yönü +X, seyircinin sağı +Y. Metre, UE Y ters.
"""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]
exec((R/'Scripts/terrace.py').read_text().split('for s in [-1,1]:')[0])
folder=R/'work/t38-f2/simge';folder.mkdir(exist_ok=True)
for key,h in dict(Kiremit='a35137',Hat='16325b',Gemi='f9f7ef',Vitrin='233e4b',Cam='345267',Sari='ecc961',Tugla='b68e6b',Tas1='c5ae8e',Tas2='d6bd99',Tas3='bfa485',Derz='947f6d',Silme='e0d1b7',Kirec='eee0c3',Yesil='2f594b',Koyu='1b2328',Tas4='8d867a',Kursun='535962',Gri='8b8984',Sac='c7ccd1',Golge1='2a2927',Pencere='46565b',Bakir='7b4934',Gumus='9ea5a8',MaviCam='57717b',Ah2='664435',Cam2='344145',Bordo='8c3430',Sararmis='e1d3b1',Hardal='c09050').items():mat(key,h)
def yaz(text,x,y,z,size,k='Beyaz',rot=pi/2):
 cur=bpy.data.curves.new('Harf','FONT');cur.body=text;cur.offset=.014
 cur.align_x='CENTER';cur.align_y='CENTER';cur.size=size*.785;cur.resolution_u=4
 ob=bpy.data.objects.new('Levha',cur);scene.collection.objects.link(ob);ob.location=(x,y,z);ob.rotation_euler=(pi/2,0,rot)
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.convert(target='MESH')
 bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 me=ob.data;B.push([v.co.copy()for v in me.vertices],[tuple(f.vertices)for f in me.polygons],k)
 bpy.data.objects.remove(ob,do_unlink=True)
def arch(x,y,z,r,w,depth,n=17):
 for i in range(n):
  a,b=[pi*t/n for t in (i+.015,i+.985)]
  stone=pick(['Silme','Tas1','Kirec','Tas2'])
  h=.145 if i==n//2 else 0
  B.push([(u,y+v*cos(t),z+v*sin(t)) for u in (x,x+depth+h)for t,v in [(a,r),(a,r+w+h),(b,r+w+h),(b,r)]],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],stone)
def archedglass(x,y,z,r,h):
 box(x,y,z+h/2,.12,2*r,h,'Golge1')
 y0=z+h
 for j in range(13):
  a,b=pi*j/13,pi*(j+1)/13
  face([(x+.066,y,y0),(x+.066,y+r*cos(a),y0+r*sin(a)),(x+.066,y+r*cos(b),y0+r*sin(b))],'Cam2')
  rod((x+.104,y,y0),(x+.104,y+r*cos(a),y0+r*sin(a)),.029,'Grafit',5)
 for f in (-.93,-.48,0,.48,.93):
  box(x+.08,y+f*r,z+h/2,.075,.065,h,'Ah2')
 for v in (z+.15,y0-.48,y0):box(x+.103,y,v,.13,2*r,.098,'Ah2')
 arch(x+.045,y,y0,r,.275,.26)
 for sign in (-1,1):
  box(x+.14,y+sign*(r+.134),z+h/2,.3,.28,h,'Silme')
  box(x+.18,y+sign*(r+.134),y0,.44,.45,.16,'Kirec')
def cornice(x,y,z,w):
 for i,(o,h,c) in enumerate([(.21,.22,'Derz'),(.28,.13,'Tas2'),(.43,.19,'Silme'),(.49,.09,'Tas4')]):
  box(x,y,z+sum([.22,.13,.19,.09][:i])+h*.5,o*2,w+o,h,c)
def window(x,y,z,w,h):
 box(x+.024,y,z,.12,w,h,'Golge1')
 for s in (-1,1):
  box(x+.095,y+.24*w*s,z,.055,.425*w,h*.93,'Cam2')
  box(x+.142,y+s*w/2,z,.25,.16,h+.25,'Silme')
  box(x+.154,y,z+s*h/2,.35,w+.42,.19,'Silme')
 box(x+.122,y,z+.24*h,.066,w,.071,'Ah2')
def gar():
 # G01-G07. The taller ticket hall and the low colonnade are separate bays.
 for x,y,w,h in [(-3,-28,28,10.15),(-1,-8,12,6.4),(0,8,20,6.4),(-2,32,28,6.4),(-6,56,20,10.65)]:
  box(x-7.5,y,h/2,15,w,h,'Derz')
  for i in range(int(h/.41)):
   for j in range(round(w/1.25)):
    pitch=w/round(w/1.25)
    box(x+.012,y-w/2+(j+.5)*pitch,(i+.5)*.41,.05,pitch-.018,.392,pick(['Tas1','Tas2','Tas3','Tas1','Tas2']))
  box(x,y,.45,.31,w,.85,'Tas4')
  cornice(x,y,h,w)
  box(x-7.5,y,h+.32,15.7,w+.15,.52,'Tas1')
  box(x-7.5,y,h+.68,15.8,w+.31,.19,'Kiremit')
  for s in (-1,1):
   box(x+.17,y+s*(w/2-.33),h/2,.4,.67,h,'Tas2')
   for j in range(int(h//.6)):
    box(x+.36,y+s*(w/2-.33),.31+j*.6,.11,.72,.54,'Silme')
  if h>8:
   cornice(x,y,4.85,w)
   for i in range(round(w/3.4)):
    v=y+(i+.5)*w/round(w/3.4)-w/2
    for z in (2.6,7.67):window(x,v,z,1.55,2.84)
   for i in range(4):
    for z in (2.6,7.67):
     box(x-2.1-3.48*i,y+w/2,z,1.67,.16,2.85,'Cam2')
  else:
   for i in range(round(w/4)):archedglass(x+.05,y+(i+.5)*4-w/2,.3,1.37,3.25)
 box(-6,8,8.88,11.4,16,3.76,'Kirec')
 cornice(-.3,8,10.7,16.5)
 box(-6,8,11.2,12,16.6,.25,'Kursun')
 archedglass(-.24,8,7.04,2.86,.56)
 for i in (-1,1):window(-.3,8+i*5.8,8.58,1.68,2.76)
 yaz('A L S A N C A K    G A R I',.56,8,6.02,1.02,'Hat')
 for j in range(70):box(.33 if -2<=-1+j*.67<=18 else -1.77,-1+j*.67,6.6,.38,.18,.46,'Kirec')
 # Clock tower with four separate dials, lintels, pitched cap.
 x=-.25;y=-37
 box(x-2.4,y,8.12,5,5.25,16.24,'Tas3')
 for z in (.68,5.26,10.4,11.4,15.55):
  box(x-2.4,y,z,5.58,5.76,.29,'Silme')
  box(x-2.4,y,z+.24,5.86,5.97,.14,'Derz')
 for i in range(4):
  t=i*pi/2;c=cos(t);s=sin(t)
  def p(v,r,z):return (x-2.4+c*v-s*r,y+s*v+c*r,z)
  rod(p(2.52,0,13.43),p(2.71,0,13.43),1.48,'Koyu',40)
  rod(p(2.7,0,13.43),p(2.75,0,13.43),1.32,'Gemi',40)
  for j in range(12):
   a=j*pi/6;rod(p(2.77,1.05*cos(a),13.43+1.05*sin(a)),p(2.77,1.25*cos(a),13.43+1.25*sin(a)),.048,'Koyu',6)
  for off,h in ((.96,.54),(-.65,.44)):rod(p(2.81,0,13.43),p(2.81,off,13.43+h),.069,'Koyu',6)
  face([p(3,-3,16.18),p(3,3,16.18),p(0,0,18.2)],'Kursun')
 for z in (2.9,8):window(x+.12,y,z,2.2,3.43)
 pole(x-2.4,y,18.17,1.5,.07,'Krom')
 # Platform canopy supported by tied frames. Keep the forecourt open.
 box(-19,10,7.21,11,113,.42,'Kursun')
 for j in range(12):
  pole(-21,-43+j*9.5,0,7.2,.22,'Koyu')
  for s in (-1,1):rod((-21,-43+j*9.5,4.7),(-21+s*3.5,-43+j*9.5,7.1),.12,'Grafit')
 bake('Gar')
def gates():
 for j in (-1,1):
  y=j*9
  box(-1,y,2.5,7.5,4,5,'Kirec')
  window(2.8,y,2.6,2.7,2.8)
  box(1,y,11.65,1.68,1.56,23.3,'Gemi')
  box(1,y,23.35,1.81,1.72,.22,'Sac')
  pole(1,y,23.38,4,.06,'Grafit')
  for x in (-3.5,2):
   for f in (2.25,6.2):pole(x,j*f,0,4.8,.265,'Gemi',20)
 box(-.85,0,5.08,9.4,24,.58,'Gemi')
 box(-.85,0,5.45,9.44,24,.14,'Kursun')
 yaz('KÜLTÜRPARK  LOZAN KAPISI',3.91,0,5.98,1.11,'Hat')
 for j in range(-6,7,2):box(.5,j,.54,.86,.25,1.08,'Gumus')
 bake('Lozan')
 # Thin concrete arch. Successive ribs share the same soffit radius.
 for i in range(36):
  a,b=i*pi/36,(i+1)*pi/36
  B.push([(x,r*cos(t),r*sin(t))for x in (-4,2.45)for t,r in [(a,8.6),(a,9.05),(b,9.05),(b,8.6)]],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'Gemi')
  rod((-4,8.59*cos(a),8.59*sin(a)),(2.4,8.59*cos(a),8.59*sin(a)),.04,'Gri',6)
 for j in (-1,1):
  box(-1.2,j*10,2.13,5.45,5.8,4.26,'Tas1')
  window(1.6,j*10,2.3,2.8,2.5)
  for n in (1.75,5.4):box(-1,j*n,1.95,2.55,.51,3.9,'Gri')
 box(-1,0,4.24,3.47,15.7,.86,'Kirec')
 yaz('KÜLTÜRPARK',.78,-2.51,4.24,1.08,'Kursun')
 yaz('MONTRÖ KAPISI',.78,4.07,4.19,.72,'Kursun')
 bake('Montro')
 for j in (-1,1):
  box(-1,j*12.5,2.23,6,9.1,4.46,'Cam')
  for n in range(9):box(2.02,j*(8.55+n),2.33,.16,.115,4.65,'Kursun')
  box(-1,j*13.2,4.78,7.4,11.4,.88,'Gemi')
  for n in (2,6,9):box(.03,j*n,2.23,2.84,.72,4.46,'Gemi')
 box(-1,0,6.43,6.5,19.2,4.1,'Gemi')
 for n in range(-5,6):
  box(2.31,n*1.41,6.92,.16,.67,2.48,'Cam2')
  pole(2.35,n*1.41,8.41,2.59,.043,'Grafit')
  face([(2.35,n*1.41,10.8),(2.35,n*1.41+.71,10.55),(2.35,n*1.41+.68,9.42),(2.35,n*1.41,9.65)],'Bordo')
 yaz('KÜLTÜRPARK  9 EYLÜL KAPISI',2.8,13,4.79,.82,'Hat')
 bake('Eylul')
 # P06/P07, open legs and projecting octagonal galleries.
 for i in range(4):
  a=i*pi/2
  def p(r,z):return (r*cos(a),r*sin(a),z)
  rod(p(2.55,0),p(1.52,42),.84,'Kirec',4,.59)
  for j in range(2,42,3):
   r=2.55-1.03*j/42
   box(*p(r,j),.96 if i%2 else .68,.68 if i%2 else .96,1.1,'Gri',a)
 pole(0,0,0,43,1.23,'Kirec',12)
 for z in (13,27,41.5):
  pole(0,0,z,.72,3.85,'Kirec',12,4.12)
  pole(0,0,z+.72,.18,4.13,'Kursun',24)
  for j in range(32):
   a=j*pi/16
   pole(3.94*cos(a),3.94*sin(a),z+.81,1.14,.039,'Grafit',5)
   rod((3.94*cos(a),3.94*sin(a),z+1.95),(3.94*cos(a+pi/16),3.94*sin(a+pi/16),z+1.95),.038,'Grafit',5)
 pole(0,0,42.45,2.45,2.7,'Kirec',12)
 pole(0,0,44.9,.46,3.08,'Kursun',16)
 pole(0,0,45,6,.125,'Grafit')
 for s in (-1,1):rod((0,0,45),(s*11,0,48),.15,'Kursun')
 bake('Parasut')
def iskele():
 # Retain original dock, ferry and flag rig. Replace only the terminal shell.
 k=(R/'Scripts/kiyi.py').read_text()
 exec(k[k.index('for i in range(7):'):k.index(' for j in range(10):')]+k[k.index(' pole(x,y,10.79'):k.index("flush('IskeleVapur")])
 v=(R/'Scripts/coast.py').read_text()
 exec(v[v.index('for a in [-1,1]:'):v.index('for i in range(13)')])
 box(78,129,.25,22,29,.54,'Beton')
 for x in [65.5,88.5]:
  for j in (-1,1):box(x,129+j*11.7,2.99,.46,.51,5.77,'Gemi')
 box(79.9,129,2.87,15.5,18.8,4.85,'Vitrin')
 for i in range(13):
  box(72.06,120+i*1.5,2.91,.125,.118,4.84,'Kursun')
  box(72.04,120+i*1.5,4.4,.126,1.34,1.44,'Cam')
 for l in (1.18,3.63,5.16):box(71.93,129,l,.145,18.71,.13,'Gumus')
 for i in range(7):box(70.1,123+i*2,1.07,1.26,.21,1.25,'Gumus')
 for z,w,h,d in [(5.64,25,.64,28.5),(6.07,25.22,.17,28.7),(6.84,14.6,1.48,14.86),(7.78,17,.32,18)]:
  box(77,129,z,w,d,h,'Cam'if z==6.84 else 'Gemi')
 for i in range(10):box(69.61,122.3+i*1.5,6.82,.24,.13,1.5,'Kursun')
 for j in range(8):
  box(88.9,116.65+3.6*j,.24,.48,.88,1.8,'Lastik'if 'Lastik'in materials else 'Grafit')
 box(64.43,129,5.72,.31,10.87,.86,'Gemi')
 yaz('A L S A N C A K',64.23,129,5.76,.98,'Hat',-pi/2)
 for j in (-1,1):
  box(77,129+j*14.24,5.73,10.6,.25,.86,'Gemi')
  yaz('A L S A N C A K',77,129+j*14.4,5.76,.94,'Hat',pi if j>0 else 0)
 for j in range(8):
  box(67.4+j*.15,129,.135+j*.05,.16,10,.1+j*.001,'Gri')
 bake('IskeleYeni')
gar();gates();iskele()
# Shared 3.2 m modules. The street-facing normal is +X. Scaling affects bay
# width only, never the original vertical storey count.
def bay(j):
 deep=j in (0,1,3,6,8,9)
 historic=j in (4,5,6)
 w=2.32 if not historic else 1.42
 wood='Ah2'if historic else ('Sac','Koyu','Kirec','Grafit')[j%4]
 frame=1.02 if j in (4,5) else .06
 if frame>1:
  w=2.05
  box(.54,0,1.58,1.02,2.5,2.8,'Hardal' if j==4 else 'Kirec')
  for z in (.18,2.88):box(.58,0,z,1.21,2.74,.14,'Ah2')
  for s in (-1,1):
   box(.58,1.25*s,1.61,.76,.1,1.92,'Cam2')
   rod((0,1.1*s,-.4),(1.01,1.1*s,.18),.068,'Grafit',6)
 h=2.5 if deep or historic else 1.8
 z=1.52 if deep or historic else 1.67
 box(frame+.016,0,z,.12,w+.17,h+.12,wood)
 for s in (-1,1):
  box(frame+.096,s*w*.25,z,.086,w*.473,h-.07,'Cam2'if j%3 else 'MaviCam')
  box(frame+.15,s*w*.25,z+h*.34,.031,w*.47,.047,wood)
  if historic and j==6:box(.22,s*.98,z,.16,.4,h,'Yesil')
 box(frame+.176,0,z-h*.5,.28,w+.24,.115,'Silme')
 if j in (1,3,8):
  height=[.47,1.52,.96][[1,3,8].index(j)]
  box(frame+.18,0,z+h/2-height*.5,.09,w+.05,height,'Sararmis' if j!=8 else 'Sac')
  for i in range(int(height/.13)):box(frame+.23,0,z+h/2-.12*i,.024,w,.017,'Gri')
 if deep:
  depth=.78 if historic else 1.08
  box(depth*.5,0,.044,depth,3.2,.145,'Silme')
  for f in (.22,.89,1.04):box(depth-.052,0,f,.059,3.2,.048,wood)
  if j in (3,9):
   box(depth-.068,0,1.55,.093,3.17,2.78,'MaviCam'if j==3 else 'Cam')
   for s in (-1,0,1):box(depth,s*1.54,1.49,.063,.061,2.93,'Gemi')
   box(depth,0,1,.05,3.2,.069,'Gemi')
  else:
   for i in range(9):box(depth-.052,i*.35-1.4,.59,.038,.036,.89,'Grafit')
 bake('Kat'+str(j))
def shop(j,name):
 trim=('Bordo','Ada','Hat','Kirec','Bakir','Hardal','Kursun','Yesil','Ah2','Bordo')[j]
 ink='Grafit' if j in (3,5) else 'Gemi'
 box(.055,0,1.81,.12,3.14,3.48,'Golge1')
 for i in [-1,0,1]:
  box(.11,i,1.53,.092,.91,2.66,('Cam2','Pencere','Vitrin')[i])
  box(.18,i-.46,1.51,.106,.055,2.97,'Grafit')
 for s in (-1,1):box(.16,1.54*s,1.85,.34,.17,3.68,'Silme')
 box(.227,0,3.36,.46,3.2,.83,trim)
 yaz(name,.47,0,3.39,min(.58,4.65/len(name)),ink)
 # Door handle, sill, product displays, and a warm interior transom.
 for i in (-1,0,1):
  box(.165,i,2.56,.06,.912,.27,'Bal' if (i+j)%4==0 else 'MaviCam')
  box(.194,i,2.39,.11,.919,.063,'Grafit')
 box(.244,.33,1.25,.07,.03,.56,'Sac')
 for i in (-1,1):
  box(.235,i,.355,.29,.91,.35,'Silme' if j%2 else 'Ceviz')
  if j in (1,4,8):
   for k in range(3):box(.21,i,.76+k*.17,.12,.545,.093,'Keten' if k==0 else 'Kursun')
  else:
   for k in range(3):box(.2,i-.25+k*.24,.69,.116,.175,.23+(k+j)%4*.089,pick(['Sararmis','Toprak','Keten','Ceviz','Ada']))
 if j%3!=2:
  for n in range(8):
   k=trim if n%2 or j%2 else 'Kirec'
   face([(.23,-1.6+n*.4,3.03),(1.35,-1.6+n*.4,2.7),(1.35,-1.2+n*.4,2.7),(.23,-1.2+n*.4,3.03)],k)
   box(1.35,-1.4+n*.4,2.59,.03,.4,.23,k)
  for s in (-1,1):rod((.13,s*1.54,2.4),(1.33,s*1.54,2.7),.029,'Kursun',6)
 bake('Dukkan'+str(j))
for i,n in enumerate(['FIRIN','KAHVE','BÜFE','KİTAP','LOKANTA','BAKKAL','TERZİ','ÇİÇEK','ÇAY EVİ','ECZANE']):
 bay(i);shop(i,n)
# Recessed doorways separate the shops. Extra bays carry a display or shutter.
for j in range(10,14):
 box(.035,0,1.85,.12,3.19,3.70,'Gri' if j==13 else 'Tas4' if j==10 else 'Cam2')
 for a in (-1,1):
  box(.11,a*1.52,1.85,.21,.14,3.7,'Kirec')
 if j==10:
  box(.13,0,1.51,.17,1.67,2.91,'Ah2')
  for a in (-1,1):box(.23,a*.394,1.92,.06,.694,1.81,'Cam2')
  box(.28,.11,1.18,.051,.04,.54,'Kirec')
  box(.17,0,3.12,.54,2.06,.16,'Kirec')
  for a in range(6):box(.16,-1.05,1.08+a*.089,.07,.25,.07,'Kursun')
  box(.16,1.09,2.1,.048,.38,.27,'Hat')
  yaz('17',.19,1.09,2.1,.19,'Gemi')
 if j in (11,12):
  for a in (-1,0,1):box(.1,a*.96,1.75,.07,.924,2.92,'Vitrin'if j==11 else 'Pencere')
  for h in (.47,.93,1.38):
   box(.17,0,h,.2,2.87,.04,'Ah2')
   for k in range(9):
    box(.173,-1.19+k*.298,h+.148,.128,.235,.24+U(-.04,.08),pick(['Sararmis','Toprak','Keten','Ceviz','Ada','Koyu']))
  for a in (-1,1):box(.242,.82*a,1.67,.082,.056,3.34,'Kirec')
  box(.141,0,3.42,.65,3.19,.49,'Silme'if j==11 else 'Kursun')
 if j==13:
  for i in range(27):box(.12,0,.08+i*.119,.07,2.91,.106,'Gumus')
  box(.22,0,3.43,.48,3.15,.48,'Sac')
 bake('Dukkan'+str(j))
# Small pavement seating groups fit a single frontage.
for i in [-1,1]:
 for a in [-1,1]:
  for b in [-1,1]:rod((.185*a,i*.683+.18*b,0),(.16*a,i*.683+.16*b,.443),.019,'Grafit',6)
  rod((.15*a,i*.85,.438),(.15*a,i*.899,.92),.02,'Kursun',6)
 box(0,.68*i,.465,.42,.41,.048,'Tik')
 for j in range(3):box(0,i*(.868+j*.009),.69+j*.09,.409,.048,.073,'Ah')
pole(0,0,0,.05,.21,'Grafit',12)
pole(0,0,.022,.706,.043,'Grafit',9)
for j in range(7):box(0,(j-3)*.1,.757,.726,.096,.062,'Ah' if j%2 else 'Tik')
for i in [-1,1]:
 pole(.04*i,.2*i,.788,.023,.094,'Kirec',9)
 pole(.04*i,.2*i,.81,.107,.047,'Bordo',8,.061)
bake('Kafe')
def agac():
 pole(0,0,0,3.5,.157,'Ah2',9,.094)
 for i in range(14):
  a=i*2.39996;t=U(.56,1.7)
  x,y,z=t*cos(a),t*sin(a),U(3.35,5.61)
  rod((0,0,2.38),(x,y,z),.066,'Ah2',6,.035)
  for j in range(40):
   b=j*2.396;c=U(.03,1.17);h=U(-.88,.92)
   p=Vector((x+cos(b)*c,y+sin(b)*c,z+h))
   for f in range(3):
    angle0=b+f*2.09
    v=Vector((cos(angle0),sin(angle0),U(-.8,1)))*U(.28,.61)
    u=Vector((-sin(angle0),cos(angle0),U(-.35,.4)))*U(.092,.192)
    face([p,p+v*.55+u,p+v,p+v*.56-u],pick(['Defne','Cim','Filiz','Defne']if h>0 else ['Yesil','Defne','Cim']))
 bake('Cinar')
agac()
for i,(n,back,ink) in enumerate([('P','Mavi','Gemi'),('Askeri bölge','Kirec','Grafit'),('LİMAN','Hat','Gemi'),('KIBRIS ŞEHİTLERİ','Mavi','Gemi'),('ALSANCAK','Hat','Gemi')]):
 w=(.9,2.24,3.25,3,3)[i]
 box(0,0,0,.102,w,.85,back)
 for s in (-1,1):
  box(.052,0,s*.397,.012,w-.05,.022,ink)
  box(.052,s*(w/2-.029),0,.012,.022,.8,ink)
 yaz(n,.065,0,.091 if i==3 else 0,(1,.33,.65,.277,.481)[i],ink)
 if i==3:yaz('CADDESİ',.067,0,-.18,.232,ink)
 bake('Levha'+str(i))
# Booth floor at zero, entrance on the left.
box(0,0,.53,2.15,2.26,1.06,'Kirec')
box(0,0,1.65,2.06,2.09,1.21,'Cam2')
for s in (-1,1):
 for t in (-1,1):box(s*1.03,t*1.075,1.64,.13,.13,1.29,'Gri')
box(0,0,2.37,2.31,2.37,.32,'Bordo')
box(0,0,2.6,2.49,2.52,.15,'Kirec')
yaz('OTOPARK',1.161,0,2.37,.261,'Kirec')
for a in (-1,1):
 box(.0,a*1.06,1.67,.152,.097,1.11,'Kirec')
 box(1.04,a*.5,1.65,.12,.09,1.2,'Kirec')
bake('Kulube')
