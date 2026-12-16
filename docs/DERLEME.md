# Bakımcı için Wasm derlemesi

Hızlı katkı ve oyun testi için [hafif oyunu](../lite/README.md) aç. Actions yalnız kaynak denetimi, sözdizimi ve hafif sürüm testleri yapar. Unreal 5.9 kaynak motoru, izinli yerel varlıklar ve Mac araç zinciri açık CI ortamında yok. Web sürümü için Launcher kurulumu tek başına yeterli değil.

## Girdiler

- Apple Silicon bakımcı makinesinde kendi erişiminle edindiğin UE 5.9 kaynak ağacı, derlenmiş UnrealEditor, ShaderCompileWorker ve UnrealPak, Xcode, Python 3.10+, Node 22 ve Emscripten 6.0.10. Motorun Wasm kurulum notlarındaki SDK ortamını aynı Bash oturumunda yükle. `UE_ROOT` içinde `Engine/`, `WASM_EMSDK_ROOT` içinde `emsdk_env.sh` olmalı. Çalışma diskinde derleme ve çıktı için ek alan ayır.
- Projenin ayrı bir çalışma kopyasını kullan. [Fab girdilerini](../FAB_VARLIKLARI.md) yerelde edin. Sahne haritaları dış varlıklara işaret eder. Yalnız ham dosyaları almak yetmez. Bakımcıdaki içe aktarılmış ve uyarlanmış çalışma dizinleri veya eşdeğerleri gerekir. Her üretim betiğini boş projede sırayla çalıştıran doğrulanmış bir kurulum yok.
- `Source/Models`, `Source/Sokak`, `Source/V2` ve `Source/V6` seçili özgün kaynaklardır. `Scripts/build.py` ve `street.py` malzemelerle temel modelleri içe aktarır. `web_base.py` KordonWeb tabanını oluşturur. Frey, filo, V4 ve V5 türevleri için [listeyi](../FAB_VARLIKLARI.md) izle. `Scripts/v6import.py` yerel V4 ve V5 hazırlığı sonrasında blokları üretir. Masaüstü yardımcılarının bir kısmı kendi eklentilerini ve ara dosyalarını bekler. Bunlar otomatik derlemenin parçası değildir.
- Eski taç geometrisini kullanma. Blender ile kökte `blender -b -P Scripts/v6city.py -- Izmir export 1920 1` temiz kıyı, blok ve Cumhuriyet Ağacı üretir. Değiştirdiği dosyaları gözden geçir. `Content/V6` altına temiz sürümü içe aktar. `Content/Maps` altındaki KordonWeb ve dört Blok haritasının eksik referanslarını editörde denetle. Eski çalışma kopyasından kontrolsüz toplu kopyalama yapma. Sesleri izinli alternatiflerle eşleştir veya sessiz yolu test et. Radyo listesi boş. Depo kopyası varsayılan olarak sessizdir. Yalnız izinli 131 klip hazırlanırsa yerel ayarlarda `[Kordon.Audio]` altında `bUseLocalBank=True` ile bankayı aç. Ses ve radyo kabul testleri ilgili yerel içerikleri gerektirir.

[Geniş İzmir](GENIS_IZMIR.md) için Genis dizinini ve güncellenen kıyı girdilerini de hazırla. [Aktarım betiği](../Scripts/t38_web.py) tam yerel projeden yeni bir klasöre çıktı verir. Özel ses bankasını, karakterleri veya anıtı depoya ekleme.

Varsayılan profil `TRA_VERSION=t38`. V6 dizini her zaman piştiğinden bu kopyada AtliAnit dosyası ve özel Anit dizini bulunmasın. Yalnız yerel inceleme için ayrı kopyada beş parçanın tümü hazırsa `TRA_VERSION=t38-anitli` ile sahneyi ve paketi yeniden üret. İki arşivi karıştırma. Yayın için [hassas içerik kuralı](HASSAS_ICERIK.md) geçerlidir.

## Yerel komutlar

Depo kökünde önce `bash Browser/build.sh editor` ile editör modülünü oluştur. İçerik hazırlığı bittikten sonra çalıştır. `scene` sahneyi kaydeder. Arşiv ve yayın dizini önceden varsa ayrı tut.

```sh
bash Browser/build.sh wasm
bash Browser/build.sh scene
bash Browser/build.sh pack
python3 -B Browser/paket.py
node Browser/server.cjs
```

