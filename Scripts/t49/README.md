# Kordon cephelerini yeniden üretme

Mac projesinin kökünde çalışılır. Kaynak ağaçları yan yana duran `izmir-kurye-unreal`, `izmir-kurye-web`, `tra` ve `tra-gece` klasörleridir. Yerel haritalar, daha önceki t38 ve t41 içerikleri ile Unreal kurulumu gerekir. Yalnızca kaynak kodunu klonlamak bu içerikleri sağlamaz.

## Kaynaklar ve üretim

`doku.py` sekiz CC0 setinin 1K dosyalarını indirir. `cc0.sha256` bu girdilerin özetlerini tutar. Web için iki 2048 × 1024 atlas üretilir. Yüzler, `Scripts/t48` altındaki ölçü ve geometri fonksiyonlarından üretilir. Fotoğraflar, video ve kamera izi bu adımlarda kullanılmaz.

`yerlesim.py` metre cinsinden 66 yüzü 70 parçaya ayırır. K16c ve S01 üzerindeki komşu evleri kendi parsellerine yerleştirir. Duvar, temel, dönüş, pencere sövesi ve çatı aynı poligondan çıkar. Kuzeyde var olan kabuklar korunur. Çıkmalar yaya yüksekliğinde geri çekilir. 12 kafe, yol kenarına göre verilen dolu aralıklardan çıkar. Boş aralıklarda nesne veya çarpışma kutusu üretilmez. `T49Veri.inl` yüzlerin dünya koordinatlarını santimetre olarak saklar.

`atlas.py` ve `proj.cpp`, oyun geometrisini dik izdüşümle tarar. Renk, doku, köşe rengi ve girinti gölgesi bir atlası, iki teğet normal kanalı ve pürüzlülük diğer atlası oluşturur. Kat ve aks sınırlarında yeni bir kabartma örgüsü oluşturulur. Mac için sekiz malzemede köşe renginin RGB kanalları boyayı, alfa kanalı kir miktarını belirler. Normal, AO, metal ve pürüzlülük doğrusal okunur. Künye ve kaynak yüksekliklerinden pişirilen AO kanalları [lisanslarda](../../LISANSLAR.md) açıklanır.

Yerel sanal ortamda NumPy, Pillow ve OpenCV, sistemde clang++ ve ffmpeg gerekir. Bu komut iki projenin yerel içeriklerini günceller. Eski blokları ve iskeleyi ilk çalıştırmada her projenin kendi `work/t49/original` klasöründe tutar.

```sh
unset GORUNUR
nice -n 10 bash Scripts/t49/uret.sh
```

Mac için yalnızca `Content/Genis/T49`, web için yalnızca `Content/Genis/T49Web` kullanılır. Web kodunu eşlemek için `Scripts/t38_web.py` ile yeni bir **geçici** klasöre aktarım yapılabilir. Yerel ses ve menü uyarlamalarını koru. Web derlemesi ve iki profilin son pişirmesi yerel `tra-gece` betiklerinde yapılır. Bu dizindeki araçlar yayın yapmaz.

Web tarafında `scene-t38.py` içindeki 0,035 bağıl hata ayarını dört V6 bloğuna uygula. Bu adım bankları ve korkulukları korur. `Browser/paket.py` HTML başlangıcına `-NoTextureStreaming` ekler. Aksi durumda sabit kamerada doku akışı atlası en küçük mip seviyesinde tutabilir. Her iki profilin ve Mac paketinin son denetimi için `nice -n 10 work/t48/venv/bin/python -B Scripts/t49/paket.py` çalıştır. Bu denetim iki profildeki 58 dosyanın özetlerini karşılaştırır ve tüm siteyi 350.000.000 bayt sınırına göre ölçer.

## Denetim

[Mevcut t42 taramasını](../../docs/T42_KORDON.md) her platformda çalıştır. Editör dışa aktarımına `-T42Web=/.../izmir-kurye-web` ekle. Taramadan sonra aşağıdaki ek denetim 81 duvar kenarını, 11 blok kutusunu, 12 kafenin sınırlarını ve motorun bildirdiği üçgen sayılarını kontrol eder. Çıktı `work/t49/ucgenler.csv` dosyasındadır.

```sh
nice -n 10 work/t48/venv/bin/python -B Scripts/t49/test.py work/t49/editor work/t49/mac-sonra work/t49/web-t38 work/t49/web-t38-anitli
```

## Yerel görsel karşılaştırma

`film.py` için kabul edilen t47 sol klipleri ve kamera verileri ile t48 zaman çizelgesi ve başlık görüntüsü gerekir. Bu girdiler sadece yerel karşılaştırmada kullanılır. `-T47Tekrar` kamerayı iz üzerinde taşır. `-T49Surus` son on saniyede normal oyuncu kamerası ve motor fiziğiyle gaz verir. İki kayıt da editöre özgüdür. `-T49View` yalnızca web denetim sayfasında üç kameradan birini seçer. Bina, ışık veya grafik kalitesini değiştirmez. Normal oyunun cepheler için bir komut satırı seçeneğine ihtiyacı yoktur.

```sh
unset GORUNUR
nice -n 10 work/t48/venv/bin/python -B Scripts/t49/film.py
nice -n 10 work/t48/venv/bin/python -B Scripts/t49/karsilastir.py
PW=/yerel/playwright-core nice -n 10 node ../tra/Browser/test-t49.cjs ../tra-gece/yayin-t38-anitli work/t49
nice -n 10 work/t48/venv/bin/python -B Scripts/t49/karsilastir.py web
```

Kayıt boş bir çıktı adı bekler. Tam ham kayıtlar mevcutken yalnız kodlayıcıyı yeniden denemek için `film.py encode` kullanılır. Kodlayıcı kare sayısını, süreyi, ses akışını, panel eşleşmesini ve tam ekran sürüşü doğruladıktan sonra ham kayıtları siler. Video, panolar ve referans kareleri yerel kalır.
