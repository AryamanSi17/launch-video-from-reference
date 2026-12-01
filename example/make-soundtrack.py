"""Synthesize the soundtrack (music + sound effects) for the launch film.
Everything is generated here from sine, saw and noise, so it is free to use.
Run: python3 make-soundtrack.py  ->  assets/audio/soundtrack.wav
"""
import os, wave
import numpy as np

SR = 48000
DUR = 66.0
BPM = 104
BEAT = 60 / BPM
N = int(SR * DUR)
rng = np.random.default_rng(3)
L = np.zeros(N); R = np.zeros(N)

def add(sig, t, pan=0.0, gain=1.0):
    i = int(t * SR)
    if i >= N: return
    sig = sig[: N - i] * gain
    L[i:i + len(sig)] += sig * (1 - max(0, pan))
    R[i:i + len(sig)] += sig * (1 + min(0, pan))

def env(n, a, d):
    e = np.ones(n)
    na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    nd = max(1, int(d * SR)); e[-nd:] *= np.linspace(1, 0, nd)
    return e

def lowpass(x, cut):
    a = np.exp(-2 * np.pi * cut / SR)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):  # small signals only
        acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y

def lp_fast(x, cut):
    # cheap two-pass moving average lowpass for long signals
    k = max(1, int(SR / cut))
    ker = np.ones(k) / k
    return np.convolve(np.convolve(x, ker, 'same'), ker, 'same')

def saw(f, n):
    t = np.arange(n) / SR
    return 2 * ((t * f) % 1) - 1

def hz(m): return 440 * 2 ** ((m - 69) / 12)

# chords (MIDI): Fmaj7, Am7, Dm9, Cadd9 -- two bars each
CH = [[53, 57, 60, 64], [57, 60, 64, 67], [50, 57, 60, 64], [48, 55, 62, 64]]
ROOT = [41, 45, 38, 36]
BAR = BEAT * 4

def pad(t0, notes, dur, g):
    n = int(dur * SR)
    s = sum(saw(hz(m) * d, n) for m in notes for d in (0.997, 1.003))
    s = lp_fast(s, 1400) * env(n, 0.6, 0.8)
    add(s / 8, t0, -0.2, g); add(s / 8, t0 + 0.012, 0.2, g)

def kick(t, g=1.0):
    n = int(0.35 * SR); tt = np.arange(n) / SR
    f = 50 + 110 * np.exp(-tt * 28)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
    add(s, t, 0, 0.9 * g)

def hat(t, g=1.0):
    n = int(0.05 * SR)
    s = np.diff(rng.standard_normal(n + 1)) * np.exp(-np.arange(n) / SR * 90)
    add(s, t, 0.3, 0.06 * g)

def clap(t, g=1.0):
    n = int(0.2 * SR)
    s = lp_fast(rng.standard_normal(n), 3000) * np.exp(-np.arange(n) / SR * 22)
    add(s, t, -0.1, 0.35 * g)

def bass(t, m, dur, g=1.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    s = (np.sin(2 * np.pi * hz(m) * tt) + 0.25 * saw(hz(m), n)) * env(n, 0.005, 0.06)
    add(s, t, 0, 0.32 * g)

def pluck(t, m, g=1.0, pan=0.0):
    n = int(0.4 * SR); tt = np.arange(n) / SR
    s = (np.sin(2 * np.pi * hz(m) * tt) + 0.3 * np.sin(4 * np.pi * hz(m) * tt)) * np.exp(-tt * 10)
    add(s, t, pan, 0.09 * g)

def whoosh(t, dur=0.5, g=1.0):
    n = int(dur * SR)
    x = rng.standard_normal(n)
    e = np.sin(np.linspace(0, np.pi, n)) ** 2
    s = lp_fast(x, 2500) * e
    add(s, t - dur * 0.6, -0.3, 0.5 * g); add(s[::-1] * 0.4, t - dur * 0.6, 0.3, 0.5 * g)

def impact(t, g=1.0):
    n = int(1.6 * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * (40 + 40 * np.exp(-tt * 6)) * tt) * np.exp(-tt * 2.5)
    s += lp_fast(rng.standard_normal(n), 900) * np.exp(-tt * 6) * 0.6
    add(s, t, 0, 0.7 * g)

def click(t, g=1.0):
    n = int(0.03 * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * 2200 * tt) * np.exp(-tt * 250)
    add(s, t, 0, 0.35 * g)

def pop(t, g=1.0, f=900):
    n = int(0.08 * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * (1 + 0.6 * np.exp(-tt * 60)) * tt) * np.exp(-tt * 45)
    add(s, t, rng.uniform(-0.5, 0.5), 0.12 * g)

# --- music arrangement
# intro: soft pad only (0 - 1.6), then hit
pad(0.0, CH[0], 1.8, 0.45)
impact(1.75, 0.8)
bar_i = 0
t = 1.8
while t < 63.6:
    c = bar_i % 4
    g = 0.7 if t < 4.4 else 1.0
    pad(t, CH[c], BAR * 2 + 0.6, 0.9 * g)
    t += BAR * 2; bar_i += 1
# final chord rings out
pad(63.6, CH[0] + [72], 2.4, 1.2)
impact(63.62, 0.6)

beat_t = 4.4
k = 0
while beat_t < 63.4:
    in_break = 61.2 <= beat_t < 62.3
    if not in_break:
        kick(beat_t, 1.0 if beat_t > 6.2 else 0.7)
        if beat_t > 6.2:
            hat(beat_t + BEAT / 2)
            hat(beat_t, 0.5)
        if beat_t > 13.2 and k % 2 == 1:
            clap(beat_t)
        c = int((beat_t - 1.8) / (BAR * 2)) % 4
        bass(beat_t, ROOT[c], BEAT * 0.45)
        bass(beat_t + BEAT / 2, ROOT[c] + (12 if k % 4 == 3 else 0), BEAT * 0.4, 0.8)
        if beat_t > 17.1:
            notes = CH[c] + [CH[c][1] + 12]
            for j in range(4):
                pluck(beat_t + j * BEAT / 4, notes[(k * 4 + j) % 5] + 12, 1.0 if beat_t < 55 else 1.2, 0.4 if j % 2 else -0.4)
    beat_t += BEAT; k += 1

# --- sound effects on visible actions
for t in [1.45, 12.95, 20.0, 30.2, 37.9, 47.0, 51.3, 57.0]:
    whoosh(t, 0.55)
for t in [3.0, 47.25]:
    impact(t, 0.5)
for t in [12.72, 56.75]:
    click(t)
for i in range(24):
    pop(24.85 + i * 0.065, 0.8, 700 + (i % 5) * 120)
for i in range(10):
    pop(57.1 + i * 0.03, 1.0, 600 + i * 50)
for i, tt in enumerate([44.1, 44.5, 44.9, 45.3]):
    pop(tt, 1.4, 1200)
pop(45.7, 1.4, 500)

mix = np.stack([L, R], 1)
# gentle fade in/out and normalize
fi = int(0.4 * SR); mix[:fi] *= np.linspace(0, 1, fi)[:, None]
fo = int(1.6 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix = np.tanh(mix / np.max(np.abs(mix)) * 1.4) * 0.85
os.makedirs('assets/audio', exist_ok=True)
with wave.open('assets/audio/soundtrack.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('wrote assets/audio/soundtrack.wav', DUR, 's')
