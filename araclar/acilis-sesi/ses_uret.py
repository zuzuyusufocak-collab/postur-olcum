"""Postür Ölçüm yeni açılış sesi. Tamamı matematikle üretilir, hazır kayıt kullanılmaz.
Notaların zamanı acilis.js içindeki ZAMAN listesinden okunur; animasyon da aynı listeyi kullanır.
Kullanım (numpy ve ffmpeg gerekir):
  python3 araclar/acilis-sesi/ses_uret.py acilis.wav
  ffmpeg -i acilis.wav -b:a 160k ses/acilis.mp3"""
import json
import os
import re
import sys

import numpy as np

BURASI = os.path.dirname(os.path.abspath(__file__))
import calgilar as s

with open(os.path.join(BURASI, "..", "..", "acilis.js"), encoding="utf-8") as f:
    Z = json.loads(re.search(r"const ZAMAN = (\{.*?\});", f.read(), re.S).group(1))

rng = np.random.default_rng(11)
ARP = ("G3", "B3", "D4", "F#4", "A4", "B4", "D5")  # Sol majör 9: üst üste yumuşak üçlüler
DIK = Z["dik"]


def nota(kanal, ad, an, k, pan):
    """Keçe piyano, altında bir oktav yukarıdan çok hafif cam ışıltısı."""
    f = s.hz(ad)
    s.ekle(kanal, s.kece_piyano(f, k, rng), an, pan)
    s.ekle(kanal, s.cam_tokmak(2 * f, k * 0.22, 0.8), an, -pan * 0.6)


melodi, akor = s.bos(), s.bos()
for i, (ad, an) in enumerate(zip(ARP, Z["omurlar"])):
    nota(melodi, ad, an, 0.25 + 0.012 * i, -0.35 + 0.1 * i)
nota(melodi, "F#5", Z["bas"], 0.33, 0.3)

# Omurga dikleşir: Re majöre çözülme. Notalar 9 ms arayla, arp gibi açılır.
for i, (ad, k, p) in enumerate((("D3", 0.50, -0.3), ("A3", 0.42, -0.2), ("D4", 0.36, -0.05), ("F#4", 0.40, 0.1), ("A4", 0.38, 0.2), ("D5", 0.46, 0.0))):
    nota(akor, ad, DIK + 0.009 * i, k, p)
nota(melodi, "A5", Z["yazi"], 0.30, 0.25)
nota(melodi, "D6", Z["imza"], 0.24, -0.15)

once = s.gecis(0.0, 1.7, DIK - 0.25, 0.22)
sonra = s.gecis(DIK - 0.15, DIK + 0.45, DIK + 0.7, 0.9)
pad = s.yayli(["G3", "D4", "B4"], once, 1100, rng) * 0.24
pad += s.yayli(["D3", "A3", "D4", "F#4", "A4"], sonra, 1400, rng) * 0.36

kuru = melodi + akor
ses = kuru * 0.9 + pad + s.yanki(kuru + pad * 0.3, rng, 2.4) * 0.45
s.yaz(sys.argv[1], s.bitir(ses))
