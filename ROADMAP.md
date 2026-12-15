# Yol haritası

> TRA starts with a single-player courier route in İzmir. Each stage is a proposal, with local speech, more cities, online play and careers to follow as volunteers test them.

## Aşama 0 | Tarayıcıda İzmir

Ana oyun Unreal 5.9 Wasm ile Kordon, Gündoğdu, Cumhuriyet, Bulvar ve Konak boyunca ilerliyor. WebGPU olmayan cihazlar için ayrı bir three.js oyunu var. Hafif oyunda Konak ve Alsancak kıyısında motor sürülebiliyor. Üçlü siparişler, yaya ve araç trafiği, gece görünümü ve gezi kamerası çalışıyor. Bu aşamanın ölçüsü yeni bir katkıcının hesabı olmadan oyunu açıp ilk turu tamamlayabilmesi.

## Aşama 1 | Daha dolu bir vardiya

Ana sürümde kafe sandalyelerinde kaçışı, iskele zeminini ve toplu tepkilerin zamanlamasını iyileştirelim. Farklı donanımlarda ilk geçiş takılmasını ölçelim. Can sistemi için güvenli yeniden başlama ve anlaşılır uyarılar deneyelim. Motor, sokak ve vapur seslerini ayrı ayarlayabilelim. Aynı tur ses kapalıyken de tamamlanabilsin.

## Aşama 2 | Şive paketleri

İzmir için [metin ve ses taslağını](docs/SIVE_PAKETI.md) küçük bir okuyucuyla sınayalım. Konuşan kişinin izni, açık lisans ve bölgeyi tanıyan bir inceleyen gerekli. Eksik ses altyazıyı engellemesin. Konuşma biçimi mizahın hedefi olmasın.

## Aşama 3 | Yeni şehirler

Önce Karşıyaka'da ikinci bir bölge deneyelim. İzmir'e özgü sabitleri veri paketine ayıralım. Overpass çıktısını karolara bölelim. Oyuncu sınırdan geçerken komşu karoyu yükleyip gerideki çizim kaynaklarını bırakalım. İkinci şehir eklemek ilk şehrin açılış boyutunu artırmasın.

## Aşama 4 | Çevrim içi oyun

Önce küçük davetli odalarda birlikte gezmeyi deneyelim. Statik istemci aynı kalsın. Ücretsiz kota içinde bir WebSocket hizmeti yalnız oda, konum ve temel olayları yönetsin. Uzak araçların hareketini istemci ara değerlerle çizsin. Mesaj sıklığını ve oda boyutunu sınırlayalım. Puanı etkileyen olayları sunucu doğrulasın.

Bağlantı süresi, mesajlar, veri aktarımı ve saklama ücret doğurabilir. Kota yaklaşınca yeni oda açmayı durdurup tek kişilik oyunu açık tutalım. Ücretli geçiş otomatik olmasın. Maliyet ve kötüye kullanım denemesi yapılmadan genel erişime açmayalım.

## Aşama 5 | Oyun içi kariyer

Kuryelikte farklı görevler, mahalle itibarı ve araç geliştirme seçenekleri deneyelim. İlk kayıt cihazda kalsın. Oyuncu kaydını dışa aktarabilsin ve sıfırlayabilsin. Kazanç ve ilerleme oyun içinde kalır.
