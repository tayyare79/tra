"""İzmir yolcu tekneleri. Baş +X, su düzlemi 0. Geometri metre cinsinden.
V01, V03 ve V07 oran çalışması. Fotoğraf, doku, marka veya yolcu taraması yok.
"""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
base=(R/'Scripts/t38_detay.py').read_text()
exec(base[:base.index("if __name__==")])
folder=R/'work/t38-f3/deniz'
folder.mkdir(exist_ok=True,parents=True)
for key,h in dict(Buz='e7e9e4',Al='b32324',Kizil='b93c23',Baca='9e753c',Yag='313439',Islak='27322f',KoyuMavi='103263',Deniz='143f8c',Alt='733b2a',Kabin='162334',Ufuk='293d50',IskeleCam='34424e',Lomboz='2e363c',Takoz='111619',Kordon='14513b',Iroko='693f26',Guverte='957864',Ten='b68868',Kum='d6ac86',Manto='543645',Kot='37455b',Yelek='da481a',IskeleBoya='c7c7bb').items():mat(key,h)
# Keep the F2 terminal and flagpole pivots. The ferry and the entire former
# ship-mounted rail assembly are no longer part of the static terminal.
b=src[src.index('def iskele():'):src.index('gar();gates();iskele()')]
b=b[:b.index(' k=(R/')]+''' for i in range(7):
  x=16+i*1.79;y=107-i*1.6
  pole(x,y,0,10.8,.069,'Krom');pole(x,y,10.79,.11,.085,'Sari')
 for y in (116.1,141.9):
  for h in (1.,1.51):rod((68,y,h),(89,y,h),.038,'Krom')
  for j in range(21):pole(68+j,y,.53,1,.033,'Grafit')
 for y in (115.8,123.5,133.4,142.15):
  pole(88.67,y,.52,.36,.125,'Takoz')
  pole(88.67,y,.86,.063,.19,'Takoz')
'''+b[b.index(' box(78,129,.25'):]
exec(b)
iskele()
def loft(rows,stages,offset=0):
 # Stations: longitudinal position, half breadth and sheer. At each height
 # vary the waterplane independently to keep flare at the bow.
 for a,b in zip(rows,rows[1:]):
  def pt(r,k,s):return (r[0]+k[3]*(max(0,r[0])/20)**3,offset+s*r[1]*k[1],k[0]+r[2])
  for low,high in zip(stages,stages[1:]):
   for side in (-1,1):
    face([pt(a,low,side),pt(b,low,side),pt(b,high,side),pt(a,high,side)],high[2])
   for r in (a,b):
    if r==rows[0] or r==rows[-1]:
     face([pt(r,low,-1),pt(r,low,1),pt(r,high,1),pt(r,high,-1)],high[2])
  face([pt(a,stages[-1],-1),pt(b,stages[-1],-1),pt(b,stages[-1],1),pt(a,stages[-1],1)],'Guverte')
def rail(a,b,h=1.,material='Buz',step=1.48):
 a,b=Vector(a),Vector(b)
 for z in (.43*h,h):
  u=Vector((0,0,z))
  line(a+u,b+u,.033 if z==h else .022,material)
 count=math.ceil((a-b).length/step)
 for i in range(count+1):pole(*a.lerp(b,i/count),h,.029,material,5)
def ring(x,y,z,r=.43):
 for j in range(14):
  def p(t,a):return (x+cos(t*pi/7)*a,y,z+sin(t*pi/7)*a)
  face([p(j,r),p(j+1,r),p(j+1,r*.625),p(j,r*.625)],'Buz' if j in (1,5,8,12) else 'Kizil')
def crew(x,y,z,shirt='Kot',yaw=0,sz=1,pose=0):
 c=cos(yaw);s=sin(yaw)
 def p(a,b,h):return (x+sz*(c*a-s*b),y+sz*(s*a+c*b),z+sz*h)
 skin=pick(['Kum','Ten'])
 for sign in (-1,1):
  foot=p(.075*sign*pose,.108*sign,.093)
  rod(foot,p(0,.082*sign,.899),.071,'Koyu',5,.099)
  rod(foot,p(.091+.075*sign*pose,.108*sign,.093),.077,'Yag',5)
  elbow=p(.028,.242*sign,1.085)
  line(p(0,.189*sign,1.374),elbow,.07,shirt)
  line(elbow,p(.211 if pose else .087,.21*sign,1.082 if pose else .843),.058,skin)
 rod(p(0,0,.811),p(0,0,1.358),.178,shirt,7,.223)
 rod(p(0,0,1.358),p(0,0,1.455),.22,shirt,7,.085)
 rod(p(0,0,1.447),p(.016,0,1.656),.098,skin,8,.143)
 rod(p(.016,0,1.649),p(0,0,1.753),.149,'Demir',8,.082)
