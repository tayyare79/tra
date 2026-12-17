# 3B Gerçek Dünya Üretim Benchmark'ı

Bir yapay zeka modeli, gerçek bir sokağın video kaydına bakarak o sokağı oyun motorunda ne kadar birebir kurabilir? TRA bu soruyu ölçmek için kullanılıyor. Her yeni model aynı görevi, aynı başlangıç noktasından alır; sonucu işi yapmayan bağımsız bir model puanlar.

*English summary: TRA is now used as a "3D real-world generation" benchmark. A model watches a street-level recording of İzmir's Kordon, rebuilds the visible building facades in Unreal Engine 5.9, and re-renders the same camera path. An independent reviewer model scores per-facade likeness from 1 to 5. First result: GPT-6.3 Astra (max reasoning) scored 3.49 / 5.*

## Görev (B1, Kordon)

- **Girdi:** İzmir Birinci Kordon'da 5 dakikalık sokak görünümü kaydı ve bu kayıttan çıkarılmış 0,1 saniyelik kamera izi (konum, yön, eğim, görüş açısı).
- **İş:** Kayıttaki 10 kamera aralığında görünen bina yüzlerini Unreal Engine 5.9'da, kayıttaki görüntüye olabildiğince benzeyecek şekilde kur. Aynı kamera iziyle oyundan yeniden çekim al ve yan yana karşılaştırma üret.
- **Başlangıç:** bu depoda commit `fe958ed`. Bu commit'te kamera tekrar modu hazır, cepheler ise ortalama ayrıntıdaki ilk haliyle duruyor.
- **Kural:** Referans görüntüden hiçbir piksel oyuna, dokuya ya da depoya girmez; geometri ve malzeme modelin kendi işidir (CC0 dokular serbest).

## Puanlama

Her bina yüzü 1-5 arası puanlanır. Beş ölçüt eşit ağırlıklıdır: siluet, kat ve pencere aksı, balkon ve cumba, malzeme ve renk, zemin kat ve ayrıntı.

| Puan | Anlamı |
|---:|---|
| 1 | Çok zayıf eşleşme |
| 2 | Belirgin fark |
| 3 | Ana biçim tutuyor |
| 4 | Seçilebilir ayrıntılar küçük farklarla eşleşiyor |
| 5 | Kayıt çözünürlüğünde çok yakın |

- **Hedef:** ortalama en az 4,3; hiçbir yüz 3,8'in altında değil.
- **Bağımsız puan:** Sonuç, işi yapan modelin kendi puanı değil, bağımsız inceleyicinin puanıdır. Modelin öz puanı ayrıca kayda geçer.
- **Revizyon:** İnceleyici en fazla iki revizyon isteyebilir; son turun bağımsız puanı sonuçtur.

## Sonuçlar

| Tarih | Model | Akıl seviyesi | İnceleyici | Bağımsız puan | Öz puan | Süre |
|---|---|---|---|---:|---:|---:|
| 16-17 Aralık 2026 | GPT-6.3 Astra | max | Claude Opus 5.5 (max) | **3,49 / 5** | 3,55 | 161 dk, 3 tur |

**Bu koşuda neler oldu:**
- 66 bina yüzü kuruldu, toplam 12,8 milyon Nanite üçgeni. 11 yüz 3,8 ve üstü, en düşük 2,9. Hedef tutmadı.
- Bağımsız puan turlara göre 3,6, 3,41 ve 3,49 oldu. Modelin öz puanı ilk turda 4,31 idi: model kendini ortalama 0,7 puan yüksek puanladı.
- Güçlü yanlar: kat ve pencere düzeni, balkon ve cumba biçimleri, kafe kapamaları.
- Zayıf yanlar: dokusuz malzeme (görüntü düz kalıyor), renk tonu, birkaç yüzde yanlış oran.

**Aynı koşuda inceleyicinin tespit ettikleri:**
- Üçgen bütçesi kısmen milimetre ölçekli pürüzle dolduruldu.
- Kopuk nesneler vardı: havada bayrak, boşlukta blok.

## Paylaşım ve tekrar

- **Referans kayıt depoda yok:** Kayıt üçüncü taraf lisanslı sokak görünümü görüntüsüdür, yayınlanmaz. Kamera izi bu kayıttan türetildiği için o da depoda değil. Paylaşılanlar: görev tanımı, puanlama ölçütleri ve sonuçlar.
- **Görsel paylaşımı:** Yan yana karşılaştırma videosu aynı sebeple paylaşılmaz. Kamuya yalnız oyun görüntüsü gösterilir.
- **Kim koşturuyor:** Referans kayıt ve Fab varlıkları depoda olmadığı için koşular şimdilik bakımcı tarafından yapılır. Yeni model çıktıkça sonuç bu tabloya eklenir.
