#!/usr/bin/env python3
"""Hafif sürüm şehir verisini ana oyunun şehir üreticisine girdi yapar.

Girdi : lite/public/data/<sehir>.json ve <sehir>_detay.json (build_map.py, build_detail.py)
Çıktı : <cikis>/osm/kurye.json, yerlesim.json, adaylar.json, KATMANLAR.md, rapor.json
        (Scripts/t38_ag.py'nin okuduğu üç dosya ve künyeleri)

© OpenStreetMap katkıda bulunanları, ODbL 1.0. Türetilmiş dosyalar aynı atfı taşır.
Yalnız standart kitaplık kullanır. Alan eşlemesi için SEMA.md dosyasına bak.
"""
import argparse, collections, hashlib, heapq, json, math, os, re, sys, time
import urllib.parse, urllib.request
from pathlib import Path

BURASI = Path(__file__).resolve().parent
URETICI = 'tools/sehir_donusturucu'
ATIF = '© OpenStreetMap contributors, ODbL 1.0'
BIRIM = 'm, u doğu, s güney, UE cm (-100u,-100s)'
UA = {'User-Agent': 'city-data-build/1.0'}
OVERPASS = ['https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter',
            'https://overpass.kumi.systems/api/interpreter']

# build_map.py ROAD_CLASS tablosunun tersi: (sinif, genislik) -> OSM highway.
# İki çift belirsizdir; ek Overpass yanıtı varsa gerçek etiket kullanılır.
TUR = {('ana', 14): 'primary', ('ana', 12): 'secondary', ('ana', 16): 'trunk', ('ana', 9): 'primary_link',
       ('ana', 8): 'secondary_link', ('cadde', 10): 'tertiary', ('cadde', 7): 'tertiary_link',
       ('sokak', 7): 'residential', ('sokak', 6): 'living_street', ('servis', 5): 'service',
       ('yaya', 6): 'pedestrian'}
OSM_TUR = set(TUR.values()) | {'trunk_link', 'unclassified'}
TUR_SINIF = {'ana': 'primary', 'cadde': 'tertiary', 'sokak': 'residential', 'servis': 'service', 'yaya': 'pedestrian'}
# F1 (planag.py) hız varsayımı, km/sa.
def hiz(tur):
    return 10 if tur == 'pedestrian' else 15 if tur in ('turn', 'living_street', 'service') else 25
# F1 (adaylar.py) eksenden geçici kesit payı, m.
PAY = {'pedestrian': 4.1, 'primary': 5.2, 'secondary': 4.6, 'tertiary': 4.2, 'living_street': 3.6, 'service': 3.1}
ALIM = {'restaurant': 'Lokanta', 'cafe': 'Kafe', 'fast_food': 'Büfe', 'bakery': 'Fırın', 'pharmacy': 'Eczane',
        'supermarket': 'Market', 'convenience': 'Bakkal', 'florist': 'Çiçekçi'}


# ---------------------------------------------------------------- geometri
def uzaklik(p, r):
    return math.hypot(p[0] - r[0], p[1] - r[1])


def boy(pts):
    return sum(uzaklik(p, r) for p, r in zip(pts, pts[1:]))


def alan(pts):
    return abs(sum(p[0] * r[1] - r[0] * p[1] for p, r in zip(pts, pts[1:] + pts[:1]))) / 2


def agirlik_merkezi(pts):
    a = cx = cy = 0.
    for p, r in zip(pts, pts[1:] + pts[:1]):
        k = p[0] * r[1] - r[0] * p[1]
        a += k; cx += (p[0] + r[0]) * k; cy += (p[1] + r[1]) * k
    if abs(a) < 1e-9:
        return [sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)]
    return [cx / (3 * a), cy / (3 * a)]


def icinde(p, halka):
    ic = False
    for a, b in zip(halka, halka[1:] + halka[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            ic = not ic
    return ic


def nokta_parca(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    k = dx * dx + dy * dy
    t = 0 if k == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / k))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def _yon(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def parca_parca(a, b, c, d):
    if (_yon(a, b, c) > 0) != (_yon(a, b, d) > 0) and (_yon(c, d, a) > 0) != (_yon(c, d, b) > 0):
        return 0.
    return min(nokta_parca(a, c, d), nokta_parca(b, c, d), nokta_parca(c, a, b), nokta_parca(d, a, b))


class Izgara:
    """Parça ve nokta için basit ızgara dizini."""

    def __init__(self, h=40.):
        self.h = h; self.g = collections.defaultdict(list)

    def _hucre(self, x0, y0, x1, y1):
        h = self.h
        for i in range(math.floor(x0 / h), math.floor(x1 / h) + 1):
            for j in range(math.floor(y0 / h), math.floor(y1 / h) + 1):
                yield i, j

    def ekle(self, a, b, veri):
        kayit = (a, b, veri)
        for c in self._hucre(min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])):
            self.g[c].append(kayit)

    def yakin(self, x0, y0, x1, y1, pay=0.):
        gorulen = set()
        for c in self._hucre(x0 - pay, y0 - pay, x1 + pay, y1 + pay):
            for k in self.g.get(c, ()):
                if id(k) not in gorulen:
                    gorulen.add(id(k)); yield k

    def en_yakin(self, p, sinir):
        """Noktaya en yakın kayıt: (uzaklık, veri) ya da None."""
        en = None
        for a, b, veri in self.yakin(p[0], p[1], p[0], p[1], sinir):
            m = nokta_parca(p, a, b)
            if m <= sinir and (en is None or m < en[0]):
                en = (m, veri)
        return en


def ara_deger(x, xs, ys):
    """numpy.interp karşılığı: uçlarda sabit, arada doğrusal."""
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    for i in range(1, len(xs)):
        if x <= xs[i]:
            return ys[i - 1] + (ys[i] - ys[i - 1]) * (x - xs[i - 1]) / (xs[i] - xs[i - 1])


