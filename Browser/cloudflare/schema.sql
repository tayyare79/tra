-- TRA geri bildirim tablosu (Cloudflare D1). Kurulum:
-- npx wrangler d1 execute tra-geri-bildirim --remote --file=Browser/cloudflare/schema.sql -c <wrangler ayarı>
CREATE TABLE IF NOT EXISTS geri_bildirim (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  olusturma TEXT NOT NULL,
  tur TEXT NOT NULL,
  metin TEXT NOT NULL,
  surum TEXT,
  tarayici TEXT,
  ekran TEXT,
  ip_ozet TEXT NOT NULL,
  durum TEXT NOT NULL DEFAULT 'bekliyor',
  issue_url TEXT
);
CREATE INDEX IF NOT EXISTS gb_durum ON geri_bildirim (durum, id);
CREATE INDEX IF NOT EXISTS gb_ip ON geri_bildirim (ip_ozet, olusturma);
CREATE INDEX IF NOT EXISTS gb_zaman ON geri_bildirim (olusturma);
