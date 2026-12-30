// ===== Şifreli yedek: kayıtları parolayla kilitli tek bir dosyaya koyar, başka telefonda geri açar =====
// Kasadaki (kasa.js) anahtar o telefondan çıkamaz; bu yüzden yedek dosyasının anahtarı kullanıcının
// parolasından üretilir. Parola hiçbir yere yazılmaz: unutulursa dosya bir daha açılamaz.
// Bu dosya sadece şifreleme, kontrol ve birleştirme yapar; ekran kısmı index.html'de (#yedek).
window.YEDEK = (() => {
  const TUR = "postur-yedek", SURUM = 1;
  const TEKRAR = 600000;                     // paroladan anahtar üretme tekrarı: parola denemeyi yavaşlatır (OWASP önerisi)
  const EN_BUYUK = 50 * 1024 * 1024;         // bundan büyük dosya bizim yedeğimiz olamaz
  const EN_KISA = 8;                         // parola en az bu kadar karakter

  const b64 = u => { let s = ""; for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000)); return btoa(s); };
  const bayt = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
  const hata = (kod) => Object.assign(new Error(kod), { kod });

  async function anahtarUret(parola, tuz, tekrar) {
    // NFC: "ş", "ğ" gibi harfler her klavyede aynı baytlara dönsün
    const ham = await crypto.subtle.importKey("raw", new TextEncoder().encode(parola.normalize("NFC")), "PBKDF2", false, ["deriveKey"]);
    return crypto.subtle.deriveKey({ name: "PBKDF2", hash: "SHA-256", salt: tuz, iterations: tekrar }, ham,
      { name: "AES-GCM", length: 256 }, false, ["encrypt", "decrypt"]);
  }

  // Kayıtlar + parola → dosyanın metni
  async function kilitle(veri, parola) {
    const tuz = crypto.getRandomValues(new Uint8Array(16)), iv = crypto.getRandomValues(new Uint8Array(12));
    const anahtar = await anahtarUret(parola, tuz, TEKRAR), duz = JSON.stringify(veri);
    const s = new Uint8Array(await crypto.subtle.encrypt({ name: "AES-GCM", iv }, anahtar, new TextEncoder().encode(duz)));
    const geri = new TextDecoder().decode(await crypto.subtle.decrypt({ name: "AES-GCM", iv }, anahtar, s));
    if (geri !== duz) throw hata("dogrulanamadi");                     // dosyayı vermeden önce açılabildiğini gör
    return JSON.stringify({ tur: TUR, surum: SURUM, tekrar: TEKRAR, tuz: b64(tuz), iv: b64(iv), veri: b64(s) });
  }

  // Dosyanın metni + parola → kayıtlar. Hata kodları: "dosya", "yeni", "parola"
  async function ac(metin, parola) {
    let d, tuz, iv, s;
    try { d = JSON.parse(metin.replace(/^\ufeff/, "")); } catch (e) { throw hata("dosya"); }
    if (!d || d.tur !== TUR) throw hata("dosya");
    if (d.surum !== SURUM) throw hata("yeni");
    // Üst sınır: bozuk/kötü niyetli dosya telefonu dakikalarca kilitlemesin
    if (!Number.isInteger(d.tekrar) || d.tekrar < 100000 || d.tekrar > 5000000) throw hata("dosya");
    try { tuz = bayt(d.tuz); iv = bayt(d.iv); s = bayt(d.veri); } catch (e) { throw hata("dosya"); }
    const anahtar = await anahtarUret(parola, tuz, d.tekrar);
    let duz;
    try { duz = await crypto.subtle.decrypt({ name: "AES-GCM", iv }, anahtar, s); } catch (e) { throw hata("parola"); }
    try { return temizle(JSON.parse(new TextDecoder().decode(duz))); } catch (e) { throw hata("dosya"); }
  }

  // --- Dosyadan gelen her şeyi kontrol et: tanımadığımız ya da bozuk alan uygulamaya girmesin ---
  const nesne = o => o && typeof o === "object" && !Array.isArray(o);
  const dizi = a => Array.isArray(a) ? a : [];
  const yazi = (s, n) => typeof s === "string" ? s.slice(0, n) : "";
  const sayi = x => typeof x === "number" && Number.isFinite(x);
  const kimlik = s => typeof s === "string" && /^[a-z0-9]{4,40}$/i.test(s);
  const gun = s => typeof s === "string" && /^\d{4}-\d\d-\d\d$/.test(s);
  const cinsT = c => c === "K" || c === "E" ? c : "", yasT = y => ["21-30", "31-40", "41-50", "51-60"].includes(y) ? y : "";

  function kayitTemiz(r) {
    if (!nesne(r) || !kimlik(r.id) || !sayi(r.kifoz) || !sayi(r.lordoz) || !sayi(r.indeks)) return null;
    if (typeof r.kod !== "string" || !/^\d{4}-\d\d-\d\d \d\d:\d\d$/.test(r.tarih)) return null;
    const t = { id: r.id, kod: yazi(r.kod, 100), tarih: r.tarih, kaynak: r.kaynak === "etiketli" ? "etiketli" : "otomatik", cins: cinsT(r.cins), yas: yasT(r.yas) };
    for (const [k, v] of Object.entries(r)) if (sayi(v) && /^[a-zA-Z]{1,24}$/.test(k)) t[k] = v;      // açılar
    t.not = yazi(r.not, 2000);
    t.noktalar = dizi(r.noktalar).filter(p => Array.isArray(p) && p.length === 2 && p.every(sayi)).slice(0, 50);
    return t;
  }
  function planTemiz(p) {
    if (!nesne(p) || !kimlik(p.id) || !gun(p.baslangic) || !Number.isInteger(p.sureGun) || p.sureGun < 1 || p.sureGun > 1000) return null;
    const o = nesne(p.olcum) ? p.olcum : {}, durum = ["aktif", "bitti", "birakildi"].includes(p.durum) ? p.durum : "birakildi";
    return { id: p.id, kod: yazi(p.kod, 100), kayitId: kimlik(p.kayitId) ? p.kayitId : null, baslangic: p.baslangic, sureGun: p.sureGun,
      haftalikHedef: Number.isInteger(p.haftalikHedef) ? p.haftalikHedef : 4,
      olcum: { kifoz: sayi(o.kifoz) ? o.kifoz : null, cva: sayi(o.cva) ? o.cva : null, cins: cinsT(o.cins), yas: yasT(o.yas) },
      egzersizler: dizi(p.egzersizler).filter(nesne).slice(0, 50).map(e => ({ ad: yazi(e.ad, 200), n: yazi(e.n, 1000), doz: dizi(e.doz).slice(0, 10).map(x => yazi(x, 60)) })),
      durum, bitis: gun(p.bitis) ? p.bitis : durum === "aktif" ? null : p.baslangic };
  }
  function gunlukTemiz(G) {
    const t = {};
    if (nesne(G)) for (const [id, gunler] of Object.entries(G)) if (kimlik(id) && nesne(gunler)) {
      const h = {};
      for (const [g, k] of Object.entries(gunler)) if (gun(g) && nesne(k)) {
        h[g] = { yapilan: dizi(k.yapilan).filter(i => Number.isInteger(i) && i >= 0 && i < 50) };
        if (Number.isInteger(k.agri) && k.agri >= 0 && k.agri <= 10) h[g].agri = k.agri;
        if (typeof k.not === "string" && k.not) h[g].not = k.not.slice(0, 140);
        if (k.tamamBildirildi) h[g].tamamBildirildi = 1;
      }
      t[id] = h;
    }
    return t;
  }
  function temizle(v) {
    if (!nesne(v)) throw hata("dosya");
    const p = nesne(v.profil) ? v.profil : {}, ham = dizi(v.kayitlar), kayitlar = ham.map(kayitTemiz).filter(Boolean);
    return { tarih: yazi(v.tarih, 16), kayitlar, atlanan: ham.length - kayitlar.length,
      planlar: dizi(v.planlar).map(planTemiz).filter(Boolean), gunluk: gunlukTemiz(v.gunluk),
      profil: { ad: yazi(p.ad, 30), foto: typeof p.foto === "string" && /^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$/.test(p.foto) ? p.foto : null } };
  }

  // --- Yedeği telefondakilerle birleştir: telefondaki hiçbir şey silinmez ve değişmez, sadece eksikler eklenir ---
  const zamanSirasi = alan => (a, b) => a[alan] < b[alan] ? -1 : a[alan] > b[alan] ? 1 : a.id < b.id ? -1 : a.id > b.id ? 1 : 0;
  function eksikler(eski, yeni) {
    const var_ = new Set(eski.map(x => x.id)), ek = [];
    for (const x of yeni) if (!var_.has(x.id)) { var_.add(x.id); ek.push(x); }
    return ek;
  }
  function birlestir(tel, y, bugun) {
    const ekKayit = eksikler(tel.kayitlar, y.kayitlar), ekPlan = eksikler(tel.planlar, y.planlar);
    let aktifVar = tel.planlar.some(p => p.durum === "aktif");
    for (const p of ekPlan) if (p.durum === "aktif") {                 // aynı anda tek aktif plan olur; telefondaki önceliklidir
      if (aktifVar) { p.durum = "birakildi"; p.bitis = bugun; }
      aktifVar = true;
    }
    const gunluk = Object.fromEntries(Object.entries(tel.gunluk));
    let ekGun = 0;
    for (const [id, gunler] of Object.entries(y.gunluk)) {
      const eski = Object.hasOwn(gunluk, id) && nesne(gunluk[id]) ? gunluk[id] : {};
      ekGun += Object.keys(gunler).filter(g => !Object.hasOwn(eski, g)).length;
      gunluk[id] = { ...gunler, ...eski };                              // aynı gün ikisinde de varsa telefondaki kalır
    }
    const profil = { ...tel.profil };
    if (!profil.ad && y.profil.ad) profil.ad = y.profil.ad;
    if (!profil.foto && y.profil.foto) profil.foto = y.profil.foto;
    return { ekKayit: ekKayit.length, ekPlan: ekPlan.length, ekGun, profil, gunluk,
      kayitlar: ekKayit.length ? [...tel.kayitlar, ...ekKayit].sort(zamanSirasi("tarih")) : tel.kayitlar,
      planlar: ekPlan.length ? [...tel.planlar, ...ekPlan].sort(zamanSirasi("baslangic")) : tel.planlar };
  }

  return { kilitle, ac, birlestir, EN_BUYUK, EN_KISA };
})();
