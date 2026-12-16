"""Compile fixed parcels in metres. No camera cuts or source imagery are inputs."""
import re, sys, json, math
from pathlib import Path
import numpy as np
from doku import W,guard
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'t48'))
from olcu import faces
from yuzey import layout, finish
from uret import draw, square, triangles, small_details, returns, jetty, glazing
from atolye import start, buf, box, along, quad, bar, glass, metal, old, ivory, iron
from sanat import cafe
D=Path('Source/Kordon/Private')

def rows(file,name):
    src=(D/(file+'.inl')).read_text().split(' '+name+'[')[1].split('};')[0]
    return np.array([list(map(float,re.findall(r'-?\d+(?:\.\d+)?',row))) for row in re.findall(r'\{([^{}]+)\}',src)])

# start, first exposed edge, facades from north to south, street return.
waterfront=[
 (0,2,'K03 K04',{1:'K04Y'}),(4,4,'K08',{}),(9,11,'K09a',{}),(13,13,'K07',{}),
 (17,20,'K09b',{}),(21,24,'K10',{}),(25,25,'K15b',{}),(28,31,'K15c',{}),
 (33,35,'K16a',{}),(37,39,'K16b',{}),(41,43,'K16c',{}),
 (45,47,'K16c.1',{}),(49,51,'K16c.2',{}),(53,55,'S01.1',{}),(57,59,'S01.2',{}),
 (61,63,'K06',{61:'K06Y'}),(65,65,'K12 K13 K14 K15a',{}),
 (70,70,'K11',{}),(74,75,'K11Y',{}),(77,80,'K01 K02',{})]
# Both the collision and streaming tables use the same original cut points.
south=['S01 S02','S03 S04 S05 S06 S07 MU','S08 S09 S10 S11','S12',
       'C01 C02 C03','C04 C06','C07 C08','P01 P02 P03 P04 P05','P06 P07','P08','P09']
north={613:'N01',421:'N02',417:'N03',414:'N04',411:'N05',406:'N06',151:'N07',420:'K00'}
# Exposed concrete, pale plaster and warm render from the T48 elevations.
# Adjacent fronts on one footprint must agree on the remaining sides.
side_tone={'N01':0xB4B6B8,'N02':0x7A7D80,'K00':0x7A7D80,'N03':0x7A7D80,
           'N04':0x7A7D80,'N05':0x7A7D80,'N06':0xD9DDDC,'N07':0xB9AEA0}
# Existing exact limits of the occupied cafe enclosures. Zero-width spaces
# keep all four side streets open and never acquire furniture or posts.
def cafes():
    cpp=(D/'KuryeSokak.cpp').read_text()
    k=cpp.split('double Kafeler[][2]=')[1].split(';')[0]
    road=np.fromstring((D/'Kiyi.inl').read_text().split('Road[] = {')[1].split('}')[0],sep=',')
    for i,(a,b) in enumerate(re.findall(r'\{([\d.-]+),([\d.-]+)\}',k)):
        a,b=float(a),float(b)
        if a>=b: continue
        x=np.interp((65+(a+b)*.5)/2,np.arange(len(road)),road)*.01-(5.23 if i==4 else 4.44)
        yield i,x,a,b

def classify(t,k):
    rgb=t['c'][:,:3].astype('i2')
    r,g,b=rgb.T
    tag=t['c'][:,3]
    slot=np.where(tag==1,5,np.where(tag==2,6,np.where(tag==3,2,0)))
    slot[(tag==0)&((np.ptp(rgb,axis=1)>15)|(g<160))]=1
    slot[(tag==3)&(abs(r-b)<13)]=4
    slot[(tag==3)&(g>180)&(abs(r-b)<26)]=3
    if k in ('K01','MU','K00','S01','P07','P09'):
        slot[tag==3]=2
    slot[((tag==0)|(tag==3))&(r>g+18)&(g>b+5)&(r<208)&(b>23)]=7
    t['c'][:,3]=slot
    return t

