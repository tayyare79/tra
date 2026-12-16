"""Elle okunan cepheler. Metre, t47 düzeltilmiş yatay açıları, soldan sağa.
Bir yüzdeki akslar bina içindeki *açıklık* genişlikleridir. Kapı/pervaz payı
bunların içindedir. İkinci bakış aynı ağın perspektif yerleşimini kullanır.
"""

from dataclasses import dataclass, field
from math import radians, tan
from pathlib import Path

W = Path("work/t48")
R = Path("renders/t48")


@dataclass
class Face:
    code: str
    name: str
    ground: float
    levels: list
    bays: list
    over: float
    profile: str
    note: str
    views: dict = field(default_factory=dict)

    @property
    def height(self):
        return self.ground + sum(self.levels)

    @property
    def width(self):
        return sum(self.bays)

    def view(self, shot, bearing, distance, a, b, scale=1.0):
        x0, x1 = [distance * tan(radians(u - bearing)) for u in (a, b)]
        assert x0 < x1 and max(abs(u - bearing) for u in (a, b)) < 90, self.code
        self.views[shot] = (bearing, distance, x0, x1, scale)
        return self


faces = {}


def f(code, name, z, levels, bays, depth, trim, note):
    face = Face(code, name, z, levels, bays, depth, trim, note)
    faces[code] = face
    return face


# 372. Boş parselin çevresinde yan duvarlar da geniş açıda kalıyor.
f(
    "N01",
    "Şantiye gerisindeki yüksek yapı",
    20.63,
    [3.35, 3.28] + [3.12] * 7,
    [2.4, 1.2, 4.7, 5.4, 1.5],
    1.36,
    "beyaz çift saçak 32/14 cm",
    "Alt kotta kapalı gri alın, üzerinde mavi yatay cam ve beyaz konsollar. Önünde silo, konteyner ve kalıp perdesi.",
).view(1, -151, 29.4, -178, -141)
f(
    "N02",
    "Gri kör duvar",
    3.55,
    [3.03] * 7,
    [4.1, 4.2, 4.15, 4.25, 4.1],
    0,
    "koyu kapak 18 cm",
    "Soğuk gri beton. Sekiz döküm sırası, ince kalıp birleşimleri ve çift ankraj izi. Koyu köşe dönüşü.",
).view(1, -74, 18.3, -137, -118, 0.813)
f(
    "N03",
    "Siyah çerçeveli mavi cephe",
    3.54,
    [3.13] * 7,
    [4.85, 0.55, 4.7],
    0.38,
    "antrasit çerçeve 42 cm",
    "İki mavi bölme, koyu çapraz düşey dikmeler, içte beyaz parapet, mavi zemin tabelası.",
).view(1, -177, 13.1, -118, -109.2, 0.813)
f(
    "N04",
    "İnce beyaz balkonlar",
    3.33,
    [3.09] * 7,
    [2.5, 4.4, 3.5],
    1.18,
    "kademeli söve 18/7 cm",
    "Gümüş renkli kapama ve beyaz döşeme kenarı. Zeminde koyu teras.",
).view(1, -177, 13.1, -109.2, -103.8, 0.813)
f(
    "N05",
    "Koyu beyaz bantlı köşe",
    3.42,
    [3.08] * 7,
    [3.6, 3.5, 3.45],
    1.04,
    "koyu parapet 38 cm",
    "Dönüşümlü beyaz parapet, koyu girinti ve üstte açık mavi cam.",
).view(1, -177, 13.1, -103.8, -100.1, 0.813)
f(
    "N06",
    "Ara sokaktaki beyaz sıva",
    3.38,
    [3.11] * 6,
    [2.91, 2.37, 2.54, 2.18, 2.45],
    0.12,
    "alçak söve ve sıva dönüşü 12 cm",
    "Balkonsuz beyaz sıva. 0,88 ile 1,22 m arasında tek kanatlı küçük pencereler, 32 cm girinti ve dar denizlik.",
).view(1, -274.7, 4.65, -201.6, -193.94)
f(
    "N07",
    "Sokak içi sarı tabelalı sıra",
    3.45,
    [3.04] * 5,
    [2.34, 2.43, 2.62, 2.58, 3.34, 3.6, 3.1, 3.5, 3.62, 3.7, 3.21, 3.38, 3.76],
    0.41,
    "dar açık renk bant 12 cm",
    "İlk dört aks beyaz köşenin devamı. Sarı tabelalar, gerisinde yeşil alın, dar pencereler ve sıralı dış üniteler.",
).view(1, -274.7, 4.65, -193.94, -188.58)

