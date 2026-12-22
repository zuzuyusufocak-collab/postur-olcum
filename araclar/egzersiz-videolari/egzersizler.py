"""Uygulamadaki egzersizlerin pozları, sahnesi ve anlatımı.
Her adım: (söylenen cümle, {kanal: hedef}, hareket süresi, sonrasında bekleme). Kanal 0-1 arası bir hareket oranıdır.
Vücut ekseni: x sol, y yukarı, z öne. Birim desimetredir."""
import numpy as np
from insan import eksen, birim, cerceve

ara = lambda a, b, k: a + (b - a) * k
V = lambda *a: np.array(a, float)
YON = (("L", 1), ("R", -1))
OMUR = ["root", "spine05", "spine04", "spine03", "spine02", "spine01", "neck01", "neck02", "neck03", "head"]

def egim(acilar): return {b: eksen([1, 0, 0], a) for b, a in zip(OMUR, acilar)}      # + öne, - arkaya
def karis(a, b, k): return [ara(x, y, k) for x, y in zip(a, b)]

class Poz:
    def __init__(s, I, d, kok=(0, 0, 0)): s.I, s.d, s.kok = I, d, V(*kok); [d.setdefault(f"pelvis.{y}", d["root"]) for y, _ in YON]; s.yenile()
    def yenile(s): s.I.poz(s.d, s.kok); return s
    def omuz(s, y, i, yukari=0, geri=0):          # köprücük ve kürek: yukarı ve geri dönüş (derece)
        R = s.d["spine01"]
        for b, m in (("clavicle", .45), ("shoulder01", 1)): s.d[f"{b}.{y}"] = R @ eksen([0, 0, 1], i * yukari * m) @ eksen([0, 1, 0], i * geri * m)
        return s.yenile()
    def kol(s, y, bilek, dirsek, parmak, isaret, kivir=(8, 14, 10)):
        """bilek: hedef nokta, dirsek: dirseğin baktığı yön, parmak: parmakların yönü, isaret: işaret parmağı tarafı."""
        I, i = s.I, dict(YON)[y]; el, Rf = I.kol_ik(s.d, y, V(*bilek), V(*dirsek))
        B = I.bas; r = cerceve(B[f"finger3-1.{y}"] - B[f"wrist.{y}"], B[f"finger2-1.{y}"] - B[f"finger5-1.{y}"])
        H = cerceve(V(*parmak), V(*isaret)) @ r.T; s.d[f"wrist.{y}"] = H
        eks = birim(I.R[f"lowerarm01.{y}"] @ np.zeros(3) + Rf @ (B[f"wrist.{y}"] - B[f"lowerarm01.{y}"])); D = H @ Rf.T    # bileğin burulmasının yarısını ön kola dağıt
        w = np.sqrt(max(0, 1 + np.trace(D))) / 2; q = V(D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]) / max(4 * w, 1e-6)
        bur = np.degrees(2 * np.arctan2(q @ eks, w)); bur = (bur + 180) % 360 - 180
        s.d[f"lowerarm02.{y}"] = eksen(eks, bur * .6) @ Rf; s.d[f"lowerarm01.{y}"] = eksen(eks, bur * .15) @ Rf
        p = birim(V(*parmak)); a = birim(V(*isaret) - p * (V(*isaret) @ p)); avuc = np.cross(a, p) * -i
        e = np.cross(p, avuc)
        for f in range(2, 6):
            at = H
            for j, bk in enumerate(kivir, 1): at = eksen(e, bk) @ at; s.d[f"finger{f}-{j}.{y}"] = at
        return s.yenile()
    def bacak(s, y, bilek, diz=(0, 0, 1), ayak=8, taban=0):
        """Ayak bileğini hedefe koyar, diz 'diz' yönüne bükülür. ayak: dışa dönüklük, taban: ayak ucunun eğimi."""
        I, i = s.I, dict(YON)[y]; a, b, c = (I.bas[f"{k}.{y}"] for k in ("upperleg01", "lowerleg01", "foot")); l1, l2 = np.linalg.norm(b - a), np.linalg.norm(c - b)
        k0 = I.P[f"upperleg01.{y}"]; u = V(*bilek) - k0; m = min(np.linalg.norm(u), (l1 + l2) * .9995); u = birim(u); q = V(*diz); q = birim(q - u * (q @ u))
        ko = (l1 * l1 + m * m - l2 * l2) / (2 * l1 * m); D = k0 + u * l1 * ko + q * l1 * np.sqrt(1 - ko * ko); F = k0 + u * m; L = V(1, 0, 0)
        cer = lambda v: cerceve(v, np.cross(v, L)); z = lambda v: cerceve(v, V(0, 0, 1))
        Ru = cer(D - k0) @ z(b - a).T; Rl = cer(F - D) @ z(c - b).T
        for n in ("upperleg01", "upperleg02"): s.d[f"{n}.{y}"] = Ru
        for n in ("lowerleg01", "lowerleg02"): s.d[f"{n}.{y}"] = Rl
        s.d[f"foot.{y}"] = eksen([0, 1, 0], i * ayak) @ eksen([1, 0, 0], taban); return s.yenile()

