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
src=['-f','rawvideo','-pixel_format','bgra','-video_size','1920x1080','-framerate',30]
codec=['-c:v','libx264','-pix_fmt','yuv420p','-preset','fast','-threads','4','-r',30,'-movflags','+faststart']
full=W/'surus.mp4'
receipt=W/'surus-kayit.json'
tracks=W/'iz-kayit.json'

def batches(rows):
    # Both passes advance the entire simulation, including all warm-up frames.
    # Only change which screenshots get written. Peak raw storage is 999 frames.
    cut=0
    groups=[[],[]]
    for row in rows:
        prefix,reset,save=row.rsplit(' ',2)
        cut+=int(reset)
        for i,group in enumerate(groups):
            group.append(f'{prefix} {reset} '+(save if i==int(cut>7) else '0'))
    assert cut==10
    assert [sum(r.endswith(' 1') for r in g) for g in groups]==[999,837]
    assert [row for group in groups for row in group if row.endswith(' 1')]==[row for row in rows if row.endswith(' 1')]
    return groups

def group_clips(raw,first,last):
    result={}
    offset=0
    for i in range(first,last+1):
        a=shots[i-1]
        n=round(a['sure_sn']*30)
        lag=timing.get(a['pano_id'],{}).get('oyun_one_kare',0)
        game=R/f'oyun-aralik-{i:02}.mp4'
        shift=['-vf',f'trim=end_frame={n-1},tpad=stop=1:stop_mode=clone'] if lag else []
        ff(*src,'-skip_initial_bytes',frame*(offset+lag),'-i',raw,*shift,'-frames:v',n,*codec,'-crf',15,game)
        m.verify(game,n)
        result[game.name]=m.sha(game)
        offset+=n
    assert offset*frame==raw.stat().st_size
    return result

def capture(name,mode,n,*options):
    guard(n*frame/(1024**3)+1.1)
    raw=W/(name+'.bgra')
    assert not raw.exists() and ('--replace' in sys.argv or not out.exists())
    env=os.environ.copy()
    env.pop('GORUNUR',None)
    with (W/(name+'.log')).open('w') as log:
        subprocess.run(['zsh','Scripts/run.sh','/Game/Maps/Kordon','-game','-metal','-windowed',
                        '-ResX=1920','-ResY=1080','-ForceRes',mode,*options,'-UseFixedTimeStep','-FPS=30',
                        '-NoVSync','-nosound','-RenderOffscreen','-unattended','-nosplash',
                        '-abslog='+str((W/(name+'-engine.log')).resolve())],env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
    return check(name,n)

def check(name,n):
    raw=W/(name+'.bgra')
    log=(W/(name+'.log')).read_text(errors='replace')
    assert raw.exists(),f'No capture. See {name}.log'
    assert raw.stat().st_size==frame*n,(name,raw.stat().st_size,n*frame)
    assert 'T49 Kordon meshes=55' in log and 'T48 shot=' not in log
    assert all(x not in log for x in ['-T48Detay','-Sinematik','-KuryeCekim','Fatal error','Missing Kordon mesh'])
    if name=='tekrar':
        assert log.count('T47 step ')==10 and log.count('T47 done steps=2156')==1
    else:
        assert 'T49 end frames=300' in log and '-T38Aksam' in log and 'F4 gun saat=1' in log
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
    if '--reuse-ride' in sys.argv:
        prior=json.loads(receipt.read_text())
        assert prior['video']==m.sha(full) and prior['log']==m.sha(W/'surus.log')
        assert 'F4 gun saat=1' in (W/'surus.log').read_text(errors='replace')
        m.verify(full,300)
    else:
        # Verify the smaller clip first. The two raw takes never share disk space.
        ride=capture('surus','-T49Surus',300,'-T38Aksam')
        ff(*src,'-i',ride,'-frames:v',300,*codec,'-crf',15,full)
        m.verify(full,300)
        frames=m.small(full,'scale=160:90:flags=area',160,90)
        assert np.all(np.abs(np.diff(frames,axis=0)).mean((1,2,3))>.1)
        receipt.write_text(json.dumps(dict(raw=m.sha(ride),video=m.sha(full),log=m.sha(W/'surus.log'))))
        ride.unlink()
    track=W/'tekrar.txt'
    original=track.read_bytes()
    record=dict(track=m.sha(track),ride=m.sha(full),source={},clips={})
    try:
        for group,(first,last) in zip(batches(rows),[(1,7),(8,10)]):
            track.write_text('\n'.join(group)+'\n')
            n=sum(row.endswith(' 1') for row in group)
            raw=capture('tekrar','-T47Tekrar',n)
            stem=f'tekrar-{first:02}-{last:02}'
            (W/(stem+'.log')).write_bytes((W/'tekrar.log').read_bytes())
            record['clips'].update(group_clips(raw,first,last))
            record['source'][stem+'.bgra']=m.sha(raw)
            raw.unlink()
            print('verified',stem,n,flush=True)
    finally:
        track.write_bytes(original)
    tracks.write_text(json.dumps(record,indent=2)+'\n')

def encode():
    guard(1)
    assert '--replace' in sys.argv or not out.exists()
    record=json.loads(tracks.read_text())
    assert record['track']==m.sha(W/'tekrar.txt') and record['ride']==m.sha(full)
    assert len(record['clips'])==10
    ride=json.loads(receipt.read_text())
    assert ride['video']==m.sha(full) and ride['log']==m.sha(W/'surus.log')
    # Reuse the exact accepted title drawing and per-cut frame shifts of t48.
    m.W=W
    m.titles()
    assert m.sha(W/'etiket.png')==m.sha(Path('work/t48/etiket.png'))
    parts=[];offset=0
    for i,a in enumerate(shots,1):
        n=round(a['sure_sn']*30)
        assert a['bitis']<=39.8 or a['baslangic']>=42.4
        game=R/f'oyun-aralik-{i:02}.mp4'
        assert m.sha(game)==record['clips'][game.name]
        left=Path('work/t47')/f'sol{i:02}.mp4'
        m.verify(left,n,936,510)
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
                  ride_lighting='T38Aksam',panel_errors=errors,source={**record['source'],'surus.bgra':ride['raw']})
    (W/'montaj.json').write_text(json.dumps(evidence,indent=2)+'\n')
    print('PASS',out,evidence['video'])
if __name__=='__main__':
    if 'encode' not in sys.argv:take()
    encode()
