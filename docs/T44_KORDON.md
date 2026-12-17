# Birinci Kordon cepheleri

Kordon haritasında s = -65 ile 235 m arası. Gerçek ölçekteki ilk sıra 19 OpenStreetMap izi, yol kesimleriyle 20 parça ve 23 ayrı cephe tasarımı içeriyor. Güneydeki sıkıştırılmış bölgeler ve meydan aynı kaldı.

## Kurulum

`KuryeSokak.cpp` yalnız Kordon haritasında eski OSMYapilar, Cephe6, Cephe13 ve Cephe20 aktörlerini gizler. Bunlar t38 kesiminden sonra yalnız ilk sırayı içerir. Eski KordonTente örneği ve genel doğramalar yerine `T44.inl` içindeki `KordonCepheleri` çalışır. Yüzeyler `Mahalle.cpp` içindeki FParsel ile dört bölüme ayrılır. İnce parçalar 155 metrede elenir. Kesitler, kapamalar ve renkler prosedüreldir. Görüntü, ek doku veya gerçek işletme tabelası gerekmez.

`Rows` dizisi `Kiyi.inl` içindeki Duvar sırasına bağlıdır. Aynı yönlü kenarlar hem duvarı hem çarpışma kutusunu verir. İki alçak ev tek izde olduğu için ön ve arka kenarlar ikiye bölünür. 81 kenardan 83 duvar çıkar. Duvar kutularının yarı kalınlığı 10 cm, birleşme payı 1 cm. Kapalı kafe bölümlerinin başlangıcı, sonu ve derinliği görsel ve fizik için aynıdır. Kaldırılan iki kapamanın müşterileri yakın terasların üçüncü sırasına oturur. Böylece Kordon dışındaki yayaların numaraları ve rastgele sayı sırası korunur.

| OSM izi | Kesilmiş parça | Cephe |
|---|---|---|
| 1176857943 | 19 | 01 Taş konak, 02 Koyu ahşap cumba |
| 865626444 | 0 | 03 Bant pencere, 04 Cam balkonlu köşe |
| 866068413 | 15 | 06 Kahverengi kepenk |
| 865626453 | 3 | 07 Beyaz korkuluk |
| 865626451 | 1 | 08 Camla çevrili balkon |
| 865626452 | 2 | 09a Süslü demir |
| 865626454 | 4 | 09b Kırıklı balkon |
| 865626455 | 5 | 10 Kiremit kepenkler |
| 866683747 | 17, 18 | 11 Dönen cam balkon |
| 866683744 | 16 | 12 Benekli parapet, 13 Kafe sırası, 14 Mavi cam |
| 865990625 | 6 | 15b Dar kepenkli cephe |
| 865990626 | 7 | 15c Beyaz parmaklık |
| 865990627 | 8 | 16a Siyah korkuluk |
| 865990628 | 9 | 16b Market üstü |
| 865990629 | 10 | 16c Koyu kaide |
| 865990630 | 11 | 17 Stor ızgarası |
| 865990631 | 12 | 18 Tenteli balkon |
| 865990632 | 13 | 19 Açık gri balkon |
| 865990633 | 14 | 20 Geçit üstü |

## Doğrulama

[T42 taramasını](T42_KORDON.md) güncel editörle çalıştır. Her koşunun analizini ayrı dizine yaz. Mac çalışma dizininde aşağıdaki komut t42 yollarının ulaşmadığı duvarlar dahil her kutuyu denetler.

```sh
nice -n 10 python3 ../tra/Scripts/t44_test.py renders/t44/editor renders/t44/mac-sonra \
  renders/t44/web-t38 renders/t44/web-t38-anitli
```

Denetim, editörün Saved/T42/Procedural.bin çıktısında her duvarın iki üçgenini arar. Her koşunun kutular.csv kaydındaki konumu, açıyı, eni, kalınlığı ve yüksekliği beklenen kenarlarla karşılaştırır. Yollar veya kesim tablosu değişirse indisleri yeniden eşleştir. Karşılaştırma panoları, saha görüntüleri ve iç gösterim filmi kaynak veya paket girdisi değildir.

Geometri © OpenStreetMap katkıda bulunanları, ODbL 1.0.

## T38 F4 yaya kaydı

Kafe kapamaları değişince yaya kimliklerini denetlemek için Mac projesinde `nice -n 10 zsh Scripts/test-t38-npc.sh --kaydet t44-son` çalıştırıldı. Yeni bir ölçüm için boş bir kayıt adı kullan.

T44 sürümünde 327 kaçışın 327'si tamamlandı. T38 F4 kabulü geçmedi. Gündoğdu'daki merdiven alanında 02-dikkatli sürüşünde 25, 05-arayuz sürüşünde 16 örnek var. 05-arayuz sırasında 800 numaralı yaya s = 320,65 m'de 3,88 saniye takılıyor. T42 kaynaklarıyla aynı denetleyici kullanıldığında bu 41 örneğin tümü ve takılma aralığındaki 98 konum aynı. T44 kesimi s = 235 m'de bitiyor. Dışarıdaki yaya hatları ve kabul eşikleri değiştirilmedi.
