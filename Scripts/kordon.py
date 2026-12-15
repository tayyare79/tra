D=json.load(open(S/'Maps'/'Alsancak.json'))
def interp(q,y):return float(np.interp(y,[p[1] for p in q],[p[0] for p in q]))
def road(y):return interp(D['road'],y)
def coast(y):return interp(D['coast'],y)
mat('Parke',(1.03,1.19,1.58),tex='square_cobblestone',sz=1.66,bump=1)
mat('ParkCebi',(.92,.99,1.02),tex='square_cobblestone',sz=2.05,bump=.9)
mat('Cimen',(.46,.65,.35),tex='grass_ground',sz=2.4)
mat('Deniz','1b596e',.19,.34,'wave',14)
for k,c in dict(Kiremit='844437',Baba='1145c8',Bisiklet='815754',Panjur='be8a50',Koyu='19222b',Sari='dca34b',Kirmizi='b11d22',Dag='a1afbf',Sahil='d2d2cf',Gri='90918c',Bordo='672634',Kumas='b8b6ae',Branda='293347',Lacivert='16233b').items():mat(k,c,.55)
mat('Cam','364854',.155,.53);mat('Vitrin','202933',.135,.44)
for i,c in enumerate(['eee9dd','d5bfaa','f1cfb3','f4eddb','c7c4bf','e8e2db','cb9a79']):
 mat('Siva'+str(i),tuple(v*1.85 for v in color(c)),tex='white_plaster_02',sz=3.5,bump=.29)
exec((R/'Scripts'/'palm.py').read_text())
exec((R/'Scripts'/'bench.py').read_text())
# ground strips along surveyed centerline
for i in range(-65,235,2):
 y=i;v=i+2
 def strip(x,u,z,k):
  face([(x[0],y,z),(u[0],y,z),(u[1],v,z),(x[1],v,z)],k)
 def r(t):return road(y)+t,road(v)+t
 def c(t):return coast(y)+t,coast(v)+t
 strip(r(-110),r(-2.61),.108,'Tas')
 strip(r(-2.61),r(-2.28),.002,'Beton')
 strip(r(-2.28),r(2.34),0,'Parke')
 strip(r(2.34),r(2.61),.002,'Beton')
 strip(r(2.61),r(7.82),0,'ParkCebi')
 strip(r(7.82),r(10.05),.105,'Tas')
 strip(r(10.05),c(-12),.09,'Cimen')
 strip(c(-12),c(-8.95),.095,'Bisiklet')
 strip(c(-8.95),c(-5.62),.09,'Cimen')
 strip(c(-5.62),c(0),.12,'Tas')
 for t in [-2.65,7.89]:
  a,b=r(t);box((a+b)/2,y+1,.051,.17,2.005,.114,'Beton',-atan2(b-a,2))
 a,b=c(0);box((a+b)/2,y+1,-.39,.57,hypot(b-a,2)+.01,1.08,'Beton',-atan2(b-a,2))
for i in range(-15,70):
 x=road(i)
 for j in (0,1):box(x-2.9,i+j*.5,.11,.2,.49,.01,'Gri')
for i in range(-15,56):
 x=road(i)
 box(x-2.55,i,.048,.078,.996,.096,'Beton')
 box(x-3.84,i,.115,.16,.996,.016,'Kiremit')
flush('KordonZemin')
box(3300,0,-.77,6580,14400,.15,'Deniz')
flush('IzmirKorfezi')
for seg in D['opposite']:
 for (x,y),(xx,yy) in zip(seg,seg[1:]):
  if hypot(x,y)<2000:continue
  n=max(1,int(hypot(xx-x,yy-y)/30))
  for t in range(n):
   h=U(12,70);box(x+(xx-x)*t/n,y+(yy-y)*t/n,h/2,25,30,h,'Sahil')