def ayakta(I, acilar, kok=(0, 0, 0), adim=(0, 0)):
    p = Poz(I, egim(acilar), kok)
    for (y, i), z in zip(YON, adim): b = I.bas[f"foot.{y}"]; p.bacak(y, (i * .95, b[1], b[2] + z))
    return p
def otur(I, acilar):
    p = Poz(I, egim(acilar))
    for y, i in YON: h = I.bas[f"upperleg01.{y}"]; p.bacak(y, (i * 1.25, OTUR_AYAK, h[2] + 3.95), (0, 1, .3), 6)
    return p
OTUR_AYAK = -3.8
def dizde(p, y, i, ek=(0, 0, 0)): return p.kol(y, V(i * 1.05, 1.42, 2.3) + V(*ek), (i * .8, -.5, -.9), (-i * .25, -.12, 1), (-i, 0, -.2))
def sark(p, y, i, z=.25): o = p.I.P[f"upperarm01.{y}"]; return p.kol(y, (o[0] + i * .75, o[1] - 4.45, o[2] + z), (i * .3, 0, -1), (i * .02, -1, .12), (0, .1, 1), (14, 20, 14))

# --- 1. Çene içe çekme ---
def cene(I, k):
    p = otur(I, karis([-5, -5, -5, -3, 3, 11, 30, 34, 22, 0], [-5, -5, -5, -4, 0, 6, 12, 6, 0, 3], k["c"]))
    for y, i in YON: p.omuz(y, i, 0, 4 * k["c"]); dizde(p, y, i)
    return p
# --- 2. Derin boyun fleksör (sırtüstü) ---
def fleksor(I, k):
    c, h = k["c"], k["h"]
    def kur(b): return egim([0, 0, 0, 0, -1, -3, b - 3 + 3 * h, b + 7 * h, b + 3 + 11 * h, -4 + 11 * c + 9 * h])
    if not hasattr(I, "_yat"):                  # baş yere değene kadar boynu geri al
        def fark(b): Poz(I, kur(b)); q = I.parca_ad("sac"); g = I.parca_ad("kiyafet"); return I.giydir(q.pos, q.W)[:, 2].min() - I.giydir(g.pos, g.W)[:, 2].min()
        kk = dict(k); c, h = 0, 0; a, b = -45, 20
        for _ in range(14): m = (a + b) / 2; a, b = (m, b) if fark(m) < 0 else (a, m)
        I._yat = (a + b) / 2; c, h = kk["c"], kk["h"]
    p = Poz(I, kur(I._yat))
    for y, i in YON:
        p.bacak(y, (i * .95, -4.1, I._taban + 1.0 if hasattr(I, "_taban") else .1), (0, 0, 1), 4, 90); sark(p, y, i, -.3); o = I.P[f"upperarm01.{y}"]
        p.kol(y, (o[0] + i * 1.1, o[1] - 4.3, -.45), (i * 1, 0, -.4), (i * .1, -1, 0), (-i, 0, 0), (6, 8, 6))
    return p
