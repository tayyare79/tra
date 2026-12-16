# Geniş İzmir | t38

## Hafif sürüm

[Hafif sürüm](../lite/README.md) artık aynı kutuyu kullanıyor: güney 38,411, batı 27,121, kuzey 38,449, doğu 27,158. Ana oyun mesafeleri sıkıştırır, hafif sürüm aynı OSM kayıtlarını gerçek ölçüde çizer. Sekiz teslimat adresi ana oyunun kurye ağındaki yol düğümlerine oturur. Altı alım noktası için hafif sürüm kendi yöntemini korur: OSM'deki işletmeler ve kapıları. Askeri parsellerin yalnız dış çizgisi var. Kırmızı ışık, yaya, yol verme ve ihlalsiz teslimat tutarları `KuryeGameMode` ile aynı: 90, 600, 10 ve 30 TL. Giriş kutusu `Gecit.cpp` ölçülerini kullanır. [Ölçümler ve senaryolar](../lite/kontrol/OYNANIS.md). Yaya kesiminde 10 km/sa sınırı, vapurlar, şantiyeler ve cephe çeşitleri hafif sürümde yok.

## t38 F5

Ana sürüm için iki yerel web paketi üretildi. Varsayılan pakette Cumhuriyet Meydanı açık. Kaide, geçici figür ve görünmez çarpışma alanı yok. Ayrı inceleme kopyasında t37 ile aynı beş parça ve koruma var. [Hassas içerik kuralı](HASSAS_ICERIK.md) ve hafif sürüm değişmedi. Paketler ve görüntüler depoya dahil değil.

[Derleme ve test adımları](DERLEME.md) boş portta çalışan [Chrome sürüşünü](../Browser/test-t38.cjs) içeriyor. M sırasıyla Gündoğdu, Cumhuriyet, Konak, Kıbrıs Şehitleri, Alsancak Garı ve Lozan Kapısı'na götürür. Sonraki durak yine Kordon. R başlangıca döner. 18+ onayının ardından kural kartını geçmeden oyun yüklenmez.

## t41 gerçekçilik

Şehir bilerek kusurlu: pürüzsüz yol kıvrımları, yamalı ve çatlak asfalt, kırık kaldırım taşları, beş şantiye ve arka sokaklarda eski püskü binalar. Oynanış ve fizik değişmedi; motor yüksekliği analitik kalır, kusurlar çarpışma eklemez.

**Kıvrımların kök nedeni.** `Scripts/t38_ag.py` yol şeridini `quad_segs=4` ile tamponluyor (parça başına 22,5 derece), aynı satırdaki `simplify(.055)` yayı yeniden kabalaştırıyor ve eksen OSM'nin kırık çizgisi olarak kalıyordu. Kavşak köşelerinde yarıçap yoktu. Yol poligonunda 20 dereceden sert 259 köşe vardı.

**Çözüm.** Mantık geometrisi (bina, durak, ağaç, yaya, rota) aynen kalır; rastgele akış kaymaz. Yalnız zemin, bordür ve şerit çizgisi için yuvarlatılmış ikinci takım üretilir: `zincirler()` aynı doğrultudaki kenarları birleştirir (53 zincir, 2 kapalı halka), `yuvarla()` iç köşeleri daire yayıyla yuvarlar (eksen en çok 0,60 m kayar), `ribbon_v()` `quad_segs=16` kullanır, `kose_yuvarla()` adaların keskin köşelerini tek tek yuvarlar: dik köşe en çok 1,0 m, sivri uç 0,6 m geri çekilir; dar refüjler ve iki yol arasındaki yaya boyunları korunur. Üretici iki geçişte çalışır: ilk geçiş eski geometriye bağlı nesneleri (ağaç, fener, durak, yürüyüş hattı, baba, bekleyen yaya, ışık direği) toplar, ikinci geçiş yuvarlatmayı bunlara değmeyecek şekilde sınırlar. Sonuç: görünür 20 derece üstü köşe 259'dan 9'a, en sert görünür köşe 177,6 dereceden 27 dereceye iner; yol içinde kalan nesne sayısı 0. Bordür `Mahalle.cpp` içinde gönyeli şerit olarak örülür; kesik çizgi `Serit` tablosundan yuvarlatılmış ekseni izler.