# ---------------------------------------------------------------- dönüşüm
class Duz:
    """Varsayılan: gerçek metre. u = ölçek × (x - x0), s = ölçek × (y - y0)."""
    tur = 'duz'

    def __init__(self, veri, olcek=1., merkez=(0., 0.)):
        self.olcek, self.merkez = olcek, merkez
        s, w, n, e = veri['bbox']
        self.lat0, self.lon0 = (s + n) / 2, (w + e) / 2
        self.kx, self.ky = 111320 * math.cos(math.radians(self.lat0)), 110540

    def cografi(self, p):
        return self.lat0 - p[1] / self.ky, self.lon0 + p[0] / self.kx

    def lite(self, lat, lon):
        return [(lon - self.lon0) * self.kx, (self.lat0 - lat) * self.ky]

    def nokta(self, p):
        return [round(self.olcek * (p[0] - self.merkez[0]), 2), round(self.olcek * (p[1] - self.merkez[1]), 2)]

    def hat(self, pts):
        return [self.nokta(p) for p in pts]

    def kunye(self):
        return dict(tur='duz', lat0=self.lat0, lon0=self.lon0, kx=round(self.kx, 3), ky=self.ky, olcek=self.olcek,
                    merkez=list(self.merkez), aciklama='u = olcek*((lon-lon0)*kx - merkez[0]), s = olcek*((lat0-lat)*ky - merkez[1])')


class Dbs(Duz):
    """Geniş İzmir'in parçalı DBS dönüşümü (F1 layout.py ile aynı hesap).
    Tablo ve doğu düzeltmesi yerlesim.json biçimindeki dosyadan okunur."""
    tur = 'dbs'

    def __init__(self, veri, dosya):
        super().__init__(veri)
        q = json.load(open(dosya, encoding='utf-8'))
        if 'DBS' not in q or 'dogu_r1' not in q:
            sys.exit('--donusum dosyasında DBS ve dogu_r1 alanları yok: ' + str(dosya))
        self.D, self.B, self.C = map(list, zip(*q['DBS']))
        r = q['dogu_r1']
        self.tD, self.tV = map(list, zip(*r['ek_tavan']))
        self.r = r
        c = q.get('cografi', {})
        self.E0, self.kE = c.get('lon0', 27.138), c.get('kE', 87300)
        self.D0, self.kD = c.get('lat0', 38.427), c.get('kD', 110600)
        self.uk = c.get('u_olcek', .55)
        self.dosya = Path(dosya).name

    def ed(self, p):
        lat, lon = self.cografi(p)
        return (lon - self.E0) * self.kE, (self.D0 - lat) * self.kD

    def ham_u(self, q):
        return self.uk * (q[0] - ara_deger(q[1], self.D, self.B))

    def oyun(self, q):
        r = self.r; u0 = self.ham_u(q); d = q[1]
        lo, hi = r['ek_u']
        ek = r['ek_egim'] * max(0, d - r['ek_baslangic']) * max(0, min(1, (u0 - lo) / (hi - lo)))
        s = ara_deger(d, self.D, self.C) + min(ek, ara_deger(d, self.tD, self.tV))
        g0, g1 = r['dogu_gecis']
        u = u0 - r['dogu_kalan'] * max(0, u0 - r['dogu_esik']) * max(0, min(1, (d - g0) / (g1 - g0)))
        return [round(u, 2), round(s, 2)]

    def nokta(self, p):
        return self.oyun(self.ed(p))

    def hat(self, pts):
        """Tablo satırlarını kesen parçalara ara nokta ekler (layout.warp)."""
        q = [self.ed(p) for p in pts]; a = []
        g0, g1 = self.r['dogu_gecis']; hi = self.r['ek_u'][1]
        for v, z in zip(q, q[1:]):
            a.append(self.oyun(v))
            kes = list(self.D); u = max(self.ham_u(v), self.ham_u(z))
            if max(v[1], z[1]) > g0 and u > hi:
                kes += self.tD
                if u > self.r['dogu_esik']:
                    kes.append(g1)
            for d in sorted(kes, reverse=v[1] > z[1]):
                if min(v[1], z[1]) < d < max(v[1], z[1]):
                    a.append(self.oyun((v[0] + (d - v[1]) / (z[1] - v[1]) * (z[0] - v[0]), d)))
        return a + [self.oyun(q[-1])]

    def kunye(self):
        return dict(tur='dbs', kaynak=self.dosya, lon0=self.E0, kE=self.kE, lat0=self.D0, kD=self.kD, u_olcek=self.uk,
                    aciklama='Parçalı DBS dönüşümü; tablo kaynak dosyadadır')


# ---------------------------------------------------------------- Overpass eki
def ek_sorgu(b):
    return f"""[out:json][timeout:180];
way["highway"]({b});out tags;
way["building"]({b});out ids bb;
nwr["amenity"="parking"]({b});out tags geom;
(nwr["landuse"="military"]({b});nwr["military"]({b}););out tags geom;"""


def ek_getir(veri, sehir, yol=None, cevrimdisi=False, yenile=False):
    """Hafif sürümde olmayan etiketler için aynı kutuyu bir kez daha sorar.
    Ham yanıt .cache altında kalır ve commit edilmez. Dönüş: (yanıt, künye) ya da (None, neden)."""
    if yol:
        ham = Path(yol).read_bytes()
        return json.loads(ham), dict(kaynak='dosya', dosya=Path(yol).name, sha256=hashlib.sha256(ham).hexdigest())
    b = ','.join(map(str, veri['bbox']))
    onbellek = BURASI / '.cache' / f"{sehir}-{b.replace(',', '_')}-ek.json"
    kunye = onbellek.with_suffix('.kunye')
    if onbellek.exists() and not yenile:
        ham = onbellek.read_bytes()
        kaynak = kunye.read_text(encoding='utf-8').strip() if kunye.exists() else 'önbellek'
        return json.loads(ham), dict(kaynak=kaynak, dosya=onbellek.name, sha256=hashlib.sha256(ham).hexdigest())
    if cevrimdisi:
        return None, 'çevrim dışı çalışma, ek sorgu yapılmadı'
    data = urllib.parse.urlencode({'data': ek_sorgu(b)}).encode()
    son = None
    for deneme in range(2):
        for url in OVERPASS:
            t = time.time()
            try:
                ham = urllib.request.urlopen(urllib.request.Request(url, data=data, headers=UA), timeout=240).read()
                d = json.loads(ham)
                if d.get('remark') or not d.get('elements'):
                    raise ValueError('Eksik Overpass yanıtı')
                onbellek.parent.mkdir(parents=True, exist_ok=True)
                onbellek.write_bytes(ham); kunye.write_text(url, encoding='utf-8')
                print(f'overpass eki: {len(ham) / 1e6:.1f} MB, {url}, {time.time() - t:.0f} sn', flush=True)
                return d, dict(kaynak=url, dosya=onbellek.name, sha256=hashlib.sha256(ham).hexdigest())
            except Exception as ex:
                son = ex
                print(f'overpass eki: {url} hata: {ex}', flush=True)
        time.sleep(8)
    return None, f'Overpass eki indirilemedi ({son})'


