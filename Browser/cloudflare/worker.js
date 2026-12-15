// TRA geri bildirim API'si (Cloudflare Worker + D1, ücretsiz plan).
// Oyun dosyaları doğrudan statik varlık katmanından sunulur; bu kod yalnız /api/* isteklerinde çalışır
// (wrangler: assets.run_worker_first = ["/api/*"]).
//
// POST /api/geri-bildirim            oyundaki formdan gelen mesajı kaydeder (aynı köken, hız sınırı, bal küpü)
// GET  /api/geri-bildirim/bekleyen   GitHub'a aktarılmayı bekleyenler (yalnız SENKRON_ANAHTARI ile)
// POST /api/geri-bildirim/isaretle   GitHub kaydı açılanı işaretler (yalnız SENKRON_ANAHTARI ile)
//
// Kişisel veri: ham IP saklanmaz; IP (IPv6'da /64 bloğu), gizli IP_TUZU anahtarıyla HMAC'lenip günle karılır ve
// kısaltılmış özet olarak yalnız hız sınırı için tutulur. Metindeki e-posta, telefon ve bağlantılar maskelenir.
// Kayıtlar 90 günden sonra silinir (her yeni kayıtta ve her aktarımda temizlenir).

const TURLER = new Set(['hata', 'oneri', 'diger']);
const GOVDE_SINIRI = 8000; // bayt; 1000 karakterlik mesaj + alanlar için yeterli
const SAATLIK_IP = 5, GUNLUK_IP = 15;
const BASLIK = {
  'Content-Type': 'application/json; charset=utf-8',
  'Cache-Control': 'no-store',
  'X-Content-Type-Options': 'nosniff',
  'Cross-Origin-Resource-Policy': 'same-origin',
  'Content-Security-Policy': "default-src 'none'; frame-ancestors 'none'",
  'X-Frame-Options': 'DENY',
  'Referrer-Policy': 'no-referrer',
};
const json = (veri, durum = 200) => new Response(JSON.stringify(veri), { status: durum, headers: BASLIK });

const izinliKokenler = env => new Set(String(env.IZINLI_KOKENLER || '').split(',').map(s => s.trim()).filter(Boolean));

function temizle(deger, sinir) {
  return String(deger ?? '').replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F]/g, '').trim().slice(0, sinir);
}

function maskele(metin) {
  return metin
    .replace(/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g, '[e-posta]')
    .replace(/https?:\/\/\S+|www\.\S+/gi, '[bağlantı]')
    .replace(/\+?\d[\d\s().-]{8,}\d/g, '[numara]');
}

// Gövdeyi en fazla GOVDE_SINIRI bayta kadar okur; aşılırsa okumayı keser ve null döner.
async function govdeOku(istek) {
  if (Number(istek.headers.get('Content-Length') || 0) > GOVDE_SINIRI) return null;
  if (!istek.body) return '';
  const okuyucu = istek.body.getReader();
  const parcalar = [];
  let toplam = 0;
  for (;;) {
    const { done, value } = await okuyucu.read();
    if (done) break;
    toplam += value.byteLength;
    if (toplam > GOVDE_SINIRI) { try { await okuyucu.cancel(); } catch {} return null; }
    parcalar.push(value);
  }
  const birlesik = new Uint8Array(toplam);
  let i = 0;
  for (const p of parcalar) { birlesik.set(p, i); i += p.byteLength; }
  return new TextDecoder().decode(birlesik);
}

// IPv6'da kullanıcılar /64 bloğundaki adresleri değiştirerek sınırı aşmasın diye yalnız ilk 64 bit sayılır.
function ipAnahtari(ip) {
  if (!ip.includes(':')) return ip;
  const [bas, son = ''] = ip.split('::');
  const a = bas ? bas.split(':') : [], b = son ? son.split(':') : [];
  const tam = ip.includes('::') ? [...a, ...Array(Math.max(0, 8 - a.length - b.length)).fill('0'), ...b] : a;
  return tam.slice(0, 4).map(x => (parseInt(x, 16) || 0).toString(16)).join(':') + '::/64';
}