# A changed procedural recipe invalidates the cached high-poly fronts.
recipe_mtime=max(f.stat().st_mtime_ns for f in (Path(__file__).resolve().parents[1]/'t48').glob('*.py'))

def model(k):
    path=W/'faces'/(k+'.mesh')
    if not path.exists() or path.stat().st_mtime_ns < recipe_mtime:
        start(k)
        b=faces[k]
        if k in ('C04','C07','C07Y','C08'):
            square(b,glazed=True)
        else:
            draw(b)
        small_details(b)
        returns(b)
        jetty(b)
        glazing(k)
        data=finish(k,buf)
        path.write_bytes(data)
    return classify(np.fromfile(path,dtype=layout),k)

def place(data,a,b):
    d=b-a
    u=d/np.linalg.norm(d)
    v=np.array([-u[1],u[0]])
    p=data['p']
    p[:,:,:2]=a+p[:,:,:1]*u+p[:,:,1:2]*v
    return data

def fitted(k,length,h):
    key=k.split('.')[0]
    f=faces[key]
    t=model(key)
    p=t['p']
    x,y,z=p.transpose(2,0,1)
    w=f.width
    if key in ('K16c','S01'):
        # The extra houses in the R2 meshes get their own adjoining plots.
        c=x.mean(1)
        idx=int(k.split('.')[1]) if '.' in k else 0
        bounds=((-2,w),(w,22.7),(22.7,36)) if key=='K16c' else ((0,w+1),(-22.8,-11.4),(-11.4,0))
        l,r=bounds[idx]
        t=t[(c>=l)&(c<r)].copy()
        p=t['p']
        if idx:
            p[:,:,0]-=l
            w=r-l
            p[:,:,2]*=f.height/max(.1,p[:,:,2].max())
        x,y,z=p.transpose(2,0,1)
    if key=='KIS':
        # The promenade and foundations already exist. Keep the two canopies.
        t=t[z.max(1)>.04].copy()
        x,y,z=t['p'].transpose(2,0,1)
    # Keep the outer trim, but do not let a filmed neighbouring block cross a junction.
    if key not in ('C09','C10','KIS'):
        clip=(x.mean(1)>-.55)&(x.mean(1)<w+.55)
        t=t[clip].copy()
        x,y,z=t['p'].transpose(2,0,1)
        x[:]=np.clip(x,-.035,w+.035)
        # The back of an exposed return belongs to the real perimeter below.
        y[:]=np.maximum(y,-1.94)
        # Recess the filmed pavement furniture into the shop at ground level.
        # Only high eaves overhang the common walking line. Freestanding
        # enclosed terraces are rebuilt at their swept limits, independently.
        low=np.clip((2.62-z)/.41,0,1)
        setback=np.where(y>0,np.minimum(y,.075+.045*np.tanh(y*.4)),y)
        upper=np.where(y>2.0,2.+.46*np.tanh((y-2.)*.22),y)
        y[:]=low*setback+(1-low)*upper
    x[:]*=length/w
    z[:]*=h/f.height
    return t

