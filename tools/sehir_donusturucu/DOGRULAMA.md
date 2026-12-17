# Doğrulama: İzmir ve Karşıyaka denemesi

> Converts the lite İzmir data and compares it with the hand-built İzmir inputs of the main game, then runs the unmodified `t38_ag.py` on the result. Also records the Karşıyaka trial and what `t38_ag.py` needs before it can build another city.

16 Aralık 2026. © [OpenStreetMap katkıda bulunanları](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

## Özet

- Aynı elle seçim verildiğinde dönüştürücü, İzmir'in elle hazırlanmış ağını birebir kuruyor: **98/98 yol, 523/523 düğüm, 714/714 yönlü kenar**, uzunluk oranı **1,0004**.
- Bina izlerinin **%97,6'sı** (662/678) aynı OSM kimliğiyle geliyor; aynı kimlikte ortalama örtüşme (IoU) **0,9905**, eski toplam alanın **%95,1'i** kapsanıyor. Eksik 16 izin hepsi hafif sürüm kutusunun dışında.
- Dönüştürülmüş İzmir verisi **değiştirilmemiş** `t38_ag.py`'den baştan sona geçiyor ve 27 tablonun 16'sında satır sayısı kurulu tabloyla aynı.
- `t38_ag.py` başka bir girdi klasörünü ortam değişkeni ya da parametreyle **okuyamıyor**. Başka şehirde satır 67'de duruyor. Gereken değişiklikler son bölümde; betiğe dokunulmadı.

## Yöntem

Karşılaştırma tabanı depodaki `Source/Maps/t38/` (`kurye.json` bakımcı kopyasıyla aynı). Hafif sürüm girdisi `lite/public/data/izmir.json` ve `izmir_detay.json` (veri saati 2026-12-14T12:22:35Z). Overpass eki 2026-12-16T15:55:14Z, `overpass-api.de`. Ana oyunun ham katmanları 2026-12-15 tarihli.

İzmir'in oyun koordinatları sıkıştırılmış olduğu için iki tarafı aynı düzleme getirmek gerekir. Dönüştürücüye `--donusum` ile bakımcı kopyasındaki `yerlesim.json` (DBS tablosu) verildi. Bu dosya depoda yok; onsuz yalnız kimlik ve sayı karşılaştırması yapılabilir.

İki çalıştırma var:

1. **Tam kutu, otomatik.** Hiçbir elle girdi yok. Hafif sürüm kutusundaki bütün yollar ve binalar.
2. **Aynı seçim.** Eski girdilerdeki elle kararlar `--ayar` dosyasıyla verildi: 99 OSM yolu (97'si ağda; 222445008 ve 1411468841 F1 seçiminde olup ağa girmeyen, yalnız bina süzgecinde ölçülen iki yol), L1 kurgu dönüşü, iki yönlü kıyı (762695316), kıyının ilk 30 noktası, 21 yol grubu adı, 14 durak, 7 pilot ucu, 8 otopark. Bunlar veri değil tasarım kararıdır. `dogrula.py --ayar-yaz` dosyayı eski girdilerden çıkarır; `cift_yon`, `yol_kirp` ve ağa girmeyen iki yol elle eklendi.

```sh
python3 tools/sehir_donusturucu/donustur.py lite/public/data/izmir.json --donusum <bakımcı yerlesim.json> --cikis tools/sehir_donusturucu/deneme/izmir-tam
python3 tools/sehir_donusturucu/dogrula.py --eski Source/Maps/t38 --ayar-yaz tools/sehir_donusturucu/deneme/izmir_secim.json
python3 tools/sehir_donusturucu/donustur.py lite/public/data/izmir.json --donusum <bakımcı yerlesim.json> --ayar tools/sehir_donusturucu/deneme/izmir_secim.json --cikis tools/sehir_donusturucu/deneme/izmir-secim
python3 tools/sehir_donusturucu/dogrula.py --eski Source/Maps/t38 --yeni tools/sehir_donusturucu/deneme/izmir-secim/osm
```

## Yollar

| Ölçü | Eski (elle) | Yeni, aynı seçim | Yeni, tam kutu |
|---|---:|---:|---:|
| OSM yolu | 98 | 98 | 1.221 |
| Düğüm | 523 | 523 | 5.226 |
| Yönlü kenar | 714 | 714 | 10.282 |
| Tekil uzunluk, oyun m | 7.486,4 | 7.488,5 | 61.625,5 |
| Eskiyle ortak yol | | 98 | 83 |
| Eskiyle ortak düğüm | | 523 (%100) | 456 (%87,2) |
| Eskiyle ortak yönlü kenar | | 714 (%100) | 598 (%83,8) |
| Ortak kenarlarda uzunluk oranı | | 1,0004 | 1,0004 |
| Kenar boy farkı, m (ortanca / %95 / en büyük) | | 0,02 / 0,10 / 1,46 | 0,02 / 0,10 / 1,46 |
| Düğüm kayması, m (ortanca / %95 / en büyük) | | 0,022 / 0,08 / 2,84 | 0,022 / 0,08 / 2,84 |
| Ortak kenarlarda aynı `tur` ve `hiz` | | 714 / 714 | 598 / 598 |

Tam kutunun gerçek metreyle (düz dönüşüm) tekil uzunluğu 165.523,5 m; aynı ağ DBS düzleminde 61.625,5 m.

**Farkların nedeni.**

- 0,5 m'den fazla kayan 10 düğümün hepsi kıyı yolunda (762695316). F1 bu düğümleri eski sahnenin kıyı hattına oturtmuştu; dönüştürücü OSM konumunu korur. Kalan 513 düğümde fark santimetre düzeyinde: iki tarafın izdüşüm katsayıları ve 0,1 m yuvarlaması farklı.
- Tam kutuda eksik 15 yolun 14'ü hafif sürümde var ama karşılıklı erişilebilir kümeye girmiyor; biri L1 kurgu dönüşü. L1 ve iki yönlü kıyı olmadan liman ve Gar arkası tek yönlerden geri dönülemiyor. Ortak düğüm sayısı 456, F1 planının L1'siz bulduğu sayıyla aynı.
- Tam kutuda kıyı yolunun 29 ters yön kenarı yok, çünkü OSM'de tek yön etiketli.

## Duraklar, pilotlar, siparişler (aynı seçim)

| Ölçü | Sonuç |
|---|---|
| Durak | 14 / 14 aynı düğümde |
| Pilot rota | 7 / 7 aynı düğüm dizisi; boy farkı en çok 1,00 m |
| Sipariş önerisi | 48 / 48; toplam boy oranı 1,0002; fark ortanca 0,09 m, en çok 1,74 m |
| Sinyal | 7 / 7 aynı OSM kimliği; kayma en çok 0,07 m. Çıktıda ağa yakın 26 sinyal var. |
| Otopark | 8 / 8 aynı OSM kimliği |
| Park (Kültürpark) | Alan 41.263,4 ve 41.264,7 m²; IoU 0,9999 |
| Ayrılmış alan dış hattı | Aynı halka, 11 nokta; eski alanın %99,97'si kapsanıyor |

Tam kutuda durakları dönüştürücü kendisi seçtiği için 14 durağın hiçbiri eskiyle aynı değil. Bu beklenen sonuç: duraklar kurgudur.

## Binalar ve ayak izi örtüşmesi

| Ölçü | Eski (elle) | Yeni, aynı seçim | Yeni, tam kutu |
|---|---:|---:|---:|
| Bina adayı | 678 | 688 | 6.991 |
| OSM kimliği atanan | 678 | 688 (%100) | 6.991 (%100) |
| Eskiyle aynı kimlik | | 662 (%97,6) | 662 (%97,6) |
| Aynı kimlikte IoU, ortalama / en küçük | | 0,9905 / 0,9711 | 0,9905 / 0,9711 |
| IoU 0,9 ve üstü eski iz | | 662 | 662 |
| Eski izlerin en iyi IoU ortalaması (eşleşmeyen 16 iz 0 sayılır) | | 0,9672 | 0,9672 |
| Eski toplam alanın kapsanan oranı | | %95,1 (46.451 / 48.854 m²) | %95,1 (46.454 / 48.854 m²) |
| Kat bilgisi aynı (ortak izlerde) | | 662 / 662 | 662 / 662 |

- Eşleşmeyen 16 eski izin hepsi hafif sürüm kutusunun dışında (doğu ya da kuzey sınırının ötesi; 38,4383-38,4426 enlemleri). İki çalıştırmada da eksik olan yalnız bunlar.
- Aynı seçimdeki 26 fazla izin 25'i, eski süzgecin ayrıca uyguladığı kuzey kesiminin (D ≤ -517 m) güneyinde; dönüştürücüde bu kesim yok. Biri 42 m² alan sınırında. `t38_ag.py` izleri kendi izinli alanıyla ayrıca süzer.
- Seçime yalnız ağdaki 97 yol verilirse ortak iz 649'a (%95,7) düşer: 13 iz, F1 seçiminde olup ağa girmeyen iki yola 5-8 m, ağdaki yollara 16,6-31,8 m uzaklıkta. Bina süzgeci bu yüzden ağda kalan kenarlara değil, işlenen bütün yollara ölçer.
- IoU'nun 1 olmaması sıkıştırılmış düzlemde 0,1 m yuvarlamanın küçük izlerdeki payıdır.

## t38_ag.py, yalnız Python tarafı

Betik girdi yolunu kendi konumundan türetir (`parents[1]/Source/Maps/t38`, yoksa `Kaynak/Referans/genis-izmir/osm`) ve bunu değiştiren bir ortam değişkeni ya da parametre **yoktur**. Betiği değiştirmeden denemek için `t38_dene.py` bayt bayt aynı kopyayı `deneme/` altında gölge bir köke koyar, girdiyi oraya `Source/Maps/t38` olarak yerleştirir ve çalıştırır. Unreal açılmadı; depodaki `GenisVeri.inl` yazılmadı. Python 3.15.2, Shapely 2.2.0, NetworkX 3.7.

| Girdi | Sonuç |
|---|---|
| Depodaki `Source/Maps/t38` (`--kontrol`) | Geçti, 7 sn. Üretilen tablo kurulu `GenisVeri.inl` ile bayt bayt aynı. Gölge düzen betiği doğru çalıştırıyor. |
| Dönüştürülmüş İzmir, aynı seçim | **Geçti**, 7 sn. 1,27 MB tablo yazıldı. |
| Dönüştürülmüş İzmir, tam kutu | Satır 67'de durdu: `assert nx.is_strongly_connected(g) and len(g)==523` |
| Karşıyaka (tam kutu ve çarşı kutusu) | Satır 67'de durdu, aynı sınama |

Dönüştürülmüş İzmir ile üretilen tablonun satır sayıları (kurulu > yeni):

| Tablo | Kurulu | Yeni | | Tablo | Kurulu | Yeni |
|---|---:|---:|---|---|---:|---:|
| Dugum | 595 | 595 | | Yapi | 1.694 | 1.695 |
| Kenar | 858 | 858 | | Cephe | 7.801 | 7.782 |
| Ara | 89 | 87 | | Cati | 4.413 | 4.392 |
| Durak | 14 | 14 | | Serit | 384 | 378 |
| Isik | 13 | 13 | | Agac | 1.246 | 1.256 |
| Cevrim, AkisNokta | 5, 382 | 5, 382 | | Fener | 188 | 181 |
| Pilot, Adim | 7, 286 | 7, 286 | | Yuruyus | 506 | 500 |
| Araba, Goz, Giris | 104, 127, 8 | 104, 127, 8 | | Alan | 914 | 912 |
| Ambar, Yuk, Saksilik, Kapi, DuvarKapi | 4, 35, 9, 3, 1 | aynı | | Zemin, Sinir | 11.944, 3.957 | 12.169, 3.969 |

Ağ, durak, ışık, trafik çevrimi, pilot ve otopark tabloları aynı boyda. Bina, zemin ve bitki tablolarındaki yüzde 1-2'lik fark, kıyı düğümlerinin eski hatta oturtulmamış olmasından ve santimetre düzeyindeki koordinat farkının rastgele akışı kaydırmasından geliyor. Tablo içerikleri bayt bayt aynı değildir; yalnız satır sayıları karşılaştırıldı.

## Karşıyaka denemesi

Karşıyaka verisi depoda yoktu. Issue #6'daki kutuyla hafif sürüm aracı çalıştırıldı; dosyalar yalnız `tools/sehir_donusturucu/deneme/` altında, commit edilmedi.

```sh
cd lite && ( export TRA_CITY=karsiyaka TRA_BBOX=38.45,27.09,38.47,27.12; python3 tools/build_map.py && python3 tools/build_detail.py )
python3 tools/sehir_donusturucu/donustur.py <karsiyaka.json> --cikis tools/sehir_donusturucu/deneme/karsiyaka
python3 tools/sehir_donusturucu/donustur.py <karsiyaka.json> --kutu 38.4525,27.1085,38.4595,27.1200 --cikis tools/sehir_donusturucu/deneme/karsiyaka-carsi
```

| Ölçü | Hafif sürüm | Dönüştürülmüş, tam kutu | Dönüştürülmüş, çarşı kutusu |
|---|---:|---:|---:|
| Dosya boyutu | 1,45 MB + 0,09 MB | kurye 0,90, adaylar 1,49, yerlesim 0,03 MB | 0,09, 0,31, 0,02 MB |
| Yol | 1.073 | 1.005 | 113 |
| Düğüm | 3.877 | 3.347 | 320 |
| Yönlü kenar | | 6.943 | 627 |
| Tekil uzunluk, m | | 153.564 | 16.006 |
| Karşılıklı erişilebilir küme | | %86,9; 3 kopuk parça | %88,6; 2 kopuk parça |
| Bina | 6.849 | 6.491 aday, hepsi OSM kimlikli, 39'unda kat | 1.372 aday, 3'ünde kat |
| Sinyal / geçit / otobüs durağı | 85 / 33 / 47 | 83 / 32 / 32 | 5 / 1 / 2 |
| Otopark / ayrılmış alan | yok | 47 / 0 | 10 / 0 |
| Durak, pilot, sipariş | yok | 6 + 8, 7, 48 (taslak) | 6 + 8, 7, 48 (taslak) |

- İki hafif sürüm dosyası toplam 1,54 MB; issue'daki 3,3 MB sınırının altında. Veri saati 2026-12-16T16:02:20Z.
- Kıyı çizgisi kutunun güney yarısında (y 219 ile 1.250 m arası); deniz güneyde.
- 6 özel erişimli yol ağa alınmadı. Düğümlerin %13'ü karşılıklı erişilebilir kümenin dışında kaldı; hangi yolların neden koptuğu ayrıca incelenmedi.
- `build_detail.py` ilk denemede Overpass'tan 502 aldı ve durdu; tek sunucu kullanıyor, yeniden deneyince geçti. Dönüştürücünün eki de bir kez üç sunucudan hata aldı ve tasarlandığı gibi çevrim dışı varsayılanlarla yazdı; ikinci çalıştırmada ek geldi.
- Hafif sürümde ibadet yeri düğümleri `tur: "iskele"` ile etiketleniyor (`build_map.py` satır 142, etiket yoksa varsayılan). Simgelerin durak adayı yapılmamasının bir nedeni bu.

`t38_ag.py` Karşıyaka'da satır 67'de durdu. Engellerin sırasını görmek için betiğin **bellekteki** kopyasına küçük yamalar uygulandı (depodaki dosya değişmedi, yamalı kopya commit edilmedi). Çarşı kutusu beş yamayla 27 saniyede sona ulaştı: 320 düğüm, 627 kenar, 2.816 yapı, 23.782 zemin üçgeni, 2,45 MB tablo. Ancak bu **geçerli bir Karşıyaka sahnesi değil**: tabloda İzmir'in kıyı çizgisi, Gar'ı, limanı, park kapıları ve dokuz ışık geçidi İzmir koordinatlarıyla duruyor, binalar da İzmir'in "kıyının kuzeyi" çokgenine göre süzülüyor. Tam kutu (6.943 kenar, 6.491 bina) dört yamayla 7 dakikada bitmedi ve durduruldu; nerede takıldığı ölçülmedi (satır 454'teki çakışma denetimi her bina için önceki bütün binaları tarıyor). Ana oyuna ilçe ölçeğinde bir alt kutu verilmeli.

## t38_ag.py için gereken değişiklik

Hiçbiri yapılmadı. Satır numaraları depodaki sürüme göre.

**1. En küçük değişiklik: başka klasörü okumak (4 satır).** Girdi ve çıktı yolu ortam değişkeninden gelsin, İzmir tablosunun üstüne yazılmasın.

```python
# satır 15 ve 17
O=Path(os.getenv('T38_GIRDI') or R/'Source/Maps/t38')
W=Path(os.getenv('T38_CIKTI') or R/'work/t38-f3');W.mkdir(parents=True,exist_ok=True)
# satır 748 ve 750: GenisVeri.inl hedefi
(Path(os.getenv('T38_CIKTI') or C)/'GenisVeri.inl')
```

Bununla dönüştürülmüş İzmir (aynı seçim) doğrudan çalışır; gölge kök denemesi bunun eşdeğeridir. Başka şehir yine satır 67'de durur.

**2. Başka şehrin sona ulaşması için beş engel** (Karşıyaka çarşı kutusunda sırayla ölçüldü):

| Sıra | Satır | Engel | Öneri |
|---|---|---|---|
| 1 | 67 | `len(g)==523` sabit düğüm sayısı | Sayıyı sınamadan çıkar ya da `kurye.json` içinden oku |
| 2 | 222-228 | `Uzanti.inl` kıyı uzantısı ve 1664363263 düğümü; başka şehirde `KeyError` | Yalnız o düğüm varsa çalıştır |
| 3 | 30-31 | `table()` boş tabloyu reddediyor; düz dönüşümde `Ara` boş | Boş tabloya tek sıfır satırı yaz ya da C++ tarafında boş tabloyu kabul et |
| 4 | 304, 415-418 | `dis` boşsa kapı hesabı `None` üzerinde çöküyor; kapı konumu (38, 344) sabit | `dis` boşsa çiti ve kapıyı atla |
| 5 | 279-281 | Beş trafik çevriminin uçları İzmir koordinatı; küçük ağda iki uç aynı düğüme düşüp `IndexError` | Uçları `durak` ya da `yerlesim` içinden al |

**3. Sahnenin gerçekten o şehir olması için.** Aşağıdaki sabitler veriye taşınmalı ya da İzmir koşuluna bağlanmalı. Dönüştürücü karşılıklarından bir kısmını `yerlesim.json` içine şimdiden yazıyor.

| Satır | İzmir sabiti | Dönüştürücüdeki karşılık |
|---|---|---|
| 58-59, 386, 420-439, 562, 580-581, 726 | Kıyı yolu 762695316, eski sahne kutuları, güney devamı | Yok (yalnız İzmir) |
| 241, 246 | Dört durağın elle konumu, iki durağın yön çevirmesi | `durak[].us` |
| 256-264 | Dokuz ışık geçidi: konum, açı, genişlik | `yerlesim.sinyal`, `gecit` (konum var, açı ve genişlik yok) |
| 305, 400 | Tek park ve üç kapısı | `yerlesim.park`, `parklar` (kapı yok) |
| 307-312, 394, 443-448, 640-664 | Gar, liman, rıhtım, ambarlar, yük sahası | Yok |
| 314-317, 491, 530 | Kıyı çizgisi ve "kuzey" çokgeni; bina ve yeşil alan buna göre süzülüyor | `yerlesim.sahil` |
| 322 | Sekiz otoparkın araç hedefleri | `yerlesim.otopark` (hedef sayı yok) |
| 518-519, 535-545, 587-607, 667, 681-691 | Sıra ev ve siluet ızgarası, ağaç ve saksı konumları | Yok |
| 620 | Yaya yoğunluğu `Kıbrıs Şehitleri` ve `Liman` adlarına bağlı | `kenar.ad`, `ayar.gruplar` |

**4. C++ tarafı.** `GenisTablo.h` tek bir `GenisVeri.inl` dosyasını derlemeye katıyor. İkinci şehir için ya şehir başına ayrı tablo ve derleme hedefi ya da tabloların çalışma anında okunması gerekir. Bu, Python betiğinin dışında ayrı bir karardır.

## Yeniden çalıştırma

```sh
python3 tools/sehir_donusturucu/t38_dene.py --girdi Source/Maps/t38 --kontrol
python3 tools/sehir_donusturucu/t38_dene.py --girdi tools/sehir_donusturucu/deneme/izmir-secim/osm
```

`dogrula.py` ve `t38_dene.py` Shapely ve NetworkX ister; `donustur.py` yalnız standart kitaplıkla çalışır.