# 358 / 1479. Aynı köşenin iki kaydı var.
f(
    "K00",
    "Bahçeli ev",
    4.6,
    [4.3],
    [2.8, 2.7, 3.1, 2.85],
    0.32,
    "dentilli beyaz 28/12 cm",
    "Bahçe duvarı, koyu kapı, beyaz pencere çevresi ve ağaçlıklı giriş.",
).view(2, -190, 12.2, -258.75, -244.3, 1.16)
f(
    "K01",
    "Taş konak",
    5.2,
    [4.28],
    [1.7, 3.52, 2.28, 1.8],
    0.89,
    "taş diş, damlalık 25/11 cm",
    "Haki bej kesme taş. Üç ahşap kanat, üst kayıt, yan cam, beyaz rustik kaidede dört demirli menfez ve sağda dar ferforje balkon.",
).view(2, -183, 13.4, -244.3, -226, 1.10)
f(
    "K02",
    "Ahşap cumba",
    5.05,
    [4.14],
    [2.12, 2.45, 2.3, 2.85],
    0.88,
    "siyah ahşap 23/14/8 cm",
    "Üç taş konsol, panolu parapet, orta çıkmada kahve kepenk. Sağda söveli yüksek kapı ve camlı alın, önünde kemerli ferforje çit ve beyaz saksılar.",
).view(2, -183, 15.85, -226, -198, 1.17)
f(
    "K03",
    "Bant pencere ve sarı kepenk",
    3.22,
    [2.86, 2.99, 3.02, 3.05, 3.06, 3.02, 3.14],
    [1.55, 5.14, 3.76],
    0.17,
    "ince düz başlık 14 cm",
    "Solda geniş dörtlü koyu bant, sağda çapraz balkon demiri. Sarı kepenk yanında kırmızı dolap, dış klima, serbest kablo.",
).view(2, -183, 16.7, -198, -161.8).view(3, -177, 15.4, -237, -217)
f(
    "K04",
    "1479 cam balkonlu köşe",
    3.26,
    [2.96, 3.03, 3.06, 3.05, 3.04, 3.09, 3.11],
    [2.62, 4.21, 2.8],
    1.42,
    "beyaz basamak 25/9 cm",
    "Kırılan beyaz balkon ucu, mavi cam ve metal korkuluk dönüşümü, siyah çelik kafeterya.",
).view(2, -183, 16.7, -161.8, -139.3).view(3, -177, 15.4, -217, -184.8)
f(
    "K04Y",
    "1479 sol dönüş",
    3.26,
    [2.96, 3.03, 3.06, 3.05, 3.04, 3.09, 3.11],
    [3.5, 3.06, 3.65, 3.19, 3.29],
    0.34,
    "köşe taşı 17 cm",
    "Dar, gölgeli dönüş. Dış üniteler ve zemin girişleri.",
).view(3, -267, 2.1, -184.8, -180.5)
f(
    "K06Y",
    "1479 sağ dönüş",
    3.89,
    [3.05, 3.07, 3.09, 3.18, 3.07, 3.15, 3.11],
    [3.82, 3.57, 3.55, 3.92, 3.62],
    0.17,
    "taş başlık 16 cm",
    "Kaba bej sıva, yatay küçük açıklıklar, kablo, kenarda havalandırma çıkışları.",
).view(3, -87, 4.57, -169.7, -161).view(2, -93, 27.8, -130, -124)
f(
    "K06",
    "Kahverengi kepenkli köşe",
    3.89,
    [3.05, 3.07, 3.09, 3.18, 3.07, 3.15, 3.11],
    [1.64, 4.34, 3.87, 2.48],
    1.32,
    "kat alnı 32/7 cm",
    "Koyu gri kaide, altta düşey çubuk, kahve ve tarçın storlar. Üçüncü kat mavi kapama, bir üstü beyaz lamel.",
).view(3, -177, 15.4, -161, -130).view(2, -183, 16.7, -124, -115)
f(
    "K07",
    "Kutu balkonlar",
    3.76,
    [3.13, 3.11, 3.15, 3.1, 3.05, 3.1, 3.08],
    [2.0, 3.55, 1.3, 4.96],
    1.19,
    "yüksek beyaz parapet 75 cm",
    "Beyaz kübik çıkmalar, önde küçük yuvarlak amblem yerine düz disk, cam kafe perdesi ve ahşap bank.",
).view(3, -177, 15.4, -130, -116.2).view(2, -183, 16.7, -115, -110.5)
f(
    "K08",
    "Gümüş kapama",
    3.55,
    [3.08] * 6 + [3.15],
    [2.37, 4.2, 4.1],
    0.96,
    "gri şerit 21 cm",
    "Solda klima kolonu, büyük cam dizisi, üstte hardal renkli kapalı stor ve ince çatı katı.",
).view(3, -177, 15.4, -116.2, -108.5).view(2, -183, 16.7, -110.5, -107)
f(
    "K09a",
    "Demir balkon dizisi",
    3.56,
    [3.08] * 7,
    [2.13, 3.7, 2.76],
    1.16,
    "çift damlalık 18/6 cm",
    "Dar açık balkonlar, koyu demir ve açık parapet. Teras çatısı koyu.",
).view(3, -177, 15.4, -108.5, -104.9).view(2, -183, 16.7, -107, -105)
f(
    "K09b",
    "Kırıklı balkon",
    3.44,
    [3.14] * 7,
    [2.81, 3.25, 3.14],
    1.21,
    "alın 22 cm ve ince fitil",
    "Sarımsı storlar, parapet yüzlerinde kırılma ve koyu doğrama.",
).view(3, -177, 15.4, -104.9, -102).view(2, -183, 16.7, -105, -103.7)
f(
    "K10",
    "1469 sol kepenkli köşe",
    3.48,
    [3.18, 3.07, 3.09, 3.09, 3.08, 3.12, 3.16],
    [3.65, 3.04, 2.56, 3.92],
    1.28,
    "beyaz dışa dönen profil 26/9 cm",
    "Bordo kepenk, dar yatay demirler ve altta mavi metal teras.",
).view(4, -179, 16.4, -225, -194.2).view(3, -177, 15.4, -102, -99)
f(
    "K11Y",
    "1469 sağ sokak duvarı",
    3.16,
    [3.06] * 7,
    [4.25, 2.8, 3.12, 3.82, 3.95],
    0.24,
    "yan söve 12 cm",
    "Küçük kare pencere, klima dirseği ve altta afişli pilonlar.",
).view(4, -89, 6.72, -168.6, -156.5)
f(
    "K11",
    "1469 cam balkon ve beyaz tabela",
    3.16,
    [3.06, 3.0, 3.14, 3.12, 3.05, 3.12, 3.18],
    [4.06, 3.19, 4.11],
    1.02,
    "beyaz çift bant 24/8 cm",
    "Uzun beyaz zemin levhası, mavi genel yazı. Bordo kapalı stor, beyaz korkuluk ve camlar ayrı katlarda.",
).view(4, -179, 16.4, -156.5, -129)
f(
    "K12",
    "Yeşil benekli parapet",
    3.26,
    [3.04] * 7,
    [3.52, 3.6, 2.91],
    1.21,
    "yeşil gri parapet 72 cm",
    "Yeşilimsi çıkmalar ve geride koyu kapamalar. Üstte geniş cam.",
).view(4, -179, 16.4, -129, -117)
f(
    "K13",
    "Somon panjur sırası",
    3.28,
    [3.1] * 7,
    [3.56, 3.88, 3.76, 3.4],
    0.62,
    "düz beyaz bant 27 cm",
    "Somon renkli kapalı bölmeler, yer yer bant cam ve koyu kafeterya.",
).view(4, -179, 16.4, -117, -108.5)
f(
    "K14",
    "Kademeli köşe ve mavi cam",
    3.53,
    [3.09] * 7,
    [3.32, 2.78, 3.56, 3.24],
    1.11,
    "üst saçak 38 cm",
    "Çıkmalı köşe balkonları ve mavi yansıma. Enver Dündar yönünde beyaz teras.",
).view(4, -179, 16.4, -108.5, -104).view(5, -179, 16.4, -224, -201)
f(
    "K15a",
    "Hardal stor ve koyu kafe",
    3.14,
    [3.13, 3.06, 3.11, 3.06, 3.09, 3.13, 3.1],
    [3.56, 2.27, 3.5],
    1.25,
    "sıvalı parapet 84 cm",
    "Hardal stor, beyaz yatay borular, düz parapet, önde antrasit kutu terasın gergileri ve vinil perdesi.",
).view(5, -179, 16.4, -177, -148)
f(
    "K15b",
    "Dar tuğla rengi kapama",
    3.28,
    [3.06, 3.09, 3.1, 3.14, 3.08, 3.11, 3.04],
    [1.45, 2.84, 3.42],
    1.12,
    "beyaz 22 cm sınır",
    "Kiremit renkli iki bölmeli kepenk, çıkma dönüşünde metal çubuk, klima ve aşağıda teras.",
).view(5, -179, 16.4, -148, -131)
f(
    "K15c",
    "Beyaz parmaklık",
    3.3,
    [3.07] * 7,
    [3.15, 3.38, 2.85],
    1.16,
    "ince beyaz alın 21 cm",
    "İkili açık beyaz balkonlar, güneşlik, kayar cam ve açık renk alt duvar.",
).view(5, -179, 16.4, -131, -118)
f(
    "K16a",
    "Koyu metal balkonlar",
    3.35,
    [3.08] * 7,
    [3.02, 2.61, 3.17],
    1.22,
    "sıva bandı 18 cm",
    "Beyaz köşe çıkması ve siyah korkuluk, yatay koyu teras.",
).view(5, -179, 16.4, -118, -111.7)
f(
    "K16b",
    "Açık kahve storlar",
    3.42,
    [3.13] * 7,
    [3.8, 3.91],
    1.07,
    "gri kat silmesi 24 cm",
    "Açık sarı stor ve ince metal aks, kafe arkasında kalan vitrin.",
).view(5, -179, 16.4, -111.7, -108.1)
f(
    "K16c",
    "Koyu kaideli kule",
    3.57,
    [3.13] * 7,
    [3.26, 3.15, 3.6],
    1.03,
    "alın 23 cm",
    "Çıkmalı beyaz hatlar ve koyu kaide. Köşeden sonra 11,42 ve 13,89 m devam eden altı ve yedi katlı iki dönüş aynı ağda. Alan hesabı ana cephe düzlemiyle sınırlı.",
).view(5, -179, 16.4, -108.1, -104.9)

