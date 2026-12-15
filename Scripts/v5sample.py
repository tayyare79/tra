from pathlib import Path
exec(Path(__file__).with_name('v4mesh.py').read_text().replace('work/v4','work/v5'))
for f in sorted(raw.glob('City_*.fbx')):
 dest=W/(f.stem+'.npz')
 if dest.exists():continue
 clear()
 _,a=read(f.stem)
 if not a or not a.animation_data:continue
 s,e=a.animation_data.action.frame_range
 d={b.name:[] for b in a.pose.bones if b.name.startswith(('spine_0','neck_0','head','pelvis','thigh_','calf_','foot_','hand_','ball_','middle_01','upperarm_','lowerarm_')) and b.name.count('_')<3}
 for j in np.linspace(s,e,121):
  scene.frame_set(round(j))
  for k in d:d[k].append((front @ a.matrix_world @ a.pose.bones[k].head)[:])
 for j in range(0,121,30):print('POINT',f.stem,int(e),j,*[np.round(d[k][j]).astype(int) for k in ['pelvis','head','hand_l','hand_r','foot_l']],flush=True)
 np.savez(dest,**d)
