# Kordon cepheleri ve kıyı

Kordon açıldığında `KuryeSokak.cpp` duvar kenarlarını `KordonCepheleri` işlevine verir. `Mahalle.cpp` bu işlevi `T49.inl` üzerinden derler. Yapılar gündüz, akşam ve gece aynı konumda kalır. Normal oyunda fotoğraf, zaman çizelgesi ya da çekim bayrağı gerekmez.

## Geometri

T48'in 66 sayısal tarifi, bitişik evleri ayırınca 70 cephe parçası verir. Kıyıdaki 20 parselin temeli, dönüşleri, kat çizgileri, camları ve çatısı aynı çevre çizgisinden çıkar. Kuzeyde sekiz cephe mevcut gövdelere oturur. Güneyde 11 ön sıra bloğu, arkadaki yüksek yapı ve üç iskele yapısı bulunur. 12 kafe kapamasıyla birlikte 55 sabit örgü vardır.

| Üretim sonucu | Mac | WebGPU |
|---|---:|---:|
| Bina ve kafe üçgeni | 12.753.563 | 76.314 |
| Örgü | 55 | 55 |
| Yüzey malzemesi | 8 | 1 |
| Döşeme malzemesi | 1 | 1 |
| Doku | 24 | 2 |
| Toplam T49 varlığı | 88 | 59 |

Sayılar Mac'te Unreal'ın kaydettiği Nanite kaynak üçgenlerini, web'de ilk ayrıntı düzeyini gösterir. Şehir geneli, ekranda o anda çizilen üçgenler ve çalışma anında kurulan pergola ile direkler bu sayıya girmez. Mac kaynak üreticisi 12.753.565 üçgen saydı. Unreal içe aktarım ve geçersiz yüzleri ayıklama sonrası iki üçgen daha az bildirdi.

T48'de aynı cephe, aralığa göre farklı yerde durabiliyordu. Sabit yol ve parseller nedeniyle özellikle 01, 03 ve 06'da hangi yapıların birbirini kapattığı değişir. Çekim için taşınan kaldırım eşyaları ve ağaçlar da bire bir taşınmadı.

## Görüş mesafesi ve ışık

`yerlesim.py`, `T49Veri.inl` dosyasını santimetre cinsinden üretir. Ölçüm ve çekim aynı normal oyun mesafelerini kullanır. Yalnızca geometri taraması bütün kutuları denetlemek için tüm örgüleri açık tutar.

| Grup | Önce | Sonra | Gölge ve mesafe alanı |
|---|---:|---:|---|
| Dolu Kafe00..16 parselleri | 165 m | 100 m | Kapalı |
| C09 ve C10 | 420 m | 280 m | Kapalı |
| KIS | 315 m | 220 m | Kapalı |
| C05 | 420 m | 280 m | Açık |
| Guney07..10 | 315 m | 220 m | Açık |
| Diğerleri | 315 m | 315 m | Açık |

Mac'te bina bileşenleri sabittir. Gündüz 22,5 derece, 5110 K ve 62.000 lüks korunur. Sürüşün son on saniyesinde mevcut akşam düzeni 7 derece, 4100 K ve 19.500 lüks verir. Kordon haritası normal Mac kalitesinde Lumen yansımalarını etkinleştirir. Yansıma ışınları için pürüzlülük sınırı 0,15'tir. Bu sayede daha önce yansımaların tümüyle kapalı olduğu normal oyunda cilalı camlar yansır.

C04, C07, C07Y ve C08 camları, milimetre ölçeğinde yüzey ayrıntısı oluşturulmadan önce etiketlenir. C07'nin iki tonu `#3C515C` ve `#738884`, C08'in tonu `#283C54`. Mac camında metalik değer 0,70 ve pürüzlülük 0,08 ile 0,12 arasında. Cam kaplaması sıcak güneşte kırmızı ışığı daha çok soğurur. Saydam iç mekanlar modellenmedi.

## Kıyı ve yaya yolu

`M_Dalga`, dünya konumundan 55 cm genişliğinde sıralar ve 21,6 cm genlikli dalgalar üretir. `v6route.py` ile aynı kıyı eğrisini kullanır. Kıyıdan 0,38 ile 5,89 ve 9,11 ile 13,92 metre arasındaki taş döşemeleri boyar. 6 ile 9 metre arasındaki bisiklet şeridi ve iki beyaz çizgi boş kalır. Bu kaplama çarpışma eklemez.

İskele önündeki dokuz çerçeve ve iki bayrak direği, 20 görünür ayak ile aynı merkez ve genişlikte `Direk` kutularına sahiptir. Üst kirişlerde kutu yoktur. İki sıra arasında 3,39 m net açıklık kalır.

## Web

`atlas.py` ve `proj.cpp` yerleşmiş cepheleri derinlik tamponuna yansıtır. Kat, aks ve çıkma farkları kabartma örgüsünü belirler. Renk atlasına girinti gölgesi ve camlara gökyüzü geçişi eklenir. İkinci atlas teğet normal bileşenlerini ve pürüzlülüğü saklar.

| Atlas | Pişmiş çözünürlük | Doku grubu |
|---|---|---|
| Atlas_D | 2048 × 1024 | Project01 |
| Atlas_ORM | 1024 × 512 | World |

27 kıyı parçasında kullanılabilir karo 212 × 184, kalan 43 parçada 124 × 132 pikseldir. Kıyıda her karonun yüksekliğinin en az %32'si vitrin katına ayrılır. Yalnız iki atlas `NeverStream` kullanır. Diğer dokuların akışı açıktır.

[Malzeme künyeleri](../LISANSLAR.md) ve [üretim adımları](../Scripts/t49/README.md) depodadır. Referans görüntüleri, karşılaştırma panoları, ham kayıtlar ve pişmiş paketler depoya girmez.

