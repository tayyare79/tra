"""Project fitted elevations into a padded, mipmapped two-texture atlas.
Keep coarse depth changes and cap the gaps around each projecting ledge.
"""
import ctypes as ct
import json,sys,subprocess
import numpy as np
import cv2
from PIL import Image
from doku import W,guard,sets
from yerlesim import layout,triangles,faces,place,side_tone
cv2.setNumThreads(2)
out=W/'web'
out.mkdir(exist_ok=True)
subprocess.run(['clang++','-std=c++17','-O3','-dynamiclib',__file__.replace('atlas.py','proj.cpp'),'-o',W/'proj.dylib'],check=True)
bake=ct.CDLL(str((W/'proj.dylib').resolve())).bake
bake.argtypes=[ct.c_void_p,ct.c_int,ct.c_int,ct.c_int,ct.c_float,ct.c_float]+[ct.c_void_p]*3
bake.restype=None
# 70 elevations, including the additional houses on K16c and S01.
sx,sy=2048,1024
pad=6
def tile_rect(idx):
    # The first 27 elevations belong to Kiyi00..19. The two empty
    # cells at the end are reserved for white, vertex-tinted returns.
    if idx<27:
        return idx%9*224,idx//9*196,224,196
    k=idx-27
    return k%15*136,588+k//15*144,136,144
diff=np.full((sy,sx,3),255,np.uint8)
masks=np.full_like(diff,[128,128,186])
plain=np.array([.995,.993],np.float32)
def texture(name):
    return np.asarray(Image.open(W/'mac'/(name+'.png')).resize((256,256),Image.Resampling.LANCZOS),np.float32)/255
tex=[(size,texture(n+'_D'),texture(n+'_N'),texture(n+'_ORM')) for n,_,size,*_ in sets]
def project(data,width,height,idx,shop):
    x,y,tw,th=tile_rect(idx)
    w,h=tw-2*pad,th-2*pad
    W0,H0=3*w,3*h
    z=np.full((H0,W0),-2.,np.float32)
    pixels=np.full((H0,W0,4),[143,141,135,4],np.uint8)
    n=np.zeros((H0,W0,2),np.float32)
    bake(data.ctypes.data,len(data),W0,H0,width,height,z.ctypes.data,pixels.ctypes.data,n.ctypes.data)
    X,Y=np.meshgrid((np.arange(W0)+.5)*width/W0,(np.arange(H0)+.5)*height/H0)
    rgb=pixels[:,:,:3].astype('f')/255
    rough=np.zeros_like(z)
    for mat,(size,albedo,normal,orm) in enumerate(tex):
        use=pixels[:,:,3]==mat
        uv=(np.floor((Y[use]-height)*256/size).astype(int)%256,np.floor(X[use]*256/size).astype(int)%256)
        ao=orm[uv][:,0]
        rgb[use]*=albedo[uv]*1.21*(.38+.62*ao[:,None])
        n[use]+=(normal[uv][:,:2]*2-1)*.83
        rough[use]=orm[uv][:,1]
    # A sky gradient on the actual glass texels only. Preserve the
    # original ink and mullion colours even through the storefronts.
    glass=pixels[:,:,3]==5
    sky=(1-Y[glass]/height)[:,None]
    rgb[glass]=rgb[glass]*(.80+.18*sky)+sky**1.5*np.array([.07,.13,.20])
    # Bake the horizon at horizontal and vertical steps, preserving deep
    # reveals as occlusion even on platforms without distance fields.
    blur=cv2.GaussianBlur(z,(9,9),1.65)
    horizon=cv2.dilate(blur,np.ones((15,15),'uint8'))
    rgb*=1-.31*np.clip(horizon-blur,0,1)[:,:,None]
    dy,dx=np.gradient(blur)
    n-=np.stack([dx*W0/width,dy*H0/height],2)*.36
    n/=np.maximum(1.03,np.linalg.norm(n,axis=2,keepdims=True))
    assert y+th<=sy and x+tw<=sx
    # Ground and upper floors already meet on the same geometric seam.
    # Give near signs and shutters at least 32% of a tile's vertical samples.
    split=round(H0*(1-shop))
    seam=round(h*(1-max(.32,shop))) if idx<27 else round(h*(1-shop))
    assert 0<split<H0 and 0<seam<h
    for im,src in [(diff,rgb),(masks,np.dstack((.5+.5*n,rough)))]:
        tile=np.vstack([cv2.resize(src[:split],(w,seam),interpolation=cv2.INTER_AREA),
                        cv2.resize(src[split:],(w,h-seam),interpolation=cv2.INTER_AREA)])
        if im is diff:
            tile+=.32*(tile-cv2.GaussianBlur(tile,(3,3),.75))
        im[y:y+th,x:x+tw]=np.pad(np.uint8(np.clip(tile*255+.5,0,255)),((pad,pad),(pad,pad),(0,0)),mode='edge')
    return z,np.array([x+pad+.5,y+pad+.5]),w,h,seam
