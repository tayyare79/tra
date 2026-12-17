"""Test the built wall geometry independently of the T42 collision sweeps."""
import json
from pathlib import Path
import numpy as np
from yerlesim import faces, layout, north, rows, W

# Centimetres, yaw, pitch and horizontal FOV in degrees.
north_views={
    'kuzey-mac-01':(-1310,6475,1310,94,-21,81),
    'kuzey-mac-02':(-1550,5870,1660,145,-23,79),
    'kuzey-mac-03':(365,10030,1760,179,-8,102),
    'kuzey-mac-04':(-3160,6470,441,-144,4,93),
    'kuzey-mac-05':(-1680,7700,1650,133,-15,94),
    'kuzey-mac-06':(-460,6200,1460,126,-18,70),
}

def axis(a,b):
    u=b-a
    length=np.linalg.norm(u)
    u/=length
    return length,np.array([u,[-u[1],u[0]]]).T

def footprints():
    edges=rows('GenisVeri','Cephe')
    for first,count,h,*_ in rows('GenisVeri','Yapi').astype(int):
        if any(first<=i<first+count for i in north):
            for i in range(first,first+count):
                b,a=edges[i,:4].reshape(2,2)
                yield i,a,b,h

def boxes(boxes):
    checked=0
    for i,a,b,h in footprints():
        length,rot=axis(b,a)
        yaw=np.degrees(np.arctan2(*rot[::-1,0]))
        center=(a+b)*.5
        expected=[*center,h*.5,length*.5+2,9,h*.5,yaw]
        found=[r for r in boxes if r['etiket']=='Bina' and abs(float(r['cx'])-center[0])<.02
               and abs(float(r['cy'])-center[1])<.02]
        assert len(found)==1,(i,found)
        values=[float(found[0][k]) for k in ('cx','cy','cz','rx','ry','rz','aci')]
        assert np.allclose(values,expected,rtol=0,atol=.02),(i,values,expected)
        checked+=1
    assert checked==27

def cast(triangles,samples):
    """Maximum outward depth for each ray normal to a facade, in metres."""
    a,b,c=triangles.transpose(1,0,2)
    u,v=b-a,c-a
    det=u[:,0]*v[:,2]-u[:,2]*v[:,0]
    valid=np.abs(det)>1e-9
    x,z=triangles[:,:,0],triangles[:,:,2]
    x0,x1,z0,z1=x.min(1),x.max(1),z.min(1),z.max(1)
    for X,Z in samples:
        k=np.where(valid&(x0<=X)&(X<=x1)&(z0<=Z)&(Z<=z1))[0]
        dx,dz=X-a[k,0],Z-a[k,2]
        s=(dx*v[k,2]-dz*v[k,0])/det[k]
        t=(dz*u[k,0]-dx*u[k,2])/det[k]
        depths=a[k,1]+s*u[k,1]+t*v[k,1]
        inside=(s>=-1e-5)&(t>=-1e-5)&(s+t<=1.00001)
        if not inside.any():
            yield -np.inf,-1
        else:
            j=np.argmax(np.where(inside,depths,-np.inf))
            yield depths[j],k[j]

def pane_centers(part,length):
    # Seven storeys, two bays per storey, four panes per bay. Test glass,
    # not the proud mullions or the continuous blue spandrel below each row.
    f=faces['N03']
    samples=[]
    for level in np.cumsum([f.ground]+f.levels[:-1]):
        for l,r in ((.29,4.74),(5.42,f.width-.30)):
            for i in range(4):
                samples.append(((l+(i+.5)*(r-l)/4)*length/f.width,(level+1.82)*part['h']/f.height))
    return samples