**Üretim.** Python 3.13+, Shapely 2.2, NumPy ve Pillow gerekir.

```sh
python3 Scripts/t38_ag.py            # GenisVeri.inl (zemin, bordür, Serit)
python3 Scripts/t38_esnaf.py         # Esnaf.inl (ağaç sıraları değiştiği için Budama)
python3 Scripts/t41_sehir.py         # T41Veri.inl: Eskilik, Kusur, Santiye, T41Rota
python3 Scripts/t41_doku.py          # Source/Textures/t41_*.png (CC0 kaynak arşivi yereldedir)
zsh Scripts/ue.sh t41_kaplama        # dokular, Yuzey, Dograma, DogramaEski, ZeminHasar
python3 Scripts/t41_test.py          # kıvrım ve yerleşim ölçütleri
zsh Scripts/test-t38-rota.sh -T38Ilk=8 -T38Son=10   # kusurların üstünden sürüş
```

- **Zemin.** 2.117 kusur: 170 yama, 76 kazı izi, 300 çatlak, 18 çukur, 71 su izi, 77 yağ lekesi, 121 eksik taş, 685 çökmüş ve 539 kırık taş, 60 sakız öbeği. Poisson disk örnekleme ve 40-90 m ölçekli kümelenme; ağaç dibi ve arka sokaklar daha yoğun.
- **Şantiyeler.** Beş nokta: Gar kuzeyi (yaya tünelli cephe iskelesi), 1469 Sokak (tadilat), Enver Dündar + 1464 (restorasyon), 1479 + 1472 (kaldırım yenileme), 1476/1 (altyapı kazısı). Hepsi koddan üretilir; dış model yok.
- **Eski binalar.** Seviye bina kimliğinin SHA-256 karmasından gelir. Kir, çatlak, kablo ve çanak t38 yaşı ile seviye yaşının büyüğüne bağlıdır; hiçbir bina t38'den temiz değildir. Sıva dökülmesi yalnız eski püskü ve terk edilmiş binalarda, ayrı etiket bandındadır. Arka sokaklarda eski püskü ve terk edilmiş bina oranı %30,5; ana caddede %9,1.
- **Koruma bölgesi.** Atatürk Anıtı merkezli 200 m ve Cumhuriyet Meydanı kutusunda şantiye, kusur ve terk edilmiş bina yoktur; üretici bunu doğrular.
- **Lisans.** Dört doku CC0 ambientCG ve Poly Haven kaynaklarından türetildi; künyeler [LISANSLAR.md](../LISANSLAR.md) içinde.

## t38 F4

Kıbrıs Şehitleri'nde masa sohbeti, vitrin durakları, dükkan girişleri ve birlikte yürüyüş var. Kordon'da koşan, oturan ve balık tutan yayalar, köpek gezdirenler, gevrek arabası ve bisikletliler bulunur. İskelede sıra ilerler. Gar önüne bavullu yolcular, sekiz otoparkın yedisine kapısı açılan birer araç eklendi. Bir otoparkta güvenli yaya yaklaşımı ve kapı açıklığı birlikte sağlanamadı. Araç ve dükkan içleri gösterilmez. Eşikte görünürlük kademeli değişir.

**Oyun kodu.** [Gunluk.cpp](../Source/Kordon/Private/Gunluk.cpp) bölgeyi, durakları ve saati, [SokakKarar.cpp](../Source/Kordon/Private/SokakKarar.cpp) yön seçimi ile kornaya ve yaklaşmaya tepkiyi, [SemtTen.cpp](../Source/Kordon/Private/SemtTen.cpp) bakış, el ve pedal hareketlerini yönetir. [Gecit.cpp](../Source/Kordon/Private/Gecit.cpp) kıyı geçidinde bekleyen kişinin kaldırım tarafına çekilip yeniden sıraya girmesini sağlar. Ana yol ve yeni kavşaklar aynı trafik kurallarını korur. Varsayılan görünüm gündüz. `-T38Aksam` ve `-T38Gece` yerel inceleme seçenekleridir.

