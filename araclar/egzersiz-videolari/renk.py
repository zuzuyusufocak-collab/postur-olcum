"""Videoların mavi zeminini uygulamanın kömür ve bal renklerine çevirir. Depo kökünden:
  python3 araclar/egzersiz-videolari/renk.py <kaynak klasör> <hedef klasör>
Yalnızca mavi tonlar değişir; ten, saç ve altın omurga aynı kalır. Çevrilmiş videoya ikinci kez uygulanmaz.
(numpy, pillow ve ffmpeg gerekir)"""
import glob, os, subprocess, sys, tempfile
import numpy as np

def cevir(c):  # c: 0-1 arası (..., 3) RGB
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    mavi = np.clip(b - np.maximum(r, g), 0, 1)                 # rengin ne kadarı mavi
    pay = np.clip(mavi / .035, 0, 1)[..., None]
    isik = .30 * r + .50 * g + .20 * b
    ton = np.interp(isik, [0, .06, .2, .45, .65, 1], [0, .13, .24, .55, .72, 1])   # koyu zemin tam siyaha düşmesin
    doy = np.interp(isik, [0, .3, .6, .85, 1], [.14, .2, .24, .08, 0])
    sicak = np.stack([ton * (1 + doy * .62), ton * (1 + doy * .02), ton * (1 - doy * .85)], -1)
    return np.clip(c * (1 - pay) + sicak * pay, 0, 1)

def kup(yol, n=33):
    e = np.linspace(0, 1, n); b, g, r = np.meshgrid(e, e, e, indexing="ij")
    with open(yol, "w") as f:
        f.write(f"LUT_3D_SIZE {n}\n"); np.savetxt(f, cevir(np.stack([r, g, b], -1)).reshape(-1, 3), "%.5f")

if __name__ == "__main__":
    from PIL import Image
    kaynak, hedef = sys.argv[1:3]; os.makedirs(hedef, exist_ok=True)
    with tempfile.TemporaryDirectory() as g:
        kup(g + "/renk.cube")
        for y in sorted(glob.glob(kaynak + "/*.mp4")):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", y, "-vf", f"lut3d={g}/renk.cube,format=yuv420p", "-c:v", "libx264", "-crf", "23", "-preset", "medium",
                            "-c:a", "copy", "-movflags", "+faststart", os.path.join(hedef, os.path.basename(y))], check=True)
    for y in sorted(glob.glob(kaynak + "/*.jpg")):
        a = np.asarray(Image.open(y).convert("RGB")) / 255
        Image.fromarray((cevir(a) * 255).round().astype(np.uint8)).save(os.path.join(hedef, os.path.basename(y)), quality=86)