# --- 3. Üst trapez germe ---
def trapez(I, k):
    p0 = karis([-5, -5, -5, -3, 2, 6, 12, 10, 6, 0], [-5, -5, -5, -3, 1, 5, 10, 8, 6, 2], abs(k["e"]))
    e, h, t = k["e"], k["h"], k["t"]; tar = 1 if k["y"] < .5 else -1       # tar=1: baş sola eğilir, sağ taraf gerilir
    p = otur(I, p0)
    for b, m in (("neck01", .3), ("neck02", .6), ("neck03", .85), ("head", 1)):
        p.d[b] = eksen([0, 0, 1], -tar * (29 + 5 * k["b"]) * e * m) @ eksen([0, 1, 0], tar * 12 * e * m) @ eksen([1, 0, 0], 13 * e * m) @ p.d[b]
    p.yenile()
    for y, i in YON:
        if i == -tar:                           # gerilen taraf: el oturağın kenarını tutar
            p.omuz(y, i, -6 * t); a = V(i * 1.05, 1.42, 2.3); c = V(i * 2.25, .42, .75)
            p.kol(y, ara(a, c, t) + V(i * .9, .5, 0) * np.sin(np.pi * t), ara(V(i * .8, -.5, -.9), V(i * .5, 0, -1), t), ara(V(-i * .25, -.12, 1), V(-i * .1, -1, .15), t), ara(V(-i, 0, -.2), V(-i * .15, .1, 1), t), tuple(ara(V(8, 14, 10), V(24, 34, 20), t)))
        else:                                   # diğer el başın üstünden karşı yana uzanır
            p.omuz(y, i, 24 * h, 0); H = I.R["head"]; b = I.P["head"] + H @ V(i * .35, 1.62, .55); a = V(i * 1.05, 1.42, 2.3)
            yol = V(i * 1.6, .2, 1.9) * np.sin(np.pi * h)
            p.kol(y, ara(a, b, h) + yol, ara(V(i * .8, -.5, -.9), V(i * 1, .35, .25), h), ara(V(-i * .25, -.12, 1), H @ V(-i, -.42, .0), h), ara(V(-i, 0, -.2), H @ V(0, .1, -1), h))
    return p
# --- 4. Göğüs germe (kapı) ---
KAPI_Z = 1.35
def gogus(I, k):
    f, h = k["f"], k["h"]; p = ayakta(I, karis([0, 0, 0, 0, 2, 3, 4, 2, 0, 0], [3, 2, 1, 0, -1, -3, 0, 0, 0, 0], f), (0, -.12 - .28 * f, -.35 + 1.55 * f), (1.9, -.8))
    for y, i in YON:
        p.omuz(y, i, 16 * h, ara(-6, 16, f) * h); o = I.P[f"upperarm01.{y}"]; B = I.bas; l1 = np.linalg.norm(B[f"lowerarm01.{y}"] - B[f"upperarm01.{y}"]); l2 = np.linalg.norm(B[f"wrist.{y}"] - B[f"lowerarm01.{y}"])
        ez = KAPI_Z - .42; ey = o[1] + .0; dz = ez - o[2]; ex = o[0] + i * np.sqrt(max(l1 * l1 - dz * dz, .1)); H = V(ex, ey + l2, KAPI_Z - .3)
        A = V(o[0] + i * .75, o[1] - 4.45, o[2] + .25); hedef = ara(A, H, h) + V(i * .9, 0, .9) * np.sin(np.pi * h)
        dirsek = V(ex, ey, ez) - (o + H) / 2
        p.kol(y, hedef, ara(V(i * .5, 0, -1), dirsek, h) + V(i * .8, -.3, 0) * np.sin(np.pi * h), ara(V(i * .02, -1, .12), V(0, 1, .06), h) + V(i * .2, 0, 1) * np.sin(np.pi * h), ara(V(0, .1, 1), V(-i, 0, 0), h) + V(-i * .6, .3, 0) * np.sin(np.pi * h), tuple(ara(V(14, 20, 14), V(4, 6, 4), h)))
    return p
# --- 5. Yüzüstü sırt kaldırma ---
def yuzustu(I, k):
    h = k["h"]; p = Poz(I, egim(karis([0, 0, 0, -1, -2, -3, -3, 1, 3, 9], [0, 0, -1, -4, -9, -13, -13, -10, -8, -3], h)))
    for y, i in YON:
        b = I.bas[f"foot.{y}"]; p.bacak(y, (i * .9, b[1], b[2] - .1), (0, 0, 1), 4, 52)
        p.omuz(y, i, -2, 14 * h); o = I.P[f"upperarm01.{y}"]; p.kol(y, (o[0] + i * .95, o[1] - 4.4, o[2] + ara(.75, .1, h)), (i * 1, 0, -.6), (i * .05, -1, .05), (i, 0, .1), (6, 8, 6))
    return p
