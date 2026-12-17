# Kordon çarpışma testi

Kordon'da yoldan çime dönüp X = 22 m çizgisini geçerken motor aniden duruyordu. Eski `CimDetay` modelinin 24 parçası gizlenince 72 m uzunluğundaki `Set` kutusu sahnede kaldı. Motor kapsülünün ucu duvara geldiğinde motor merkezi henüz X = 20,78 m'deydi. Anıtlı t41 paketinde klavye ile o anda ölçülen hız 61,2 km/sa değerinden 7,3 km/sa değerine düştü. Her iki yeni paket de aynı çizgiyi 61,2 km/sa ile geçti.

Tarama 18 kutuda 138 hayalet temas buldu. Aynı kutuya farklı hatlarda temas edilebilir. Çimdeki 38 takılmanın tamamı bu tek `Set` kutusuna aitti. 36 temasta hız kaybı %88, iki uç temasta ise %32,58 oldu. Bordür hareketi süpürmeden sonra gövde ve kameraya uygulanır. Konak'ta motor merkezi yol şeridindeyken yedi hayalet temas kaydedildi. Bu yedi temasta da çapraz basamakların açık köşelerini kapatan eski kare Saat Kulesi kutusuna çarpıldı. Altısında hız %30’dan fazla düştü. Yeni kutularla aynı şeritte sonuç sıfır. t41 kıvrımları ve şantiyeleri korundu.

| Bölge | t41 hayalet temas | Değişiklik |
|---|---:|---|
| Çim | 38 | Eski seti kaldır |
| Vapur iskelesi | 24 | Kutuyu cam terminale oturt, direkleri ve turnikeleri ayrı tut |
| İskele çevresindeki rıhtım | 43 | Deniz sınırını koru, açıkta kalan kenara görünür korkuluk ekle |
| Güney sınırı | 8 | Saksı dizisini ve kutuyu kıyıya kadar tamamla |
| Saat Kulesi | 15 | Döndürülmüş iki dikdörtgen ile basamakları izle |
| Yalı Camisi | 6 | Sekizgen tabanı izle |
| Cumhuriyet Ağacı | 4 | Motorun değdiği basamağı 16 parçayla izle |

Kapalı kafelerde cam paneller, palmiye gövdeleri, araçlar, banklar, babalar ve çapraz direkler görünür geometriyle eşleşti. Kafe kutusu cam sınırına daraltıldı. Motor ve yaya, sabit kutuların ayak izini `Engel` üzerinden paylaşır. Yayalar kendi boşluk payını ve kıyıda `Kiyi(Y) - 75` sınırını kullanır.

## Yöntem

`-T42Test -T38Ust` dört bölgenin yüklenmesini bekler. Bir sahne anında 100 boyuna hat (yol ve kaldırım için 40, çim için 40, kıyı için 20) ve 2 m aralıklı 367 enine hat taranır. Her 25 cm adımda motorun kendi `Supur` işlevi 36 km/sa başlangıç hızıyla çalışır. Bir hatta vurulan kutu sonraki adımlarda atlanır. Böylece ilk engelin arkasındaki temaslar da kaydedilir. Hareketli yaya kapsülleri bu sabit geometri testinin dışında kalır. Klavye denemesi ise normal çalışan oyunda yapılır.

Analiz motorun bildirdiği temas noktasını görünür nesnelerin dünya koordinatlarındaki üçgenleriyle karşılaştırır. Görünür örnekler her koşuda oyundan okunur. Üçgenler yerel editör çıktısından alınır. Web için varsa Nanite yedek ağı ve web projesine özgü modeller kullanılır. Düz zemin, ot telleri ve yoldan geçen insanlar bir duvarı doğrulayamaz. En yakın yüzey 60 cm'den uzaktaysa temas hayalettir. Çimde böyle bir temasta mutlak hız %30'dan fazla düşüyorsa o adımda bir takılma sayılır.

