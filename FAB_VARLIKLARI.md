# Fab varlıklarını yerelde edinme

Bu liste, projenin yerel indirme ve lisans dökümü ile UE içe aktarma dizinlerinden çıkarıldı. **Her satırda ücretsiz, proje kaydındaki edinimi ifade eder.** Güncel fiyatı, hesap hakkını veya yeni bir ücretsiz lisansı garanti etmez. Özellikle Megascans için eski kütüphane hakkı gerekebilir. Tutar sıfır değilse satın alma, o adımı durdur ve [hafif sürümü](lite/README.md) kullan. Oynamak için Fab hesabı gerekmez.

1. Kendi Epic hesabında Fab kütüphaneni aç. Bağlantısı olan eserde kayıtlı ilanı, bağlantısı olmayanda yazılı adı ve yayıncıyı ara. İlan kimliği bulunmayan satırlara bağlantı eklenmedi. Fiyatı, lisansı, indirme biçimini ve sürümü karşılaştır.
2. UE paketi için Launcher'da projeye eklemeyi, tekil model veya Megascans için editörde Fab üzerinden içe aktarmayı kullan. Göreli kök `Kordon.uproject` yanındaki `Content/` dizinidir. Frey'i yerel MetaHuman Character olarak edin. Yolları İçerik Tarayıcısında kontrol et. Bağımlılıkları dosya yöneticisiyle taşıma. Bazı işlemler için uyumlu ayrı bir editör projesi gerekebilir.
3. Araçlar ve Frey için `Scripts/fleet.py`, `frey.py` ve `freyfbx.py`, diğer modeller için `v4export.py`, `v5export.py` ve `v6export.py` yerel hazırlık araçlarıdır. Listede karşılaştırma ve eski sürüm girdileri de var. Hepsi son pakette kullanılmıyor. Ham dosyalar, `work/`, `Fab/KordonRuntime`, `Fab/V4`, `Fab/V5`, `Fab/V5IK` ve tüm türevler yerelde kalır.
4. [Fab Standart](https://www.fab.com/eula) ile [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) kayıtlarını ayır. CC BY kaynakları için ad, yazar, bağlantı, lisans ve değişiklik notunu koru. Bu depoya CC BY dahil ham Fab içeriği eklenmedi.

| Eser | Yayıncı | Edinim | Lisans kaydı | Content/ altında hedef | Projede kullanım veya değişiklik |
|---|---|---|---|---|---|
| [Motor Vespa](https://www.fab.com/listings/baef7abf-bf86-4317-a1ec-9d8163153fc9) | Ayman Ali Yahya AlSurmi | Ücretsiz | Fab Standart | `Fab/Motor_Vespa` | Tek Motor ağı, eksen, oran, boya ve teker ayrımı |
| [Cafe Tableware](https://www.fab.com/listings/bb496b52-54c0-4818-9148-1a0ba87b5d11) | Guy in a Poncho | Ücretsiz | Fab Standart | `Fab/Cafe_Tableware` | Masa üstü peçetelik, şekerlik ve servis takımı |
| [Coffee Cup Lowpoly](https://www.fab.com/listings/9343f49b-de5d-404b-bde6-93bed22db515) | SR Studios Kerala | Ücretsiz | Fab Standart | `Fab/Coffee_Cup_Lowpoly` | Ölçek ve renk aktarımı |
| [Lying on the floor](https://www.fab.com/listings/5e0209dd-651e-4925-9c1d-13840ae2b455) | Animation Shopee | Ücretsiz | Fab Standart | `Fab/Lying_on_the_floor` | Yan yatış bölümündeki kol ve bacak hareketleri sade iskelete uyarlandı |
| [Motorcycle Helmet 3D Model](https://www.fab.com/listings/0dfe3d36-0d14-467b-8196-2e8cee96c3f4) | MOONDROP | Ücretsiz | CC BY 4.0 | `Fab/Motorcycle_Helmet_3D_Model` | Ölçek, renk, vizör bölgesi ve kurye iskeletine bağlama |
| [Tea glass / Chai glass Indian style](https://www.fab.com/listings/963cffa4-88ec-42de-a557-c64a92ad8f7a) | Bhagath | Ücretsiz | CC BY 4.0 | `Fab/Tea_glass___Chai_glass_Indian_style` | Fon çıkarıldı, bardak küçültüldü, renk ve geometri uyarlandı |
| [Italian Sandwich scan LOWPOLY](https://www.fab.com/listings/7dd857da-324a-4b39-ac59-c5268d410830) | sixonetwo | Ücretsiz | CC BY 4.0 | `Fab/Italian_Sandwich_scan_LOWPOLY` | Ölçek ve köşe renkleri, tabaklı ve elde kullanım |
| [Picnic Set (free)](https://www.fab.com/listings/3eb1f101-fa03-4ef4-afab-764efa79293b) | Juliette | Ücretsiz | CC BY 4.0 | `Fab/Picnic_Set__free_` | Sepet, yiyecek ve örtü sadeleştirildi, renk ve ölçek uyarlandı |
| [Dirty white blanket](https://www.fab.com/listings/240a6cfa-86da-468a-8f4a-e424d856c714) | Axonite | Ücretsiz | CC BY 4.0 | `Fab/Dirty_white_blanket` | Örtü zemine uyarlandı, geometri azaltıldı ve doku rengi aktarıldı |
| [Electric scooter](https://www.fab.com/listings/8cfad764-2b60-442e-9c84-29c8dd040059) | Artur Gevorkian | Ücretsiz | Fab Standart | `Fab/Electric_scooter` | GLB içinden gövde, gidon ve iki teker, UV, malzeme ve kurye ölçülerine uyarlama |
| [Motorcycle Interaction Animset FREE](https://www.fab.com/listings/995ce0ad-f8bc-4878-928b-a4a53d5c914c) | SpectraMotions | Ücretsiz | Fab Standart | `MotoInteractionAnims` | Binme, sürüş, dönüş ve ayak indirme. City Sample sürücüsüne eklem ve tutuş uyarlaması |
| [German Shepherd 3D Dog Model](https://www.fab.com/listings/5ffcabde-3356-4d75-b98e-580825f15e47) | RetroStyle Games | Ücretsiz | Fab Standart | `German_Shepherd_3D_Model` | İskelet, kürk malzemeleri, yürüyüş, koşu ve oyun. Yeni oturuş animasyonu |
| [Balance Mocap Animations, Free Sample](https://www.fab.com/listings/00a10783-fd6d-4d4e-92f9-d422539ff402) | Howlghoul | Ücretsiz | Fab Standart | `BalanceMocapSample` | Denge kaybı, yana adım ve kalkış sonrası toparlanma |
| [Free Animations Pack](https://www.fab.com/listings/9e93d929-36e8-45f9-b925-325db1b9385d) | SoerGame | Ücretsiz | Fab Standart | `FreeAnimationsPack` | Kol hareketi ve bankta oturma |
| [Free Animations Pack 2](https://www.fab.com/listings/223581b5-2619-4632-9762-0097a108e7a3) | SoerGame | Ücretsiz | Fab Standart | `FreeAnimationsPack2` | Kol hareketi ve bankta oturma |
| [RamsterZ Free Anims Volume 1](https://www.fab.com/listings/9319491d-0e91-422c-9b67-ad4bf6c01a02) | RamsterZ | Ücretsiz | Fab Standart | `RamsterZ_FreeAnims_Volume1` | Yürüyüşe aktarılan konuşma jestleri |
| [A hard punch](https://www.fab.com/listings/f8322e27-4abc-4d6e-8962-64d7df83b111) | Animation Shopee | Ücretsiz | Fab Standart | `Fab/A_hard_punch` | Kare hizalama, retarget, eklem konumları ve duruş düzeltmeleri |
| [Conversation While sit](https://www.fab.com/listings/36f628b5-7a95-47c0-87cb-74bf88a5347a) | Animation Shopee | Ücretsiz | Fab Standart | `Fab/Conversation_While_sit` | Kare hizalama, retarget, eklem konumları ve duruş düzeltmeleri |
| [Realistic 3D Child Character Free Ready for Animation](https://www.fab.com/listings/fb5d19ef-48ac-450c-ae3e-1bd2a5ee5d7d) | NoEdge | Ücretsiz | Fab Standart | `Fab/Realistic_3D_Child_Character_Free_Ready_for_Animation` | Sadeleştirme, renklendirme ve top oynama hareketi |
| [Free Rigged 3D Boy Character Game Animation Ready](https://www.fab.com/listings/4da70ff0-f464-4fff-8a69-5bef170c598e) | NoEdge | Ücretsiz | Fab Standart | `Fab/Free_Rigged_3D_Boy_Character_Game_Animation_Ready` | Sadeleştirme, renklendirme ve top oynama hareketi |
| [Grass Clumps](https://www.fab.com/listings/e6d0a66a-3db0-4049-a1db-a1cfe1c1073b) | Quixel Megascans | Ücretsiz | Fab Standart | `Fab/Megascans/Plants/Grass_Clumps_qmBr2` | Üç varyant, geometri azaltma, doku renkleri ve Nanite |
| [Tufted Grass](https://www.fab.com/listings/0b787346-d36d-41c4-9f33-9662b433e076) | Quixel Megascans | Ücretsiz | Fab Standart | `Fab/Megascans/Plants/Tufted_Grass_tdcnfcdr` | Üç varyant, geometri azaltma, doku renkleri ve Nanite |
| [Wild Grass](https://www.fab.com/listings/5848d16a-f6ab-45a7-b69f-fe21dcbe4669) | Quixel Megascans | Ücretsiz | Fab Standart | `Fab/Megascans/Plants/Wild_Grass_vczndjqja` | Üç varyant, geometri azaltma, doku renkleri ve Nanite |
| [Birds](https://www.fab.com/listings/a34b6ed1-fb30-4cfc-83ee-22fa31cde3e9) | Zacxophone | Ücretsiz | Fab Standart | `Fab/Birds` | Uçuşun sekiz kanat pozu, martı renkleri ve ölçeği |
| [Scooter](https://www.fab.com/listings/9df1527e-5416-4593-9eef-2b9b69f15edf) | Gerardo Justel | Ücretsiz | CC BY 4.0 | `Fab/Scooter` | Karşılaştırma için bir örnek seçilip ölçeklendi. Paket dışında |
| [Scooter Substanced](https://www.fab.com/listings/11b7cc43-90ce-4ca2-84ad-770a00127c85) | The Game Professor | Ücretsiz | CC BY 4.0 | `Fab/Scooter_Substanced` | Ölçek ve karşılaştırma ışığı. Paket dışında |
| [Animation Getting Up 01](https://www.fab.com/listings/69dae222-05e9-4065-9030-45887986cdec) | Klian | Ücretsiz | CC BY 4.0 | `Fab/Animation_-_Getting_Up_01` | Yüzüstü ve sırtüstü kalkışlar, City Sample iskeletine aktarma, kırpma, tempo ve temas düzeltmeleri |
| [Animation Getting Up 02](https://www.fab.com/listings/c2aa23c5-0bea-4a9c-9586-2a5215f2b466) | Klian | Ücretsiz | CC BY 4.0 | `Fab/Animation_-_Getting_Up_02` | Yüzüstü ve sırtüstü kalkışlar, City Sample iskeletine aktarma, kırpma, tempo ve temas düzeltmeleri |
| City Sample Vehicles | Epic Games | Ücretsiz | Fab Standart | `CitySampleVehicles` | 01, 02, 05 ve 06 numaralı araçlar |
| City Sample Crowds | Epic Games | Ücretsiz | Fab Standart | `CitySampleCrowd` | Yaya, giysi, iskelet ve hareket uyarlaması |
| City Sample Buildings | Epic Games | Ücretsiz | Fab Standart | `CitySampleBuildings` | NYA kapı modülü |
| Frey MetaHuman | MetaHuman Creator | Ücretsiz | Fab Standart | `Fab/MetaHuman` | MHC_Frey.uasset ve Frey dizini, yerel yüz ve saç |
| Cafe Table and Stools | Guy in a Poncho | Ücretsiz | Fab Standart | `cafe_table_and_stool` | Masa ve tabure |
| Folded Towel | Quixel | Ücretsiz | Fab Standart | `Fab/Megascans/3D/Folded_Towel_vgbibg0` | Havlu |
| Urban European Park Bench Wood Medium 01 | Quixel | Ücretsiz | Fab Standart | `Fab/Megascans/3D/Urban_European_Park_Bench_Wood_Medium_01_yflndib` | Bank |
| Cobblestone Road | Quixel | Ücretsiz | Fab Standart | `Fab/Megascans/Surfaces/Cobblestone_Road_thxqebsaw` | Yol kaplaması |
| Street Cobblestone | Quixel | Ücretsiz | Fab Standart | `Fab/Megascans/3D/Street_Cobblestone_sbeuj` | Kaldırım |
