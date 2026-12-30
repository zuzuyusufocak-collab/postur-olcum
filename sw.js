// Uygulamanın internetsiz çalışmasını sağlayan "service worker".
// Telefon ilk açılışta aşağıdaki dosyaları kendi hafızasına kopyalar,
// sonraki açılışlarda internete gitmeden bu kopyaları kullanır.

const SURUM = "postur-v27";         // Dosyalar değişince bu adı değiştiriyoruz (v2, v3...)
const DOSYALAR = [
  "./",
  "./index.html",
  "./ocak-logo.js",
  "./acilis-model.js",
  "./acilis.js",
  "./kasa.js",
  "./metinler.js",
  "./yedek.js",
  "./poz-isci.js",
  "./heic-isci.js",
  "./manifest.webmanifest",
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "./icons/apple-touch-icon.png",
  "./ses/acilis.mp3",
  "./fonts/jakarta-latin.woff2",
  "./fonts/jakarta-latin-ext.woff2",
  "./lib/vision_bundle.mjs",
  "./lib/wasm/vision_wasm_internal.js",
  "./lib/wasm/vision_wasm_internal.wasm",
  "./lib/pose_landmarker_lite.task"
];

// 1) Kurulum: tüm dosyaları hafızaya al. "reload": tarayıcının sakladığı eski kopyayı değil, sunucudaki yenisini indir
self.addEventListener("install", e => {
  e.waitUntil(caches.open(SURUM).then(c => c.addAll(DOSYALAR.map(d => new Request(d, { cache: "reload" })))).then(() => self.skipWaiting()));
});

// 2) Etkinleşme: eski sürümün kopyalarını sil
self.addEventListener("activate", e => {
  e.waitUntil(
    caches.keys()
      .then(adlar => Promise.all(adlar.filter(a => a !== SURUM).map(a => caches.delete(a))))
      .then(() => self.clients.claim())
  );
});

// 3) Her istek: önce hafızaya bak, yoksa internetten al ve hafızaya ekle
//    (egzersiz videoları ilk izlendiğinde böyle saklanır; sonra internetsiz de açılır)
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET") return;
  if (new URL(e.request.url).origin !== location.origin) return;  // başka sitelerin dosyalarına karışma, saklama
  if (e.request.headers.has("range")) return;             // parça parça istenen dosya hafızaya konamaz
  if (e.request.url.includes("/ayarlar.json")) return;   // panel ayarları: hep internetten taze oku, saklama
  e.respondWith(
    caches.match(e.request, { ignoreSearch: true }).then(kayitli => {
      if (kayitli) return kayitli;
      return fetch(e.request).then(yanit => {
        if (yanit.ok && yanit.type === "basic") {         // sadece kendi sitemizden gelen sağlam yanıtlar
          const kopya = yanit.clone();
          caches.open(SURUM).then(c => c.put(e.request, kopya));
        }
        return yanit;
      }).catch(() => e.request.mode === "navigate" ? caches.match("./index.html") : Response.error());
    })
  );
});
