"""python3 uret.py <veri> <egzersiz> <iş klasörü> <sesler|->  : zaman çizelgesini kurar, gereken pozları yazar."""
import json, os, sys, wave
import numpy as np
from insan import Insan, eksen
from egzersizler import EGZ, V, YON, MASA
veri, ad, isk, sesk = sys.argv[1:5]; hizli = len(sys.argv) > 5; E = EGZ[ad]; FPS = 25; os.makedirs(isk, exist_ok=True)
Insan.parca_ad = lambda s, n: next(q for q in s.parca if q.ad == n)
I = Insan(veri, {"macrodetails/caucasian-male-young": .75, "macrodetails/caucasian-male-old": .25,
   "macrodetails/universal-male-young-averagemuscle-averageweight": .75, "macrodetails/universal-male-old-averagemuscle-averageweight": .25,
   "macrodetails/height/male-young-averagemuscle-averageweight-maxheight": .35, "macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions": .8},
   {"kiyafet": "outfit_male_casualsuit04", "sac": "hair_short02", "ayakkabi": "shoes_shoes04", "goz": "eyes_low-poly", "kas": "eyebrows_eyebrow001"}); B = I.bas

# Zaman çizelgesi: her cümle bir öncekinin sesi ve hareketi bitince başlar
yum = lambda x: (lambda x: x * x * x * (x * (6 * x - 15) + 10))(min(1, max(0, x)))
t, satir, kanal, okz = .3, [], {k: [] for k in E["kanal"]}, []; ses = lambda i: (lambda w: w.getnframes() / w.getframerate())(wave.open(f"{sesk}/{ad}_{i}.wav")) if sesk != "-" else 2.5
for i, a in enumerate(E["adim"]):
    c, h, s, b = a[:4]; satir.append([round(t, 2), c]); bas = t + .45
    for k, v in h.items(): kanal[k].append((bas, bas if k == "y" else bas + s, v))
    if len(a) > 4: okz.append((a[4], bas, bas + s))
    t = max(t + ses(i) + .45, (bas + s if s else t)) + b
SON = round(t + .3, 2)
def deger(k, t):
    d = E["kanal"][k]
    for a, b, v in kanal[k]: d = d + (v - d) * (float(t >= a) if a == b else yum((t - a) / (b - a)))
    return round(d * 45) / 45
zaman = [{k: deger(k, i / FPS) for k in kanal} for i in range(int(SON * FPS))]
tek = {}; sira = [tek.setdefault(json.dumps(z), len(tek)) for z in zaman]; pozlar = [json.loads(z) for z in tek]
if hizli:                                       # yalnızca birkaç kare: hızlı bakış
    n = int(sys.argv[5]); sec = np.linspace(0, len(pozlar) - 1, n).round().astype(int); pozlar = [pozlar[i] for i in sec]

G = eksen([1, 0, 0], E.get("yatis", 0)); K = I.parca_ad("kiyafet"); T = V(0, 0, 0)
g0 = lambda q: q.yuzey(I.giydir(q.pos, q.W))
E["poz"](I, dict(E["kanal"])); p = g0(K); ay = g0(I.parca_ad("ayakkabi")); yer = float(ay[:, 1].min())
if ad == "melek": I._duvar = float(min(p[:, 2].min(), g0(I.parca_ad("sac"))[:, 2].min()))
if ad == "fleksor": I._taban = float(p[:, 2].min()); E["poz"](I, dict(E["kanal"])); p = g0(K)
if E.get("yatis"): yer = float((p @ G.T)[:, 1].min()); T = V(0, -yer, 0); yer = 0.
meta = dict(ad=ad, kare=len(pozlar), sahne=E["sahne"], kamera=E["kamera"], zemin=yer, parca=[], omur=[], nokta=[], kurek=[], ok=E["ok"], masa=MASA)
oturan = p[(p[:, 2] < 1.5) & (p[:, 2] > -1)]
meta["otur"] = float(oturan[:, 1].min() + .1); meta["arkaY"] = 3.5; meta["arkaZ"] = float(p[(abs(p[:, 1] - 2.8) < .6) & (abs(p[:, 0]) < 1.2)][:, 2].min()) if "sandalye" in E["sahne"] else 0
meta["duvar"] = getattr(I, "_duvar", 0); sk = g0(I.parca_ad("ten")) @ G.T + T; q = I.parca_ad("ten"); al = sk[np.unique(q.T)]; meta["havlu"] = [0, 0, float((I.P["head"] @ G.T + T)[2] + .75)]
print(ad, "süre", SON, "poz", len(pozlar), {k: (round(meta[k], 2) if not isinstance(meta[k], list) else meta[k]) for k in ("zemin", "otur", "arkaZ", "duvar")})

