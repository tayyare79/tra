"""F3. Blender metre, vitrin normali +X, bakanın sağı +Y. Dış görsel yok.
zsh Scripts/blend.sh -P Scripts/t38_detay.py
"""
from pathlib import Path
import os
R=Path(__file__).resolve().parents[1]
src=(R/'Scripts/t38_simge.py').read_text()
exec(src[:src.index('def yaz(')].replace('work/t38-f2/simge','work/t38-f3/modul').replace('mkdir(exist_ok=True)','mkdir(exist_ok=True,parents=True)'))
for key,h in dict(Lamba='ffff00',Ampul='ffee00',Nane='748776',Kir='726a60',Pas='894832',Pus='a2a293',Inci='d4cab3',Demir='3d3931',Kepenk='899792',Zeytin='535839',Zift='181b1c',Perde='99968c',Tül='adafa3',Petrol='295060',Toz='98958c',Lacivert='142e55',Gok='647478',Kavun='edce90',Elma='a6412b',Kahve='58372c',Kirer='a49680',Kaya='847d6f',GriCam='3a4646',Celik='505453',Kirli='716654',Soba='6c706c',Sarap='702d31',Mint='487065',Nar='bc432a',Fume='272d30',Asi='be9655',Tarcin='aa6641',Uzum='4f3d48').items():
 mat(key,h)
# Flat contours. Fit to the available width, including dots and cedillas.
fonts=[bpy.data.fonts.load(str(p)) if p.exists() else bpy.data.fonts[0] for p in (Path('/System/Library/Fonts/Supplemental')/n for n in ['Arial Bold.ttf','Georgia Bold.ttf','Arial Narrow Bold.ttf'])]
def yaz(s,x,y,z,h,k='Kirec',rot=pi/2,w=2.83):
 cur=bpy.data.curves.new('Harf','FONT')
 cur.body=s;cur.align_x='CENTER';cur.align_y='CENTER';cur.resolution_u=2;cur.size=1
 cur.font=fonts[1 if s in ['Ada Kahvesi','Zeytin','İmbat','Telve','İki Çınar','Poyraz'] else 2 if len(s)>8 else 0];cur.space_character=1.06;cur.offset=0
 ob=bpy.data.objects.new('Harf',cur);scene.collection.objects.link(ob)
 bpy.context.view_layer.update()
 fac=min(w/ob.dimensions.x,h/ob.dimensions.y)
 ob.scale=(fac,fac,fac)
 ob.location=(x,y,z);ob.rotation_euler=(pi/2,0,rot)
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
 bpy.ops.object.convert(target='MESH')
 B.push([ob.matrix_world @ v.co for v in ob.data.vertices],[tuple(f.vertices)for f in ob.data.polygons],k)
 bpy.data.objects.remove(ob,do_unlink=True)
def line(p,q,r,k,n=5):rod(p,q,r,k,n)
def edge(x,y,z,w,h,k,t=.055,d=.055):
 for s in (-1,1):
  box(x,y+s*w/2,z,d,t,h+t,k)
  box(x,y,z+s*h/2,d,w,t,k)
def slats(x,y,z,w,h,k,step=.1):
 box(x,y,z,.062,w,h,k)
 for j in range(1,round(h/step)):
  box(x+.036,y,z+h*.5-j*step,.016,w,.015,'Kir')
def pot(x,y,z,size=1):
 pole(x,y,z,.36*size,.125*size,'Seramik',8,.19*size)
 pole(x,y,z+.335*size,.06*size,.20*size,'Deri',8)
 pole(x,y,z+.396*size,.012,.18*size,'Toprak',8)
 for i in range(22):
  a=i*2.4;r=U(.08,.31)*size;h=U(.12,.58)*size
  p=Vector((x,y,z+.4*size));u=Vector((cos(a)*r,sin(a)*r,h));v=Vector((sin(a),-cos(a),0))*.075*size
  face([p,p+u*.61+v,p+u,p+u*.56-v],pick(['Cim','Defne','Zeytin','Nane']))