for j in range(550):
 a=-1.8+j*.0066;H=192+45*cos(a*26)+U(-18,18)+50*sin(a*9)
 box(6400*sin(a),6400*cos(a),H/2-10,68,90,H,'Dag',-a)
 if a>0:box(4900*sin(a),4900*cos(a),25,42,55,U(44,93),'Sahil',-a)
flush('KarsiyakaUfuk')
# actual OSM polygons and street-facing elevations
fronts=[]
for j,building in enumerate(D['buildings']):
 pts=building['xy']
 x=max(p[0] for p in pts)
 near=x>-21
 levels=int(building['levels'] or pick([7,8,8,9] if near else [4,5,7,8]))
 h=float(building['h'] or 4.2+3.05*(levels-1))
 k='Siva'+str(pick([0,1,3,4,5,6]))
 if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(pts,pts[1:]+pts[:1]))<0:pts.reverse()
 face([(a,b,h) for a,b in pts],k);face([(a,b,0) for a,b in pts[::-1]],k)
 for p,q in zip(pts,pts[1:]+pts[:1]):
  face([(*p,0),(*q,0),(*q,h),(*p,h)],k)
  length=math.dist(p,q)
  if near and q[1]-p[1]>.72*length and min(p[0],q[0])>-23 and length>3:fronts.append((p,q,length,k,levels,h))
flush('OSMYapilar')
for j,(p,q,L,k,levels,H) in enumerate(fronts):
 a=-atan2(q[0]-p[0],q[1]-p[1]);close=-14<p[1]<75
 def part(x,y,z,w,d,h,m):
  box(p[0]+x*cos(a)-y*sin(a),p[1]+x*sin(a)+y*cos(a),z,w,d,h,m,a)
 step=(H-4.2)/(levels-1);n=max(1,round(L/3.32));width=L/n
 trim=pick(['Beyaz','Grafit','Koyu','Beyaz'])
 part(.1,L/2,2,.16,L-.1,3.85,'Vitrin')
 for i in range(n+1):part(.22,width*i,2.1,.45,.34,4.2,k)
 part(.4,L/2,H+.07,1.0,L,.19,'Beyaz')
 for f in range(levels-1):
  z=4.2+step*f
  part(.65,L/2,z,1.55,L,.23,k);part(1.42,L/2,z-.07,.04,L,.04,'Gri')
  for i in range(n):
   y=(i+.5)*width;w=width-.32
   part(.04,y,z+1.48,.12,w,2.54,'Cam')
   for t in (-.5,-.18,.22,.5):part(.145,y+t*w,z+1.48,.085,.075,2.58,trim)
   part(.16,y,z+2.31,.06,w,.055,trim)
   if random.random()<.43:
    Hs=U(.44,2.42)
    shade=pick(['Panjur','Beyaz','Gri'])
    part(.205,y,z+2.8-Hs/2,.08,w,Hs,shade)
    if close:
     for t in range(int(Hs/.106)):part(.249,y,z+2.78-t*.106,.018,w,.015,'Gri')
   if (i+j)%3==0:
    part(1.32,y,z+1.4,.105,width,2.53,'Cam')
    for t in range(5):part(1.407,y+width*(t/4-.5),z+1.45,.083,.05,2.71,trim)
   else:
    for t in [.19,.97,1.15]:part(1.38,y,z+t,.059,width,.046,trim)
    for t in range(15 if close else 5):part(1.38,y-width/2+width*t/(15 if close else 5),z+.65,.032,.029,1.01,trim)
   if random.random()<.35 or (i==0 and close and f<4):
    part(1.59,y-w*.36,z+2,.45,.87,.61,'Beyaz')
    part(.91,y-w*.36,z+1.67,1.68,.84,.048,'Gri')
    cp=Vector((p[0]+1.82*cos(a)-(y-w*.36)*sin(a),p[1]+1.82*sin(a)+(y-w*.36)*cos(a),z+2))
    rod(cp,cp+Vector((.027*cos(a),.027*sin(a),0)),.23,'Gri',16)
    if close:
     for t in range(-4,5):part(1.849,y-w*.36+t*.043,z+2,.018,.018,.402,'Beyaz')
   part(.51,y-width*.5,z+1.46,.98,.18,2.96,k)
 if j%7==6:flush('Cephe'+str(j))
