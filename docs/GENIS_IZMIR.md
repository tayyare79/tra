# Geniş İzmir | t38

## t38 F2

Mac sürümünde Konak ile Gar arasında kıyı ve iç sokaklar bağlandı. Bu dalda web için uyarlanmış oyun kaynakları ve üreticiler var. Tam Wasm derlemesi ve iki ayrı web paketinin sınanması F5 kapsamında. [Hassas içerik kuralı](HASSAS_ICERIK.md) geçerli.

**Sürüş.** M ile Kordon, Gündoğdu, Cumhuriyet, Konak, Kıbrıs Şehitleri, Alsancak Garı ve Lozan durakları arasında ilerle. R başlangıca döner. Yaya kesiminde üst sınır 10 km/sa. Uyarı ve kademeli yavaşlatma var. Diğer trafik kuralları korunuyor. İlk beş teslimden sonra altı yeni işletme ile sekiz yeni adres de siparişlere katılıyor.

**Harita verisi.** [Sıkıştırılmış ağ ve yapı kesiti](../Source/Maps/t38) ile [oyun tabloları](../Source/Kordon/Private/GenisVeri.inl) © [OpenStreetMap katkıda bulunanları](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Tablolarda oyun için eklenen L1 dönüşü, kapı payları, tahmini katlar, yol ve kaldırım yüzeyleri bulunur. Askeri bölge yalnız birleşik dış sınır olarak kullanılır.

**Tekrar üretim.** Depo kökünde Python 3.13, Shapely 2.2, NetworkX ve NumPy ile aşağıdaki komutları sırayla çalıştır. İlk komut kıyı kesitini de yazar. İkinci komut yerleşimi bellekte yeniden üretip kurulu tabloyla karşılaştırır. Oyun ağını değiştirdiğinde sınamadan önce `python3 Scripts/t38_ag.py` ile tabloyu yenile.

```sh
python3 Scripts/t38_esik.py
python3 Scripts/t38_test.py
```

**Yerel üretim.** Tam proje ve önceki üretim girdileri gerekir. Blender tarafında `t38_kiyi.py` ve `t38_simge.py`, Unreal tarafında `t38_yuzey.py` ve `t38_import.py` kullanılır. Kıyı üreticisi `Blok.inl` dosyasını da günceller. Tam kurulumda `-T38Test -nullrhi -UseFixedTimeStep -FPS=30` ile ışık, teslim ve rota pilotlarını çalıştır. `T38 SON hata=0` beklenir. Çapraz trafik deneyi için `-FPS=75 -T38Trafik=6 -T38Ilk=3 -T38Son=5` kullan. Bu koşuda otomobiller altı saniye önce harekete geçer. Pilot, Kordon ile Kıbrıs Şehitleri arasında iki yönde sürer. Kırmızıda bekleme sırasında bile 29 saniye içinde bir metre ilerleyemezse pilot hata verir.

**Web hazırlığı.** `python3 Scripts/t38_web.py MAC_PROJESI YENI_KLASOR` yalnız yeni bir yerel dizine 22 kaynak dosyası, 51 özel pişirme girdisi ve SHA-256 listesi çıkarır. Bu dizini Git dışında tut. Web kopyasında `/Game/Genis` için [pişirme ayarını](../Config/DefaultGame.ini) eşle. F3 ve F4 değişikliklerini ayrıca denetle. Komut web kopyasına yazmaz ve yayın yapmaz.

## t38 F1

**16 Aralık 2026 · İlk tasarım önerisi.** Aşağıdaki plan F2 öncesindeki keşif çalışmasını özetler.

## Oyuncunun yolu

Konak'tan Kordon boyunca kuzeye çık. 1479. Sokak'tan doğuya dön, Kıbrıs Şehitleri'ni geç ve 1472. Sokak üzerinden Alsancak Garı'na ulaş. Taslak 1.031 oyun metresi tutuyor. 25 km/sa hareket hızı ve toplam 20 saniye bekleme ile 2 dakika 48 saniye tahmin ediliyor. Normal sürüş hedefi 2 ile 4 dakika.

Kordon'dan alışveriş caddesine Enver Dündar Başar Sokağı ile girilir. 1469'un batı kolu kıyıya döner. Cumhuriyet Bulvarı kıyı ile yaya aksı arasında kalır. Gar önünden Şair Eşref ile Lozan ve Montrö kapılarına, Dr. Refik Saydam ile 9 Eylül'e gidilir. 1434. Sokak batıya dönüşü sağlar. Parkın kenarı ve Paraşüt Kulesi doğu sınırını tanımlar.

Önerilen yol ağı gerçek sokak sırasını korurken mesafeleri kısaltır. Mevcut kıyının iki yönlü kurye erişimi, yaya yolunda 10 km/sa ile kurye geçişi ve Liman Caddesi'nde kısa bir dönüş oyun için seçildi. Gerçek ulaşım yönlendirmesi olarak kullanılamaz.

Park çevresinde doğuya gidildikçe oluşan güneye kaymayı sınırladık. Lozan Kapısı Cumhuriyet Meydanı'nın yaklaşık 9 oyun metresi kuzeyinde kalıyor. Montrö, Paraşüt Kulesi ve 9 Eylül Kapısı sırasıyla meydan ile Konak arasında. En yakın iki kapı arasında yaklaşık 58 oyun metresi var.

## Kabul ölçüleri

| Aşama | Gözlenecek sonuç |
|---|---|
| Sokaklar | Sekiz açık otopark, yedi yeni sinyal noktası, altı yeni alım, sekiz teslimat adresi. İlk beş sipariş ve eski geçitler korunur. Mini harita gerçek yolu gösterir. |
| Şehir görünüşü | Apartman ve cumbalı evlerde sekiz tip. Kapatılmış balkon, güneşlik, yıpranmış sıva ve Türkçe kurgusal dükkanlar. Klasik vapur ile katamaranın gövde ve dümen suyu farklıdır. |
| İnsanlar | Durakta bekleyen, vitrinde duran ve oturan yayalar için hareket alanı. Geçiş, bekleme, takılma, kaçış ve kurye temasları aynı sürüşlerde ölçülür. |
| Sınırlar | Tüm bölgelerde yüksek ve geri bakış dahil kamera taraması. Sokak sonunu köşe ve ikinci sıra yapılar, kıyıyı deniz ve uzak siluetler örter. Görünür boşluk sıfır. |
| F2-F5 kareleri ve videoları | Yakın plan sürücü yok. Sürücü kadrajda ya küçük ya da hiç yok. |
| Paket | Chrome WebGPU 1920 × 1080 ortalama en az 45 FPS ve %1 düşük en az 35 FPS. Mac 2560 × 1440 ortalama en az 55 FPS. İlk aktarım ve klasör toplamı ayrı ölçülür. Hedef en çok 350 MB. |

Yeni teslimatları seçerken yol yönünü ve yaya hızı sınırını hesaba kat. Güneyde ilk beş siparişin sırasını değiştirme. Kıyının sekiz geçidinde mevcut ışık süreleri, tek kesinti ve yol verme bonusunu koru. Yeni kavşaklarda dur çizgisini her şeridin kendi yönünde değerlendir.

Mevcut 18+ girişi ile [hassas içerik kuralları](HASSAS_ICERIK.md) geçerlidir. Cumhuriyet Ağacı korunur. Varsayılan web paketinde Cumhuriyet Meydanı'na kaide veya geçici figür eklenmez. Askeri alan için yalnız dış çevre çizgisi kullanılır. Yerel fotoğraf arşivi, kaynak modeller ve karşılaştırmalar depoya girmez.

## Sonraki işler

[Yol haritasının](../ROADMAP.md) ilk aşamasında farklı donanımlarda soğuk ilk turu ve sessiz oynanışı ölç. Şive denemesi için izinli sesle altyazıyı ayrı sınayalım. Karşıyaka denemesinde ilk bölgeye başka semtin indirme yükünü eklemeyelim.

Sokak ilişkileri ve mesafe çalışması © [OpenStreetMap katkıda bulunanları](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Veriye 16 Aralık 2026'da Overpass üzerinden erişildi.
