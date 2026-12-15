from pathlib import Path
exec(Path(__file__).with_name('v4mesh.py').read_text())
def begin():
 global pts,faces,colors
 pts=[];faces=[];colors=[]
def add(p,f,c,offset=(0,0,0)):
 k=len(pts);pts.extend(np.array(p)+offset);faces.extend([tuple(k+i for i in a) for a in f]);colors.extend(np.tile(rgb(c),(len(p),1)) if isinstance(c,str) else c)
def finish(n):
 save(n,geo(n,pts,faces,colors));begin()
def lathe(x,y,z,rings,n=36):
 for (r,h,k),(b,t,_) in zip(rings,rings[1:]):
  add([(x+q*cos(j*2*pi/n),y+q*sin(j*2*pi/n),z+w) for w,q in [(h,r),(t,b)] for j in range(n)],[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)],k)
def plate(x,y,z):
 lathe(x,y,z,[(.01,0,'ece4d0'),(7,.2,'c9c5b8'),(11,1.7,'ffffff'),(11,2,'1e6a70'),(10.5,2,'eee7d7'),(7,.7,'faf8ec'),(.01,.6,'')])
def part(n,budget,tex,scale,offset=(0,0,0),crop=None):
 o,_=read(n)
 if crop:keep(o,crop)
 reduce(o,budget)
 p,f,m,uv=data(o)
 p-=(p.min(0)+p.max(0))*.5;p[:,2]-=p[:,2].min();p*=scale
 c=np.ones_like(p)
 for i,key in enumerate(tex):
  mask=m==i
  if mask.any():c[mask]=rgb(key) if len(key)==6 else sample(pixels(key,1024),uv[mask])
 add(p,f,c,offset)
def oval(pos,size,color,slope=0,steps=14):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=steps,ring_count=steps//2,radius=1)
 p,f,_,_=data(bpy.context.object)
 verts=[rot('Y',slope) @ V(a*size) for a in p]
 add(verts,f,color,pos)
clear();begin()
o,_=read('Motor')
b=bmesh.new();b.from_mesh(o.data);bmesh.ops.remove_doubles(b,verts=b.verts[:],dist=.008)
for v in b.verts:
 if v.tag:continue
 q=[v];vs=[]
 while q:
  a=q.pop()
  if a.tag:continue
  vs.append(a);a.tag=True;q.extend(e.other_vert(a) for e in a.link_edges)
 if min(a.co.z for a in vs)<-140:
  for a in vs:
   for f in a.link_faces:f.material_index=7 if a.co.x<0 else 8
b.to_mesh(o.data);b.free()
p,f,idx,uv=data(o)
p[:,0]=(-p[:,0]-99)*.29;p[:,1]*=-.215;p[:,2]=(p[:,2]+149.8)*.239
for j,n in [(7,'OnLastik'),(8,'ArkaLastik'),(0,'Vespa')]:
 fs=[tuple(face.vertices) for face in o.data.polygons if (face.material_index==j if j else face.material_index<7)]
 sel=np.unique(np.array(fs));new=np.zeros(len(p),int);new[sel]=np.arange(len(sel));ps=p[sel];mid=(ps.min(0)+ps.max(0))/2
 print(n,ps.min(0),ps.max(0),mid)
 if j:
  ps-=mid;ps[:,0]*=.239/.29
  d=np.hypot(ps[:,0],ps[:,2])
  c=np.tile(rgb('17191d'),(len(ps),1));c[d<11.9]=rgb('a4a49e');c[d<9.1]=rgb('2b2b2c');c[d<4]=rgb('979388')
 else:
  c=np.array([rgb(k) for k in ['e9d8b5','919597','e5eee8','d53a18','272428','161418','a7cfdb','111111','111111']])[idx[sel]]
  c[(idx[sel]==0)&(ps[:,2]<74)]=rgb('13615e')
  c[(ps[:,0]<-35)&(ps[:,2]>67)]=rgb('39261e')
 add(ps,[tuple(new[list(a)]) for a in fs],c)
 if not j:
  # Lens, bezel, indicator pair, rubber hand grips, tail light and plate.
  oval((64,1.4,75),(3.3,9.3,9.5),'34383a',0,40)
  oval((65,1.4,75),(3,8.5,8.6),'c0b5a6',0,40)
  oval((66,1.4,75),(2.8,7.6,7.5),'c3dbd9',0,40)
  for s in [-1,1]:
   oval((34,s*30,120),(2.1,8.3,2.1),'202024')
   oval((34,s*38,120),(2,1,2),'c5c4bf')
   oval((48,s*19,72),(3.1,2.5,5),'dd6615')
   oval((-58,s*44,40),(18,2.6,5),'124a43')
   for a in range(3):oval((-58,s*46,38+2*a),(13,.61,.51),'c6c5b4')
  oval((-94,0,51),(4,10,4),'ab151c')
  oval((-97,0,51),(2.4,8,2.7),'ef3720')
  oval((-96,0,40),(1.3,10,5.2),'f8ecda',-12)
  for t in range(6):oval((-97.5,t*2.3-5.6,40),(.23,.61,2.04),'202735',-12)
 finish(n)
