// ===== Açılış animasyonu =====
// Eğri duran bir omurga alttan üste nota nota yanar, sonra akorla birlikte dikleşir.
// Aşağıdaki zamanlar saniyedir. Sesi üreten araclar/acilis-sesi/ses_uret.py de bu listeyi okur;
// omurlar, bas, dik, yazi ya da imza değişirse ses/acilis.mp3 yeniden üretilmelidir.
// kapan ve son sadece görüntüyü ilgilendirir. Alttaki logoyu ocak-logo.js çizer.
const ZAMAN = {
  "omurlar": [0.35, 0.57, 0.79, 1.01, 1.23, 1.45, 1.67],
  "bas": 1.89,
  "dogrul": 1.97,
  "dik": 2.42,
  "yazi": 2.90,
  "imza": 3.34,
  "kapan": 5.1,
  "son": 5.6
};

// tuval: çizim yapılacak <canvas>, ses: Audio ya da null (ses kapalıysa), bitince: açılış tamamlanınca çağrılır.
// Geri verdiği fonksiyon animasyonu durdurur.
function acilisOynat(tuval, ses, bitince) {
  const c = tuval.getContext("2d");
  const sinirla = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const gec = (t, bas, sure) => sinirla((t - bas) / sure);
  const yumusak = x => x * x * (3 - 2 * x);
  const cikis = x => 1 - (1 - x) ** 3;
  const N = ZAMAN.omurlar.length;
  let W, H;

  function boyutla() {
    const o = Math.min(devicePixelRatio || 1, 2)  /* 2 yeter; fazlası telefonu yorar */;
    W = innerWidth; H = innerHeight;
    tuval.width = W * o; tuval.height = H * o;
    c.setTransform(o, 0, 0, o, 0, 0);
  }

  function isik(x, y, r, renk, guc) {
    if (guc <= 0) return;
    const g = c.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, `rgba(${renk},${guc})`);
    g.addColorStop(.35, `rgba(${renk},${guc * .38})`);
    g.addColorStop(.7, `rgba(${renk},${guc * .08})`);
    g.addColorStop(1, `rgba(${renk},0)`);
    c.fillStyle = g;
    c.fillRect(x - r, y - r, 2 * r, 2 * r);
  }

  // dik=0 öne eğik duruş, dik=1 düzgün duruş. Omurların ve başın yerini verir.
  function durus(dik, b) {
    const p = [];
    let x = 0, y = 0;
    for (let i = 0; i <= N; i++) {
      const s = i / N;
      const egik = -.22 + 1.25 * s ** 1.6, duz = .10 * Math.sin(2 * Math.PI * s + .3);
      const aci = egik + (duz - egik) * dik;
      if (i) { const adim = b * (i === N ? 1.45 : 1); x += Math.sin(aci) * adim; y -= Math.cos(aci) * adim; }
      p.push({ x, y, aci });
    }
    const ox = p.reduce((a, q) => a + q.x, 0) / p.length;
    p.forEach(q => q.x -= ox);
    return p;
  }

  function yazi(metin, y, boy, agirlik, aralik, renk, gor) {
    if (gor <= 0) return;
    c.font = `${agirlik} ${boy}px Jakarta, system-ui, sans-serif`;
    const g = [...metin].map(h => c.measureText(h).width);
    let x = W / 2 - (g.reduce((a, b) => a + b, 0) + aralik * (g.length - 1)) / 2;
    c.fillStyle = renk;
    [...metin].forEach((h, i) => {
      const a = cikis(sinirla(gor * 1.6 - i / g.length * .6));
      c.globalAlpha = a;
      c.fillText(h, x, y + (1 - a) * boy * .35);
      x += g[i] + aralik;
    });
    c.globalAlpha = 1;
  }

  function ciz(t) {
    const Z = ZAMAN, b = Math.min(H * .043, W * .088), cx = W / 2, taban = H * .52;
    const acilma = yumusak(gec(t, 0, 1.6)), sonra = t - Z.dik;
    // Akorda yerine oturur, ardından çok hafif bir yaylanma
    const dik = yumusak(gec(t, Z.dogrul, Z.dik - Z.dogrul)) + (sonra > 0 ? .05 * Math.sin(sonra * 9) * Math.exp(-sonra * 5) : 0);

    // Zemin
    c.globalCompositeOperation = "source-over";
    const z = c.createLinearGradient(0, 0, 0, H);
    z.addColorStop(0, "#2d2822"); z.addColorStop(.45, "#3d352a"); z.addColorStop(1, "#211d19");
    c.fillStyle = z; c.fillRect(0, 0, W, H);
    c.globalCompositeOperation = "lighter";
    isik(cx, H * .37, H * .46, "176,128,44", .12 + .20 * acilma);
    if (sonra > 0) isik(cx, H * .37, H * .36, "255,200,90", .30 * cikis(gec(sonra, 0, .12)) * (.35 + .65 * Math.exp(-sonra * 1.6)));

    // Çekül çizgisi: duruş dikleşince ortadan iki yana uzar
    if (sonra > -.05) {
      const u = cikis(gec(sonra, -.05, .8)), orta = taban - b * 3.7, boy = b * 6.4 * u;
      const g = c.createLinearGradient(0, orta - boy, 0, orta + boy), a = .5 * (.45 + .55 * Math.exp(-sonra * 1.5));
      g.addColorStop(0, "rgba(255,226,170,0)"); g.addColorStop(.5, `rgba(255,226,170,${a})`); g.addColorStop(1, "rgba(255,226,170,0)");
      c.fillStyle = g; c.fillRect(cx - .6, orta - boy, 1.2, 2 * boy);
    }

    // Omurlar ve baş
    const p = durus(dik, b);
    p.forEach((q, i) => {
      const an = i < N ? Z.omurlar[i] : Z.bas, g = t - an;
      if (g < 0) return;
      const x = cx + q.x, y = taban + q.y, vur = Math.exp(-g * 4.5), gel = cikis(gec(g, 0, .28));
      const akor = sonra > 0 ? Math.exp(-sonra * 3) : 0;
      c.globalCompositeOperation = "lighter";
      isik(x, y, b * 2.6, "255,190,95", .10 + .55 * vur + .28 * akor);
      // Notayla yayılan ince halka
      if (g < .65) {
        c.strokeStyle = `rgba(255,224,165,${.26 * (1 - g / .65) ** 2})`; c.lineWidth = 1;
        c.beginPath(); c.ellipse(x, y, b * (.8 + 2.1 * cikis(g / .65)), b * (.3 + .85 * cikis(g / .65)), q.aci, 0, 7); c.stroke();
      }
      c.globalCompositeOperation = "source-over";
      c.save(); c.translate(x, y); c.rotate(q.aci); c.globalAlpha = sinirla(g / .06);
      const parla = Math.max(vur, akor * .8);
      if (i < N) {
        const en = b * (1.72 - .115 * i) * (.35 + .65 * gel), boy = b * (.62 - .022 * i);
        const r = c.createLinearGradient(-en / 2, -boy, en / 2, boy);
        r.addColorStop(0, "#fff1c4"); r.addColorStop(.45, "#f4c54f"); r.addColorStop(1, "#cf9423");
        c.fillStyle = r; c.beginPath(); c.roundRect(-en / 2, -boy / 2, en, boy, boy / 2); c.fill();
        c.fillStyle = `rgba(255,252,240,${parla * .85})`; c.fill();
      } else {
        const R = b * .62 * (.4 + .6 * gel), r = c.createRadialGradient(-R * .35, -R * .4, 0, 0, 0, R * 1.05);
        r.addColorStop(0, "#fff8e4"); r.addColorStop(.5, "#f8d272"); r.addColorStop(1, "#cf9423");
        c.fillStyle = r; c.beginPath(); c.arc(0, 0, R, 0, 7); c.fill();
        c.fillStyle = `rgba(255,252,240,${parla * .85})`; c.fill();
      }
      c.restore();
    });

    // Akorla açılan geniş ışık halkası
    if (sonra > 0 && sonra < 1.6) {
      c.globalCompositeOperation = "lighter";
      const u = sonra / 1.6;
      c.strokeStyle = `rgba(255,222,160,${.42 * (1 - u) ** 2})`; c.lineWidth = 1.5;
      c.beginPath(); c.arc(cx, taban - b * 3.7, b * (3.5 + 9 * cikis(u)), 0, 7); c.stroke();
    }

    // Yazılar
    c.globalCompositeOperation = "source-over";
    c.textBaseline = "alphabetic";
    const bb = Math.min(W * .118, 54), y0 = H * .675;
    yazi("Postür", y0, bb, 600, bb * .02, "#fff8e8", gec(t, Z.yazi - .06, .6));
    yazi("ÖLÇÜM", y0 + bb * .82, bb * .30, 600, bb * .17, "#f4c54f", gec(t, Z.yazi + .16, .6));
    // Ocak Labs logosu: omurga dikleşirken dönmeye başlar, "imza" notasında sola kayıp adını açar
    ocakLogoCiz(c, t - (Z.imza - OCAK_LOGO_KAYMA), W / 2, H * .9, Math.min(W * .42, 190));
  }

  // Görüntü sesin o anki yerine göre çizilir. Ses henüz başlamadıysa (ya da izin yoksa) saat kendi yürür.
  let t = 0, once = null, kareNo = 0, basladi = false;
  const sabit = matchMedia("(prefers-reduced-motion: reduce)").matches;  // hareket istemeyen kullanıcıya son kare
  function dongu(simdi) {
    const gecen = once === null ? 0 : Math.min((simdi - once) / 1000, .1);
    once = simdi;
    if (ses && !ses.paused && ses.currentTime > 0) {
      const fark = ses.currentTime - t - gecen;
      t = Math.abs(fark) > .1 ? ses.currentTime : t + gecen + fark * .15;  // küçük farkı yumuşak kapat
    } else t += gecen;
    ciz(sabit ? ZAMAN.son : t);
    if (t >= ZAMAN.kapan) bitince();
    if (t < ZAMAN.son) kareNo = requestAnimationFrame(dongu);
  }
  function basla() {
    if (basladi) return;
    basladi = true;
    kareNo = requestAnimationFrame(dongu);
  }
  const boyutDegisti = () => { boyutla(); ciz(sabit ? ZAMAN.son : t); };
  boyutla(); ciz(0);
  addEventListener("resize", boyutDegisti);
  document.fonts.load("600 40px Jakarta", "Postür ÖLÇÜM");
  if (ses) {
    ses.play().then(() => { if (basladi) ses.currentTime = t; basla(); }, basla);
    setTimeout(basla, 450);  // ses geç kalırsa bekletme; gelince kaldığı yerden katılır
  } else basla();
  return () => { basladi = true; cancelAnimationFrame(kareNo); removeEventListener("resize", boyutDegisti); };
}
