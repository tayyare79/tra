# Oyun mimarisi

> TRA serves a static Three.js scene with local assets and map data. The simulation runs at 60 Hz while the browser renders at its own pace. This guide explains the current limits and the path to another city.

## Veriden sahneye

1. [build_map.py](../tools/build_map.py) Overpass üzerinden yolları, binaları, kıyıyı, parkları, simgeleri ve işletmeleri seçer. Yeni bir şehirde kutu merkezini başlangıç alır. İzmir'de başlangıç 38,4270, 27,1380 noktasında sabittir, çünkü sahnedeki elle yazılmış konumlar bu noktaya göre metredir. Kutu genişlese de eski koordinatlar değişmez. Boylam farkını enlem kosinüsüyle ölçekler. X doğuya, haritanın Y ekseni güneye gider. Birim metredir. Dosya yalın yazılır: boş bina alanları ve yol koordinatlarının ikinci kopyası yoktur, `dispatch.js` içindeki `expand` yüklerken bunları geri kurar. `sinir` oynanabilir kutuyu, `kapali` askeri parsellerin dış çizgilerini verir. Parsellerin içindeki bina, yol ve nokta kayıtları iki araçta da atılır.
2. [build_detail.py](../tools/build_detail.py) aynı ham kayıtlardan yaya bağlantılarını ve yol ölçülerini okur. Ek sorgu ışıkları, ağaçları, durakları ve kıyı ayrıntılarını getirir. [İki JSON katmanı](../public/data/) oyunun kullanacağı veridir. Tarayıcı Overpass'a bağlanmaz.
3. [index.html](../public/index.html) klasik betikleri sırayla yükler. [route.js](../public/js/route.js) ızgara, kıyı poligonu ve yönlü yol ağını tanımlar. Ağ `sinir` kutusunun dışına çıkmaz. Kıyı parçaları baştan sona zincirlenir, çünkü liman rıhtımı kuzeyde doğuya döner. [rules.js](../public/js/rules.js) ışıklı yaklaşımları, dur çizgilerini ve ceza denetimini kurar. [dispatch.js](../public/js/dispatch.js) içindeki `prepare` işletmelere cephe seçer, kapı hizasında yolları böler ve ağı kurar. Gidiş ve dönüşü olan düğümler kalır. Hedeften geriye Dijkstra aramasıyla mesafeler hesaplanır. Üç siparişin geçerli sıraları karşılaştırılır.
4. [main.js](../public/js/main.js) JSON, Rapier ve [varlıkları](../public/js/assets.js) birlikte yükler. Modül adları HTML içindeki import map ile `vendor/` dosyalarına çözülür. Three.js sahnesinde haritanın ikinci koordinatı Z, yükseklik Y olur.
5. Kareler arasında geçen süre birikir. `Ride.update` her seferinde 1/60 saniye ilerler. Uzun bir takılmada tek kareye en çok 0,15 saniye alınır. Bu nedenle düşük FPS'de oyun saati duvar saatinden geri kalabilir.

## public/js içindeki görevler

| Modül | Görev |
|---|---|
| driving, physics | Yol genişliği, yüzeyler, trafik, motor ve yakındaki Rapier gövdeleri |
| rules | Işıklı yaklaşımlar, dur çizgisi, geçit yayası, kırmızı ışık ve yol verme denetimi |
| dispatch, guide | Vardiya, adlı duraklar, hedef sırası, otomatik sürüş, mini harita, paket ve Web Audio |
| kit, assets | Geometri grupları, paylaşılan malzemeler, GLB, HDR ve doku okuma |
| buildings, signs | Bina karoları, vitrin atlasları ve Türkçe tabela yazımı |
| street, urban, kordon, landmarks | Döşeme, yol eşyası, sahil, özel yapılar ve gezi durakları |
| crowd, people, cafe | Yürüyüş, düşüş, oturma ve ortak 14 kemikli hareket dizileri |
| vehicles, motion, rider, camera | Araç görünümleri, kurye, yatış ve BVH ile kamera engelleri |
| sky, finish | Çevre ışığı, su, gölgeler, kenar yumuşatma ve hız efekti |

## Trafik kuralları

