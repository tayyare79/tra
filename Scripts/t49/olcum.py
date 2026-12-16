"""Matched windows of the t44/t49 Mac pilot and the isolated Chrome runs."""
from pathlib import Path
import csv, json, math, re, sys
from itertools import accumulate
from bisect import bisect_left

work=Path('work/t49')
folder=work/'r2'
profile={
    'r.Nanite.MaxPixelsPerEdge':1,
    'r.Nanite.ViewMeshLODBias.Min':-2,
    'r.Shadow.Virtual.MarkCoarsePagesDirectional':2,
    # ShadowQuality@3 in BaseScalability.ini; the constructor alone is 2.
    'r.Shadow.Virtual.MarkCoarsePagesLocal':1,
    'r.LumenScene.DirectLighting.UpdateFactor':32,
    'r.LumenScene.Radiosity.UpdateFactor':64,
}

def stats(times,seconds):
    i=bisect_left(list(accumulate(times)),seconds*1000)+1
    assert i<=len(times),(seconds,sum(times))
    values=times[:i]
    slow=sorted(values,reverse=True)[:math.ceil(i/100)]
    return dict(frames=i,ms=round(sum(values),3),fps=round(i*1000/sum(values),6),
                low=round(len(slow)*1000/sum(slow),6),max_ms=max(values),
                above_33ms=sum(x>1000/30 for x in values),
                above_100ms=sum(x>100 for x in values))

def mac(p,seconds=180):
    log=p.with_suffix('.log').read_text(errors='replace')
    assert 'KURYE PERF START viewport=X=2560.000 Y=1440.000' in log
    normal=p.name in ('ara','son','son-1','son-2')
    if p.name in ('baz','ara'):
        for key,value in profile.items():
            assert f'{key} = "{value}"' in log,key
    if p.name=='ara':
        assert 'r.Lumen.Reflections.Allow = "1"' in log and 'r.ReflectionMethod = "1"' in log
    if normal:
        for key,value in profile.items():
            overrides=re.findall(re.escape(key)+r':([-\.0-9]+)\]\]',log)
            assert not overrides or all(float(x)==value for x in overrides),(key,overrides)
    with p.with_suffix('.csv').open(encoding='utf-8-sig') as src:
        reader=csv.reader(src)
        header=next(reader)
        pos=header.index('FrameTime')
        fields=['DynamicResolutionPercentage','GPUTime','GPU/NaniteVisBuffer','GPU/ShadowDepths',
                'GPU/LumenSceneLighting','GPU/LumenReflections','GPU/ScreenSpaceReflections']
        series={header.index(k):[] for k in fields if k in header}
        counters={header.index(k):[] for k in ('Shaders/NumShadersCreated','PSO/PSOMisses',
                  'PSO/PSOComputeMisses','Exclusive/GameThread/EventWait','Exclusive/RenderThread/EventWait')
                  if k in header}
        times=[]
        for row in reader:
            if len(row)<len(header) or not row[pos].replace('.','').isdigit():continue
            times.append(float(row[pos]))
            for i,values in series.items():values.append(float(row[i] or 0))
            for i,values in counters.items():values.append(float(row[i] or 0))
    result={str(t):stats(times,t) for t in (60,88,180) if t<=seconds}
    for window in result.values():
        n=window['frames']
        window['means']={header[i]:round(sum(v[:n])/n,4) for i,v in series.items()}
        if normal:assert window['means']['GPU/LumenReflections']>0
    result['long_frames']=[dict(frame=i+1,end_s=round(t/1000,3),ms=round(times[i],3))
                           for i,t in enumerate(accumulate(times)) if times[i]>100]
    if seconds==180:
        # Include every frame intersecting the approach, even if one of
        # them starts before the window and ends inside it.
        ends=list(accumulate(times))
        idx=[i for i,end in enumerate(ends) if end>=86000 and end-times[i]<88000]
        approach=[times[i] for i in idx]
        ranges={}
        for i,values in {**series,**counters}.items():
            section=values[idx[0]:idx[-1]+1]
            ranges[header[i]]=[min(section),max(section)]
        result['konak_86_88']=dict(frames=len(approach),max_ms=max(approach),
                                   above_100ms=sum(dt>100 for dt in approach),ranges=ranges)
        parked=[float(t) for t in re.findall(r'KURYE test t=([0-9.]+) konum=.*? hiz=0 km/sa',log) if float(t)>80]
        assert parked
        result.update(stopped_at=parked[0],last_stop=parked[-1])
    return result

def chrome(p):
    data=json.loads(p.read_text())
    assert data['success'] and not data['errors'] and data['cold']['dimensions']==[1920,1080]
    assert '--headless=new' in data['args'] and '--mute-audio' in data['args']
    result=stats([v/1000 for v in data['frameUs']],60)
    # Skip the menu sample and clip the run at 60 seconds.
    drive=data['memory'][1:]
    samples=[v for v in drive if v['ms']-drive[0]['ms']<60000]
    assert len(samples)>=20 and all(v['rssKiB']>0 for v in samples)
    rss=[v['rssKiB']/1024 for v in samples]
    result.update(chrome=data['chrome'],cold_bytes=data['cold']['bytes'],samples=len(rss),
                  rss_avg_mib=round(sum(rss)/len(rss),1),rss_peak_mib=round(max(rss),1),
                  wasm_mib=max(v['heap'] for v in samples)/2**20,
                  js_peak_mib=round(max(v['js'] for v in samples)/2**20,1))
    return result

if __name__=='__main__':
    old=mac(Path('work/t44/fps-mac'))
    data={'t44':old,'r1':mac(work/'r1/son')}
    if 'baseline' not in sys.argv:
        data.update(r2_1=mac(folder/'son-1'),r2_2=mac(folder/'son-2'))
        if (folder/'yansimasiz.csv').exists():
            data['reflections_off']=mac(folder/'yansimasiz')
        for name in ('t38','t38-anitli'):
            data[name]=chrome(folder/f'fps-{name}.json')
    for item in data.values():
        for n in ('60','88','180'):
            if n in item:
                item[n]['vs_t44_pct']=round(100*(item[n]['fps']/old[n]['fps']-1),2)
    result=json.dumps(data,indent=2,ensure_ascii=False)+'\n'
    if 'baseline' not in sys.argv:(folder/'olcum.json').write_text(result)
    print(result)
