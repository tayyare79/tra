mat('Ahsap','87502d',.55)
def seat(x,y,a=0):
 def part(i,j,z,w,d,h,m):
  box(x+i*cos(a)-j*sin(a),y+i*sin(a)+j*cos(a),z,w,d,h,m,a)
 for i in [-.78,.78]:
  for j in [-.18,.18]:part(i,j,.22,.07,.08,.44,'Grafit')
  part(i,.21,.65,.06,.05,.51,'Grafit')
 for j in range(5):part(0,j*.103-.206,.44,1.96,.096,.05,'Ahsap')
 for j in range(3):part(0,.185,.58+j*.118,1.96,.05,.108,'Ahsap')
