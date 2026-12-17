# Yol haritası

> TRA starts with a single-player courier route in İzmir. Each stage is a proposal, with local speech, more cities, online play and careers to follow as volunteers test them.

## Aşama 0 | Tarayıcıda İzmir

Ana oyun Unreal 5.9 Wasm ile çalışıyor. Konak'tan Kordon boyunca Alsancak İskelesi'ne, liman önüne ve Gar'a gidilebiliyor. Kıbrıs Şehitleri, ara sokaklar ve Kültürpark kapıları da ağa bağlandı. Sekiz otopark, yedi ışıklı kavşak, altı alım noktası ve sekiz teslimat adresi eklendi. Alsancak'ta eski apartmanlar, vitrinler ve sokak masaları var. Klasik vapur ve katamaran iskeleye yanaşıyor. Yayalar sıraya giriyor, geçitte bekliyor ve kornaya farklı tepkiler veriyor.

[Geniş İzmir](docs/GENIS_IZMIR.md) Mac ve Chrome'da yerel olarak denendi. WebGPU olmayan cihazlar için ayrı three.js oyununda Konak ve Alsancak kıyısı, üçlü siparişler, gece görünümü ve gezi kamerası çalışıyor. İlk tur için hesap gerekmiyor.

## Aşama 1 | Daha dolu bir vardiya

Üç farklı donanımda ilk turun en uzun karesini ve en yüksek bellek kullanımını ölçelim. Ses kapalıyken de takip edilebilen yön işaretleri ve can azalınca güvenli dönüş deneyelim. Motor, sokak ve vapur seslerini ayrı ayarlayabilelim. Aynı repliğin tekrarı için süreye ve bölgeye göre ara verelim. İskelede sıradan vapura geçişi ve otoparklarda yaya güvenliğini geliştirelim.

## Aşama 2 | Şive paketleri

İzmir için [metin ve ses taslağını](docs/SIVE_PAKETI.md) tek sokakta altyazıyla deneyelim. Konuşan kişinin iznini ve açık lisansı kaydedelim. Bölgeyi tanıyan biri örneği inceleyip not bıraksın. Ses eksikse metin okuyucusu çalışsın. Konuşma biçimi mizahın hedefi olmasın.

## Aşama 3 | Yeni şehirler

Önce Karşıyaka'yı ayrı bir bölge olarak deneyelim. Kıyı noktalarını dosyadan okuyalım. Her bölgenin kendi dosya listesi olsun. Karşıyaka'ya gitmeyen oyuncunun tarayıcısı o bölgeden hiçbir dosya istemesin. Haritayı karolara bölelim. Geri dönüşü, bağlantı kesilmesini ve eski karoların önbellekte kalmasını sınayalım.

## Aşama 4 | Çevrim içi oyun

Önce küçük davetli odalarda birlikte gezmeyi deneyelim. Statik istemci aynı kalsın. Ücretsiz kota içinde bir WebSocket hizmeti yalnız oda, konum ve temel olayları yönetsin. Uzak araçların hareketini istemci ara değerlerle çizsin. Mesaj sıklığını ve oda boyutunu sınırlayalım. Puanı etkileyen olayları sunucu doğrulasın.

Bağlantı süresi, mesajlar, veri aktarımı ve saklama ücret doğurabilir. Kota yaklaşınca yeni oda açmayı durdurup tek kişilik oyunu açık tutalım. Ücretli geçiş otomatik olmasın. Maliyet ve kötüye kullanım denemesi yapılmadan genel erişime açmayalım.

## Aşama 5 | Oyun içi kariyer

Kuryelikte farklı görevler, mahalle itibarı ve araç geliştirme seçenekleri deneyelim. İlk kayıt cihazda kalsın. Oyuncu kaydını dışa aktarabilsin ve sıfırlayabilsin. Kazanç ve ilerleme oyun içinde kalır.
