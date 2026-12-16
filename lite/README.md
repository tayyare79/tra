# TRA hafif sürüm

[Ana proje](../README.md) · [Katılım başvurusu](../docs/KATILIM.md)

> TRA is a free, open-source browser game set in İzmir. Deliver parcels along the waterfront or explore the city on your own. Volunteers can contribute code, maps, art and local speech.

**Türkiye'nin açık kaynak açık dünyası**

Kordon'da bir kurye vardiyasına başlıyorsun. İlk paketi Cafe Melanie'den alıp siparişleri beş dakika içinde yetiştirmeyi dene. Acele etmek istemiyorsan G ile geziye çık. Konak'ta Saat Kulesi'ne uğra, Kıbrıs Şehitleri'ne geç ya da kıyıda günün ışığını değiştir.

![TRA sürüş ekranı ve ilk teslimat rotası](docs/gorseller/surus.webp)

## Yerelde oyna

Python 3 ve WebGL 2 destekli bir masaüstü tarayıcı yeterli. Bu klasörde (`lite/`) çalıştır.

```sh
python3 tools/serve.py
```

[Oyunu aç](http://127.0.0.1:8764/) · [Otomatik demoyu izle](http://127.0.0.1:8764/?demo=1) · [Gece gezisi](http://127.0.0.1:8764/?view=352&night=1)

Sunucuyu Ctrl+C ile kapatabilirsin. Oyun `public/` altında statik çalışır. Hazır dosyalar için `python3 -m http.server 8764 --bind 127.0.0.1 --directory public` da yeterli. HTML dosyasına çift tıklayınca tarayıcı modül ve veri isteklerini engelleyebilir. Oynamak için npm, Blender, hesap veya harita servisi gerekmez.

| Tuş | İşlev |
|---|---|
| W / yukarı | Gaz |
| A, D / sol, sağ | Dön |
| S / aşağı | Fren, durduktan sonra geri git |
| Shift | Kay |
| Boşluk | Otomatik sürüşü aç veya kapat |
| T | Gece ve gündüz arasında geç |
| C | Kamerayı değiştir, gezide sürüşe dön |
| M / H | Mini haritayı / arayüzü göster veya gizle |
| G | Geziye çık, sonraki durağa geç |
| P / Esc | Duraklat veya devam et |

Dokunmatik ekranda gaz, fren ve dönüş düğmeleri görünür. Gaz ile yönü iki parmakla aynı anda basılı tutabilirsin. Parmak kalkınca, dokunuş iptal olunca veya sayfa odağı gidince basılı giriş sıfırlanır. Masaüstünde bu düğmeler görünmez; klavye aynı kalır.

Ses ilk tuşla veya tıklamayla açılır. Hedefle aranda bina yoksa 7,5 metreye yaklaşınca paket kendiliğinden alınır veya teslim edilir. Durman gerekmez. Üç teslimattan sonra normal vardiyada yeni siparişler gelir, demo biter.

| Kordon | Kıbrıs Şehitleri Caddesi |
|---|---|
| ![Kordon boyunca kafeler ve trafik](docs/gorseller/kordon.webp) | ![Yaya caddesi ve vitrinler](docs/gorseller/kibris-sehitleri.webp) |
| **Sokak kafesi** | **Konak** |
| ![Kafede oturan müşteriler](docs/gorseller/kafe-masalar.webp) | ![Konak Saat Kulesi](docs/gorseller/konak.webp) |

İlk kare TRA'dan, diğer dört kare İzmir Kurye tarayıcı sürümünden. Harita © [OpenStreetMap katkıda bulunanları](https://www.openstreetmap.org/copyright). [Modeller ve dokular](public/assets/LISANSLAR.md) kendi lisanslarını korur.

## Nereye gidiyoruz?

İlk sahne İzmir'in Konak ve Alsancak kıyılarını kapsıyor. Oyun şimdilik tek kişilik. Amacımız farklı şehirleri, şiveleri ve gündelik konuşma biçimlerini yerel katkılarla oyuna taşımak. Uzun vadede bütün Türkiye'yi gezmek, birlikte oynamak ve oyun içinde bir meslekte ilerlemek istiyoruz. [Yol haritasında](../ROADMAP.md) hangi işin neye bağlı olduğunu anlattık.

TRA gönüllülerle yürür ve oynamak ücretsizdir. Katkı için ücret ödenmez. İlk katkın bir tabelayı düzeltmek, bir hatayı yeniden üretmek ya da bir test yazmak olabilir. [İlk işler](../docs/ILK_ISLER.md) içinden birini seçip [katkı rehberini](../CONTRIBUTING.md) oku. GitHub için planlanan adres `github.com/traturkiye/tra`. Depo açılınca fikirler Discussions, hatalar ve görevler Issues üzerinden izlenecek.

## Başka bir şehri nasıl üretirim?

[OpenStreetMap](https://www.openstreetmap.org/copyright) verisini [Overpass](https://wiki.openstreetmap.org/wiki/Overpass_API) ile küçük bir kutudan al. Aşağıdaki Karşıyaka denemesinde sınırlar güney, batı, kuzey, doğu sırasındadır. Parantezler değişkenleri bu çalışmaya özel tutar.

```sh
(
  export TRA_CITY=karsiyaka TRA_BBOX=38.45,27.09,38.47,27.12
  python3 tools/build_map.py && python3 tools/build_detail.py
)
```

Çıktılar `public/data/karsiyaka.json` ve `public/data/karsiyaka_detay.json`. Ana sorgu `tools/.cache/` altında bölgeye göre saklanır. Yenilemek için ilk komuta `--force` ekle. İkinci komut ek verileri ayrıca ister ve istersen ilk argüman olarak daha önce indirdiğin ham ek yanıtı okur. Karşı kıyı gerekiyorsa aynı biçimde `TRA_COAST` tanımla. Küçük alanla başla, yoğun saatlerde aynı sorguyu tekrar tekrar gönderme.

Değişkenler olmadan komutlar İzmir dosyalarını yeniden yazar. Ayrı dal kullan. İzmir'in zorunlu simgeleri veya ilk sipariş noktaları eksikse ana araç yazmayı durdurur. Güncel OSM kayıtları bu sürümle aynı olmayabilir. Yeni JSON üretmek şehir seçimi eklemez. Kıyı yönü, sınırlar, başlangıç, simgeler ve teslimat durakları için [şehir uyarlaması](docs/MIMARI.md) gerekir. Türetilmiş veriyi ODbL ile paylaş ve ekrandaki atfı koru.

## Lisanslar ve proje düzeni

- TRA kodu [MIT](LICENSE). Üçüncü taraf yazılımların bildirimleri [vendor](public/vendor/) altında.
- © [OpenStreetMap katkıda bulunanları](https://www.openstreetmap.org/copyright). [İzmir](public/data/izmir.json) ve [ayrıntı katmanı](public/data/izmir_detay.json) [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) ile paylaşılır.
- [Dosya bazında lisanslar](public/assets/LISANSLAR.md) · [Ölçüler](public/assets/OLCULER.md) · [Hassas içerik](../docs/HASSAS_ICERIK.md)

[Oynanış testleri](kontrol/OYNANIS.md) · [Yönetim](../GOVERNANCE.md) · [Davranış kuralları](../CODE_OF_CONDUCT.md) · [Şive paketleri](../docs/SIVE_PAKETI.md) · [Yayın planı](../deploy/README.md)