yol = np.array([B["spine05"] + V(0, -.25, -.32), B["spine04"] + V(0, .1, -.2), B["spine03"] + V(0, 0, -.38), B["spine02"] + V(0, 0, -.52), B["spine01"] + V(0, 0, -.38), B["neck01"] + V(0, -.05, -.42)])
s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(yol, axis=0), axis=1))]; OM = np.stack([np.interp(np.linspace(0, s[-1], 17), s, yol[:, i]) for i in range(3)], 1)
bo = np.array([yol[-1], B["neck02"] + V(0, 0, -.3), B["neck03"] + V(0, 0, -.22), B["head"] + V(0, .1, -.05)]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(bo, axis=0), axis=1))]
OM = np.r_[OM, np.stack([np.interp(np.linspace(0, s[-1], 7), s, bo[:, i]) for i in range(3)], 1)[1:]]
dug = ["spine05", "spine04", "spine03", "spine02", "spine01", "neck01", "neck02", "neck03", "head"]; orta = [(B[a][1] + (B[dug[j + 1]][1] if j < 8 else B["head"][1] + .8)) / 2 for j, a in enumerate(dug)]
WO = np.zeros((len(OM), len(I.kemik)))
for i, o in enumerate(OM):
    for j, a in enumerate(dug): WO[i, I.no[a]] = np.interp(o[1], orta, np.eye(9)[j])
def bagli(k, p): return lambda: I.P[k] + I.R[k] @ (V(*p) - B[k])
o1, h = B["spine01"], B["head"]; om = B["upperarm01.R"]
AN = dict(cene=bagli("head", h + V(-.3, -.6, 1.25)), goz=bagli("head", h + V(-.4, .5, 1.3)), omuz=bagli("shoulder01.R", om + V(-.1, -.3, .5)), omuzR=bagli("shoulder01.R", om + V(-.2, .55, -.2)),
  gogus=bagli("spine01", V(-.75, om[1] - .75, 1.25)), bel=bagli("spine04", B["spine04"] + V(-.6, .2, -.9)), dirsek=lambda: I.P["lowerarm01.L"], bilekR=lambda: I.P["wrist.R"],
  trap=lambda: (I.P["neck02"] + I.P[f"upperarm01.{T_YAN}"]) / 2 + V(0, .1, 0), tutan=lambda: I.P[f"wrist.{T_YAN}"], kurek=lambda: (I.P["shoulder01.R"] + I.P["shoulder01.L"]) / 2 * V(1, 1, 0) + V(0, -.6, -1.1))
AN.update(gogusY=bagli("spine01", V(-.9, om[1] - .75, .3)), dirsekR=lambda: I.P["lowerarm01.R"], sirt=bagli("spine01", o1 + V(-.3, .4, -.95)), bas=bagli("head", h + V(0, 1.6, .4)))
AN["gogus2"] = bagli("spine01", V(.75, om[1] - .75, 1.25))
KU = {y: [bagli(f"shoulder01.{y}", V(i * a, om[1] + b, c)) for a, b, c in ((.72, .25, -.95), (.85, -.55, -1.15), (1.12, -1.35, -1.1), (1.3, -1.3, -1.05), (1.72, -.35, -.75), (1.95, .1, -.45), (1.35, .2, -.8))] for y, i in YON}
for q in I.parca: meta["parca"].append(dict(ad=q.ad, n=len(q.kay), uv=q.uv.round(5).ravel().tolist(), i=q.ind.tolist()))
meta["ekran"] = [z.get("m", 0) for z in pozlar]
for f, z in enumerate(pozlar):
    T_YAN = "L" if z.get("y", 0) >= .5 else "R"; E["poz"](I, z); yaz = []; don = lambda p: p @ G.T + T
    for q in I.parca: p = don(g0(q)); n = q.normal(p); yaz += [p[q.kay].ravel(), n[q.kay].ravel()]
    np.concatenate(yaz).astype("<f4").tofile(f"{isk}/{f:03d}.bin"); meta["omur"].append(don(I.giydir(OM, WO)).round(4).tolist())
    meta["nokta"].append({k: don(v()).round(4).tolist() for k, v in AN.items()}); meta["kurek"].append([[don(g()).round(4).tolist() for g in KU[y]] for y, _ in YON])
json.dump(meta, open(f"{isk}/meta.json", "w"))
kz = next(i for i, z in enumerate(zaman) if z[E["kapak"][0]] >= E["kapak"][1]) + 8
json.dump(dict(son=SON, fps=FPS, satir=satir, sira=sira if not hizli else list(range(len(pozlar))), etiket=E["etiket"], altin=E["altin"], parla=E.get("parla"), kurek=E.get("kurek", 0), okz=okz, oran=[max(z.get(k, 0) for k in ("c", "h", "f", "e", "u")[(1 if ad == "fleksor" else 0):] if k not in (("h",) if ad in ("trapez", "gogus", "melek") else ())) for z in (zaman if not hizli else pozlar)],
  yan=[z.get("y", 0) for z in (zaman if not hizli else pozlar)], omurga=ad not in ("trapez", "gogus", "melek", "kurek"), ilk=next(a for a, _, _ in sorted(sum(kanal.values(), []))) , kapak=kz), open(f"{isk}/plan.json", "w"))
