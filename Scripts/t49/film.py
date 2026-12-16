"""Final camera run. All footage stays local. The game itself reads no images."""
from pathlib import Path
import os,subprocess,sys,json,re
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'t48'))
import montaj as m
from kapsam import replay,shots,timing
from doku import W,guard
R=Path('renders/t49')
R.mkdir(parents=True,exist_ok=True)
out=R/'kamera-esli-yan-yana.mp4'
frame=1920*1080*4
ff=m.ff
def capture(name,mode,n):
    guard(n*frame/(1024**3)+1.1)
    raw=W/(name+'.bgra')
    assert not raw.exists() and not out.exists()
    env=os.environ.copy()
    env.pop('GORUNUR',None)
    with (W/(name+'.log')).open('w') as log:
        subprocess.run(['zsh','Scripts/run.sh','/Game/Maps/Kordon','-game','-metal','-windowed',
                        '-ResX=1920','-ResY=1080','-ForceRes',mode,'-UseFixedTimeStep','-FPS=30',
                        '-NoVSync','-nosound','-RenderOffscreen','-unattended','-nosplash',
                        '-abslog='+str((W/(name+'-engine.log')).resolve())],env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
    check(name,n)

def check(name,n):
    raw=W/(name+'.bgra')
    log=(W/(name+'.log')).read_text(errors='replace')
    assert raw.stat().st_size==frame*n,(name,raw.stat().st_size,n*frame)
    assert 'T49 Kordon meshes=55' in log and 'T48 shot=' not in log
    assert all(x not in log for x in ['-T48Detay','-Sinematik','-KuryeCekim','Fatal error','Missing Kordon mesh'])
    if name=='tekrar':
        assert log.count('T47 step ')==10 and log.count('T47 done steps=2156')==1
    else:
        assert 'T49 end frames=300' in log
        s=[line for line in log.splitlines() if 'T49 ride frame=' in line]
        assert len(s)>=22 and all('contact=None penalty=0 health=100.0 target=1' in line for line in s)
        speed=[float(re.search('kmh=([0-9.]+)',v)[1]) for v in s]
        assert min(speed)>23 and max(speed)-min(speed)<2
    return raw

def take():
    rows=replay.plan(False)
    assert len(rows)==2156
    assert rows==[k.rsplit(' ',1)[0] for k in Path('work/t48/tekrar.txt').read_text().splitlines()]
    (W/'tekrar.txt').write_text('\n'.join(rows)+'\n')
    capture('tekrar','-T47Tekrar',1836)
    capture('surus','-T49Surus',300)

def encode():
    guard(1)
    assert not out.exists()
    raw=check('tekrar',1836)
    ride=check('surus',300)
    # Reuse the exact accepted title drawing and per-cut frame shifts of t48.
    m.W=W
    m.titles()
    assert m.sha(W/'etiket.png')==m.sha(Path('work/t48/etiket.png'))
    src=['-f','rawvideo','-pixel_format','bgra','-video_size','1920x1080','-framerate',30]
    codec=['-c:v','libx264','-pix_fmt','yuv420p','-preset','fast','-threads','4','-r',30,'-movflags','+faststart']
    parts=[];offset=0
    for i,a in enumerate(shots,1):
        n=round(a['sure_sn']*30)
        assert a['bitis']<=39.8 or a['baslangic']>=42.4
        lag=timing.get(a['pano_id'],{}).get('oyun_one_kare',0)
        game=R/f'oyun-aralik-{i:02}.mp4'
        left=Path('work/t47')/f'sol{i:02}.mp4'
        m.verify(left,n,936,510)
        shift=['-vf',f'trim=end_frame={n-1},tpad=stop=1:stop_mode=clone'] if lag else []
        ff(*src,'-skip_initial_bytes',frame*(offset+lag),'-i',raw,*shift,'-frames:v',n,*codec,'-crf',15,game)
        m.verify(game,n)
        part=W/f'yan{i:02}.mp4'
        ff('-f','lavfi','-i',f'color=c=#0D0D0D:s=1920x1080:r=30:d={n/30}','-threads',2,'-i',left,
           '-threads',2,'-i',game,'-loop',1,'-i',W/'etiket.png',
           '-filter_complex','[1:v]pad=936:527:0:(oh-ih)/2:#0D0D0D,setsar=1[L];[2:v]scale=936:527:flags=lanczos,setsar=1[R];[0:v][L]overlay=16:306[a];[a][R]overlay=968:306[b];[b][3:v]overlay=0:0,format=yuv420p[v]',
           '-map','[v]','-frames:v',n,*codec,'-crf',17,part)
        m.verify(part,n)
        parts.append(part)
        offset+=n
        print('cut',i,offset,flush=True)
    assert offset==1836
    full=W/'surus.mp4'
    ff(*src,'-i',ride,'-frames:v',300,*codec,'-crf',15,full)
    m.verify(full,300)
    parts.append(full)
    (W/'liste.txt').write_text(''.join(f"file '{p.name}'\n" for p in parts))
    temp=W/'teslim.mp4'
    ff('-f','concat','-safe',0,'-i',W/'liste.txt','-stream_loop',-1,'-i','Kaynak/Sesler/efekt/kordon_ambiyans.mp3',
       '-filter_complex','[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration=71.2,volume=0.6,afade=t=in:d=0.4,afade=t=out:st=70.2:d=0.95[a]',
       '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',temp)
    audio=m.verify(temp,2136)[1]
    assert audio['codec_name']=='aac' and abs(float(audio['duration'])-71.2)<.03
    both=m.small(temp,'crop=1888:526:16:306,scale=236:66:flags=area',236,66)
    errors=[];start=0
    for i,a in enumerate(shots,1):
        n=round(a['sure_sn']*30)
        ref=m.small(Path('work/t47')/f'sol{i:02}.mp4','pad=936:526:0:8:#0D0D0D,scale=117:66:flags=area',117,66)
        g=m.small(R/f'oyun-aralik-{i:02}.mp4','scale=117:66:flags=area',117,66)
        q=both[start:start+n]
        errors.append([float(np.abs(r-p).mean((1,2,3)).max()) for p,r in [(q[:,:,:117],ref),(q[:,:,119:],g)]])
        start+=n
    assert max(max(x) for x in errors)<6,errors
    end=m.small(temp,'trim=start_frame=1836,scale=160:90:flags=area',160,90)
    assert np.array_equal(end,m.small(full,'scale=160:90:flags=area',160,90))
    assert np.all(np.abs(np.diff(end,axis=0)).mean((1,2,3))>.1)
    temp.replace(out)
    evidence=dict(video=m.sha(out),track=m.sha(W/'tekrar.txt'),frames=2136,split=1836,full=300,
                  panel_errors=errors,source={p.name:m.sha(p) for p in (raw,ride)})
    (W/'montaj.json').write_text(json.dumps(evidence,indent=2)+'\n')
    for p in (raw,ride):p.unlink()
    print('PASS',out,evidence['video'])
if __name__=='__main__':
    if 'encode' not in sys.argv:take()
    encode()
