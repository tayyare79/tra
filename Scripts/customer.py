"""Local Frey face, collared pullover, updo, seated pose. Units cm before export."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
exec((R/'Scripts/terrace.py').read_text().split('for s in [-1,1]:')[0])
import bmesh
folder=R/'work/v3'
bpy.ops.import_scene.fbx(filepath=str(folder/'head.fbx'))
o=next(x for x in scene.objects if x.type=='MESH')
m=o.data
for i,a in enumerate(m.materials):a.name='FreySlot'+str(i)
bm=bmesh.new();bm.from_mesh(m)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index not in (0,1,3,4,6) or f.calc_center_median().z<154],context='FACES')
bm.to_mesh(m);bm.free()
m.transform(Matrix(((0,-.01,0,0),(.01,0,0,0),(0,0,.01,-1.52),(0,0,0,1))))
# Sample local albedo into vertex colours as well, for low-mip close-ups.
img=bpy.data.images.load(str(folder/'skin.png'))
w,h=img.size
pixels=np.empty(w*h*4,dtype=np.float32)
img.pixels.foreach_get(pixels)
pixels=pixels.reshape(h,w,4)
uvmap=m.uv_layers.active.data
colors=np.ones((len(m.vertices),3),dtype=np.float32)
for poly in m.polygons:
 if poly.material_index:continue
 for j in poly.loop_indices:
  u,v=uvmap[j].uv
  colors[m.loops[j].vertex_index]=pixels[int(v*(h-1)),int(u*(w-1)),:3]
paint(m,colors)
ob=bpy.data.objects.new('FreyPortre',m);scene.collection.objects.link(ob);save(ob)
for k,h in dict(Sac='281d19',Tutam='382722',Kestane='473328',Isilti='634738',Ten='b2775a',Yun='245453',Fitil='193b3d',Altin='e5bd78',Jean='293345',Ayak='643933',Kahve='38231d').items():mat(k,h)
def strip(rows,k):
 n=len(rows[0])
 B.push([tuple(c*.01 for c in p) for r in rows for p in r],[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rows)-1) for i in range(n)],k,True)
def tube(points,radii,k,n=14):
 rows=[]
 for i,(p,r) in enumerate(zip(points,radii)):
  w=(Vector(points[min(i+1,len(points)-1)])-Vector(points[max(0,i-1)])).normalized()
  if i==0:a=w.orthogonal().normalized()
  else:a=(a-a.dot(w)*w).normalized()
  b=w.cross(a)
  rows.append([Vector(p)+r*(a*cos(t)+b*sin(t)) for t in np.arange(n)*2*pi/n])
 strip(rows,k)
def oval(x,y,z,w,d,h,k):
 strip([[(x+w*cos(a)*cos(t),y+d*sin(a)*cos(t),z+h*sin(t)) for a in np.arange(32)*pi/16] for t in np.linspace(-1.568,1.568,18)],k)
def scalp(a,t,dr=0):
 bend=1.95-.99*cos(a)+.14*cos(5*a)*max(cos(a),0)
 q=t*bend
 return (1.43+(10.55+dr)*cos(a)*sin(q), (8.65+dr)*sin(a)*sin(q),15+(13.2+dr)*cos(q))
strip([[scalp(a,t) for a in np.arange(120)*pi/60][::-1] for t in np.linspace(.002,1,34)],'Sac')
for i in range(390):
 a=i*2.4;r=U(.025,.082)
 tube([scalp(a+.24*(1-t),t,.13+sin(t*pi)*U(.02,.13)) for t in np.linspace(.05,1,19)],[r]*18+[.016],pick(['Sac','Sac','Tutam','Kestane']),5)
oval(-8,0,23,5.8,6.2,6,'Tutam')
for i in range(85):
 a=i*2.4
 tube([(-8+5.9*cos(a+q)*sin(q),6.28*sin(a+q)*sin(q),23+6.1*cos(q)) for q in np.linspace(.03,3.11,20)],[U(.09,.28)]*20,pick(['Tutam','Sac','Kestane']),6)
for s in [-1,1]:
 oval(-.1,8*s,11.2,.43,.46,.51,'Altin')
 for i in range(32):
  t=U(-.6,.6)
  tube([(8.5+t,4*s,22.6),(7.6+t,6.1*s,21.4),(5.8+t,7.35*s,19),(3.7+t,8.1*s,16),(2.5+t,8.12*s,12),(3.1+t,8*s,8+U(-2,2))],[.11,.17,.15,.1,.06,.008],pick(['Sac','Kestane','Tutam']),6)
 # Eyebrow strokes follow the forehead instead of a flat decal.
 for j in range(94):
  t=j/94;y=s*(1.25+t*4.4);z=16.84+.72*sin(pi*t)-.3*t+U(-.23,.23)
  path=[]
  for v in (0,.35,.72,1):
   Y=y+.29*s*v;Z=z+.3*v
   ok,p,*_=ob.ray_cast((.2,Y*.01,Z*.01),(-1,0,0))
   if ok:path.append((100*p.x+.049,Y,Z))
  if len(path)==4:tube(path,[.04,.056,.036,.012],'Tutam',5)
bake('FreySac')
# Knit body, ribbed turtleneck and relaxed forearms. Local +X faces the table.
strip([[(x+w*cos(a),d*sin(a),z+.4*sin(3*a+z)) for a in np.arange(64)*pi/32] for z,x,w,d in [(49,0,8,16),(57,0,14,18),(64,0,15,18),(66,0,14,17),(69,0,15,18),(78,1,13,16),(86,1,15,18),(92,2,15,19),(100,2,12,21),(104,3,10,20),(108,3,8,11),(110,3,7,7),(116,3,6.7,6.9),(116,3,4,4)]],'Yun')
for i in range(62):
 a=i*pi/31
 tube([(3+7*cos(a),7.3*sin(a),108),(3+6.75*cos(a),6.95*sin(a),116)],[.17,.17],'Fitil',5)
for s in [-1,1]:
 tube([(0,s*10,52),(13,s*10,55),(39,s*12,55),(45,s*13,53),(45,s*14,46),(42,s*14,9)],[10,10,8,7,7,4],'Jean')
 oval(48,s*14,6,13,5,5,'Ayak')
 tube([(1,15*s,99),(3,20*s,98),(10,23*s,89),(17,24*s,80),(21,24*s,79),(25,23*s,80),(26,23*s,81),(36,20*s,84),(40,19*s,85),(41,19*s,85)],[7,7,6.7,6.1,6.5,6.7,6,5.6,4.6,3.6],'Yun',26)
 oval(45,18*s,85,6,3.8,2.3,'Ten')
 for j in range(4):
  y=(16+j*1.68)*s
  tube([(47,y,85),(51,y-1*s,84.9),(55-j*.8,y-1.48*s,83.5)],[.95,.85,.61],'Ten',10)
 oval(47,14.8*s,85.8,4,1.52,1.23,'Ten')
pole(.548,0,.769,.012,.081,'Keten',32);pole(.548,0,.78,.074,.032,'Keten',32,.048);pole(.548,0,.854,.002,.043,'Kahve',32)
bake('FreyKazak')
