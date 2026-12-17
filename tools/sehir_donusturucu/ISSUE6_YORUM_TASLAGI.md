# Issue #6 için yorum taslağı

> Draft reply for the Karşıyaka data issue. Not posted to GitHub.

Taslak. GitHub'a gönderilmedi. Araç `sehir-donusturucu` dalında; yorum dal birleştikten sonra gönderilmeli, yoksa bağlantılar çalışmaz.

---

Merhaba, küçük bir haber: ürettiğin Karşıyaka verisi yalnız hafif sürümde kalmayacak, ana oyunun şehir üreticisine de girecek.

`tools/sehir_donusturucu/` altına bir dönüştürücü ekledik. `karsiyaka.json` ve `karsiyaka_detay.json` dosyalarını ana oyunun okuduğu üç dosyaya (yol ağı, yerleşim, bina izleri) çeviriyor. Senin tarafında işin kapsamı değişmiyor, iki JSON yeterli. İstersen PR'dan önce bir kez çalıştırıp çıktının ilk üç satırını rapora ekleyebilirsin:

```sh
python3 tools/sehir_donusturucu/donustur.py lite/public/data/karsiyaka.json
```

Bilmen iyi olur:

- Aynı kutuyla bir deneme yaptık. 1.073 yoldan 1.005'i tek bağlı ağda toplandı, 6.491 bina izi OSM kimliğiyle eşleşti. Kıyı kutunun güneyinde, deniz güneyde kalıyor. İki dosya toplam 1,5 MB, yani 3,3 MB sınırının altında. Kendi sonuçların veri saatine göre biraz farklı çıkabilir.
- `build_detail.py` tek Overpass sunucusu kullanıyor ve yoğun saatte 502 dönebiliyor. Bizde ikinci denemede geçti; aynı sorguyu üst üste yollama, biraz bekle.
- Dönüştürücü `yollar[].id`, `yollar[].noktalar` ve `dugumler` alanlarına dayanıyor. Bu alanları elle sadeleştirme.
- Dönüştürücünün çıktısı (`cikti/`) ve ham Overpass yanıtları (`.cache/`) commit edilmiyor. Yalnız iki hafif sürüm dosyasını ekle.
- Teslimat durakları ve başlangıç noktası hala kapsam dışı. Araç taslak durak öneriyor ama adresleri Karşıyaka'yı bilen birinin seçmesi gerekiyor. İlgilenirsen ayrı bir iş olarak konuşalım.

Ana oyunun üreticisi bugün yalnız İzmir'i kurabiliyor; Karşıyaka'nın oyunda görünmesi için o tarafta da iş var. Verin o iş için ilk gerçek örnek olacak. Eline sağlık.