def glazing(rec,walls,web,mac):
    part=rec['parts'][0]
    a,b=np.array(part['a']),np.array(part['b'])
    length,rot=axis(a,b)
    samples=pane_centers(part,length)
    def local(data):
        q=data.astype('f8')
        q[:,:,:2]=(q[:,:,:2]+np.array(rec['origin'][:2])-a)@rot
        return q
    tri=local(mac['p'])[:,[[0,1,2],[0,2,3]]].reshape(-1,3,3)
    hits=list(cast(tri,samples))
    assert all(j>=0 and mac['c'][j//2,3]==5 for d,j in hits),hits
    md=np.array([d for d,j in hits])
    wd=np.array([d for d,j in cast(local(web),samples)])
    assert np.isfinite(wd).all() and wd.min()>=-.201
    # Only geometry within this facade's relief can be a competing panel.
    # Trees, neighbouring blocks and people are outside this check.
    nearby=walls[(walls[:,:,1].min(1)<.30)&(walls[:,:,1].max(1)>-1.95)].copy()
    nearby[:,:,2]-=rec['origin'][2]
    old=np.array([d for d,j in cast(nearby,samples)])
    return dict(samples=len(samples),mac_glass=int((md>old+.001).sum()),
                web_clear=int((wd>old+.001).sum()),mac_cm=np.round([md.min()*100,md.max()*100],2).tolist(),
                web_cm=np.round([wd.min()*100,wd.max()*100],2).tolist())

def upper_panes(count):
    part=next(r for r in json.loads((W/'plan.json').read_text()) if r['name']=='N03')['parts'][0]
    a,b=np.array(part['a']),np.array(part['b'])
    length,rot=axis(a,b)
    return np.array([[*(a+rot[:,0]*x-rot[:,1]*.028),z+.14]
                     for x,z in pane_centers(part,length)[-count:]])

def project(points,view,offset=0):
    cx,cy,cz,yaw,pitch,fov=view
    yaw,pitch,fov=np.radians([yaw,pitch,fov])
    c,s=np.cos(yaw),np.sin(yaw)
    cp,sp=np.cos(pitch),np.sin(pitch)
    camera=np.array([[-s,c,0],[-c*sp,-s*sp,cp],[c*cp,s*cp,sp]])
    r,u,d=camera@(points-np.array([cx+offset,cy,cz])/100).T
    assert (d>0).all()
    return np.rint([960,540]+np.stack([r,-u],1)*960/(d[:,None]*np.tan(fov/2))).astype(int)

def check_interval(file,views):
    """Track two clear rows as the t47 camera turns through frame 130."""
    import cv2
    cv2.setNumThreads(2)
    cap=cv2.VideoCapture(str(file))
    result=[]
    points=upper_panes(16)
    try:
        for i in range(141):
            ok,bgr=cap.read()
            assert ok
            if i<111:continue
            delta=[]
            for x,y in project(points,views[i]):
                area=bgr[y-3:y+4,x-3:x+4].astype('i2')
                assert area.shape==(7,7,3)
                delta.append(np.median(area[:,:,0]-area[:,:,2]))
            result.append(dict(frame=i,blue=int((np.array(delta)>0).sum()),samples=len(delta),
                               min_blue_minus_red=int(min(delta))))
    finally:
        cap.release()
    (W/'kuzey-hareket.json').write_text(json.dumps(result,indent=1)+'\n')
    assert len(result)==30 and all(v['blue']==16 for v in result)

def check_photos(folder,shots):
    """Check 32 unobstructed pane centres in the upper four rows of N03.

    The lower rows are partly hidden by a tree or outside the close shot.
    Use a 25 px square per pane, projected from the same 3D samples as the
    geometry test. A cream wall reverses the blue / red channel difference.
    """
    from PIL import Image
    # Four further panes near the bottom right have a greyer source tint.
    # Compare their stability without imposing the colour of the top rows.
    points=upper_panes(56)[np.r_[14:16,22:24,24:56]]
    result=[]
    colours={}
    for file,offset in shots:
        with Image.open(file) as im:
            assert im.size==(1920,1080)
            pixels=np.asarray(im)[:,:,:3].astype('i2')
        patches=[]
        for col,row in project(points,north_views['kuzey-mac-01'],offset):
            area=pixels[row-12:row+13,col-12:col+13]
            assert area.shape==(25,25,3)
            patches.append(area)
        rgb=np.array(patches)
        if file.name.startswith('web-'):
            colours[offset]=np.median(rgb,axis=(1,2)).astype(int)
        delta=rgb[4:,:,:,2]-rgb[4:,:,:,0]
        result.append(dict(file=file.name,offset_cm=offset,samples=len(delta),
                           blue=int((np.median(delta,axis=(1,2))>0).sum()),
                           warm_pixels=int((delta<-10).sum()),pixels=delta.size))
    (folder/'kuzey-kare.json').write_text(json.dumps(result,indent=2)+'\n')
    assert sorted(colours)==[-12,-4,0,4,12]
    spread=np.ptp(np.array(list(colours.values())),axis=0)
    stability=dict(x_cm=sorted(colours),samples_per_frame=len(points),patch_px=25,
                   median_rgb=[colours[k].tolist() for k in sorted(colours)],
                   max_change_lower=int(spread[:4].max()),max_change_upper=int(spread[4:].max()))
    (folder/'kuzey-kayma.json').write_text(json.dumps(stability,indent=1)+'\n')
    print('N03',result)
    assert all(row['blue']==32 and row['warm_pixels']<row['pixels']*.01 for row in result)

def audit(plan,scene=Path('Saved/T42/Procedural.bin')):
    built=np.fromfile(scene,dtype='<f4').reshape(-1,3,3)*.01
    boundary=list(footprints())
    points=np.array([a for _,a,_,_ in boundary])*.01
    # Broad phase over the surveyed blocks, including triangles that cross
    # the boundary with their centres outside it.
    low,high=points.min(0)-1,points.max(0)+1
    keep=(built[:,:,:2].max(1)>=low)&(built[:,:,:2].min(1)<=high)
    built=built[keep.all(1)]
    report=dict(old_faces=[],sides=0,backs=[])
    for i,a,b,h in boundary:
        a,b=a*.01,b*.01
        length,rot=axis(a,b)
        walls=built.astype('f8')
        walls[:,:,:2]=(walls[:,:,:2]-a)@rot
        x,y,z=walls.transpose(2,0,1)
        panel=(np.abs(y).max(1)<.005)&(x.mean(1)>0)&(x.mean(1)<length)&(np.ptp(z,axis=1)>.5)
        if i not in north:
            assert panel.sum()==2,(i,panel.sum())
            report['sides']+=1
            continue
        name=north[i]
        if panel.any():report['old_faces'].append(name)
        rec=next(r for r in plan if r['name']==name)
        web=np.fromfile(Path('Saved/T42')/('Web_SM_'+name+'.bin'),dtype='<f4').reshape(-1,3,3)*.01
        mac=np.fromfile(W/'mac'/(name+'.mesh'),dtype=layout)
        lining=mac['p'][:-rec['parts'][0]['count']]
        for p in (lining,web):
            pts=(p[:,:,:2]+np.array(rec['origin'][:2])-a)@rot
            back=np.all(np.abs(pts[:,:,1]+1.95)<.002,axis=1)
            assert back.any() and np.ptp(p[back,:,2])>h*.01-.25,(name,'back')
            jambs=pts[np.ptp(p[:,:,2],axis=1)>h*.01-.25]
            for end in (0,length):
                assert np.any((np.hypot(jambs[:,:,0]-end,jambs[:,:,1])<.002).any(1)
                              &(jambs[:,:,1].min(1)<-.5)),(name,end)
        report['backs'].append(name)
        if name=='N03':
            report['grid']=glazing(rec,walls,web,mac)
    return report

def check(plan):
    result=audit(plan)
    print(json.dumps(result,ensure_ascii=False))
    assert not result['old_faces'] and len(result['backs'])==8 and result['sides']==19
    grid=result['grid']
    assert grid['samples']==grid['mac_glass']==grid['web_clear']==56
    (W/'kuzey.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':
    check(json.loads((W/'plan.json').read_text()))
