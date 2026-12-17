# Şema eşlemesi: hafif sürüm verisi ile ana oyun girdileri

> Maps the lite city JSON (`<city>.json`, `<city>_detay.json`) onto the three inputs read by `Scripts/t38_ag.py` (`kurye.json`, `yerlesim.json`, `adaylar.json`), and lists what is missing and how it is filled.

© [OpenStreetMap katkıda bulunanları](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Her çıktı dosyası `attribution` alanını taşır.

## 1. Üç veri katmanı

| Katman | Dosyalar | Kim üretir | Kim okur |
|---|---|---|---|
| Hafif sürüm | `lite/public/data/<sehir>.json`, `<sehir>_detay.json` | `lite/tools/build_map.py`, `build_detail.py` | Hafif oyun (three.js) |
| Ana oyun, ham (F1) | `ag.json`, `yapi.json`, `yer.json`, `simge.json`, `sinir.json`, `guncel.json`, `KATMANLAR.md` | Elle çalıştırılan Overpass sorguları (`*.ql`) | Yalnız F1 analiz betikleri. Depoda yok, bakımcının yerel `Kaynak/` klasöründe. |
| Ana oyun, plan (F2 girdisi) | `kurye.json`, `yerlesim.json`, `adaylar.json` | F1 betikleri ve elle seçim | `Scripts/t38_ag.py`. Depodaki kopya `Source/Maps/t38/`. |

`t38_ag.py` yalnız üçüncü satırdaki üç dosyayı açar (satır 19). Ham katmanlar ve `KATMANLAR.md` ona girmez; künye ve yeniden üretim içindir. Dönüştürücü bu yüzden ham katmanları taklit etmez, doğrudan üç plan dosyasını ve bir `KATMANLAR.md` künyesini yazar.

## 2. Girdi şemaları

### Hafif sürüm `<sehir>.json`

Koordinat: metre, x doğu, y güney, başlangıç kutunun merkezi. `kx = 111320 × cos(enlem0)`, `ky = 110540`. 0,1 m'ye yuvarlı.

| Alan | Biçim |
|---|---|
| `kaynak`, `bolge`, `bbox`, `birim`, `boyut` | Atıf, ad, `[güney, batı, kuzey, doğu]`, açıklama, `[en, boy]` m |
| `dugumler` | `{OSM düğüm kimliği: [x, y]}`, yalnız yolların düğümleri |
| `yollar[]` | `id` (OSM yol), `sinif` (ana, cadde, sokak, servis, yaya), `genislik`, `ad`, `tekyon`, `noktalar[]` (düğüm kimlikleri), `xy[]` |
| `binalar[]` | `xy[]` (kapalı halka), `kat` (sayı ya da null), `yukseklik`, `tur`, `ad`, `simge`. OSM kimliği yok. |
| `sahil[]`, `parklar[]`, `iskeleler[]` | Çizgi ya da `{ad, xy[]}` |
| `dukkanlar[]`, `simgeler[]` | `{ad, tur, xy}`; simgelerde alan varsa `ayak[]` |

### Hafif sürüm `<sehir>_detay.json`

| Alan | Biçim |
|---|---|
| `source`, `timestamp` | Atıf, Overpass veri saati |
| `paths[]` | Yaya yolu, bisiklet yolu, merdiven: `id, kind, width, surface, area, xy[]` |
| `roads{}` | `{yol kimliği: {lanes, width, lanes:forward, lanes:backward}}`, çoğu boş |
| `lights[]`, `stops[]`, `crossings[]`, `lamps[]`, `trees[]`, `benches[]` | `{id, xy, species}` noktaları: sinyal, otobüs durağı, yaya geçidi, aydınlatma, ağaç, bank |
| `grass[]`, `edges[]`, `opposite[]` | Çim alanı, rıhtım ve dalgakıran, karşı kıyı: `{id, xy[]}` |

### Ana oyun ham katmanları (F1, bakımcıda)

Hepsi ham Overpass JSON'u: `{version, generator, osm3s.timestamp_osm_base, elements[]}`; öğe `type, id, lat/lon` ya da `nodes[], geometry[], bounds, tags{}`.

| Dosya | İçerik | Hafif sürümdeki karşılığı |
|---|---|---|
| `ag.json` | `way[highway]`, `node[highway~crossing\|traffic_signals]`, kıyı çizgisi | `yollar`, `dugumler`, `sahil`, detay `lights`, `crossings` |
| `yapi.json` | `way[building]`, `rel[building]` | `binalar` (kimliksiz) |
| `yer.json` | İşletme, `shop`, `craft`, otopark | `dukkanlar` (dar bir alt küme). Otopark yok. |
| `simge.json` | Park, kapı, gar, iskele, kule, liman, adlı simgeler | `parklar`, `iskeleler`, `simgeler` |
| `sinir.json` | Ayrılmış alanların dış hattı | Yok |
| `guncel.json` | İlk sorguda eksilen yol ve çevre için ek kesit | Gerekmez |
| `KATMANLAR.md` | Sorgu adresi, veri saati, öğe sayısı, SHA-256, okuma sırası | Dönüştürücü kendi `KATMANLAR.md` dosyasını yazar |

### Ana oyun plan dosyaları (t38_ag.py girdisi)

Koordinat: oyun metresi, u doğu, s güney. Unreal santimetresi `(-100u, -100s)`.

| Dosya | Alan | Biçim | t38_ag.py kullanıyor mu |
|---|---|---|---|
| kurye | `dugum` | `{OSM düğüm kimliği: [u, s]}` | Evet |
| kurye | `kenar[]` | `a, b, way, tur, ad, m, hiz, ara[]`. Her yön ayrı kayıt. `tur` OSM highway değeri ya da `turn`. | Evet (`m` hariç, yeniden ölçer) |
| kurye | `durak[]` | `kod` (A1-A6 alım, T1-T8 teslimat), `ad`, `id` (düğüm), `us` | Evet |
| kurye | `deneme[]` | `ad, m, id[]` (düğüm dizisi) | Evet |
| kurye | `siparis[]`, `disarida[]` | `a, t, m, sn`; ağ dışı düğümler | Hayır |
| yerlesim | `dis` | Tek bir dış hat halkası | Evet |
| yerlesim | `park` | Tek bir park halkası | Evet |
| yerlesim | `otopark[]` | `osm, us, alan` (halka ya da null). İlk sekizi P1-P8. | Evet |
| yerlesim | `sinyal[]` | `osm, us` | Hayır (ışıklar betikte sabit) |
| yerlesim | `DBS`, `dogu_r1`, `konak_gar`, `uzunluk`, `simge` | İzmir'in parçalı dönüşümü ve eski kıyı hattı. Yalnız bakımcı kopyasında. | Hayır |
| adaylar | `aday[]` | `way` (OSM bina kimliği), `kat` (metin ya da null), `iz[]` (halka). Bakımcı kopyasında ayrıca `grup, yol, merkez, alan, durum, payli`. | Evet (`way, kat, iz`) |

## 3. Alan eşlemesi

| Hafif sürüm | Ana oyun | Dönüşüm |
|---|---|---|
| `dugumler[id]` | `kurye.dugum[id]` | Koordinat dönüşümü (bölüm 5). Kimlik aynı kalır. |
| `yollar[].noktalar`, `xy` | `kurye.kenar[]` | Her OSM parçası bir kenar. Tek yön değilse ters kayıt da yazılır. Karşılıklı erişilebilir en büyük küme tutulur, kalanı `disarida`. |
| `yollar[].id` | `kenar.way` | Aynen |
| `yollar[].sinif` + `genislik` | `kenar.tur` | `build_map.py` tablosunun tersi (aşağıda). Ek sorgu varsa gerçek `highway` etiketi. |
| `yollar[].ad` | `kenar.ad` | OSM adı. Elle `gruplar` verilirse grup adı. |
| `yollar[].tekyon` | Ters kenarın varlığı | Ek sorgu varsa `junction=roundabout`, `oneway=-1` ve `access=private` de uygulanır |
| (hesap) | `kenar.m`, `kenar.hiz` | Oyun metresiyle boy; hız yaya 10, sakin sokak ve servis 15, diğerleri 25 km/sa (F1 varsayımı) |
| `binalar[].xy` | `adaylar.aday[].iz` | Koordinat dönüşümü. Süzgeç: 42-2.800 m², işlenen bir yola en çok 16 gerçek metre (F1 ölçütü). |
| `binalar[].kat` | `aday.kat` | Metne çevrilir. Yoksa null. Yalnız `yukseklik` varsa `kat = yükseklik / 3,2` ve `kat_kaynak: "yukseklik"`. |
| `parklar[]` | `yerlesim.park`, `parklar[]` | En büyük park `park` alanına, tümü `parklar` listesine |
| detay `lights[]` | `yerlesim.sinyal[]` | Ağdaki düğümle aynı kimlikse düğümün konumu, değilse 12 m içindeki en yakın düğüm (`dugum` alanı) |
| detay `crossings[]`, `stops[]` | `yerlesim.gecit[]`, `otobus[]` | Ağa yakın olanlar. Yaya noktası kaynağı. |
| `simgeler[]`, `sahil[]`, `iskeleler[]` | `yerlesim.simge{}`, `sahil[]`, `iskele[]` | Konum bilgisi olarak. Durak adayı yapılmaz (bölüm 4). |
| `dukkanlar[]` | `kurye.durak[]` alım adayları | En yakın ağ düğümüne oturtulur, ağa yayılacak biçimde 6 tanesi seçilir |
| `kaynak` | `attribution` | Atıf yoksa dönüştürücü çalışmaz |

`sinif` + `genislik` çiftinden `tur`: (ana, 14) primary · (ana, 12) secondary · (ana, 16) trunk · (ana, 9) primary_link · (ana, 8) secondary_link · (cadde, 10) tertiary · (cadde, 7) tertiary_link · (sokak, 7) residential · (sokak, 6) living_street · (servis, 5) service · (yaya, 6) pedestrian. İki çift belirsiz: (ana, 9) trunk_link de olabilir, (sokak, 7) unclassified de olabilir. `t38_ag.py` bu ikisine aynı genişliği verdiği için sonuç değişmez.

Hafif sürümde olup ana oyuna taşınmayanlar: `paths`, `roads` (şerit sayısı), `trees`, `benches`, `lamps`, `grass`, `edges`, `opposite`, `binalar[].tur/ad/simge`. `t38_ag.py` ağaç, fener, yaya ve kaldırımı kendi kurallarıyla üretir.

## 4. Eksik alanlar ve tamamlanma yolu

| Eksik | Neden eksik | Nasıl tamamlanıyor | Durum |
|---|---|---|---|
| Bina OSM kimliği (`aday.way`) | `build_map.py` binaya `id` yazmıyor | **Overpass eki:** aynı kutu için `way[building]; out ids bb`. Sınır kutusu 0,25 m içinde tutan kimlik atanır. İzmir'de 6.991 izin tamamı eşleşti. | Otomatik. Ek yoksa `way: null`, `sira` alanı hafif sürümdeki yerini verir. |
| Bina kat sayısı | OSM'de etiket seyrek (İzmir'de 18.081 binanın 70'i) | Varsa `building:levels`; yoksa `yukseklik`ten; o da yoksa null. `t38_ag.py` null katı kendi tip tablosundan tahmin eder ve `tahmin` diye işaretler. | Varsayılan |
| Gerçek yol türü | `sinif` beş değere indirgenmiş | Tablo tersi; ek sorgudaki `highway` etiketi üstün gelir | Otomatik |
| Dönel kavşak yönü, ters tek yön, özel yol | Hafif sürüm yalnız `oneway=yes` tutuyor | **Overpass eki:** `way[highway]; out tags`. `access=private` ve `no` yollar ağa alınmaz. | Otomatik. Ek yoksa uyarı. |
| Otopark (`yerlesim.otopark`) | Hafif sürüm sorgusunda yok | **Overpass eki:** `nwr[amenity=parking]`. Yer altı, katlı ve özel olanlar atılır; yola 60 m içindekiler büyükten küçüğe sıralanır. | Otomatik. Hangi sekizinin P1-P8 olacağı elle (`ayar.otopark`). |
| Ayrılmış alan (`yerlesim.dis`) | Hafif sürümde yok | **Overpass eki:** `landuse=military`, `military=*`. Yalnız dış halka tutulur; içine düşen yol ve bina çıktıya alınmaz. Ağa en yakın alan `dis`, tümü `ayrilmis`. | Otomatik. Alan yoksa `dis: []`. |
| Sinyal | `<sehir>.json` içinde yok | `<sehir>_detay.json` `lights[]` | Otomatik. Geçit çizgisi, yön ve genişlik `t38_ag.py` içinde elle ölçülmüş sabit (satır 256-264). |
| Yaya noktası | Aynı | Detay `crossings[]` > `yerlesim.gecit[]`. Yürüyen yayaları `t38_ag.py` kaldırım kuralıyla üretir. | Otomatik, betik bugün okumuyor |
| Kurye durağı (`kurye.durak`) | Kurgu; İzmir'de elle seçildi | 6 alım `dukkanlar` içinden (lokanta, kafe, büfe, fırın, eczane, market), 8 teslimat otobüs durakları ve adlı sokak köşelerinden. Ağa yayılsın diye en uzak nokta örneklemesi. İşletme adı kullanılmaz, ad "Kafe, 1728 Sokak" biçimindedir. | **Taslak** (`taslak: true`). Elle: `ayar.durak`. |
| Pilot rota (`deneme`), sipariş (`siparis`) | Kurgu | Duraklar arası en kısa yol (metre) ve en kısa süre | Taslak. Elle: `ayar.deneme`. |
| Hangi yollar oynanabilir | Tasarım kararı (İzmir'de 99 yol elle seçildi) | Varsayılan: kutudaki bütün sınıflar. Daraltmak için `--kutu`, `--siniflar` ya da `ayar.yollar`. | Elle |
| Kurgu dönüş, çift yön kararı, yol kırpma | Oyun kararı (İzmir: L1 dönüşü, iki yönlü kıyı, kıyının ilk 30 noktası) | `ayar.ek_kenar`, `ayar.cift_yon`, `ayar.yol_kirp` | Elle |
| Parçalı dönüşüm (`DBS`, `dogu_r1`) | Yalnız eski İzmir sahnesine özgü | Yeni şehirde gerekmez, düz dönüşüm kullanılır. İzmir doğrulamasında `--donusum` ile bakımcı kopyasından okunur. | Yok sayılır |
| Kıyı hattı, gar, liman, park kapıları, ambar, yük sahası | `t38_ag.py` içinde İzmir koordinatlı sabitler | Dönüştürücü karşılık üretmez. Betiğin şehirden bağımsız hale gelmesi gerekir ([DOGRULAMA.md](DOGRULAMA.md), son bölüm). | Açık iş |

**Hassas içerik.** `simgeler` (anıt, ibadet yeri, müze) otomatik durak adayı değildir. [Kural](../../docs/HASSAS_ICERIK.md) bu öğelerin görev hedefi olmasını yasaklar ve hafif sürümdeki `tur` değeri bunları ayırt etmeye yetmez. Konumları yalnız `yerlesim.simge` içinde durur.

## 5. Koordinat dönüşümü

- **Düz (varsayılan).** `u = ölçek × (x - merkez_x)`, `s = ölçek × (y - merkez_y)`. Varsayılan ölçek 1, merkez kutunun ortası: oyun metresi gerçek metredir. Parametreler `yerlesim.donusum` içine yazılır; coğrafi konuma dönüş `lat = lat0 - s / ky`, `lon = lon0 + u / kx`.
- **DBS (yalnız eski İzmir).** Geniş İzmir kıyıyı eski sahneye oturtmak için doğu-batıyı 0,55 ile, kuzey-güneyi parçalı tabloyla sıkıştırır. `--donusum <yerlesim.json>` verilirse aynı hesap uygulanır: hafif sürüm metresi önce coğrafi konuma, oradan `E = 87300 × (boylam - 27,138)`, `D = 110600 × (38,427 - enlem)` düzlemine, sonra tabloya. Tablo satırlarını kesen parçalara F1'deki gibi ara nokta eklenir (`kenar.ara`). Tablo depoda değildir; yeni şehir için kullanma.

## 6. Elle tamamlama dosyası (`--ayar`)

```json
{
  "yollar": [620461961, 620424706],
  "haric_yollar": [],
  "cift_yon": [762695316],
  "yol_kirp": {"762695316": 30},
  "gruplar": {"Kıbrıs Şehitleri": [620461961, 620424706]},
  "ek_kenar": [{"a": 444237545, "b": 444237549, "way": "L1", "tur": "turn", "ad": "L1"}],
  "durak": [{"kod": "A1", "ad": "Kumru Durağı", "id": 432874891}],
  "deneme": [{"ad": "1479 → Gar", "a": 255778894, "b": 2564546145}],
  "otopark": [172796123, 172796127]
}
```

Her anahtar isteğe bağlıdır. `yollar` verilirse yalnız o OSM yolları işlenir. Kimlikler OSM düğüm ve yol kimlikleridir. Var olan bir girdi klasöründen başlangıç dosyası çıkarmak için `python3 dogrula.py --eski <klasör> --ayar-yaz ayar.json`.

## 7. Çıktıdaki ek alanlar

`t38_ag.py` bilmediği anahtarları yok sayar. Dönüştürücü şunları ekler: her dosyada `uretici` (üstüne yazma koruması bu alana bakar); `kurye.durak[].kaynak` ve `taslak`; `yerlesim.bolge, bbox, donusum, simge, parklar, ayrilmis, gecit, otobus, sahil, iskele`; `adaylar.aday[].sira, merkez, alan, durum, grup, yol, kat_kaynak, ad`. `durum` F1'deki ilk süzgeçtir: `uygun`, `kesit çakışması` (iz yol payına giriyor) ya da `dar veya bozuk iz`. F1'deki `payli` (yol payı kesilmiş ikinci iz) üretilmez; `t38_ag.py` izi zaten kendi kaldırım sınırıyla keser.

## 8. Bilinen sınırlar

- Parçalı ilişki halkaları (birden çok yoldan oluşan otopark ya da ayrılmış alan) birleştirilmez, yalnız kendi başına kapanan halkalar alınır.
- Üst üste binen ayrılmış alanlar birleştirilmez; `dis` tek halkadır.
- Hafif sürüm kutusu ana oyunun kutusundan küçükse dışarıda kalan yol ve binalar gelmez. İzmir'de hafif sürüm 38,412-38,442 / 27,124-27,152, ana oyun 38,411-38,449 / 27,121-27,158.
- Hafif sürüm dosyası ile Overpass eki farklı saatlerde alındıysa birkaç kimlik eşleşmeyebilir. `rapor.json` içindeki `osm_kimlikli` sayısına bak.
