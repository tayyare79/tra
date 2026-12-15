# Ferry terminal and a passenger catamaran off the pier
mat('Gemi','f7f5ed',.3,.12);mat('Hat','15316b',.4,.3)
box(78,129,.25,21,29,.54,'Beton')
box(80,129,2.92,17,24,5,'Gemi')
for i in range(12):
 for h in [1.95,4.19]:box(71.43,118+i*2,h,.21,1.8,1.78,'Vitrin')
for i in range(8):
 for h in [1.95,4.19]:box(73+i*2,116.92,h,1.79,.21,1.78,'Vitrin')
for a,b in zip([(70,116),(90,116),(90,142),(70,142)],[(90,116),(90,142),(70,142),(70,116)]):
 face([(*a,5.6),(*b,5.6),(80,129,8.18)],'Kiremit')
box(80,129,5.56,20,26,.23,'Kiremit')
for i in range(7):
 x=16+i*1.79;y=107-i*1.6
 pole(x,y,0,10.8,.069,'Krom')
 for j in range(10):
  def flag(t,z):return (x+.19*t,y-.13*t+.18*sin(t*.87),z+.08*sin(t*.48)+.025*t)
  face([flag(j,9.24),flag(j+1,9.24),flag(j+1,10.66),flag(j,10.66)],'Kirmizi')
 # Crescent and star on the rippled textile
 def decor(t,h):
  n=int(t)
  return Vector(flag(n,h)).lerp(Vector(flag(n+1,h)),t-n)+Vector((-.012,-.018,0))
 for j in range(16):
  a=1.02+(2*pi-2.04)*j/16;b=a+(2*pi-2.04)/16
  def edge(a,inner):
   return decor(3.25+(1.42 if not inner else 1.21)*cos(a)+(.39 if inner else 0),10+(.35 if not inner else .317)*sin(a))
  face([edge(a,False),edge(b,False),edge(b,True),edge(a,True)],'Gemi')
 for j in range(5):
  face([decor(5.69+.83*cos(t*2*pi/5),10+.19*sin(t*2*pi/5)) for t in (j,j+2,j+3)],'Gemi')
 pole(x,y,10.79,.11,.085,'Sari')
# hull and decks
x=110;y=154
for b in [-4.07,4.07]:
 box(x+b,y,.21,2.76,37,1.94,'Hat')
box(x,y,1.49,11.86,37,1.45,'Gemi')
box(x,y,1.17,12,37.1,.46,'Hat')
for h,l in [(2.4,34),(5.15,23)]:
 box(x,y,h+1,10.7,l,2.45,'Gemi')
 box(x,y,h+1.27,10.82,l+.12,1.12,'Vitrin')
 box(x,y,h+2.18,11.27,l+.76,.26,'Gemi')
 for s in [-1,1]:
  for j in range(1,int(l/2)):box(x+s*5.42,y-l/2+j*2,h+1,.15,.11,2.03,'Gemi')
box(x,y-4,8.3,7.4,5,1.55,'Gemi');box(x,y-4,8.44,7.57,5.22,.69,'Cam')
pole(x,y-3,9,3.55,.11,'Gemi')
for off in [-.67,.56]:pole(x,y+4+off,7.53,2.5,.46,'Hat')
flush('IskeleVapur',.017)
mat('Cim1','586030');mat('Cim2','8c8b4c');mat('Cim3','384b22')
for j in range(18800):
 x=U(10.08,27);y=U(2,48);h=U(.046,.134)
 face([(x-.015,y,.077),(x+.015,y,.077),(x+U(-.08,.08),y+.02,.09+h)],pick(['Cim1','Cim2','Cim3']))
for j in range(32):
 x=road(j*2.7)+7.37
 box(x,j*2.7,.058,.18,1.21,.117,'Sari')
for i in range(24):
 box(22,3+i*3,.23,.45,2.89,.29,'Kiremit')
flush('CimDetay')