def _halkalar(el):
    """Way ya da ilişkinin kapalı dış halkaları, [lat, lon] sözlük listesi olarak."""
    adaylar = [el.get('geometry') or []] if el['type'] == 'way' else \
        [m.get('geometry') or [] for m in el.get('members', []) if m.get('type') == 'way' and m.get('role') != 'inner']
    # Yalnız kendi başına kapanan halkalar. Parçalı ilişki halkaları birleştirilmez.
    return [g for g in adaylar if len(g) >= 4 and g[0] == g[-1]]


def ek_ayir(ek, don):
    """Ek yanıtı dört kümeye ayırır. Koordinatlar hafif sürüm metresi."""
    r = dict(yol={}, bina=collections.defaultdict(list), otopark=[], ayrilmis=[],
             saat=(ek.get('osm3s') or {}).get('timestamp_osm_base', ''))
    for el in ek['elements']:
        t = el.get('tags') or {}
        if 'highway' in t and el['type'] == 'way' and 'geometry' not in el:
            r['yol'][el['id']] = t
        elif not t and 'bounds' in el:
            k = el['bounds']
            x0, y0 = don.lite(k['maxlat'], k['minlon']); x1, y1 = don.lite(k['minlat'], k['maxlon'])
            r['bina'][round(x0), round(y0)].append((x0, y0, x1, y1, el['id']))
        elif t.get('landuse') == 'military' or 'military' in t:
            for h in _halkalar(el):
                r['ayrilmis'].append([don.lite(p['lat'], p['lon']) for p in h])
        elif t.get('amenity') == 'parking':
            if t.get('access') in ('private', 'no') or t.get('parking') in ('underground', 'multi-storey'):
                continue
            if el['type'] == 'node':
                r['otopark'].append(dict(osm=el['id'], xy=don.lite(el['lat'], el['lon']), halka=None))
            for h in _halkalar(el):
                pts = [don.lite(p['lat'], p['lon']) for p in h]
                r['otopark'].append(dict(osm=el['id'], xy=agirlik_merkezi(pts[:-1]), halka=pts))
    return r


def bina_kimligi(pts, dizin):
    x0, y0 = min(p[0] for p in pts), min(p[1] for p in pts)
    x1, y1 = max(p[0] for p in pts), max(p[1] for p in pts)
    en = None
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for a0, b0, a1, b1, kimlik in dizin.get((round(x0) + i, round(y0) + j), ()):
                fark = max(abs(a0 - x0), abs(b0 - y0), abs(a1 - x1), abs(b1 - y1))
                if fark <= .25 and (en is None or fark < en[0]):
                    en = (fark, kimlik)
    return en and en[1]


# ---------------------------------------------------------------- yol ağı
def en_buyuk_bilesen(dugumler, komsu, ters):
    """En büyük karşılıklı erişilebilir küme (Kosaraju, özyinelemesiz)."""
    sira = []; gorulen = set()
    for kok in dugumler:
        if kok in gorulen:
            continue
        gorulen.add(kok); yigin = [(kok, iter(komsu.get(kok, ())))]
        while yigin:
            n, it = yigin[-1]
            for m in it:
                if m not in gorulen:
                    gorulen.add(m); yigin.append((m, iter(komsu.get(m, ())))); break
            else:
                sira.append(n); yigin.pop()
    en = set(); atanan = set()
    for kok in reversed(sira):
        if kok in atanan:
            continue
        kume = {kok}; atanan.add(kok); yigin = [kok]
        while yigin:
            for m in ters.get(yigin.pop(), ()):
                if m not in atanan:
                    atanan.add(m); kume.add(m); yigin.append(m)
        if len(kume) > len(en):
            en = kume
    return en


def en_kisa(komsu, bas, olcu):
    """Dijkstra. komsu[a] = [(b, m, sn)]. Dönüş: maliyet ve önceki düğüm sözlükleri."""
    k = 1 if olcu == 'm' else 2
    mal = {bas: 0.}; once = {}; kuyruk = [(0., bas)]
    while kuyruk:
        c, n = heapq.heappop(kuyruk)
        if c > mal[n]:
            continue
        for kayit in komsu.get(n, ()):
            y = c + kayit[k]
            if y < mal.get(kayit[0], math.inf):
                mal[kayit[0]] = y; once[kayit[0]] = n; heapq.heappush(kuyruk, (y, kayit[0]))
    return mal, once


def iz_sur(once, bas, son):
    yol = [son]
    while yol[-1] != bas:
        yol.append(once[yol[-1]])
    return yol[::-1]


