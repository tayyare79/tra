# Kordon cephelerini yeniden üretme

Mac projesinin kökünde çalışılır. Kaynak ağaçları yan yana duran `izmir-kurye-unreal`, `izmir-kurye-web`, `tra` ve `tra-gece` klasörleridir. Yerel haritalar, daha önceki t38 ve t41 içerikleri ile Unreal kurulumu gerekir. Yalnızca kaynak kodunu klonlamak bu içerikleri sağlamaz.

## Kaynaklar ve üretim

`doku.py` sekiz CC0 setinin 1K dosyalarını indirir. `cc0.sha256` bu girdilerin özetlerini tutar. Web için renk atlası 2048 × 1024, normal ve pürüzlülük atlası 1024 × 512 üretilir. Yüzler, `Scripts/t48` altındaki ölçü ve geometri fonksiyonlarından üretilir. Fotoğraflar, video ve kamera izi bu adımlarda kullanılmaz.

`yerlesim.py` metre cinsinden 66 yüzü 70 parçaya ayırır. K16c ve S01 üzerindeki komşu evleri kendi parsellerine yerleştirir. Duvar, temel, dönüş, pencere sövesi ve çatı aynı poligondan çıkar. Kuzeyde N01–N07 ve K00 altı bina tabanını paylaşır. Sekiz yeni yüzde çarpışma düzlemi korunur, eski duvar çizilmez. Alt, üst ve yan dönüşler 1,95 m içerideki duvara bağlanır. N01’in 61 cm genişliğe inen ucunda derinlik 55 cm’ye düşer. Kalan 19 kenarda parselin yan tonu kullanılır. N05 ve N06’ya çok yakın duran dört komşu duvarın cama taşan pencere detayları çıkarılır. C04, C07, C07Y ve C08 camları yüzey işlemi öncesinde etiketlenir. Konak yaya yolunun dalga deseni dünya konumundan hesaplanır. Bisiklet şeridi ve kenar çizgileri maskenin dışındadır. Çıkmalar yaya yüksekliğinde geri çekilir. 12 kafe, yol kenarına göre verilen dolu aralıklardan çıkar. Boş aralıklarda nesne veya çarpışma kutusu üretilmez. `T49Veri.inl` yüzlerin dünya koordinatlarını santimetre olarak saklar.

`atlas.py` ve `proj.cpp`, oyun geometrisini dik izdüşümle tarar. Renk, doku, köşe rengi ve girinti gölgesi bir atlası, iki teğet normal kanalı ve pürüzlülük diğer atlası oluşturur. Kat ve aks sınırlarında yeni bir kabartma örgüsü oluşturulur. Mac için sekiz malzemede köşe renginin RGB kanalları boyayı, alfa kanalı kir miktarını belirler. Normal, AO, metal ve pürüzlülük doğrusal okunur. Künye ve kaynak yüksekliklerinden pişirilen AO kanalları [lisanslarda](../../LISANSLAR.md) açıklanır.

Yerel sanal ortamda NumPy, Pillow ve OpenCV, sistemde clang++ ve ffmpeg gerekir. Bu komut iki projenin yerel içeriklerini günceller. Eski blokları ve iskeleyi ilk çalıştırmada her projenin kendi `work/t49/original` klasöründe tutar.

```sh
unset GORUNUR
nice -n 10 bash Scripts/t49/uret.sh
```

Mac için yalnızca `Content/Genis/T49`, web için yalnızca `Content/Genis/T49Web` kullanılır. Web kodunu eşlemek için `Scripts/t38_web.py` ile yeni bir **geçici** klasöre aktarım yapılabilir. Yerel ses ve menü uyarlamalarını koru. Web derlemesi ve iki profilin son pişirmesi yerel `tra-gece` betiklerinde yapılır. Bu dizindeki araçlar yayın yapmaz.

