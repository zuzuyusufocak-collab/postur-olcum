// node birlestir2.cjs <plan klasörü> <3B kareler> <font> <çıktı> [kare numaraları]
const http = require("http"), fs = require("fs"), path = require("path"), { chromium } = require("playwright");
const [, , plan, cik, font, son, sec] = process.argv, kok = { plan, cik, font };
(async () => {
  const s = http.createServer((q, y) => { const [, a, g] = q.url.split("/"), f = kok[a] ? path.join(kok[a], g) : path.join(__dirname, "birlestir2.html"); fs.readFile(f, (e, b) => { y.writeHead(e ? 404 : 200, { "content-type": f.endsWith("html") ? "text/html" : f.endsWith("png") ? "image/png" : "application/octet-stream" }); y.end(b); }); }).listen(0);
  const N = JSON.parse(fs.readFileSync(path.join(plan, "plan.json"))).sira.length, l = sec ? sec.split(",").map(Number).filter(n => n < N) : [...Array(N).keys()];
  fs.rmSync(son, { recursive: true, force: true }); fs.mkdirSync(son, { recursive: true });
  const b = await chromium.launch(), p = await b.newPage(); p.on("pageerror", e => console.log("HATA", e.message)); await p.goto(`http://localhost:${s.address().port}/`); await p.evaluate(() => hazirla());
  for (const [i, n] of l.entries()) { const d = await p.evaluate(async n => { await ciz(n); return document.querySelector("canvas").toDataURL("image/jpeg", .94); }, n); fs.writeFileSync(path.join(son, String(i).padStart(4, "0") + ".jpg"), Buffer.from(d.split(",")[1], "base64")); }
  await b.close(); s.close();
})().catch(e => { console.log("HATA", e.message); process.exit(1); });
