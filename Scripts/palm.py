mat('Lif','584437');mat('Kabuk','857258')
for j,h in enumerate(['485524','66752f','32441e','878035','50432a']):mat('Dal'+str(j),h)
def palm(x,y,h,near=True):
 dx=U(-.35,.35);dy=U(-.2,.2)
 def trunk(t):return x+t*dx,y+t*dy,t*h
 rod(trunk(0),trunk(1),.255,'Lif',11,.145)
 for j in range(int(h*6)):
  t=j/(h*6)
  rod(trunk(t),trunk(t+.009),.27-.11*t,pick(['Kabuk','Lif']),9,.24-.11*t)
 top=Vector(trunk(1))
 rod(top-Vector((0,0,.48)),top,.28,'Lif',10,.18)
 for i in range(29 if near else 19):
  a=i*2.4;d=Vector((cos(a),sin(a),0));b=Vector((-sin(a),cos(a),0));z=Vector((0,0,1))
  t=i/29;L=U(1.24,1.89)*(1-.65*t*t);rise=.75+1.28*t;drop=U(1.2,1.85)*(1-t)
  def v(s):return top+d*L*s+z*(s*rise-s*s*drop)
  k='Dal'+str(pick([0,1,2,3] if i>3 else [0,4]))
  for j in range(5):
   rod(v(j/5),v((j+1)/5),.022-j*.003,k,5)
  for side in (-1,1):
   count=19 if near else 7
   for j in range(count):
    f=.1+.88*j/count
    tip=v(f)+b*side*U(.23,.48)*(1-f**3)+d*.29-z*(.05+U(0,.2))
    face([v(f),v(f+.98/count),tip+d*(1.1/count),tip],k)
