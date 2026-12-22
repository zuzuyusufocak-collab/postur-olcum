"""Açılış seslerinin ortak çalgıları: keçe piyano, cam tokmak, yaylı doku, yankı."""
import wave
import numpy as np

SR = 48000
SURE = 4.8
N = int(SR * SURE)
t = np.arange(N) / SR

NOTA = {"C": 0, "C#": 1, "D": 2, "E": 4, "F": 5, "F#": 6, "G": 7, "A": 9, "Bb": 10, "B": 11}


def hz(ad):
    """'A4' gibi bir nota adını frekansa çevirir."""
    return 440 * 2 ** ((NOTA[ad[:-1]] + 12 * (int(ad[-1]) + 1) - 69) / 12)


def bos():
    return np.zeros((2, N))


def ekle(kanal, ses, an, pan=0.0, guc=1.0):
    """Sesi verilen ana, sağ-sol konumuyla (pan -1..1) yerleştirir."""
    b = int(an * SR)
    n = min(ses.shape[-1], N - b)
    aci = (pan + 1) * np.pi / 4
    kanal[0, b:b + n] += ses[:n] * np.cos(aci) * guc
    kanal[1, b:b + n] += ses[:n] * np.sin(aci) * guc


def suz(x, alt, ust):
    """Yumuşak kenarlı bant süzgeci."""
    f = np.fft.rfftfreq(x.shape[-1], 1 / SR)
    f[0] = 1e-6
    k = 1 / np.sqrt(1 + (alt / f) ** 4) / np.sqrt(1 + (f / ust) ** 4)
    return np.fft.irfft(np.fft.rfft(x) * k, x.shape[-1])


def kece_piyano(f0, kuvvet, rng):
    """Keçe çekiçli piyano: hafif akortsuz üç tel, iki aşamalı sönme, çekiç dokunuşu."""
    sn = 3.4
    x = np.arange(int(sn * SR)) / SR
    y = np.zeros_like(x)
    for n in range(1, 25):
        f = n * f0 * np.sqrt(1 + 0.00035 * n * n)
        if f > 9000:
            break
        a = abs(np.sin(np.pi * n / 7.3)) / n ** 0.7 * np.exp(-f / (1000 + 2600 * kuvvet))
        sonme = 2.6 * (220 / f0) ** 0.45 / (1 + 0.28 * (n - 1))
        zarf = 0.75 * np.exp(-x / (sonme * 0.28)) + 0.25 * np.exp(-x / sonme)
        for sent in (-0.9, 0.1, 1.0):
            y += a / 3 * zarf * np.sin(2 * np.pi * f * 2 ** (sent / 1200) * x + rng.uniform(0, 0.6))
    y *= 1 - np.exp(-x / 0.004)
    dokunus = suz(rng.standard_normal(len(x)), 120, 700) * np.exp(-x / 0.018) * (1 - np.exp(-x / 0.002))
    y += dokunus * 0.10
    return y * kuvvet * np.clip((sn - x) / 0.3, 0, 1)


def cam_tokmak(f0, kuvvet, sonme=0.9):
    """Yumuşak tokmakla vurulan cam/metal çubuk; tiz kısımlar çabuk söner."""
    x = np.arange(int(2.4 * SR)) / SR
    y = np.zeros_like(x)
    for oran, a, d in ((1, 1, 1), (1.0015, 0.5, 1.2), (2.0, 0.22, 0.6), (3.93, 0.34 * kuvvet, 0.25), (9.1, 0.10 * kuvvet, 0.07)):
        if f0 * oran < 11000:
            y += a * np.exp(-x / (sonme * d * (600 / f0) ** 0.35)) * np.sin(2 * np.pi * f0 * oran * x)
    return y * (1 - np.exp(-x / 0.0025)) * kuvvet * np.clip((2.4 - x) / 0.3, 0, 1)


def yayli(notalar, zarf, parlaklik, rng, ust=6500):
    """Geniş yaylı/analog doku: her notada beş hafif akortsuz ses, zamanla açılan süzgeç."""
    y = bos()
    for ad in notalar:
        f0 = hz(ad)
        for v in range(5):
            sent = (v - 2) * 4.5 + rng.uniform(-1.2, 1.2)
            titre = 1.8 * np.sin(2 * np.pi * rng.uniform(4.2, 5.4) * t + rng.uniform(0, 6.28))
            faz = 2 * np.pi * np.cumsum(f0 * 2 ** ((sent + titre) / 1200)) / SR + rng.uniform(0, 6.28)
            ses = np.zeros(N)
            for n in range(1, 41):
                if n * f0 > ust:
                    break
                ses += np.sin(n * faz + rng.uniform(0, 6.28)) / n / np.sqrt(1 + (n * f0 / parlaklik) ** 4)
            ekle(y, ses, 0, pan=(v - 2) * 0.38, guc=1 / np.sqrt(f0 / 150))
    return y * zarf / len(notalar)


def hava(rng, tepe, son):
    """Nefes gibi yükselen çok hafif hava sesi."""
    y = bos()
    for k in range(2):
        g = rng.standard_normal(N)
        for i, (a, b) in enumerate(((300, 900), (900, 2400), (2400, 6000))):
            m = tepe - 0.5 + 0.25 * i
            y[k] += suz(g, a, b) * np.exp(-((t - m) / 0.42) ** 2) * 0.7 ** i
    return y * np.clip(t / 0.3, 0, 1) * np.clip((son - t) / 0.35, 0, 1)


def yanki(x, rng, sn, tiz=0.45):
    """Salon yankısı: tizler baslardan önce söner, sağ ve sol kanal birbirinden farklı."""
    n = int(sn * 1.3 * SR)
    r = np.arange(n) / SR
    m = 2 * (N + n)
    y = bos()
    for k in range(2):
        g = rng.standard_normal(n)
        ir = np.zeros(n)
        for a, b, oran in ((180, 500, 1.0), (500, 1600, 0.9), (1600, 4500, 0.65), (4500, 9000, tiz)):
            ir += suz(g, a, b) * 10 ** (-3 * r / (sn * oran))
        ir *= 1 - np.exp(-r / 0.012)
        ir = np.concatenate([np.zeros(int(0.018 * SR)), ir])
        ir /= np.sqrt((ir ** 2).sum())
        kaynak = 0.75 * x[k] + 0.25 * x[1 - k]
        y[k] = np.fft.irfft(np.fft.rfft(kaynak, m) * np.fft.rfft(ir, m), m)[:N]
    return y


def gecis(bas, tepe, son, sonme):
    """Yavaş yükselip yavaş sönen zarf."""
    y = np.sin(np.clip((t - bas) / (tepe - bas), 0, 1) * np.pi / 2) ** 2
    return y * np.exp(-np.maximum(t - son, 0) / sonme)


def bitir(x):
    """Son işlem: gereksiz bası al, ışıltı ekle, hafifçe sıkıştır, ucu yumuşak kapat."""
    x = np.stack([suz(k, 38, 13000) + 0.8 * suz(k, 2200, 13000) for k in x])  # tizlere biraz ışıltı
    x = x / np.abs(x).max()
    x = np.tanh(0.4 * x) / np.tanh(0.4)
    kapanis = np.cos(np.clip((t - 3.9) / (SURE - 3.9), 0, 1) * np.pi / 2) ** 2
    return x * kapanis * np.clip(t / 0.02, 0, 1) * 0.8


def yaz(yol, x):
    with wave.open(yol, "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes((np.clip(x.T, -1, 1) * 32767).astype("<i2").tobytes())