def ag_kur(veri, don, ek, ayar, siniflar, kutu, rapor):
    yasak = ek['ayrilmis'] if ek else []
    secim = set(ayar.get('yollar') or ())
    haric = set(ayar.get('haric_yollar') or ())
    cift = set(ayar.get('cift_yon') or ())
    kirp = {int(k): v for k, v in (ayar.get('yol_kirp') or {}).items()}
    grup = {w: ad for ad, ws in (ayar.get('gruplar') or {}).items() for w in ws}
    dugum = {}; kenar = {}; parcalar = []; sayac = collections.Counter()

    def kutuda(p):
        if not kutu:
            return True
        lat, lon = don.cografi(p)
        return kutu[0] <= lat <= kutu[2] and kutu[1] <= lon <= kutu[3]

    for r in veri['yollar']:
        if (secim and r['id'] not in secim) or r['id'] in haric or (not secim and r['sinif'] not in siniflar):
            continue
        etiket = ek['yol'].get(r['id']) if ek else None
        tur = TUR.get((r['sinif'], r['genislik']), TUR_SINIF.get(r['sinif'], 'residential'))
        tek, ters = r['tekyon'], False
        if etiket:
            if etiket.get('highway') in OSM_TUR:
                tur = etiket['highway']
            if etiket.get('access') in ('private', 'no'):
                sayac['özel erişim'] += 1; continue
            ters = etiket.get('oneway') in ('-1', 'reverse')
            tek = ters or etiket.get('oneway') in ('yes', 'true', '1') or etiket.get('junction') in ('roundabout', 'circular')
        if r['id'] in cift:
            tek = ters = False
        n, p = r['noktalar'], r['xy']
        if len(n) != len(p):
            sayac['bozuk yol'] += 1; continue
        if r['id'] in kirp:  # elle: yolun yalnız ilk N noktası
            n, p = n[:kirp[r['id']]], p[:kirp[r['id']]]
        if yasak and any(icinde(q, h) for q in p for h in yasak):
            sayac['ayrılmış alanda'] += 1; continue
        once = len(parcalar)
        for j in range(len(n) - 1):
            a, b = n[j], n[j + 1]
            if a == b or not (kutuda(p[j]) and kutuda(p[j + 1])):
                continue
            parcalar.append((p[j], p[j + 1]))
            cizgi = don.hat(p[j:j + 2])
            dugum[a], dugum[b] = cizgi[0], cizgi[-1]
            kayit = dict(way=r['id'], tur=tur, ad=grup.get(r['id'], r['ad']), m=round(boy(cizgi), 2), hiz=hiz(tur))
            if not ters:
                kenar.setdefault((a, b), dict(a=a, b=b, **kayit, ara=cizgi[1:-1]))
            if ters or not tek:
                kenar.setdefault((b, a), dict(a=b, b=a, **kayit, ara=cizgi[1:-1][::-1]))
        sayac['yol' if len(parcalar) > once else 'kutu dışı'] += 1
    for e in ayar.get('ek_kenar') or ():
        a, b = e['a'], e['b']
        if a in dugum and b in dugum:
            tur = e.get('tur', 'turn')
            kenar[a, b] = dict(a=a, b=b, way=e.get('way', 'EK'), tur=tur, ad=e.get('ad', str(e.get('way', 'EK'))),
                               m=round(uzaklik(dugum[a], dugum[b]), 2), hiz=hiz(tur), ara=[])
            sayac['elle eklenen kenar'] += 1
    komsu = collections.defaultdict(list); ters_k = collections.defaultdict(list)
    for a, b in kenar:
        komsu[a].append(b); ters_k[b].append(a)
    bilesen = en_buyuk_bilesen(list(dugum), komsu, ters_k)
    # Zayıf bileşen sayısı: yol sürekliliği raporu için.
    cevre = collections.defaultdict(set)
    for a, b in kenar:
        cevre[a].add(b); cevre[b].add(a)
    gorulen = set(); parca = 0
    for kok in dugum:
        if kok in gorulen:
            continue
        parca += 1; gorulen.add(kok); yigin = [kok]
        while yigin:
            for m in cevre[yigin.pop()]:
                if m not in gorulen:
                    gorulen.add(m); yigin.append(m)
    secili = [e for (a, b), e in kenar.items() if a in bilesen and b in bilesen]
    tekil = lambda es: round(sum(e['m'] for e in es if e['a'] < e['b'] or (e['b'], e['a']) not in kenar), 1)
    rapor['yol'] = dict(hafif_yol=len(veri['yollar']), islenen_yol=sayac['yol'], atlanan=dict((k, v) for k, v in sayac.items() if k != 'yol'),
                        tum_dugum=len(dugum), tum_yonlu_kenar=len(kenar), tum_tekil_m=tekil(kenar.values()), kopuk_parca=parca,
                        dugum=len(bilesen), yonlu_kenar=len(secili), tekil_m=tekil(secili),
                        yol_sayisi=len({e['way'] for e in secili}), bilesen_orani=round(len(bilesen) / max(1, len(dugum)), 4),
                        tur=dict(collections.Counter(e['tur'] for e in secili).most_common()))
    return {n: dugum[n] for n in dugum if n in bilesen}, secili, sorted(set(dugum) - bilesen), parcalar


# ---------------------------------------------------------------- duraklar
def uzak_sec(adaylar, adet, sabit=(), en_az=0.):
    """En uzak nokta örneklemesi: duraklar ağa yayılır. adaylar: [(us, kayıt)]."""
    secilen = []
    if not adaylar:
        return secilen
    if not sabit:
        mx = sum(a[0][0] for a in adaylar) / len(adaylar); my = sum(a[0][1] for a in adaylar) / len(adaylar)
        ilk = min(adaylar, key=lambda a: uzaklik(a[0], (mx, my)))
        secilen.append(ilk)
    while len(secilen) < adet:
        dolu = [s[0] for s in secilen] + list(sabit)
        en = max(adaylar, key=lambda a: min(uzaklik(a[0], d) for d in dolu))
        if min(uzaklik(en[0], d) for d in dolu) <= en_az:
            break
        secilen.append(en)
    return secilen


