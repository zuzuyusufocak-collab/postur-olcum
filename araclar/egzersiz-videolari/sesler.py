"""Bütün egzersizlerin cümlelerini seslendirir: python3 sesler.py <klasör> [egzersiz ...]"""
import sys, wave
import numpy as np
from supertonic import TTS
from egzersizler import EGZ
kl, sec = sys.argv[1], sys.argv[2:] or list(EGZ); t = TTS(auto_download=True); st = t.get_voice_style(voice_name="F1")
for ad in sec:
    for i, a in enumerate(EGZ[ad]["adim"]):
        w, _ = t.synthesize(a[0], voice_style=st, lang="tr", total_steps=16, speed=.95); w = np.asarray(w).reshape(-1)
        d = np.flatnonzero(abs(w) > .008); w = w[max(0, d[0] - 2000):d[-1] + 4000]          # baştaki ve sondaki sessizliği kırp
        with wave.open(f"{kl}/{ad}_{i}.wav", "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(44100); f.writeframes((np.clip(w, -1, 1) * 32767).astype("<i2").tobytes())