flush('CepheSon')
# awnings, windbreaks, tables
for j,(lo,hi) in enumerate([(-54,-41),(-40,-25),(-24,-9),(-8,1.8),(9.07,24.56),(25,31),(31.3,43),(44,58),(59,74),(76,95),(96,112),(114,132),(133,149),(152,173),(175,188),(192,214),(216,234)]):
 x=road((lo+hi)/2)-(5.23 if j==4 else 4.44);y=(lo+hi)/2;L=hi-lo
 k='Lacivert' if j==4 else pick(['Bordo','Branda','Kumas','Grafit'])
 box(x-4.6,y,3.08,9.2,L,.19,k)
 box(x-4.6,y,3.205,9.2,L,.067,'Kumas')
 for t in range(6):
  b=lo+t*L/5
  box(x,b,1.67,.122,.109,3.18,'Grafit')
  rod((x,b,3.2),(x-7,b,3.99),.07,'Grafit')
  rod((x,b,3.22),(x-.28,b,3.27),.082,k)
  for f in range(3):
   box(x-1.7-f*2.42,b+.5,.78,.81,.72,.075,'Ahsap')
   pole(x-1.7-f*2.42,b+.5,.11,.64,.042,'Grafit')
   for off in [-.53,.53]:
    box(x-1.7-f*2.42+off,b+.5,.54,.37,.41,.066,'Ahsap')
    box(x-1.7-f*2.42+off*1.33,b+.5,.55,.041,.4,.85,'Ahsap')
    pole(x-1.7-f*2.42+off,b+.5,.11,.41,.031,'Grafit')
 closed=j in [3,4,6,8,9]
 for t in [lo,hi]:
  box(x-4.6,t,.64,9.2,.07,1.03,'Cam')
  if closed:
   box(x-4.6,t,2.14,9.2,.083,1.84,'Kumas')
   box(x-4.6,t,1.26,9.2,.12,.32,k)
   box(x-4.6,t,2.99,9.2,.14,.39,k)
  for a in range(6):box(x-1.77*a,t,1.62,.075,.084,3.09,'Grafit')
 box(x,y,.62,.047,L,1,'Cam')
 if closed:box(x-.025,y,2.22,.048,L,1.85,'Kumas')
 box(x+.018,y,1.25,.09,L,.32,k)
 for t in range(16):box(x+.035,lo+L*t/16,.62,.048,.032,1.02,'Krom')
for i in range(6):
 y=9.07+i*3.098
 rod((-5.21,y,3.14),(-5.54,y,3.64),.035,'Krom')
 rod((-5.53,y,3.64),(-13,y,4.36),.054,'Grafit')
for i in range(3):
 rod((-5.55-.42*i,9.07,3.42+i*.18),(-5.55-.42*i,24.56,3.42+i*.18),.035,'Grafit')
flush('TenteKafe')
def sign(txt,pos,a,size):
 cur=bpy.data.curves.new('Harf','FONT');cur.body=txt
 cur.align_x='CENTER';cur.align_y='CENTER';cur.size=size;cur.extrude=.006
 ob=bpy.data.objects.new('Yazi',cur);scene.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(pi/2,0,a)
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.convert(target='MESH')
 bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 me=ob.data;B.push([v.co.copy() for v in me.vertices],[tuple(f.vertices) for f in me.polygons],'Beyaz')
 bpy.data.objects.remove(ob,do_unlink=True)
