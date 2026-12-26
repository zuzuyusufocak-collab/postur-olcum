"""Postür Ölçüm bildirim sesi: açılış sesinin son iki notası (La, Re), piyano ve cam.
Tamamı matematikle üretilir, hazır kayıt kullanılmaz. Çalgılar araclar/acilis-sesi/calgilar.py içinde.
Kullanım (numpy ve ffmpeg gerekir):
  python3 araclar/bildirim-sesi/ses_uret.py bildirim.wav
  ffmpeg -i bildirim.wav -b:a 160k android/app/src/main/res/raw/bildirim.mp3"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "acilis-sesi"))
import calgilar as s

SURE = 1.5  # saniye
rng = np.random.default_rng(11)

kuru = s.bos()
for ad, an, guc, yer in (("A5", 0.02, 0.42, -0.15), ("D6", 0.20, 0.46, 0.15)):  # nota, an, kuvvet, sağ-sol
    s.ekle(kuru, s.kece_piyano(s.hz(ad), guc, rng), an, yer)
    s.ekle(kuru, s.cam_tokmak(s.hz(ad), guc * 0.45, 0.6), an, -yer)

ses = kuru + s.yanki(kuru, rng, 0.9) * 0.30
# Telefon hoparlörünün veremediği basları at, süreye göre kes, sonunu yumuşak kapat
ses = np.stack([s.suz(k, 180, 13000) for k in ses])[:, :int(SURE * s.SR)]
r = np.arange(ses.shape[1]) / s.SR
ses *= np.cos(np.clip((r / SURE - 0.55) / 0.45, 0, 1) * np.pi / 2) ** 2
s.yaz(sys.argv[1], ses / np.abs(ses).max() * 0.8)
