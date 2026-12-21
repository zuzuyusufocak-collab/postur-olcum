// Panelden telefonlara bildirim gönderir (Firebase Cloud Messaging, HTTP v1).
// Sadece onaylı panel hesabı (public.yonetici()) kullanabilir.
// Gereken gizli bilgi (Supabase → Edge Functions → Secrets): FCM_HESAP = Firebase hizmet hesabı JSON'u.
const URL_ = Deno.env.get("SUPABASE_URL")!;
// Eski (JWT) ya da yeni (sb_publishable_/sb_secret_) anahtarlar: hangisi varsa
const yeniAnahtar = (ad: string) => { try { const j = JSON.parse(Deno.env.get(ad) || "{}"); return j.default || Object.values(j)[0] || ""; } catch { return ""; } };
const ANON = Deno.env.get("SUPABASE_ANON_KEY") || yeniAnahtar("SUPABASE_PUBLISHABLE_KEYS");
const SERVIS = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") || yeniAnahtar("SUPABASE_SECRET_KEYS");
const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const cevap = (durum: number, govde: unknown) =>
  new Response(JSON.stringify(govde), { status: durum, headers: { ...CORS, "Content-Type": "application/json" } });
const EKRANLAR = ["", "olc", "kayit", "takip"];

// --- Google erişim anahtarı (hizmet hesabıyla imzalı JWT → OAuth token) ---
const b64url = (b: ArrayBuffer | Uint8Array | string) => {
  const s = typeof b === "string" ? b : String.fromCharCode(...new Uint8Array(b instanceof Uint8Array ? b : new Uint8Array(b)));
  return btoa(s).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
};
async function googleAnahtar(h: { client_email: string; private_key: string }) {
  const pem = h.private_key.replace(/-----[^-]+-----/g, "").replace(/\s+/g, "");
  const der = Uint8Array.from(atob(pem), (c) => c.charCodeAt(0));
  const key = await crypto.subtle.importKey("pkcs8", der, { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" }, false, ["sign"]);
  const simdi = Math.floor(Date.now() / 1000);
  const govde = b64url(JSON.stringify({ alg: "RS256", typ: "JWT" })) + "." + b64url(JSON.stringify({
    iss: h.client_email, scope: "https://www.googleapis.com/auth/firebase.messaging",
    aud: "https://oauth2.googleapis.com/token", iat: simdi, exp: simdi + 3600,
  }));
  const imza = await crypto.subtle.sign("RSASSA-PKCS1-v1_5", key, new TextEncoder().encode(govde));
  const r = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({ grant_type: "urn:ietf:params:oauth:grant-type:jwt-bearer", assertion: govde + "." + b64url(imza) }),
  });
  if (!r.ok) throw new Error("Google anahtarı alınamadı (" + r.status + ")");
  return (await r.json()).access_token as string;
}

const db = (yol: string, secenek: RequestInit = {}) =>
  fetch(URL_ + "/rest/v1/" + yol, { ...secenek, headers: { apikey: SERVIS, ...(SERVIS.startsWith("eyJ") ? { Authorization: "Bearer " + SERVIS } : {}), "Content-Type": "application/json", ...(secenek.headers || {}) } });

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  if (req.method !== "POST") return cevap(405, { hata: "Sadece POST" });

  // 1) Gönderen panel yöneticisi mi?
  const yetki = req.headers.get("Authorization") || "";
  const y = await fetch(URL_ + "/rest/v1/rpc/yonetici", { method: "POST", headers: { apikey: ANON, Authorization: yetki, "Content-Type": "application/json" }, body: "{}" });
  if (!y.ok || (await y.json()) !== true) return cevap(403, { hata: "Yetkisiz" });

  // 2) Bildirimin içeriği
  let g: { baslik?: string; metin?: string; ekran?: string };
  try { g = await req.json(); } catch { return cevap(400, { hata: "Geçersiz istek" }); }
  const baslik = String(g.baslik || "").trim().slice(0, 80), metin = String(g.metin || "").trim().slice(0, 300);
  const ekran = EKRANLAR.includes(String(g.ekran || "")) ? String(g.ekran || "") : "";
  if (!baslik || !metin) return cevap(400, { hata: "Başlık ve metin gerekli" });

  // 3) Firebase hizmet hesabı
  let hesap;
  try { hesap = JSON.parse(Deno.env.get("FCM_HESAP") || ""); } catch { /* boş */ }
  if (!hesap?.client_email || !hesap?.private_key || !hesap?.project_id) return cevap(500, { hata: "FCM_HESAP gizli bilgisi eksik ya da hatalı" });

  // 4) Kayıtlı telefonlar
  const r = await db("bildirim_cihazlar?select=cihaz,token");
  if (!r.ok) return cevap(500, { hata: "Telefon listesi okunamadı" });
  const cihazlar: { cihaz: string; token: string }[] = await r.json();
  if (!cihazlar.length) return cevap(200, { gonderilen: 0, basarisiz: 0, silinen: 0, not: "Kayıtlı telefon yok" });

  // 5) Gönder (20'şer)
  const erisim = await googleAnahtar(hesap);
  let gonderilen = 0, basarisiz = 0;
  const silinecek: string[] = [];
  for (let i = 0; i < cihazlar.length; i += 20) {
    await Promise.all(cihazlar.slice(i, i + 20).map(async (c) => {
      const s = await fetch(`https://fcm.googleapis.com/v1/projects/${hesap.project_id}/messages:send`, {
        method: "POST", headers: { Authorization: "Bearer " + erisim, "Content-Type": "application/json" },
        body: JSON.stringify({ message: {
          token: c.token,
          notification: { title: baslik, body: metin },
          data: { ekran },
          android: { priority: "high", notification: { color: "#e0ac4c", icon: "ic_bildirim", channel_id: "genel" } },
        } }),
      });
      if (s.ok) { gonderilen++; return; }
      basarisiz++;
      const t = await s.text();
      if (s.status === 404 || /UNREGISTERED|registration-token-not-registered/.test(t) || (s.status === 400 && /token/i.test(t))) silinecek.push(c.cihaz);
    }));
  }
  // Artık geçersiz olan telefon kayıtlarını temizle (uygulama silinmiş vb.)
  if (silinecek.length) await db("bildirim_cihazlar?cihaz=in.(" + silinecek.map(encodeURIComponent).join(",") + ")", { method: "DELETE" });

  // 6) Geçmişe yaz
  await db("bildirimler", { method: "POST", headers: { Prefer: "return=minimal" }, body: JSON.stringify({ baslik, metin, ekran, gonderilen, basarisiz }) });
  return cevap(200, { gonderilen, basarisiz, silinen: silinecek.length });
});