def ac():
 box(0,0,0,.39,.88,.58,'Inci')
 box(.203,.254,0,.018,.258,.51,'Pus')
 box(.22,.30,.143,.017,.106,.05,'Petrol')
 for i in range(9):box(.229,.3,.045-i*.033,.02,.11,.012,'Kir')
 rod((.19,-.123,0),(.226,-.123,0),.248,'Golge1',16)
 for j in range(5):
  a=j*2*pi/5
  face([(.23,-.123+r*cos(a+t),r*sin(a+t))for r,t in ((0,0),(.186,0),(.222,.74),(.077,.85))],'Soba')
 for j in range(-4,5):
  l=math.sqrt(.24**2-(j*.052)**2)
  box(.241,-.123,j*.052,.016,l*2,.012,'Perde')
 for s in (-1,1):
  box(.014,s*.32,-.316,.48,.046,.047,'Celik')
  box(-.204,s*.32,-.14,.046,.046,.53,'Demir')
 line((0,.435,0),(.01,.507,-.15),.021,'Fume')
 line((.01,.507,-.15),(-.16,.524,-.51),.021,'Fume')
 bake('Klima')
 pole(0,0,0,1.06,.033,'Celik',6)
 rod((0,0,.85),(.156,.09,1.01),.095,'Kir',14,.384)
 rod((.156,.09,1.01),(.17,.098,1.023),.384,'Toz',14,.357)
 line((.31,.1,.71),(.58,.24,1.11),.015,'Celik')
 rod((.54,.24,1.1),(.6,.28,1.13),.046,'Koyu')
 bake('Canak')
def floors(j):
 # Sliding frames with independently occluded panels and stained sill.
 glazed=j in (3,9,11)
 solid=j in (1,8,10)
 rail=j in (0,1,3,6,8,9,10,11,12)
 historical=j in (4,5,6,13)
 oriel=j in (4,5)
 wood=['Soba','Kahve','Inci','Celik','Sarap','Kahve','Kahve','Pus','Fume','Kepenk','Kir','Kirec','Demir','Mint'][j]
 depth=.97 if oriel else .078
 width=2.06 if oriel else 1.24 if historical else 2.36 if rail else 1.91
 h=2.47 if rail or oriel else 2.08 if historical else 1.82
 z=1.49 if rail or oriel else 1.69
 if oriel:
  box(.49,0,1.51,.993,2.55,2.85,'Asi' if j==4 else 'Inci')
  for cz,w,d,col in [(.12,2.7,1.13,wood),(.28,2.57,1.045,'Kir'),(2.77,2.79,1.14,wood),(2.92,2.93,1.24,'Demir')]:
   box(d/2,0,cz,d,w,.125,col)
  for s in (-1,1):
   box(.535,1.288*s,1.625,.69,.065,1.85,'GriCam')
   for v in (.13,.94):box(v,s*1.296,1.5,.103,.1,2.56,wood)
   for v in (.68,2.13,2.56):box(.54,s*1.318,v,.83,.046,.086,wood)
   for v in (.17,.56):line((.015,1.08*s,-v),(.91,1.08*s,.102),.04,'Demir')
   for k in range(4):box(1.055,1.16*s,.62+.62*k,.076,.19,.48,wood)
  h=1.99;z=1.61
 if historical and not oriel:
  for s in (-1,1):
   slats(.135,s*1.04,z,.564,h,'Mint' if j==13 else 'Kahve',.155)
   box(.206,s*1.31,z,.092,.076,h,wood)
   for i in range(6):box(.075,s*1.51,i*.5+.25,.165,.174,.457,'Inci' if i%2 else 'Kirer')
  box(.13,0,2.84,.26,3.18,.17,'Silme')
 if not glazed:
  box(depth,0,z,.11,width+.16,h+.15,'Zift')
  count=3 if oriel or width>2 else 2
  for i in range(count):
   y=(i+.5-count/2)*width/count
   glass=('GriCam','Cam2','Pencere','Gok','GriCam','Fume')[(i+j*3)%6]
   box(depth+.072,y,z,.068,width/count-.04,h-.04,glass)
   a=width/count
   if (i+j)%3==0 or j==12:
    for t in range(4):
     box(depth+.12,y-a*.41+a*.074*t,z-.116,.027,a*.074,h-.29,'Perde' if t%2 else 'Toz')
   box(depth+.141,y,z+h*.267,.061,a,.045,wood)
   box(depth+.13,y-a*.5,z,.076,.062,h,wood)
   if j in (2,7,8,6):
    ht=[.48,.85,1.58,1.34][(i+j)%4]
    slats(depth+.193,y,z+h/2-ht/2,a-.021,ht,'Pus' if j==7 else 'Inci')
  edge(depth+.14,0,z,width,h,wood,.067,.083)
  box(depth+.154,0,z-h*.5,.32,width+.29,.122,'Kirer')
  box(depth+.201,0,z-h*.5+.059,.25,width+.31,.038,'Kirli')
  if not rail and j==2:
   for v in range(-6,7):box(.451,v*.156,1.09,.029,.024,.62,'Demir')
   for v in (.79,1.39):box(.451,0,v,.036,2.08,.042,'Demir')
 if rail:
  x=.76 if historical else 1.08
  box(x/2,0,.038,x,3.2,.165,'Inci' if j%2 else 'Kirer')
  box(x,0,-.014,.033,3.199,.047,'Kirli')
  if glazed:
   for s in (-1,1):box(x*.54,1.561*s,1.5,x*.93,.066,2.78,'GriCam')
   for i in range(4):
    y=i*.784-1.176
    box(x-.103,y,1.5,.088,.78,2.78,('Gok','Pencere','GriCam','Gok')[(i+j)%4])
    box(x-.037,y-.394,1.5,.084,.046,2.88,wood)
    if j==9 and i<2:slats(x-.031,y,2.35,.74,1.08,'Kepenk')
   for v in (.13,.94,2.47,2.88):box(x,0,v,.075,3.2,.083,wood)
  else:
   if solid:
    box(x-.089,0,.475,.128,3.18,.771,['Pus','Inci','Nane'][j%3])
    box(x-.056,0,.884,.199,3.196,.077,'Kirer')
    for i in range(9):
     y=U(-1.5,1.5);h0=U(.07,.55)
     face([(x+.001,y,.86),(x+.002,y+.045,.86),(x+.002,y+.014,.86-h0)],'Toz')
   for s in (-1,1):
    box(x*.5,s*1.565,1.06,x,.045,.051,wood)
    for i in range(5):box(x*i/5,s*1.564,.572,.037,.036,.973,'Demir')
   for v in ((.27,.44,.61,.78,.95) if j==12 else (.2,.87,1.06)):
    if not solid or v>.87:box(x-.01,0,v,.058,3.19,.043,wood)
   for i in range(3 if solid or j==12 else 18):
    box(x-.039,-1.55+i*(1.54 if solid or j==12 else .182),.566,.033,.027,.971,'Demir')
   if j==12:
    pot(.748,-.77,.132,.92);pot(.81,-1.29,.132,.72)
   if j==10:
    for i in range(10):
     y=-1.58+i*.316
     face([(.105,y,2.94),(1.24,y,2.21),(1.24,y+.316,2.21),(.105,y+.316,2.94)],'Keten' if i%2 else 'Sarap')
     box(1.24,y+.158,2.086,.021,.316,.253,'Keten' if i%2 else 'Sarap')
 bake('Kat'+str(j))