def mast(x,z):
 pole(x,0,z,4.27,.079,'Buz',9,.034)
 for k in range(3):
  w=1.69-.46*k;h=z+1.12+k*.96
  line((x,-w,h),(x,w,h),.046,'IskeleBoya')
  for s in (-1,1):pole(x,s*w,h,.21,.057,'Yag',6)
  pole(x+.04,.02,h,.244,.162,'Buz',8)
 for s in (-1,1):line((x,s*2.9,z),(x,0,z+3.81),.012,'Celik')
 box(x+.14,0,z+.74,.265,2.76,.176,'Buz')
def classic():
 rows=[(-20.8,.1,.2),(-20.22,2.33,.12),(-19.31,3.48,.05),(-17.2,4.25,0),(-14,4.73,0),(-9,4.85,0),(7,4.85,0),(12.5,4.52,.02),(15.2,3.92,.1),(18.7,2.27,.26),(21.6,.12,.5)]
 loft(rows,[(-1.43,.71,'Alt',-.66),(.165,.94,'Alt',-.41),(.26,.946,'Kirli',-.36),(1.44,1,'Kordon',0),(1.57,1.012,'Takoz',0),(1.69,1,'Buz',0)])
 # White upper saloon wraps around a rounded bow, with a timber wheelhouse.
 for s in (-1,1):
  for i in range(6,len(rows)-1):
   (x,a,h),(u,b,k)=rows[i:i+2]
   face([(x,s*a,1.67+h),(u,s*b,1.67+k),(u,s*b,1.67+k+min(2.3,(u-7)*.288)),(x,s*a,1.67+h+min(2.3,(x-7)*.288))],'Buz')
   line((x,s*a,1.67+h+min(2.3,(x-7)*.288)),(u,s*b,1.67+k+min(2.3,(u-7)*.288)),.051,'Iroko')
  # Main deck passage by the boarding gate at x=-2.
  for lo,hi in [(-16,-3.38),(-.63,11.5)]:
   box((lo+hi)*.5,s*3.447,2.96,hi-lo,.21,2.59,'IskeleBoya')
   for j in range(7):
    u=lo+(j+.5)*(hi-lo)/7
    box(u,s*3.573,3.13,1.48,.071,1.138,'Iroko')
    box(u,s*3.622,3.123,1.378,.036,1.013,'IskeleCam')
  for u,v in [(-16,-3.24),(-.78,11.4)]:
   rail((u,4.435*s,1.72),(v,4.435*s,1.72),.985)
  for i in range(-4,4):pole(i*3.94,s*4.405,1.67,2.66,.07,'Buz',6)
  for j in range(3):
   x=18.24+j*.51
   line((x,s*(2.61-.264*j),1.77),(x,s*(2.61-.264*j),2.6),.046,'Takoz')
 box(-2,0,2.94,30.7,5.14,2.58,'Kahve')
 for s in (-1,1):
  box(-2,s*2.62,2.81,2.36,.08,2.24,'Zift')
 for left,right,y,z,h,col in [(-18.85,13.79,4.76,4.31,.236,'Kirec'),(-18.56,13.46,4.55,5.851,2.92,'Buz'),(-18.72,13.66,4.687,7.37,.144,'Kirer')]:
  box((left+right)/2,0,z,right-left,2*y,h,col)
  for a,b in [((right,-y),(right+1.61,-y*.57)),((right+1.61,-y*.57),(right+1.61,y*.57)),((right+1.61,y*.57),(right,y))]:
   face([(*a,z-h/2),(*b,z-h/2),(*b,z+h/2),(*a,z+h/2)],col)
   face([(right,0,z+h/2),(*a,z+h/2),(*b,z+h/2)],col)
 for s in (-1,1):
  for j in range(17):
   x=-17.57+1.863*j
   box(x,s*4.57,6.309,1.544,.064,1.247,'Iroko')
   box(x,s*4.608,6.312,1.414,.046,1.118,'IskeleCam' if j%3 else 'Lomboz')
   box(x,s*4.637,6.477,.036,.027,1.042,'Celik')
   if j%2==0:ring(x,4.603*s,5.06)
  rail((-18.3,s*4.42,7.443),(-4.53,s*4.42,7.443),.922)
  for j in range(5):
   crew(-16.85+j*1.61+U(-.16,.15),s*(3.63+U(-.46,.41)),7.45,pick(['Mint','Kahve','Sarap','Inci','Petrol']),s*1.424,U(.87,1.055),j%2)
  # Aft rail and a rubbing strake. Keep the boarding gap clear.
  rail((-20.08,s*2.24,1.91),(-17.12,s*4.179,1.77),.974)
  rail((-17.12,s*4.179,1.77),(-16,s*4.435,1.72),1.015)
  rail((-18.52,s*4.41,7.446),(-18.52,0,7.446),.946)
  for k in range(3):
   box(-17.421,s*(.671+k*1.53),3.169,.19,1.128,1.139,'IskeleCam')
  for k in range(2):
   x=17.81+k*1.11
   rod((x,s*(2.9-.526*k),2.579),(x,s*(3.01-.526*k),2.579),.136,'Fume',10)
  for k in range(4):
   box(20.37,s*.982,.441+k*.14,.23,.038,.038,'Buz',-s*.39)
  for j in range(4):crew(1.94+j*1.53,s*3.99,1.7,pick(['Yelek','Kot','Kavun','Tarcin']),s*1.26,.941,1)
 for i in range(3):box(15.11,i*1.54,6.25,.138,1.27,1.111,'Lomboz')
 for s in (-1,1):box(14.316,3.615*s,6.29,2.137,.13,1.094,'IskeleCam',-s*.884)
 box(6.15,0,8.64,9.31,6.76,2.361,'Iroko')
 box(6.15,0,9.869,10.02,7.32,.235,'Fume')
 for s in (-1,1):
  for i in range(6):box(2.34+i*1.52,s*3.43,8.932,1.376,.1,1.32,'Kabin')
  for i in range(2):ring(6.64+i*1.36,3.57*s,7.97,.375)
 for j in range(5):box(10.836,-2.57+j*1.285,8.931,.12,1.119,1.322,'Kabin')
 mast(6.5,9.99)
 pole(-2.1,0,7.44,2.177,.93,'Baca',12,.82)
 pole(-2.1,0,9.61,.358,.85,'Yag',12)
 for x in (-17.7,-5.6):
  for s in (-1,1):pole(x,s*2.19,7.43,.91,.432,'Gemi',10)
 rail((-20.08,-2.24,1.91),(-20.08,2.24,1.91),.974)
 for j in range(2):ring(11.451,4.626*(-1 if j else 1),5.06)
 pole(-19.472,0,1.92,5.425,.066,'Buz')
 bake('Klasik')
