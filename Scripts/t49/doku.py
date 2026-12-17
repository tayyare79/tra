"""One-metre coordinates, no photographic gameplay or replay inputs.
Source zips stay in work. Keep DX normal convention and linear ORM channels.
"""
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import hashlib
import shutil
import subprocess
import numpy as np
from PIL import Image

W = Path('work/t49')
raw = W / 'cc0'
# name, source, surface repeat (m), roughness interval, normal strength, metal
sets = [
    ('Siva', 'Plaster007', 2.0, (.57,.88), .82, 0),
    ('Boya', 'PaintedPlaster012', 2.0, (.45,.76), .58, 0),
    ('Tas', 'large_sandstone_blocks', 3., (.54,.91), 1.05, 0),
    ('Mermer', 'Marble012', 2., (.17,.43), .55, 0),
    ('Beton', 'brushed_concrete', 2., (.54,.87), 1., 0),
    ('Cam', 'SurfaceImperfections017', .4, (.08,.12), .10, .70),
    ('Metal', 'Metal032', 1., (.21,.48), .48, .69),
    ('Ahsap', 'Wood048', .8, (.36,.68), .94, 0),
]

def guard(extra=0):
    if shutil.disk_usage('.').free < (30+extra)*1024**3:
        raise SystemExit('Disk yetersiz')

def get(path,url):
    guard(1)
    if not path.exists():
        tmp=path.with_suffix('.part')
        subprocess.run(['curl','-fsSL','--max-time','100','--retry','2',url,'-o',str(tmp)],check=True)
        tmp.rename(path)
    return path

def read(src):
    if src[0].islower():
        for key in ('diff','nor_dx','rough','ao'):
            file=get(raw/f'{src}_{key}.jpg',f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/{src}/{src}_{key}_1k.jpg')
            yield Image.open(file)
    else:
        file=get(raw/f'{src}.zip',f'https://ambientcg.com/get?file={src}_1K-JPG.zip')
        with ZipFile(file) as archive:
            for key in ('Color','NormalDX','Roughness','AmbientOcclusion','Displacement'):
                k=next((k for k in archive.namelist() if k.endswith('_'+key+'.jpg')),None)
                yield Image.open(BytesIO(archive.read(k))) if k else None

def f(image,mode='L'):
    return np.asarray(image.convert(mode),np.float32)/255

def save(name,arr):
    im=Image.fromarray(np.uint8(np.clip(arr*255+.5,0,255)))
    im.save(W/'mac'/(name+'.png'))

def prepare():
    raw.mkdir(exist_ok=True,parents=True)
    (W/'mac').mkdir(exist_ok=True)
    for name,src,scale,rough,strength,metal in sets:
        color,n,r,ao,*disp=read(src)
        albedo=f(color,'RGB')
        # Preserve value variations and some of the material hue under the paint.
        lum=albedo.mean(2,keepdims=True)
        detail=(lum*.68+albedo*.32)/max(.05,float(lum.mean()))
        detail=1+(detail-1)*(.105 if name=='Cam' else .86)
        save(name+'_D',np.power(np.clip(detail, .42,1.46)*.66, 1/2.2))
        normal=f(n,'RGB')*2-1
        normal[:,:,:2]*=strength
        normal/=np.maximum(.001,np.linalg.norm(normal,axis=2,keepdims=True))
        save(name+'_N',normal*.5+.5)
        rr=f(r)
        lo,hi=np.percentile(rr,[1,99])
        rr=rough[0]+(rough[1]-rough[0])*np.clip((rr-lo)/max(.04,hi-lo),0,1)
        if ao:
            occ=f(ao)
        else:
            # The smooth sets ship height instead of AO. Bake cavity visibility
            # against 8 directions at 3 radii using the actual displacement.
            h=f(disp[0])
            horizon=[]
            for dx,dy in ((1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)):
                horizon.append(np.maximum.reduce([(np.roll(h,(dy*s,dx*s),(0,1))-h)/s for s in (1,3,9)]))
            occ=1-np.clip(np.mean(np.maximum(horizon,0),0)*strength*1.55,0,.5)
        save(name+'_ORM',np.stack([occ,rr,np.full_like(rr,metal)],2))
        print(name,src,scale,round(float(occ.mean()),4),flush=True)
    paths=sorted(p for p in raw.iterdir() if p.stem in [b[1] for b in sets] or any(p.stem.startswith(b[1]+'_') for b in sets))
    (W/'cc0.sha256').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n' for p in paths))

if __name__=='__main__':
    prepare()