def north_shell(name,poly,h,front):
    """Close only the missing edge. The city still supplies the roof and sides."""
    a,b=poly[1],poly[0]
    length=np.linalg.norm(b-a)
    u=(b-a)/length
    # The actual footprint can be skew. Pull the jambs inside its two
    # adjacent edges, so the lining never sticks through the street wall.
    xy=(poly-a)@np.array([u,[-u[1],u[0]]]).T
    depth=1.95
    left=.035+depth*max(0.,xy[2,0]/-xy[2,1])
    right=length-.035-depth*max(0.,(length-xy[-1,0])/-xy[-1,1])
    profile=[(0.,0.),(left,-depth),(right,-depth),(length,0.)]
    if name=='N01':
        # The northern tip tapers from 2.01 m to just 61 cm. Follow the
        # surveyed back edge and fit the negative relief under that envelope.
        end=xy[4,0]
        tip=-xy[2,1]-.06
        profile[1:2]=[(left,-tip),(end,-depth)]
        x,y,_=front['p'].transpose(2,0,1)
        y*=np.where(y<0,np.interp(x,[left,end],[tip/depth,1.]),1.)
    start(name)
    tone=old(side_tone[name])
    # Looking down -Y, the back and both returns face the recess. The
    # underside of the roof and top of the plinth meet the same vertices.
    bottom,top=.04,h-.06
    def cap(points):
        # The first and last intervals are triangles. The bake commandlet
        # encodes those by repeating the last vertex, never the first two.
        p=list(dict.fromkeys(points))
        if len(p)==3:
            p.append(p[-1])
        quad(*p,tone)
    with along(*a,*b):
        for (x,y),(s,t) in zip(profile,profile[1:]):
            quad((s,t,bottom),(x,y,bottom),(x,y,top),(s,t,top),tone)
            cap([(x,y,bottom),(s,t,bottom),(s,0,bottom),(x,0,bottom)])
            cap([(x,0,top),(s,0,top),(s,t,top),(x,y,top)])
        quad((length,0,-.14),(0,0,-.14),(0,0,bottom),(length,0,bottom),tone)
        quad((length,0,top),(0,0,top),(0,0,h-.02),(length,0,h-.02),tone)
    return classify(np.frombuffer(bytes(buf),dtype=layout).copy(),name)

