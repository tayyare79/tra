// TRA geri bildirim API'si (Cloudflare Worker + D1, ücretsiz plan).
// Oyun dosyaları doğrudan statik varlık katmanından sunulur; bu kod yalnız /api/* isteklerinde çalışır
// (wrangler: assets.run_worker_first = ["/api/*"]).
//
// POST /api/geri-bildirim            oyundaki formdan gelen mesajı kaydeder (aynı köken, hız sınırı, bal küpü)
// GET  /api/geri-bildirim/bekleyen   GitHub'a aktarılmayı bekleyenler (yalnız SENKRON_ANAHTARI ile)
// POST /api/geri-bildirim/isaretle   GitHub kaydı açılanı işaretler (yalnız SENKRON_ANAHTARI ile)
//
// Kişisel veri: ham IP saklanmaz; IP, gizli tuz ve günle karılıp kısaltılmış özet olarak yalnız hız sınırı için
// tutulur. Metindeki e-posta, telefon ve bağlantılar maskelenir. Kayıtlar 90 günden sonra silinir.

const TURLER = new Set(['hata', 'oneri', 'diger']);
const BASLIK = {
  'Content-Type': 'application/json; charset=utf-8',
  'Cache-Control': 'no-store',
  'X-Content-Type-Options': 'nosniff',
  'Cross-Origin-Resource-Policy': 'same-origin',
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

async function ozet(metin) {
  const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(metin));
  return [...new Uint8Array(b)].slice(0, 12).map(x => x.toString(16).padStart(2, '0')).join('');
}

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
  const ham = await istek.text();
  if (ham.length > 4000) return json({ hata: 'boyut' }, 413);
  let v;
  try { v = JSON.parse(ham); } catch { return json({ hata: 'json' }, 400); }
  if (!v || typeof v !== 'object') return json({ hata: 'json' }, 400);
  // Bal küpü dolu ya da form 2 saniyeden kısa sürede gönderildiyse sessizce kabul edip kaydetme.
  if (v.website || !(Number(v._t) >= 2000)) return json({ tamam: true }, 201);

  const tur = TURLER.has(v.tur) ? v.tur : 'diger';
  const metin = maskele(temizle(v.metin, 1000));
  if (metin.length < 5) return json({ hata: 'kisa' }, 400);
  const surum = temizle(v.surum, 20).replace(/[^0-9A-Za-z.-]/g, '');
  const tarayici = temizle(v.tarayici, 80).replace(/[<>@`]/g, '');
  const ekran = temizle(v.ekran, 20).replace(/[^0-9x]/g, '');

  const gun = new Date().toISOString().slice(0, 10);
  const ipOzet = await ozet((env.IP_TUZU || '') + '|' + gun + '|' + (istek.headers.get('CF-Connecting-IP') || ''));
  const sayac = await env.DB.prepare(
    "SELECT (SELECT COUNT(*) FROM geri_bildirim WHERE ip_ozet = ?1 AND olusturma > datetime('now','-1 hour')) AS saat," +
    " (SELECT COUNT(*) FROM geri_bildirim WHERE olusturma > datetime('now','-1 day')) AS gun"
  ).bind(ipOzet).first();
  if (sayac.saat >= 5) return json({ hata: 'sik' }, 429);
  if (sayac.gun >= Number(env.GUNLUK_TAVAN || 300)) return json({ hata: 'tavan' }, 429);

  await env.DB.prepare(
    "INSERT INTO geri_bildirim (olusturma, tur, metin, surum, tarayici, ekran, ip_ozet, durum)" +
    " VALUES (datetime('now'), ?1, ?2, ?3, ?4, ?5, ?6, 'bekliyor')"
  ).bind(tur, metin, surum, tarayici, ekran, ipOzet).run();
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
  let v;
  try { v = await istek.json(); } catch { return json({ hata: 'json' }, 400); }
  const kimlik = Number(v?.id), adres = String(v?.issue_url || '');
  if (!Number.isInteger(kimlik) || !/^https:\/\/github\.com\/[A-Za-z0-9-]+\/[A-Za-z0-9._-]+\/issues\/\d+$/.test(adres))
    return json({ hata: 'girdi' }, 400);
  await env.DB.batch([
    env.DB.prepare("UPDATE geri_bildirim SET durum = 'github', issue_url = ?2 WHERE id = ?1").bind(kimlik, adres),
    env.DB.prepare("DELETE FROM geri_bildirim WHERE olusturma < datetime('now','-90 day')"),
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