## Ölçüm yöntemi

T44 ve T49'un 2560 × 1440 paket koşuları aynı %60 ile %75 dinamik iç çözünürlük aralığını kullanır. T44'te de 89. saniye civarında araç durmaktadır. Bu yüzden üç dakikalık kabul ölçümüyle birlikte aynı CSV dosyalarının ilk 60 ve 88 saniyeleri de karşılaştırılır. En yavaş %1 FPS, en uzun %1 kare süresinin ortalamasının tersidir.

Önceki sürümün altı ayarla kaydedilmiş sonucu 65,47 FPS idi. Aynı paketi bu kez Epic profilinin altı değeriyle açınca 66,01 FPS çıktı. İlk 60 saniyeler 58,03 ve 57,24 FPS oldu. Ayrı 60 saniyelik eski denemelerde sırasıyla 63,74 ve 55,46 ölçülmüştü. Tekrarlardaki fark yüzünden bu ölçümlerden yalnız bina geometrisine özgü bir maliyet çıkarılamaz.

Ayarların sırası Nanite kenar uzunluğu ve en düşük görüntü ayrıntı sapması, yönlü ve yerel sanal gölge kaba sayfaları, Lumen doğrudan ve dolaylı ışık güncelleme çarpanlarıdır. Önceki değerler 1,55 / -0,25 / 0 / 0 / 64 / 128 idi. T44'ün etkin değerleri 1 / -2 / 2 / 1 / 32 / 64. Yerel gölgelerde `ShadowQuality@3` değeri 1, motorun profil öncesi başlangıç değeri 2'dir.

## R1 paket sonuçları

Mac paketinin çözünürlüğü 2560 × 1440. 60 ve 88 saniyelik sütunlar, her satırdaki tek 180 saniyelik kaydın başından hesaplandı. T44 pilotu 89,0, R1 pilotu 89,5 saniyede durdu. `Rota.cpp` içindeki pilot 606 metreye vardığında gazı bırakıp fren yapıyor.

| Sürüm | İlk 60 sn | İlk 88 sn | 180 sn | 180 sn en yavaş %1 | Ortalama iç çözünürlük |
|---|---:|---:|---:|---:|---:|
| T44 | 63,60 | 65,58 | 68,17 | 51,69 | %68,88 |
| T49 eski, altı ayar açık | 58,03 | 60,56 | 65,47 | 47,31 | %66,49 |
| T49 eski, altı değer varsayılanda | 57,24 | 61,31 | 66,01 | 44,83 | %66,04 |
| R1, altı ayar kaldırıldı | 58,15 | 61,61 | 65,91 | 37,79 | %67,68 |

R1'in bağımsız 60 saniyelik ara koşusu 57,45 FPS. Altı değerin kaynağı motor veya profil. Kordon'da yansıma yöntemi 1 ve Lumen yansımaları açık. Tam ölçüme konsol komutu verilmedi. Ortalama FPS kaybı üç dakikada %3,31 ve ilk 88 saniyede %6,06. 61,35 FPS eşiği geçildi. Tekrar Nanite ayarı eklenmedi.

Kare süreleri her noktada aynı ölçüde iyi değil. Konak'a yaklaşırken 86,69 ile 87,13 saniye arasında 130,28, 232,21 ve 126,66 ms süren üç kare var. En yavaş %1 sonucu bu sıçramaları içeriyor. Günlüklerden tek başına neden saptanamadı.

İmzalı Mac uygulaması 3.093.416.185 bayt. Anıtsız web 285.140.619 bayt, anıtlı web 347.517.615 bayt. Anıtlı sürümün toplam payı 2.482.385 bayt. Her iki sitede de aynı 59 T49 dosyası bulunuyor. Renk atlası 1.399.132, normal ve pürüzlülük atlası 350.519 bayt. İki atlasın da tüm düzeyleri pişmiş dosyanın içinde. Kordon için ek indirme yok.

## Web ölçümü ve denetimler

| Chrome 1080p | FPS | En yavaş %1 | RSS ort. | RSS tepe | Wasm | JS tepe | Örnek |
|---|---:|---:|---:|---:|---:|---:|---:|
| Anıtsız | 53,09 | 45,76 | 5.281,6 | 5.389,1 | 512 | 54,0 | 30 |
| Anıtlı | 53,14 | 45,66 | 5.587,3 | 5.673,2 | 512 | 51,4 | 30 |

Chrome 159.0.8154.59 ile her paket ayrı bir geçici profilde, 1920 × 1080 çözünürlükte 60 saniye sürüldü. Bellek değerleri MiB. RSS, bu tarayıcı örneğinin GPU dahil süreçlerindeki yerleşik sayfaların toplamı. Paylaşılan sayfaları birden çok kez içerebilir. Wasm ve JS sütunları ayrı göstergeler, RSS'ye eklenmez. Tepe değerleri örnekleme anlarının en yüksek değerleri. Eski sürüme göre bellek tasarrufu çıkarımı yapılmadı.

Giriş, WebGPU kapalıyken uyarı, menü, çim, meydan veya anıt, bölge, sokak, kaldırım ve 0, 1, 3, 4, 5 numaralı rotalar iki web sürümünde geçti. T42, editörde, Mac paketinde ve iki web paketinde 391.099'ar adımda sıfır hayalet, sıfır takılma ve sıfır sınır aşımı bildirdi. Paket rotası 606,95 metre, beş teslimat ve sıfır temas. Trafik 32 senaryo, oynanış 46 kontrol, T38 yaya testi dokuz koşu ve T41 yerleşim denetimi geçti.
