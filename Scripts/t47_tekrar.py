"""Offline 30 Hz camera replay. Run from the project root on macOS.

python3 Scripts/t47_tekrar.py prova1   # 30 samples per shot, 960x540 MP4
python3 Scripts/t47_tekrar.py final    # full 1920x1080 BGRA for the local encoder

Local inputs in work/t47 are kamera_izi.json, bolumler.json, oneri_araliklar.json
and duzeltmeler.json. No source imagery is read. Each panorama has an optional
[dx_cm, dy_cm, dz_cm, dyaw_deg, dpitch_deg] entry under ofsetler. The eksen key
selects the heading column. Frames before each cut prime exposure and streaming.
"""
import json, sys, shutil, os, subprocess
from pathlib import Path
W=Path('work/t47')


def load(name): return json.loads((W/(name+'.json')).read_text())


def disk():
    if shutil.disk_usage('.').free<30*1024**3: raise SystemExit('Disk <30 GiB')


def pose(trace,t,fix,stop):
    i,sub=divmod(t,3)
    a=trace[i]
    pano=a['pano_id']
    if a['tur']=='dis':
        raise ValueError(f'Excluded camera sample at {a["t"]} s')
    def sample(j,k):
        b=trace[j] if 0<=j<len(trace) and j*3<stop else a
        if b['tur']=='dis' or (b['pano_id']!=pano and 'atlama' not in (a['tur'],b['tur'])): b=a
        v=b[k]
        if k.startswith('yaw'): v=a[k]+(v-a[k]+180)%360-180
        return v
    def smooth(k):
        # Monotone cubic interpolation, preserving holds and extrema.
        l,b,c,r=[sample(j,k) for j in range(i-1,i+3)]
        def tangent(u,v):return 2*u*v/(u+v) if u*v>0 else 0
        x=sub/3
        return b+(c-b)*x*x*(3-2*x)+x*(1-x)*((1-x)*tangent(b-l,c-b)-x*tangent(c-b,r-c))
    keys=['x_cm','y_cm','z_cm',fix['eksen'],'pitch_deg']
    return [smooth(k)+d for k,d in zip(keys,fix['ofsetler'].get(pano,[0]*5))]+[smooth('fov_deg')]


def plan(preview):
    trace=load('kamera_izi')
    ranges=load('oneri_araliklar')['araliklar']
    fix=load('duzeltmeler')
    excluded=load('bolumler')['dis_koruma_sn']
    rows=[]
    for a in ranges:
        first=round(a['baslangic']*30)
        n=round(a['sure_sn']*30)
        if any(a['bitis']>l and a['baslangic']<r for l,r in excluded):
            raise ValueError(f'Excluded source interval in {a}')
        frames=list(range(n))
        if preview:
            frames=[round(i*(n-1)/29) for i in range(30)]
            frames[15]=n//2
        warm=20 if preview else 32
        for j in range(-warm,len(frames)):
            p=pose(trace,first+frames[max(0,j)],fix,first+n)
            rows.append(' '.join(f'{v:.6f}' for v in p)+f' {int(j==-warm)} {int(j>=0)}')
    return rows



if __name__=='__main__':
    disk()
    if len(sys.argv)!=2 or not sys.argv[1].isalnum():
        raise SystemExit('Usage: t47_tekrar.py <previewName|final>')
    mode=sys.argv[1]
    preview=mode!='final'
    x,y=(960,540) if preview else (1920,1080)
    f=W/'tekrar.bgra'
    if f.exists():
        raise FileExistsError(f)
    rows=plan(preview)
    n=sum(row.endswith(' 1') for row in rows)
    size=n*x*y*4
    if shutil.disk_usage('.').free<=30*1024**3+size:
        raise SystemExit('Insufficient free space for capture')
    (W/'tekrar.txt').write_text('\n'.join(rows)+'\n')
    env=os.environ.copy()
    env.pop('GORUNUR',None)
    launcher=['zsh','Scripts/run.sh']
    if not Path('Scripts/run.sh').exists():
        editor=Path(os.getenv('UE','/Users/Shared/Epic Games/UE_5.9/Engine'))/'Binaries/Mac/UnrealEditor-Cmd'
        launcher=[str(editor),str(Path('Kordon.uproject').resolve()),'-notraceserver','-noautoupload','-NoP4',
                  '-NoLiveCoding','-NoCrashDialog','-NoSendAnalytics','-stdout','-FullStdOutLogOutput']
    with open(W/(mode+'.log'),'w') as log:
        subprocess.run(['nice','-n','10',*launcher,'/Game/Maps/Kordon','-game','-metal','-windowed',f'-ResX={x}',f'-ResY={y}','-ForceRes','-KuryeCekim','-T47Tekrar','-UseFixedTimeStep','-FPS=30','-NoVSync','-ExecCmds=r.ExposureOffset 0.48','-nosound','-RenderOffscreen','-unattended','-nosplash'],env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
    disk()
    if f.stat().st_size!=size:
        raise RuntimeError('Incomplete camera capture')
    if preview:
        dest=W/(mode+'.mp4')
        subprocess.run(['nice','-n','10','ffmpeg','-nostdin','-n','-v','error','-f','rawvideo','-s','960x540','-r','30','-pix_fmt','bgra','-i',str(f),'-pix_fmt','yuv420p','-threads','3','-crf','14','-preset','veryfast',str(dest)],check=True)
        count=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-count_frames','-show_entries','stream=nb_read_frames','-of','csv=p=0',str(dest)]))
        if count!=n:
            raise RuntimeError('Incomplete preview')
        f.unlink()
