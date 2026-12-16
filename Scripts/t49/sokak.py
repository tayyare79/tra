"""Separate side and detail views in the normal world using the t47 camera hook."""
import json, os, subprocess, shutil
from PIL import Image
from film import m, W, R, guard, frame

# cm, yaw, pitch, horizontal FOV. Neither meshes nor lighting follow this list.
views={
    'kiyi00':(-3940,3330,280,36,20,94),
    'kiyi19':(-3850,4950,270,53,14,94),
    'kiyi08':(-3720,-14600,285,-57,19,90),
    'kose':(-1060,-41680,260,-139,25,90),
    'otel':(870,-41030,240,151,28,91),
    'cam':(1530,-41740,265,-158,23,78),
    'iskele':(2230,-12910,207,-10,4,68),
    'kiyi':(4180,-45730,220,-91,-12,87),
    'pasaport':(3030,-48930,250,66,-7,90),
}

def capture(views,folder):
    guard(.6)
    track=W/'tekrar.txt'
    raw=W/'tekrar.bgra'
    assert not raw.exists()
    original=track.read_bytes()
    rows=[' '.join(map(str,(*v,int(i==0),int(i==41)))) for v in views.values() for i in range(42)]
    folder.mkdir(exist_ok=True)
    (folder/'kamera.json').write_text(json.dumps(views,indent=1))
    logfile=folder/'oyun.log'
    env=os.environ.copy()
    env.pop('GORUNUR',None)
    try:
        track.write_text('\n'.join(rows)+'\n')
        with logfile.open('w') as log:
            subprocess.run(['zsh','Scripts/run.sh','/Game/Maps/Kordon','-game','-metal','-windowed',
                            '-ResX=1920','-ResY=1080','-ForceRes','-T47Tekrar','-UseFixedTimeStep','-FPS=30',
                            '-NoVSync','-nosound','-RenderOffscreen','-unattended','-nosplash',
                            '-abslog='+str((folder/'ue.log').resolve())],env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
    finally:
        track.write_bytes(original)
    log=logfile.read_text(errors='replace')
    assert f'T47 done steps={len(rows)}' in log and 'T49 Kordon meshes=55' in log
    assert 'T48 shot=' not in log and 'Missing Kordon mesh' not in log
    assert raw.stat().st_size==len(views)*frame
    archive=folder/'kanit.mp4'
    m.ff('-f','rawvideo','-pixel_format','bgra','-video_size','1920x1080','-framerate',30,'-i',raw,
         '-c:v','libx264','-threads',3,'-pix_fmt','yuv420p','-crf',12,archive)
    m.verify(archive,len(views))
    with raw.open('rb') as f:
        for name in views:
            im=Image.frombytes('RGB',(1920,1080),f.read(frame),'raw','BGRX')
            im.save(folder/(name+'.jpg'),quality=96,subsampling=0)
    raw.unlink()

if __name__=='__main__':
    from kuzey import north_views
    folder=W/'sokak'
    capture({**views,**north_views},folder)
    for i,key in enumerate(('kiyi00','kiyi19','kiyi08','kose'),1):
        shutil.copyfile(folder/(key+'.jpg'),R/f'arka-sokak-{i:02}.jpg')
    for key in ('otel','cam','iskele','kiyi','pasaport'):
        shutil.copyfile(folder/(key+'.jpg'),R/f'detay-{key}.jpg')
    for key in north_views:
        shutil.copyfile(folder/(key+'.jpg'),R/(key+'.jpg'))
