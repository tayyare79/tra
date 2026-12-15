# Oyun mimarisi

> TRA serves a static Three.js scene with local assets and map data. The simulation runs at 60 Hz while the browser renders at its own pace. This guide explains the current limits and the path to another city.

## Veriden sahneye

1. [build_map.py](../tools/build_map.py) Overpass üzerinden yolları, binaları, kıyıyı, parkları, simgeleri ve işletmeleri seçer. Kutu merkezini başlangıç alır. Boylam farkını enlem kosinüsüyle ölçekler. X doğuya, haritanın Y ekseni güneye gider. Birim metredir.
2. [build_detail.py](../tools/build_detail.py) aynı ham kayıtlardan yaya bağlantılarını ve yol ölçülerini okur. Ek sorgu ışıkları, ağaçları, durakları ve kıyı ayrıntılarını getirir. [İki JSON katmanı](../public/data/) oyunun kullanacağı veridir. Tarayıcı Overpass'a bağlanmaz.
3. [index.html](../public/index.html) klasik betikleri sırayla yükler. [route.js](../public/js/route.js) ızgara, kıyı poligonu ve yönlü yol ağını tanımlar. [dispatch.js](../public/js/dispatch.js) içindeki `prepare` işletmelere cephe seçer, kapı hizasında yolları böler ve ağı kurar. Gidiş ve dönüşü olan düğümler kalır. Hedeften geriye Dijkstra aramasıyla mesafeler hesaplanır. Üç siparişin geçerli sıraları karşılaştırılır.
4. [main.js](../public/js/main.js) JSON, Rapier ve [varlıkları](../public/js/assets.js) birlikte yükler. Modül adları HTML içindeki import map ile `vendor/` dosyalarına çözülür. Three.js sahnesinde haritanın ikinci koordinatı Z, yükseklik Y olur.
5. Kareler arasında geçen süre birikir. `Ride.update` her seferinde 1/60 saniye ilerler. Uzun bir takılmada tek kareye en çok 0,15 saniye alınır. Bu nedenle düşük FPS'de oyun saati duvar saatinden geri kalabilir.

## public/js içindeki görevler

| Modül | Görev |
|---|---|
| driving, physics | Yol genişliği, yüzeyler, trafik, motor ve yakındaki Rapier gövdeleri |
| dispatch, guide | Vardiya, hedef sırası, mini harita, paket ve Web Audio |
| kit, assets | Geometri grupları, paylaşılan malzemeler, GLB, HDR ve doku okuma |
| buildings, signs | Bina karoları, vitrin atlasları ve Türkçe tabela yazımı |
| street, urban, kordon, landmarks | Döşeme, yol eşyası, sahil, özel yapılar ve gezi durakları |
| crowd, people, cafe | Yürüyüş, düşüş, oturma ve ortak 14 kemikli hareket dizileri |
| vehicles, motion, rider, camera | Araç görünümleri, kurye, yatış ve BVH ile kamera engelleri |
| sky, finish | Çevre ışığı, su, gölgeler, kenar yumuşatma ve hız efekti |

## Bütçe

İlk açılış için önerilen üst sınır sıkıştırılmış 12 MB ve açılmış 22 MB. İki sayı da HTTP yanıt gövdelerinin toplamı. GPU belleği ve disk boyutu ayrı ölçülür. Hedef, masaüstünde 2560 × 1440 çözünürlükte 60 saniyelik aynı rotada ortalama en az 50 FPS. İlk çizimi ve en yavaş saniyeyi de kaydet. [Yerel ölçüm](../kontrol/OYNANIS.md) tek bir cihazı temsil eder.

Yakın binalar 112 metrelik karolarla işlenir. Uzak insanlar daha az üçgen kullanır. Aynı nesnenin birçok kopyası tek çizim grubuna alınır. Bugün JSON dosyaları bütün olarak iner. Yeni bir malzeme veya model eklerken açılış trafiğini ve yakın planı ayrı denetle.

## İkinci bölge

[Üretim komutları](../README.md#başka-bir-şehri-nasıl-üretirim) yalnız veri çıkarır. Yeni bir sahne için başlangıç, teslimatlar, gezi durakları, harita sınırı ve kıyı yönünü şehre özel yapılandırmaya taşı. `coastPolygon` batıda deniz ve kesintisiz bir hat varsayar. Karşıyaka'da kıyı yönünü, iç bölgelerde denizsiz haritayı ele al. `physics.js` içindeki sınırlar, `kordon.js` içindeki yol kimliği ve `dispatch.js` içindeki ilk işletmeler İzmir'e özgüdür.

Büyük şehirler için önce küçük bir yol ağı ve başlangıç karosu yüklenebilir. Komşu karoları sürüş yönüne göre önceden getir. Sınırdaki yol düğümlerini OSM kimliğiyle birleştir, çift çizilen bina ve ışıkları ayıkla. Bellekten çıkarılan karonun ortak malzemelerini diğer karolar bitene kadar koru. Şehir değiştirirken rota önbelleğini temizle.

## Özgün modelleri yeniden üretmek

Yalnız model düzenliyorsan Blender ve glTF Transform gerekir. Komutlar seçilen çıktıyı değiştirir. Yeni bir dalda, `lite/` içinde çalıştır.

```sh
blender --background --factory-startup --python-exit-code 1 --python blender/simgeler.py -- saat
npm install --no-save --no-package-lock @gltf-transform/cli@4.2.1
GLTF_CLI="$PWD/node_modules/.bin/gltf-transform" bash blender/pack.sh public/assets/simgeler/saat.glb
node verify.mjs
```

`-- saat` kaldırılırsa altı yapı yeniden üretilir. Yalnız yeni Blender çıktılarını bir kez sıkıştır. Önizleme PNG'leri `kontrol/` içinde kalır. Hazır GLB dosyalarının üretici alanında glTF Transform 4.5.1 yazıyor. Kaynak tarifindeki CLI 4.2.1 ile bayt eşitliği bekleme.

Baş ve boyun için [lisans listesindeki MPFB2 sürümünün](../public/assets/LISANSLAR.md) bulunduğu dizini `MPFB_DIR` olarak ayarla. `blender -b -t 2 -P blender/heads.py -- "$MPFB_DIR"` komutu `public/assets/heads.json` dosyasını üretir.