# --- 6. Kürek sıkıştırma ---
def kurek(I, k):
    c = k["c"]; p = otur(I, karis([-4, -4, -4, -2, 4, 10, 16, 14, 8, 2], [-4, -4, -4, -4, 0, 3, 7, 6, 4, 2], c))
    for y, i in YON:
        p.omuz(y, i, ara(5, -7, c), ara(-2, 23, c)); o = I.P[f"upperarm01.{y}"]
        p.kol(y, (o[0] + i * ara(.35, .75, c), o[1] - ara(2.5, 2.35, c), o[2] + ara(2.55, 1.15, c)), (i * ara(.35, .5, c), -.35, -1), (-i * .08, .05, 1), (0, 1, 0), (38, 60, 40))
    return p
# --- 7. Duvar melekleri ---
def melek(I, k):
    u, h = k["u"], k["h"]; p = ayakta(I, [0, 0, 0, 0, -1, -2, -9, -12, -10, 2])
    for y, i in YON:
        p.omuz(y, i, ara(0, ara(6, 32, u), h), 10 * h); o = I.P[f"upperarm01.{y}"]; B = I.bas; l1 = np.linalg.norm(B[f"lowerarm01.{y}"] - B[f"upperarm01.{y}"]); l2 = np.linalg.norm(B[f"wrist.{y}"] - B[f"lowerarm01.{y}"])
        a1, a2 = np.radians(ara(-32, 48, u)), np.radians(ara(76, 66, u)); z = I._duvar + .42 if hasattr(I, "_duvar") else -.6      # W -> Y
        E = o + V(i * np.cos(a1), np.sin(a1), 0) * l1; E[2] = z; H = E + V(i * np.cos(a2), np.sin(a2), 0) * l2; H[2] = z - .05
        A = V(o[0] + i * .75, o[1] - 4.45, o[2] + .25); s = np.sin(np.pi * h)
        p.kol(y, ara(A, H, h) + V(i * 1.3, 0, .6) * s, ara(V(i * .5, 0, -1), E - (o + H) / 2, h), ara(V(i * .02, -1, .12), V(i * np.cos(a2), np.sin(a2), 0), h) + V(i * 1.2, 0, .3) * s, ara(V(0, .1, 1), V(-i * np.sin(a2), np.cos(a2), 0), h) + V(0, .6, .3) * s, tuple(ara(V(14, 20, 14), V(4, 6, 4), h)))
    return p
# --- 8. Duruş farkındalığı ---
def durus(I, k):
    c = k["c"]; p = otur(I, karis([-13, -9, -2, 9, 22, 34, 48, 46, 34, 12], [-3, -3, -4, -4, 0, 4, 9, 7, 4, 0], c))
    for y, i in YON:
        p.omuz(y, i, ara(4, -3, c), ara(-12, 8, c)); p.kol(y, (i * .95, MASA + .33, 3.95), (i * .7, -.8, -.5), (-i * .12, -.05, 1), (-i, 0, 0), (12, 22, 14))
    return p
MASA = 1.95