for name,b,tex,scale,n in [
 ('SM_cafe_stool_1',3100,['T_cafe_stool_BaseColor'],(.87,.87,.533),'Tabure'),
 ('SM_yflndib_tier_0',3000,['T_yflndib_8k_B'],1.04,'AhSapBank'),
 ('vgbibg0_tier_0',2100,['T_vgbibg0_8K_B'],.91,'Havlu'),
 ('white-blanket_fbx',2800,['white-blanket'],(1.14,.74,.19),'Ortu'),
 ('picnic',7200,['patterm','food_paint','ac743c','e7b892'],.34,'Sepet'),
 ('Coffee',1600,['Coffee_coffee_BaseColor'],12,'Kahve'),
 ('SwandwichLOW',1500,['Sandwich*sharp'],.38,'Kumru')]:
 clear();part(name,b,tex,scale);finish(n)
def tea(x,y,z):
 part('tea_glass_chai_glass_indian_style',1850,['692209','d89b59','f7ddc2','852e11'],.37,(x,y,z),lambda f:f.material_index!=4)
 lathe(x,y,z,[(4,6.9,'943204'),(4.23,7.7,'ebc4a5'),(4.73,11.42,'ffefe1'),(4.57,11.53,'')])
tea(0,0,0);finish('Cay')
lathe(0,0,0,[(.01,0,'5d91a7'),(3,0,'a0ccce'),(3,5,'267493'),(3,11,'aadcd6'),(3,15,'cce1e9'),(1.5,18,'b1ced0'),(1.5,19,'124792'),(1.63,20.4,'124792'),(.01,20.4,'')],16);finish('Su')
clear();bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=11)
p,f,_,_=data(bpy.context.object)
c=np.tile(rgb('fcf6df'),(len(p),1))
for v in p[::18]:c[np.linalg.norm(p-v,axis=1)<3.4]=rgb('1a3445')
add(p,f,c);finish('Top')
clear();part('SM_PROP_NYA_A_Door_01_N1',2100,['ac8262','c6c7bf','344246'],1)
finish('Dograma')
clear()
part('cafe_tableware_glb',6200,['cafe_table_props_wood_BaseColor','cafe_table_props_items_BaseColor'],.67,(0,15,0))
for s in [-1,1]:
 plate(18*s,-7,0)
 if s==1:part('SwandwichLOW',1150,['Sandwich*sharp'],.39,(18,-7,1))
 else:part('Coffee',1700,['Coffee_coffee_BaseColor'],12,(-18,-7,1))
tea(2,-16,0)
finish('Servis')
part('SM_cafe_table',4600,['T_cafe_table_BaseColor'],(1.12,1.12,.67))
finish('MasaFab')
# Local park dog with rounded haunches, collar, paws and a curved tail.
clear()
oval((1,0,37),(29,12,14),'bd7641',-4)
oval((20,0,45),(12,12,18),'ca8a56',20)
oval((25,0,59),(12,10,11),'cf8e5b')
oval((34,0,56),(10,7,5.6),'e4b688')
oval((43,0,57),(2.4,5,2.6),'261e1b')
oval((22,0,50),(12,12.6,3),'b22624',23)
for s in [-1,1]:
 oval((20,9*s,58),(4.9,3.4,10),'61361f',24)
 oval((33,5.7*s,62),(1.6,1.45,1.6),'171720')
 oval((34.1,6*s,62.45),(.56,.53,.54),'f7efca')
 for k in [-1,1]:
  x=17*k+3*s
  oval((x,8*s,28),(6 if k==1 else 9,5,13),'ad633a',-9*k)
  oval((x-k,8*s,13),(3.1,3.1,12),'bf8050',4*k)
  oval((x+1.6-k,8*s,3.1),(5.4,3.6,3.2),'f2dcc2')
for j in range(10):
 oval((-24-j*2.2,0,38+2*j+.06*j*j),(4-j*.18,3.7-j*.18,5-j*.19),'b26431' if j<8 else 'ecd6ae',-31)
finish('Pati')