def duraklar(veri, detay, don, dugum, kenar, ayar, rapor):
    komsu = collections.defaultdict(list)
    for e in kenar:
        komsu[e['a']].append((e['b'], e['m'], 3.6 * e['m'] / e['hiz']))
    yol_adi = {}
    for e in kenar:
        if e['ad'] and e['tur'] != 'service':
            yol_adi.setdefault(e['a'], e['ad'])
    ag = Izgara(60.)
    for n, p in dugum.items():
        ag.ekle(p, p, n)

    def otur(xy, sinir=35.):
        en = ag.en_yakin(don.nokta(xy), sinir)
        return en and en[1]

    if ayar.get('durak'):
        liste = [dict(kod=z['kod'], ad=z['ad'], id=z['id'], us=dugum[z['id']], kaynak='elle') for z in ayar['durak'] if z['id'] in dugum]
        rapor['durak'] = dict(kaynak='elle', adet=len(liste))
    else:
        alim = {}; teslim = {}
        for p in veri.get('dukkanlar', []):
            n = otur(p['xy'])
            if n is not None and p['tur'] in ALIM:
                alim.setdefault(n, (dugum[n], dict(id=n, ad=ALIM[p['tur']] + (', ' + yol_adi[n] if n in yol_adi else ''), kaynak='dukkan:' + p['tur'])))
        A = uzak_sec(list(alim.values()), 6, en_az=60.)
        # Simgeler (anıt, ibadet yeri, müze) bilerek aday değil: docs/HASSAS_ICERIK.md bunların görev
        # hedefi olmasını yasaklar ve hafif sürüm türleri ayırt etmeye yetmez. Teslimat adayları
        # otobüs durakları ile adlı sokak köşeleridir.
        for p in (detay or {}).get('stops', []):
            n = otur(p['xy'], 25.)
            if n is not None:
                teslim.setdefault(n, (dugum[n], dict(id=n, ad='Durak' + (', ' + yol_adi[n] if n in yol_adi else ''), kaynak='otobus_duragi')))
        for n, p in dugum.items():  # yedek: adlı sokak köşeleri
            if n in yol_adi and len(komsu[n]) >= 3:
                teslim.setdefault(n, (p, dict(id=n, ad=yol_adi[n] + ' köşesi', kaynak='kavsak')))
        for n in [s[1]['id'] for s in A]:
            teslim.pop(n, None)
        T = uzak_sec(list(teslim.values()), 8, sabit=[s[0] for s in A], en_az=60.)
        liste = [dict(kod=('A' if k < len(A) else 'T') + str(k + 1 if k < len(A) else k + 1 - len(A)), ad=z['ad'], id=z['id'], us=us,
                      kaynak=z['kaynak'], taslak=True) for k, (us, z) in enumerate(A + T)]
        rapor['durak'] = dict(kaynak='otomatik taslak', alim=len(A), teslimat=len(T), alim_adayi=len(alim), teslimat_adayi=len(teslim))
    alimlar = [z for z in liste if z['kod'].startswith('A')]; teslimler = [z for z in liste if z['kod'].startswith('T')]
    # Pilot rotalar en kısa metreye, sipariş önerileri en kısa süreye göre (planag.py).
    deneme = []; siparis = []
    sira = [(a, t) for k, a in enumerate(alimlar) for t in teslimler[k % max(1, len(teslimler)):][:1]] + \
           [(t, a) for t, a in zip(teslimler, alimlar[1:] + alimlar[:1])]
    if ayar.get('deneme'):  # elle: [{ad, a, b}] düğüm kimlikleriyle
        sira = [(dict(id=z['a'], kod=z['ad']), dict(id=z['b'], kod='')) for z in ayar['deneme'] if z['a'] in dugum and z['b'] in dugum]
    for a, t in sira[:7]:
        mal, once = en_kisa(komsu, a['id'], 'm')
        if t['id'] in mal and a['id'] != t['id']:
            deneme.append(dict(ad=a['kod'] + ' → ' + t['kod'] if t['kod'] else a['kod'], m=round(mal[t['id']], 2), id=iz_sur(once, a['id'], t['id'])))
    for a in alimlar:
        mal, once = en_kisa(komsu, a['id'], 'sn')
        for t in teslimler:
            if uzaklik(a['us'], t['us']) <= 60 or t['id'] not in mal:
                continue
            yol = iz_sur(once, a['id'], t['id'])
            m = sum(next(k[1] for k in komsu[p] if k[0] == r) for p, r in zip(yol, yol[1:]))
            siparis.append(dict(a=a['kod'], t=t['kod'], m=round(m, 2), sn=round(mal[t['id']], 1)))
    rapor['durak'].update(deneme=len(deneme), siparis=len(siparis))
    return liste, deneme, siparis


