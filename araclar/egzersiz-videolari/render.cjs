// kullanım: node render.cjs <three klasörü> <doku klasörü> <kare klasörü> <çıktı> [kare numaraları] [açılar]
const http = require("http"), fs = require("fs"), path = require("path"), { chromium } = require("playwright");
const [, , three, doku, kare, cik, sec, aci] = process.argv, kok = { three, doku, kare, ozel: path.join(cik, "ozel") };
const tur = { ".js": "text/javascript", ".html": "text/html", ".json": "application/json", ".png": "image/png", ".jpg": "image/jpeg" };
(async () => {
  const s = http.createServer((q, y) => { const u = q.url.split("?")[0], [, a, ...g] = u.split("/"); const f = kok[a] ? path.join(kok[a], ...g) : path.join(__dirname, "sahne.html");
    fs.readFile(f, (e, b) => { y.writeHead(e ? 404 : 200, { "content-type": tur[path.extname(f)] || "application/octet-stream" }); y.end(b); }); }).listen(0);
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] }), p = await b.newPage({ viewport: { width: 1080, height: 900 } });
  p.on("pageerror", e => console.log("HATA", e.message)); p.on("console", m => m.type() === "error" && console.log(m.text()));
  await p.goto(`http://localhost:${s.address().port}/`); await p.waitForFunction("window.hazir", null, { timeout: 60000 });
  const n = JSON.parse(fs.readFileSync(path.join(kare, "meta.json"))).kare, om = [];
  const say = sec ? sec.split(",").map(Number) : [...Array(n).keys()];
  for (const a of (aci || "").split(",")) for (const f of say) {
    if (a) await p.evaluate(a => bak(...a), a.split("/").map(Number));
    om[f] = await p.evaluate(f => goster(f), f);
    const d = await p.evaluate(() => document.querySelector("canvas").toDataURL("image/png"));
    fs.writeFileSync(path.join(cik, `${String(f).padStart(3, "0")}${a ? "_" + a.replace(/\//g, "-") : ""}.png`), Buffer.from(d.split(",")[1], "base64"));
  }
  fs.writeFileSync(path.join(cik, "omur.json"), JSON.stringify(om)); await b.close(); s.close();
})();
