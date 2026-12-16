# TRA'ya katkı

> Serve the static game locally and test the part you change. Keep pull requests small and include source, permission and license details for every asset.

Katılım gönüllü ve ücretsiz. Kod incelemesi, hata araştırması, yazım düzeltmesi ve oyun testi de katkıdır. GitHub açılınca küçük işler için Issues, tasarım kararları için Discussions kullanacağız.

Ekip rolü için [başvuru ve deneme sürecini](docs/KATILIM.md) izle. Ana oyun için [derleme notlarını](docs/DERLEME.md) ve [dağıtım sınırlarını](ACIK_KAYNAK_NOTU.md) oku.

## Başlangıç

1. [İlk işlerden](docs/ILK_ISLER.md) birini seç. Varsa ilgili kayıtta neyi deneyeceğini yaz. Aynı işe başlayan biriyle kapsamı paylaş.
2. Depo açıldıktan sonra kendi kopyanda güncel `main` üzerinden kısa adlı bir dal oluştur. Örnek dal adı `harita/donus-oku`.
3. Hafif oyun için `cd lite`, ardından `python3 tools/serve.py` çalıştır ve [oyunu aç](http://127.0.0.1:8764/). İlk turu hem elle hem Boşluk ile dene.
4. Her commit tek bir işi anlatsın. Kısa Türkçe emir cümlesi kullan. Örnek mesaj `Harita okunu kavşaktan önce döndür`. Üretilen dosyaları kaynak değişikliğiyle birlikte açıkla.
5. PR'da sorunu, çözümü, test sonucunu ve bilinen eksiği yaz. Görsel değişiklikte aynı açıdan önce ve sonra kareleri ekle. Kişisel bilgi, konum geçmişi, anahtar ve büyük kontrol dosyası paylaşma.
6. Alan bakımcısının incelemesini bekle. Hassas içerik ayrıca [özel incelemeden](docs/HASSAS_ICERIK.md) geçer. Yayın ve dal kararlarını [yönetim belgesi](GOVERNANCE.md) açıklar.

## Neyi nerede değiştirebilirim?

Ana oyun kökteki `Source/Kordon` ve `Config` içinde. Menü `Browser/web` altında. C++ değişikliklerinde derleme hedefini ve sürüş senaryosunu belirt. Ham Fab içeriği veya pişirilmiş paket ekleme. Aşağıdaki hafif oyun yolları ve test komutları `lite/` dizinine göre verildi.

`public/index.html` ve `style.css` arayüzü, `public/js/main.js` oyun döngüsünü başlatır. Yol ağı `route.js`, siparişler ve otomatik sürüş `dispatch.js`, trafik kuralları `rules.js`, sürüş `driving.js` ve `physics.js` içindedir. Tabela yazımı için `signs.js` kullan. OSM kayıtlarını yazım düzeltmek için değiştirme. [Mimari](lite/docs/MIMARI.md) diğer modülleri anlatır. Hazır kütüphaneleri `public/vendor/` içinde elle düzenlemek yerine kaynak sürümünü ve lisansını birlikte güncelle.

## Yerel kontrol

Node.js 22.15 veya daha yeni bir 22.x sürümü kullan. Tarayıcı testi için ilk terminalde sunucuyu açık tut. İkinci terminalde aşağıdaki komutları çalıştır.

```sh
node verify.mjs --signs
npm install --no-save --no-package-lock --ignore-scripts playwright-core@1.66.0
node_modules/.bin/playwright-core install chromium
node tools/smoke.mjs
```

Chrome kuruluysa indirme adımını atlayıp `CHROME_PATH` değişkenini yürütülebilir dosyaya ayarla. Uzun test ve ölçüm yöntemi [OYNANIS.md](lite/kontrol/OYNANIS.md) içinde. Belge değişikliğinde bağlantıları, veri değişikliğinde atıf ve harita sınırlarını da denetle. Çalıştıramadığın testi ve nedenini belirt.

## Varlıklar

- Yalnız yeniden dağıtıma, değiştirmeye ve ticari kullanıma izin veren açık lisansları kabul ediyoruz. CC0, CC BY ve MIT örnektir. NC, ND, belirsiz lisans, başka oyundan sökülmüş model ve Google veya Street View görüntüsü kabul edilmez.
- [Lisans listesine](lite/public/assets/LISANSLAR.md) her dosyanın adını, eser adını, yazarını, asıl kaynağını, lisans sürümünü ve değişiklikleri yaz. CC0 için de yazar ve kaynak gerekli. Modelin gömülü dokularını ayrıca kontrol et.
- Özgün çalışmanda hangi lisansla katkı verdiğini yaz. Ses için konuşanın açık izni gerekir. Özel izin belgesini herkese açık PR'a koyma.
- Yeni modelin cihazdaki maliyetini ölç. Büyük PNG, ham tarama, çalışma kopyası ve önbelleği dışarıda tut. Model sıkıştırması için [Blender notlarına](lite/docs/MIMARI.md) bak.

## Şehir ve şive

- Atatürk Anıtı, bayrak ve milli semboller değiştirilemez. Alay veya karikatür içeren katkı kabul edilmez. Anıt çevresindeki çarpışma ve replik kapatma korumaları kaldırılamaz.

**Şehir** için önce sınırları, OSM bağlantısını ve hedef cihazı yaz. [Üretim örneğiyle](lite/README.md#başka-bir-şehri-nasıl-üretirim) iki katmanı ayrı adla çıkar. Yolları, kıyıyı, teslimatı ve ODbL atfını denetle. Şehri tanıyan birinden gözden geçirmesini iste. İzmir regresyonlarını çalıştır.

**Şive** için bölgeyi ve konuşma bağlamını öner. [Paket taslağına](docs/SIVE_PAKETI.md) göre metni önce o konuşma biçimini kullanan kişilerle değerlendir. Onaylı kaydı, lisansı ve izin durumunu eşleştir. Ses kapalıyken metnin okunabildiğini sınayacak bir örnek ekle.