**Korna ve kaçış.** Yaklaşan motoru fark edenler çevredekilerin seçtiği hareketlere göre geri adım atıp bakar, tek kolunu kaldırır veya hızlanır. Uyarı ile ilk adım arasındaki kişisel gecikme en çok 400 ms sürer. Keskin dönüşte yaya hemen hareket eder. Yön seçimi, komşunun adım atacağı yeri de hesaba katar. Sandalyeye dönerken ilerleyemeyen kişi aynı noktada adım atmayı bırakır.

**Yaya renkleri.** [Malzeme üreticisi](../Scripts/t38_ten.py) üst giysinin renk işaretini cilt denetiminden önce okur. Yakındaki dört modelde animasyon öncesi köşe konumu baş, boyun ve el bölgelerini belirler. Uzaktaki sabit pozlarda renk eşiği ve giysi işareti kullanılır. Özel modelleri içeren Unreal projesinde yalnız malzemeleri yenilemek için `T38_TEN_ONLY=1` ortam değişkeniyle `Scripts/t38_ten.py` çalıştırılır.

**Veri ve üretim.** [Günlük rotalar](../Source/Kordon/Private/Gunluk.inl) aynı sıkıştırılmış ağ ve dükkan açıklıklarından üretildi. © [OpenStreetMap katkıda bulunanları](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). F2 bağımlılıklarıyla `python3 -B Scripts/t38_yasam.py --test` konumları, kapı salınımını ve yan yönünü denetler. [Eşya betiği](../Scripts/t38_esya.py) Blender'da özgün modelleri üretir. [Malzeme ve aktarım](../Scripts/t38_ten.py) tam yerel Unreal projesini gerektirir. Özel karakterler, sesler, yerel fotoğraflar ve pişmiş içerik bu depoya dahil değildir.

**Yerel aktarım.** `python3 -B Scripts/t38_web.py MAC_PROJESI YENI_KLASOR` ile yeni bir dizine 34 kaynak dosyası, 107 özel pişirme girdisi ve SHA-256 değerlerini içeren `t38-f4.json` çıkar. Web projesinde `/Game/Genis` dizinini AlwaysCook kapsamına al. F3 listesinin yerine F4 listesini kullan. Dört uzak bekleme pozu da özel pişirme girdileri arasındadır. Web'e özgü kamera, ses arayüzü ve kıyı yaya sayısı korunur. Varsayılan anıtsız sürüm ve ayrı inceleme sürümü için [hassas içerik kuralı](HASSAS_ICERIK.md) geçerlidir. Anıt ve kaide bu aktarımın parçası değildir. Wasm paketinin ilk indirme boyutu ve tarayıcı kare süreleri paketlemeden sonra ölçülür.

## t38 F3

Kıbrıs Şehitleri ve bağlantılarında sekiz yapı tipine göre 14 kat modülü seçiliyor. Yerel yaş, camlı balkon, kepenk ve klima yerleşimi binaya ve kata göre değişiyor. 2.683 zemin açıklığının 1.534 tanesi tabelalı. Geri kalanlarda apartman girişi, kepenk ve benzeri cephe parçaları var. Kablo, boya akıntısı, rögar, yama ve çim aşınması koddan geliyor. Yeni kafe ve lokanta adları kurgusal. Gerçek işletme logosu veya fotoğraf dokusu yok.