Web tarafında `scene-t38.py` içindeki 0,035 bağıl hata ayarını dört V6 bloğuna uygula. Bu adım bankları ve korkulukları korur. Pişirme öncesi taramada `TRA_VERSION=t38 nice -n 10 bash ../tra-gece/build-t38.sh scene` ile aynı sahneyi kur. Sonra `-T42MeshesOnly` ile web örgülerini yeniden dışa aktar. Renk atlasının grubu `TEXTUREGROUP_Project01` ve sınırı 2048 pikseldir. Web profiline `Config/Wasm/WasmDeviceProfiles.ini` dosyasını da aktar. Yalnızca iki atlasın `NeverStream` özelliği açık. Şehirde doku akışı sürer. Her iki profilin ve Mac paketinin son denetimi için `nice -n 10 work/t48/venv/bin/python -B Scripts/t49/paket.py` çalıştır. Bu denetim iki profildeki 59 dosyanın özetlerini karşılaştırır ve tüm siteyi 350.000.000 bayt sınırına göre ölçer.

## Denetim

[Mevcut t42 taramasını](../../docs/T42_KORDON.md) her platformda çalıştır. Editör dışa aktarımına `-T42Web=/.../izmir-kurye-web` ekle. Taramadan sonra aşağıdaki ek denetim 81 duvar kenarını, 11 blok kutusunu, 12 kafenin sınırlarını, 18 pergola ayağını, iki bayrak direğini ve motorun bildirdiği üçgen sayılarını kontrol eder. Üçgen sayıları `work/t49/ucgenler.csv` dosyasındadır.

`kuzey.py` her platformun kutu dökümünde kuzeydeki 27 kutuyu denetler. Editörün ürettiği duvarları `Saved/T42/Procedural.bin` dosyasından okur. Önlerde eski panel kalmadığını, diğer 19 kenarın tek duvar olduğunu, iki modelde de sekiz iç duvar ve dönüşleri bulunduğunu doğrular. N03’ün yedi katındaki 56 cam merkezinden cepheye dik ışın gönderir. Mac malzeme kimliğini ve dışa aktarılan web yüzlerinin eski duvarlara göre derinliğini sınar. Geometrinin sonucu `work/t49/kuzey.json` içindedir.

```sh
nice -n 10 work/t48/venv/bin/python -B Scripts/t49/test.py work/t49/r2/editor work/t49/r2/mac-sonra work/t49/r2/web-t38 work/t49/r2/web-t38-anitli
```

## Yerel görsel karşılaştırma

`film.py` için kabul edilen t47 sol klipleri ve kamera verileri ile t48 zaman çizelgesi ve başlık görüntüsü gerekir. Bu girdiler sadece yerel karşılaştırmada kullanılır. `-T47Tekrar` kamerayı iz üzerinde taşır. `-T49Surus` son on saniyede normal oyuncu kamerası, akşam ışığı (`-T38Aksam`) ve motor fiziğiyle gaz verir. İki kayıt da editöre özgüdür. `-T49View` web denetim sayfasında ilk üç açı için izden alınan kareleri, 4 ve 5 için kuzey yakın çekimlerini seçer. 6 ile 9 arasındaki örneklerde 4. kamera X ekseninde sırasıyla −12, −4, +4 ve +12 cm yer değiştirir. Bina, ışık veya grafik kalitesini değiştirmez. Normal oyunun cepheler için bir komut satırı seçeneğine ihtiyacı yoktur.

```sh
unset GORUNUR
nice -n 10 work/t48/venv/bin/python -B Scripts/t49/film.py
nice -n 10 work/t48/venv/bin/python -B Scripts/t49/karsilastir.py
nice -n 10 work/t48/venv/bin/python -B Scripts/t49/sokak.py
PW=/yerel/playwright-core nice -n 10 node ../tra/Browser/test-t49.cjs ../tra-gece/yayin-t38-anitli work/t49
nice -n 10 work/t48/venv/bin/python -B Scripts/t49/karsilastir.py web
```

