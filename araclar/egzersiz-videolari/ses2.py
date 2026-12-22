"""Cümleleri plandaki saniyelere yerleştirip tek ses dosyası yapar."""
import json, subprocess, sys
kl, ad, plan, cik = sys.argv[1:5]; Z = json.load(open(plan)); n = len(Z["satir"])
gir = sum((["-i", f"{kl}/{ad}_{i}.wav"] for i in range(n)), []); f = [f"[{i}]adelay={int(t * 1000)}:all=1[a{i}]" for i, (t, _) in enumerate(Z["satir"])]
fc = ";".join(f) + ";" + "".join(f"[a{i}]" for i in range(n)) + f'amix={n}:normalize=0,apad=whole_dur={Z["son"]},loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100[o]'
subprocess.run(["ffmpeg", "-v", "error", "-y", *gir, "-filter_complex", fc, "-map", "[o]", "-t", str(Z["son"]), cik], check=True)
