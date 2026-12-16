# Kordon kamera tekrarında ayrıntılı cepheler

Bu katman yalnız Mac editörünün oyun kipinde `-KuryeCekim -T47Tekrar -T48Detay` birlikte verildiğinde çalışır. Mağaza ve konutlar, köşe dönüşleri ile iskele dahil 66 yüz için 97 yerleşim vardır. Her kesme öncesinde bir önceki çekimin geçici bileşenleri kaldırılır. Çarpışma, örtüşme ve navigasyon kapalıdır. Sahne, harita veya paket kaydedilmez.

`olcu.py` dosyasında genişlikler, katlar, açıklıklar ve çekim açıları metre ve derece cinsindendir. Her cepheye özel akslar ve kat dizileri, ortak doğrama ve yapı elemanlarıyla kurulmuştur. `sanat.py`, `sokak.py`, `rihtim.py` ve `meydan.py` görünen mimariyi, `esik.py` önündeki ayrıntıları tanımlar. `yuzey.py` geniş panellerde sıva, kagir ve cam yüzeylerinin küçük derinlik değişimlerini üretir. Kayıt tek bakış noktaları içerdiği için ölçüler yaklaşık, uzaklık ve en boy uyarlamaları çekime özeldir. Aynı cephe birden fazla yerde gerekiyorsa aynı ağ kullanılır.

## Yerel girdiler

- Mac, Unreal Engine 5.9, Metal SM6, Nanite, etkin Unreal Python eklentisi, FFmpeg, FFprobe ve macOS Futura Bold.
- Çalışma dizini proje köküdür. Python 3.13 ortamına NumPy, Pillow ve opencv-python-headless kurulur.
- Kamera için `work/t47` içindeki `kamera_izi.json`, `bolumler.json`, `oneri_araliklar.json`, `duzeltmeler.json` gerekir. Aynı dizindeki `sol01.mp4` ile `sol10.mp4` arasındaki 10 yerel klip ve komşu `kordon-streetview/kordon-streetview-2026-12-16.mov` yalnız inceleme ve karşılaştırma içindir. Ambiyans t47 ile aynıdır.
- Geometri üreticisi cephe ölçüleri ve sayısal tasarım dışında giriş kullanmaz. `work` ve `renders` içerikleri ile yerel materyal depoya eklenmez. Görüntü içeren karşılaştırmalar paylaşılmaz.

## Kurulum

Önce KordonEditor hedefi derlenir. Aşağıdaki komut yerel geliştirici klasörüne tek malzeme kaydeder. Oyun haritasında bu malzemeye bağımlılık yoktur.

```zsh
unset GORUNUR
UE="/Users/Shared/Epic Games/UE_5.9/Engine"
mkdir -p work/t48
nice -n 10 "$UE/Binaries/Mac/UnrealEditor-Cmd" "$PWD/Kordon.uproject" \
  -run=pythonscript -script="$PWD/Scripts/t48/malzeme.py" -AllowCommandletRendering \
  -notraceserver -noautoupload -NoP4 -NoLiveCoding -NoCrashDialog -NoSendAnalytics \
  -RenderOffscreen -unattended -nosplash -nosound
nice -n 10 python3 Scripts/t48/kapsam.py
nice -n 10 python3 Scripts/t48/kaynak.py
nice -n 10 python3 Scripts/t48/uret.py
```

`kapsam.py` saniyede 30 karelik kamera listesini, `kaynak.py` aynı aralıklardaki özgün görüntü zamanlarını işler. İkisi de sadece ölçü, zaman ve netlik bilgisi yazar. `work/t48/binalar` içindeki her dizinde ölçüler, görünür kareler ve net kare adresleri vardır. Başlangıç karesi sıfırdır.

## Çekim ve doğrulama

Bir kısa prova için örneğin `nice -n 10 python3 Scripts/t48/cek.py 2 42 131 145` ikinci aralıktan üç kareyi 960 × 540 çözünürlükte alır. Aynı anda yalnız bir kayıt yapılır. Tekrar dosyasının ilk sekiz sütunu t47 ile aynıdır. Dokuzuncu sütun geçici katmanın kesme numarasıdır.

Son çekim öncesi 30 GiB boşluk sınırına ek olarak ham kayıt ve kodlanmış çıktılar için yer gerekir. Tam çekim yalnız bir kez çalıştırılır. Mevcut ham kayıt veya bitmiş video korunur.

```zsh
nice -n 10 python3 Scripts/t48/cek.py final
nice -n 10 python3 Scripts/t48/montaj.py
nice -n 10 python3 Scripts/t48/pano.py
```

`montaj.py` aralıkları, yinelenen son kareleri ve başlık yerleşimini t47 ile eşler. MP4 kare sayısı, boyutu, süresi ve ses izini denetledikten sonra ham BGRA kaydını temizler. `montaj.py check` yalnız doğrulamayı tekrarlar. Her karenin iki panelini beklenen akışlara göre sınar. Unreal günlüğünden Nanite etkinliğini ve her farklı yüzün üçgen sayısını okur. Aynı ağ ikinci kez sayılmaz. Zemin ve çevre ağları bina toplamının dışındadır.

Yakın panolar ve başlangıç, orta, son karşılaştırmaları `renders/t48` altındadır. Görsel benzerlik puanları panoramaların görsel olarak karşılaştırılmasına dayanır. Görünüm, ışık, kısmi örtülme ve kayıt netliği derecelendirmeyi etkiler.

## Yerel son çekim

Tek 1080p Unreal çekiminden sonra N07, K00, K04Y, C09, C10 ve P09 için aynı kamera satırlarıyla kısa 540p düzeltmeler yapıldı. Son görüntüde yalnız ilgili bina bölgelerine bu çekimlerden gelen oyun pikselleri girer. Soldaki kayıt bu işlemde girdi değildir. Ortadaki dört kesit yeniden kodlanmadı. Düzeltilen geometri bu dizindeki oluşturucuların içinde. Yeni kurulumda son geometriler doğrudan ilk çekime girer.

Yerel teslimin ilk çekim günlüğü ile ek çekim günlükleri ayrıdır. `montaj.py check` yerel `work/t48/onarim/uygulanan.json` mevcutsa teslim videosunun, kesitlerin ve günlüklerin SHA-256 değerlerini denetler. Eşleşen kesitlerde son Nanite değerini ilgili Unreal günlüğünden alır. Yeni bir kurulumda doğrudan tam çekimin günlüğünü kullanır.