# 260 ve 250. Sarı terasın ve siyah örtünün iki ayrı bakışı.
f(
    "S01",
    "Taş söveli eski yapı",
    4.8,
    [4.65],
    [2.47, 3.18, 2.55],
    0.52,
    "taş konsol ve diş 34/14 cm",
    "Krem sıva, kahverengi yatay bant, beyaz söve, ortada taş balkon, sol tarafta bakım iskelesi ve önde metal kabin.",
).view(6, -184, 15.2, -246, -229).view(7, -222, 23.4, -269, -258)
f(
    "S02",
    "Siyah şantiye örtüsü",
    5.85,
    [4.86],
    [3.8, 4.4, 4.18, 3.81],
    0.24,
    "üstte çift geçici boru 112 cm",
    "Lacivert alt paneller, siyah üst file, iskele ve ay yıldızlı kırmızı kumaş. Gerideki yapının içi görünmüyor.",
).view(6, -184, 15.2, -229, -175.8).view(7, -219, 24.12, -258, -251.8)
f(
    "S12",
    "Örtünün üzerindeki kule",
    4.49,
    [3.19] * 17,
    [3.86, 3.25, 3.3, 3.3, 2.21],
    1.18,
    "çift pahlı beyaz taç 166 cm",
    "Örtü üstünde cam parapetli dört açık kat, üzerinde pahlı cam şerit, beyaz yan duvarlar ve kesintisiz taç. Örtülü alt katlar yalnız kot hesabında var.",
).view(6, -184, 70.1, -208.3, -197.0)
f(
    "S03Y",
    "148 sokak dönüşü",
    3.42,
    [3.04] * 7,
    [
        3.22,
        3.61,
        3.38,
        3.81,
        3.25,
        3.67,
        3.62,
        3.06,
        3.14,
        3.15,
        3.12,
        3.98,
        3.84,
        3.96,
        3.44,
        3.97,
        3.75,
        3.63,
        3.24,
    ],
    0.97,
    "kırıklı dönüş ve beyaz saçak 31 cm",
    "Köşeden içeri beş parça, sırasıyla 7, 7, 6, 7 ve 5 üst kat. Beyaz sıva, kombine cam ve demir balkonlar, sarı dükkan alınları ve dar vitrinler. Köşeye en yakın beş aks dizinin sağ ucunda.",
).view(6, -87, 5.94, -172.8, -153.9)
f(
    "S03",
    "Sarı tenteli köşe",
    3.4,
    [3.04, 3.11, 3.12, 3.12, 3.04, 3.08, 3.15],
    [1.77, 4.75, 4.54],
    1.38,
    "beyaz ince parapet 25/11 cm",
    "Köşe dönen beyaz çubuklar, koyu kahve üst storlar, sarı eğimli tente, önde açık tabla ve siyah banklar.",
).view(6, -171, 14.45, -153.9, -129).view(7, -181, 17.8, -251.3, -244.8)
f(
    "S04",
    "Bordo köşe cumbaları",
    3.44,
    [3.12] * 7,
    [1.69, 3.1, 3.21],
    1.17,
    "beyaz pervaz 21 cm",
    "Kırmızı kahve panjurlar, bakır renkli ahşap cam bölmesi, üçlü klima hattı.",
).view(6, -171, 14.45, -129, -116).view(7, -175, 13.15, -244.8, -237)
f(
    "S05",
    "Dar camlı apartman",
    3.61,
    [3.08] * 7,
    [2.46, 2.6, 2.84],
    0.66,
    "ince gri sac 17 cm",
    "Kesintisiz beyaz düşey kayıtlar. Mavi yansımalı cam ve sarımsı stor.",
).view(6, -171, 14.45, -116, -110).view(7, -173, 13.02, -237, -226)
f(
    "S06",
    "Basamaklı açık balkon",
    3.6,
    [3.1] * 7,
    [2.5, 3.6, 2.41],
    1.43,
    "beyaz dönen alın 31 cm",
    "Geri çekilen orta bölüm, uçlarda beyaz konsol balkon ve alt katta tabela.",
).view(6, -171, 14.45, -110, -105).view(7, -166, 14.1, -226, -217.5)
f(
    "S07",
    "Müzenin beyaz komşusu",
    3.47,
    [3.11, 3.09, 3.15, 3.1, 3.14, 3.11, 3.08],
    [1.76, 5.36, 1.93],
    1.39,
    "geniş parapet 81 cm",
    "Orta balkonda tek yatay krom boru, yan dar pencereler ve önde kemerli krem kafe örtüsü.",
).view(6, -171, 14.45, -105, -101.1).view(7, -166, 14.1, -217.5, -191.7)
f(
    "MU",
    "Atatürk Müzesi",
    6.04,
    [5.43],
    [3.15, 2.5, 2.24, 2.62, 2.23, 2.53, 3.24],
    0.93,
    "çift tablalı, kabartma rozetli 32/16/7 cm",
    "Altta altı mavi gri kepenk, kemerli koyu kapı ve kaide menfezleri. Üstte dört üçgen alınlık, iki niş, üç göz ahşap cumba ve kıvrımlı demir.",
).view(7, -165, 12.75, -191.7, -125.2).view(6, -171, 14.45, -101.1, -94.3)
f(
    "S08",
    "Pembe duvar ve storlu çıkma",
    3.64,
    [3.08, 3.14, 3.06, 3.1, 3.12, 3.04, 3.12],
    [2.26, 3.55, 3.62],
    1.2,
    "beyaz yatay hat 26 cm",
    "Pembe kör yanak, kırmızı kapalı çıkmalar, köşede açık korkuluk. Geniş gri vitrin ve kırmızı tabela.",
).view(7, -165, 12.75, -125.2, -110, 0.795).view(6, -171, 14.45, -94.3, -92)
f(
    "S09",
    "Koyu zeminli ince balkon",
    3.67,
    [3.07] * 7,
    [2.32, 3.1, 3.1],
    1.14,
    "taş parapet 28 cm",
    "Krem kenarlar, siyah gri kapama, kahve storlar ve zemin üstünde koyu tabela.",
).view(7, -165, 12.75, -110, -102, 0.786)
f(
    "S10",
    "Sarı krem balkonlar",
    3.59,
    [3.04] * 7,
    [2.3, 3.69, 3.45],
    1.18,
    "krem bant 21 cm",
    "Cam kapama ve açık balkonlar, altta siyah çevrili kafe, sağda sokak aralığı.",
).view(7, -165, 12.75, -102, -96.2, 0.763)
f(
    "S11",
    "Sokak ötesi köşe",
    3.45,
    [3.18] * 7,
    [3.25, 3.51, 3.88, 3.76],
    0.64,
    "düz taş saçak 29 cm",
    "Krem köşe pencere dizileri, dilimli gri parapetler ve teras gerisi.",
).view(7, -165, 12.75, -94, -88.7, 0.625)

