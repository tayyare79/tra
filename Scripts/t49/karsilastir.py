"""Extract real decoded frames. No camera offsets, retouching or grading here."""
from pathlib import Path
import json,sys,subprocess,re,shutil
from io import BytesIO
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from film import replay,shots,timing,W,R,guard

pairs=((2,130),(3,51),(6,24))
# Keep the exact web cameras. For the material comparison use the
# K03 yellow shutter on both sides, not the displaced 1479 junction.
flat_pairs=((2,130),(2,40),(6,24))
def shot(j,k,version):
    path=Path(f'renders/t{version}/oyun-aralik-{j:02}.mp4')
    b=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','2','-ss',f'{k/30:.8f}',
                               '-i',path,'-frames:v','1','-threads','1','-f','image2pipe','-c:v','png','-'])
    im=Image.open(BytesIO(b)).convert('RGB')
    assert im.size==(1920,1080)
    return im

def page(pairs,labels,file,width):
    gap=16
    h=width*9//16
    fs=round(width*.028)
    title=fs+2*gap
    canvas=Image.new('RGB',(width*2+gap*3,title+(h+gap)*len(pairs)),'#0D0D0D')
    d=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Futura.ttc',fs,index=2)
    for i,label in enumerate(labels):
        x=gap+i*(width+gap)
        d.text((x,title-gap),label,('#FFFFFF','#FF7048')[i],font=font,anchor='ls')
        for row,pair in enumerate(pairs):
            pic=pair[i]
            if pic.size!=(width,h):
                pic=pic.resize((width,h),Image.Resampling.LANCZOS)
            canvas.paste(pic,(x,title+row*(h+gap)))
    canvas.save(R/file,quality=95,subsampling=0)
    assert Image.open(R/file).size==canvas.size

def angle_check():
    src=Path('../tra/Source/Kordon/Private/T49View.inl').read_text().split('Views[][6]=')[1].split('};')[0]
    expected=np.array([list(map(float,s.split(','))) for s in re.findall(r'\{([0-9.,-]+)\}',src)])
    rows=replay.plan(False)
    observed=[]
    for j,k in pairs:
        lag=timing.get(shots[j-1]['pano_id'],{}).get('oyun_one_kare',0)
        idx=sum(round(a['sure_sn']*30)+32 for a in shots[:j-1])+32+k+lag
        observed.append([float(x) for x in rows[idx].split()[:6]])
    assert np.array_equal(expected,observed)
    print('t47 to web camera samples',len(observed))

def contrast(im):
    # Same screen area in all captures. Local intensity spread, not a
    # similarity score. Masks neither foreground nor sky.
    g=np.array(im.convert('L'),dtype='f')
    cells=g[12:-12].reshape(22,48,40,48)
    return dict(luma=round(float(g.mean()),2),local_rms=round(float(cells.std((1,3)).mean()),3),
                black=round(float((g<5).mean()),4),white=round(float((g>250).mean()),4))

def main():
    guard(.2)
    angle_check()
    if 'check' in sys.argv:return
    web='web' in sys.argv
    results=[]
    if not web:
        for j,a in enumerate(shots,1):
            n=round(a['sure_sn']*30)
            rows=[tuple(shot(j,k,v) for v in (48,49)) for k in (0,n//2,n-1)]
            page(rows,(f'T48     /     {j:02}',f'T49     /     {j:02}'),f'pano-{j:02}.jpg',960)
            print('panel',j,flush=True)
    for i,(j,k) in enumerate(pairs if web else flat_pairs,1):
        mac=shot(j,k,49)
        if web:
            other=Image.open(W/f'web-{i:02}.png').convert('RGB')
            assert other.size==mac.size
            page([(mac,other)],('MAC    /    NANITE','CHROME    /    WEBGPU'),f'mac-web-{i:02}.jpg',1920)
        else:
            prev=shot(j,k,48)
            page([(prev,mac)],('T48','T49'),f'duzluk-once-sonra-{i:02}.jpg',1920)
            results.append(dict(shot=j,frame=k,t48=contrast(prev),t49=contrast(mac)))
    shutil.copyfile(Path(__file__).with_name("incele.html"),R/"INCELE.html")
    if web and '--once' in sys.argv:
        # Exact 1:1 pixel crops, before and after, from the same web cameras.
        before=Path(sys.argv[sys.argv.index('--once')+1])
        crops=[]
        for i,x,y in [(1,1280,305),(2,0,0),(2,475,560)]:
            row=[]
            for folder in (before,W):
                im=Image.open(folder/f'web-{i:02}.png').convert('RGB')
                assert im.size==(1920,1080)
                row.append(im.crop((x,y,x+640,y+360)))
            crops.append(row)
        page(crops,('WEB    /    ÖNCE','WEB    /    R1'),'web-yakin.jpg',640)
    if results:
        (W/'kontrast.json').write_text(json.dumps(results,indent=2)+'\n')
        print(results)
if __name__=='__main__': main()