ALTIN, BEYAZ = "#ffd88a", "#e6ecff"
SERVIKAL, TORASIK = list(range(17, 23)), list(range(5, 17))
EGZ = {
 "cene": dict(poz=cene, kanal=dict(c=0), kamera=(10, 27, 5.0, 1.75, 1.2), sahne=["yer", "sandalye"], altin=SERVIKAL, kapak=("c", 1),
  etiket=[("Çene geriye", 238, 118, "cene", ALTIN), ("Bakış karşıda", 238, 66, "goz", BEYAZ)], ok=[[(-1.2, 6.0, 4.0), (-1.2, 6.0, 3.4), (-1.2, 6.0, 2.75)]],
  adim=[("Sandalyeye dik oturun ve karşıya bakın.", {}, 0, .3), ("Başınızı eğmeden, çenenizi geriye doğru kaydırın.", {"c": 1}, 2.2, .3, 0), ("Beş saniye tutun.", {}, 0, 1.2),
        ("Yavaşça bırakın.", {"c": 0}, 1.6, .4), ("Tekrar, çenenizi geriye çekin.", {"c": 1}, 2, .8, 0), ("Ve bırakın.", {"c": 0}, 1.6, .4), ("Bu hareketi on kez tekrarlayın. Ağrı ya da baş dönmesi olursa durun.", {}, 0, .4)]),
 "fleksor": dict(poz=fleksor, kanal=dict(c=0, h=0), yatis=-90, kamera=(8, 27, 1.7, -4.4, 3.2), sahne=["yer", "mat"], altin=SERVIKAL, kapak=("h", 1),
  etiket=[("Çene içeride", 196, 62, "cene", ALTIN), ("Omuzlar yerde", 196, 92, "omuz", BEYAZ)], ok=[],
  adim=[("Sırtüstü yatın, dizlerinizi bükün.", {}, 0, .3), ("Çenenizi hafifçe içeri çekin.", {"c": 1}, 1.6, .3), ("Başınızı yerden bir iki santim kaldırın.", {"h": 1}, 1.8, .3), ("On saniye tutun. Boynunuzun önü sertleşmesin.", {}, 0, .6),
        ("Başınızı yavaşça yere bırakın.", {"h": 0}, 1.8, .2), ("Tekrar, çene içeride, başınızı kaldırın.", {"h": 1}, 2, .8), ("Ve yavaşça bırakın.", {"h": 0}, 1.8, .4), ("Bu hareketi sekiz kez tekrarlayın. Ağrı hissederseniz durun.", {"c": 0}, 1.2, .4)]),
 "trapez": dict(poz=trapez, kanal=dict(t=0, h=0, e=0, b=0, y=0), kamera=(82, 36, 3.6, .8, 1.6), sahne=["yer", "sandalye"], altin=[], kapak=("e", 1),
  etiket=[("Gerilme burada", 12, 92, "trap", ALTIN), ("El oturakta", 8, 208, "tutan", BEYAZ)], ok=[], parla="trap", tek=1,
  adim=[("Dik oturun. Bir elinizle oturağı tutun.", {"t": 1}, 1.8, .3), ("Diğer elinizi başınızın üzerine koyun.", {"h": 1}, 2.2, .2), ("Başınızı yana eğin ve hafifçe öne döndürün.", {"e": 1}, 2.4, .3), ("Elinizle baskıyı hafifçe artırın.", {"b": 1}, 1.4, .3), ("Otuz saniye tutun.", {}, 0, 1),
        ("Yavaşça başlangıca dönün.", {"e": 0, "b": 0}, 2, .1), ("Şimdi diğer taraf.", {"h": 0, "t": 0}, 1.8, .1), ("Bir elinizle oturağı tutun, diğerini başınıza koyun.", {"y": 1, "t": 1, "h": 1}, 2.4, .2), ("Başınızı yana eğin ve tutun.", {"e": 1, "b": 1}, 2.4, 1), ("Yavaşça dönün. Her iki tarafta üç kez tekrarlayın.", {"e": 0, "b": 0}, 2, .5)]),
 "gogus": dict(poz=gogus, kanal=dict(h=0, f=0), kamera=(62, 64, .3, 2.7, 4), sahne=["yer", "kapi"], altin=[], kapak=("f", 1), parla="gogus",
  etiket=[("Göğüste gerilme", 208, 136, "gogus", ALTIN), ("Kollar omuz hizasında", 208, 108, "dirsek", BEYAZ)], ok=[],
  adim=[("Kapı aralığında durun, bir adım öne çıkın.", {}, 0, .3), ("Kollarınızı omuz hizasında kapı kasasına dayayın.", {"h": 1}, 2.4, .3), ("Gövdenizi yavaşça öne doğru ilerletin.", {"f": 1}, 2.6, .3), ("Göğsünüzün önünde gerilme hissedin. Otuz saniye tutun.", {}, 0, .8),
        ("Yavaşça geri dönün.", {"f": 0}, 2.2, .3), ("Tekrar öne ilerleyin ve tutun.", {"f": 1}, 2.4, 1), ("Ve geri dönün.", {"f": 0}, 2.2, .3), ("Bu hareketi üç kez tekrarlayın. Ağrı hissederseniz durun.", {}, 0, .4)]),
 "yuzustu": dict(poz=yuzustu, kanal=dict(h=0), yatis=90, kamera=(10, 52, 1.6, -.6, 7), sahne=["yer", "mat", "havlu"], altin=TORASIK, kapak=("h", 1),
  etiket=[("Göğüs birkaç santim kalkar", 150, 78, "gogusY", ALTIN), ("Bel çukurlaşmaz", 60, 108, "bel", BEYAZ)], ok=[],
  adim=[("Yüzüstü yatın, alnınızı havluya koyun.", {}, 0, .3), ("Başınızı ve göğsünüzü birkaç santim kaldırın.", {"h": 1}, 2.2, .2), ("Üç saniye tutun. Bakışınız yerde kalsın.", {}, 0, .5), ("Yavaşça yere dönün.", {"h": 0}, 2, .3),
        ("Tekrar kaldırın. Belinizi çukurlaştırmayın.", {"h": 1}, 2.2, .8), ("Ve yavaşça bırakın.", {"h": 0}, 2, .3), ("Bu hareketi sekiz on kez tekrarlayın. Ağrı hissederseniz durun.", {}, 0, .4)]),
 "kurek": dict(poz=kurek, kanal=dict(c=0), kamera=(-62, 34, 3.6, 1.7, 2.6), sahne=["yer", "tabure"], altin=[], kapak=("c", 1), kurek=1,
  etiket=[("Kürek kemikleri yaklaşır", 198, 40, "kurek", ALTIN), ("Omuzlar aşağıda", 244, 74, "omuzR", BEYAZ)], ok=[],
  adim=[("Dik oturun, dirseklerinizi bükün.", {}, 0, .3), ("Omuzlarınızı kulaklarınızdan uzak tutun.", {}, 0, .2), ("Kürek kemiklerinizi geriye ve aşağıya doğru birbirine yaklaştırın.", {"c": 1}, 2.6, .2), ("Beş saniye tutun.", {}, 0, 1.2), ("Yavaşça bırakın.", {"c": 0}, 1.8, .4),
        ("Tekrar sıkıştırın.", {"c": 1}, 2, .9), ("Ve bırakın.", {"c": 0}, 1.8, .4), ("Bu hareketi on kez tekrarlayın. Ağrı hissederseniz durun.", {}, 0, .4)]),
 "melek": dict(poz=melek, kanal=dict(h=0, u=0), kamera=(76, 71, 1.1, .3, 3), sahne=["yer", "duvar"], altin=[], kapak=("u", .5),
  etiket=[("Kollar duvarda", 6, 152, "dirsekR", ALTIN)], ok=[],
  adim=[("Sırtınızı, başınızı ve kalçanızı duvara dayayın.", {}, 0, .3), ("Kollarınızı dirseklerden bükerek duvara yaslayın.", {"h": 1}, 2.4, .3), ("Kollarınızı duvardan ayırmadan yukarı kaydırın.", {"u": 1}, 3, .4), ("Duvarla teması kaybetmeden geri indirin.", {"u": 0}, 2.8, .3),
        ("Tekrar yukarı kaydırın.", {"u": 1}, 2.8, .3), ("Ve geri indirin.", {"u": 0}, 2.6, .4), ("Bu hareketi on kez tekrarlayın. Ağrı hissederseniz durun.", {}, 0, .4)]),
 "durus": dict(poz=durus, kanal=dict(c=0, m=0), kamera=(12, 50, 1.45, 3.1, 3), sahne=["yer", "sandalye", "masa"], altin=TORASIK + SERVIKAL, kapak=("c", 1),
  etiket=[("Sırt dik", 12, 70, "sirt", ALTIN), ("Baş gövdenin üzerinde", 192, 14, "bas", BEYAZ)], ok=[],
  adim=[("Çalışırken fark etmeden öne çökeriz.", {}, 0, .4), ("Göğüs kemiğinizi hafifçe yukarı kaldırın.", {"c": .6}, 2, .2), ("Omuzlarınızı geriye ve aşağıya alın.", {"c": .85}, 1.6, .2), ("Başınızı gövdenizin üzerine getirin.", {"c": 1}, 1.6, .2), ("Ekranı göz hizasına alın.", {"m": 1}, 1.8, .6),
        ("Gün içinde saatte bir duruşunuzu böyle düzeltin.", {}, 0, .6)]),
}
