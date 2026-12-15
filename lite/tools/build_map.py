#!/usr/bin/env python3
"""TRA için OSM verisini yerel metre koordinatlarına çevirir (ODbL).
Yeni bölge için README'deki TRA_CITY ve TRA_BBOX ayarlarını kullan.
"""
import json, math, os, re, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CITY = os.environ.get('TRA_CITY', 'izmir')
if not re.fullmatch(r'[a-z][a-z0-9_-]*', CITY):
    sys.exit('TRA_CITY küçük ASCII harfle başlamalı, boşluk veya yol içermemeli.')


def bbox(text):
    try:
        s, w, n, e = map(float, text.split(','))
        if -90 <= s < n <= 90 and -180 <= w < e <= 180:
            return s, w, n, e
    except ValueError:
        pass
    sys.exit('Sınırlar güney,batı,kuzey,doğu biçiminde olmalı.')


IZMIR = (38.412, 27.124, 38.442, 27.152)
BBOX = bbox(os.environ.get('TRA_BBOX', '38.412,27.124,38.442,27.152'))
if (CITY == 'izmir') != (BBOX == IZMIR):
    sys.exit('İzmir dosyalarını korumak için TRA_CITY ve TRA_BBOX birlikte değişmeli.')
REGION = 'İzmir, Konak - Alsancak (Kordon)' if CITY == 'izmir' else CITY
CACHE = os.path.join(HERE, '.cache', CITY + '-' + '_'.join(map(str, BBOX)) + '.json')
OUT = os.path.join(ROOT, 'public', 'data', CITY + '.json')
UA = {'User-Agent': 'city-data-build/1.0'}
OVERPASS = ['https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter',
            'https://overpass.kumi.systems/api/interpreter']

ROAD_CLASS = {  # highway -> (sınıf, şerit genişliği m)
    'primary': ('ana', 14), 'primary_link': ('ana', 9), 'secondary': ('ana', 12), 'secondary_link': ('ana', 8),
    'tertiary': ('cadde', 10), 'tertiary_link': ('cadde', 7), 'trunk': ('ana', 16), 'trunk_link': ('ana', 9),
    'residential': ('sokak', 7), 'unclassified': ('sokak', 7), 'living_street': ('sokak', 6), 'service': ('servis', 5),
    'pedestrian': ('yaya', 6),
}


def fetch(force=False):
    if os.path.exists(CACHE) and not force:
        return json.load(open(CACHE))
    s, w, n, e = BBOX
    b = f'{s},{w},{n},{e}'
    q = f"""[out:json][timeout:300];
(
  way["highway"]({b});
  way["building"]({b});
  way["natural"="coastline"]({b});
  way["leisure"="park"]({b});
  way["man_made"="pier"]({b});
  node["amenity"~"^(restaurant|cafe|fast_food|pharmacy|bakery)$"]["name"]({b});
  node["shop"~"^(bakery|supermarket|convenience|florist)$"]["name"]({b});
  node["historic"]["name"]({b});
  node["tourism"~"^(attraction|museum)$"]["name"]({b});
  node["amenity"="ferry_terminal"]({b});
  way["amenity"="ferry_terminal"]({b});
  nwr["man_made"~"^(tower|clock)$"]["name"]({b});
  nwr["amenity"~"^(place_of_worship|clock)$"]["name"]({b});
  nwr["historic"]["name"]({b});
);
out body; >; out skel qt;"""
    data = urllib.parse.urlencode({'data': q}).encode()
    last = None
    for attempt in range(3):
        for url in OVERPASS:
            t = time.time()
            try:
                req = urllib.request.Request(url, data=data, headers=UA)
                raw = urllib.request.urlopen(req, timeout=600).read()
                d = json.loads(raw)
                if d.get('remark') or not d.get('elements'):
                    raise ValueError('Eksik Overpass yanıtı')
                os.makedirs(os.path.dirname(CACHE), exist_ok=True)
                open(CACHE, 'wb').write(raw)
                print(f'overpass: {len(raw) / 1e6:.1f} MB, {url}, {time.time() - t:.0f} sn', flush=True)
                return d
            except Exception as ex:
                last = ex
                print(f'overpass: {url} hata: {ex}', flush=True)
        time.sleep(10)
    sys.exit(f'Overpass indirilemedi: {last}')