def relief(data,part,idx):
    origin=np.array(part['a'])
    d=np.array(part['b'])-origin
    width=np.linalg.norm(d)
    height=part['h']
    u=d/width
    axis=np.array([u,[-u[1],u[0]]])
    p=data['p']
    p[:,:,:2]=(p[:,:,:2]-origin)@axis.T
    key=part['code'].split('.')[0]
    f=faces[key]
    shop=f.ground/f.height
    depth,corner,w,h,seam=project(data,width,height,idx,shop)
    # Simplify onto architectural rather than uniform subdivisions. Use
    # robust depth per bay. Reconstruct returns where adjacent depths differ.
    z=[0.,f.ground]
    for a in f.levels:
        z.extend([z[-1]+.21,z[-1]+min(1.1,a*.5),z[-1]+a])
    z=np.unique(np.clip(np.array(z)*height/f.height,0,height))
    if z[-1]<height-.001:z=np.append(z,height)
    xs=np.linspace(0,width,min(7,max(3,round(width/2.45)))+1)
    ys=np.zeros((len(z)-1,len(xs)-1))
    for i,(l,r) in enumerate(zip(xs,xs[1:])):
        for j,(a,b) in enumerate(zip(z,z[1:])):
            t,bottom=round((1-b/height)*len(depth)),round((1-a/height)*len(depth))
            seg=depth[t:max(t+1,bottom),round(l/width*depth.shape[1]):round(r/width*depth.shape[1])]
            value=np.percentile(seg,79) if seg.size else 0
            ys[j,i]=np.clip(round(value*10)*.1,-.20,.09 if j==0 else 1.75)
    quad=[]
    def emit(a,b,c,d):quad.append([a,b,c,d])
    for j,(a,b) in enumerate(zip(z,z[1:])):
        for i,(l,r) in enumerate(zip(xs,xs[1:])):
            d=ys[j,i]
            emit((r,d,a),(l,d,a),(l,d,b),(r,d,b))
            for side,x,other in [(-1,l,ys[j,i-1] if i else -.3),(1,r,ys[j,i+1] if i+1<ys.shape[1] else -.3)]:
                if d<=other: continue
                v=[(x,d,a),(x,other,a),(x,other,b),(x,d,b)]
                quad.append(v if side<0 else v[::-1])
            for side,y,other in [(-1,a,ys[j-1,i] if j else -.3),(1,b,ys[j+1,i] if j+1<len(ys) else -.3)]:
                if d<=other: continue
                v=[(l,other,y),(r,other,y),(r,d,y),(l,d,y)]
                quad.append(v if side>0 else v[::-1])
    result=np.empty(len(quad),dtype=layout)
    result['p']=quad
    result['c']=[255,255,255,0]
    uv=result['p'][:,:,[0,2]].copy()
    uv[:,:,0]*=(w-1)/width
    uv[:,:,1]=np.interp(uv[:,:,1],[0,shop*height,height],[h-1,seam-.5,0])
    uv[:]=(uv+corner)/[sx,sy]
    place(result,origin,origin+u)
    return result,uv
def simplify(t,cafe):
    p=t['p']
    n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    area=np.linalg.norm(n,axis=1)
    # Keep boundary faces, window panes and sills. Cull small underside
    # fasteners and back-facing hardware, never the roof or the plinth.
    keep=(area>(.24 if cafe else .31)) | ((area>.102)&(n[:,2]>0))
    if cafe:keep|=(np.ptp(p[:,:,2],axis=1)>2.1)&(area>.12)
    return t[keep]
def main():
    guard(1)
    records=json.loads((W/'plan.json').read_text())
    idx=0
    stats={}
    for r in records:
        name=r['name']
        t=np.fromfile(W/'mac'/(name+'.mesh'),dtype=layout)
        start=len(t)-sum(a['count'] for a in r['parts'])
        # The eight independent returns are already minimal. Keep even
        # the triangular soffits at the ends of the tapered northern lot.
        shell=t[:start] if name in side_tone else simplify(t[:start],name.startswith('Kafe'))
        geometry=[shell];uvs=[np.tile(plain,(len(shell),4,1))]
        for part in r['parts']:
            assert (idx<27)==name.startswith('Kiyi')
            old=t[start:start+part['count']].copy()
            start+=len(old)
            old['p'][:,:,:2]+=np.array(r['origin'][:2])
            draw,uv=relief(old,part,idx)
            draw['p'][:,:,:2]-=np.array(r['origin'][:2])
            geometry.append(draw);uvs.append(uv)
            idx+=1
        geom=np.concatenate(geometry)
        uv=np.concatenate(uvs).astype('<f4')
        assert len(geom)==len(uv) and np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
        geom.tofile(out/(name+'.mesh'));uv.tofile(out/(name+'.uv'))
        stats[name]=triangles(geom)
        print(name,stats[name],flush=True)
    assert idx==70
    Image.fromarray(diff).save(out/'Atlas_D.png')
    Image.fromarray(cv2.resize(masks,(sx//2,sy//2),interpolation=cv2.INTER_AREA)).save(out/'Atlas_ORM.png')
    (out/'list.txt').write_text((W/'mac/list.txt').read_text())
    (out/'triangles.json').write_text(json.dumps(stats,indent=2))
    print(idx,'tiles',sum(stats.values()),'triangles')
if __name__=='__main__': main()
