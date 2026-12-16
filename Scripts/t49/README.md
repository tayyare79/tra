# Kordon cephelerini yeniden üretme

Mac projesinin kökünde çalışılır. Kaynak ağaçları yan yana duran `izmir-kurye-unreal`, `izmir-kurye-web`, `tra` ve `tra-gece` klasörleridir. Yerel haritalar, daha önceki t38 ve t41 içerikleri ile Unreal kurulumu gerekir. Yalnızca kaynak kodunu klonlamak bu içerikleri sağlamaz.

## Kaynaklar ve üretim

`doku.py` sekiz CC0 setinin 1K dosyalarını indirir. `cc0.sha256` bu girdilerin özetlerini tutar. Web için renk atlası 2048 × 1024, normal ve pürüzlülük atlası 1024 × 512 üretilir. Yüzler, `Scripts/t48` altındaki ölçü ve geometri fonksiyonlarından üretilir. Fotoğraflar, video ve kamera izi bu adımlarda kullanılmaz.

`yerlesim.py` metre cinsinden 66 yüzü 70 parçaya ayırır. K16c ve S01 üzerindeki komşu evleri kendi parsellerine yerleştirir. Duvar, temel, dönüş, pencere sövesi ve çatı aynı poligondan çıkar. Kuzeyde var olan kabuklar korunur. C04, C07, C07Y ve C08 camları yüzey işlemi öncesinde etiketlenir. Konak yaya yolunun dalga deseni dünya konumundan hesaplanır. Bisiklet şeridi ve kenar çizgileri maskenin dışındadır. Çıkmalar yaya yüksekliğinde geri çekilir. 12 kafe, yol kenarına göre verilen dolu aralıklardan çıkar. Boş aralıklarda nesne veya çarpışma kutusu üretilmez. `T49Veri.inl` yüzlerin dünya koordinatlarını santimetre olarak saklar.

`atlas.py` ve `proj.cpp`, oyun geometrisini dik izdüşümle tarar. Renk, doku, köşe rengi ve girinti gölgesi bir atlası, iki teğet normal kanalı ve pürüzlülük diğer atlası oluşturur. Kat ve aks sınırlarında yeni bir kabartma örgüsü oluşturulur. Mac için sekiz malzemede köşe renginin RGB kanalları boyayı, alfa kanalı kir miktarını belirler. Normal, AO, metal ve pürüzlülük doğrusal okunur. Künye ve kaynak yüksekliklerinden pişirilen AO kanalları [lisanslarda](../../LISANSLAR.md) açıklanır.

Yerel sanal ortamda NumPy, Pillow ve OpenCV, sistemde clang++ ve ffmpeg gerekir. Bu komut iki projenin yerel içeriklerini günceller. Eski blokları ve iskeleyi ilk çalıştırmada her projenin kendi `work/t49/original` klasöründe tutar.

```sh
unset GORUNUR
nice -n 10 bash Scripts/t49/uret.sh
```

Mac için yalnızca `Content/Genis/T49`, web için yalnızca `Content/Genis/T49Web` kullanılır. Web kodunu eşlemek için `Scripts/t38_web.py` ile yeni bir **geçici** klasöre aktarım yapılabilir. Yerel ses ve menü uyarlamalarını koru. Web derlemesi ve iki profilin son pişirmesi yerel `tra-gece` betiklerinde yapılır. Bu dizindeki araçlar yayın yapmaz.

Web tarafında `scene-t38.py` içindeki 0,035 bağıl hata ayarını dört V6 bloğuna uygula. Bu adım bankları ve korkulukları korur. Pişirme öncesi taramada `TRA_VERSION=t38 nice -n 10 bash ../tra-gece/build-t38.sh scene` ile aynı sahneyi kur. Sonra `-T42MeshesOnly` ile web örgülerini yeniden dışa aktar. Renk atlasının grubu `TEXTUREGROUP_Project01` ve sınırı 2048 pikseldir. Web profiline `Config/Wasm/WasmDeviceProfiles.ini` dosyasını da aktar. Yalnızca iki atlasın `NeverStream` özelliği açık. Şehirde doku akışı sürer. Her iki profilin ve Mac paketinin son denetimi için `nice -n 10 work/t48/venv/bin/python -B Scripts/t49/paket.py` çalıştır. Bu denetim iki profildeki 59 dosyanın özetlerini karşılaştırır ve tüm siteyi 350.000.000 bayt sınırına göre ölçer.

## Denetim

[Mevcut t42 taramasını](../../docs/T42_KORDON.md) her platformda çalıştır. Editör dışa aktarımına `-T42Web=/.../izmir-kurye-web` ekle. Taramadan sonra aşağıdaki ek denetim 81 duvar kenarını, 11 blok kutusunu, 12 kafenin sınırlarını, 18 pergola ayağını, iki bayrak direğini ve motorun bildirdiği üçgen sayılarını kontrol eder. Çıktı `work/t49/ucgenler.csv` dosyasındadır.

