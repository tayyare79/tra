#!/usr/bin/env python3
"""Dönüştürücü çıktısını elle hazırlanmış bir t38 girdi klasörüyle karşılaştırır.

  python3 dogrula.py --eski Source/Maps/t38 --yeni cikti/izmir/osm
  python3 dogrula.py --eski Source/Maps/t38 --ayar-yaz izmir_secim.json

İkinci biçim eski kurye.json içindeki elle seçimi (yollar, çift yön, kurgu kenar, duraklar)
donustur.py --ayar dosyası olarak yazar. Ayak izi örtüşmesi için Shapely 2 gerekir.
© OpenStreetMap katkıda bulunanları, ODbL 1.0.
"""
import argparse, collections, json, statistics, sys
from pathlib import Path


def oku(klasor, ad):
    return json.load(open(Path(klasor) / (ad + '.json'), encoding='utf-8'))


def ag_ozeti(k):
    cift = {(e['a'], e['b']) for e in k['kenar']}
    tekil = sum(e['m'] for e in k['kenar'] if e['a'] < e['b'] or (e['b'], e['a']) not in cift)
    return dict(yol=len({e['way'] for e in k['kenar']}), dugum=len(k['dugum']), yonlu_kenar=len(k['kenar']), tekil_m=round(tekil, 1))


