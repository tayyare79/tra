from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]
exec((R/'Scripts/street_mesh.py').read_text().split('for file in sorted')[0].replace("folder=S/'Sokak'","folder=S/'V2'"))
exec('def bake'+(R/'Scripts/street_mesh.py').read_text().split('def bake')[1].split('palm(0,0')[0])
for k,h in dict(Ceviz='7e4129',Ah='ba7641',Tik='d2a56f',Kutu='b58a5e',Seramik='ac462a',Toprak='592a1e',Bal='ebb758',Ada='0e6866',Keten='ffebc1',Kirmizi='bb2737',Mavi='15384e',Cim='426a31',Filiz='93a94d',Defne='225038',Deri='a95623',Golge='221915').items():mat(k,h)
for s in [-1,1]:
 for t in [-1,1]:
  rod((.214*s,.222*t,.014),(.166*s,.18*t,.456),.018,'Grafit')
  rod((.214*s,.222*t,0),(.214*s,.222*t,.028),.02,'Golge')
 rod((-.17,.181*s,.439),(-.236,.181*s,.899),.017,'Grafit')
 rod((-.17,.181*s,.426),(.17,.181*s,.426),.019,'Grafit')
for j in range(5):box(.083*(j-2),0,.457,.077,.435,.028,'Tik' if j%2 else 'Ah')
for j in range(3):box(-.195-j*.012,0,.694+j*.08,.038,.442,.071,'Ah')
bake('Sandalye')
pole(0,0,0,.037,.235,'Grafit',32);pole(0,0,.03,.699,.043,'Grafit')
for i in range(9):box(0,(i-4)*.086,.739,.79,.083,.056,['Ah','Ceviz','Tik','Ah'][i%4])
box(.253,.274,.836,.138,.082,.136,'Ada')
for i in range(4):box(.253,.274+i*.009,.907,.105,.002,.068,'Keten',i*.12)
pole(-.257,.231,.77,.116,.042,'Keten',16,.026)
for i in range(6):
 a=i*2.4;rod((-.257,.231,.868),(-.257+.08*sin(a),.231+.08*cos(a),.98+U(-.03,.02)),.003,'Defne')
 pole(-.257+.08*sin(a),.231+.08*cos(a),.969,.043,.029,'Bal' if i%2 else 'Kirmizi',6,.009)
bake('Sofra')
pole(0,0,0,.072,.31,'Grafit',24);pole(0,0,.07,2.48,.026,'Ceviz');pole(0,0,2.53,.07,.045,'Bal')
for i in range(16):
 a=i*pi/8;b=a+pi/8
 def p(s,r,z):return (r*cos(s),r*sin(s),z)
 k='Keten' if i%2 else 'Ada'
 face([(0,0,2.55),p(a,1.21,2.13),p(b,1.21,2.13)],k)
 face([p(a,1.21,2.13),p(a,1.21,2.0),p(b,1.21,2.0),p(b,1.21,2.13)],k)
 rod((0,0,2.52),p(a,1.21,2.115),.009,'Ceviz')
bake('Semsiye')
pole(0,0,0,.71,.213,'Grafit',24)
for i in range(24):
 a=i*pi/12;box(.215*cos(a),.215*sin(a),.37,.026,.045,.58,'Ah',a)
pole(0,0,.71,.026,.225,'Krom',24);pole(0,0,.736,.005,.155,'Golge',24)
bake('Cop')
for i in range(10):
 a=i*pi/5;b=a+.615
 for z,r,h,r2 in [(0,.177,.423,.244),(.424,.258,.052,.259)]:
  B.push([(q*cos(t),q*sin(t),v) for v,d in [(z,r),(z+h,r2)] for t,q in [(a,d),(b,d),(b,d-.028),(a,d-.028)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Seramik')
bake('Saksi')
pole(0,0,.399,.042,.218,'Toprak',20)
for i in range(140):
 a=i*2.4;h=U(.09,.47);r=U(.11,.37);t=U(.009,.046)
 v=Vector((r*cos(a),r*sin(a),h));u=Vector((0,0,.43));w=Vector((-sin(a),cos(a),0))*t
 k=pick(['Cim','Defne','Filiz'])
 face([u,u+v*.56+w+Vector((0,0,.09)),u+v,u+v*.56-w+Vector((0,0,.09))],k)
 if i%5==0:pole(v.x,v.y,.43+h,.048,.03,pick(['Kirmizi','Keten']),6,.012)
bake('Cicek')
for s in [-1,1]:
 box(s*.242,0,.18,.015,.365,.33,'Kutu')
 box(0,s*.191,.18,.466,.014,.33,'Kutu')
 box(0,0,.18+s*.173,.5,.39,.013,'Kutu')
box(0,0,.36,.5,.059,.004,'Tik')
box(.04,-.201,.198,.161,.002,.108,'Beyaz')
for i in range(16):box(i*.005,-.203,.19,U(.001,.004),.002,.056,'Grafit')
bake('Koli')
for x in [-.47,.47]:
 rod((x,-.036,.109),(x,.036,.109),.109,'Grafit',24)
 rod((x,-.04,.109),(x,.04,.109),.06,'Krom',18)
box(0,0,.143,.93,.139,.087,'Ada')
rod((.47,0,.11),(.33,0,1.19),.034,'Ada')
rod((.33,-.253,1.19),(.33,.253,1.19),.026,'Grafit')
bake('Skuter')
pole(0,0,-.045,.09,.04,'Keten',20,.051);pole(0,0,.046,.002,.043,'Toprak',18)
bake('Fincan')
box(0,0,0,.012,.067,.142,'Grafit');box(.006,0,0,.001,.063,.136,'Mavi');bake('Telefon')
rod((-.17,0,.354),(.202,0,.381),.127,'Deri',12,.139)
rod((.136,0,.33),(.237,0,.584),.106,'Deri',12,.086)
rod((.22,0,.571),(.403,0,.548),.098,'Tik',12,.049)
rod((.396,0,.55),(.419,0,.554),.029,'Golge')
for s in [-1,1]:
 rod((.218,s*.075,.63),(.181,s*.103,.487),.054,'Ceviz',9,.027)
 pole(.297,s*.062,.591,.024,.015,'Golge')
 for x in [-.138,.144]:
  rod((x,.079*s,.32),(x+s*.055,.08*s,.037),.049,'Deri',10,.027)
  rod((x+s*.055,.08*s,.034),(x+.06+s*.055,.08*s,.034),.034,'Keten')
rod((-.17,0,.356),(-.386,0,.545),.036,'Deri',8,.018)
rod((.188,0,.43),(.211,0,.48),.116,'Kirmizi')
rod((.215,0,.59),(-.02,.67,.82),.006,'Ceviz')
bake('Dost')
