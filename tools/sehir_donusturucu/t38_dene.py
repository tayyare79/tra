#!/usr/bin/env python3
"""Scripts/t38_ag.py'yi DEĞİŞTİRMEDEN, başka bir girdi klasörüyle yalnız Python tarafında dener.

t38_ag.py girdi yolunu kendi konumundan türetir (parents[1]/Source/Maps/t38) ve ortam
değişkeni okumaz. Bu yüzden betiğin bayt bayt aynı kopyası gölge bir kök klasöre konur:

  <golge>/Scripts/t38_ag.py                  kopya (SHA-256 denetlenir)
  <golge>/Source/Maps/t38/*.json             denenecek girdi
  <golge>/Source/Kordon/Private/Uzanti.inl   betiğin okuduğu İzmir kıyı uzantısı

Betiğin yazdığı GenisVeri.inl ve work/ çıktıları da gölgede kalır. Unreal açılmaz, depodaki
hiçbir dosyaya yazılmaz. Python 3.13+, Shapely 2.2, NetworkX gerekir.

  python3 t38_dene.py --girdi ../../Source/Maps/t38 --kontrol     # İzmir: kurulu tabloyla aynı mı
  python3 t38_dene.py --girdi cikti/karsiyaka/osm                 # başka şehir: nerede duruyor
"""
import argparse, hashlib, os, re, shutil, subprocess, sys, time
from pathlib import Path

BURASI = Path(__file__).resolve().parent
KOK = BURASI.parents[1]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def tablolar(yol):
    """GenisVeri.inl içindeki her tablonun satır sayısı."""
    r = {}; ad = None
    for s in Path(yol).read_text(encoding='utf-8').splitlines():
        m = re.match(r'constexpr int (\w+)\[\]', s)
        if m:
            ad = m.group(1); r[ad] = 0
        elif ad and s.startswith('{'):
            r[ad] += s.count('{')
    return r


def main():
    ap = argparse.ArgumentParser(description='t38_ag.py gölge kökte deneme çalıştırması')
    ap.add_argument('--girdi', required=True, help='kurye.json, yerlesim.json, adaylar.json klasörü')
    ap.add_argument('--betik', default=str(KOK / 'Scripts/t38_ag.py'))
    ap.add_argument('--golge', help='gölge kök (varsayılan: deneme/golge-<girdi adı>)')
    ap.add_argument('--kontrol', action='store_true', help='kurulu GenisVeri.inl ile bayt eşitliğini sına (T38_KONTROL)')
    ap.add_argument('--python', default=sys.executable)
    ap.add_argument('--sure', type=int, default=1500, help='zaman aşımı, saniye')
    a = ap.parse_args()
    girdi = Path(a.girdi).resolve(); betik = Path(a.betik).resolve()
    ad = girdi.parent.name if girdi.name == 'osm' else girdi.name
    golge = Path(a.golge).resolve() if a.golge else BURASI / 'deneme' / ('golge-' + ad)
    if KOK not in golge.parents or 'deneme' not in golge.parts:
        sys.exit('Gölge kök depo içindeki bir deneme/ klasöründe olmalı.')
    if golge.exists():
        shutil.rmtree(golge)
    for alt in ('Scripts', 'Source/Maps/t38', 'Source/Kordon/Private'):
        (golge / alt).mkdir(parents=True)
    kopya = golge / 'Scripts/t38_ag.py'
    shutil.copyfile(betik, kopya)
    assert sha(kopya) == sha(betik)
    for f in ('kurye', 'yerlesim', 'adaylar'):
        shutil.copyfile(girdi / (f + '.json'), golge / 'Source/Maps/t38' / (f + '.json'))
    ozel = betik.parents[1] / 'Source/Kordon/Private'
    shutil.copyfile(ozel / 'Uzanti.inl', golge / 'Source/Kordon/Private/Uzanti.inl')
    ortam = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    ortam.pop('T38_KONTROL', None)
    if a.kontrol:
        shutil.copyfile(ozel / 'GenisVeri.inl', golge / 'Source/Kordon/Private/GenisVeri.inl')
        ortam['T38_KONTROL'] = '1'
    print(f'betik  {betik.name} sha256 {sha(betik)[:16]} (kopya aynı)')
    print(f'girdi  {girdi}')
    print(f'gölge  {golge}')
    t = time.time()
    try:
        r = subprocess.run(['nice', '-n', '15', a.python, '-B', str(kopya)], cwd=golge, env=ortam,
                           capture_output=True, text=True, timeout=a.sure)
        kod, cikti, hata = r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired as ex:
        kod, cikti, hata = -1, ex.stdout or '', f'zaman aşımı ({a.sure} sn)'
        if isinstance(cikti, bytes):
            cikti = cikti.decode('utf-8', 'replace')
    sure = time.time() - t
    (golge / 'cikti.log').write_text(cikti + '\n--- stderr ---\n' + hata, encoding='utf-8')
    satirlar = cikti.strip().splitlines()
    print(f'süre   {sure:.0f} sn, çıkış kodu {kod}, {len(satirlar)} çıktı satırı')
    for s in satirlar[-6:]:
        print('  |', s[:160])
    if kod == 0:
        inl = golge / 'Source/Kordon/Private/GenisVeri.inl'
        if a.kontrol:
            print('SONUÇ  geçti: üretilen tablo kurulu GenisVeri.inl ile bayt bayt aynı')
        else:
            print(f'SONUÇ  geçti: GenisVeri.inl yazıldı, {inl.stat().st_size / 1e6:.2f} MB, sha256 {sha(inl)[:16]}')
            yeni, kurulu = tablolar(inl), tablolar(ozel / 'GenisVeri.inl')
            print('  tablo satırları, kurulu > yeni: ' + ', '.join(f'{k} {kurulu.get(k, 0)} > {v}' for k, v in yeni.items()))
        return 0
    kaynak = betik.read_text(encoding='utf-8').splitlines()
    izler = re.findall(r'File "([^"]+)", line (\d+)', hata)
    yer = [int(n) for f, n in izler if Path(f).name == 't38_ag.py']
    son = hata.strip().splitlines()[-1] if hata.strip() else ''
    print('SONUÇ  durdu:', son[:300])
    if yer:
        n = yer[-1]
        print(f'  t38_ag.py satır {n}: {kaynak[n - 1].strip()[:200]}')
    print('  tam günlük:', golge / 'cikti.log')
    return 1


if __name__ == '__main__':
    sys.exit(main())
