# Kordon'un oynanabilir cepheleri

Kordon haritası yüklenirken `KuryeSokak.cpp` duvar kenarlarını `KordonCepheleri` işlevine verir. `Mahalle.cpp`, önceki t44 üreticisinin yerine `T49.inl` içindeki sabit yerleşimi kullanır. Oyunda çekim bayrağı, aralık numarası, fotoğraf veya kamera izine bağlı bir bina seçimi yoktur.

## Harita

T48’deki 66 sayısal cephe tarifinin tamamı kullanılır. Bitişik evleri bağımsız parsellere ayırınca 70 cephe parçası çıkar. 55 örgüye kafe kapamaları da dahildir. 20 kıyı parçasına temel, söve, yan ve arka yüzler, kat çizgileri, camlar ve çatı eklenir. Sekiz kuzey cephesi mevcut kabuklarını kullanır. Güneyde 11 ön sıra bloğu, arkadaki yüksek bina ve üç iskele yapısı yer alır.

T48’de aynı bina farklı aralıklarda farklı konumlara taşınabiliyordu. Oyunda yollar, teslimat noktaları ve parsel sınırları sabittir. Özellikle kuzeydeki şantiye, 1479 köşesi ve müze çevresinde aynı kameradan görünen cephe ve örtülme değişir. Güneydeki kısaltılmış yol korundu. Çekimin kaldırım dekoru bire bir korunmadı. Düşük çıkmalar geri çekildi, kapalı teraslar mevcut kafe alanlarına yerleştirildi. Yerel karşılaştırmada bu farklar korunur.

| Oyun örgüleri | Mac | WebGPU |
|---|---:|---:|
| Üçgen | 12.754.137 | 74.474 |
| Örgü | 55 | 55 |
| Malzeme | 8 | 1 |
| Doku | 24 | 2 |
| Toplam Unreal varlığı | 87 | 58 |

Sayılar tüm şehri veya bir karede çizilen üçgenleri göstermez. Mac sütunu Unreal'ın Nanite kaynak sayımı, web sütunu birinci ayrıntı düzeyi sayımıdır. Karşılaştırma için t48’deki 66 bağımsız modelin Nanite toplamı 12.812.311’di. Kesim, parsel birleşimleri ve ek kabuklar nedeniyle toplamlar aynı değildir.

## Aydınlatma ve malzemeler

Gündüz güneşi ufkun 22,5 derece üzerinde. Renk sıcaklığı 5110 K, aydınlık düzeyi 62.000 lüks. Gökyüzü ışığı, mavi gölge kazancı, 1,055 kontrast, 0,105 bloom ve sıfır vinyet kullanılır. Mac’te yazılımsal Lumen, mesafe alanları ve sanal gölge haritaları açık. Nanite uzak yüzlerde piksel boyuna göre sadeleşir. Sabit güneş altında Lumen yüzey önbelleği daha seyrek yenilenir. Normal sürüşte kullanılmayan kaba gölge sayfaları kapalıdır. T44 ile aynı dinamik çözünürlük aralığı kullanılır.

[Kaynakların künyesi](../LISANSLAR.md) ve [üretim sırası](../Scripts/t49/README.md) depodadır. Web’de renk ile gölge ve normal ile pürüzlülük iki ayrı atlasta saklanır. Kaynak atlaslar 2048 × 1024, Wasm dünya dokusu sınırı 1024 × 512’dir. WebGPU otomatik doku akışı sabit kameralarda en küçük mip düzeyinde kalabildiği için tarayıcı başlangıcında pişmiş doku zincirleri belleğe alınır. Bu seçim daha fazla bellek kullanabilir. Mac’e göre özellikle yakın vitrinler ve ince korkuluklar daha yumuşaktır.

## Doğrulama

- 81 kıyı duvarının köşe ve yükseklikleri, 11 güney bloğu ve 12 kapama hem geometri hem kutu listelerinden kontrol edilir. Üç girintili girişteki dokuz boş temas gerçek vitrinler eklenerek giderildi.
- 100 boyuna, 367 enine hat ve 391.099 adımlık t42 taraması aynı mesafe eşiğini kullanır. Web taramasında Mac örgüleri yerine ayrı web örgüleri ve bölge bloklarının 0,035 hata payıyla üretilen sürümleri okunur.
- 32 trafik senaryosu, menü, iki haritada oynanış, anıtlar, beş teslimat, t38 geometri, esnaf, yaşam, vapur, yaya ve sınır kontrolleri ile t41 denetimi yürütülür.
- Test kamerası yalnızca yerel denetim sayfasının başlangıç verisine eklenir. Web’deki üç açı t47’nin 2, 3 ve 6. aralıklarındadır. T48 zaman düzeltmeleri hesaba katıldığında kliplerdeki sıfır tabanlı kareler 130, 51 ve 24’tür.
- Yerel MP4 toplam 2.136 kare ve 30 kare/sn. 1.836 kare karşılaştırmadan sonra 300 kare kesintisiz scooter sürüşü gelir. Son bölümde oyun kamerası, yol fiziği, trafik ve yayalar kullanılır. HUD gizlidir. Ses parçası t48’deki yerel Kordon ambiyansıdır.
- Referans görüntüleri, panolar, çekimler, ham kayıtlar ve pişmiş paketler depoya dahil edilmez.

## Son paketler ve performans

| Paket | Çözünürlük | Ortalama FPS | En yavaş %1 FPS | Boyut |
|---|---|---:|---:|---:|
| Mac, t44 | 2560 × 1440 | 68,17 | 51,69 | |
| Mac, t49 | 2560 × 1440 | 65,47 | 47,31 | 3.094,32 MB |
| Chrome, anıtsız | 1920 × 1080 | 58,10 | 52,84 | 284,47 MB |
| Chrome, anıtlı | 1920 × 1080 | 58,18 | 52,38 | 346,77 MB |

Üç dakikalık sürüşler ayrı ayrı ölçüldü. Mac ortalaması t44'e göre %3,96 düştü. Alt sınır 61,353 FPS. Mac, t44 ile aynı dinamik iç çözünürlük aralığını (%60 ile %75) kullandı. Chrome ekran ölçeği %100. Chrome 159.0.8154.59 geçici ve sessiz profilde, başsız çalıştı. Boyutlar ondalık MB cinsinden. Anıtlı sitenin tamamında 350.000.000 bayt sınırına kadar 3.232.220 bayt pay kaldı. Kordon için ek indirme yok. Her web profili bir kez pişirildi. Doku akışı ayarı yalnızca HTML başlangıcında değişti.
