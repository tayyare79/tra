# İzmir sahnesi için ölçü ve dayanaklar

> These notes distinguish measured footprints from approximate dimensions. Coordinates refer to the local İzmir map.

© [OpenStreetMap katkıda bulunanları](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Metre cinsinden yerel harita merkezi 38,4270° K ve 27,1380° D. X doğuya, Z güneye gider. Hesap tools/build_map.py ile aynı düzlemsel projeksiyonu kullanır. OSM'den hesaplanan boyutlar, bina dış sınırının döndürülmüş en küçük kapsayıcı dikdörtgenine aittir. Bir yapıdaki çıkıntılar ve girintiler bu dikdörtgenin tamamını doldurmayabilir. Ölçüler röleve kesinliğinde değildir.

## Yapılar

| Yapı | Kaynakla doğrulanan veya haritadan hesaplanan | Modeldeki yorum |
|---|---|---|
| Konak Saat Kulesi | [İzmir Büyükşehir Belediyesi](https://www.izmir.bel.tr/tr/SaatKulesi/208) ve [Konak İlçe Milli Eğitim Müdürlüğü](https://konak.meb.gov.tr/www/konak/icerik/268). 1901, 25 m yükseklik, 81 m² taban, dört basamak ve dört kat, sekizgen gövde, dört adet 75 cm saat. Şartnamede fıskiye hazneleri 1,40 × 1,40 × 0,75 m. [Gövde](https://www.openstreetmap.org/way/404799330) ve [meydan](https://www.openstreetmap.org/way/863380997). | Merkez (-809,45, 897,10). OSM'deki 17,75 m etiketli gövdenin kutu merkezi kullanıldı. Sütun kümelerinden çıkarılan çeşme ekseni güneyden doğuya yaklaşık 30,4°. Kadranlar aradaki yüzlerde. 81 m² haç planı, dört sebil ve hazne dış çapı 1,40 m. Kemer profili, motifler, saatin gösterdiği zaman ve kat detayları [fotoğraftan](https://tr.wikipedia.org/wiki/İzmir_Saat_Kulesi) yorumlandı. |
| Konak Yalı Camii | [OSM 401967283](https://www.openstreetmap.org/way/401967283) yaklaşık 10,82 × 10,14 m ve 8 m yükseklik etiketi. [İl Kültür ve Turizm Müdürlüğü](https://izmir.ktb.gov.tr/TR-77461/konak.html) sekizgen plan, taş ve çini. | Yaklaşık 10,1 m karşılıklı yüz aralığı. Minare yeri komşu OSM parçasına, kubbe ve çini oranı [fotoğrafa](https://tr.wikipedia.org/wiki/Konak_Yalı_Camii) dayanır. 8 m etiketinin kubbeyi kapsayıp kapsamadığı belirsiz. Gövde ve kubbe ayrı modellendi. |
| Hisar Camii | [OSM 49422242](https://www.openstreetmap.org/way/49422242) yaklaşık 33,16 × 29,42 m. [Visit İzmir](https://www.visitizmir.org/tr/Destinasyon/12030) ve [belediye](https://www.izmir.bel.tr/tr/HisarCami/223) merkezi kubbe, altı yan kubbe ve tek şerefe. | Oturum ölçüsüne göre 33,16 × 29,42 m ana kütle. Kubbe ve minare yükseklikleri [fotoğrafa](https://tr.wikipedia.org/wiki/Hisar_Camii) göre tahmini. |
| Pasaport | [OSM 865571919](https://www.openstreetmap.org/way/865571919) yaklaşık 70,15 × 9,74 m, uzun eksen doğudan güneye 35,8°. [İskele](https://www.openstreetmap.org/node/392467508) ve [belediye](https://www.izmir.bel.tr/tr/PasaportIskelesi/266). | [Fotoğraftaki](https://tr.wikipedia.org/wiki/Pasaport_İskelesi) sarı yapı ile bağlantı galerisi birlikte yorumlandı. 70,15 m birleşik uzunluğun bina ve galeri arasındaki paylaşımı tahmini. |
| Konak İskelesi | [OSM 48598130](https://www.openstreetmap.org/way/48598130) yaklaşık 62,01 × 29,52 m dış zarf. [Yanaşma noktası](https://www.openstreetmap.org/node/27779129). | [Fotoğraftaki](https://tr.wikipedia.org/wiki/Konak_Vapur_İskelesi) beyaz iki katlı ana blok, koyu kırma çatı ve alçak geçit basitleştirildi. Ana kütleler kademeli, bina platformu 62,01 × 29,52 m. Vapurların seyri temsili. |
| Alsancak Garı | [OSM 182704919](https://www.openstreetmap.org/way/182704919) çatı poligonu yaklaşık 129,70 × 60,64 m. [Mimari açıklama](https://izmirdergisi.com/tr/mimari/689-alsancak-gari-2) ve [istasyon fotoğrafları](https://tr.wikipedia.org/wiki/Alsancak_Garı). | Çatı sınırı istasyonun konum ve doğrultusunu verir. Giriş cephesi, kemer dizisi ve gerideki yüksek bekleme salonu yaklaşık 44 m cephe genişliği ile temsil edildi. Peronların bütünü modellenmedi. |

## Kordon kesitleri

[Atatürk Caddesi 762695316](https://www.openstreetmap.org/way/762695316) tek yön ve tek şerit. [Bisiklet yolu 209055332](https://www.openstreetmap.org/way/209055332) ve [913402650](https://www.openstreetmap.org/way/913402650) üzerinde genişlik etiketi 3 m. Park, çim, bisiklet ve yaya yolları ile deniz çizgisi ayrı geometrilerdir. Karşı kıyı için ek OSM sorgusundaki 27 kıyı parçası kullanıldı. Ufukta binaların boyu ve dağ silueti temsili.

Aşağıdaki değerler iki veri dosyasından hesaplandı. Başlangıç, yolun kuzey ucudur. Yol boyunca verilen mesafede eksene dik ve denize doğru bir kesit alındı. Park ve çim sütunları poligonla kesişim uzunluğudur. Son iki sütun yol ekseninden ilgili hattın merkezine uzaklığı gösterir.

| Başlangıçtan mesafe | En yakın kıyı | Park | Çim poligonları | Bisiklet | Kıyı yaya hattı |
|---|---|---|---|---|---|
| 260 m | 51,6 m | 40,6 m | 27,5 m | 39,1 m | 46,9 m |
| 700 m | 60,5 m | 57,8 m | 42,8 m | 48,3 m | 56,2 m |
| 1.150 m | 51,9 m | 41,8 m | 19,4 m | 38,2 m | 47,5 m |
| 1.400 m | 52,0 m | 43,6 m | 18,8 m | 38,5 m | 46,5 m |

**Ölçüsü doğrulanamayanlar** için kullanılan varsayımlar şunlar. Yönlendirmede tek şerit genişliği 4,6 m, kıyı kaplaması 5,1 m, etiketsiz yaya bağlantısı 2,5 m, deniz duvarı üst kotu 0,42 m. Palmiye dizisi kıyıda 19 m, yol tarafında 14 m aday aralıkla oluşturuldu. Engeller veya dar kesitler nedeniyle boşluklar değişir. OSM'de Kordonboyu parkında tek tek palmiye noktaları bulunmadı. [Kordon fotoğrafı](https://tr.wikipedia.org/wiki/Kordon_(İzmir)) görünüm için referanstır. Bu değerlerin kesin saha ölçüsü olduğu iddia edilmez.

## 352 Atatürk Caddesi kamera noktası

- OSM 762695316 taşıt yolunun kuzeyinden 359,76 m ilerideki 8097874676 düğümü (359,8, -1423,1) başlangıç alındı. OSM ham verisinde 38,4398741 K, 27,1421259 D. Kamera deniz yönünde 0,13 m ötede, yerel (359,676, -1423,138), yaklaşık 38,439874 K, 27,142124 D. **352 için tahmini çekim konumu.** Panorama GPS verisi yok.
- Göz yüksekliği 2,50 m, kuzeyden saat yönünde yaklaşık 199,7 derece, aşağı eğim 7,9 derece, dikey görüş açısı 58,8 derece. Açılar tahmini. Fotoğraftaki yolun kaçış noktası ile bina ve iskele yönleri esas alındı. Karşı kıyı ve dağlar temsili. Güneybatıya bakan bu kadrajda Karşıyaka kuzeyde, kameranın arkasında kalıyor.
- OSM yüzey etiketi `paving_stones`. Görsel taşıt şeridi ve oluklar 5,22 m, deniz tarafı park cebi 5,21 m, yaya bağlantısı 2,23 m. Babalar 1,80 m aralıklı ve yaklaşık 0,75 m yüksek. Tente ön yüzü eksenden 4,44 m uzakta, ilk bölme 15,49 m uzunluğunda. Bunlar referans perspektifine göre **tahmini**. Park yerleri, ağaçlar, lambalar, trafik ve vapur konumları saha envanteri değil.
- Kıyı şeridinin ayrıntılı tente dizisi fotoğraf çevresindeki kesime odaklanır. Cepheler bina ayak izlerinden üretilir. Her bir konutun renk, klima, kat ve panjur konumu ayrı ayrı ölçülmedi.

## Blender uygulamasında tahmini ayrıntılar

Ölçülü plan bulunmayan parçalar fotoğraf oranlarıyla modellenmiştir. Aşağıdaki değerler modelin parametreleridir. Mimari rölöve yerine kullanılamaz.

| Dosya | Doğrulama ve tahmini kısımlar |
|---|---|
| saat.glb | [Belediye arşivi](https://izmir.bel.tr/tr/SaatKulesi/208) dört kat, dört basamak, üç dilimli kemerler ve yükseklik için dayanak. En alt haçta 10,50 m kol boyu tahmini, genişlik iki dikdörtgenin birleşimi 81 m² olacak şekilde çözüldü. 25 m tepe kotu, 0,75 m kadran, 1,40 m hazne dış çapı ve 0,75 m hazne yüksekliği kullanıldı. Kat kotları, mukarnas, musluk, fener ve alem profili tahmini. |
| yali.glb | [Visit İzmir](https://www.visitizmir.org/tr/Destinasyon/9569) çini, sekizgen, tek kubbe ve minareyi doğruluyor. Tahmini saçak 7,85 m, kubbe çapı 10,02 m, minare alem dahil 22,65 m. |
| hisar.glb | [Visit İzmir](https://www.visitizmir.org/tr/Destinasyon/12030) ana kubbe ve altı yan kubbe. Ana kubbe çapı 19,36 m, minare 38,96 m ve pencere ritmi tahmini. Avlu ve çevre hanlar tek tek modellenmedi. |
| pasaport.glb | OSM dış uzunluğu 70,15 m. Yaklaşık 40 m sarı blok, 29 m galeri, 11,51 m rıhtım genişliği ve köşe kubbesi ölçüleri tahmini. |
| konak.glb | Platform OSM dış zarfına göre modellendi. Beyaz bloğun 29 × 22 m oturumu, yeşil çatı basamakları ve camlı galeri tahmini. |
| gar.glb | [Visit İzmir](https://www.visitizmir.org/tr/Destinasyon/9377) ve [cephe fotoğrafı](https://upload.wikimedia.org/wikipedia/commons/1/15/TR_Izmir_asv2020-02_img19_Alsancak_Station.jpg). 44 m genişlik, 13 kemer, 8,48 m çaplı üst pencere ve saçak kotları tahmini. |
