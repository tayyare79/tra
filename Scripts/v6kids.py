from pathlib import Path
exec(Path(__file__).with_name('v4mesh.py').read_text().replace('work/v4','work/v5'))
out=W.parent/"v6/out"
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
 reduce(o,32500)
 p,fs,idx,uv=data(o)
 # UE exports contain constant grey swatches for skin and clothing. Keep the
 # mapped eye, shoe and hair detail and bake the crowd palette by material.
 x,y,z=p.T
 colors=np.tile(rgb(['db9a79','be8161'][i]),(len(p),1))
 for j,m in enumerate(o.data.materials):
  n=m.name.lower()
  mask=idx==j
  if not mask.any():continue
  path=out.parent/'raw'/(str(i)+m.name+'_Diffuse.png')
  if path.exists():
   im=bpy.data.images.load(str(path))
   im.scale(512,512)
   tex=np.array(im.pixels[:]).reshape(512,512,4)[:,:,:3]
   print('DIFFUSE',path.name,tex.min(),tex.max())
   v=sample(tex,uv[mask])
  else:v=np.ones((mask.sum(),3))
  if any(t in n for t in ('hair','scalp','strand')):
   colors[mask]=rgb(['563529','321f19'][i])*(.5+.84*v)
  if 'shirt' in n:
   colors[mask]=rgb(['f29c27','207b9c'][i])
   colors[mask & (abs(z-(94+i*3))<2.1)]=rgb('fcf2d3')
   colors[mask & (abs(z-(90+i*3))<.8)]=rgb('263952')
  if 'waist' in n or 'shorts' in n:colors[mask]=rgb(['253950','873835'][i])
  if 'shoe' in n:colors[mask]=rgb('f1e9d9')*(.28+.76*v)
  if 'eye' in n:
   colors[mask]=v
   center=np.mean(p[mask],axis=0)
   colors[mask&(np.hypot(x-center[0],z-center[2])<.57)]=rgb('39231a')
  if 'skin_head' in n:
   print('HEAD',i,p[mask].min(0),p[mask].max(0))
   colors[mask]*=(.91+.12*np.cos(x[mask]*.35))[:,None]
 colors*=np.clip(.98+.035*np.sin(z*1.9+x*.47),.88,1)[:,None]
 for layer in list(o.data.color_attributes):o.data.color_attributes.remove(layer)
 o.data.materials.clear();o.data.materials.append(bpy.data.materials.new('Tint'))
 layer=o.data.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
 layer.data.foreach_set('color',np.column_stack((colors,np.ones(len(p)))).astype(np.float32).ravel())
 o.data.color_attributes.active_color=layer
 o.data.color_attributes.render_color_index=0
 def kick(t):
  d={'Hip':T(V((0,0,1.2*sin(2*t)))),'Spine01':rot('X',7+3*sin(t)),'Head':rot('X',12+7*cos(t))}
  for side,s in [('L_',1),('R_',-1)]:
   d[side+'Upperarm']=rot('X',-11+s*14*sin(t)) @ rot('Y',s*(48+7*cos(t)))
   d[side+'Thigh']=rot('X',(-38*max(0,cos(t)) if s==1 else 0)+s*8*sin(t)) @ rot('Y',-s*4)
   d[side+'Calf']=rot('X',7+max(0,s*sin(t))*23)
  return d
 animate(o,a,'Cocuk'+str(i),kick)
