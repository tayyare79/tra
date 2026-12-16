"""t41 gerçekçilik turu. Mac editöründe ekran dışı, 30 fps, sürücü gizli; F4 kamera betiği.
Ses hoparlöre gitmez: oyun efektleri ffmpeg ile yalnız dosyaya karıştırılır.
python3 Scripts/t41_tur.py        çekim + kurgu -> renders/t41/tur.mp4
"""
from pathlib import Path
import os,subprocess,json,shutil
base=Path(__file__).resolve().parents[1]
os.chdir(base)
w=Path('work/t41');npc=Path('work/t38-f4');r=Path('renders/t41');fx=Path('Kaynak/Sesler/efekt')
shots=[]
def cut(name,sec,a,b,c,d,lens,ev=-.36):
 # Koordinatlar u,s,z metre. Kamera a'dan c'ye gider, b'den d'ye bakar.
 def v(p):return [-round(100*p[0]),-round(100*p[1]),round(100*p[2])]
 frames=int(sec*30)
 shots.append((name,frames,[frames,*v(a),*v(b),*v(c),*v(d),lens,ev,*v(a)[:2],0,-1,-50]))
cut('liman',5,(362,-36,6.5),(338,-18,.5),(350,-27,4.4),(326,-8,.5),62,-.33)
cut('montro',4,(265,436,15),(265,453,0),(272,440,11),(264,455,0),62)
cut('lozan',4,(328,371,42),(326,372,0),(324,366,33),(324,370,0),60,-.4)
cut('kaldirim',5,(75,-9,2.1),(59.6,-3.1,3),(68,-8,1.9),(59.6,-3.1,2.3),80)
cut('gar',5,(298.4,228.5,2.1),(285.9,216.6,4.5),(293,222.5,2.4),(285.9,216.6,6.2),86)
cut('tadilat',4,(248.7,75.7,2.1),(236.7,88.7,4.5),(243.5,80,2.2),(236.7,88.7,4),86)
cut('restorasyon',5,(171.5,168.5,2.1),(157.4,176.6,3.8),(164,168.8,2.3),(155,176.6,3.6),86)
cut('terk',5,(79.5,156.4,2.1),(65.2,160.2,2.7),(73,157,2.2),(63,160.2,3.1),86)
cut('kazi',4,(73.6,-124.7,2.1),(89.1,-130.6,3),(80,-125,1.9),(89.1,-130.6,2),86)
cut('kibris',5,(93.4,105.8,2.6),(97,137,3),(95,119.5,2.2),(96,153,2.5),70)
cut('arka',4,(152.1,168.9,2.1),(140.9,158.3,3.9),(147,164,2.3),(140.9,158.3,4.2),86)
cut('eylul',4,(350,552,19),(350,574,0),(356,556,14),(350,574,0),62,-.4)
n=sum(s[1]for s in shots)
assert 45<=n/30<=60,n/30
def run(*a):subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y',*map(str,a)],check=True)
def cek():
 film=npc/'film';film.mkdir(exist_ok=True)
 assert not any(film.glob('*.png')),'work/t38-f4/film boş olmalı'
 (npc/'t41.txt').write_text(''.join(' '.join(map(str,s[2]))+'\n'for s in shots))
 with (w/'tur.log').open('w') as log:
  subprocess.run(['zsh','Scripts/run.sh','/Game/Maps/Kordon','-game','-metal','-windowed','-ResX=1920','-ResY=1080','-ForceRes','-KuryeCekim','-T38NpcFilm','-T38Plan=t41','-UseFixedTimeStep','-FPS=30','-NoVSync'],stdout=log,stderr=subprocess.STDOUT,check=True)
 kare=sorted(film.glob('*.png'))
 assert len(kare)==n,(len(kare),n)
 ham=w/'tur-ham.mp4'
 run('-framerate',30,'-i',film/'%04d.png','-frames:v',n,'-vf','fade=t=in:n=12,fade=t=out:s=%d:n=20,format=yuv420p'%(n-21),'-c:v','libx264','-threads',6,'-preset','medium','-crf',16,ham)
 assert int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-count_frames','-show_entries','stream=nb_read_frames','-of','csv=p=0',str(ham)]))==n
 for k in kare:k.unlink()
 (npc/'t41.txt').unlink()
def kurgu():
 s={};t=0
 for name,fr,_ in shots:s[name]=t/30;t+=fr
 s['son']=n/30
 cmd=['-i',w/'tur-ham.mp4'];inputs=[];mix=[]
 def ses(key,at,end,gain,fi=.45,fo=.72):
  i=len(inputs)+1;dt=end-at
  cmd.extend(['-stream_loop','-1','-i',fx/(key+'.mp3')])
  inputs.append(f'[p{i}]')
  mix.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={dt:.6f},asetpts=PTS-STARTPTS,volume={gain},afade=t=in:d={fi},afade=t=out:st={dt-fo:.5f}:d={fo},adelay={round(at*1000)}:all=1[p{i}]')
 ses('sehir_ugultu',0,s['son'],.36,.5,1.3)
 ses('deniz_dalga',0,s['montro'],.3,.6,1.2)
 ses('sehir_trafik_uzak',s['montro']-.4,s['kaldirim']+.8,.4,.9,1.2)
 ses('kalabalik',s['kaldirim']-.3,s['restorasyon']+.6,.3,.7,1.1)
 ses('uzak_korna',s['gar']+1.2,s['gar']+4.4,.2,.1,.9)
 ses('sehir_trafik_uzak',s['restorasyon']-.5,s['kibris']+.5,.3,.9,1.2)
 ses('kalabalik',s['kibris']-.5,s['arka']+.9,.45,.7,1.2)
 ses('kafe_bardak',s['kibris']+.4,s['arka']-.2,.6,.5,.9)
 ses('sehir_trafik_uzak',s['arka']-.4,s['son'],.34,.8,1.5)
 mix.append(''.join(inputs)+f'amix=inputs={len(inputs)}:normalize=0,volume=5dB,alimiter=limit=.89:level=0:latency=1,apad,atrim=duration={n/30:.6f}[fx]')
 r.mkdir(parents=True,exist_ok=True)
 run(*cmd,'-filter_complex',';'.join(mix),'-map','0:v:0','-map','[fx]','-c:v','copy','-c:a','aac','-b:a','192k','-ar',48000,'-movflags','+faststart',
  '-metadata','title=TRA | t41 gerçekçilik turu','-metadata','comment=Harita © OpenStreetMap katkıda bulunanları, ODbL 1.0',r/'tur.mp4')
 (w/'tur-bolum.json').write_text(json.dumps(s,indent=1)+'\n')
 print(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration,size','-of','json',str(r/'tur.mp4')]).decode())
if __name__=='__main__':
 import sys
 if '--kurgu' not in sys.argv:cek()
 kurgu()
