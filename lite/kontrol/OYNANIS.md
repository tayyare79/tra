# İzmir oynanış kontrolü

> The local demo completed three deliveries in headless Chrome using Apple Metal. The 60-second measurement counts rendered animation frames, separately from the fixed simulation steps. Results apply to the tested machine.

## Tekrarlama

`lite/` içinde `node verify.mjs --signs` çalıştır. Fizik ve rota testi görüntü çizmeden sabit adımlarla ilerler. Tarayıcı için [Playwright kurulumundan](../../CONTRIBUTING.md#yerel-kontrol) sonra ilk terminalde `python3 tools/serve.py --gzip`, ikinci terminalde `node tools/smoke.mjs` çalıştır. Kısa test sahne açılışını, hareketi, WebGL durumunu ve yerleşimi denetler.

`node tools/smoke.mjs --drive` gerçek zamanlı demoyu, paketleri, ses olaylarını, gece geçişini ve meydan görünümünü sınar. Mac'te `--use-angle=metal` kullanır. `CHROME_PATH` kurulu Chrome'u seçer. `SQUARE_PNG` verilirse son kare o yola yazılır. Kontrol görüntüsünü depo dışında tut.

[Oyun](http://127.0.0.1:8764/) · [1440p ölçüm](http://127.0.0.1:8764/?stats=1&demo=1&1440) · [Cumhuriyet Meydanı](http://127.0.0.1:8764/?view=cumhuriyet) · [Kordon kamera noktası](http://127.0.0.1:8764/?view=352)

## Yerel sonuçlar

| Deney | Gözlem |
|---|---|
| Demo | 3.800 fizik adımı, 63,33 oyun saniyesi, 812,47 m, 3 teslimat, 150 TL. Altı geçişte giriş hızı 46,8 km/sa. |
| Manuel sürüş | İlk paket 52,26 km/sa hızda alındı. Bekleme yok. Sıradaki hedef Özsüt. |
| Vardiya | Otomatik sürüşte üçüncü teslimatla ikinci üçlü ve rota geldi. Hız 13 m/sn. İkinci turun tamamı ölçülmedi. |
| Yaya ve araç | Temas, çevredekilerin tepkisi, düşüş, kalkış ve yeniden yürüme geçti. Yayadan gelir yok. Araç itişi 3,33 m/sn, 0,35 saniyede 10 cm üzeri hareket ve korna olayı var. |
| Yüzeyler | Asfalt, kaldırım, çim ve yaya yolunda 14 m/sn hızdan 30 tam gaz adımı sonra 16,3374 m/sn. Bina, rıhtım, direk, palmiye, baba, park, trafik, kayma ve takip kamerası kontrolleri geçti. |
| Yatış ve modeller | Sol ve sağ yatış -0,3552 ve +0,3552 radyan. Yakın insan modelleri 7.518 ile 9.118, uzaklar 938 ile 1.158 üçgen. Kemik dizileri ve 16 GLB denetlendi. |
| Paket ve ses | Tıklama sonrası üç alımda kutu görünür, üç teslimatta gizli. Hedefler değişti. Alım başına iki, teslimat başına üç olmak üzere 15 osilatör başladı. Hoparlörden dinlenmedi. |
| Türkçe | 452 işletme, 12 vitrin türü, Köz ve Taksi ile 466 satır. 44 gösterim düzeltmesi, tekrarlarla 469 tabela çizimi. Ç, Ğ, İ, Ö, Ş, Ü ve ı için glif kontrolü geçti. Ticari unvanlar tek tek doğrulanmadı. |
| Trafik | 3.100 araçlık havuz, 244 park aracı. Park araçlarıyla ağaç veya palmiye arasında çakışma bulunmadı. |

### Yerleşim

Yakındaki her yol parçasına en yakın nokta bulundu. Mesafeden o yolun yarı genişliği çıkarıldı. Nesne merkezlerinin en küçük net payı aşağıda. Bu ölçüm nesnenin tüm yüzeyini kapsamaz.

| Tür | Sayı | En az pay (m) |
|---|---:|---:|
| Işık | 65 | 0,278 |
| Lamba | 2.636 | 0,193 |
| Ağaç | 1.601 | 0,330 |
| Palmiye | 216 | 0,364 |
| Bank | 20 | 0,727 |
| Durak levhası | 53 | 0,620 |
| Durak kabini | 20 | 2,060 |
| Masa | 529 | 0,734 |

Masaların 107'si Kıbrıs Şehitleri, 252'si Kordon boyunca. Çöp kutusu, saksı, bisiklet parkı, agav ve baba merkezlerinde de yol ihlali bulunmadı. Cumhuriyet Meydanı'nın ortasından geçen çizgi açık. Döşeme ve palmiyeler duruyor, anıt ve kaide yok. Gündoğdu'daki Cumhuriyet Ağacı ayrı bir konumda.

Kordon, Kıbrıs Şehitleri, Gazi Osman Paşa, Konak, Cumhuriyet ve Gündoğdu örnek kadrajlarında belirgin çift zemin şeridi görülmedi. İki yerel sunucu arasında kabuğun klavye odağı, W, P, Esc, M, C, H, G ve Boşluk denendi. Gerçek alan adları ve yayın başlıkları denenmedi.

### Performans

Apple M5 Pro, arayüzsüz Chrome, ANGLE Metal, 2560 × 1440. İlk sunumdan sonra 60,002 saniyede 3.601 animasyon karesi, yaklaşık **60,0 FPS**. Açılışı da içeren oyun göstergesinde ortalama 59,2 FPS, en düşük bir saniyelik değer 10,82 FPS, ilk sunum 2,44 saniye. Geceye geçiş ve dönüş çalıştı.

Yeni tarayıcı oturumunda 74 HTTP yanıtının gövdeleri toplam 10.586.008 bayt sıkıştırılmış, 19.331.166 bayt açılmış. Navigation Timing ve Resource Timing değerlerine HTTP başlıkları dahil değil. Sunucu metin, JSON, HDR ve GLB için küçülüyorsa gzip düzey 6 uyguladı. Canlı CDN sonucu değişebilir. JavaScript veya kaynak yükleme hatası yok. WebGL hata kodu 0. Rapier 0.17.3 başlatma imzası için eskime uyarısı veriyor.