| Koşu | Adım | Temas | Hayalet | Takılma | Sınır aşımı |
|---|---:|---:|---:|---:|---:|
| Mac t41 editör | 391.099 | 3.516 | 138 | 38 | 0 |
| Mac t42 paket | 391.099 | 3.581 | 0 | 0 | 0 |
| WebGPU t41 anıtlı | 391.099 | 3.285 | 138 | 38 | 0 |
| WebGPU t42 anıtsız | 391.099 | 3.336 | 0 | 0 | 0 |
| WebGPU t42 anıtlı | 391.099 | 3.348 | 0 | 0 | 0 |

Önceki web sürümünde tarama, eski pişmiş içerik ile sayaç eklenmiş Wasm kopyasında yapıldı. Klavye denemesi doğrudan eski pakette yapıldı. Son sürümde 367 enine hattın tamamı rıhtım kutularına, 100 boyuna hattın tamamı güney sınırına değmeli. Kuzeydeki iki korkuluğun konumu ve açıklığı da denetlenir.

## Yerel çalıştırma

Aşağıdaki komutlar içerikleri hazır Mac çalışma dizininden çalışır. Yanında kaynak deposu `tra`, web projesi `izmir-kurye-web` ve yerel paketler `tra-gece` altında bulunur. `PW` değişkeni yerel playwright-core dizinini göstermelidir. Analiz için Python 3.10+ ve C++17, harita için NumPy ile Pillow gerekir. Her sürümün editör ve paket dosyalarını eşleştir. Ham üçgenleri depoya veya dağıtılan pakete koyma.

```sh
unset GORUNUR
mkdir -p Saved/T42 work/t42 renders/t42
nice -n 10 zsh Scripts/run.sh /Game/Maps/Kordon -game -T42Test -T38Ust \
  -T42Web="$PWD/../izmir-kurye-web" -nullrhi -UseFixedTimeStep -FPS=60 \
  > work/t42/editor.log 2>&1
nice -n 10 zsh Scripts/arka-plan.sh Paket/Mac/Kordon.app/Contents/MacOS/Kordon \
  /Game/Maps/Kordon -T42Test -T38Ust -nullrhi -UseFixedTimeStep -FPS=60 \
  -NoSendAnalytics -notraceserver -stdout -FullStdOutLogOutput -NoCrashDialog \
  > work/t42/mac.log 2>&1
nice -n 10 python3 ../tra/Scripts/t42_test.py work/t42/mac.log renders/t42/mac-sonra
nice -n 10 python3 ../tra/Scripts/t42_map.py work/t42/mac.log renders/t42/mac-sonra 'Mac'
for v in t38 t38-anitli; do
  nice -n 10 node ../tra/Browser/test-t42.cjs "../tra-gece/yayin-$v" > "work/t42/$v.log"
  nice -n 10 python3 ../tra/Scripts/t42_test.py "work/t42/$v.log" "renders/t42/web-$v" --web
  nice -n 10 python3 ../tra/Scripts/t42_map.py "work/t42/$v.log" "renders/t42/web-$v" "$v" --web
  nice -n 10 node ../tra/Browser/test-t38.cjs "../tra-gece/yayin-$v" cim
done
```

`temas.csv` her temasın kutusunu, konumunu, kutu yarı boylarını (cm), yönünü (derece), hızını (cm/sn), kaybını (%), 60 cm içindeki en yakın modeli ve mesafeyi içerir. `yol.csv` motor merkezi yol şeridindeyken kaydedilen hayalet temasları ayırır. `kutular.csv` temassız kutuları da kapsar. `harita.png` Kordon'u kuzeyden güneye aynı ölçekte dört şeritte, `sehir.png` tüm kutuları şehir ölçeğinde gösterir. Kırmızı yalnızca hayalet temas saptanan kutuları belirtir.

Eski bir kaydı incelemek için `t42_test.py` komutuna `--baseline` ekle. Bu seçenek yeni sürümün kabul testinde kullanılmaz. Gerekirse iki Python komutuna da `--procedural` ile eski sahnenin Procedural.bin yolunu ve `--meshes` ile üçgen dizinini ver.