[Chrome ile aç](http://127.0.0.1:8935/). Mobil Deferred, WebGPU, COOP ve COEP kullanılır. `Browser/work/archive/Wasm` içindeki büyük dosyalar 16 MiB parçalara ayrılır. En az 64 KiB kazandıran parçalar gzip ile saklanır. Service Worker bunları tekrar birleştirir. İlk yüklemede tüm içerik iner. Bloklar daha sonra belleğe alınır.

## Kabul

- `crossOriginIsolated` doğru, SharedArrayBuffer ve Service Worker etkin olmalı. Soğuk açılışta menüye gel, Oyna ile başla, Esc ve devamı dene. Ayarları değiştirip yenile. WebGPU olmadan hafif oyuna geç. İlk beş teslimatı, çarpışmayı, ses kapatmayı ve 1080p kare sürelerini kontrol et.
- UnrealPak ile `.pak` ve `.utoc` listelerini ve cook referanslarını incele. Anıt, kabartma, kişisel veri veya izinsiz içerik varsa dur. [Bildirimleri](../ACIK_KAYNAK_NOTU.md) nihai içeriğe göre güncelle. `Browser/yayin` dışında hiçbir dizin barındırmaya gitmez.
- [Pages adımları](../deploy/README.md) yalnız proje sahibi onayından sonra uygulanır. Bu taşınabilir tarif temiz bir kopyada uçtan uca doğrulanmadı.

## t38 sürüş denetimi

Yerel Playwright ve Chrome ile depo kökünde çalıştır. Gerekirse PW değişkenini playwright-core klasörüne ayarla. Her komut kapalı bir yerel sunucuda boş port seçer. Oyun dosyalarının sorgu ayarları değişmez. Test yalnız kendi açtığı sayfada Unreal pilotunu seçer.

```sh
TRA_WEBGPU=1 node Browser/test-giris.cjs Browser/yayin
TRA_WEBGPU=1 TRA_KALDIRIM=1 node Browser/test-giris.cjs Browser/yayin
for deneme in bolge meydan rota0 rota1 rota3 rota4 rota5; do
  node Browser/test-t38.cjs Browser/yayin "$deneme" || exit 1
done
```

`TRA_KALDIRIM=1` ikinci ışıkta motoru sol kaldırıma çıkarır. Test dur çizgisinin dışında geçildiğini motorun konumundan doğrular ve bakiyeden yalnızca 90 TL kesilmesini bekler.

`meydan` anıtsız sürümde eski kaide alanından geçer. Anıtlı incelemede bu testi çalıştırma. Rota numaraları [pilot kodundaki](../Source/Kordon/Private/GenisTest.cpp) sırayı izler. Ölçüm, motorun kare sürelerini kullanır. En yavaş yüzde birlik dilimin ortalama süresi düşük FPS hesabına girer.

## Arka plan modu

`bash Browser/build.sh` düşük öncelikle çalışır. Sahne komutu ve paket pişiricisi Unreal'a `-RenderOffscreen -unattended -nosplash -nosound` verir. Oluşan Mac arşivindeki `play-kordon.sh` yalnız yerel sunucuyu başlatır. Ctrl+C sunucuyu kapatır.

Giriş, t38 ve hafif sürümün tarayıcı testleri [ortak ayarları](../Browser/arka-plan.cjs) kullanır. Playwright her açılışta ayrı bir geçici profil oluşturur ve tarayıcı kapanınca temizler. Chrome `--headless=new --mute-audio --disable-audio-output` ile çalışır. WebGPU bulunamazsa test hata verir. Kişisel tarayıcıya bağlanmaz ve pencereli moda kendiliğinden geçmez.

Playwright kuruluysa aşağıdaki komutlar depo kökünden çalışır. Ayrı bir playwright-core kurulumu için `PW` değişkenine modül dizinini ver. Son iki komut yerel t38 web çıktısını bekler ve her test kendi geçici portunu açar.

```sh
node Browser/test-arka-plan.cjs
TRA_WEBGPU=1 node Browser/test-giris.cjs Browser/yayin
node Browser/test-t38.cjs Browser/yayin rota4
```

Hafif sürümde `node lite/tools/smoke.mjs` için ayrı test sunucusunun portunu `TRA_LITE_PORT` ile seçebilirsin. Varsayılan 8764'tür.
