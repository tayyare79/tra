"""City Sample clothing, faces, hair and locomotion on a compact game rig."""
from pathlib import Path
exec(Path(__file__).with_name('v4mesh.py').read_text())
def motion(name,frames):
 clear()
 _,rig=read(name)
 result=[]
 for f in frames:
  scene.frame_set(f)
  result.append({b.name:front @ rig.matrix_world @ b.head for b in rig.pose.bones})
 return result
walk=[motion('MTN_N_Walk_F',range(1,32)),motion('FTN_N_Walk_F',range(1,32))]
lie=motion('lying_on_the_floor_v1_Anim',range(122,246,4))
atlas=pixels('FaceColorAtlas',4096)
def around(a,r):return T(a) @ r @ T(-a)
def point(p,q,u,v):
 return T(u) @ (q-p).rotation_difference(v-u).to_matrix().to_4x4() @ T(-p)
v5=os.getenv('V5')=='1'
if v5:exec(Path(__file__).with_name('v5pose.py').read_text())
def model(i,far=False):
 clear()
 rider=i==4;frey=i==5
 female=i%2
 sex='mf'[female];num=[2,3,4,5,2,3][i];prefix=sex+'_tal_nrw_'
 shirt=['crewneck','scoopneck','buttonOpen','buttonOpen','crewneck','scoopneck'][i]
 P=[];F=[];C=[];weights=[]
 def append(p,fs,c,ws):
  offset=len(P);P.extend(p);F.extend([tuple(j+offset for j in f) for f in fs]);C.extend(c);weights.extend(ws)
 def slot(b):
  if b.startswith('ankle'):return 'foot'+b[-2:]
  if b.startswith('spine'):return 'back' if b!='spine_01' else 'pelvis'
  if b.startswith(('head','FACIAL','neck')):return 'head'
  for k in ['upperarm','lowerarm','thigh','calf','foot','ball']:
   if b.startswith(k):return ('foot' if k=='ball' else k)+b[-2:]
  if b.startswith('clavicle'):return 'back'
  if b.endswith(('_r','_l')):return 'hand'+b[-2:]
  return 'pelvis'
 for k in [shirt,'body','jeans','oxfords','face','hair']:
  if k=='hair' and (rider or frey):continue
  n=sex+'_00'+str(num)+'_nrw_FaceMesh' if k=='face' else sex+str(num)+'hair' if k=='hair' else prefix+k
  o,a=read(n,3 if far else 0 if rider or frey else 1)
  if k==shirt:
   rest={b.name:front @ a.matrix_world @ b.head_local for b in a.data.bones}
  o.modifiers.clear();o.shape_key_clear()
  if k=='face':
   keep(o,lambda f:f.material_index in (0,1,3,4) and (not (rider or frey) or f.calc_center_median().z<(160 if rider else 147)))
   reduce(o,640 if far else 10500)
  if far:reduce(o,{'face':510,'hair':200,'body':250,'oxfords':340}.get(k,820))
  p,fs,idx,uv=data(o);p=np.array([front @ V(x) for x in p])
  x,y,z=p.T
  c=np.ones_like(p)
  if k==shirt:
   c[:]=[.006,.54,.012] if not rider and not frey else rgb('253741' if rider else '22615a')
   c*=np.clip(.92+.09*np.sin(z*1.8+x*.31)+.05*np.cos(y*1.16),.7,1.1)[:,None]
   if rider:c[(z>119)&(z<122)]=rgb('d6e4d0')
  if k=='jeans':
   c[:]=rgb(['304257','52637b','292934','303334','232d40','353942'][i]);c*=np.clip(.95+.16*np.sin(z*.42+y*.4),.62,1.15)[:,None]
   c[idx==1]=rgb('342f2e')
  if k=='oxfords':
   c[:]=rgb(['35291f','342526','4e3125','1b1a19','181a1d','312322'][i]);c[z<.1]=.014
  skin=rgb(['be8161','ce8868','a06445','db9a79','322722','b57c64'][i])
  if k=='body':
   c[:]=skin
   if rider:
    for s,side in [(1,'_l'),(-1,'_r')]:
     wrist=rest['hand'+side];palm=(rest['middle_01'+side]-wrist).normalized()
     # Map knuckles to the grip in the hand bone's space. Wrap fingertips under the bar.
     bend=palm.rotation_difference(V((1,0,0)))
     dy=(rest['pinky_01'+side]-rest['index_01'+side])*s
     normal=palm.cross(dy).normalized();dy=normal.cross(palm)
     for j,v in enumerate(p):
      if v[1]*s<=0:continue
      u=V(v)-wrist
      length=u.dot(palm)
      if length< -2:continue
      width=u.dot(dy);depth=u.dot(normal)
      c[j]=rgb('20252b') if length>1 else rgb('424c51')
      if length<0:continue
      t=min(3.85,max(0,(length-6.8)/2.65))
      radius=3.2+max(-.95,min(.95,depth*.58+t*1.05))
      r=V((min(length,6.8)+radius*sin(t),width, radius*cos(t)-3.2))
      u=u.lerp(bend.inverted() @ r,min(1,length/6))
      p[j]=wrist+u
  if k=='hair':
   c[:]=rgb(['2d211d','342721','382b26','633f2a'][i]);c*=np.clip(.84+.28*np.sin(y*8+x*4+z*1.2),.5,1.2)[:,None]
  if k=='face':
   col,row=[(1,2),(2,0),(3,2),(1,1),(1,2),(2,0)][i]
   c=sample(atlas,(uv%1+[col,3-row])/4).copy()
   c[idx==1]=rgb('bdafa5')
   for mi in (3,4):
    mask=idx==mi
    if not mask.any():continue
    center=(p[mask].min(0)+p[mask].max(0))/2
    dy=y-center[1];dz=z-center[2]
    radius=np.hypot(dy,dz)
    c[mask]=rgb('c8bdb0');c[mask&(radius<.68)]=rgb('382923');c[mask&(radius<.37)]=.008
    brow=(idx==0)&(x>center[0]-.5)&(abs(dy)<2.37)&(abs(dz-1.55+.115*dy**2)<.32)
    c[brow]*=.18
   c*=np.array([.68,.54,.45])
   blend=np.clip((rest['head'].z+1-z)/10,0,1)[:,None]
   c=c*(1-blend)+skin*blend
   if rider or shirt=='crewneck':
    # Tuck the base under the collar, leaving skin color up to the edge.
    p[:,:2]*=np.clip(.84+.042*(z-rest['neck_01'].z+2),.76,1)[:,None]
    c[z<rest['neck_01'].z-3]=rgb('253741')
   if frey:c[:]=rgb('d69976')
  if k in ['hair','face']:
   ws=[{'head':1} if h>rest['head'].z-7 else {'back':1} for h in z]
  else:
   names=[slot(g.name) for g in o.vertex_groups];ws=[]
   for v in o.data.vertices:
    d={}
    for g in v.groups:
     key=names[g.group]
     d[key]=d.get(key,0)+g.weight
    ws.append(d or {'pelvis':1})
  append(p,fs,c,ws)
 if rider:
  o,_=read('helmet_project')
  p,fs,idx,uv=data(o)
  p=np.array([front @ V(v)*1.11+rest['head']+V((1,0,5)) for v in p])
  x,y,z=(p-rest['head'][:]).T
  c=np.tile(rgb('e9e3d6'),(len(p),1))
  append(p,fs,c,[{'head':1}]*len(p))
  # A continuous curved visor with a rubber gasket and hinge caps.
  def visor(angles,bands,color):
   pts=[];faces=[]
   for height,radius in bands:
    for j in range(49):
     a=radians(angles*(j/24-1))
     pts.append(rest['head']+V((1+radius*cos(a),.81*radius*sin(a),height+1.2*(1-cos(a)))))
     k=len(pts)-1
     if j and k>=49:faces.append((k-50,k-49,k,k-1))
   append(pts,faces,[rgb(color)]*len(pts),[{'head':1}]*len(pts))
  visor(88,[(-1,17.8),(-.4,18.4),(4,18.62),(8,18.2),(11,16.8),(11.6,16.3)],'101921')
  visor(80,[(-.15,18.54),(4,18.85),(8,18.36),(10.6,17.24)],'23394a')
  for side in [-1,1]:
   for h,offset,radius in [('292f35',14.8,2.9),('b5bbc1',15.34,1.65)]:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=10,radius=1)
    p,fs,_,_=data(bpy.context.object)
    append([rest['head']+V((2,side*offset,5.7))+V(v*[radius,.65,radius]) for v in p],fs,[rgb(h)]*len(p),[{'head':1}]*len(p))
  def box(center,size,h,r):
   bpy.ops.mesh.primitive_cube_add(size=1,location=center)
   o=bpy.context.object;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
   m=o.modifiers.new('seam','BEVEL');m.width=r;m.segments=4;bpy.ops.object.modifier_apply(modifier=m.name)
   p,fs,_,_=data(o);append(p,fs,np.tile(rgb(h),(len(p),1)),[{'back':1}]*len(p))
  shell_start=len(F)
  box((-32,0,123),(36,48,44),'1e1b18',4)
  shell_end=len(F)
  for z in [103,136,142]:box((-32,0,z),(37,49,2),'272932',.85)
  box((-32,0,107),(37,49,3),'97999b',1)
  for s in [-1,1]:
   box((-13,s*15,125),(6,5,42),'171f27',2)
   box((-50,s*20,122),(2,3,38),'21212a',.7)
 rest['back']=rest['spine_02']
 bones=[('pelvis',None,'back'),('back','pelvis','neck_01'),('head','back',None)]
 for s in ['_l','_r']:
  for k,parent,tip in [('thigh','pelvis','calf'),('calf','thigh','foot'),('foot','calf','ball'),('upperarm','back','lowerarm'),('lowerarm','upperarm','hand'),('hand','lowerarm','middle_01')]:
   bones.append((k+s,parent if parent in ('pelvis','back') else parent+s,tip+s))
 def pose(clip,t):
  w=2*pi*t;v=sin(w);h=cos(w)
  seated=clip in (3,8,9,10)
  walkcycle=clip in (0,5,7)
  jump=clip==6
  ride=clip==11
  q=walk[female][round(t*30)%30]
  hip=rest['pelvis']
  lean=5+2*v if seated else 0
  height=hip.z+2.2
  shift=V((0,0,0))
  if walkcycle:
   height=q['pelvis'].z+.7
   shift.y=q['pelvis'].y
   lean=13 if clip==7 else 3
  if jump:height+=-12*sin(min(1,t*4)*pi)-9*max(0,cos(w));lean=9+7*h
  if seated:height=55 if clip==3 else 11
  if ride:height=86;shift.x=-38;lean=13
  if clip==4:height-=42*(1-t);lean=30*(1-t)
  if clip==10:lean=-77; height=15
  shift.z=height-hip.z;shift.x-=hip.x
  pelvis=T(shift)
  back=pelvis @ around(rest['back'],rot('Y',lean) @ rot('Z',5*v if clip!=11 else 0))
  if clip==10:
   back=pelvis @ around(hip,rot('Y',-85) @ rot('Z',-75))
   pelvis=back
  head=back @ around(rest['neck_01'],rot('Y',-lean*.57 if clip!=10 else 10) @ rot('Z',0 if ride else 9*sin(w+.4) if not jump else 33))
  d={'pelvis':pelvis,'back':back,'head':head}
  for s,side in [(1,'_l'),(-1,'_r')]:
   def b(k):return rest[k+side]
   def seg(k,end,u,v):d[k+side]=point(b(k),b(end),u,v)
   a=pelvis @ b('thigh');r=back @ b('upperarm')
   knee=a+V((2,s*2,-42));foot=knee+V((-4,s*2,-41))
   foot.z=10
   elbow=r+V((2,s*4,-27));hand=elbow+V((9,s*1,-25));palm=V((4,0,-9))
   pitch=0
   if walkcycle:
    def rel(k,base):return q[k+side]-q[base+side]
    knee=a+rel('calf','thigh');foot=knee+rel('foot','calf')
    elbow=r+rel('lowerarm','upperarm');hand=elbow+rel('hand','lowerarm');palm=rel('middle_01','hand')
    pitch=0
    if clip==7:
     knee=a+V((12+26*s*v,3*s,-31+10*s*v));foot=knee+V((-16-21*s*h,0,-33+10*s*h))
     elbow=r+V((-7-21*s*v,s*6,-20));hand=elbow+V((22,0,8-17*s*v));palm=V((9,0,1))
     heightfix=max(0,10-foot.z);foot.z+=heightfix;knee.z+=heightfix*.5
     pitch=max(0,26*s*h)
   if clip==1 or clip==2:
    if s>0:
     elbow=r+V((8,6,-25));hand=elbow+(V((0,-16,23)) if clip==2 else V((21+2*v,-6,6+7*v)));palm=V((3,-3,7))
   if clip==3 or clip==4:
    k=1-t if clip==4 else 1
    knee=a+V((41*k,s*3,-42*(1-k)));foot=V((37*k,s*15,10))
    elbow=r+V((13,s*5,-22));hand=elbow+V((23,-s*5,3+v*2));palm=V((9,-s*3,-2))
   if clip in (8,9):
    knee=a+V((28,s*23,14));foot=V((31,-s*5,9+(s+1)*2))
    elbow=r+V((12,s*5,-22));u=(1-h)*.5 if s>0 else 0
    hand=elbow+V((19-u*19,-s*12,2+22*u));palm=V((6,-s*4,5))
   if clip==10:
    src=lie[round(15-15*h)]
    key='Left' if s==1 else 'Right'
    def delta(n,m):
     p=front.inverted() @ (src[key+n]-src[key+m])
     return V((p.x,p.y,p.z))
    knee=a+delta('Leg','UpLeg');foot=knee+delta('Foot','Leg')
    elbow=r+delta('ForeArm','Arm');hand=elbow+delta('Hand','ForeArm');palm=V((-8,3,0))
    foot.z=max(6,foot.z);knee.z=max(7,knee.z);hand.z=max(5,hand.z);elbow.z=max(6,elbow.z)
   if jump:
    up=sin(t*pi)
    knee=a+V((11+up*(22+6*s),s*(7+4*up),-39+14*up))
    foot=knee+V((-14-up*(13-6*s),s*5,-36+10*up))
    foot.z=max(11,foot.z)
    elbow=r+V((6,s*(11+14*up),-20+28*up))
    hand=elbow+V((14,s*3,16+7*up));palm=V((2,2*s,10));pitch=15*up
   if ride:
    down=(1-t) if s>0 else 0
    foot=V((-6-20*down,s*(15+18*down),36-26*down))
    knee=V((2-16*down,s*(20+10*down),71-22*down))
    elbow=r+V((19,10*s,-18));hand=V((30,30*s,122));palm=V((8,0,-1))
   seg('thigh','calf',a,knee);seg('calf','foot',knee,foot)
   if walkcycle and clip!=7:seg('foot','ball',foot,foot+rel('ball','foot'))
   else:d['foot'+side]=T(foot) @ rot('Y',pitch) @ T(-b('foot'))
   seg('upperarm','lowerarm',r,elbow);seg('lowerarm','hand',elbow,hand);seg('hand','middle_01',hand,hand+palm)
  return d
 def static(n,d):
  vs=[sum((d[k] @ V(p)*w for k,w in ws.items()),V((0,0,0))) for p,ws in zip(P,weights)]
  print('BAKED',n,len(vs),np.min(vs,0),np.max(vs,0))
  save(n,geo(n,vs,F,C))
 if frey:
  static('FreyOtur',pose(3,0))
  print('FREY neck',pose(3,0)['head'] @ rest['neck_01'])
  return
 if far:
  for j in range(8):static(f'Adim{i}_{j}',pose(0,j/8))
  for j,n in [(3,'Masa'),(8,'Piknik'),(10,'Uzan')]:static(n+str(i),pose(j,.15))
  return
 arm=bpy.data.armatures.new('Rig');rig=bpy.data.objects.new('Armature',arm);scene.collection.objects.link(rig)
 bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
 for name,parent,tip in bones:
  bone=arm.edit_bones.new(name);bone.head=rest[name];bone.tail=rest[tip] if tip else rest[name]+V((0,0,15))
  if parent:bone.parent=arm.edit_bones[parent]
 bpy.ops.object.mode_set(mode='OBJECT')
 ob=geo('Body',P,F,C);ob.parent=rig;ob.modifiers.new('Rig','ARMATURE').object=rig
 if rider and v5:
  # Separate the shell from fabric. A single cm/texel scale per print, including the text.
  mesh=ob.data
  for name in ('KutuArka','KutuYan'):mesh.materials.append(bpy.data.materials.new(name))
  uv=mesh.uv_layers.new(name='Print',do_init=False)
  for fi in range(shell_start,shell_end):
   face=mesh.polygons[fi]
   rear=face.normal.x<-.999
   side=abs(face.normal.y)>.999
   face.material_index=2 if side else 1
   for j in face.loop_indices:
    v=mesh.vertices[mesh.loops[j].vertex_index]
    x,y,z=v.co
    # The FBX import mirrors Blender Y. Centre on the ink bounds, not the transparent padding.
    if rear:uv.data[j].uv=(1025/2048-y/38,1-965/2048+(z-121.75)/38)
    elif side:uv.data[j].uv=(.5-(x+32)*(1 if y>0 else -1)/38,.5+(z-121.75)/38)
    else:uv.data[j].uv=(0,0)
    # Only bevel interiors get wear. Leave flat faces at exact material base colour.
    edge=sorted((abs(x+32)-14,abs(y)-20,abs(z-123)-18))[-2]
    wear=max(0,min(1,edge/2.5))*(.55+.45*sin(7*x+2*y+5*z)**2)
    mesh.color_attributes['Tint'].data[v.index].color=(wear,0,0,1)
 groups={k:ob.vertex_groups.new(name=k) for k,_,_ in bones}
 for j,ws in enumerate(weights):
  for k,value in ws.items():groups[k].add([j],value,'REPLACE')
 scene.render.fps=30;scene.render.fps_base=1;scene.frame_start=0;scene.frame_end=(123 if rider else 588) if v5 else (30 if rider else 340)
 for f in range(scene.frame_end+1):
  clip=f//31;t=(f%31)/30
  if v5 and (rider or clip in (6,10) or clip>=11):
   d=retarget(rest,clip,t,walk[female][round(t*30)%30],i)
  else:d=pose(11 if rider else clip,t)
  for name,parent,_ in bones:
   base=arm.bones[name].matrix_local
   pb=rig.pose.bones[name];pb.matrix_basis=base.inverted() @ (d[parent].inverted() if parent else I) @ d[name] @ base
   for key in ('location','rotation_quaternion'):pb.keyframe_insert(data_path=key,frame=f)
 save(('KuryeV5' if v5 else 'KuryeV4') if rider else 'Yaya'+str(i),ob,rig)
for i in [int(x) for x in os.getenv('PEOPLE','401235')]:
 if os.getenv('DETAIL')!='far':model(i)
 if i<4 and os.getenv('DETAIL')!='near':model(i,True)
