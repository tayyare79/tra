"""Build the 3D-only metric layer. python3 tools/build_detail.py [raw-extra.json]"""
import json, math, os, sys, urllib.parse, urllib.request
from pathlib import Path
from build_map import BBOX, OVERPASS, UA, CACHE, fetch, OUT, CITY, bbox, project as place, restricted, closed

coast=os.environ.get('TRA_COAST', '38.44,27.045,38.49,27.17' if CITY=='izmir' else '')
opposite='way[natural=coastline]('+','.join(map(str,bbox(coast)))+');' if coast else ''
s,w,n,e=BBOX
b=','.join(map(str,BBOX))
q=f"""[out:json][timeout:90];(
node[highway~"^(traffic_signals|bus_stop|crossing)$"]({b});
node[natural=tree]({b}); node[amenity=bench]({b});node[highway=street_lamp]({b});
way[landuse~"^(grass|meadow|village_green)$"]({b});
way[natural~"^(grassland|tree_row)$"]({b});
way[man_made~"^(quay|pier|breakwater|seawall)$"]({b});
way[barrier=sea_wall]({b});way["area:highway"]({b});
{opposite}
);out geom;"""

def extra():
    files=[a for a in sys.argv[1:] if not a.startswith('--')]
    if files:
        return json.loads(Path(files[0]).read_bytes())
    # Ham ek yanıt da ana sorgu gibi tools/.cache altında kalır, depoya girmez.
    cache=Path(CACHE.replace('.json','-detay.json'))
    if cache.exists() and '--force' not in sys.argv:
        return json.loads(cache.read_bytes())
    last=None
    for url in OVERPASS:
        try:
            req=urllib.request.Request(url,urllib.parse.urlencode({'data':q}).encode(),headers=UA)
            raw=urllib.request.urlopen(req,timeout=200).read()
            x=json.loads(raw)
            if x.get('remark') or not x.get('elements'):raise ValueError('Incomplete Overpass response')
            cache.parent.mkdir(parents=True,exist_ok=True);cache.write_bytes(raw)
            return x
        except Exception as ex:
            last=ex;print('overpass:',url,ex,flush=True)
    sys.exit(f'Overpass indirilemedi: {last}')

def project(p):
    return place(p['lat'],p['lon'])

def num(v):
    try:return float(str(v).split(' ')[0])
    except ValueError:return None

def main():
    raw=fetch()['elements']
    x=extra()
    if not x['elements'] or x.get('remark'): raise ValueError('Incomplete Overpass response')
    d=dict(source='© OpenStreetMap contributors, ODbL 1.0',timestamp=x['osm3s']['timestamp_osm_base'],
           paths=[],roads={},grass=[],opposite=[],edges=[],trees=[],benches=[],lights=[],stops=[],crossings=[],lamps=[])
    pts={o['id']:project(o) for o in raw if o['type']=='node'}
    zones=restricted(raw)  # askeri parsellerin içinden ayrıntı alınmaz
    for o in raw:
        t=o.get('tags',{})
        if o['type']!='way' or 'highway' not in t:continue
        if closed([pts[k] for k in o['nodes']],zones,1.5):continue
        hw=t['highway']
        if hw in ['path','cycleway','footway','steps'] or t.get('area')=='yes':
            d['paths'].append(dict(id=o['id'],kind=hw,width=num(t.get('width')),surface=t.get('surface'),
                  area=t.get('area')=='yes',xy=[pts[k] for k in o['nodes']]))
        else:
            d['roads'][o['id']]={k:num(t[k]) for k in ['lanes','width','lanes:forward','lanes:backward'] if k in t}
    for o in x['elements']:
        t=o['tags']
        if o['type']=='node':
            if closed([project(o)],zones):continue
            key={'traffic_signals':'lights','bus_stop':'stops','crossing':'crossings','street_lamp':'lamps',
                 'bench':'benches','tree':'trees'}[t.get('highway') or t.get('natural') or t.get('amenity')]
            d[key].append(dict(id=o['id'],xy=project(o),species=t.get('species',t.get('genus',''))))
        else:
            xy=[project(p) for p in o['geometry']]
            if closed(xy,zones):continue
            key='opposite' if t.get('natural')=='coastline' else 'grass' if 'landuse' in t or t.get('natural')=='grassland' else 'edges'
            d[key].append(dict(id=o['id'],xy=xy))
    out=Path(OUT).with_name(CITY+'_detay.json')
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False))
    print({k:len(v) for k,v in d.items()})

if __name__=='__main__': main()
