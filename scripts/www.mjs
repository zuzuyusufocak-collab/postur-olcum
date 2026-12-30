// Uygulamanın web dosyalarını "www" klasörüne kopyalar.
// Capacitor (telefon uygulaması kabuğu) bu klasörü uygulamanın içine koyar.
import { cpSync, rmSync, mkdirSync } from "node:fs";
rmSync("www", { recursive: true, force: true });
mkdirSync("www");
for (const f of ["index.html", "ocak-logo.js", "acilis-model.js", "acilis.js", "kasa.js", "yedek.js", "metinler.js", "poz-isci.js", "heic-isci.js", "manifest.webmanifest", "sw.js", "icons", "fonts", "lib", "ses", "egzersiz"]) {
  cpSync(f, "www/" + f, { recursive: true });
}
console.log("www hazır");
