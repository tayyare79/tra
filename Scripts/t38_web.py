"""F4 için web cook girdilerini yeni bir yerel çalışma klasörüne çıkar.

Bu araç web projesine yazmaz. Hedef klasör önceden bulunmamalı.
python3 Scripts/t38_web.py MAC_PROJESI YENI_KLASOR
"""
from pathlib import Path
from hashlib import sha256
import json,shutil,sys
base=Path(__file__).resolve().parents[1]
if not (base/'Browser').is_dir():base=base.parent/'tra'
mac=Path(sys.argv[1]).resolve()
target=Path(sys.argv[2]).resolve()
assert (mac/'Kordon.uproject').is_file() and (base/'Browser').is_dir()
assert not target.exists()
assets={
 'Modeller':'AydinlatmaBank Babalar Cephe6 Cephe13 Cephe20 OSMYapilar',
 'Sokak':'KordonTente IskeleYeni OtoInci OtoDenim OtoVisne OtoTaksi',
 'V6':'BlokGundogdu BlokCumhuriyet BlokBulvar BlokKonak',
 'Genis':'Cinar Gar GarYazi GarSiva KordonOtu Kulube Levha0 Levha1 Levha2 Levha3 Levha4 Lozan Montro Eylul Parasut Kafe Yuzey'
}
assets['Genis']+=' '+' '.join('Kat'+str(n)for n in range(14))+' '+' '.join('Dukkan'+str(n)for n in range(20))
assets['Genis']+=' Dograma Pruva Klima Canak Menu Aski0 Aski1 Aski2 Aski3 Aski4 SaksiEv Pano Ilan Konteyner MotorEv SkuterEv Oturma0 Oturma1 Sofra Fincan Klasik Katamaran Halat Kopru'
# t41 gerçekçilik: dört CC0 türevi doku, hasar malzemesi ve eskimiş doğrama örneği.
assets['Genis']+=' T41_Asfalt T41_Siva T41_Hasar T41_Maske ZeminHasar DogramaEski'
assets['Genis']+=' Ten UzakTen EsikTen Bekle0 Bekle1 Bekle2 Bekle3 Gevrek Bavul0 Bavul1 Bavul2 Olta Kova SehirBisikleti Aynakol OtoKapi0 OtoKapi1 OtoKapi2 OtoKapi3'
files=[(mac,Path('Content')/k/(n+'.uasset'))for k,names in assets.items()for n in names.split()]
# The Mac cook must never contain the low-poly alternate asset tree.
web=mac.parent/'izmir-kurye-web'
atlas=sorted((web/'Content/Genis/T49Web').glob('*.uasset'))
assert len(atlas)==59 and sum(p.name.startswith('SM_') for p in atlas)==55
files.extend((web,p.relative_to(web)) for p in atlas)
files.append((base,Path('Source/Kordon/Kordon.Build.cs')))
files.append((base,Path('Config/Wasm/WasmDeviceProfiles.ini')))
for folder,names in {
 'Private':'Genis.cpp Genis.h GenisTest.cpp GenisTablo.h GenisVeri.inl Mahalle.cpp Esnaf.inl Doku.inl T41.inl T41Veri.inl T42.inl T49.inl T49Veri.inl T49View.inl T47.inl T49Surus.inl Vapur.cpp Sehir.cpp MahalleAkim.cpp Blok.inl Kiyi.inl Cim.cpp Gecit.cpp Kalabalik.cpp Kompakt.cpp KuryeGameMode.cpp KuryeHUD.cpp KuryeMotor.cpp KuryeSokak.cpp Rota.cpp Teras.cpp Gunluk.inl Gunluk.cpp SemtTen.cpp SemtTen.h Tepki.cpp SokakKarar.cpp Trafik.cpp',
 'Public':'KuryeGameMode.h KuryeSes.h KuryeMotor.h KuryeSokak.h'
}.items():
 # Yerel web sürümü Mac ile aynı şehir seslerini kullanır. KuryeSes.cpp
 # web kopyasında kalır, başlık ise web arayüzünü ve yeni gemileri içerir.
 files.extend((mac if f=='Sehir.cpp' else base,Path('Source/Kordon')/folder/f)for f in names.split())
assert all((root/p).is_file() for root,p in files)
manifest={}
for root,p in files:
 f=target/p
 f.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(root/p,f)
 manifest[str(p)]=sha256(f.read_bytes()).hexdigest()
assert len(manifest)==len(files)
(target/'t38-f4.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(len(files),'dosya. DefaultGame.ini içinde /Game/Genis AlwaysCook satırını da eşle.')