async function ozet(anahtar, metin) {
  const k = await crypto.subtle.importKey('raw', new TextEncoder().encode(anahtar), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const b = await crypto.subtle.sign('HMAC', k, new TextEncoder().encode(metin));
  return [...new Uint8Array(b)].slice(0, 12).map(x => x.toString(16).padStart(2, '0')).join('');
}

const ESKIYI_SIL = "DELETE FROM geri_bildirim WHERE olusturma < datetime('now','-90 day')";

function yetkili(istek, env) {
  const beklenen = env.SENKRON_ANAHTARI ? 'Bearer ' + env.SENKRON_ANAHTARI : '';
  const gelen = istek.headers.get('Authorization') || '';
  if (!beklenen || gelen.length !== beklenen.length) return false;
  const a = new TextEncoder().encode(gelen), b = new TextEncoder().encode(beklenen);
  return crypto.subtle.timingSafeEqual ? crypto.subtle.timingSafeEqual(a, b) : gelen === beklenen;
}

async function gonder(istek, env) {
  if (istek.method !== 'POST') return json({ hata: 'yontem' }, 405);
  if (!izinliKokenler(env).has(istek.headers.get('Origin') || '')) return json({ hata: 'koken' }, 403);
  if (!(istek.headers.get('Content-Type') || '').startsWith('application/json')) return json({ hata: 'tip' }, 415);
  // Yanlış yapılandırmada IP özetleri zayıflamasın: tuz yoksa kayıt alma.
  if (!env.IP_TUZU) return json({ hata: 'yapilandirma' }, 503);
  const ham = await govdeOku(istek);
  if (ham === null) return json({ hata: 'boyut' }, 413);
  let v;
  try { v = JSON.parse(ham); } catch { return json({ hata: 'json' }, 400); }
  if (!v || typeof v !== 'object' || Array.isArray(v)) return json({ hata: 'json' }, 400);
  // Bal küpü dolu ya da form 2 saniyeden kısa sürede gönderildiyse sessizce kabul edip kaydetme.
  if (v.website || !(Number(v._t) >= 2000)) return json({ tamam: true }, 201);
  if (typeof v.metin !== 'string') return json({ hata: 'girdi' }, 400);
  for (const alan of ['tur', 'surum', 'tarayici', 'ekran'])
    if (v[alan] != null && typeof v[alan] !== 'string') return json({ hata: 'girdi' }, 400);

  const tur = TURLER.has(v.tur) ? v.tur : 'diger';
  const metin = maskele(temizle(v.metin, 1000));
  if (metin.length < 5) return json({ hata: 'kisa' }, 400);
  const surum = temizle(v.surum, 20).replace(/[^0-9A-Za-z.-]/g, '');
  // Tarayıcı bilgisi yalnız düz metin: bağlantı, markdown ve bahsetme karakterleri çıkarılır.
  const tarayici = temizle(v.tarayici, 120)
    .replace(/https?:\/*\S*|www\.\S*/gi, '')
    .replace(/[^A-Za-z0-9 .,;:_()\/+-]/g, '')
    .replace(/\s+/g, ' ').trim().slice(0, 80);
  const ekran = temizle(v.ekran, 20).replace(/[^0-9x]/g, '');

  const gun = new Date().toISOString().slice(0, 10);
  const ipOzet = await ozet(env.IP_TUZU, gun + '|' + ipAnahtari(istek.headers.get('CF-Connecting-IP') || ''));
  const sayac = await env.DB.prepare(
    "SELECT (SELECT COUNT(*) FROM geri_bildirim WHERE ip_ozet = ?1 AND olusturma > datetime('now','-1 hour')) AS saat," +
    " (SELECT COUNT(*) FROM geri_bildirim WHERE ip_ozet = ?1 AND olusturma > datetime('now','-1 day')) AS ipgun," +
    " (SELECT COUNT(*) FROM geri_bildirim WHERE olusturma > datetime('now','-1 day')) AS gun"
  ).bind(ipOzet).first();
  if (sayac.saat >= SAATLIK_IP || sayac.ipgun >= GUNLUK_IP) return json({ hata: 'sik' }, 429);
  if (sayac.gun >= Number(env.GUNLUK_TAVAN || 300)) return json({ hata: 'tavan' }, 429);

  await env.DB.batch([
    env.DB.prepare(
      "INSERT INTO geri_bildirim (olusturma, tur, metin, surum, tarayici, ekran, ip_ozet, durum)" +
      " VALUES (datetime('now'), ?1, ?2, ?3, ?4, ?5, ?6, 'bekliyor')"
    ).bind(tur, metin, surum, tarayici, ekran, ipOzet),
    env.DB.prepare(ESKIYI_SIL),
  ]);
  return json({ tamam: true }, 201);
}

async function bekleyen(istek, env) {
  if (istek.method !== 'GET') return json({ hata: 'yontem' }, 405);
  if (!yetkili(istek, env)) return json({ hata: 'yetki' }, 401);
  const { results } = await env.DB.prepare(
    "SELECT id, olusturma, tur, metin, surum, tarayici, ekran FROM geri_bildirim WHERE durum = 'bekliyor' ORDER BY id LIMIT 20"
  ).all();
  return json({ kayitlar: results });
}

async function isaretle(istek, env) {
  if (istek.method !== 'POST') return json({ hata: 'yontem' }, 405);
  if (!yetkili(istek, env)) return json({ hata: 'yetki' }, 401);
  const ham = await govdeOku(istek);
  if (ham === null) return json({ hata: 'boyut' }, 413);
  let v;
  try { v = JSON.parse(ham); } catch { return json({ hata: 'json' }, 400); }
  const kimlik = Number(v?.id), adres = String(v?.issue_url || '');
  if (!Number.isInteger(kimlik) || !/^https:\/\/github\.com\/[A-Za-z0-9-]+\/[A-Za-z0-9._-]+\/issues\/\d+$/.test(adres))
    return json({ hata: 'girdi' }, 400);
  await env.DB.batch([
    env.DB.prepare("UPDATE geri_bildirim SET durum = 'github', issue_url = ?2 WHERE id = ?1").bind(kimlik, adres),
    env.DB.prepare(ESKIYI_SIL),
  ]);
  return json({ tamam: true });
}

export default {
  async fetch(istek, env) {
    const yol = new URL(istek.url).pathname;
    try {
      if (yol === '/api/geri-bildirim') return await gonder(istek, env);
      if (yol === '/api/geri-bildirim/bekleyen') return await bekleyen(istek, env);
      if (yol === '/api/geri-bildirim/isaretle') return await isaretle(istek, env);
      if (yol.startsWith('/api/')) return json({ hata: 'yok' }, 404);
      return env.ASSETS.fetch(istek);
    } catch {
      return json({ hata: 'sunucu' }, 500);
    }
  },
};