def main():
    d = fetch('--force' in sys.argv)
    s, w, n, e = BBOX
    lat0, lon0 = (s + n) / 2, (w + e) / 2
    kx = 111320 * math.cos(math.radians(lat0))
    ky = 110540

    def P(lat, lon):  # x doğu, y güney (ekran yönü), metre
        return [round((lon - lon0) * kx, 1), round((lat0 - lat) * ky, 1)]

    nodes = {el['id']: el for el in d['elements'] if el['type'] == 'node'}
    roads, buildings, coast, parks, piers, pois, landmarks = [], [], [], [], [], [], []

    def line(way):
        return [P(nodes[i]['lat'], nodes[i]['lon']) for i in way['nodes'] if i in nodes]

    def centroid(pts):
        return [round(sum(p[0] for p in pts) / len(pts), 1), round(sum(p[1] for p in pts) / len(pts), 1)]

    for el in d['elements']:
        tags = el.get('tags', {})
        if el['type'] == 'way':
            pts = line(el)
            if len(pts) < 2:
                continue
            hw = tags.get('highway')
            if hw in ROAD_CLASS:
                cls, width = ROAD_CLASS[hw]
                roads.append({'id': el['id'], 'sinif': cls, 'genislik': width, 'ad': tags.get('name', ''),
                              'tekyon': tags.get('oneway') == 'yes', 'noktalar': [n_ for n_ in el['nodes'] if n_ in nodes],
                              'xy': pts})
            elif 'building' in tags and len(pts) >= 4:
                lv = tags.get('building:levels', '')
                hg = tags.get('height', '').replace('m', '').strip()
                try:
                    hg = float(hg)
                except ValueError:
                    hg = None
                buildings.append({'xy': pts, 'kat': int(lv) if lv.isdigit() else None, 'yukseklik': hg,
                                  'tur': tags.get('building'), 'ad': tags.get('name', ''),
                                  'simge': tags.get('amenity') or tags.get('historic') or tags.get('man_made') or ''})
            elif tags.get('natural') == 'coastline':
                coast.append(pts)
            elif tags.get('leisure') == 'park':
                parks.append({'ad': tags.get('name', ''), 'xy': pts})
            elif tags.get('name') and (tags.get('man_made') in ('tower', 'clock') or tags.get('amenity') in ('place_of_worship', 'clock') or 'historic' in tags):
                landmarks.append({'ad': tags['name'], 'tur': tags.get('man_made') or tags.get('amenity') or tags.get('historic'), 'xy': centroid(pts), 'ayak': pts})
            elif tags.get('man_made') == 'pier' or tags.get('amenity') == 'ferry_terminal':
                piers.append({'ad': tags.get('name', ''), 'xy': pts})
        elif el['type'] == 'node' and tags.get('name'):
            xy = P(el['lat'], el['lon'])
            if tags.get('amenity') in ('restaurant', 'cafe', 'fast_food', 'pharmacy', 'bakery') or 'shop' in tags:
                pois.append({'ad': tags['name'], 'tur': tags.get('amenity') or tags.get('shop'), 'xy': xy})
            elif 'historic' in tags or tags.get('man_made') in ('tower', 'clock') or tags.get('amenity') in ('place_of_worship', 'clock') or tags.get('tourism') in ('attraction', 'museum') or tags.get('amenity') == 'ferry_terminal':
                landmarks.append({'ad': tags['name'], 'tur': tags.get('historic') or tags.get('tourism') or 'iskele', 'xy': xy})

    # yol ağı grafı: düğüm -> koordinat (yalnız yolların kullandığı düğümler)
    used = {}
    for r in roads:
        for nid in r['noktalar']:
            used[nid] = P(nodes[nid]['lat'], nodes[nid]['lon'])
    out = {
        'kaynak': 'OpenStreetMap katkıcıları (ODbL)', 'bolge': REGION,
        'bbox': BBOX, 'birim': 'metre; x doğu, y güney; merkez ' + f'{lat0:.4f},{lon0:.4f}',
        'boyut': [round((e - w) * kx), round((n - s) * ky)],
        'dugumler': {str(k): v for k, v in used.items()},
        'yollar': roads, 'binalar': buildings, 'sahil': coast, 'parklar': parks, 'iskeleler': piers,
        'dukkanlar': pois, 'simgeler': landmarks,
    }
    if CITY == 'izmir':
        missing = {'İzmir Saat Kulesi', 'Atatürk Anıtı'} - {p['ad'] for p in landmarks}
        missing |= {'Cafe Melanie', 'Deniz Restaurant', 'Özsüt'} - {p['ad'] for p in pois}
        if missing or not coast or not any(r['id'] == 762695316 for r in roads):
            sys.exit('İzmir sahnesinin zorunlu OSM kayıtları eksik. Dosya korunuyor. '
                     'Sorguyu --force ile yenile ve adları denetle. ' + ', '.join(sorted(missing)))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(f'{CITY}.json: {os.path.getsize(OUT) / 1e6:.1f} MB | yol {len(roads)}, bina {len(buildings)}, sahil {len(coast)}, '
          f'park {len(parks)}, iskele {len(piers)}, dükkan {len(pois)}, simge {len(landmarks)}, düğüm {len(used)}')


if __name__ == '__main__':
    main()
