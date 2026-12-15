# Bakımcı için Wasm derlemesi

Hızlı katkı ve oyun testi için [hafif oyunu](../lite/README.md) aç. Actions yalnız kaynak denetimi, sözdizimi ve hafif sürüm testleri yapar. Unreal 5.9 kaynak motoru, izinli yerel varlıklar ve Mac araç zinciri açık CI ortamında yok. Web sürümü için Launcher kurulumu tek başına yeterli değil.

## Girdiler

- Apple Silicon bakımcı makinesinde kendi erişiminle edindiğin UE 5.9 kaynak ağacı, derlenmiş UnrealEditor, ShaderCompileWorker ve UnrealPak, Xcode, Python 3.10+, Node 22 ve Emscripten 6.0.10. Motorun Wasm kurulum notlarındaki SDK ortamını aynı Bash oturumunda yükle. `UE_ROOT` içinde `Engine/`, `WASM_EMSDK_ROOT` içinde `emsdk_env.sh` olmalı. Çalışma diskinde derleme ve çıktı için ek alan ayır.
- Projenin ayrı bir çalışma kopyasını kullan. [Fab girdilerini](../FAB_VARLIKLARI.md) yerelde edin. Sahne haritaları dış varlıklara işaret eder. Yalnız ham dosyaları almak yetmez. Bakımcıdaki içe aktarılmış ve uyarlanmış çalışma dizinleri veya eşdeğerleri gerekir. Her üretim betiğini boş projede sırayla çalıştıran doğrulanmış bir kurulum yok.
- `Source/Models`, `Source/Sokak`, `Source/V2` ve `Source/V6` seçili özgün kaynaklardır. `Scripts/build.py` ve `street.py` malzemelerle temel modelleri içe aktarır. `web_base.py` KordonWeb tabanını oluşturur. Frey, filo, V4 ve V5 türevleri için [listeyi](../FAB_VARLIKLARI.md) izle. `Scripts/v6import.py` yerel V4 ve V5 hazırlığı sonrasında blokları üretir. Masaüstü yardımcılarının bir kısmı kendi eklentilerini ve ara dosyalarını bekler. Bunlar otomatik derlemenin parçası değildir.
- Eski taç geometrisini kullanma. Blender ile kökte `blender -b -P Scripts/v6city.py -- Izmir export 1920 1` temiz kıyı, blok ve Cumhuriyet Ağacı üretir. Değiştirdiği dosyaları gözden geçir. `Content/V6` altına temiz sürümü içe aktar. `Content/Maps` altındaki KordonWeb ve dört Blok haritasının eksik referanslarını editörde denetle. Eski çalışma kopyasından kontrolsüz toplu kopyalama yapma. Sesleri izinli alternatiflerle eşleştir veya sessiz yolu test et. Radyo listesi boş. Depo kopyası varsayılan olarak sessizdir. Yalnız izinli 131 klip hazırlanırsa yerel ayarlarda `[Kordon.Audio]` altında `bUseLocalBank=True` ile bankayı aç. Ses ve radyo kabul testleri ilgili yerel içerikleri gerektirir.

## Yerel komutlar

Depo kökünde önce `bash Browser/build.sh editor` ile editör modülünü oluştur. İçerik hazırlığı bittikten sonra çalıştır. `scene` sahneyi kaydeder. Arşiv ve yayın dizini önceden varsa ayrı tut.

```sh
bash Browser/build.sh wasm
bash Browser/build.sh scene
bash Browser/build.sh pack
python3 -B Browser/paket.py
node Browser/server.cjs
```

[Chrome ile aç](http://127.0.0.1:8935/). Mobil Deferred, WebGPU, COOP ve COEP kullanılır. `Browser/work/archive/Wasm` içindeki büyük dosyalar 16 MiB parçalara ayrılır. Wasm parçaları gzip ile saklanır. Service Worker bunları tekrar birleştirir. İlk yüklemede tüm içerik iner. Bloklar daha sonra belleğe alınır.

## Kabul

- `crossOriginIsolated` doğru, SharedArrayBuffer ve Service Worker etkin olmalı. Soğuk açılışta menüye gel, Oyna ile başla, Esc ve devamı dene. Ayarları değiştirip yenile. WebGPU olmadan hafif oyuna geç. İlk beş teslimatı, çarpışmayı, ses kapatmayı ve 1080p kare sürelerini kontrol et.
- UnrealPak ile `.pak` ve `.utoc` listelerini ve cook referanslarını incele. Anıt, kabartma, kişisel veri veya izinsiz içerik varsa dur. [Bildirimleri](../ACIK_KAYNAK_NOTU.md) nihai içeriğe göre güncelle. `Browser/yayin` dışında hiçbir dizin barındırmaya gitmez.
- [Pages adımları](../deploy/README.md) yalnız proje sahibi onayından sonra uygulanır. Bu taşınabilir tarif temiz bir kopyada uçtan uca doğrulanmadı.