# Meydan, iki tarihte ve farklı yönlerde görünen aynı yapılar.
f(
    "C01",
    "Yatay şeritli iş hanı",
    4.11,
    [3.3] * 9,
    [3.67] * 11,
    0.18,
    "üstte çıkıntılı 45 cm bant",
    "Krem ve şeftali tonlarında dokuz bant pencere, ince düşey kayıt, alt reklam şeritleri ve ağaçlı zemin.",
).view(8, 92, 59.1, 61.4, 98.6).view(9, 82, 80, 92.5, 124.6)
f(
    "C02",
    "Meydan köşesi",
    4.03,
    [3.26] * 8,
    [3.24] * 7,
    0.74,
    "dönen üst tabla 34/17 cm",
    "Geri çekilen krem kanat, 4,21 m yatay pahlı dönüş, sarı kahve ve turuncu storlu pencere bantları.",
).view(8, 124, 58.6, 113.7, 140).view(9, 146, 72, 130.5, 150.3, 0.629)
f(
    "C03",
    "Somon meydan bloğu",
    4.02,
    [3.28] * 8,
    [3.0, 3.6, 3.5, 3.57, 3.5, 3.62, 3.2, 3.72, 3.6],
    0.94,
    "kat bandı 35 cm",
    "Kare açık ve kapalı balkonlar, somon panolar, beyaz düşey ayırıcılar ve geri çekilen çatı.",
).view(8, 127, 58.6, 140, 161.7).view(9, 140, 73.8, 150.3, 165.7, 0.613)
f(
    "C04",
    "Yatay camlı otel",
    5.41,
    [3.48] * 7,
    [2.9] * 13,
    0.61,
    "gölge çizgili düz 72 cm",
    "Soluk gri yeşil cam, kesintisiz yatay kayıtlar ve parapetin sağ ucunda yükseltilmiş otel tabelası. Alt katlar koyu ağaçların arkasında.",
).view(8, 189, 65.477, 172.8, 194.8, 0.681).view(9, 198, 103, 173, 192.4, 0.634)
f(
    "C05",
    "Uzak kesik kule",
    6.56,
    [3.28] * 29,
    [3.4] * 8,
    0.32,
    "üstte üç katlı geri çekilme",
    "İnce yatay kat çizgileri ve açık üst taç. Altı ağaçların gerisinde.",
).view(8, 202, 82, 201, 205.1, 0.269).view(9, 201, 84, 197.5, 202.1, 0.196)
f(
    "C06",
    "Beyaz kırık köşe",
    4.29,
    [3.08] * 10,
    [2.12, 3.2, 3.67, 3.1, 2.18],
    1.08,
    "koyu saçak 32/12 cm",
    "Pahlı beyaz katlar, koyu pencere kuşakları, yan duvarda küçük delikler ve koyu çatı odası.",
).view(8, 220, 83, 216.5, 226.2).view(9, 208, 90, 206.5, 215.6, 0.646)
f(
    "C07",
    "Turkuaz otel ön cephe",
    4.45,
    [3.48] * 10,
    [3.49] * 5,
    0.24,
    "çift krem kaş 46/22 cm",
    "İnce füme derzli cam kabuk, tekil koyu kanatlar ve beyaz üstte genel otel yazısı.",
).view(8, 265, 75.5, 235, 244.4).view(9, 257, 89, 215.6, 220.2, 0.72)
f(
    "C07Y",
    "Turkuaz otel sağ kanat",
    4.45,
    [3.48] * 10,
    [3.58] * 9,
    0.17,
    "iki açık üst bant 42 cm",
    "Dönen cam kuşakları, perspektifte sıklaşan kayıtlar ve yatay koyu çizgiler.",
).view(8, 180, 34.6, 244.4, 253.5).view(9, 183, 87, 220.2, 223.1, 0.676)
f(
    "C08",
    "Beyaz düşey ofis",
    4.49,
    [3.48] * 9,
    [3.31] * 12,
    0.39,
    "geniş beyaz üst kuşak 94 cm",
    "On iki tam boy koyu dikey açıklık, her birinde üç cam. Düz açık kenar, altta kolonlar ve çatıda cihazlar.",
).view(8, 274, 91, 262, 286.7).view(9, 266, 72, 223.1, 250)
f(
    "C09",
    "Sarı rıhtım yapısı",
    4.07,
    [4.4],
    [2.92] * 8,
    0.42,
    "kiremit saçak 46/20 cm",
    "İki sıra dar kemerli açıklık ve kiremit çatı. Sağda rıhtım boyunca alçalan saçak.",
).view(8, 289, 81, 289, 301).view(9, 295, 112, 250, 257, 0.77)
f(
    "C10",
    "İskele ucu",
    1.39,
    [3.42],
    [3.24] * 7,
    0.51,
    "kırma çatı 53 cm",
    "1,39 m taban, üstte sarı duvar ve karanlık pencereler. Çatı feneri 5,36 m çaplı, kubbe ve uç ile saçaktan 4,49 m yukarıda.",
).view(8, 316, 113, 311, 319).view(9, 272, 115, 270, 279)

