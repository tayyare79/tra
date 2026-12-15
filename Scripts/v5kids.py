from pathlib import Path
exec(Path(__file__).with_name('v4mesh.py').read_text().replace('work/v4','work/v5'))
def animate(o,a,name,func):
 a.animation_data_clear()
 scene.frame_start=0;scene.frame_end=40;scene.render.fps=30
 for j in range(41):
  scene.frame_set(j)
  changes=func(j*pi/20)
  d={}
  for b in a.pose.bones:
   parent=d[b.parent.name] if b.parent else I
   rest=b.bone.matrix_local
   r=changes.get(b.name,I)
   d[b.name]=parent @ T(b.bone.head_local) @ r @ T(-b.bone.head_local)
   b.matrix_basis=rest.inverted() @ parent.inverted() @ d[b.name] @ rest
   for k in ('location','rotation_quaternion'):b.keyframe_insert(data_path=k,frame=j)
 save(name,o,a)
for i in range(2):
 clear();o,a=read('Kid'+str(i)+'fbx_Clean')
 print('RIG',list(a.pose.bones.keys())[:55],a.matrix_world)
 o.shape_key_clear()
 keep(o,lambda f:not any(s in o.data.materials[f.material_index].name for s in ['Cornea','Occlusion','Tearline','Eyelash','Tongue','Teeth']))
 reduce(o,19500)
 p,fs,idx,uv=data(o)
 colors=np.tile(rgb(['dca582','b77d5a'][i]),(len(p),1))
 for j,m in enumerate(o.data.materials):
  n=m.name.lower()
  mask=idx==j
  if 'hair' in n or 'scalp' in n or 'strand' in n:colors[mask]=rgb(['523629','26191a'][i])
  if 'shirt' in n:colors[mask]=rgb(['f7b936','459abc'][i])
  if 'waist' in n or 'shorts' in n:colors[mask]=rgb(['294063','653447'][i])
  if 'shoe' in n:colors[mask]=rgb('f1e9d9')
  if 'eye' in n and mask.any():
   center=np.mean(p[mask],axis=0)
   colors[mask]=rgb('eee4d6');colors[mask&(np.hypot(p[:,0]-center[0],p[:,2]-center[2])<.66)]=rgb('39231a')
 colors*=np.clip(.93+.07*np.sin(p[:,2]*1.9+p[:,0]*.47),.8,1)[:,None]
 o.data.materials.clear();o.data.materials.append(bpy.data.materials.new('Tint'))
 layer=o.data.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
 layer.data.foreach_set('color',np.column_stack((colors,np.ones(len(p)))).astype(np.float32).ravel())
 def kick(t):
  d={'Hip':T(V((0,0,1.2*sin(2*t)))),'Spine01':rot('X',7+3*sin(t)),'Head':rot('X',12+7*cos(t))}
  for side,s in [('L_',1),('R_',-1)]:
   d[side+'Upperarm']=rot('X',-11+s*14*sin(t)) @ rot('Y',s*(48+7*cos(t)))
   d[side+'Thigh']=rot('X',(-38*max(0,cos(t)) if s==1 else 0)+s*8*sin(t)) @ rot('Y',-s*4)
   d[side+'Calf']=rot('X',7+max(0,s*sin(t))*23)
  return d
 animate(o,a,'Cocuk'+str(i),kick)
clear();o,a=read('SK_GermanShepherd_01')
def sit(t):
 d={'DEF-spine_004':T(V((0,-10,-26))) @ rot('X',-34),'DEF-spine_010':rot('X',16),'DEF-spine_011':rot('X',16+4*sin(t)) @ rot('Z',9*cos(t))}
 for s in ['_L','_R']:
  d['DEF-shoulder'+s]=rot('X',34)
  d['DEF-thigh'+s]=rot('X',-36)
  d['DEF-shin'+s]=rot('X',107)
  d['DEF-foot'+s]=rot('X',-60)
  d['DEF-toe'+s]=rot('X',23)
 for k in a.pose.bones.keys():
  if 'tail' in k.lower():d[k]=rot('Z',6*sin(2*t))
 return d
animate(o,a,'OturDost',sit)
