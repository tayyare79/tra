# TRA | 3B Gerçek Dünya Üretim Benchmark'ı

Yapay zeka modelleri gerçek bir sokağı, kayda bakarak oyun motorunda ne kadar birebir kurabiliyor? TRA artık bunu ölçen açık bir benchmark. Her model İzmir Kordon'un sokak kaydından aynı bina yüzlerini Unreal Engine 5.9'da kurar; işi yapmayan bağımsız bir model her yüzü 1-5 arası puanlar. Ayrıntı ve kurallar: [docs/BENCHMARK.md](docs/BENCHMARK.md).

| Model | Akıl seviyesi | Bağımsız puan | İnceleyici |
|---|---|---:|---|
| GPT-6.3 Astra | max | **3,49 / 5** | Claude Opus 5.5 |

*English: TRA is now a 3D real-world generation benchmark. First result: GPT-6.3 Astra (max reasoning) scored 3.49 / 5 on per-facade likeness, judged by an independent reviewer model.*

Aktif oyun geliştirmesi 17 Aralık 2026 itibarıyla duraklatıldı. Oyun oynanabilir kalıyor; yeni modeller çıktıkça benchmark sonuçları eklenecek.

## Oyun: İzmir Kurye

İzmir'de motorla sipariş götür. Sarı işaretten paketi al, yeşil işarette teslim et. TRA tek kişilik, ücretsiz bir tarayıcı oyunudur. Oyuncu hesabı, reklam veya ödeme yok.

**Oyna:** [tra.dorukyalcinsoy.workers.dev](https://tra.dorukyalcinsoy.workers.dev/) · **Depo:** `github.com/traturkiye/tra` · Güvenlik açığı bildirimi için [SECURITY.md](SECURITY.md).

[![TRA tanıtım: Kordon'dan Konak'a İzmir'de kurye turu](docs/gorseller/tanitim.webp)](https://tra.dorukyalcinsoy.workers.dev/)

## Geniş İzmir

Ana oyunda Konak'tan Kordon boyunca Gündoğdu'ya, Alsancak İskelesi'ne ve liman önünden Gar'a sür. İçeride Ali Çetinkaya Bulvarı ve ara sokaklar Kıbrıs Şehitleri'ne bağlanıyor. Yaya kesiminde sınır 10 km/sa. Doğuda Kültürpark'ın Lozan, Montrö ve 9 Eylül kapıları var. Mesafeler oyun için kısaltıldı.

M ile sıradaki bölgeye geç, R ile Kordon'a dön. Altı yeni işletme ve sekiz teslimat adresi [genişletilmiş ağda](docs/GENIS_IZMIR.md). Bu değişiklikler yerel Mac ve WebGPU sürümlerinde denendi. [Hafif sürüm](lite/README.md) aynı kutuyu gerçek ölçüde çiziyor, sekiz adlı durağı ve aynı trafik kurallarını kullanıyor. Bu dal henüz yayına alınmadı.

## 18+ ve trafik kuralları

Oyun 18 yaş ve üzeri içindir. Yaş onayı yalnızca cihazda saklanır. Ana oyunda ve hafif sürümde kırmızı ışıkta dur, yayalara yol ver. İhlaller ceza, yayaya yol vermek ve ihlalsiz teslimat bonus getirir.

Kırmızıda kavşağa girersen 90 TL ceza alırsın. Kaldırımdan dolanmak ve sağa dönmek de buna dahil. Işık içerideyken kırmızıya dönerse ceza almazsın.

## Yerelde oyna

Python 3 ile depo kökünden hafif sürümü başlat. WebGL 2 destekli tarayıcıda [yerel oyunu aç](http://127.0.0.1:8764/). W gaz, A ve D yön, S fren. Çıkmak için terminalde Ctrl+C.

```sh
python3 lite/tools/serve.py
```

| Sürüm | Bu depodaki içerik | Gerekenler |
|---|---|---|
| Ana oyun | [Kordon.uproject](Kordon.uproject), [C++](Source/Kordon/), [ayarlar](Config/), [haritalar](Content/Maps/), [üretim araçları](Scripts/) ve [tarayıcı menüsü](Browser/) | Unreal 5.9 kaynak motoru, Wasm SDK ve yerelde edinilen içerik. Derlenmiş oyunda WebGPU ve site yalıtımı gerekir. |
| [Hafif oyun](lite/README.md) | three.js, Rapier, yerel haritalar ve modeller | Kaynak kopyasından doğrudan oynanır. Kendi sürüşü, gezi kamerası ve [testleri](lite/kontrol/OYNANIS.md) var. |

Ana sürümde Oyna, Kontroller, Ayarlar, Katkı ver ve Hakkında menüleri var. Esc duraklatır. WebGPU yoksa hafif oyun seçilebilir. Ana oyunun tamamı yalnız bu depoyu indirerek üretilemez. [Bakımcı derlemesi](docs/DERLEME.md) ve [Fab listesi](FAB_VARLIKLARI.md) eksik girdileri açıklar.

## Şehir verisi ana oyuna nasıl girer

Hafif sürüm için üretilen şehir dosyaları ([Karşıyaka örneği](lite/README.md#başka-bir-şehri-nasıl-üretirim)) tek komutla ana oyunun şehir üreticisinin okuduğu biçime çevrilir.

```sh
python3 tools/sehir_donusturucu/donustur.py lite/public/data/karsiyaka.json
```

[Dönüştürücü](tools/sehir_donusturucu/README.md) yol ağını, yerleşimi ve bina izlerini üç dosyaya yazar, eksik etiketleri aynı kutu için Overpass'tan tamamlar ve OSM atfını korur. İzmir'in girdilerine dokunmaz. İzmir ile yapılan [karşılaştırmada](tools/sehir_donusturucu/DOGRULAMA.md) aynı yol seçimiyle 714 yönlü kenarın tamamı ve bina izlerinin %97,6'sı eşleşti. Ana oyunun üreticisi şimdilik yalnız İzmir'i kuruyor; başka şehir için gereken değişiklikler aynı belgede. [Alan eşlemesi](tools/sehir_donusturucu/SEMA.md)

## Ekibe katıl

Depo açılınca **Issues → New issue → Katılım başvurusu** yolunu izle. Başvuru herkese açıktır. Telefon, e-posta ve adres yazma. Bir [deneme işi](docs/ILK_ISLER.md) seçip bakımcıyla kapsamını netleştir. Katılım gönüllüdür, ücret ödenmez. Ekip rolleri inceleme ile verilir.

[Başvuru ve seçim](docs/KATILIM.md) · [Katkı rehberi](CONTRIBUTING.md) · [Yönetim](GOVERNANCE.md) · [Davranış kuralları](CODE_OF_CONDUCT.md) · [Yol haritası](ROADMAP.md)

## Lisans ve yayın

TRA'nın özgün kodu [MIT](LICENSE). © [OpenStreetMap katkıda bulunanları](https://www.openstreetmap.org/copyright), harita verileri [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Unreal, Fab ve diğer içeriklerin ayrı koşulları var.

[Harita ve içerik lisansları](LISANSLAR.md) · [Dağıtım kapsamı](ACIK_KAYNAK_NOTU.md) · [Hafif sürüm lisansları](lite/public/assets/LISANSLAR.md) · [Hassas içerik](docs/HASSAS_ICERIK.md) · [Statik yayın](deploy/README.md)
