# Hassas içerik

> Respect national symbols, religious sites and regional speech. The Atatürk monument and its pedestal are absent pending legal and artistic review. Maintainers must approve sensitive changes.

## Cumhuriyet Meydanı

[5816 sayılı Atatürk Aleyhine İşlenen Suçlar Hakkında Kanun](https://www5.tbmm.gov.tr/tutanaklar/KANUNLAR_KARARLAR/kanuntbmmc033/kanuntbmmc033/kanuntbmmc03305816.pdf) Atatürk'ün hatırasına ve onu temsil eden eserlere ilişkin hükümler içerir. TRA'da Atatürk ancak tam ayrıntılı, doğru ve saygılı biçimde temsil edilebilir. Kaba silüet, karikatür, geçici figür ve boş kaide kullanılamaz.

[Heykeltıraş Pietro Canonica](https://ataturkansiklopedisi.gov.tr/detay/1916/Pietro-Canonica-%281869-1959%29%3A-%C4%B0talyan-Heykelt%C4%B1ra%C5%9F) 1959'da öldü. [5846 sayılı Kanun'un 26 ve 27. maddelerindeki](https://teda.ktb.gov.tr/Eklenti/68211%2Cfikirkanunpdf.pdf?0=#page=9) genel süre hesabına göre eser 2029 sonuna kadar koruma altında olabilir. Bu bir ön değerlendirmedir. Üç boyutlu uyarlama ve açık lisansla yeniden dağıtım için hukuki inceleme bekleniyor. Sürenin geçmesi yeni modelin haklarını kendiliğinden çözmez.

Depodaki sahnede meydan döşemesi ve palmiyeler var. OSM noktası konumu sağlar. Kaide, heykel ve üretim dosyaları Git dışında kalır. [Gezi kamerasıyla](http://127.0.0.1:8764/?view=cumhuriyet) kontrol edebilirsin.

Ana oyunun yerel WebGPU derlemesinde [sahne betiği](../Browser/scene.py) beş özel parçanın tümünü bulursa anıtı masaüstü konumunda yerleştirir. Eksik bir grup varsa sahneyi kaydetmeden durur. Anıt sabit tutulur. Kaide yüklüyse motor hasarsız durur ve kamera kaidenin dışında kalır. Yaya, ses ve tepki korumaları yürürlüktedir. Bu özel harita ve pişmiş içerik de Git dışında kalır. Yerel test, dağıtım onayı verildiği anlamına gelmez.

Hafif sürümde [sunucu](../lite/tools/serve.py) başlarken veya `--index-only` çalışırken `public/assets/simgeler/anit.glb` dosyasının varlığını kontrol eder. [Liste](../lite/public/assets/simgeler/optional.json) boşsa [yükleyici](../lite/public/js/assets.js) modele istek göndermez. Dosya varsa [sahne](../lite/public/js/landmarks.js) onu yalnız görsel olarak ekler. Okunamıyorsa yerine bir şey konmaz. Model şu anda Git dışında ve test yalnız altı onaylı yapıyı kabul eder. Bu kural ancak haklar, model kalitesi, bakımcı ve proje sahibi onayı birlikte kayda geçtiğinde değiştirilebilir.

## İnceleme ölçütleri

- Atatürk, bayrak, milli semboller ve dini yapılarla alay edilemez. Bu öğeler hasar, kirletme, yıkım, puan veya görev hedefi olamaz. Fizik simülasyonunun dışında tutulur. Binaların sabit dış sınırı yalnız geçişi sınırlar.
- Şiveler bir kişinin zekası, güvenilirliği veya toplumsal değeriyle ilişkilendirilemez. Bölgeyi tanıyan kişiler metni ve bağlamı birlikte inceler. Nefret söylemi ve aşağılayıcı taklit kabul edilmez.
- PR'da kaynağı, lisansı, kullanım bağlamını ve test sonucunu belirt. İzin sorunu olan dosyayı PR'a yükleme. İlgili bakımcı görüntüyü, sesleri, oyun içi etkileşimi ve uzak görünümü inceler. Açık onay gelmeden PR birleşmez.
