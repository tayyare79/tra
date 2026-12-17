# İzmir oynanış kontrolü

> The local demo completed three deliveries around Alsancak station in headless Chrome using Apple Metal, with no fine. The 60-second measurement counts rendered animation frames, separately from the fixed simulation steps. Results apply to the tested machine.

## Tekrarlama

`lite/` içinde `node verify.mjs --signs` çalıştır. Fizik, kural ve rota testleri görüntü çizmeden sabit adımlarla ilerler. Tarayıcı için [Playwright kurulumundan](../../CONTRIBUTING.md#yerel-kontrol) sonra ilk terminalde `python3 tools/serve.py --gzip`, ikinci terminalde `node tools/smoke.mjs` çalıştır. Kısa test sahne açılışını, hareketi, WebGL durumunu ve yerleşimi denetler.

`node tools/smoke.mjs --drive` gerçek zamanlı demoyu, paketleri, ses olaylarını, kırmızı ışık cezasının arayüze ulaşmasını, gece geçişini ve meydan görünümünü sınar. Demo artık yaklaşık 130 oyun saniyesi sürer. Mac'te `--use-angle=metal` kullanır. `CHROME_PATH` kurulu Chrome'u seçer. `SQUARE_PNG` verilirse son kare o yola yazılır. Kontrol görüntüsünü depo dışında tut. Testler arayüzsüz, sessiz ve ayrı bir geçici profille çalışır.

[Oyun](http://127.0.0.1:8764/) · [1440p ölçüm](http://127.0.0.1:8764/?stats=1&demo=1&1440) · [Cumhuriyet Meydanı](http://127.0.0.1:8764/?view=cumhuriyet) · [Lozan Kapısı](http://127.0.0.1:8764/?view=lozan) · [Liman Önü](http://127.0.0.1:8764/?view=liman) · [Kordon kamera noktası](http://127.0.0.1:8764/?view=352)

## Yerel sonuçlar

| Deney | Gözlem |
|---|---|
| Demo | 7.769 fizik adımı, 129,48 oyun saniyesi, 1.333,91 m, 3 teslimat, 225 TL: 135 TL ücret ve üç ihlalsiz teslimat bonusu. Ceza yok, temas yok. Alımlar Kitap Arası Coffee & Book Store, Zeynel Ergin Gevrek Fırını ve sokak bornova. Teslimatlar Alsancak Garı, 1472 İş Hanı ve Liman Önü. |
| Manuel sürüş | İlk paket 52,26 km/sa hızda alındı. Bekleme yok. Sıradaki hedef Alsancak Garı. |
| Vardiya | Otomatik sürüşte üçüncü teslimatla ikinci üçlü ve rota geldi. Hız 13 m/sn. Trafik açıkken altı ayrı 25 dakikalık otomatik sürüşte ceza yok, en uzun bekleme 43 saniye, 3 ile 6 teslimat. |
| Yaya ve araç | Temas, çevredekilerin tepkisi, düşüş, kalkış ve yeniden yürüme geçti. Her yaya teması 600 TL ceza yazar. Araç itişi 3,33 m/sn, 0,35 saniyede 10 cm üzeri hareket ve korna olayı var. |
| Yüzeyler | Asfalt, kaldırım, çim ve yaya yolunda 14 m/sn hızdan 30 tam gaz adımı sonra 16,3374 m/sn. Bina, rıhtım, direk, palmiye, baba, park, trafik, kayma ve takip kamerası kontrolleri geçti. |
| Yatış ve modeller | Sol ve sağ yatış -0,3552 ve +0,3552 radyan. Yakın insan modelleri 7.518 ile 9.118, uzaklar 938 ile 1.158 üçgen. Kemik dizileri ve 16 GLB denetlendi. |
| Paket ve ses | Tıklama sonrası üç alımda kutu görünür, üç teslimatta gizli. Hedefler değişti. Alım başına iki, teslimat başına üç olmak üzere 15 osilatör başladı. Hoparlörden dinlenmedi. |
| Türkçe | 481 işletme, 12 vitrin türü, Köz ve Taksi ile 495 satır. 44 gösterim düzeltmesi, tekrarlarla 498 tabela çizimi. Ç, Ğ, İ, Ö, Ş, Ü ve ı için glif kontrolü geçti. Ticari unvanlar tek tek doğrulanmadı. |
| Trafik | 3.100 araçlık havuz, 243 park aracı. Park araçlarıyla ağaç veya palmiye arasında çakışma bulunmadı. |

### Trafik kuralları

73 yaklaşım kolu 27 kavşakta toplanıyor. Senaryolar tek kollu bir Atatürk Caddesi kavşağında, kolun kendi ekseninde koşar: dur çizgisinden ileri ve eksenin sağına metre. Lamba saati her senaryoda ayarlanır.

| Senaryo | Sonuç |
|---|---|
| Kırmızıda çizginin içinden | 90 TL ceza |
| Kırmızıda soldan dolanıp kavşağa girme | 90 TL ceza |
| Kırmızıda sağdan dolanıp kavşağa girme | 90 TL ceza |
| Kırmızıda sağ ve sol kaldırımdan | 90 TL ceza, iki yönde ayrı ayrı |
| Kırmızıda sağa dönüş | 90 TL ceza |
| Yeşilde ve sarıda giriş | Ceza yok |
| İçerideyken kırmızıya dönme | Ceza yok |
| Aynı geçişte kutu içinde dolaşma | Tek ceza. Çıkıp yeniden girince ikinci ceza, toplam 180 TL |
| Ters yönden geçiş, kutunun 7 metre dışından geçiş, çizgiden önce durma | Ceza yok |
| Çizgide durup geçitteki yayayı bekleme | 10 TL bonus, aynı geçitte ikinci kez ödenmez |
| Gerçek fizikle tam gaz, kırmızı ve yeşil | 90 TL ceza ve 0 TL |
| Kırmızıda geçitteki yayaya çarpma | 690 TL: iki ceza birlikte |
| Cezadan sonra teslimat | O paketin 30 TL bonusu yok, sonraki iki pakette var |

Tarayıcıda aynı kavşaktan tam gazla kırmızıda geçildi. Bildirim "Kırmızı ışık ihlali - 90 TL ceza", kazanç göstergesi -90 ₺ oldu.

### Yeni alana rotalar

Trafik kapalı, ışıklar açık. Otomatik sürüş üç rotayı da cezasız bitirdi, deniz ve yapı içine girmedi.

| Rota | Yol | Süre | Kırmızıda bekleme |
|---|---:|---:|---:|
| Gündoğdu'daki eski başlangıçtan Liman Önü ve Gar'a, 2 teslimat | 2.106 m | 163 sn | 0 sn |
| Gar'dan Lozan, Montrö ve 9 Eylül kapılarına, 3 teslimat | 3.501 m | 294 sn | 18,2 sn |
| Gar'dan eski veri kutusunun doğusuna, x = 1.400 m ötesine | 2.560 m | 232 sn | 26,1 sn |

Eski dünyanın duvarı x = 1.223 m ve y = -1.658 m çizgisindeydi. Yeni sınırlar batıda -1.482, doğuda 1.744, kuzeyde -2.432, güneyde 1.769 metre. Sekiz adlı durağın hepsine Gar'dan gidilip dönülebiliyor.

### Yerleşim

Yakındaki her yol parçasına en yakın nokta bulundu. Mesafeden o yolun yarı genişliği çıkarıldı. Nesne merkezlerinin en küçük net payı aşağıda. Bu ölçüm nesnenin tüm yüzeyini kapsamaz.

| Tür | Sayı | En az pay (m) |
|---|---:|---:|
| Işık | 71 | 0,278 |
| Lamba | 3.117 | 0,193 |
| Ağaç | 2.464 | 0,327 |
| Palmiye | 436 | 0,365 |
| Bank | 104 | 0,689 |
| Durak levhası | 58 | 0,620 |
| Durak kabini | 26 | 2,060 |
| Masa | 535 | 0,734 |

Masaların 107'si Kıbrıs Şehitleri, 252'si Kordon boyunca. Çöp kutusu, saksı, bisiklet parkı, agav ve baba merkezlerinde de yol ihlali bulunmadı. Cumhuriyet Meydanı'nın ortasından geçen çizgi açık. Döşeme ve palmiyeler duruyor, anıt ve kaide yok. Gündoğdu'daki Cumhuriyet Ağacı ayrı bir konumda. Lozan Kapısı'nın iki ayağı haritadaki kapı yapısının önünde, kaldırımda duruyor.

Kordon, Kıbrıs Şehitleri, Gazi Osman Paşa, Konak, Cumhuriyet ve Gündoğdu örnek kadrajlarında belirgin çift zemin şeridi görülmedi. Gar, Kıbrıs Şehitleri'nin kuzey ucu, Lozan Kapısı ve Kordon'un liman ucu için birer kare alındı. Gerçek alan adları ve yayın başlıkları denenmedi.

### Harita verisi

Veri 16 Aralık 2026 tarihli OpenStreetMap kayıtlarından, aynı Overpass sorgusunun geniş kutusuyla üretildi. Eski kutudaki 1.342 yolun 1.337 tanesi aynı geometriyle duruyor, askeri parsel içindeki 5 servis yolu atıldı. 452 işletmenin hepsi yerinde.

| | Eski harita | Geniş harita |
|---|---:|---:|
| Kutu | 2,44 × 3,32 km | 3,23 × 4,20 km |
| Yol, bina, işletme | 1.342 / 18.081 / 452 | 1.764 / 23.493 / 481 |
| Trafik ışığı, geçit | 65 / 173 | 71 / 178 |
| `izmir.json` | 3.260.369 bayt | 2.683.874 bayt |
| `izmir_detay.json` | 211.030 bayt | 242.069 bayt |
| Toplam, açılmış | 3.471.399 bayt | 2.925.943 bayt |
| Toplam, gzip düzey 6 | 693.918 bayt | 796.627 bayt |

Alan %67, bina sayısı %30 büyüdü. Açılmış boyut %16 küçüldü, çünkü dosya artık boş bina alanlarını ve yol koordinatlarının ikinci kopyasını taşımıyor. Tarayıcının ayrıştırdığı metin budur. İndirilen gzip gövdesi 102.709 bayt büyüdü: yeni 5.412 binanın ve 422 yolun koordinatları. Ana katmanda askeri parsellerin içindeki 36 kayıt atıldı. Ham Overpass yanıtı 14,4 MB, `tools/.cache/` altında kalır ve depoya girmez.

### Performans

Apple M5 Pro, arayüzsüz Chrome 159, ANGLE Metal, 2560 × 1440. İlk sunumdan sonra 60,009 saniyede 3.601 animasyon karesi, yaklaşık **60,0 FPS**. Açılışı da içeren oyun göstergesinde ortalama 59,3 FPS, en düşük bir saniyelik değer 17,7 FPS, ilk sunum 2,37 saniye. Geceye geçiş ve dönüş çalıştı.

Aynı makinede eski ve yeni sürüm 1280 × 720 çözünürlükte 40 saniyelik demoyla karşılaştırıldı. %1 düşük, en yavaş yüzde birlik karelerin ortalamasıdır.

| Koşul | Eski harita | Geniş harita |
|---|---:|---:|
| Metal, ortalama / %1 düşük FPS | 60,0 / 59,5 | 60,0 / 59,5 |
| Metal, ilk sunum | 2,13 sn | 2,30 sn |
| İşlemci 4 kat yavaşlatılmış, ortalama / %1 düşük FPS | 56,0 / 20,6 | 59,8 / 41,6 |
| İşlemci 4 kat yavaşlatılmış, ilk sunum | 6,60 sn | 7,65 sn |
| Yazılımla çizim (SwiftShader), 640 × 360 | 2,5 FPS | 3,4 FPS |
| Çöp toplama sonrası JS belleği | 242 MB | 275 MB |
| Kıbrıs Şehitleri gezi kamerası | 60,0 FPS | 59,9 FPS |

İki demo farklı yerde geçer: eskisi Kordon'da, yenisi Gar çevresinde. Bu yüzden satırlar birebir aynı sahneyi karşılaştırmaz. Aynı yere bakan gezi kamerasında fark ölçüm gürültüsü düzeyinde. Yavaşlatılmış işlemcide ilk sunum yaklaşık bir saniye uzadı: daha çok bina ve yol kuruluyor. Zayıf bir telefon ya da tümleşik ekran kartı denenmedi.

Yeni tarayıcı oturumunda 75 HTTP yanıtının gövdeleri toplam 10.699.250 bayt sıkıştırılmış, 18.811.137 bayt açılmış. Eski sürümde 74 yanıt 10.586.008 ve 19.331.166 bayttı. Navigation Timing ve Resource Timing değerlerine HTTP başlıkları dahil değil. Sunucu metin, JSON, HDR ve GLB için küçülüyorsa gzip düzey 6 uyguladı. Canlı CDN sonucu değişebilir. JavaScript veya kaynak yükleme hatası yok. WebGL hata kodu 0. Rapier 0.17.3 başlatma imzası için eskime uyarısı veriyor.
