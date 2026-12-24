# Uygulama ikonu ve Android açılış zemini: kömür zemin, bal rengi ölçüm halkası ve omurga.
# Depo kökünden çalıştırılır: python3 araclar/ikon/ikon.py   (numpy ve pillow gerekir)
import glob, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

def renk(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
def gecis(duraklar, t):
    k, r = [d[0] for d in duraklar], np.array([renk(d[1]) for d in duraklar])
    return np.stack([np.interp(t, k, r[:, i]) for i in range(3)], -1)
def resim(a): return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGB")

def zemin(S):
    y, x = np.mgrid[0:S, 0:S] / S
    c = gecis([(0, "#6a5b43"), (.5, "#443b2f"), (1, "#2a251f")], (x * .45 + y * .75) / 1.2)
    g = (np.clip(1 - np.hypot(x - .5, y - .47) / .42, 0, 1) ** 2 * .22)[..., None]
    return resim(c * (1 - g) + renk("#c08a2c") * g)

def maske(S, k):
    # k: amblemin boyutu (1 = ikonun tamamı)
    M = Image.new("L", (S, S), 0); d = ImageDraw.Draw(M)
    m, R, w = S / 2, .335 * S * k, .026 * S * k
    d.ellipse([m - R, m - R, m + R, m + R], outline=255, width=int(w))
    for i in range(1, 24):
        a, ana = i * math.pi / 12, i % 6 == 0
        r1, r2 = R - w * (2.6 if ana else 1.6), R - w * .9
        d.line([m + r1 * math.sin(a), m - r1 * math.cos(a), m + r2 * math.sin(a), m - r2 * math.cos(a)], fill=255, width=max(1, int(w * (.7 if ana else .38))))
    omur = []
    for i in range(10):
        t = i / 9
        omur.append((m + (-.075 + .12 * math.sin(t * math.pi * .95) - .03 * t) * S * k, m + (-.225 + t * .415) * S * k, (.024 + .011 * t) * S * k))
    d.line([p[:2] for p in omur], fill=255, width=int(.012 * S * k), joint="curve")
    for x, y, r in omur: d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    a = math.radians(58)
    d.line([*omur[0][:2], m + R * .86 * math.sin(a) * .98, m - R * .86 * math.cos(a)], fill=255, width=int(.013 * S * k))
    return M, omur

def amblem(S, k=1.0):
    """Saydam zeminde halka + omurga."""
    B = S * 2; M, omur = maske(B, k)
    isik = M.resize((B // 4, B // 4)).filter(ImageFilter.GaussianBlur(B * .012)).resize((B, B))
    c = Image.new("RGBA", (B, B), (255, 200, 90, 0)); c.putalpha(isik.point(lambda v: int(v * .5)))
    y, x = np.mgrid[0:B, 0:B] / B
    bal = resim(gecis([(0, "#fff0bd"), (.4, "#fbd36a"), (.75, "#f4c54f"), (1, "#e0a128")], (y - .15) / .7 + (x - .5) * .25)).convert("RGBA")
    bal.putalpha(M); c = Image.alpha_composite(c, bal)
    p = Image.new("RGBA", (B, B), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    for x, y, r in omur:
        q = r * .32; d.ellipse([x - r * .35 - q, y - r * .35 - q, x - r * .35 + q, y - r * .35 + q], fill=(255, 255, 240, 170))
    return Image.alpha_composite(c, p).resize((S, S), Image.LANCZOS)

def acilis(w, h):
    y, x = np.mgrid[0:h, 0:w]
    y = y / h; x = x / w
    c = gecis([(0, "#2d2822"), (.45, "#3d352a"), (1, "#211d19")], y)
    g = (np.clip(1 - np.hypot(x - .5, y - .37) / .5, 0, 1) ** 2 * .3)[..., None]
    return resim(c * (1 - g) + renk("#b0802c") * g)

if __name__ == "__main__":
    Z, A = zemin(1024), amblem(1024)
    tam = Image.alpha_composite(Z.convert("RGBA"), A).convert("RGB")
    kucuk = Image.alpha_composite(Z.convert("RGBA"), amblem(1024, .85)).convert("RGB")   # Android'in kırptığı kenarlar için küçük amblem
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
