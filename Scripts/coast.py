from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]
exec((R/'Scripts/terrace.py').read_text().split("for s in [-1,1]:")[0])
for k,h in dict(Kiremit='a35137',Hat='16325b',Gemi='f9f7ef',Vitrin='233e4b',Cam='345267',Sari='ecc961').items():mat(k,h)
s=(R/'Scripts/kiyi.py').read_text()
exec(s[s.index('box(78'):s.index(' for j in range(10):')]+s[s.index(' pole(x,y,10.79'):s.index("flush('IskeleVapur")])
for a in [-1,1]:
 for j in range(32):
  pole(110+a*5.35,138+j,4.84,1.01,.031,'Gemi')
  if j%4==0:rod((110+a*5.38,138+j,2.11),(110+a*5.53,138+j,2.11),.316,'Bal',20)
 for z in (5.31,5.81):rod((110+a*5.35,138,z),(110+a*5.35,169,z),.034,'Gemi')
 for y in [116.1,141.9]:
  for h in (1.,1.51):rod((68,y,h),(89,y,h),.038,'Krom')
  for j in range(21):pole(68+j,y,.53,1,.033,'Grafit')
for i in range(12):
 box(105+i*.81,135.43,3.53,.73,.04,1.06,'Vitrin')
for i in range(13):box(71.32,117+i*2,2.81,.31,.14,5.13,'Gemi')
for a in [-1,1]:
 for j in range(6):pole(73+j*2.22,129+a*12.38,.45,5,.067,'Grafit')
box(71.18,129,3.09,.27,24.46,.64,'Hat')
box(69,129,3.39,4.8,18,.18,'Gemi')
for i in range(7):pole(66.8,120+3*i,.12,3.27,.064,'Krom')
exec((R/'Scripts/kordon.py').read_text().split('def sign')[1].split("sign('Köz'")[0].join(['def sign','']))
sign('ALSANCAK',(71.01,129,3.09),pi/2,.49)
sign('İZMİR',(110,135.16,2.48),0,.51)
bake('IskeleYeni')
# Flowering shrubs, seafront bollards and mooring rings
D=json.load(open(S/'Maps'/'Alsancak.json'))
for i in range(76):
 y=U(-60,227)
 x=float(np.interp(y,[p[1] for p in D['coast']],[p[0] for p in D['coast']]))
 if i%2:
  pole(x-.43,y,.122,.31,.121,'Grafit')
  pole(x-.43,y,.415,.071,.164,'Grafit')
  pole(x-.43,y,.494,.009,.129,'Sari')
 else:
  x=U(13.8,15.1)
  for j in range(44):
   a=j*2.4;t=U(.17,.48);h=U(.38,1.16);k=pick(['Defne','Cim','Filiz'])
   rod((x,y,.08),(x+t*cos(a),y+t*sin(a),h),.092,k,5,.014)
   if j%3==0:pole(x+t*cos(a),y+t*sin(a),h,.067,.064,pick(['Kirmizi','Keten']),6,.023)
bake('KiyiDetay')
