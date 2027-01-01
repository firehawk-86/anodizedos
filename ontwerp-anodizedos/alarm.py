#!/usr/bin/env python3
"""alarm.py: the sound of team-ontmoet, made by calculation: overlay/usr/share/anodizedos/team/alarm.oga (needs numpy and ffmpeg).
A siren that sweeps up every SLAG seconds with a horn below it; at 4 s the light goes on, it runs down, and calm drums do the rest. The times are those of the program.
Loudness -24 LUFS: between the warning (-28) and the greeting (-18) of the sound theme of freedesktop."""
import os, re, subprocess
import numpy as np
UIT = os.path.dirname(os.path.abspath(__file__)) + "/../overlay/usr/share/anodizedos/team/alarm.oga"; ALARM, SLAG, OM, DUUR = .25, .625, 4, 8.3
r = 48000; n = int(DUUR * r); t = np.arange(n) / r; rs = np.random.default_rng(5770); s = np.zeros(n)
def zaag(freq, m=14):   # a saw tooth without tones above what fits
    fase = 2 * np.pi * np.cumsum(freq) / r; return sum(np.sin(k * fase) / k * (freq * k < 15000) for k in range(1, m + 1)) * .6
def trom(t0, kr, f0=95, duur=.9):
    k = int(t0 * r); x = np.arange(min(n - k, int(duur * r))) / r; s[k:k + len(x)] += kr * (np.sin(2 * np.pi * (f0 * .5 * x + f0 * .06 * (1 - np.exp(-x * 14)))) * np.exp(-x * 5) + .25 * rs.standard_normal(len(x)) * np.exp(-x * 60))
d = ((t - ALARM) % SLAG) / SLAG; aan = (t >= ALARM) * (t < OM)
al = .42 * zaag(np.where(aan, 520 * 2 ** (1.15 * d), 520)) * np.clip(d * 40, 0, 1) * np.clip((1 - d) * 14, 0, 1) * aan          # the siren
al += .34 * (zaag(np.full(n, 155.6)) + zaag(np.full(n, 207.7))) * np.clip(d * 60, 0, 1) * (d < .55) * np.clip((.55 - d) * 30, 0, 1) * aan   # the horn
al = np.tanh(al * 1.8) * .55
for dt, v in ((.11, .35), (.23, .2), (.37, .1)): k = int(dt * r); al[k:] += v * al[:-k] * (t[k:] < OM + .05)   # a large hall
x = np.clip(t - OM, 0, 1); al += .5 * np.tanh(1.5 * zaag(np.where(t >= OM, 760 * np.exp(-x * 4.2) + 40, 40))) * (t >= OM) * np.exp(-x * 3.6) * np.clip((1 - x) * 8, 0, 1)   # it runs down
for a in ((2.125, .9), (2.75, 1.1), (OM, 1.1, 70, 1.6), (5.35, .7, 110), (6.35, .55, 120), (6.6, .45, 130)): trom(*a)
k = int(6.35 * r); x = t[k:] - 6.35; s[k:] += .15 * sum(np.sin(2 * np.pi * f * x) for f in (220, 330, 440, 554.4)) / 2 * np.exp(-x * 1.2) * np.clip(x * 60, 0, 1)
k = OM * r; x = t[k:] - OM; s[k:] += .2 * rs.standard_normal(n - k) * np.exp(-x * 9); s = np.tanh((s + al) * np.clip((DUUR - t) * 4, 0, 1) * 1.05); s *= .85 / abs(s).max()
ff = lambda *a: subprocess.run(["ffmpeg", "-y", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(r), "-ac", "1", "-i", "-", *a], input=s.astype("<f4").tobytes(), stderr=subprocess.PIPE, check=True).stderr.decode()
s *= 10 ** ((-24 - float(re.findall(r"I: +(-[\d.]+) LUFS", ff("-af", "ebur128", "-f", "null", "-"))[-1])) / 20)
ff("-c:a", "libvorbis", "-b:a", "48k", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", UIT); print(os.path.getsize(UIT), "bytes, peak", round(float(abs(s).max()), 3))