Tüm çekimleri yenilerken `film.py --replace` kullan. Yalnızca on aralığı yenilemek ve kabul edilen akşam sürüşünü aynen korumak için `film.py --replace --reuse-ride` çalıştır. Bu seçenek MP4 ve günlük özetlerini denetler. Ayrı yan ve arka sokak karelerini `sokak.py` ile al. Kamera dosyası bu koşunun sonunda geri yüklenir. `karsilastir.py web`, iki platformun son karelerinden aynı ölçekte üç kesit üretir. Mac yakın çekimiyle beş Chrome konumunda N03’ün ağaçla örtülmeyen üst dört sırasındaki 32 camı kontrol eder. Her örnek 25 × 25 pikseldir. Mavi kanal ile kırmızı kanal farkının ortanca değeri her camda pozitif olmalıdır. Kırmızının maviyi 10’dan fazla geçtiği piksellerin toplam payı %1’in altında kalmalıdır. Ölçüler `work/t49/kuzey-kare.json` içindedir. Web’de bunlara sağ altta açık gri renkli dört cam eklenir. Beş konum boyunca her cam için ortanca kırmızı, yeşil ve mavi kanal değerlerinin değişimi `work/t49/kuzey-kayma.json` içinde saklanır. Son beş PNG `renders/t49/kanit/chrome` içine kopyalanır. `INCELE.html` içinde Kuzey bölümünden bu beş açıyı değiştirebilirsin. `karsilastir.py motion` ile 02 aralığında 111–140 arasındaki 30 karede, üst iki sıradaki 16 camın merkezini izleyebilirsin. Kamera izinden hesaplanan konumlarda her örnek 7 × 7 pikseldir. Sonuçlar `work/t49/kuzey-hareket.json` dosyasına yazılır.

İlk olarak akşam sürüşünün 300 karesi doğrulanıp MP4 haline gelir. Ardından 2.156 adımın tamamı iki kez ilerletilir. İlk geçişte 01 ile 07 arasındaki 999 kare, ikincisinde 08 ile 10 arasındaki 837 kare kaydedilir. Kamera, zaman ve ısınma adımları aynıdır. Her grubun MP4 dosyaları doğrulanınca o grubun ham dosyası silinir. On klip ve sürüş doğrulanmışken son montajı yeniden denemek için `film.py encode --replace` kullanılır. Son montajda kare sayısı, süre, ses, panel eşleşmesi ve tam ekran sürüş doğrulanır. Video, panolar ve referans kareleri yerel kalır.

## Revizyon ölçümleri

Mac paketini başka bir derleme veya ölçüm olmadan iki kez çalıştır. Her koşudan sonra standart çıktıyı ve o koşuya ait `work/pkg-profile/Profile*.csv` dosyasını `work/t49/r2` altında `son-1`, `son-2` adıyla ve `.log`, `.csv` uzantılarıyla sakla. 100 ms üstünde kare varsa aynı pakette yalnızca teşhis için `'-ExecCmds=r.Lumen.Reflections.Allow 0'` ekle ve sonucu `yansimasiz` adıyla kaydet.

```sh
unset GORUNUR
nice -n 10 zsh Scripts/measure-package.sh -windowed -ResX=2560 -ResY=1440 -ForceRes -NoVSync -UcDakika
```

Chrome için her sürümün 60 saniyelik sürüşünü yerel olarak ölç.

```sh
for v in t38 t38-anitli; do
  TRA_T49_60=1 nice -n 10 bash ../tra-gece/test/run-t38.sh "$v" 1080
  cp "../tra-gece/test/data/$v/1080.json" "work/t49/r2/fps-$v.json"
done
nice -n 10 python3 -B Scripts/t49/olcum.py
```

`olcum.py` aynı pilotun 60, 88 ve 180 saniyelik bölümlerini `work/t44/fps-mac` ve `work/t49/r1/son` ile karşılaştırır. Önceki iki kaydın da CSV ve günlük dosyaları gerekir. Pilot 89. saniye civarında durduğu için hareketli bölümü ayrı değerlendir. Chrome süreçlerinin RSS toplamı paylaşılan sayfaları birden fazla sayabilir. WebAssembly belleği ve JavaScript yığını ayrıca raporlanır.
