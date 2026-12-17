# Depoya ne girer?

[MIT](LICENSE) TRA için yazılan kodlara ve özgün, üçüncü taraf içeriği taşımayan oyun varlıklarına uygulanır. Bu izin üçüncü taraf eserlerini, ad ve marka haklarını kapsamaz. Yol ve veri lisansları ayrıca korunur. Aşağıdaki kapsam bir yayın izni değildir.

| İçerik | Karar ve gerekçe |
|---|---|
| Unreal | Kendi C++ modülümüz, yapılandırma, menü, beş sahne, harita kesitleri, üretim kodu ve seçili özgün FBX kaynakları var. [Motor](https://www.unrealengine.com/eula/unreal), eklenti kaynakları, SDK, derlenmiş arşiv ve önbellek yok. Haritalar yerel bağımlılıklara başvurur. |
| Fab | City Sample, MetaHuman, Megascans ve diğer Fab Standart paketlerinin ham hali ve onlardan üretilen çalışma dosyaları dışarıda. [Edinim ve atıf listesi](FAB_VARLIKLARI.md) CC BY kayıtlarını da içerir. Ücretsiz edinim yeniden dağıtım izni vermez. |
| Müzik ve konuşma | Suno ile üretilen Dön Rüzgar ve Ön Sıra, ElevenLabs replik ve efektleri, sesli videolar ve seslerin gömülü olduğu paketler yok. Üretim tarihindeki plan, kullanım ve dağıtım hakları kontrol edilmeden paylaşılmaz. `Sesler.inl` yalnız yerel klip adlarıdır. Radyo listesi boş. |
| Görseller ve marka | Street View ve Wikimedia Commons referans fotoğrafları, karşılaştırmalar, fotoğraf türevleri ve marka dosyaları yok. Fotoğraf izinleri, atıf ve aynı lisans şartları ayrıca incelenmeli. Menü arka planı için hafif oyundan bir kare kullanılır. |
| Cumhuriyet Meydanı | Atatürk Anıtı, kaide, kabartmalar, ham model, derinlik verileri ve üretim tarifi hukuki ve görsel inceleme bekliyor. `Anit.h` ve `Anit.cpp` koruma ve test kodudur. Model içermez. [Hassas içerik](docs/HASSAS_ICERIK.md). |
| Gündoğdu | Ayrı bir yapı olan Cumhuriyet Ağacı'nın eski taç geometrisi atlı modelden türetildiği için o FBX de çıkarıldı. `Scripts/v6city.py` taçtaki figürleri kullanmaz. Mevcut özel oyun paketindeki sürüm ayrıca incelenmeli. |

## Kaynak ve atıflar

- © [OpenStreetMap katkıda bulunanları](https://www.openstreetmap.org/copyright). `Source/Maps`, `lite/public/data`, `Kiyi.inl`, `Blok.inl`, `Uzanti.inl` ve türetilmiş harita verileri [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) kapsamındadır. Kesitler yerel eksene çevrildi, cepheler seçildi ve durak mesafeleri kısaltıldı. Sahne ölçüleri temsilidir.
- `Source/Textures` altında [Poly Haven CC0](https://polyhaven.com/license) dokuları var. Renk, normal ve pürüzlülük kanalları ayrıldı. [Square Cobblestone](https://polyhaven.com/a/square_cobblestone) Sơn Nguyễn, [Concrete Pavers 02](https://polyhaven.com/a/concrete_pavers_02) Amal Kumar, [Grass Ground](https://polyhaven.com/a/grass_ground) Charlotte Baglioni, [Brushed Concrete](https://polyhaven.com/a/brushed_concrete) Dimitrios Savva ve Dario Barresi, [White Plaster 02](https://polyhaven.com/a/white_plaster_02) Rob Tuytel.
- Özgün kıyı, taşıt, mobilya ve karakter geometrileri `Scripts/` ile üretildi. FBX doku yolları göreli yapıldı. Yazı tipi dosyası yok. Önceki dışa aktarımlardaki Georgia Bold harf geometrisinin paylaşımını yayın öncesinde kontrol et. Yeni üretimde Blender varsayılan yazısını kullan.
- Saat Kulesi, Yalı Camii, iskele, dalga dokusu ve yüzler için [hafif oyun künyeleri](lite/public/assets/LISANSLAR.md) geçerli. Yüzler MakeHuman Community MPFB2 CC0 çekirdek varlıklarından türetildi. [three.js bildirimi](Source/Sokak/three-LICENSE) ve [kütüphane lisansları](lite/public/vendor/licenses/) korunur. Körfez aracı için [Mapzen Skadi atıfları](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) geçerlidir. Yükseklik karoları depoda yok.

## Boyut ve maliyet

Git LFS kullanılmıyor. Yerel kontrol tek dosyayı 25 MiB, kaynak toplamını 250 MiB ile sınırlar. Bunlar proje bütçesi. [GitHub](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github) 100 MiB üstü dosyaları engeller ve ideal olarak 1 GB altında depo önerir. Geçmiş büyümesini ayrıca izle. Gelecekte büyük özgün dosyalar için öneri, hakları onaylanmış ve her biri 2 GiB altındaki paketleri özetleriyle [GitHub Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) üzerinden sunmak. Bu düzen uygulanmadı.

[Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions) yalnız herkese açık depoda standart Ubuntu çalıştırıcısı kullanır. Motor, ücretli çalıştırıcı, yayın, kalıcı önbellek ve çıktı depolama yok. [Yerel derleme](docs/DERLEME.md) ve [Pages sınırları](deploy/README.md) ayrı denetlenir.

## t38 F2

[Harita kesiti](Source/Maps/t38), `GenisVeri.inl` ve kıyı verileri © [OpenStreetMap katkıda bulunanları](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). TRA'nın özgün üretim kodları MIT kapsamındadır. [Üretim notları](docs/GENIS_IZMIR.md) özel proje gerektiren adımları ayırır. Yerel fotoğraf arşivi, karşılaştırmalar, motor varlıkları ve web pişirme girdileri depoya dahil edilmez.