# ---------------------------------------------------------------- yerleşim ve binalar
def yerlesim_kur(veri, detay, don, ek, dugum, kenar, ayar, rapor):
    ag = Izgara(60.)
    for n, p in dugum.items():
        ag.ekle(p, p, n)
    yollar = Izgara(60.)
    for e in kenar:
        if e['tur'] != 'pedestrian':
            pts = [dugum[e['a']], *e['ara'], dugum[e['b']]]
            for p, r in zip(pts, pts[1:]):
                yollar.ekle(p, r, e['way'])
    parklar = []
    for p in veri.get('parklar', []):
        iz = don.hat(p['xy'])
        if len(iz) >= 4 and iz[0] == iz[-1]:
            parklar.append(dict(ad=p['ad'], alan=round(alan(iz[:-1]), 1), iz=iz))
    parklar.sort(key=lambda p: -p['alan'])
    sinyal = []
    for z in (detay or {}).get('lights', []):
        us = don.nokta(z['xy'])
        if z['id'] in dugum:
            sinyal.append(dict(osm=z['id'], us=dugum[z['id']]))
        else:
            en = ag.en_yakin(us, 12.)
            if en:
                sinyal.append(dict(osm=z['id'], us=us, dugum=en[1]))
    gecit = [dict(osm=z['id'], us=don.nokta(z['xy'])) for z in (detay or {}).get('crossings', []) if z['id'] in dugum or ag.en_yakin(don.nokta(z['xy']), 12.)]
    otobus = [dict(osm=z['id'], us=don.nokta(z['xy'])) for z in (detay or {}).get('stops', []) if ag.en_yakin(don.nokta(z['xy']), 25.)]
    otopark = []; elle = ayar.get('otopark')
    for z in (ek['otopark'] if ek else []):
        us = don.nokta(z['xy'])
        iz = don.hat(z['halka']) if z['halka'] else None
        if (z['osm'] not in elle) if elle else not any(yollar.en_yakin(p, 60.) for p in [us] + (iz or [])):
            continue
        otopark.append(dict(osm=z['osm'], us=us, alan=iz, m2=round(alan(iz[:-1]), 1) if iz else 0))
    # Elle liste varsa onun sırası (t38_ag.py ilk sekizini P1-P8 sayar), yoksa büyükten küçüğe.
    otopark.sort(key=(lambda z: elle.index(z['osm'])) if elle else (lambda z: -z['m2']))
    ayrilmis = [don.hat(h) for h in (ek['ayrilmis'] if ek else [])]
    # t38_ag.py tek bir dış hat bekler: ağa en yakın alan, eşitlikte büyük olan. Tümü ayrilmis içinde.
    def aga_uzaklik(h):
        return min((ag.en_yakin(p, 400.) or (400.,))[0] for p in h)
    ayrilmis.sort(key=lambda h: (round(aga_uzaklik(h), 0), -alan(h[:-1])))
    y = dict(attribution=ATIF, birim=BIRIM, uretici=URETICI, bolge=veri.get('bolge', ''), bbox=veri['bbox'], donusum=don.kunye(),
             dis=ayrilmis[0] if ayrilmis else [], otopark=[dict(osm=z['osm'], us=z['us'], alan=z['alan']) for z in otopark],
             park=parklar[0]['iz'] if parklar else [], sinyal=sinyal,
             # Aşağıdakiler t38_ag.py'nin bugün okumadığı, şehre özgü sabitlerin yerine geçecek ek alanlardır.
             simge={p['ad']: don.nokta(p['xy']) for p in veri.get('simgeler', [])},
             parklar=parklar, ayrilmis=ayrilmis, gecit=gecit, otobus=otobus,
             sahil=[don.hat(c) for c in veri.get('sahil', [])],
             iskele=[dict(ad=p['ad'], iz=don.hat(p['xy'])) for p in veri.get('iskeleler', [])])
    rapor['yerlesim'] = dict(park=len(parklar), en_buyuk_park_m2=parklar[0]['alan'] if parklar else 0, sinyal=len(sinyal),
                             sinyal_agda=sum('dugum' not in z for z in sinyal), gecit=len(gecit), otobus=len(otobus),
                             otopark=len(otopark), otopark_alanli=sum(bool(z['alan']) for z in otopark),
                             ayrilmis=len(ayrilmis), simge=len(y['simge']), sahil=len(y['sahil']))
    return y


def adaylar_kur(veri, don, ek, dugum, kenar, parcalar, alan_siniri, yakinlik, kutu, rapor):
    # İki dizin. Uzaklık süzgeci gerçek metreyle, işlenen bütün yol parçalarına ölçülür (F1 adaylar.py gibi);
    # kesit payı oyun metresiyle, yalnız ağda kalan kenarlara.
    gercek = Izgara(40.); oyun = Izgara(40.)
    for a, b in parcalar:
        gercek.ekle(a, b, None)
    for e in kenar:
        pts = [dugum[e['a']], *e['ara'], dugum[e['b']]]
        for p, r in zip(pts, pts[1:]):
            oyun.ekle(p, r, e)
    yasak = ek['ayrilmis'] if ek else []
    kayit = []; say = collections.Counter(); kimlikli = 0
    for sira, b in enumerate(veri['binalar']):
        pts = b['xy']
        if len(pts) < 4:
            say['kısa iz'] += 1; continue
        a0 = alan(pts[:-1] if pts[0] == pts[-1] else pts)
        if not alan_siniri[0] <= a0 <= alan_siniri[1]:
            say['alan dışı (m²)'] += 1; continue
        if kutu:
            lat, lon = don.cografi(agirlik_merkezi(pts[:-1]))
            if not (kutu[0] <= lat <= kutu[2] and kutu[1] <= lon <= kutu[3]):
                say['kutu dışı'] += 1; continue
        x0, y0 = min(p[0] for p in pts), min(p[1] for p in pts); x1, y1 = max(p[0] for p in pts), max(p[1] for p in pts)
        en = math.inf
        for c, d, e in gercek.yakin(x0, y0, x1, y1, yakinlik):
            for p, r in zip(pts, pts[1:]):
                m = parca_parca(p, r, c, d)
                if m < en:
                    en = m
            if en == 0:
                break
        if en > yakinlik:
            say['yola uzak'] += 1; continue
        if yasak and any(icinde(agirlik_merkezi(pts[:-1]), h) for h in yasak):
            say['ayrılmış alanda'] += 1; continue
        iz = don.hat(pts)
        merkez = agirlik_merkezi(iz[:-1]); a1 = alan(iz[:-1])
        u0, s0 = min(p[0] for p in iz), min(p[1] for p in iz); u1, s1 = max(p[0] for p in iz), max(p[1] for p in iz)
        yakin = None; bosluk = 99.
        for c, d, e in oyun.yakin(u0, s0, u1, s1, 20.):
            m = min(parca_parca(p, r, c, d) for p, r in zip(iz, iz[1:]))
            if yakin is None or m < yakin[0]:
                yakin = (m, e)
            bosluk = min(bosluk, m - PAY.get(e['tur'], 4.))
        durum = 'uygun'
        if a1 < 18 or min(u1 - u0, s1 - s0) < 2.8:
            durum = 'dar veya bozuk iz'
        elif bosluk < -.01:
            durum = 'kesit çakışması'
        kat = str(b['kat']) if b.get('kat') is not None else None
        k = dict(way=bina_kimligi(pts, ek['bina']) if ek else None, kat=kat, iz=iz, sira=sira, merkez=[round(merkez[0], 2), round(merkez[1], 2)],
                 alan=round(a1, 2), durum=durum, grup=yakin[1]['ad'] if yakin else '', yol=yakin[1]['way'] if yakin else None)
        if kat is None and b.get('yukseklik'):
            k['kat'] = str(max(1, round(b['yukseklik'] / 3.2))); k['kat_kaynak'] = 'yukseklik'
        if b.get('ad'):
            k['ad'] = b['ad']
        kimlikli += k['way'] is not None
        say[durum] += 1
        kayit.append(k)
    rapor['bina'] = dict(hafif_bina=len(veri['binalar']), aday=len(kayit), osm_kimlikli=kimlikli,
                         katli=sum(k['kat'] is not None for k in kayit), kat_yukseklikten=sum('kat_kaynak' in k for k in kayit),
                         toplam_m2=round(sum(k['alan'] for k in kayit), 1), dagilim=dict(say))
    return dict(attribution=ATIF, birim=BIRIM, uretici=URETICI,
                aciklama='OSM cephe ön elemesi. Kat null ise bilinmiyor. way null ise OSM kimliği eşleşmedi; sira hafif sürüm '
                         'binalar dizisindeki yeridir. uygun yalnız ilk geometri süzgecidir.', aday=kayit)


