# Şehir dönüştürücü

> Converts a lite city dataset into the three input files of the main game's city generator (`Scripts/t38_ag.py`). Standard library only. Output stays outside the game source folders.

Hafif sürüm için ürettiğin şehir verisini ana Unreal oyununun şehir üreticisinin okuduğu biçime çevirir. © [OpenStreetMap katkıda bulunanları](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

## Beş adımda kullanım

Komutlar depo kökünden. Python 3 yeterli, ek paket gerekmez.

1. **Hafif sürüm verisini üret.** [Hafif sürüm rehberindeki](../../lite/README.md#başka-bir-şehri-nasıl-üretirim) gibi `TRA_CITY` ve `TRA_BBOX` ile iki dosyayı çıkar: `lite/public/data/<sehir>.json` ve `<sehir>_detay.json`.

2. **Dönüştür.**

   ```sh
   python3 tools/sehir_donusturucu/donustur.py lite/public/data/karsiyaka.json
   ```

   Çıktı `tools/sehir_donusturucu/cikti/karsiyaka/osm/` altına yazılır: `kurye.json`, `yerlesim.json`, `adaylar.json`, `KATMANLAR.md`, `rapor.json`. Araç eksik etiketler için aynı kutuyu Overpass'tan bir kez daha sorar ve yanıtı `.cache/` altında saklar. Sunucu yanıt vermezse uyarıp varsayılanlarla yazar; sonra yeniden çalıştırman yeterli.

3. **Özeti oku.** Araç üç satır yazar: yol, düğüm, kenar ve en büyük bağlı kümenin oranı; bina adayı ve OSM kimliği atanan sayı; park, sinyal, geçit, otopark, durak. Bağlı küme oranı düşükse ya da "OSM kimlikli" sayı aday sayısından azsa nedenine bak. Ayrıntı `rapor.json` içinde.

4. **Gerekirse daralt ve elle tamamla.** Ana oyun ilçe ölçeğinde bir alan bekler. `--kutu güney,batı,kuzey,doğu` ile alt kutu seç. Duraklar otomatik taslaktır; şehri tanıyorsan `--ayar ayar.json` ile kendi duraklarını, yol seçimini ve otopark sırasını ver. Anahtarlar [SEMA.md](SEMA.md#6-elle-tamamlama-dosyası---ayar) içinde.

5. **PR'da paylaş.** Hafif sürümün iki JSON dosyasını commit et. `cikti/`, `deneme/` ve `.cache/` Git dışında kalır; PR açıklamasına adım 3'teki üç satırı ve kullandığın komutu yaz. Türetilmiş her dosya OSM atfını taşır, silme.

## Bilmen gerekenler

- **İzmir'e yazmaz.** Araç depodaki `Source`, `Content` ve `Kaynak` klasörlerine ve bu araçla üretilmemiş bir `kurye.json` bulunan klasöre yazmayı reddeder.
- **Çıktı henüz oyuna bağlanmıyor.** `t38_ag.py` bugün yalnız İzmir'i üretebiliyor. Veri biçimi hazır; betikte gereken değişiklikler [DOGRULAMA.md](DOGRULAMA.md#t38_agpy-için-gereken-değişiklik) içinde.
- **Duraklar taslaktır.** Alım noktaları işletme türünden, teslimat noktaları otobüs durağı ve sokak köşelerinden seçilir. İşletme adı kullanılmaz. Anıt, ibadet yeri ve müze durak yapılmaz ([hassas içerik](../../docs/HASSAS_ICERIK.md)).
- **Ayrılmış alanlar.** Askeri alanların yalnız dış hattı tutulur, içindeki yol ve binalar çıktıya alınmaz.
- **Çevrim dışı.** `--cevrimdisi` ile Overpass'a gidilmez. O zaman yol türü tablodan gelir, otopark ve bina kimliği boş kalır.

## Dosyalar

| Dosya | Görev |
|---|---|
| [donustur.py](donustur.py) | Dönüştürücü. `python3 donustur.py -h` bütün seçenekleri listeler. |
| [dogrula.py](dogrula.py) | Çıktıyı elle hazırlanmış bir girdi klasörüyle karşılaştırır. Shapely gerekir. |
| [t38_dene.py](t38_dene.py) | `t38_ag.py`'yi değiştirmeden, gölge bir kökte dener. Shapely ve NetworkX gerekir. |
| [SEMA.md](SEMA.md) | Alan eşlemesi, eksikler ve nasıl tamamlandıkları |
| [DOGRULAMA.md](DOGRULAMA.md) | İzmir karşılaştırması, Karşıyaka denemesi, `t38_ag.py` için gerekenler |
| [ISSUE6_YORUM_TASLAGI.md](ISSUE6_YORUM_TASLAGI.md) | Karşıyaka işi için yorum taslağı |
