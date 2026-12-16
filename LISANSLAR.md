# TRA kaynakları ve lisanslar

TRA için yazılmış kod ve üçüncü taraf içeriği taşımayan özgün modeller [MIT](LICENSE) kapsamındadır. [Dağıtım notu](ACIK_KAYNAK_NOTU.md), [Fab listesi](FAB_VARLIKLARI.md) ve [hafif oyunun künyeleri](lite/public/assets/LISANSLAR.md) ayrı hakları ve dışarıda bırakılan dosyaları açıklar.

## t38 Geniş İzmir

© [OpenStreetMap katkıda bulunanları](https://www.openstreetmap.org/copyright). 16 Aralık 2026 tarihli İzmir kesitinden uyarlanan [yol, bina, park ve sınır verisi](Source/Maps/t38/) [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) kapsamındadır. Uyarlama, yolların sıkıştırılmasını, liman dönüşünü ve kat tahminlerini içerir. [Ağ](Scripts/t38_ag.py), [yerleşim](Scripts/t38_esik.py) ve [günlük rotalar](Scripts/t38_yasam.py) bu veriden üretilir. Türetilmiş harita tabloları aynı koşulları korur.

Gar, iskele, kapılar, otoparklar, dükkan ve cephe modülleri, sokak eşyaları, iki yolcu gemisi ve yıpranma desenleri proje için kod ve Blender ile üretildi. İşletme adları kurgudur. Yeni yazı tipi dosyası dağıtılmıyor. Yerel pişirmede kullanılan karakterler, animasyonlar, müzik, ses ve özel anıt varlıkları Git dışında kalır.

Yerel karşılaştırma fotoğrafları dokuya veya modele aktarılmadı. Anıt ve kaidesi için [hassas içerik kuralları](docs/HASSAS_ICERIK.md) geçerlidir. Varsayılan web paketinde ikisi de yoktur.

## t41 gerçekçilik

Yıpranmış zemin ve cepheler için aşağıdaki doku kaynakları kullanıldı. Hepsi [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/) ile yayımlanmıştır ([ambientCG lisansı](https://docs.ambientcg.com/license/), [Poly Haven lisansı](https://polyhaven.com/license)). 16 Aralık 2026 tarihinde 1K çözünürlükte indirildi ve `Scripts/t41_doku.py` ile dört ortak dokuda birleştirildi (`Source/Textures/t41_*.png`, oyunda `Content/Genis/T41_*`).

| Kaynak | Yazar | Site | Oyundaki doku ve kullanım |
|---|---|---|---|
| [Road012B](https://ambientcg.com/view?id=Road012B) | Lennart Demes | ambientCG | `T41_Asfalt`: asfalt rengi |
| [AsphaltDamageSet001](https://ambientcg.com/view?id=AsphaltDamageSet001) | Lennart Demes | ambientCG | `T41_Hasar`: çatlak ve dökülmüş asfalt |
| [AsphaltDamageSet002](https://ambientcg.com/view?id=AsphaltDamageSet002) | Lennart Demes | ambientCG | `T41_Hasar`: çukur |
| [ManholeCover009](https://ambientcg.com/view?id=ManholeCover009) | Lennart Demes | ambientCG | `T41_Hasar`: rögar kapağı |
| [ChewingGum001](https://ambientcg.com/view?id=ChewingGum001) | Lennart Demes | ambientCG | `T41_Hasar`: sakız lekeleri (yalnız opaklık haritası) |
| [PaintedPlaster009](https://ambientcg.com/view?id=PaintedPlaster009) | Lennart Demes | ambientCG | `T41_Maske` R: sıva dökülmesi (yükseklik haritasından) |
| [Rust007](https://ambientcg.com/view?id=Rust007) | Lennart Demes | ambientCG | `T41_Maske` G: pas |
| [Leaking006](https://ambientcg.com/view?id=Leaking006) | Lennart Demes | ambientCG | `T41_Maske` B: akıntı izi |
| [Leaking010A](https://ambientcg.com/view?id=Leaking010A) | Lennart Demes | ambientCG | `T41_Maske` B: akıntı izi |
| [SurfaceImperfections017](https://ambientcg.com/view?id=SurfaceImperfections017) | Lennart Demes | ambientCG | `T41_Maske` A: toz ve kir |
| [Damaged Plaster](https://polyhaven.com/a/damaged_plaster) | Amal Kumar | Poly Haven | `T41_Siva`: dökülen sıvanın altındaki tuğla ve astar |

- İskele, branda, sac çit, plastik bariyer, koni, duba, konteyner, yığınlar, uyarı levhaları, kepenkler ve tahta çakılı pencereler koddan üretilir (`Source/Kordon/Private/T41.inl`, `Mahalle.cpp`); dış kaynaklı model yoktur. Levhalarda yazı, firma, kurum ya da marka adı yoktur.
- Zemin kusurlarının, şantiyelerin ve eski binaların yerleşimi `Scripts/t41_sehir.py` çıktısıdır. Yol ağı ve bina izleri © [OpenStreetMap katkıda bulunanları](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
- Referans fotoğraflar oyuna girmedi. Sanat yönü için yalnız Wikimedia Commons'tan açık lisanslı 34 fotoğrafa bakıldı (CC BY-SA 25, CC BY 7, CC0 2); liste ve atıflar yerel `t41-fable-gercekcilik/KAYNAKLAR.md` dosyasındadır. Hiçbir fotoğraf dokuya ya da pakete alınmadı. Google görüntüsü, Fab, Megascans, MetaHuman ve City Sample varlığı kullanılmadı.
- Hazırlık sırasında indirilen ama oyunda kullanılmayan CC0 varlıklar depoya ve pakete alınmadı (Road006, Asphalt026C, PavingStones149 ve 152, PaintedPlaster012, Plaster007, RoadLines032C, CorrugatedSteel003, Tape002, Ground029; Poly Haven concrete_debris, corrugated_iron_02, cement_bag, concrete_road_barrier_02, WetFloorSign_01, water_manhole_cover, trashbag).

## t48 Kordon video çekimi

- Yerel görsel başvuru Doruk'un 16 Aralık 2026 tarihli Kordon ekran kaydıdır. Google Maps ve Street View görüntüleri kendi hak sahiplerine aittir. Referans akışı yerel karşılaştırma panolarında ve videonun solunda kalır. 39,8 ile 42,4 saniye arası kullanılmaz. Görüntüler için dağıtım veya açık lisans beyanı yoktur.
- Yeni cepheler, levha geometrisi, pencere ve kapı parçaları, geçici yapılar ve görünür çevre ayrıntıları `Scripts/t48` altında kodla üretilir. Tabelalar genel veya kurgusal yazı taşır. İşletme logosu alınmadı. Renkler gözle seçildi. Malzemeler yerel olarak üretilen köşe renkleri ve işlemsel gölgelendiriciyle oluşturuldu. Yeni harici doku, model veya CC0 seti yoktur.
- Kaynak görüntüden doku kesilmedi. Fotoğraf yansıtması ve fotogrametri kullanılmadı. Video veya pano pikselleri oyun, model, malzeme, depo ya da paket içinde bulunmaz. Çekim katmanı editöre özeldir.
- Karşılaştırmadaki iki başlık macOS üzerindeki Futura Bold ile yerel olarak dizilir. Font dosyası dağıtılmaz. Arka plan sesi t47 ile aynı yerel Kordon ambiyansıdır. Mevcut oyun varlıklarının künyeleri değişmedi.

## t49 Kordon oyun cepheleri

Cepheler ve kafe kapamaları, t48'in sayısal yapı tariflerinden üretildi. Sabit yerleşim için © [OpenStreetMap katkıcıları](https://www.openstreetmap.org/copyright), ODbL 1.0. Yeni tabelalar ve teslimat kodları genel veya kurgusaldır. Street View yalnızca yerel karşılaştırma için kullanıldı. Görüntü pikselleri oyun veya doku üretiminde kullanılmadı.

Doku setleri [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) ile sunulur. [ambientCG lisansı](https://docs.ambientcg.com/license/) ve [Poly Haven lisansı](https://polyhaven.com/license/).

| Yüzey | Set | Üretici | Tekrar |
|---|---|---|---|
| Sıva | [Plaster007](https://ambientcg.com/view?id=Plaster007) | Lennart Demes, ambientCG | 2 m |
| Boyalı sıva | [PaintedPlaster012](https://ambientcg.com/view?id=PaintedPlaster012) | Lennart Demes, ambientCG | 2 m |
| Kesme taş | [Large Sandstone Blocks](https://polyhaven.com/a/large_sandstone_blocks) | Rob Tuytel, Poly Haven | 3 m |
| Mermer kaplama | [Marble012](https://ambientcg.com/view?id=Marble012) | Lennart Demes, ambientCG | 2 m |
| Beton | [Brushed Concrete](https://polyhaven.com/a/brushed_concrete) | Dimitrios Savva ve Dario Barresi, Poly Haven | 2 m |
| Cam üzerindeki izler | [SurfaceImperfections017](https://ambientcg.com/view?id=SurfaceImperfections017) | Lennart Demes, ambientCG | 40 cm |
| Metal doğrama | [Metal032](https://ambientcg.com/view?id=Metal032) | Lennart Demes, ambientCG | 1 m |
| Ahşap kepenk | [Wood048](https://ambientcg.com/view?id=Wood048) | Lennart Demes, ambientCG | 80 cm |

Renk, DirectX normal ve pürüzlülük haritaları 1K kaynaklardan uyarlandı. Mermer, cam, metal ve ahşapta AO kaynak yükseklik haritasından hesaplandı. Diğer dört yüzeyde kaynağın AO haritası kullanıldı. Mac camında yüzey izleri ve Lumen yansımaları kullanıldı. Web atlasında gökyüzü geçişi ve yüzey gölgesi renk kanalına, kabartma ve pürüzlülük ikinci dokuya pişirildi. Dalgalar, pergola ve direkler t48 ölçülerinden kodla üretildi.