Ana oyundaki `Gecit.cpp` ve `MahalleAkim.cpp` mantığı [rules.js](../public/js/rules.js) içinde aynı ölçülerle durur. OSM'deki her trafik ışığı bağlı olduğu yönlü yol parçalarına bir yaklaşım kolu verir. Kol, dur çizgisinden karşıya 6,2 metre uzanan ve iki kaldırımda 3 metre genişleyen bir kutudur. Dur çizgisi kesişen yolun kenarından geride durur, arada yaya geçidi vardır. 45 metre içindeki kollar tek kavşak sayılır ve tek giriş kararı paylaşır. Aynı kavşakta başka bir çizgiden geçilerek ulaşılan ikinci çizgi kaldırılır, kimse kavşağın ortasında durdurulmaz.

Lamba 28 saniyelik döngüyle çalışır: 11 saniye yeşil, 2 saniye sarı, 15 saniye kırmızı. Kavşağın en geniş koluyla 40 dereceden büyük açı yapan kollar karşı fazı alır. Giriş, motorun merkezi dur çizgisi düzlemini ileri yönde geçtiğinde ya da çizginin 5 metre yanından geçip kutuya yandan girdiğinde sayılır. Renk yalnız giriş anında okunur. Kavşaktan bir metre payla çıkılınca durum sıfırlanır. Başka bir sokaktan gelip çizgiyi 30 dereceden büyük açıyla kesen sürücü o kola girmiş sayılmaz.

Geçit yayası trafik saatinin saf bir işlevidir: kırmızının ikinci saniyesinde yola çıkar, 1,3 m/sn ile karşıya geçer. Çizginin 5,65 metre gerisinde, yolun içinde ve kola dönük biçimde 0,65 saniye duran sürücü, yaya geçitteyken yol verme bonusunu alır. Çarpma cezası kalabalık modülündeki temas anında yazılır.

Otomatik sürüş aynı kolları okur. Kırmızıda ve yetişemeyeceği sarıda çizgiden 1,25 metre önce durur. Öndeki araca mesafe bırakır, çok şeritli tek yönlü yolda dönüşten önce dönüş tarafındaki şeride geçer, çift yönlü yolda sağ yarıda kalır. Çevre trafiği altı saniye kıpırdayamazsa kesişen araçları kısa süre yok sayar. Kırmızıda bekleyen kuyruk bundan etkilenmez. Otomatik sürüş 12 saniye ilerleyemezse araçların arasından geçer. Bu son çare kırmızı çizgiyi ve yayayı yok saymaz.

## Bütçe

İlk açılış için önerilen üst sınır sıkıştırılmış 12 MB ve açılmış 22 MB. İki sayı da HTTP yanıt gövdelerinin toplamı. GPU belleği ve disk boyutu ayrı ölçülür. Hedef, masaüstünde 2560 × 1440 çözünürlükte 60 saniyelik aynı rotada ortalama en az 50 FPS. İlk çizimi ve en yavaş saniyeyi de kaydet. [Yerel ölçüm](../kontrol/OYNANIS.md) tek bir cihazı temsil eder.

Yakın binalar 112 metrelik karolarla işlenir. Uzak insanlar daha az üçgen kullanır. Aynı nesnenin birçok kopyası tek çizim grubuna alınır. Bugün JSON dosyaları bütün olarak iner. Geniş kutuyla alan %67, bina sayısı %30 arttı. Yalın yazım sayesinde iki harita dosyası 3,47 MB yerine 2,93 MB. Mini harita tuvali metre başına 0,9 pikselle çizilir, böylece tuval alanı eskisinden büyümez. Otomatik sürüş her adımda değil, iki metrede bir duvar taraması yapar. Yeni bir malzeme veya model eklerken açılış trafiğini ve yakın planı ayrı denetle.

## İkinci bölge

[Üretim komutları](../README.md#başka-bir-şehri-nasıl-üretirim) yalnız veri çıkarır. Yeni bir sahne için başlangıç, teslimatlar, gezi durakları, harita sınırı ve kıyı yönünü şehre özel yapılandırmaya taşı. `coastPolygon` batıda deniz ve kesintisiz bir hat varsayar. Karşıyaka'da kıyı yönünü, iç bölgelerde denizsiz haritayı ele al. Dünya duvarları ve zemin artık verideki `sinir` kutusundan gelir. `driving.js` içindeki odak bölgesi, `kordon.js` içindeki yol kimliği, `dispatch.js` içindeki adlı duraklar, semt merkezleri ve ilk üç sipariş İzmir'e özgüdür.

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