def shell(name,poly,fronts,h,base):
    """Closed convex footprint. Front walls return into the window reveals."""
    start(name)
    trim=0xD5D1C6 if h>14 else 0xD0BC9B
    for j,a in enumerate(poly):
        b=poly[(j+1)%len(poly)]
        with along(*b,*a) as length:
            if j in fronts:
                # Recessed backing, reveals and continuous closed plinth.
                box(0,length,-1.995,-1.95,-.15,h-.025,old(0x837F77))
                box(0,length,-1.997,.014,-.19,.068,old(0x918A7E))
                for edge in [0,length-.052]:
                    box(edge,edge+.052,-1.996,.02,.03,h,trim)
                box(0,length,-1.995,.01,h-.059,h,trim)
                # Ground-level arcades need a real shopfront behind their
                # colonnade. Keep the glazing inset and the sill flush.
                if name in ('Guney01','Guney07','Guney10'):
                    box(0,length,-.32,-.19,.015,2.65,glass(0x415864))
                    box(0,length,-.36,.008,.01,.34,old(0xAC9F8A))
                    box(0,length,-.36,-.08,2.45,2.7,old(0xD3C9BA))
                    for x in np.linspace(.05,length-.05,round(length/1.65)+1):
                        bar(x,-.145,.32,.072,.125,2.15,metal(0x343831))
                if 'S12' in fronts[j]:
                    box(0,length,-.18,-.07,0,37.9,old(0xB2AEA7))
                    for n in range(1,12):
                        box(.04,length-.04,-.07,.01,n*3.11,n*3.11+.21,trim)
                        for i in range(int(length/2.8)):
                            box(i*2.8+.34,i*2.8+2.53,-.07,.015,n*3.11+.54,n*3.11+2.64,glass(0x526D7A))
                continue
            # Continue the glass on the hotel and office returns.
            palette={'Guney05':(0x638781,0x7E9D9A,0x819E97),
                     'Guney06':(0x3C515C,0x738884,0x283C54)}.get(name)
            box(0,length,-.136,0,-.18,h,old(0x607375 if palette else trim))
            box(0,length,-.022,.043,-.08,.56,old(0x888079))
            bays=max(1,int(length/3.44))
            for n in range(max(1,round((h-4)/3.18))):
                dz=(h-4)/max(1,round((h-4)/3.18))
                z=3.76+n*dz
                box(0,length,0,.059,z,z+.15,trim)
                if length<2.65: continue
                for i in range(bays):
                    x=(i+.5)*length/bays
                    w=length/bays*.956 if palette else min(1.8,length/bays*.61)
                    box(x-w*.5,x+w*.5,0,.038,z+(.21 if palette else .52),
                        z+(dz-.16 if palette else 2.12),
                        glass((palette or (0x465D6C,0x7B8C91,0x637886))[(i//3+n//3)%3 if palette else (i+n)%3]))
                    for s in (-1,0,1):
                        bar(x+s*w*.5,.044,z+(.16 if palette else .49),.067,.077,dz-.22 if palette else 1.66,metal(0xBEBEB6))
                    box(x-w*.5-.083,x+w*.5+.083,.02,.17,z+(.14 if palette else .42),z+(.22 if palette else .54),ivory)
            box(0,length,0,.094,h-.17,h+.012,trim)
    for j in range(1,len(poly)-1):
        a,b,c=[(*poly[q],h) for q in (0,j,j+1)]
        quad(a,b,c,c,old(0xB0A99F))
        a,b,c=[(*poly[q],-.16) for q in (0,j,j+1)]
        quad(a,c,b,b,old(0x605C52))
    return classify(np.frombuffer(bytes(buf),dtype=layout).copy(),name)

def terrace(i,length):
    start('Cafe'+str(i))
    color=[0x2A3233,0x8C3C35,0x385A6B,0xE1D7C6,0xAB7440][i%5]
    cafe(.062,length-.062,-9.15,-.048,2.73,iron,color,
         ['glass','blue','screen'][i%3],['flat','pitched','round'][i%3])
    for x in (.055,length-.055):
        box(x-.055,x+.055,-9.2,0,.06,1.15,glass(0x475962))
        for j in range(6):
            bar(x,-.06-j*1.812,.05,.084,.09,2.7,iron)
    box(.04,length-.04,-.06,0,.085,1.06,glass(0x415766))
    for j in range(5):
        x=.5+j*length/5
        for d in (1.7,4.12,6.54):
            bar(x,-d,.15,.078,.078,.63,iron)
            bar(x,-d,.75,.63,.78,.054,0x97614B)
            for s in (-1,1):
                bar(x,-d+s*.57,.42,.45,.42,.065,color)
                bar(x,-d+s*.765,.085,.45,.046,.79,iron)
    return classify(np.frombuffer(bytes(buf),dtype=layout).copy(),'Cafe')

def rect(a,b,depth):
    v=b-a
    d=np.array([-v[1],v[0]])*depth/np.linalg.norm(v)
    return np.array([b,a,a-d,b-d])

def build():
    guard(3)
    (W/'faces').mkdir(exist_ok=True,parents=True)
    (W/'mac').mkdir(exist_ok=True)
    records=[]
    seen=set()
    walls=rows('Kiyi','Duvar')*.01
    edges=rows('GenisVeri','Cephe')
    buildings=rows('GenisVeri','Yapi')
    def emit(name,origin,base,items,parts):
        data=np.concatenate(items)
        data['p'][:,:,:2]-=origin
        assert np.isfinite(data['p']).all()
        data.tofile(W/'mac'/(name+'.mesh'))
        rec=dict(name=name,origin=[*origin,base],parts=parts,triangles=triangles(data))
        records.append(rec)
        print(name,rec['triangles'],flush=True)
    def building(name,poly,fronts,h,base=.14):
        origin=np.mean(poly,axis=0)
        items=[] if name in side_tone else [shell(name,poly,fronts,h,base)]
        parts=[]
        for j,labels in fronts.items():
            a=poly[(j+1)%len(poly)]
            b=poly[j]
            labels=labels.split()
            widths=[faces[k.split('.')[0]].width for k in labels]
            fractions=np.cumsum([0]+widths)/sum(widths)
            for k,lo,hi in zip(labels,fractions,fractions[1:]):
                p=a+(b-a)*lo
                q=a+(b-a)*hi
                t=fitted(k,np.linalg.norm(q-p),h)
                if name in side_tone:
                    items.append(north_shell(name,poly,h,t))
                items.append(place(t,p,q))
                parts.append(dict(code=k,a=p.tolist(),b=q.tolist(),h=h,count=len(t)))
                seen.add(k.split('.')[0])
        emit(name,origin,base,items,parts)
    for i,(startidx,edge,labels,other) in enumerate(waterfront):
        end=waterfront[i+1][0] if i+1<len(waterfront) else 81
        poly=walls[startidx:end,:2]
        assert np.allclose(walls[startidx:end,2:],np.roll(poly,-1,axis=0))
        fg={j-startidx:k for j,k in {edge:labels,**other}.items()}
        h=9.45 if i==19 else 24.75 if i in (0,17,18) else 25.36
        building(f'Kiyi{i:02}',poly,fg,h)
    for idx,k in north.items():
        b=next(row for row in buildings if row[0]<=idx<row[0]+row[1])
        first,count=map(int,b[:2])
        assert b[5]==0 and all(side_tone[code]==side_tone[k] for i,code in north.items() if first<=i<first+count)
        poly=np.roll(edges[first:first+count,:2]*.01,first-idx,axis=0)
        assert np.allclose(poly[:2].ravel(),edges[idx,:4]*.01)
        building(k,poly,{0:k},(b[2]-12)*.01)
    for i,(x,a,b) in enumerate(rows('Blok','Cepheler')[:len(south)]*.01):
        fg={0:south[i]}
        if i==1: fg[1]='S03Y'
        if i==6: fg[1]='C07Y'
        h=[11.2,24.9,25.2,58.7,31.4,32,36,28,22.4,26.8,12.4][i]
        building(f'Guney{i:02}',rect(np.array([x,a]),np.array([x,b]),6 if i==3 else 20),fg,h,.11)
    # Secondary skyline above the roof line and two outboard piers.
    for k,a,b,depth in [('C05',(-43,-393),(-43,-409),10),
                        ('C09',(84,-473),(107,-468),7),('C10',(112,-467),(133,-461),7),
                        ('KIS',(72.15,-138.4),(72.15,-119.6),15.5)]:
        building(k,rect(np.array(a),np.array(b),depth),{0:k},faces[k].height,.52 if k=='KIS' else .10)
    for i,x,a,b in cafes():
        p=np.array([x,-a])
        q=np.array([x,-b])
        emit(f'Kafe{i:02}',p,.11,[place(terrace(i,b-a),p,q)],[])
    assert set(faces)==seen,(set(faces)-seen,seen-set(faces))
    (W/'plan.json').write_text(json.dumps(records,indent=1))
    (W/'mac/list.txt').write_text(''.join(r['name']+'\n' for r in records))
    cpp='// Generated by Scripts/t49/yerlesim.py from Kiyi, GenisVeri and Blok. Centimetres.\n'
    cpp+='constexpr struct {int Edge; uint32 Side;} North[]={\n'
    for i,code in north.items():
        cpp+=f' {{{i},0x{side_tone[code]:06x}}}, // {code}\n'
    cpp+='};\n'
    cpp+='constexpr struct {const TCHAR* Id; double X,Y,Z; int Range;} Lots[]={\n'
    for r in records:
        x,y,z=r['origin']
        name=r['name']
        limit=31500
        if name.startswith('Kafe'): limit=10000
        elif name in ('C05','C09','C10'): limit=28000
        elif name in ('Guney07','Guney08','Guney09','Guney10','KIS'): limit=22000
        cpp+=' {TEXT("'+name+'"),%.4f,%.4f,%.4f,%d},\n'%(x*100,y*100,z*100,limit)
    (D/'T49Veri.inl').write_text(cpp+'};\n')
    print(len(seen),'unique elevations,',len(records),'static meshes,',sum(r['triangles'] for r in records),'triangles')
if __name__=='__main__':
    build()
