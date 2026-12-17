"""Verify the staged files, budget and platform separation. No deployment."""
from pathlib import Path
import csv,sys,json,re,subprocess
from doku import W,guard
guard()
site=Path('../tra-gece')
def size(folder):
    return sum(p.stat().st_size for p in folder.rglob('*') if p.is_file() and not p.is_symlink())
def expected(path):
    names={p.name for p in path.glob('*.uasset')}
    assert sum(p.startswith('SM_') for p in names)==55
    return names
def clean(text):
    assert not re.search(r'(?i)(/t48/|/t47/|/streetview/|/googlemaps/|Kaynak/Referans|googleusercontent.com/maps|\.bgra\b)',text)
def mac():
    app=Path('Paket/Mac/Kordon.app')
    subprocess.run(['codesign','--verify','--deep','--strict',app],check=True)
    assert len(list(Path('work').glob('package-[0-9]*.app')))<=2
    text=Path('work/UAT/Logs/PrePak_Mac_UFSFiles.txt').read_text()
    clean(text)
    assert 'Genis/T49Web' not in text
    assets=set(re.findall(r'Genis/T49/(\w+\.uasset)',text))
    assert assets==expected(Path('Content/Genis/T49')) and len(assets)==88,(len(assets),assets)
    assert (app.parent/'LISANSLAR.md').read_bytes()==Path('LISANSLAR.md').read_bytes()
    return dict(bytes=size(app),files=len(assets))
def web(v):
    home=site/('yayin-'+v)
    data=site/'work'/v/'containers.csv'
    clean(data.read_text())
    folder='Kordon/Content/Genis/T49Web/'
    with data.open() as src:rows=list(csv.DictReader(src,skipinitialspace=True))
    assert not any('/Genis/T49/' in r['Filename'] for r in rows)
    assets={r['Filename'].split(folder)[1]:r['Hash'] for r in rows if folder in r['Filename'] and r['Filename'].endswith('.uasset')}
    assert len(assets)==59 and set(assets)==expected(Path('../izmir-kurye-web/Content/Genis/T49Web'))
    # Resident atlas mips are inline. With regular BC1 compression the full
    # colour chain uses ~1.4 MB and the masks ~350 KB before pak compression.
    assert '-notexturestreaming' not in (home/'index.html').read_text().lower()
    for key,minimum in [('Atlas_D',1398000),('Atlas_ORM',349000)]:
        chunks=[r for r in rows if folder+key+'.' in r['Filename']]
        assert len(chunks)==1 and chunks[0]['Filename'].endswith('.uasset'),key
        assert int(chunks[0]['Size'])>=minimum,(key,chunks[0]['Size'])
    assert 'M_Dalga.uasset' in assets
    assert 'Plaster007' in (home/'lisanslar.txt').read_text()
    n=size(home)
    assert n==json.loads((site/f'work/boyut-{v}.json').read_text())['stored'] and n<=350000000
    return dict(bytes=n,files=len(assets),room=350000000-n),assets
if __name__=='__main__':
    data=dict(mac=mac())
    if 'mac' not in sys.argv:
        data['t38'],one=web('t38')
        data['t38-anitli'],two=web('t38-anitli')
        assert one==two
        (W/'boyutlar.json').write_text(json.dumps(data,indent=2)+'\n')
    print(data)