```sh
nice -n 10 work/t48/venv/bin/python -B Scripts/t49/test.py work/t49/r1/editor work/t49/r1/mac-sonra work/t49/r1/web-t38 work/t49/r1/web-t38-anitli
```

## Yerel görsel karşılaştırma

`film.py` için kabul edilen t47 sol klipleri ve kamera verileri ile t48 zaman çizelgesi ve başlık görüntüsü gerekir. Bu girdiler sadece yerel karşılaştırmada kullanılır. `-T47Tekrar` kamerayı iz üzerinde taşır. `-T49Surus` son on saniyede normal oyuncu kamerası, akşam ışığı (`-T38Aksam`) ve motor fiziğiyle gaz verir. İki kayıt da editöre özgüdür. `-T49View` yalnızca web denetim sayfasında üç kameradan birini seçer. Bina, ışık veya grafik kalitesini değiştirmez. Normal oyunun cepheler için bir komut satırı seçeneğine ihtiyacı yoktur.

```sh
unset GORUNUR
nice -n 10 work/t48/venv/bin/python -B Scripts/t49/film.py
nice -n 10 work/t48/venv/bin/python -B Scripts/t49/karsilastir.py
nice -n 10 work/t48/venv/bin/python -B Scripts/t49/sokak.py
PW=/yerel/playwright-core nice -n 10 node ../tra/Browser/test-t49.cjs ../tra-gece/yayin-t38-anitli work/t49
nice -n 10 work/t48/venv/bin/python -B Scripts/t49/karsilastir.py web
```

Önceki videoyu yenilerken `film.py --replace` kullan. Akşam sürüşü doğrulandıktan sonra kesilen bir çekimi sürdürmek için `--reuse-ride` ekle. Bu seçenek MP4 ve günlük özetlerini denetler. Ayrı yan ve arka sokak karelerini `sokak.py` ile al. Kamera dosyası bu koşunun sonunda geri yüklenir. Eski üç web karesi ayrı bir dizindeyse `karsilastir.py web --once work/t49/r1/once` ile yakın cepheleri aynı piksel ölçeğinde karşılaştır. İlk olarak akşam sürüşünün 300 karesi doğrulanıp MP4 haline gelir. Ardından 2.156 adımın tamamı iki kez ilerletilir. İlk geçişte 01 ile 07 arasındaki 999 kare, ikincisinde 08 ile 10 arasındaki 837 kare kaydedilir. Kamera, zaman ve ısınma adımları aynıdır. Her grubun MP4 dosyaları doğrulanınca o grubun ham dosyası silinir. On klip ve sürüş doğrulanmışken son montajı yeniden denemek için `film.py encode --replace` kullanılır. Son montajda kare sayısı, süre, ses, panel eşleşmesi ve tam ekran sürüş doğrulanır. Video, panolar ve referans kareleri yerel kalır.

## Revizyon ölçümleri

Bir önceki Mac paketinin karşılaştırma koşusunda ilk altı değeri UE 5.9 Epic profiline döndür. Yalnız bu koşuda değer verilir. Normal ara ölçümde konsol değişkenleri okunabilir. Son ölçüm paketin kendi ayarlarıyla başlar.

```sh
unset GORUNUR
nice -n 10 zsh Scripts/measure-package.sh -windowed -ResX=2560 -ResY=1440 -ForceRes -NoVSync -UcDakika '-ExecCmds=r.Nanite.MaxPixelsPerEdge 1,r.Nanite.ViewMeshLODBias.Min -2,r.Shadow.Virtual.MarkCoarsePagesDirectional 2,r.Shadow.Virtual.MarkCoarsePagesLocal 1,r.LumenScene.DirectLighting.UpdateFactor 32,r.LumenScene.Radiosity.UpdateFactor 64'
```

`Scripts/t49/olcum.py`, eski `work/t44/fps-mac` ve `work/t49/fps-mac` günlükleriyle `work/t49/r1` altındaki `baz`, `ara` ve `son` günlüklerinin aynı uzunluktaki CSV aralıklarını karşılaştırır. Ara koşu `-Dakika`, tam koşu `-UcDakika` ile yapılır. Chrome için yerel `test/drive.cjs` içindeki 60 saniyelik sürüşü `TRA_T49_60=1 nice -n 10 bash ../tra-gece/test/run-t38.sh t38-anitli 1080` ile başlat. Anıtsız profil için sürüm adı `t38`. İki JSON kaydını `r1/fps-t38-anitli.json` ve `r1/fps-t38.json` olarak sakla. Bellek ölçümü ayrı Chrome örneğindeki süreçlerin RSS toplamı, WebAssembly bellek uzunluğu ve JavaScript yığınını ayrı gösterir. RSS ortak sayfaları birden fazla sayabilir.
