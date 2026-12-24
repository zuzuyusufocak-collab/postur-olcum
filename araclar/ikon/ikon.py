# Uygulama ikonu ve Android açılış zemini: kömür zeminde bal rengi omurga ve açık renk baş.
# Depo kökünden çalıştırılır: python3 araclar/ikon/ikon.py   (numpy ve pillow gerekir)
import glob, math
import numpy as np
from PIL import Image, ImageChops, ImageDraw

def renk(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
def gecis(duraklar, t):
    k, r = [d[0] for d in duraklar], np.array([renk(d[1]) for d in duraklar])
    return np.stack([np.interp(t, k, r[:, i]) for i in range(3)], -1)
def resim(a): return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGB")

# Figür 1024 birimlik kareye göre yazılıdır. Baş: (x, y, yarıçap). Omurlar: (x, y, genişlik, kalınlık, eğim derecesi).
BAS = (572, 240, 88)
OMURLAR = [(537, 396, 212, 70, 11.8), (500, 497, 235, 72, 10.6), (479, 598, 258, 75, 2.8), (486, 699, 281, 78, -7.1), (517, 800, 304, 80, -12.1)]

def zemin(S):
    y = (np.mgrid[0:S, 0:S][0] + .5) / S
    return resim(gecis([(0, "#4a4034"), (1, "#2b2620")], y))

def amblem(S, k=1.0):
    """Saydam zeminde baş + omurga. k: figürün boyutu (1 = ikondaki asıl boyu)."""
    B = S * 4; o = B / 1024 * k; yer = lambda x, y: (B / 2 + (x - 512) * o, B / 2 + (y - 512) * o)
    M = Image.new("L", (B, B), 0); d = ImageDraw.Draw(M)
    for x, y, en, kal, egim in OMURLAR:
        a = math.radians(egim); u, v = math.cos(a) * (en - kal) / 2, math.sin(a) * (en - kal) / 2; r = kal / 2 * o
        p, q = yer(x - u, y - v), yer(x + u, y + v); n = (-math.sin(a) * r, math.cos(a) * r)
        d.polygon([(p[0] + n[0], p[1] + n[1]), (q[0] + n[0], q[1] + n[1]), (q[0] - n[0], q[1] - n[1]), (p[0] - n[0], p[1] - n[1])], fill=255)
        for e in (p, q): d.ellipse([e[0] - r, e[1] - r, e[0] + r, e[1] + r], fill=255)
    H = Image.new("L", (B, B), 0); x, y = yer(*BAS[:2]); r = BAS[2] * o
    ImageDraw.Draw(H).ellipse([x - r, y - r, x + r, y + r], fill=255)
    M, H = (m.resize((S, S), Image.LANCZOS) for m in (M, H))
    y = ((np.mgrid[0:S, 0:S][0] + .5) / S - .5) / k + .5
    c = resim(gecis([(.195, "#ffdc85"), (.82, "#edb23a")], y))
    c.paste(Image.new("RGB", (S, S), "#fff4d6"), mask=H.point(lambda v: 255 if v else 0))
    c = c.convert("RGBA"); c.putalpha(ImageChops.lighter(M, H)); return c

def bildirim():
    """Bildirim çubuğundaki tek renk simge: aynı figür, 24 birimlik karede."""
    o = 20 / 696; X, Y = lambda x: 12 + (x - 509) * o, lambda y: 12 + (y - 497) * o
    x, y, r = X(BAS[0]), Y(BAS[1]), BAS[2] * o
    s = ['<?xml version="1.0" encoding="utf-8"?>', "<!-- Bildirim çubuğundaki küçük simge: uygulama ikonundaki figür (Android bunu tek renk, beyaz gösterir). araclar/ikon/ikon.py üretir. -->",
         '<vector xmlns:android="http://schemas.android.com/apk/res/android"', '    android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">',
         f'    <path android:fillColor="#FFFFFFFF" android:pathData="M{x - r:.2f},{y:.2f}a{r:.2f},{r:.2f} 0,1 0,{2 * r:.2f} 0a{r:.2f},{r:.2f} 0,1 0,{-2 * r:.2f} 0z" />']
    for x, y, en, kal, egim in OMURLAR:   # kalın, yuvarlak uçlu kısa çizgiler
        kal *= .92; a = math.radians(egim); u, v = math.cos(a) * (en - kal) / 2, math.sin(a) * (en - kal) / 2
        s.append(f'    <path android:strokeColor="#FFFFFFFF" android:strokeWidth="{kal * o:.2f}" android:strokeLineCap="round" android:pathData="M{X(x - u):.2f},{Y(y - v):.2f}L{X(x + u):.2f},{Y(y + v):.2f}" />')
    return "\n".join(s + ["</vector>", ""])

def acilis(w, h):
    y, x = np.mgrid[0:h, 0:w]
    y = y / h; x = x / w
    c = gecis([(0, "#2d2822"), (.45, "#3d352a"), (1, "#211d19")], y)
    g = (np.clip(1 - np.hypot(x - .5, y - .37) / .5, 0, 1) ** 2 * .3)[..., None]
    return resim(c * (1 - g) + renk("#b0802c") * g)

if __name__ == "__main__":
    Z, A = zemin(1024), amblem(1024)
    tam = Image.alpha_composite(Z.convert("RGBA"), A).convert("RGB")
    kucuk = Image.alpha_composite(Z.convert("RGBA"), amblem(1024, .92)).convert("RGB")   # kenarları kırpılan ikonlar için biraz küçük figür
    kucultme = lambda m, s: m.resize((s, s), Image.LANCZOS)
    Z.save("assets/icon-background.png"); A.save("assets/icon-foreground.png"); tam.save("assets/icon-only.png")
    kucultme(tam, 192).save("icons/icon-192.png"); kucultme(tam, 512).save("icons/icon-512.png")
    kucultme(tam, 180).save("icons/apple-touch-icon.png"); kucultme(kucuk, 512).save("icons/icon-maskable-512.png")
    for y in ("assets/splash.png", "assets/splash-dark.png", *glob.glob("android/app/src/main/res/drawable*/splash.png")):
        acilis(*Image.open(y).size).save(y)
    for y in glob.glob("android/app/src/main/res/mipmap-*/ic_launcher*.png"):
        eski = Image.open(y); s = eski.size[0]
        if y.endswith("background.png"): yeni = kucultme(Z, s)
        elif y.endswith("foreground.png"): yeni = kucultme(A, s)
        else: yeni = kucultme(tam, s).convert("RGBA"); yeni.putalpha(eski.convert("RGBA").getchannel("A"))   # köşe biçimi aynı kalsın
        yeni.save(y)
    open("android/app/src/main/res/drawable/ic_bildirim.xml", "w", encoding="utf-8").write(bildirim())