# ---------------------------------------------------------------- yazma
def korumali_klasor(cikis):
    """İzmir'in elle hazırlanmış girdilerinin üstüne yazmayı engeller."""
    osm = (Path(cikis) / 'osm').resolve()
    parcalar = [p.lower() for p in osm.parts]
    try:  # depo içindeyse ilk klasöre bak: Source, Content ve Kaynak oyunun kendi girdileridir
        ilk = osm.relative_to(BURASI.parents[1]).parts[0].lower()
    except (ValueError, IndexError):
        ilk = ''
    if 'genis-izmir' in parcalar or ilk in ('source', 'content', 'kaynak') or \
            any(a == 'maps' and b == 't38' for a, b in zip(parcalar, parcalar[1:])):
        sys.exit('Oyunun kaynak klasörlerine yazılmaz; İzmir girdileri orada. Başka bir --cikis seç: ' + str(osm))
    for ad in ('kurye.json', 'yerlesim.json', 'adaylar.json'):
        f = osm / ad
        if f.exists():
            try:
                if json.load(open(f, encoding='utf-8')).get('uretici') != URETICI:
                    raise ValueError
            except Exception:
                sys.exit(f'{f} bu araçla üretilmemiş. Üstüne yazılmadı. Boş bir --cikis seç.')
    osm.mkdir(parents=True, exist_ok=True)
    return osm


def sha(yol):
    return hashlib.sha256(Path(yol).read_bytes()).hexdigest()


def katmanlar_md(osm, sehir, veri, detay, girdi, ek_kunye, ek, rapor, don):
    b = veri['bbox']; y, n, a = rapor['yol'], rapor['yerlesim'], rapor['bina']
    s = [f'# {veri.get("bolge", sehir)} | şehir dönüştürücü çıktısı', '',
         '© [OpenStreetMap katkıda bulunanları](https://www.openstreetmap.org/copyright) · '
         '[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Türetilmiş veri için aynı atıf ve lisans korunur.',
         f'Kutu güney {b[0]}, batı {b[1]}, kuzey {b[2]}, doğu {b[3]}. Dönüşüm: {don.tur}. Üretici: `{URETICI}/donustur.py`.', '',
         '| Kaynak | Veri saati | Yerel SHA-256 |', '|---|---|---|']
    for yol in girdi:
        saat = (detay or {}).get('timestamp', '') if str(yol).endswith('_detay.json') else ''
        s.append(f'| {Path(yol).name} | {saat} | {sha(yol)} |')
    if ek:
        s.append(f'| Overpass eki ({ek_kunye["kaynak"]}) | {ek["saat"]} | {ek_kunye["sha256"]} |')
    else:
        s.append(f'| Overpass eki | yok | {ek_kunye} |')
    s += ['', '| Çıktı | İçerik |', '|---|---|',
          f'| kurye.json | {y["dugum"]} düğüm, {y["yonlu_kenar"]} yönlü kenar, {y["yol_sayisi"]} OSM yolu, tekil uzunluk {y["tekil_m"]} m. '
          f'Karşılıklı erişilebilir en büyük küme, tüm düğümlerin %{100 * y["bilesen_orani"]:.1f} kadarı. {rapor["durak"].get("alim", 0)} alım, '
          f'{rapor["durak"].get("teslimat", 0)} teslimat ({rapor["durak"]["kaynak"]}). |',
          f'| yerlesim.json | {n["park"]} park, {n["sinyal"]} sinyal, {n["gecit"]} yaya geçidi, {n["otobus"]} otobüs durağı, '
          f'{n["otopark"]} otopark, {n["ayrilmis"]} ayrılmış alan dış hattı, {n["simge"]} simge. |',
          f'| adaylar.json | {a["aday"]} bina izi, {a["katli"]} tanesinde kat bilgisi, {a["osm_kimlikli"]} tanesinde OSM kimliği. |', '',
          '* `durak`, `deneme` ve `siparis` otomatik taslaktır. Adresleri şehri tanıyan biri seçmeli.',
          '* Ayrılmış (askeri) alanların yalnız dış hattı tutulur. İçlerindeki yol ve binalar çıktıya alınmaz.',
          '* Ham Overpass yanıtı `.cache/` altında kalır, commit edilmez. Bu klasörü de Content veya pakete kopyalama.', '']
    (osm / 'KATMANLAR.md').write_text('\n'.join(s), encoding='utf-8')