def produce(y,z,j):
 box(.29,y,z,.32,.81,.09,'Ah2')
 for a in range(5):
  box(.296,y-.305+.154*a,z+.146,.165,.117,.184+.063*((a+j)%3),('Deri','Sarap','Inci','Kavun','Mint')[(j+a)%5])
  box(.389,y-.305+.154*a,z+.148,.016,.102,.075,'Kirec')
def shop(j,title,subtitle,trim):
 # A sheltered shopfront. Back wall, fixtures, luminous transom, front jamb,
 # raised sign and the woven canopy are physically separate layers.
 food=j in [0,1,2,4,8,14,15,16,17,18,19]
 dark=trim in ('Kirec','Gemi','Kavun','Inci')
 ink='Bordo' if j==9 else 'Koyu' if dark else 'Keten'
 door='Kahve' if j in (1,8,14,17,19) else 'Fume' if j%3 else 'Soba'
 warm='Ampul' if j%2 else 'Lamba'
 box(.054,0,1.68,.123,3.2,3.33,'Golge')
 box(.144,0,1.68,.043,2.95,2.49,'Kirli' if food else 'GriCam')
 for i in range(8):
  box(.177,-1.3+.37*i,1.5,.034,.047,2.73,'Kahve' if food else 'Koyu')
 for s in (-1,1):
  box(.277,1.518*s,1.76,.58,.174,3.5,'Kirer' if j%2 else 'Soba')
  box(.39,1.452*s,1.36,.38,.05,2.68,door)
 for i in (-1,0,1):
  box(.22,.926*i,2.52,.048,.836,.334,'Kavun' if food else 'Pus')
  box(.305,.926*i,2.575,.039,.704,.069,warm)
  box(.469,.926*i-.46,1.39,.079,.055,2.71,door)
  if food and i!=0:
   pole(.371,i,2.1,.53,.009,'Fume',5)
   pole(.371,i,2.02,.18,.137,trim,9,.046)
   pole(.371,i,1.998,.046,.095,warm,9)
 for t in (.082,2.344,2.71):box(.497,0,t,.105,2.925,.069,door)
 box(.531,.391,1.11,.046,.038,.54,'Gumus')
 box(.183,0,1.161,.03,.828,2.2,'Zift')
 for v in (1.35,1.42):box(.521,0,v,.032,.82,.025,'Inci')
 for y in (-.942,.942):
  box(.314,y,.369,.41,.85,.612,'Ceviz' if food else 'Soba')
  for a in range(5):box(.528,y-.36+a*.18,.37,.023,.025,.57,door)
  box(.344,y,.704,.492,.895,.061,'Inci')
  if j==6:
   edge(.32,y,1.655,.733,1.02,'Demir',.081)
   box(.245,y,1.655,.06,.688,1.013,'Gok')
   rod((.376,y,.841),(.376,y,1.21),.082,'Keten',9,.057)
  elif j==7:
   for i in range(2):
    z=1.06+.753*i
    box(.237,y,z,.041,.757,.58,'Fume')
    for t in range(3):
     q=y+.213*(t-1)
     box(.289,q,z,.042,.148,.273,'Inci')
     box(.319,q,z,.026,.132,.24,['Gok','Petrol','Mint'][(t+i)%3])
     box(.32,q,z-.184,.026,.122,.054,'Keten')
  elif j in (3,5,9):
   for i in range(4):produce(y,.764+i*.371,j+i)
  elif j in (0,2,15,18):
   for i in range(3):
    z=.78+i*.306
    box(.32,y,z,.334,.847,.046,'Kirec')
    for t in range(4):
     a=y+(t-1.5)*.194
     pole(.348,a,z+.028,.167,.095,('Asi','Kavun','Elma','Zeytin')[(t+i+j)%4],6,.074)
   box(.365,y,1.626,.289,.842,.046,warm)
  elif j in (4,14,16,19,1,8,17):
   # From the street the menu has to read in the shade of the canopy.
   if y<0:
    box(.391,y,1.37,.078,.82,1.192,'Ceviz')
    box(.442,y,1.37,.032,.732,1.101,'Golge1' if j%2 else 'Yesil')
    foodlist={4:['BUGÜN','Çorba','Pilav','Köfte'],19:['MENÜ','Sarma','Güveç','Cacık'],14:['MEZE','Fava','Girit ezme','Turp otu'],16:['BALIK','Levrek','Çipura','Kalamar'],1:['SICAK','Türk kahvesi','Çay','Salep'],8:['KAHVE','Sade','Orta','Şekerli'],17:['TATLI','Sütlaç','İrmik','Kazandibi']}
    for k,txt in enumerate(foodlist[j]):yaz(txt,.466,y,1.741-k*.241,.124 if not k else .118,'Kavun' if not k else 'Kirec',w=.65)
    box(.465,y,1.626,.017,.61,.014,'Kavun')
    box(.457,y,.805,.103,.819,.045,'Ah')
    continue
   if j in (4,19):
    # Service counter. Enamel pots, lids, tureen handles and a dish rack.
    box(.346,y,.865,.371,.851,.261,'Gumus')
    for s in [-1,1]:
     u=y+s*.201
     pole(.338,u,1.001,.242,.14,'Toz' if s==1 else 'Sarap',12,.17)
     pole(.338,u,1.241,.03,.181,'Gumus',12)
     pole(.338,u,1.271,.057,.177,'Inci',12,.073)
     pole(.338,u,1.328,.047,.042,'Koyu',8)
     for a in [-1,1]:box(.341,u+a*.169,1.19,.11,.073,.05,'Fume')
    box(.317,y,1.599,.298,.866,.05,'Gumus')
    for i in range(3):
     for k in range(3+i):pole(.321,y+(i-1)*.271,1.63+k*.04,.034,.077,'Kirec',9,.118)
   elif j in (8,17,1):
    # Pastry case and copper hot water urn.
    for k in range(2):
     z=.79+.254*k
     box(.32,y,z,.348,.843,.04,'Gumus')
     for a in range(4):
      box(.353,y-.306+.205*a,z+.095,.23,.179,.126,'Bakir' if j!=17 else 'Kavun')
      box(.353,y-.306+.205*a,z+.16,.23,.179,.019,'Hardal' if j!=17 else 'Seramik')
    box(.315,y,1.308,.356,.839,.047,'Gumus')
    pole(.325,y+.086,1.334,.441,.196,'Bakir',14,.186)
    for z in [1.394,1.73,1.77]:pole(.325,y+.086,z,.028,.201,'Asi',14)
    pole(.325,y+.086,1.80,.106,.193,'Bakir',14,.04)
    rod((.496,y+.086,1.427),(.597,y+.086,1.427),.021,'Gumus')
    pole(.592,y+.086,1.381,.119,.02,'Gumus',6)
   else:
    for k in range(3):
     z=.778+.406*k
     box(.319,y,z,.364,.862,.044,'Ceviz')
     for i in range(5):
      u=y-.322+.16*i
      pole(.338,u,z+.027,.229,.052,'Yesil' if (i+k)%2 else 'Sarap',7)
      pole(.338,u,z+.08,.105,.054,'Keten',7)
      pole(.338,u,z+.256,.04,.052,'Gok',7,.022)
      pole(.338,u,z+.296,.056,.022,'GriCam',7)
 # Deep, varied fascia and fitted lettering.
 box(.295,0,3.236,.616,3.18,1.002,trim)
 if j%3==0:edge(.621,0,3.241,3.07,.884,ink,.019,.036)
 if j in (1,8,14,17):
  for t in range(15):box(.609,-1.49+.212*t,3.24,.032,.017,.96,'Kirli')
 yaz(title,.656,0,3.352 if subtitle else 3.24,.414 if subtitle else .474,ink)
 if subtitle:yaz(subtitle,.651,0,2.992,.156,ink,w=2.48)
 box(.337,0,3.748,.805,3.2,.082,'Kir')
 if j%2==0:
  for a in (-1,1):
   line((.62,.975*a,3.708),(.93,.975*a,3.741),.018,'Demir')
   box(.93,.975*a,3.699,.189,.223,.083,'Koyu')
   box(.927,.975*a,3.653,.154,.193,.019,warm)
 if food or j in (3,5,6):
  d=(1.39,1.84,1.63,1.25)[j%4]
  if j in (14,16,17,19):d=2.03
  z=2.37+(j%3)*.092
  cloth=['Sarap','Mint','Asi','Lacivert','Ceviz','Yesil','Uzum','Nane','Kahve','Bordo'][j%10]
  for i in range(12):
   a=-1.59+i*.265;b=a+.265
   tone='Keten' if i%2 and j%3==0 else cloth
   face([(.41,a,2.78),(d,a,z),(d,b,z),(.41,b,2.78)],tone)
   face([(d,a,z),(d,b,z),(d,b,z-.119),(d,(a+b)/2,z-(.179 if j%2 else .119)),(d,a,z-.119)],tone)
  line((d,-1.587,z),(d,1.587,z),.019,'Soba')
  for s in (-1,1):line((.473,s*1.464,2.19),(d,s*1.464,z),.022,'Celik')
  box(.697,0,2.581,.086,2.23,.041,warm)
 bake('Dukkan'+str(j))