# Pasaport, deniz tarafında görülen duvarlar.
f(
    "P01",
    "İnce kırmızı düşey",
    4.89,
    [3.36] * 7,
    [2.15, 3.87, 2.61],
    0.61,
    "düz beyaz saçak 42 cm",
    "Kırmızı kenar, mavi cam ve dar beyaz parapetler. Önünde kemerli tente.",
).view(10, 164, 14.3, 96, 101.4)
f(
    "P02",
    "Gri balkonlu iş hanı",
    4.76,
    [3.3] * 7,
    [3.35, 4.02, 3.18, 3.07],
    1.04,
    "gri konsol 23 cm",
    "Metalik korkuluk, uzun kayıt ve iki renkli levha. Aşağıda terasların devamı.",
).view(10, 164, 14.3, 101.4, 112.1)
f(
    "P03",
    "Koyu ofis ve kırmızı panjur",
    5.46,
    [3.37] * 7,
    [3.53, 3.19, 3.47],
    0.85,
    "siyah bant 36 cm",
    "İçe dönük kırmızı yatay yüzler ve koyu camlar. Alt kısımda bordo açılır tente.",
).view(10, 164, 14.3, 112.1, 126)
f(
    "P04",
    "Düşey lacivert cam",
    5.38,
    [3.36] * 7,
    [1.57, 3.67, 1.34],
    0.48,
    "beyaz çerçeve 34 cm",
    "Ortada parlak mavi tek yüksek cam boşluğu. İnce yatay şeritler, giriş üstü siyah alın.",
).view(10, 164, 14.3, 126, 143)
f(
    "P05",
    "Geniş beyaz ticaret cephesi",
    6.63,
    [3.16, 3.21, 3.27, 3.24, 3.18, 3.21],
    [1.61, 4.08, 4.27, 4.17, 1.46],
    0.88,
    "beyaz kalın kat bandı 118 cm",
    "Girişe doğru eğilen çift yükseklikte füme cam, dışarı taşan beyaz yatay bıçaklar ve kısa bayraklar. Üstte yuvarlak çerçeve.",
).view(10, 164, 14.3, 143, 194)
f(
    "P06",
    "Çift klima kolonlu cephe",
    5.64,
    [3.22] * 7,
    [3.98, 1.01, 4.13],
    1.02,
    "açık beton kaş 38 cm",
    "İki tarafta beyaz çıkma, ortada çift klima dizisi. Kahverengi metal vitrin ve bej yarım silindir kafe örtüsü.",
).view(10, 164, 14.3, 194, 216.6, 1.02)
f(
    "P07",
    "Kaba taş duvar ve iskele",
    3.39,
    [3.22] * 3,
    [2.66, 3.04, 2.9, 3.18],
    0.81,
    "geçici boru hattı 103 cm",
    "Açıkta moloz taş duvar, tuğla bitiş, boşluklar ve siyah ağ taşıyan metal iskele. Altı afişli set. P06’dan devam eden krem kemerli örtü sol aksın önünde biter.",
).view(10, 164, 14.3, 216.6, 232.2)
f(
    "P08",
    "Çıplak alın ve gri ofis",
    4.13,
    [3.24] * 7,
    [2.41, 4.82, 4.67, 3.83],
    0.74,
    "koyu gölge hattı 27 cm",
    "Solunda yüksek sağır sıva, mavi düşey kayıt ve yatay ofis bantları. Alt katta bordoya çalan kuşak.",
).view(10, 164, 14.3, 232.2, 242.7)
f(
    "P09",
    "Krem taş rıhtım köşesi",
    4.33,
    [4.18, 3.91],
    [3.75, 3.96, 2.63, 2.37],
    0.21,
    "profili dönen saçak 44/15 cm",
    "Krem taş revak, iki yüksek düşey açıklık ve sağda dar gözler. Üstte yuvarlak alın ve dikmeler, geride vinç.",
).view(10, 208, 60.1, 242.7, 247.6, 1.21)

f(
    "KIS",
    "İki saçaklı vapur iskelesi",
    4.48,
    [2.26],
    [3.04, 3.44, 3.45, 3.49, 3.04],
    2.08,
    "çift kiremit örtü ve beyaz 18 cm oluk",
    "Uzak iskele. Koyu kapı, bayrak, iki kademeli geniş saçak. Dördüncü açı çapraz, beşinci açı girişi gösteriyor.",
).view(5, 0, 64, -3.41, 8.6).view(4, -32, 81, -52.8, -41.4, 0.77).view(3, -25, 114, -55.7, -49.2, 0.86)
