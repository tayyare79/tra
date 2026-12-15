# Geri bildirim altyapısı

Oyunun tarayıcı sürümündeki **Geri bildirim** formu (menüde ve oyun sırasında sol altta, kısayol `G`) mesajları
ücretsiz Cloudflare katmanında toplar ve GitHub'a issue olarak aktarır.

```
Oyuncu formu  ->  Cloudflare Worker (/api/geri-bildirim)  ->  D1 veritabanı
                                                               |
GitHub Action (15 dk'da bir, .github/workflows/geri-bildirim.yml)  ->  "geri-bildirim" etiketli issue
```

- `worker.js`: API. Oyun dosyalarını statik varlık katmanı sunar; Worker yalnız `/api/*` isteklerinde çalışır.
- `schema.sql`: D1 tablosu.
- `wrangler.example.jsonc`: örnek ayar.

## Güvenlik ve kişisel veri

- Yalnız oyunun kendi adresinden gelen istekler kabul edilir (`IZINLI_KOKENLER`).
- Hız sınırı: aynı bağlantıdan saatte 5 mesaj, toplamda günde 300 mesaj (`GUNLUK_TAVAN`).
- Bot koruması: gizli bal küpü alanı ve 2 saniyeden kısa gönderimlerin sessizce reddi.
- Ham IP saklanmaz. Hız sınırı için IP, gizli tuz ve günle karılıp kısaltılmış bir özet olarak tutulur.
- Metindeki e-posta, telefon ve bağlantılar maskelenir. Kayıtlar 90 gün sonra silinir.
- Listeleme ve işaretleme uçları yalnız `SENKRON_ANAHTARI` ile çalışır. Anahtar GitHub'da
  `TRA_GERI_BILDIRIM_ANAHTARI` gizli değişkeni olarak durur. İkisi de depoya yazılmaz.

## Kendi hesabında kurulum

```sh
npx wrangler d1 create tra-geri-bildirim            # çıkan database_id'yi ayara yaz
npx wrangler d1 execute tra-geri-bildirim --remote --file=schema.sql -c wrangler.jsonc
npx wrangler secret put IP_TUZU -c wrangler.jsonc
npx wrangler secret put SENKRON_ANAHTARI -c wrangler.jsonc
npx wrangler deploy -c wrangler.jsonc
gh secret set TRA_GERI_BILDIRIM_ANAHTARI -R <hesap>/<depo>   # SENKRON_ANAHTARI ile aynı değer
```

Hepsi Cloudflare Workers ve D1'in ücretsiz planında, GitHub Actions'ın açık depolar için ücretsiz dakikalarında çalışır.