sign('Köz',(-6.88,8.99,1.25),0,.29)
for y in [10.62,16.79,23.02]:sign('Köz',(-5.158,y,1.25),pi/2,.29)
flush('Koz')
for j in range(-36,130):
 y=3.39+j*1.8;x=road(y)-2.85
 pole(x,y,.109,.041,.109,'Kiremit',20)
 pole(x,y,.15,.695,.071,'Baba',20,.057)
 pole(x,y,.7,.07,.064,'Beyaz',20)
 pole(x,y,.837,.031,.068,'Kiremit' if j%4==0 else 'Baba',20)
flush('Babalar')
for y in range(-47,234,17):
 if y==4:continue
 x=road(y)-3.27
 pole(x,y,.11,6.8,.103,'Grafit',12,.054);pole(x,y,.11,.76,.148,'Grafit')
 rod((x,y,6.84),(x+1.31,y,6.84),.049,'Grafit')
 box(x+1.42,y,6.81,.55,.263,.13,'Grafit')
 box(x+1.42,y,6.74,.46,.19,.025,'Beyaz')
 for b in [16,coast(y)-6]:
  pole(b,y,0,5.56,.076,'Grafit')
  rod((b,y,5.1),(b+.92,y,5.1),.036,'Grafit')
  box(b+.92,y,5.07,.51,.24,.088,'Grafit')
  seat(b+1.5,y,pi/2)
flush('AydinlatmaBank')
for y in [-52,-37,-21,-5,12,20,27,34,42,50,59,68,79,92,107,125,140,160,180,200,220]:
 palm(road(y)-7.48,y,U(8.7,11.25),-10<y<55)
 if y%3==0 or y>60:palm(coast(y)-8,y,U(6,10),False)
flush('Palmiyeler')
exec((R/'Scripts'/'kiyi.py').read_text())
exec((R/'Scripts'/'cars.py').read_text())
lightcam((.13,0,2.5),2.56,-7.9,58.8,-72,41,8)
scene.view_settings.exposure=-.35
nt=scene.world.node_tree
hue=nt.nodes.new('ShaderNodeHueSaturation');hue.inputs['Saturation'].default_value=1.58
nt.links.new(next(n for n in nt.nodes if n.type=='TEX_SKY').outputs[0],hue.inputs['Color'])
nt.links.new(hue.outputs[0],nt.nodes.get('Background').inputs[0])
# Match camera sky independently of indirect illumination
ray=nt.nodes.new('ShaderNodeLightPath')
level=nt.nodes.new('ShaderNodeMath');level.operation='MULTIPLY_ADD'
level.inputs[1].default_value=.67;level.inputs[2].default_value=.94
nt.links.new(ray.outputs['Is Camera Ray'],level.inputs[0])
nt.links.new(level.outputs[0],hue.inputs['Saturation'])
nt.nodes.get('Background').inputs[1].default_value=.413
scene.view_settings.exposure=-.36
# Vary the albedo of paving over a larger scale than the tile
for k in ('Parke','Tas','ParkCebi','Kumas'):
 nt=materials[k].node_tree
 bs=nt.nodes.get('Principled BSDF')
 ns=nt.nodes.new
 link=nt.links.new
 noise=ns('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1.3 if k!='Kumas' else 3.75
 noise.inputs['Detail'].default_value=6
 link(ns('ShaderNodeTexCoord').outputs['Object'],noise.inputs['Vector'])
 remap=ns('ShaderNodeMapRange');remap.inputs['From Min'].default_value=.25;remap.inputs['From Max'].default_value=.75
 remap.inputs['To Min'].default_value=.55 if k!='Kumas' else .82;remap.inputs['To Max'].default_value=1.51 if k!='Kumas' else 1.06
 link(noise.outputs['Fac'],remap.inputs[0])
 mix=ns('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
 if bs.inputs[0].is_linked:link(bs.inputs[0].links[0].from_socket,mix.inputs[1])
 else:mix.inputs[1].default_value=bs.inputs[0].default_value
 link(remap.outputs[0],mix.inputs[2]);link(mix.outputs[0],bs.inputs[0])