def ayar_yaz(eski, hedef):
    k = oku(eski, 'kurye')
    yollar = sorted({e['way'] for e in k['kenar'] if isinstance(e['way'], int)})
    cift = {(e['a'], e['b']) for e in k['kenar']}
    kurgu = [dict(a=e['a'], b=e['b'], way=e['way'], tur=e['tur'], ad=e['ad']) for e in k['kenar'] if not isinstance(e['way'], int)]
    ayar = dict(aciklama='Eski girdilerdeki elle seçim. cift_yon: OSM tek yön etiketine rağmen iki yönlü sürülen yollar. '
                         'yol_kirp: yalnız ilk N noktası kullanılan yollar. İkisi de oyun kararıdır, elle doldur.',
                yollar=yollar, cift_yon=[], yol_kirp={}, ek_kenar=kurgu,
                gruplar={ad: sorted({e['way'] for e in k['kenar'] if e['ad'] == ad and isinstance(e['way'], int)})
                         for ad in sorted({e['ad'] for e in k['kenar']})},
                durak=[dict(kod=z['kod'], ad=z['ad'], id=z['id']) for z in k['durak']],
                deneme=[dict(ad=z['ad'], a=z['id'][0], b=z['id'][-1]) for z in k.get('deneme', [])],
                otopark=[z['osm'] for z in oku(eski, 'yerlesim').get('otopark', [])])
    Path(hedef).write_text(json.dumps(ayar, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'{hedef}: {len(yollar)} yol, {len(kurgu)} kurgu kenar, {len(ayar["durak"])} durak')


def dagilim(xs):
    xs = sorted(xs)
    if not xs:
        return dict(adet=0)
    return dict(adet=len(xs), ortanca=round(statistics.median(xs), 3), p95=round(xs[int(.95 * (len(xs) - 1))], 3), en_buyuk=round(xs[-1], 3))


def karsilastir(eski, yeni):
    r = {}
    ke, ky = oku(eski, 'kurye'), oku(yeni, 'kurye')
    r['yol_eski'], r['yol_yeni'] = ag_ozeti(ke), ag_ozeti(ky)
    we = {e['way'] for e in ke['kenar']}; wy = {e['way'] for e in ky['kenar']}
    ee = {(e['a'], e['b']): e for e in ke['kenar']}; ey = {(e['a'], e['b']): e for e in ky['kenar']}
    ortak = [k for k in ee if k in ey]
    ne, ny = ke['dugum'], ky['dugum']
    kayma = [((ne[n][0] - ny[n][0]) ** 2 + (ne[n][1] - ny[n][1]) ** 2) ** .5 for n in ne if n in ny]
    m_e = sum(ee[k]['m'] for k in ortak); m_y = sum(ey[k]['m'] for k in ortak)
    yalniz_eski = collections.Counter(str(ee[k]['way']) for k in ee if k not in ey)
    r['yol_ortak'] = dict(
        yol=len(we & wy), yalniz_eski_yol=sorted(map(str, we - wy)), yalniz_yeni_yol=len(wy - we),
        dugum=len(kayma), dugum_orani=round(len(kayma) / len(ne), 4), dugum_kaymasi_m=dagilim(kayma),
        yonlu_kenar=len(ortak), kenar_orani=round(len(ortak) / len(ee), 4),
        ortak_kenar_m_eski=round(m_e, 1), ortak_kenar_m_yeni=round(m_y, 1), uzunluk_orani=round(m_y / m_e, 4) if m_e else None,
        kenar_boy_farki_m=dagilim([abs(ee[k]['m'] - ey[k]['m']) for k in ortak]),
        tur_ayni=sum(ee[k]['tur'] == ey[k]['tur'] for k in ortak), hiz_ayni=sum(ee[k]['hiz'] == ey[k]['hiz'] for k in ortak),
        eskide_olup_yenide_olmayan_kenar=dict(yalniz_eski.most_common()),
        yenide_fazla_kenar_ortak_yollarda=sum(1 for k in ey if k not in ee and ey[k]['way'] in we))
    de = {z['kod']: z for z in ke['durak']}; dy = {z['kod']: z for z in ky['durak']}
    r['durak'] = dict(eski=len(de), yeni=len(dy), ayni_dugum=sum(de[k]['id'] == dy[k]['id'] for k in de if k in dy))
    se = {(z['a'], z['t']): z for z in ke.get('siparis', [])}; sy = {(z['a'], z['t']): z for z in ky.get('siparis', [])}
    if r['durak']['ayni_dugum'] == len(de):
        cift = [k for k in se if k in sy]
        r['siparis'] = dict(eski=len(se), yeni=len(sy), ortak=len(cift),
                            m_farki=dagilim([abs(se[k]['m'] - sy[k]['m']) for k in cift]),
                            m_orani=round(sum(sy[k]['m'] for k in cift) / sum(se[k]['m'] for k in cift), 4) if cift else None)
    ye, yy = oku(eski, 'yerlesim'), oku(yeni, 'yerlesim')
    pe_ = {z['ad']: z for z in ke.get('deneme', [])}; py_ = {z['ad']: z for z in ky.get('deneme', [])}
    if set(pe_) & set(py_):
        r['deneme'] = dict(eski=len(pe_), ortak=len(set(pe_) & set(py_)), ayni_dugum_dizisi=sum(pe_[k]['id'] == py_[k]['id'] for k in pe_ if k in py_),
                           m_farki=dagilim([abs(pe_[k]['m'] - py_[k]['m']) for k in pe_ if k in py_]))
    se_ = {z['osm']: z['us'] for z in ye.get('sinyal', [])}; sy_ = {z['osm']: z['us'] for z in yy.get('sinyal', [])}
    r['sinyal'] = dict(eski=len(se_), yeni=len(sy_), ortak=len(set(se_) & set(sy_)),
                       kayma_m=dagilim([((se_[k][0] - sy_[k][0]) ** 2 + (se_[k][1] - sy_[k][1]) ** 2) ** .5 for k in se_ if k in sy_]))
    oe = {z['osm'] for z in ye.get('otopark', [])}; oy = {z['osm'] for z in yy.get('otopark', [])}
    r['otopark'] = dict(eski=len(oe), yeni=len(oy), ortak=len(oe & oy), yalniz_eski=sorted(oe - oy))
    ae, ay = oku(eski, 'adaylar')['aday'], oku(yeni, 'adaylar')['aday']
    ie = {f['way']: f for f in ae}; iy = {f['way']: f for f in ay if f['way'] is not None}
    ortak = [w for w in ie if w in iy]
    r['bina'] = dict(eski=len(ae), yeni=len(ay), yeni_kimlikli=len(iy), ortak_kimlik=len(ortak), kimlik_orani=round(len(ortak) / len(ae), 4),
                     kat_eski=sum(f['kat'] is not None for f in ae), kat_ayni=sum(str(ie[w]['kat']) == str(iy[w]['kat']) for w in ortak))
    try:
        import shapely as sh
        from shapely.geometry import Polygon
        from shapely.ops import unary_union
    except ImportError:
        r['bina']['ortusme'] = 'Shapely yok, geometri karşılaştırması atlandı'
        return r

    def cokgen(iz):
        p = Polygon(iz)
        return p if p.is_valid else p.buffer(0)

    pe = {w: cokgen(ie[w]['iz']) for w in ie}; py = [cokgen(f['iz']) for f in ay]
    agac = sh.STRtree(py)
    iou = []; kimlikli_iou = []
    for w, p in pe.items():
        en = 0.
        for i in agac.query(p, predicate='intersects'):
            b = p.union(py[i]).area
            en = max(en, p.intersection(py[i]).area / b if b else 0.)
        iou.append(en)
        if w in iy:
            q = cokgen(iy[w]['iz']); b = p.union(q).area
            kimlikli_iou.append(p.intersection(q).area / b if b else 0.)
    ue, uy = unary_union(list(pe.values())), unary_union(py)
    kesisim = ue.intersection(uy).area
    r['bina']['ortusme'] = dict(
        eski_izlerin_en_iyi_iou=dict(ortalama=round(statistics.mean(iou), 4), ortanca=round(statistics.median(iou), 4),
                                     iou_090=sum(x >= .9 for x in iou), iou_050=sum(x >= .5 for x in iou), eslesmeyen=sum(x == 0 for x in iou)),
        ayni_kimlikte_iou=dict(adet=len(kimlikli_iou), ortalama=round(statistics.mean(kimlikli_iou), 4) if kimlikli_iou else None,
                               en_kucuk=round(min(kimlikli_iou), 4) if kimlikli_iou else None),
        eski_toplam_m2=round(ue.area, 1), kesisim_m2=round(kesisim, 1), eski_alanin_kapsanan_orani=round(kesisim / ue.area, 4))
    if ye.get('park') and yy.get('park'):
        a, b = cokgen(ye['park']), cokgen(yy['park'])
        r['park'] = dict(eski_m2=round(a.area, 1), yeni_m2=round(b.area, 1), iou=round(a.intersection(b).area / a.union(b).area, 4))
    if ye.get('dis') and yy.get('ayrilmis'):
        a = cokgen(ye['dis']); b = unary_union([cokgen(h) for h in yy['ayrilmis']])
        r['dis'] = dict(eski_m2=round(a.area, 1), yeni_m2=round(b.area, 1), eski_alanin_kapsanan_orani=round(a.intersection(b).area / a.area, 4))
    return r


def main():
    ap = argparse.ArgumentParser(description='Dönüştürücü çıktısını eski t38 girdileriyle karşılaştırır.')
    ap.add_argument('--eski', required=True, help='kurye.json, yerlesim.json, adaylar.json içeren elle hazırlanmış klasör')
    ap.add_argument('--yeni', help='donustur.py çıktısı (<cikis>/osm)')
    ap.add_argument('--ayar-yaz', help='eski elle seçimi donustur.py --ayar dosyası olarak yaz ve çık')
    ap.add_argument('--json', help='sonucu bu dosyaya da yaz')
    a = ap.parse_args()
    if a.ayar_yaz:
        return ayar_yaz(a.eski, a.ayar_yaz)
    if not a.yeni:
        sys.exit('--yeni gerekli.')
    r = karsilastir(a.eski, a.yeni)
    metin = json.dumps(r, ensure_ascii=False, indent=1)
    print(metin)
    if a.json:
        Path(a.json).write_text(metin, encoding='utf-8')


if __name__ == '__main__':
    main()
