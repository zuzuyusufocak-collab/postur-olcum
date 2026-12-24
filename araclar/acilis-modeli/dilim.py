"""Açılıştaki insan modelini üretir: MakeHuman gövdesini (CC0) yatay dilimlere böler, kambur ve dik duruştaki yerlerini yazar.
  python3 araclar/acilis-modeli/dilim.py <ara3d-data/assets> acilis-model.js
(numpy gerekir; insan modelini araclar/egzersiz-videolari/ içindeki insan.py yükler. KAMBUR ve DIK, omurların derece olarak eğimidir.)"""
import base64, json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "egzersiz-videolari"))
from insan import Insan
from egzersizler import Poz, egim, sark, karis, YON, V
veri, cikti = sys.argv[1:3]
I = Insan(veri, {"macrodetails/caucasian-male-young": 1, "macrodetails/universal-male-young-averagemuscle-averageweight": 1,
   "macrodetails/height/male-young-averagemuscle-averageweight-maxheight": .35, "macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions": 1},
   {"kiyafet": "outfit_male_casualsuit04"})
KAMBUR = [-3, -4, 2, 13, 26, 37, 47, 45, 30, 16]; DIK = [0, -1, -4, -4, 1, 6, 9, 5, 1, 0]
def poz(k):
    p = Poz(I, egim(karis(KAMBUR, DIK, k)))
    for y, i in YON: p.omuz(y, i, 3 * (1 - k), -20 * (1 - k) + 5 * k); sark(p, y, i, .75 * (1 - k) + .1 * k)
    return [q.yuzey(I.giydir(q.pos, q.W)) for q in I.parca]
P = [poz(k) for k in (0, .5, 1)]
ARA, ADIM, ALT = .155, .19, -2.6
loops = []
for n, q in enumerate(I.parca):
    ps = [p[n] for p in P]; d = ps[2]; T = q.T.reshape(-1, 3)
    ust = d[np.unique(T)][:, 1].max(); y = ALT
    while y < ust:
        s = d[T][:, :, 1] - y; m = (s.min(1) < 0) & (s.max(1) >= 0); kom = {}
        for t, h in zip(T[m], s[m]):
            u = [(min(t[a], t[b]), max(t[a], t[b])) for a, b in ((0, 1), (1, 2), (2, 0)) if (h[a] < 0) != (h[b] < 0)]
            if len(u) == 2 and u[0] != u[1]: kom.setdefault(u[0], []).append(u[1]); kom.setdefault(u[1], []).append(u[0])
        gor = set()
        for bas in sorted(kom, key=lambda k: len(kom[k])):
            if bas in gor: continue
            L = [bas]; gor.add(bas)
            while True:
                s2 = [k for k in kom[L[-1]] if k not in gor]
                if not s2: break
                gor.add(s2[0]); L.append(s2[0])
            kap = bas in kom[L[-1]] and len(L) > 2
            if kap: L.append(bas)
            a = np.array(L); w = ((y - d[a[:, 0], 1]) / (d[a[:, 1], 1] - d[a[:, 0], 1]))[:, None]
            K = [p[a[:, 0]] * (1 - w) + p[a[:, 1]] * w for p in ps]
            u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K[2], axis=0), axis=1))]
            if u[-1] < .5: continue
            r = np.linspace(0, u[-1], max(4, int(round(u[-1] / ADIM)) + 1))
            loops.append((y, q.ad, u[-1], [np.stack([np.interp(r, u, k[:, e]) for e in range(3)], 1) for k in K]))
        y += ARA
loops.sort(key=lambda l: l[0])
print(len(loops), "halka", sum(len(l[3][0]) for l in loops), "nokta", {q.ad: len(q.pos) for q in I.parca}, min(l[0] for l in loops), max(l[0] for l in loops))
N = [len(l[3][0]) for l in loops]
A = np.concatenate([np.concatenate(l[3], 1) for l in loops])            # nokta başına: kambur xyz, orta xyz, dik xyz
b = base64.b64encode((A * 100).round().astype("<i2").tobytes()).decode()
open(cikti, "w").write("// Açılıştaki insan modeli (MakeHuman, CC0). araclar/acilis-modeli/dilim.py üretir; elle düzenlenmez.\nconst ACILIS_MODEL = " + json.dumps(dict(n=N, veri=b), separators=(",", ":")) + ";\n")
print(os.path.getsize(cikti) // 1024, "KB")
