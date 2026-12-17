"""Run from the Mac project. Each argument is an unmodified t42 output folder."""
import csv,hashlib,json,re,sys
from pathlib import Path
import numpy as np
from yerlesim import W,rows,layout,faces,waterfront,cafes
from doku import sets,guard
import kuzey
from PIL import Image
sys.path.extend([str(Path(__file__).resolve().parents[1]),'../tra/Scripts'])
from t44_test import check_boxes

def sources():
    for line in Path(__file__).with_name('cc0.sha256').read_text().splitlines():
        sha,name=line.split()
        assert hashlib.sha256((W/'cc0'/name).read_bytes()).hexdigest()==sha,name
    assert len(sets)==8
    for mat,name,*_ in sets:
        assert name in Path('LISANSLAR.md').read_text()
        for tex in ('D','N','ORM'):
            assert (W/'mac'/f'{mat}_{tex}.png').stat().st_size>1024
    plan=json.loads((W/'plan.json').read_text())
    assert len(plan)==len(set(r['name'] for r in plan))==55
    lots=Path('Source/Kordon/Private/T49Veri.inl').read_text()
    distances=dict(re.findall(r'TEXT\("(\w+)"\),[-.0-9,]+,(\d+)\}',lots))
    assert set(distances)=={r['name'] for r in plan}
    for name,value in distances.items():
        limit=31500
        if name.startswith('Kafe'):limit=10000
        if name in {'C05','C09','C10'}:limit=28000
        if name in {'Guney07','Guney08','Guney09','Guney10','KIS'}:limit=22000
        assert int(value)==limit,(name,value,limit)
    codes=[f['code'] for r in plan for f in r['parts']]
    assert len(codes)==70 and set(k.split('.')[0] for k in codes)==set(faces)
    for label,shape in (('D',(2048,1024)),('ORM',(1024,512))):
        with Image.open(W/'web'/f'Atlas_{label}.png') as image:
            assert image.size==shape
    with Image.open(W/'mac'/'Cam_ORM.png') as image:
        ao,rough,metal=image.getextrema()
        assert rough==(20,31) and metal==(179,179),(rough,metal)
    for name in ('Guney05','Guney06'):
        r=next(x for x in plan if x['name']==name)
        mesh=np.memmap(W/'mac'/(name+'.mesh'),dtype=layout,mode='r')
        offset=len(mesh)-sum(p['count'] for p in r['parts'])
        for part in r['parts']:
            pieces=mesh[offset:offset+part['count']]
            offset+=part['count']
            if part['code'] in ('C04','C07','C07Y','C08'):
                assert (pieces['c'][:,3]==5).sum()>2000,part['code']
    walls=rows('Kiyi','Duvar')
    assert len(walls)==81
    expected=[]
    # Ground and roof corners must physically meet along every edge.
    for k,(start,*_) in enumerate(waterfront):
        rec=plan[k]
        end=waterfront[k+1][0] if k+1<len(waterfront) else len(walls)
        origin=np.array(rec['origin'])
        top=rec['parts'][0]['h']
        for d in ('mac','web'):
            mesh=np.memmap(W/d/(rec['name']+'.mesh'),dtype=layout,mode='r')
            n=len(mesh)-sum(p['count'] for p in rec['parts']) if d=='mac' else len(mesh)
            points=mesh['p'][:n].reshape(-1,3)
            for pt in walls[start:end,:2]/100-origin[:2]:
                dist=np.linalg.norm(points[:,:2]-pt,axis=1)
                heights=points[dist<.06,2]
                assert len(heights) and heights.min()<=.09 and heights.max()>=top-.07,(k,d,pt)
        for e in walls[start:end]:
            expected.append((e[2:],e[:2],(top+origin[2])*100))
    for i,x,a,b in cafes():
        for d in ('mac','web'):
            t=np.fromfile(W/d/f'Kafe{i:02}.mesh',dtype=layout)['p'].reshape(-1,3)
            # Include bases of poles. Up to 4 cm for the radius of the rail.
            p=t[t[:,2]<2.20,:2]
            assert np.allclose(p.min(0),[-9.2,a-b],atol=.04)
            assert np.allclose(p.max(0),0,atol=.04)
    return plan,expected

def contacts(folder,edges):
    path=Path(folder)/'kutular.csv'
    check_boxes(edges,path)
    with path.open() as src:
        boxes=list(csv.DictReader(src))
    kuzey.boxes(boxes)
    def check(label,x,y,rx,ry):
        target=[x,y,rx,ry]
        found=[r for r in boxes if r['etiket']==label and all(abs(float(r[k])-v)<.02 for k,v in zip(('cx','cy','rx','ry'),target))]
        assert len(found)==1,(label,target)
    for i,(x,a,b) in enumerate(rows('Blok','Cepheler')[:11]):
        w=300 if i==3 else 1000
        check('Bina',x-w,(a+b)/2,w,(a-b)/2)
    for _,x,a,b in cafes():
        check('Kafe',100*x-460,-50*(a+b),460,50*(b-a))
    for j in range(9):
        for y in (-13830,-13460):
            check('Direk',4650+j*146,y,15.5,15.5)
    for y in (-14050,-12180):
        check('Direk',4450,y,4.5,4.5)
    print(folder,'27 north walls, 11 southern blocks, 12 terraces, 18 pergola posts and two flagpoles matched')

def counts(plan):
    counts={}
    for log,flag in [('bake',1),('webmesh',0)]:
        s=(W/(log+'.log')).read_text(errors='replace')
        found=re.findall(r'T49 baked (\w+) triangles=(\d+) nanite='+str(flag),s)
        assert len(found)==55 and set(k for k,_ in found)==set(r['name'] for r in plan)
        counts[log]=dict((k,int(n)) for k,n in found)
        print(log,sum(counts[log].values()))
    with (W/'ucgenler.csv').open('w') as f:
        w=csv.writer(f)
        w.writerow(['Lot','Faces','Mac','Web'])
        for row in plan:
            name=row['name']
            w.writerow([name,' '.join(p['code'] for p in row['parts']),counts['bake'][name],counts['webmesh'][name]])

if __name__=='__main__':
    guard()
    plan,edges=sources()
    print('PASS 66 elevations, 70 atlas tiles, 81 complete perimeters/edges, 12 cafe limits, 8 CC0 source sets')
    for d in sys.argv[1:]:contacts(d,edges)
    if sys.argv[1:]:
        kuzey.check(plan)
        counts(plan)