def masa():
 # Independent café and restaurant sets, both within the original seating bay.
 for i in [0,1]:
  for s in [-1,1]:
   for t in [-1,1]:
    for b in [-1,1]:
     rod((.199*t,s*.676+b*.191,0),(.168*t,s*.676+b*.17,.433),.019,'Fume' if i else 'Kahve',5)
    rod((.166*t,s*.846,.419),(.174*t,s*.89,.89),.022,'Fume' if i else 'Kahve',6)
   if i:
    pole(0,s*.676,.42,.074,.218,'Mint',12)
    box(0,s*.879,.783,.405,.056,.214,'Mint')
    box(0,s*.883,.891,.382,.06,.037,'Asi')
   else:
    box(0,s*.675,.458,.425,.434,.059,'Kahve')
    for a in range(-2,3):rod((a*.059,s*.845,.486),(a*.059,s*.89,.866),.016,'Kahve',5)
    box(0,s*.883,.851,.409,.049,.064,'Ceviz')
  pole(0,0,0,.045,.222,'Fume',12)
  pole(0,0,.023,.697,.054,'Fume',8)
  if i:
   pole(0,0,.708,.056,.382,'Kahve',18)
   pole(0,0,.747,.024,.383,'Silme',18)
   for s in [-1,1]:
    pole(.048*s,.208*s,.772,.017,.091,'Kirec',10)
    pole(.048*s,.208*s,.79,.077,.043,'Kirec',10,.056)
    pole(.048*s,.208*s,.868,.003,.049,'Kahve',10)
    box(.117*s,.208*s,.838,.048,.028,.018,'Kirec')
   pole(-.218,0,.772,.131,.046,'Seramik',8,.033)
   for j in range(4):
    a=j*pi/2;t=(-.218+.063*cos(a),.061*sin(a),.99+.048*(j%2))
    rod((-.218,0,.878),t,.005,'Defne',4)
    pole(*t,.043,.039,'Nar' if j%2 else 'Kavun',6,.01)
  else:
   box(0,0,.738,.729,.79,.075,'Sarap')
   box(0,0,.785,.746,.798,.026,'Inci')
   for s in [-1,1]:
    box(s*.366,0,.686,.03,.798,.211,'Inci')
    box(s*.366,0,.608,.035,.798,.028,'Bordo')
    box(0,s*.394,.679,.744,.022,.238,'Inci')
    box(0,s*.394,.605,.745,.025,.031,'Bordo')
    pole(0,s*.205,.798,.026,.089,'Gri',12,.134)
    pole(0,s*.205,.825,.005,.121,'Kirec',12)
    box(.196*s,s*.19,.81,.078,.195,.021,'Mint')
    pole(-.217*s,.122*s,.8,.123,.034,'Gok',8,.043)
   box(-.252,0,.861,.078,.119,.127,'Ah2')
   for j in range(4):box(-.271+.012*j,0,.936,.009,.099,.086,'Keten')
  bake('Fincan' if i else 'Sofra')
