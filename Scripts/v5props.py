from pathlib import Path
exec(Path(__file__).with_name('v4mesh.py').read_text().replace('work/v4','work/v5'))
def gltf(f):
 clear();scene.unit_settings.scale_length=1
 bpy.ops.import_scene.gltf(filepath=str(f))
 scene.unit_settings.scale_length=.01
gltf(W/'es.glb')
for o in list(scene.objects):
 if o.type!='MESH':continue
 wheel='Cylinder' in o.name
 if o.name=='Cube.004':continue
 o.data.transform(M.Scale(100,4) @ front @ o.matrix_world)
 o.parent=None;o.matrix_world=I
 for v in o.data.vertices:
  x,y,z=v.co
  v.co=((x+87)*.935+(.065*(x+(14.1 if x> -87 else 159.9)) if wheel else 0),y,z+30.8+max(0,z-48)*.23)
 # Separate connected components at the steering stem, keeping the UV islands intact.
 b=bmesh.new();b.from_mesh(o.data)
 for v in b.verts:
  if v.tag:continue
  q=[v];vs=[]
  while q:
   a=q.pop()
   if a.tag:continue
   vs.append(a);a.tag=True;q.extend(e.other_vert(a) for e in a.link_edges)
  lo=np.min([a.co[:] for a in vs],0);hi=np.max([a.co[:] for a in vs],0)
  if (wheel and lo[0]>0) or (not wheel and lo[0]>11 and lo[2]>100):
   for a in vs:
    for f in a.link_faces:f.material_index=1
 for j,(n,center) in enumerate([('Arka',( -68.16,0,24.1)),('On',(68.16,0,24.1))] if wheel else [('Kasa',(0,0,0)),('Gidon',(32,0,110))]):
  z=b.copy();bmesh.ops.delete(z,geom=[f for f in z.faces if f.material_index!=j],context='FACES')
  for f in z.faces:f.material_index=0;f.smooth=True
  z.transform(T(-V(center)))
  m=bpy.data.meshes.new(n);z.to_mesh(m);z.free()
  m.materials.append(o.data.materials[0]);obj=bpy.data.objects.new(n,m);scene.collection.objects.link(obj)
  print('V5PROP',n,len(m.polygons),obj.dimensions[:])
  save(n,obj)
 b.free()
for j,(key,variant,h,w) in enumerate([('qmBr2','B',10,54),('tdcnfcdr','D',19,27),('vczndjqja','C',14,46)]):
 gltf(next(W.glob('*grass*/standard/'+key+'*.gltf')))
 o=bpy.data.objects['SM_'+key+'_Var'+variant];o.select_set(True)
 reduce(o,1350)
 p,fs,idx,uv=data(o)
 print('PLANT5',key,p.min(0),p.max(0))
 p-=.5*(p.max(0)+p.min(0));p[:,2]-=p[:,2].min()
 p*=np.array([w,w,h])/np.ptp(p,axis=0)
 tex=next(W.glob('*grass*/Textures/T_'+key+'*K_B.png'))
 im=bpy.data.images.load(str(tex));im.scale(512,512)
 col=sample(np.array(im.pixels[:]).reshape(512,512,4)[:,:,:3],uv)
 c=(.45+.65*p[:,2:3]/h)*(.53*col+.47*rgb(['798644','83924c','a1a15a'][j]))
 save('Ot'+str(j),geo('ot',p,fs,c,False))
gltf(W/'birds.glb')
o=bpy.data.objects['Bird_01']
frames=[]
for j in range(8):
 scene.frame_set(1+j*2)
 ob=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 p,fs,idx,uv=data(ob);p=np.array([front @ V(x) for x in p])*255
 frames.append((p,fs,idx))
center=np.mean([np.mean(p,0) for p,_,_ in frames],0)
for j,(p,fs,idx) in enumerate(frames):
 p-=center;c=np.tile(rgb('e2e1d7'),(len(p),1));c[np.abs(p[:,1])>31]=rgb('434951');c[idx==1]=rgb('f3b040')
 print('WING',j,p.min(0),p.max(0))
 save('Marti'+str(j),geo('bird',p,fs,c))
