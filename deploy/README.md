# Oyun yayını

[Kaynak motorlu derlemeyi](../docs/DERLEME.md) bakımcı makinesinde üret. Oyun içeriği, marka ve ses izinleri açıklığa kavuşana kadar çıktı yereldir. GitHub yayını ayrı karardır. Actions yayın yapmaz.

Yalnız Doruk onayından sonra Cloudflare Pages **Free** hesabında [Direct Upload](https://developers.cloudflare.com/pages/get-started/direct-upload/) kullanılır. Yeni proje için Wrangler `pages project create` ile üretim dalı `main` seçilir. `pages deploy` ile yalnız `Browser/yayin` içeriği, kökte `_headers` dahil, proje adı ve `main` dalı belirtilerek yüklenir. Git entegrasyonu, otomatik yayın, Workers ve Functions yoktur.

[Free sınırları](https://developers.cloudflare.com/pages/platform/limits/) site başına 20.000 dosya, dosya başına 25 MiB, ayda 500 derleme. [Statik istekler](https://developers.cloudflare.com/pages/functions/pricing/) ücretsizdir. Hesap ve kota doğrulanamazsa dur. Ücretli plana geçme.

Üretim alanını proje listesinden doğrula. Geçici dağıtım adresini kullanma. Gerçek adreste [başlıkları](../Browser/_headers), HTTPS, parça önbelleği, menü ve hafif oyunu dene. Birleşik Wasm ve IoStore isteklerinde aralık desteğini kontrol et.

[Site kabuğu](vercel-tra/index.html) yalnız doğrulanmış üretim adresine üst düzey yönlendirme yapar. Oyun verisi siteye kopyalanmaz. Bu sayede yeni sayfanın COOP ve COEP başlıkları geçerlidir. Çerçeve izni gerekmez. Site için `Cache-Control: no-cache` ve `Referrer-Policy: no-referrer` önerilir. Sitenin içerik güvenlik politikası satır içi betiği engelliyorsa yalnız son betiğin özetine izin ver veya aynı hedefe HTTP yönlendirmesi kullan. `/tra` değişikliği ayrı bir onay ve yayın gerektirir.