def pavement():
 # A-board with two different readable sides.
 for s in (-1,1):
  for y in (-.352,.352):line((.219*s,y,0),(.05*s,y,1.142),.026,'Ah2')
  box(.122*s,0,.664,.043,.716,.91,'Koyu')
  edge(.156*s,0,.664,.706,.921,'Ah',.052,.049)
  for i,txt in enumerate(['MENÜ','Çorba','Köfte','Ayran']):
   yaz(txt,.162*s,0,.962-.196*i,.116,'Keten' if i else 'Kavun',s*pi/2,.57)
 bake('Menu')
 for i,(txt,back) in enumerate([('KAFE','Sarap'),('LOKANTA','Yesil'),('E','Bordo'),('BÜFE','Petrol'),('KUAFÖR','Uzum')]):
  for z in (-.248,.247):box(.571,0,z,1.145,.048,.043,'Fume')
  box(.747,0,0,.878,.168,.677,back)
  for s in (-1,1):
   yaz(txt,.747,.093*s,0,.463 if i==2 else .185 if i!=1 else .165,'Kirec',pi if s==1 else 0,.795)
  bake('Aski'+str(i))
 pot(0,0,0,1.36);bake('SaksiEv')
 box(0,0,.642,.337,.94,1.23,'Toz')
 edge(.191,0,.635,.87,1.104,'Soba',.024)
 for i in range(5):box(.183,0,.18+i*.059,.048,.69,.031,'Celik')
 box(.186,0,.895,.033,.19,.21,'Sari')
 yaz('!',.209,0,.894,.17,'Demir')
 box(.185,-.339,.625,.057,.056,.115,'Zift')
 box(0,0,1.274,.411,.99,.054,'Celik')
 bake('Pano')
 for j in range(3):
  y=(j-1)*.428;z=.023*j-.097*(j%2)
  box(.019+j*.007,y,z,.011,.451,.622,'Inci' if j%2==0 else 'Kirec')
  box(.041,y,z+.091,.016,.377,.245,['Sarap','Mint','Petrol'][j])
  for i in range(5):box(.044,y,z-.111-.033*i,.014,.281-.094*(i%2),.021,'Soba')
  if j==1:yaz('KONSER',.056,0,z+.09,.071,'Kirec',w=.356)
 bake('Ilan')
 for i in (-1,1):
  for j in (-1,1):rod((.246*i-.057,.478*j,.086),(.246*i+.057,.478*j,.086),.086,'Zift',7)
 box(0,0,.571,.764,1.24,.814,'Nane')
 box(0,0,1.014,.865,1.342,.11,'Yesil')
 box(-.026,0,1.102,.76,1.04,.099,'Zeytin')
 for i in (-1,1):
  for j in range(3):box(.39,.487*i,.845-.082*j,.024,.162,.061,'Nar' if j%2==0 else 'Keten')
  box(0,.65*i,.804,.125,.146,.127,'Soba')
 bake('Konteyner')
 # Parked step-through bike and a narrow electric scooter.
 for j in range(2):
  d=.65 if not j else .482
  h=.268 if not j else .113
  for s in (-1,1):
   r=.078 if not j else .046
   rod((s*d,-r,h),(s*d,r,h),h,'Zift',16)
   rod((s*d,-r-.01,h),(s*d,r+.01,h),h*.695,'Gumus',12)
   rod((s*d,-r-.02,h),(s*d,r+.02,h),h*.392,'Celik',10)
  box(0,0,h+.011,d*1.93,.316 if not j else .148,.098,'Bordo' if not j else 'Mint')
  line((d,0,h),(.326,0,1.046),.046,'Gumus')
  line((.326,-.29,1.057),(.326,.29,1.057),.035,'Zift')
  line((.11,0,h),(-.074,.291,0),.019,'Fume')
  if not j:
   rod((-.811,0,.507),(-.19,0,.569),.228,'Sarap',10,.24)
   rod((-.752,0,.721),(-.097,0,.721),.177,'Fume',10)
   rod((.518,0,.308),(.336,0,.928),.187,'Bordo',9,.116)
   rod((.304,0,1.039),(.494,0,1.039),.102,'Inci',10)
   for s in (-1,1):
    line((.326,s*.24,1.048),(.339,s*.313,1.288),.009,'Zift')
    rod((.327,s*.313,1.288),(.36,s*.313,1.288),.061,'Zift',9)
   box(-.748,0,.979,.41,.412,.348,'Fume')
   box(-.748,0,1.139,.422,.436,.067,'Soba')
  bake('SkuterEv' if j else 'MotorEv')
 for i in range(2):
  c='Tik' if i else 'Nane'
  for j in (-1,1):
   box(0,.691*j,.214,.44,.116,.428,'Kaya')
   if not i:box(-.203,.691*j,.68,.074,.08,.597,'Celik')
  for j in range(5):box((j-2)*.099,0,.454,.086,1.92,.065,c)
  if not i:
   for j in range(3):box(-.208,0,.698+j*.116,.075,1.92,.104,c)
  pole(0,1.514,0,.864,.236,'Celik',12)
  for j in range(12):
   a=j*pi/6
   box(.244*cos(a),1.514+.244*sin(a),.465,.025,.109,.67,c,a)
  pole(0,1.514,.864,.05,.248,'Gumus',12)
  pole(0,1.514,.915,.01,.185,'Zift',12)
  bake('Oturma'+str(i))
if __name__=='__main__':
 ac();pavement();masa()
 for j in range(14):floors(j)
 for j,t in enumerate([('Sokak Fırını','TAŞ FIRIN','Sarap'),('Telve','KAHVE EVİ','Petrol'),('KÖŞE BÜFE','','Kavun'),('İskele Kitap','SAHAF','Kahve'),('İki Çınar','LOKANTA','Yesil'),('BAKKAL','','Mint'),('IŞIL','KUAFÖR','Inci'),('Kordon','TELEFONCU','Lacivert'),('Ada Kahvesi','','Kahve'),('ECZANE','','Kirec'),None,None,None,None,('İmbat','MEYHANE','Sarap'),('Gevrekçi','','Inci'),('Poyraz','BALIK LOKANTASI','Petrol'),('Fincan Arası','KAFE','Mint'),('Kumru Durağı','','Bordo'),('Çınar Sofrası','EV YEMEKLERİ','Zeytin')]):
  if t:shop(j,*t)
