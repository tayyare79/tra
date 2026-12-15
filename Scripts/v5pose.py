"""Fit IK Retargeter joint trajectories to the compact City Sample clothing rig."""
out=W.parent/'v5/out'
tracks={}
def sample5(key,t):
 if key not in tracks:
  with np.load(next(out.parent.glob('City_'+key+'*.npz'))) as a:tracks[key]=dict(a)
 j=min(120,max(0,round(t*120)))
 return {k:V(v[j]) for k,v in tracks[key].items()}

def retarget(rest,clip,t,walkcycle,typ):
 hip=rest['pelvis']
 rider=typ==4
 mount=rider and clip==1
 if rider:
  steer=2*t-1 if clip==2 else 0
  down=1-t if clip==0 else 1 if mount else 0
  key=['AS_Ride_to','AS_Mount','AS_Turn','AS_Idle'][clip]
  q=sample5(key,down*.31 if clip==0 else t)
  bind=np.clip((t-.38)/.55,0,1) if mount else 1
  pos=V((-35,0,86))
  if mount:pos=(q['pelvis']+V((-26,-6,0))).lerp(pos,bind)
  lean=13+3*down if not mount else 13*bind
  lean+=min(12,(q['head']-q['pelvis']).x*.33)*(1-bind)
  rotTorso=rot('X',-steer*abs(q['head'].y-q['pelvis'].y)*.57) @ rot('Y',lean)
  if clip==3:rotTorso=rot('Y',13+((q['head']-q['pelvis']).x-28)*.42)
  base=T(pos-hip)
  back=base @ around(rest['back'],rotTorso)
  d={'pelvis':base,'back':back,'head':back @ around(rest['neck_01'],rot('Y',-lean*.65) @ rot('Z',steer*14))}
 else:
  key,start,end={6:('A_M_Lose',.83,.994),11:('AnimUE4_GettingUp_DOWN',.30,1),12:('AnimUE4_GettingUp_UP',.39,.958),13:('A_M_Lose',.76,1),14:('TalkGesture',.04,.94),15:('a_hard',.09,.56),16:('AS_Combo',0,.44),17:('conversation',0,1),18:('AS_AS_Bench',0,1),10:('lying',.46,.88)}[clip]
  q=sample5(key,start+(end-start)*t)
  if clip in (17,10):
   # The AAS FBX root uses metres. Keep centimetre limb deltas, strip its world origin.
   q={k:rot('Z',90 if clip==17 else 180) @ (v-q['pelvis']) for k,v in q.items()}
  pos=q['pelvis'].copy()
  if clip in (6,13,14,15,16,17,18,10):
   pos=V((0,0,55 if clip in (17,18) else 16 if clip==10 else 89 if clip in (15,16) else walkcycle['pelvis'].z if clip==14 else q['pelvis'].z))
  if clip==15:pos.x=19*sin(pi*t)**2
  if clip in (11,12):pos.z=min(98,pos.z+2)
  def part(a,b,k):return point(rest[a],rest[b],k,k+q[b]-q[a])
  pelvis=part('pelvis','spine_02',pos)
  back=part('spine_02','neck_01',pelvis @ rest['spine_02'])
  head=part('neck_01','head',back @ rest['neck_01'])
  d={'pelvis':pelvis,'back':back,'head':head}
 for s,side in [(1,'_l'),(-1,'_r')]:
  def seg(k,end,u,v):d[k+side]=point(rest[k+side],rest[end+side],u,v)
  r=d['back'] @ rest['upperarm'+side];a=d['pelvis'] @ rest['thigh'+side]
  def off(b,c,src=q):return src[b+side]-src[c+side]
  elbow=r+off('lowerarm','upperarm');hand=elbow+off('hand','lowerarm')
  knee=a+off('calf','thigh');foot=knee+off('foot','calf')
  palm=off('middle_01','hand')
  if rider:
   k=down if s==1 else 0
   target=V((-6-20*k,s*(15+18*k),43-33*k))
   knee=knee.lerp(V((3-17*k,s*(21+10*k),71-22*k)),.84*bind)
   if mount:
    foot=q['foot'+side]+V((-26,-6,2))
    foot.z+=max(0,24*sin(pi*t)) if s<0 else 0
   foot=foot.lerp(target,bind)
   # Aim the glove at the centre of each rubber grip.
   grip=V((32,0,110))+rot('Z',-14*steer) @ V((-13,27*s,10))
   elbow=elbow.lerp(r+V((17,s*11,-19)),.72*bind)
   hand=hand.lerp(grip,bind)
   palm=palm.lerp(V((8,0,-1)),bind)
  elif clip in (17,18):
   knee=a+V((41,s*3,-2));foot=V((37,s*15,10))
  elif clip==14:
   knee=a+off('calf','thigh',walkcycle);foot=knee+off('foot','calf',walkcycle)
  elif clip==6:
   h=sin(pi*t)
   elbow=elbow.lerp(r+V((6,17*s,5)),h*.74)
   hand=hand.lerp(elbow+V((15,s*4,23)),h*.84)
  elif clip==15:
   amt=sin(pi*min(1,max(0,(t-.14)/.73)))**3
   if s<0:
    elbow=elbow.lerp(r+V((32,-4,-2)),amt)
    hand=hand.lerp(r+V((63,3,0)),amt);palm=V((9,1,0))
  foot.z=max(7,foot.z);hand.z=max(4,hand.z);knee.z=max(6,knee.z)
  seg('thigh','calf',a,knee);seg('calf','foot',knee,foot)
  if rider or clip in (17,18,15,16):d['foot'+side]=T(foot) @ T(-rest['foot'+side])
  else:seg('foot','ball',foot,foot+off('ball','foot',walkcycle if clip==14 else q))
  seg('upperarm','lowerarm',r,elbow);seg('lowerarm','hand',elbow,hand);seg('hand','middle_01',hand,hand+palm)
 return d
