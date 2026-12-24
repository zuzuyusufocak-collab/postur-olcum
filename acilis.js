// ===== Açılış animasyonu =====
// Öne eğik duran bir insan, dilim dilim alttan üste nota nota belirir, sonra akorla birlikte doğrulur.
// Vücudun şekli acilis-model.js dosyasındadır (üç boyutlu modelin yatay dilimleri).
// Aşağıdaki zamanlar saniyedir; "omurlar" yedi notanın, "bas" başın belirdiği andır. Sesi üreten araclar/acilis-sesi/ses_uret.py de bu listeyi okur;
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

  // Modeli aç: her halka vücudun bir dilimi, her noktanın üç duruştaki yeri var (eğik, orta, dik)
  const M = ACILIS_MODEL, ham = atob(M.veri), V = new Int16Array(ham.length / 2);
  for (let i = 0; i < V.length; i++) V[i] = ham.charCodeAt(2 * i) | ham.charCodeAt(2 * i + 1) << 8;
  const ALT = V[7] / 100, BOYUN = 5.45, UST = 7.8, BEL = .55, ENSE = 5.35;
  let sira = 0;
  const halkalar = M.n.map(n => { let x = 0; for (let i = sira; i < sira + n; i++) x += V[i * 9 + 6] / n / 100; const y = V[sira * 9 + 7] / 100; const h = { bas: sira, n, y, kol: Math.abs(x) > 1.75 }; sira += n; return h; });
  // Yedi nota için sırtın ortasındaki yedi nokta: S2'den C7'ye. Her seviyede orta çizgideki en arkadaki nokta.
  const omurga = Array.from({ length: N }, (_, i) => {
    const y = BEL + i * (ENSE - BEL) / (N - 1); let en = 0, puan = 1e9;
    for (const h of halkalar) if (Math.abs(h.y - y) < .09) for (let j = h.bas; j < h.bas + h.n; j++) {
      const p = V[j * 9 + 8] + 4 * Math.abs(V[j * 9 + 6]); if (p < puan) { puan = p; en = j; }
    }
    return en;
  });
  // Üç duruş arasından geçen eğri: dik=0 eğik, .5 orta, 1 dik
  const karis = (a, o, d, k) => a * (1 - k) * (1 - 2 * k) + o * 4 * k * (1 - k) + d * k * (2 * k - 1);
  const X = new Float32Array(Math.max(...M.n)), Y = new Float32Array(X.length);

  // Vücudu çizer. an(y): o yükseklikteki dilimin belirdiği an. Dilimler alttan üste çizildiği için üstteki alttakini örter.
  function vucut(t, dik, cx, taban, o, aci, an, parla) {
    const sa = Math.sin(aci), ca = Math.cos(aci), se = Math.sin(.24), ce = Math.cos(.24);
    const yer = (x, y, z) => { const yan = z * sa + x * ca, on = z * ca - x * sa; return [cx + yan * o, taban - (y * ce - on * se) * o]; };
    const nokta = j => yer(...[0, 1, 2].map(e => karis(V[j * 9 + e], V[j * 9 + 3 + e], V[j * 9 + 6 + e], dik) / 100));
    c.lineJoin = "round";
    // Işık sağ üstten gelir: çizgiler solda bal rengi, sağda açık
    const ton = c.createLinearGradient(cx - o * 2.8, 0, cx + o * 2.6, -o);
    ton.addColorStop(0, "#c08a26"); ton.addColorStop(.5, "#f0bd48"); ton.addColorStop(1, "#ffe9b4");
    // Aynı yükseklikteki dilimlerde uzaktaki önce
    const S = halkalar.map(h => { const j = (h.bas + (h.n >> 1)) * 9; return { h, on: V[j + 8] * ca - V[j + 6] * sa }; })
      .sort((a, b) => a.h.y - b.h.y || a.on - b.on);
    for (const { h } of S) {
      const g = t - an(h);
      if (g <= 0) continue;
      const gel = cikis(gec(g, 0, .3)), vur = Math.exp(-g * 3.6), sol = sinirla((h.y - ALT) / 2.6), isilti = Math.min(1, vur + parla(h.y));
      let ox = 0, oy = 0;
      for (let i = 0; i < h.n; i++) {
        const j = (h.bas + i) * 9;
        const p = yer(karis(V[j], V[j + 3], V[j + 6], dik) / 100, karis(V[j + 1], V[j + 4], V[j + 7], dik) / 100, karis(V[j + 2], V[j + 5], V[j + 8], dik) / 100);
        X[i] = p[0]; Y[i] = p[1]; ox += p[0]; oy += p[1];
      }
      ox /= h.n; oy /= h.n;
      const b = 1 + .22 * (1 - gel);  // belirirken hafifçe genişten yerine oturur
      c.beginPath();
      for (let i = 0; i < h.n; i++) { const x = ox + (X[i] - ox) * b, y = oy + (Y[i] - oy) * b; i ? c.lineTo(x, y) : c.moveTo(x, y); }
      c.globalAlpha = gel * sol;
      c.fillStyle = `rgb(${38 + 74 * isilti},${33 + 48 * isilti},${27 + 14 * isilti})`; c.fill();
      c.lineWidth = Math.max(.9, o * .034) * (1 + isilti * .4);
      c.strokeStyle = ton; c.stroke();
      if (isilti > .03) { c.strokeStyle = `rgba(255,248,222,${isilti})`; c.stroke(); }
    }
    c.globalAlpha = 1;
    return nokta;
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
    const Z = ZAMAN, o = Math.min(H * .047, W * .108), cx = W / 2, taban = H * .487;
    const acilma = yumusak(gec(t, 0, 1.6)), sonra = t - Z.dik;
    // Akorda yerine oturur, ardından çok hafif bir yaylanma
    const dik = yumusak(gec(t, Z.dogrul, Z.dik - Z.dogrul)) + (sonra > 0 ? .035 * Math.sin(sonra * 9) * Math.exp(-sonra * 5) : 0);

    // Zemin
    c.globalCompositeOperation = "source-over";
    const z = c.createLinearGradient(0, 0, 0, H);
    z.addColorStop(0, "#2d2822"); z.addColorStop(.45, "#3d352a"); z.addColorStop(1, "#211d19");
    c.fillStyle = z; c.fillRect(0, 0, W, H);
    c.globalCompositeOperation = "lighter";
    isik(cx, H * .37, H * .46, "176,128,44", .12 + .20 * acilma);
    if (sonra > 0) isik(cx, H * .37, H * .36, "255,200,90", .30 * cikis(gec(sonra, 0, .12)) * (.35 + .65 * Math.exp(-sonra * 1.6)));

    // Vücut: her nota gövdenin yedide birini, "bas" anı başı getirir
    const an = ({ y, kol }) => {
      if (kol && y < 4.3) return Z.omurlar[5] + .1 + (4.3 - y) * .085;  // kollar omuzdan aşağı iner
      if (y >= BOYUN) return Z.bas + (y - BOYUN) / (UST - BOYUN) * .22;
      if (y < BEL) return Z.omurlar[0] - .1 + (BEL - y) * .06;  // bacaklar ilk notada aşağı doğru
      const s = (y - BEL) / (ENSE - BEL) * (N - 1), i = Math.min(N - 2, Math.floor(s));
      return Z.omurlar[i] + (Z.omurlar[i + 1] - Z.omurlar[i]) * (s - i) - .12;
    };
    // Akorla birlikte alttan üste geçen ışık
    const parla = y => sonra < 0 ? 0 : .85 * Math.exp(-(((y - ALT) / (UST - ALT) - sonra * 1.9) ** 2) * 26) + .25 * Math.exp(-sonra * 3);
    const donus = (82 + 46 * yumusak(gec(t, .4, 3.8))) * Math.PI / 180;  // yandan başlar, sırtını gösterecek kadar döner
    c.globalCompositeOperation = "source-over";
    const nokta = vucut(t, dik, cx - o * .55 * (1 - dik), taban, o, donus, an, parla);

    // Sırttaki yedi nokta notalarla yanar, akorda aralarından bir çizgi geçer
    const p = omurga.map(nokta);
    if (sonra > -.1) {
      const u = cikis(gec(sonra, -.1, .6)) * (N - 1);
      c.beginPath(); c.moveTo(...p[0]);
      for (let k = .1; k <= u; k += .1) {  // noktalardan geçen yumuşak eğri (Catmull-Rom)
        const j = Math.min(N - 2, Math.floor(k)), f = k - j, q = [p[Math.max(0, j - 1)], p[j], p[j + 1], p[Math.min(N - 1, j + 2)]];
        c.lineTo(...[0, 1].map(e => .5 * (2 * q[1][e] + (q[2][e] - q[0][e]) * f + (2 * q[0][e] - 5 * q[1][e] + 4 * q[2][e] - q[3][e]) * f * f + (3 * q[1][e] - q[0][e] - 3 * q[2][e] + q[3][e]) * f ** 3)));
      }
      c.lineCap = "round"; c.strokeStyle = "rgba(255,214,120,.35)"; c.lineWidth = o * .22; c.stroke();
      c.strokeStyle = "#fff6dc"; c.lineWidth = o * .07; c.stroke();
    }
    p.forEach((q, i) => {
      const g = t - Z.omurlar[i];
      if (g < 0) return;
      const vur = Math.exp(-g * 4), akor = sonra > 0 ? Math.exp(-sonra * 2.5) : 0;
      c.globalCompositeOperation = "lighter";
      isik(...q, o * 1.9, "255,200,100", .16 + .7 * vur + .35 * akor);
      c.globalCompositeOperation = "source-over";
      c.fillStyle = "#fff8e8"; c.beginPath(); c.arc(...q, o * .13 * (1 + .9 * vur), 0, 7); c.fill();
      if (g < .65) {  // notayla yayılan ince halka
        c.strokeStyle = `rgba(255,232,180,${.5 * (1 - g / .65) ** 2})`; c.lineWidth = 1.2;
        c.beginPath(); c.arc(...q, o * (.2 + 1.3 * cikis(g / .65)), 0, 7); c.stroke();
      }
    });

    // Akorla açılan geniş ışık halkası
    if (sonra > 0 && sonra < 1.6) {
      c.globalCompositeOperation = "lighter";
      const u = sonra / 1.6;
      c.strokeStyle = `rgba(255,222,160,${.38 * (1 - u) ** 2})`; c.lineWidth = 1.5;
      c.beginPath(); c.arc(cx, H * .36, o * (3.5 + 9 * cikis(u)), 0, 7); c.stroke();
    }

    // Yazılar
    c.globalCompositeOperation = "source-over";
    c.textBaseline = "alphabetic";
    const bb = Math.min(W * .118, 54), y0 = H * .675;
    yazi("Postür", y0, bb, 600, bb * .02, "#fff8e8", gec(t, Z.yazi - .06, .6));
    yazi("ÖLÇÜM", y0 + bb * .82, bb * .30, 600, bb * .17, "#f4c54f", gec(t, Z.yazi + .16, .6));
    // Ocak Labs logosu: kişi doğrulurken dönmeye başlar, "imza" notasında sola kayıp adını açar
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
