// ===== Kasa: kişisel kayıtlar telefonda şifreli durur =====
// Ölçüm kayıtları, profil (ad, fotoğraf) ve egzersiz takibi telefonun hafızasına
// AES-256-GCM ile şifrelenmiş olarak yazılır. Anahtar telefonun güvenli donanımından
// (Android Keystore, bkz. KasaPlugin.java) gelir; kullanıcıya hiçbir şey sorulmaz.
// Eski (şifresiz) kayıtlar ilk açılışta kaybolmadan şifreliye çevrilir.
// Tarayıcıda (web sürümü) güvenli donanım olmadığı için kayıtlar eskisi gibi düz kalır.
window.KASA = (() => {
  const HASSAS = ["posturKayitlari_v1", "profil", "egzersizPlanlari_v1", "egzersizGunlugu_v1"];
  const ON = "kasa1:";                       // şifreli kaydın başındaki işaret
  const bellek = new Map();                  // açılmış (şifresiz) hâller sadece burada, RAM'de
  const sira = new Map();                    // aynı kayda yazmalar sırayla gitsin
  let anahtar = null;
  const hassas = k => anahtar && HASSAS.includes(k);

  const b64 = u => { let s = ""; for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000)); return btoa(s); };
  const bayt = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
  async function sifrele(duz) {
    const iv = crypto.getRandomValues(new Uint8Array(12));
    const s = new Uint8Array(await crypto.subtle.encrypt({ name: "AES-GCM", iv }, anahtar, new TextEncoder().encode(duz)));
    const hepsi = new Uint8Array(12 + s.length); hepsi.set(iv); hepsi.set(s, 12);
    return ON + b64(hepsi);
  }
  async function coz(kayit) {
    const b = bayt(kayit.slice(ON.length));
    return new TextDecoder().decode(await crypto.subtle.decrypt({ name: "AES-GCM", iv: b.subarray(0, 12) }, anahtar, b.subarray(12)));
  }

  async function hazirla() {
    const P = window.Capacitor && Capacitor.isNativePlatform() && Capacitor.Plugins && Capacitor.Plugins.Kasa;
    if (!P || !window.crypto || !crypto.subtle) return;          // web: şifreleme yok, eskisi gibi
    try {
      const { anahtar: a } = await P.anahtar();
      anahtar = await crypto.subtle.importKey("raw", bayt(a), "AES-GCM", false, ["encrypt", "decrypt"]);
    } catch (e) { anahtar = null; console.warn("Kasa açılamadı, kayıtlar şifresiz kalıyor:", e && e.message); }

    for (const k of HASSAS) {
      const v = localStorage.getItem(k);
      if (v == null) continue;
      if (!v.startsWith(ON)) {                                       // eski, şifresiz kayıt
        if (!anahtar) continue;                                      //   anahtar yoksa dokunma
        bellek.set(k, v);
        try {
          const s = await sifrele(v);
          if (await coz(s) === v) localStorage.setItem(k, s);        //   doğrulandıysa şifreliyle değiştir
        } catch (e) { console.warn("Kayıt şifrelenemedi, düz kaldı:", k); }
        continue;
      }
      if (!anahtar) { koru(k, v); continue; }                         // şifreli ama anahtar yok
      try { bellek.set(k, await coz(v)); } catch (e) { koru(k, v); }
    }
  }
  // Açılamayan şifreli kaydı silinmesin diye kenara al (üstüne yeni kayıt yazılsa bile bu kopya kalır)
  function koru(k, v) {
    if (!localStorage.getItem(k + "__acilamadi")) try { localStorage.setItem(k + "__acilamadi", v); } catch (e) {}
    console.warn("Şifreli kayıt açılamadı, kenara alındı:", k);
  }

  function getItem(k) {
    if (hassas(k)) return bellek.has(k) ? bellek.get(k) : null;
    const v = localStorage.getItem(k);
    return v != null && HASSAS.includes(k) && v.startsWith(ON) ? null : v;   // anahtar yoksa şifreli metni uygulamaya verme
  }
  function setItem(k, v) {
    v = String(v);
    if (!hassas(k)) {
      const eski = localStorage.getItem(k);
      if (HASSAS.includes(k) && eski && eski.startsWith(ON)) koru(k, eski);  // açılamayan kaydın üstüne yazmadan önce sakla
      return localStorage.setItem(k, v);
    }
    // Boyutu önceden dene: telefonda yer yoksa eskisi gibi hata verilsin (şifreli hâl ~%35 daha büyük)
    localStorage.setItem(k + "__yer", "x".repeat(Math.ceil(v.length * 1.4) + 64)); localStorage.removeItem(k + "__yer");
    bellek.set(k, v);
    const once = sira.get(k) || Promise.resolve();
    const is = once.then(async () => {
      if (bellek.get(k) !== v) return;                                // arada daha yeni bir yazma geldi
      try { localStorage.setItem(k, await sifrele(v)); } catch (e) { console.warn("Kayıt yazılamadı:", k, e && e.message); }
    });
    sira.set(k, is);
  }
  function removeItem(k) { bellek.delete(k); localStorage.removeItem(k); }

  return { hazir: hazirla(), getItem, setItem, removeItem, get sifreli() { return !!anahtar; } };
})();