def cat():
 # Bridge deck at +1.74, two demi-hulls with visible tunnel at either end.
 for s in (-1,1):
  loft([(-19.43,1.636,0),(-16,1.759,0),(6,1.759,0),(12,1.69,0),(16,1.131,.04),(19.33,.15,.16)],
   [(-1.5,.77,'Alt',-.49),(.055,.94,'Alt',-.18),(.156,.96,'IskeleBoya',-.12),(1.648,1,'Deniz',.11)],s*4.21)
  for x in [-17.29,-7.04,9.89]:
   box(x,5.977*s,.83,3,.067,.219,'KoyuMavi')
 box(-.971,0,1.359,36.98,11.82,.754,'Deniz')
 box(-.971,0,1.71,37.09,11.97,.169,'Takoz')
 box(-.996,0,1.766,37.05,11.81,.081,'Buz')
 box(-15.61,0,2.182,7.502,11.78,.778,'Buz')
 box(-19.422,0,2.18,.172,11.97,.835,'Buz')
 yaz('K Ö R F E Z',-19.523,0,2.246,.41,'KoyuMavi',-pi/2,4.13)
 for s in (-1,1):
  y=s*5.849
  box(-19.538,s*4.268,2.166,.148,.96,.49,'Takoz')
  box(-19.603,s*4.268,2.155,.052,.681,.319,'Celik')
  pole(-18.651,4.622*s,2.551,.382,.172,'IskeleBoya')
  ring(-15.382,s*5.934,2.189,.359)
  rail((-19.19,y,2.58),(-12.31,y,2.58),.613)
  # Recessed entrance at +6.3, unobstructed between the fenders.
  for a,b in [(-12.21,5.25),(7.35,15.28)]:
   box((a+b)/2,y,3.305,b-a,.197,3.036,'Buz')
   box((a+b)/2,y+s*.11,3.116,b-a-.19,.057,1.136,'Kabin')
   n=round((b-a)/1.75)
   for j in range(n):
    x=a+(j+.5)*(b-a)/n
    box(x,y+s*.157,3.125,(b-a)/n-.087,.034,1.042,'Ufuk' if j%3 else 'Kabin')
   box((a+b)/2,y+s*.147,2.084,b-a-.077,.111,.105,'Soba')
  # Curved, raked profile from waterline to the upper saloon.
  outline=[(15.27,4.823),(16.81,4.563),(17.94,4.076),(18.863,3.418),(19.476,2.636),(19.64,1.75)]
  for (a,h),(b,k) in zip(outline,outline[1:]):
   ya=5.95-.12*(a-15.27)**2;yb=5.95-.12*(b-15.27)**2
   face([(a,s*ya,1.68),(b,s*yb,1.68),(b,s*yb,k),(a,s*ya,h)],'Buz')
   if s==1:
    face([(a,-ya,h),(a,ya,h),(b,yb,k),(b,-yb,k)],'Buz')
    face([(a,-ya,1.68),(a,ya,1.68),(b,yb,1.68),(b,-yb,1.68)],'KoyuMavi')
   line((a,s*ya,1.728),(b,s*yb,1.728),.113,'Takoz')
  for x in (5.249,7.36):
   box(x,s*5.494,3.136,.084,.881,2.726,'Buz')
   box(x,s*5.923,3.12,.168,.158,2.622,'IskeleBoya')
  box(6.3,s*5.231,3.129,2.049,.036,2.681,'Kabin')
  box(6.3,s*5.462,4.529,2.123,1.062,.59,'Buz')
  # Raked white cheek over the aft landing.
  face([(-13.145,y,1.91),(-11.294,y,1.91),(-9.511,y,6.956),(-11.138,y,6.956)],'Buz')
  line((-13.145,y,1.91),(-11.138,y,6.956),.063,'IskeleBoya')
 box(1.437,0,3.256,27.203,10.41,2.896,'Buz')
 for y in (-2.49,2.49):
  box(-12.191,y,3.44,.138,1.316,2.178,'Soba')
  box(-12.279,y,3.637,.073,.863,.706,'IskeleCam')
 box(-1.58,0,4.825,34.02,11.761,.28,'Buz')
 box(-.406,0,5.456,36.281-2.5,11.591,1.081,'Buz')
 box(-18.038,0,5.391,1.32,11.693,.879,'Buz')
 box(-18.62,0,5.379,.179,11.673,.949,'Buz')
 rail((-18.63,-5.72,5.938),(-18.63,5.72,5.938),1.019)
 box(-.851,0,6.326,21.538,8.271,2.709,'Buz')
 for s in (-1,1):
  for j in range(8):
   box(-9.911+j*2.498,s*4.193,6.521,2.369,.14,1.546,'Kabin' if j%3 else 'Ufuk')
  for j in range(3):
   x=2.611+j*2.41
   box(x,s*5.312,6.556,2.369,.136,1.169,'Kabin')
  box(4.973,s*5.23,5.881,7.648,.242,.37,'Buz')
  for x in [-12.9,-7.93,-3.02,1.38,8.59]:
   face([(x-.36,s*5.42,5.891),(x+.261,s*5.42,5.891),(x+.869,s*5.42,7.724),(x+.16,s*5.42,7.724)],'Buz')
  rail((-18.421,5.721*s,5.955),(-12.942,5.721*s,5.955),.987)
  for x in (-16.24,-13.85):ring(x,s*5.871,5.412,.365)
  line((-17.96,s*5.806,5.08),(15.31,s*5.806,5.08),.038,'Soba')
  for x in (-16.2,-13.9):
   box(x,s*2.59,6.246,1.828,.45,.581,'Kirer')
  for k in range(3):
   box(-12.29,s*(1.63+k*1.147),6.61,.17,1.018,1.097,'Kabin')
  for k in range(6):
   box(-12.32,s*4.288,3.921-k*.1,.138,.843,.047,'Soba')
  for k in range(2):
   box(-11.53+k*1.39,s*5.965,4.21,1.136,.052,.135,'KoyuMavi')
  for k in range(5):
   line((15.222,s*(1.34+k*.927),4.84),(15.222,s*(1.34+k*.927),5.887),.027,'Celik')
  line((15.222,0,5.887),(15.222,s*5.293,5.887),.038,'Celik')
  line((15.222,s*5.293,5.887),(9.51,s*5.293,5.887),.038,'Celik')
  line((1.262,s*5.511,5.96),(2.012,s*5.511,7.858),.119,'Al')
  for j in range(4):
   crew(-17.42+j*.883,s*(4.19+U(-.6,.64)),5.94,pick(['Sarap','Mint','Inci','Kot']),s*1.63,U(.898,1.039),j%2)
  for j in range(4):
   crew(-10.03+j*2.55,s*4.822,5.996,pick(['Nane','Kot','Yelek','Gemi']),s*1.446,U(.895,.99),1)
  for j in range(2):crew(-16.04+j*1.21,s*4.694,2.58,'Celik' if j else 'Yelek',s*1.43,.992,1)
 for j in range(5):
  box(-11.721,-3.26+1.628*j,6.644,.26,1.328,1.279,'Kabin')
 # Recessed centre panel on the stern and emergency fittings.
 box(-12.243,0,3.261,.127,2.981,2.657,'IskeleBoya')
 for s in (-1,1):
  box(-12.32,s*.627,3.301,.073,.956,1.82,'Buz')
  box(-12.362,s*.621,3.736,.036,.697,.688,'IskeleCam')
  box(-12.399,s*1.638,3.32,.15,.41,.567,'Al')
  box(-19.546,s*3.15,2.2,.161,.189,.195,'Sari')
 box(-1.351,0,7.744,25.41,10.947,.257,'Buz')
 box(5.899,0,8.11,7.82,9.01,.526,'Buz')
 box(5.902,0,8.916,7.802,8.907,1.099,'Kabin')
 box(5.958,0,9.628,8.4,9.472,.374,'Buz')
 box(9.882,0,9.613,.612,9.51,.399,'Al')
 for s in (-1,1):
  line((2.016,s*5.51,7.874),(9.9,s*5.51,7.874),.102,'Al')
  for x in (2.079,3.37,4.678,6.393,7.98,9.621):
   line((x,s*4.514,8.317),(x+.295,s*4.514,9.538),.062,'Buz')
 for j in range(7):line((9.833,-4.25+j*1.413,8.325),(10.01,-4.25+j*1.413,9.46),.058,'Buz')
 mast(4,9.821)
 for s in (-1,1):
  pole(-8,s*2.77,7.85,1.38,.133,'Buz',8)
  pole(-8,s*2.77,9.219,.566,.452,'Buz',10,.277)
  for i in range(2):
   x=-3.386+i*1.186
   rod((x,1.899*s,7.947),(x,4.37*s,7.947),.365,'Inci',10)
   for a in [2.33,3.859]:rod((x,a*s,7.947),(x,(a+.093)*s,7.947),.379,'Soba',10)
 bake('Katamaran')
classic();cat()
# Unit length along X. The runtime scales and aims each towards a moving
# cleat or landing without inheriting the ferry's heave at the shore end.
box(.5,0,-.054,1,1.44,.108,'Soba')
for j in range(15):box(.036+j*.066,0,.013,.018,1.354,.024,'Kirer')
for s in (-1,1):
 rail((.021,.669*s,0),(.979,.669*s,0),1.05,'Inci',.25)
 box(.5,s*.674,.091,1,.079,.132,'Sari')
bake('Kopru')
rod((0,0,0),(1,0,0),.048,'Kirer',8)
bake('Halat')