def main():
    ap = argparse.ArgumentParser(description='Hafif sürüm şehir verisini t38_ag.py girdisine çevirir.')
    ap.add_argument('sehir_json', help='lite/public/data/<sehir>.json')
    ap.add_argument('--detay', help='<sehir>_detay.json (varsayılan: aynı klasörde)')
    ap.add_argument('--cikis', help='çıktı klasörü; dosyalar <cikis>/osm altına yazılır')
    ap.add_argument('--cevrimdisi', action='store_true', help='Overpass ekini isteme, yalnız önbellek varsa kullan')
    ap.add_argument('--ek', help='daha önce indirilmiş ham Overpass eki')
    ap.add_argument('--yenile', action='store_true', help='Overpass ekini önbelleğe rağmen yeniden indir')
    ap.add_argument('--donusum', help='DBS tablolu yerlesim.json; yalnız eski İzmir koordinatları için')
    ap.add_argument('--olcek', type=float, default=1., help='düz dönüşümde ölçek (varsayılan 1, gerçek metre)')
    ap.add_argument('--merkez', default='0,0', help='oyun (0,0) noktası, hafif sürüm metresiyle x,y')
    ap.add_argument('--siniflar', default='ana,cadde,sokak,yaya,servis', help='ağa alınacak hafif sürüm yol sınıfları')
    ap.add_argument('--kutu', help='yalnız bu alt kutuyu işle: güney,batı,kuzey,doğu')
    ap.add_argument('--ayar', help='elle tamamlama dosyası (yollar, haric_yollar, cift_yon, yol_kirp, gruplar, ek_kenar, durak, deneme, otopark)')
    ap.add_argument('--bina-uzaklik', type=float, default=16., help='bina izinin ağa en çok uzaklığı, gerçek metre')
    ap.add_argument('--bina-alan', default='42,2800', help='bina izi alan sınırları, gerçek m²')
    a = ap.parse_args()

    yol = Path(a.sehir_json)
    veri = json.load(open(yol, encoding='utf-8'))
    for k in ('bbox', 'dugumler', 'yollar', 'binalar'):
        if k not in veri:
            sys.exit(f'{yol} hafif sürüm şehir dosyası değil: {k} alanı yok.')
    if 'OpenStreetMap' not in str(veri.get('kaynak', '')):
        sys.exit('Kaynak alanında OpenStreetMap atfı yok. ODbL atfı olmayan veri dönüştürülmez.')
    sehir = yol.stem
    if not re.fullmatch(r'[a-z][a-z0-9_-]*', sehir):
        sys.exit('Dosya adı küçük ASCII harfle başlamalı (TRA_CITY kuralı).')
    dyol = Path(a.detay) if a.detay else yol.with_name(sehir + '_detay.json')
    detay = json.load(open(dyol, encoding='utf-8')) if dyol.exists() else None
    if detay is None:
        print(f'uyarı: {dyol.name} yok. Sinyal, geçit ve otobüs durağı boş kalacak.')
    osm = korumali_klasor(a.cikis or BURASI / 'cikti' / sehir)
    ayar = json.load(open(a.ayar, encoding='utf-8')) if a.ayar else {}
    kutu = tuple(map(float, a.kutu.split(','))) if a.kutu else None
    don = Dbs(veri, a.donusum) if a.donusum else Duz(veri, a.olcek, tuple(map(float, a.merkez.split(','))))

    ham, kunye = ek_getir(veri, sehir, a.ek, a.cevrimdisi, a.yenile)
    ek = ek_ayir(ham, don) if ham else None
    if not ek:
        print('uyarı:', kunye, '| yol türü tablodan, tek yön yalnız oneway=yes; otopark, ayrılmış alan ve bina kimliği boş.')
    rapor = dict(sehir=sehir, bolge=veri.get('bolge', ''), bbox=veri['bbox'], donusum=don.kunye(),
                 ek=kunye if ek else dict(yok=str(kunye)))
    dugum, kenar, disarida, parcalar = ag_kur(veri, don, ek, ayar, set(a.siniflar.split(',')), kutu, rapor)
    if len(dugum) < 2:
        sys.exit('Karşılıklı erişilebilir yol ağı kurulamadı. Sınıf, kutu ve ayar seçimini denetle.')
    durak, deneme, siparis = duraklar(veri, detay, don, dugum, kenar, ayar, rapor)
    yer = yerlesim_kur(veri, detay, don, ek, dugum, kenar, ayar, rapor)
    aday = adaylar_kur(veri, don, ek, dugum, kenar, parcalar, tuple(map(float, a.bina_alan.split(','))), a.bina_uzaklik, kutu, rapor)
    kurye = dict(attribution=ATIF, birim=BIRIM, uretici=URETICI,
                 aciklama='Hafif sürüm verisinden otomatik kurye ağ taslağı. Her yön ayrı kayıt. dugum anahtarı OSM düğüm kimliği. '
                          'Hızlar plan varsayımı. durak, deneme ve siparis taslaktır; adresler yol merkezinde.',
                 dugum={str(k): v for k, v in dugum.items()}, kenar=kenar, disarida=disarida, durak=durak, deneme=deneme, siparis=siparis)
    yaz = lambda ad, d: (osm / ad).write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    yaz('kurye.json', kurye); yaz('yerlesim.json', yer); yaz('adaylar.json', aday)
    rapor['boyut_bayt'] = {ad: (osm / ad).stat().st_size for ad in ('kurye.json', 'yerlesim.json', 'adaylar.json')}
    (osm / 'rapor.json').write_text(json.dumps(rapor, ensure_ascii=False, indent=1), encoding='utf-8')
    katmanlar_md(osm, sehir, veri, detay, [yol] + ([dyol] if detay else []), kunye, ek, rapor, don)
    y, b, n = rapor['yol'], rapor['bina'], rapor['yerlesim']
    print(f'{sehir}: {y["yol_sayisi"]} yol, {y["dugum"]} düğüm, {y["yonlu_kenar"]} yönlü kenar, tekil {y["tekil_m"]} m '
          f'(en büyük küme %{100 * y["bilesen_orani"]:.1f}, kopuk parça {y["kopuk_parca"]})')
    print(f'  bina adayı {b["aday"]} / {b["hafif_bina"]}, kat bilgili {b["katli"]}, OSM kimlikli {b["osm_kimlikli"]}')
    print(f'  park {n["park"]}, sinyal {n["sinyal"]}, geçit {n["gecit"]}, otopark {n["otopark"]}, ayrılmış alan {n["ayrilmis"]}, '
          f'durak {len(durak)}, pilot {len(deneme)}, sipariş {len(siparis)}')
    print('  yazıldı:', osm)


if __name__ == '__main__':
    main()