**Üretim ve test.** F2 bölümündeki bağımlılıklarla aşağıdaki komutları depo kökünden çalıştır. [Esnaf yerleşimi](../Source/Kordon/Private/Esnaf.inl) ve güncellenmiş [yapı tablosu](../Source/Kordon/Private/GenisVeri.inl) © [OpenStreetMap katkıda bulunanları](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Yerleşim değişince önce `t38_ag.py`, sonra `t38_esnaf.py` ile tabloları üret.

```sh
python3 -B Scripts/t38_esik.py
python3 -B Scripts/t38_test.py
python3 -B Scripts/t38_esnaf.py --test
```

Tam yerel projede önce F2 simgelerini, ardından Blender ile [vitrin ve katları](../Scripts/t38_detay.py) ve [yolcu teknelerini](../Scripts/t38_deniz.py) üret. Ardından [Gar betiğini](../Scripts/t38_gar.py) çalıştır. Bu adım F2 harflerini aynı konumda ayrı örgüye taşır. Yalnız yazının gölgesi kapatılır. Unreal içinde [t38_kaplama.py](../Scripts/t38_kaplama.py) üç grubu içe alır. Ana materyaller ve eski oyun varlıkları tam kurulum gerektirir. Tabelalar için yerel Arial Bold, Arial Narrow Bold ve Georgia Bold kullanıldı. Yazı tipi ve model dosyaları depoya dahil edilmez.

**Tabela kontrolü.** Yerleşim testi aynı metni taşıyan ayrı tabelalar arasında 10 m arar. Tek direğin iki yüzü bir tabeladır. Oyun içinde `-T38Test` ile modellerin son konumları, tekil levhaların sayıları ve Gar harflerinin gölge ayarı sınanır. Beklenen kayıt `F3 TABELA PASS`. Kordon çiminde bank önü ve yürüyüş izleri dünya konumundan hesaplanır. Körfez malzemesi güneye giderken eski değerlerine döner.

**Körfez.** Açık denizde 440 saniyelik rota korunuyor. Konak'taki klasik vapur ve Alsancak'taki katamaran 154 saniyede bir kendi iskelelerine dönüyor. İki halat sabitlenince geçiş başlıyor. Ana rotaya `-T38VapurTest` eklenirse her iskelede 9.241 örnekte açıklık, hız, yalpa, halat ve köprü sırası kontrol edilir. Beklenen kayıt `F3 DENIZ devir=440 hata=0`.

**F5 için.** `python3 -B Scripts/t38_web.py MAC_PROJESI YENI_KLASOR` bu sürümde 27 kaynak ve 88 özel pişirme girdisiyle `t38-f3.json` oluşturur. Özel web projesinde `KuryeSes.cpp` yerinde kalır. `KuryeSes.h` web sürümünden, `Sehir.cpp` ise yerel sesleri korumak için Mac projesinden alınır. Açık depodaki `Sehir.cpp` boş ses bankası kontrolünü korur. F4 sonrasında girdileri yeniden çıkar. `/Game/Genis` pişirme ayarını, özel haritayı ve web menüsünü koru. Genel erişime açık sürüm için [hassas içerik kuralı](HASSAS_ICERIK.md) geçerli. Betik yayın yapmaz.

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

**F2 web hazırlığı (eski).** `python3 Scripts/t38_web.py MAC_PROJESI YENI_KLASOR` yalnız yeni bir yerel dizine 22 kaynak dosyası, 51 özel pişirme girdisi ve SHA-256 listesi çıkarır. Bu dizini Git dışında tut. Web kopyasında `/Game/Genis` için [pişirme ayarını](../Config/DefaultGame.ini) eşle. F3 ve F4 değişikliklerini ayrıca denetle. Komut web kopyasına yazmaz ve yayın yapmaz.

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

## F5 sürüş kontrolü

Konak çıkışında karşıdan gelen minibüs Yalı Camii yönüne döner. Web test sürücüsü dönüşün önünde kaldırım kenarından 1,15 m açılıp geçitten önce yeniden hattına girer. Bu yalnız deneme sürücüsünün direksiyon hedefini etkiler. Yolun ölçümü, çarpışmalar, trafik ve oyuncu denetimi aynı kalır. Konak ile Gar arasında iki yerel WebGPU paketinde de 175 saniyelik sürüşte temas, kusur ve sınır düzeltmesi sıfırdı.

Ölçümde arayüzü ve yüklemeyi sürüşten ayrı çalıştır. [Pilot](../Browser/test-t38.cjs) motorun kare sürelerini kullanır. En yavaş yüzde birlik bölümün ortalama kare süresini FPS'e çevirir. Sürüş tamamlanana kadar görüntü almaz. Süre ve FPS cihazla değişebilir.
