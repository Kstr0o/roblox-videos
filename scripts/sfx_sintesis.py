"""Sounds of our own, made with numpy (24/12): nobody else's recordings, so they need no credit.
Run: python scripts/sfx_sintesis.py  -> sfx/extra/{yawn,bigyawn,snore,roar,rumble,glass,quack,creak}.wav (48 kHz, mono)."""
import os, wave
import numpy as np
SR = 48000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sfx", "extra")
rng = np.random.default_rng(7)

def band(x, lo, hi):
    """smooth band-pass through the spectrum"""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** 6) / np.sqrt(1 + (f / hi) ** 6)
    return np.fft.irfft(X * g, len(x))

def env(n, pts):
    """piecewise envelope: [(seconds, value)] with smooth joints"""
    t = np.arange(n) / SR; a, v = zip(*pts)
    return np.interp(t, a, v)

def sweep(x, points, q=2.2):
    """resonance that moves: the noise passes through a few bands that cross-fade along the path of the centre"""
    n = len(x); t = np.arange(n) / SR; c = np.interp(t, *zip(*points)); cs = np.geomspace(min(p[1] for p in points) * 0.8, max(p[1] for p in points) * 1.25, 14); out = np.zeros(n)
    for k in cs:
        out += band(x, k / q ** 0.5, k * q ** 0.5) * np.exp(-(np.log(c / k) / 0.16) ** 2)
    return out

def voice(n, f0, formants, breath=0.25, jitter=0.012):
    """a throat: a buzz at the pitch f0(t) through moving formants, with air on top"""
    t = np.arange(n) / SR; f = np.interp(t, *zip(*f0)); wob = np.cumsum(rng.standard_normal(n)); wob = band(wob, 2, 14); wob /= np.abs(wob).max() + 1e-9
    ph = 2 * np.pi * np.cumsum(f * (1 + jitter * wob)) / SR; saw = sum(np.sin(k * ph) / k ** 1.25 for k in range(1, 26)); src = saw * (1 - breath) + band(rng.standard_normal(n), 200, 7000) * breath * 1.6
    out = sum(sweep(src, p, 1.5) * g for p, g in formants)
    return out

def norm(x, peak=0.7):
    x = x - x.mean(); k = int(0.004 * SR); x[:k] *= np.linspace(0, 1, k); x[-k * 6:] *= np.linspace(1, 0, k * 6); return x / (np.abs(x).max() + 1e-9) * peak

def yawn(sec, f0, scale, breath, inhale=0.3):
    """a breath in, then a throat that opens (o - a) and closes (o - m) while the pitch goes up and slides down"""
    n = int(sec * SR); s = sec; i = inhale * s; t = np.arange(n) / SR
    f = np.interp(t, [0, i, i + (s - i) * 0.22, i + (s - i) * 0.55, s], [f0, f0 * 1.05, f0 * 1.5, f0 * 1.15, f0 * 0.62]); wob = band(np.cumsum(rng.standard_normal(n)), 3, 11); wob /= np.abs(wob).max() + 1e-9; f = f * (1 + 0.014 * wob + 0.006 * np.sin(2 * np.pi * 5.2 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    # every harmonic takes its level from the moving formants, so the vowel is clear whatever the pitch
    o = np.interp(t, [0, i, i + (s - i) * 0.3, i + (s - i) * 0.6, s], [0.25, 0.3, 1, 0.75, 0.05]); F = [((330 + 480 * o) * scale, 95 * scale, 1.0), ((820 + 480 * o) * scale, 130 * scale, 0.7), ((2350 + 250 * o) * scale, 210 * scale, 0.22), (3450 * scale, 300 * scale, 0.1)]
    gain = lambda h: sum(g / np.sqrt(1 + ((h - c) / w) ** 2) for c, w, g in F); v = np.zeros(n)
    for k in range(1, int(5200 * scale / (f0 * 0.62)) + 1):
        h = k * f; v += np.sin(ph * k + k * 0.7) * gain(h) / k ** 0.35 * (h < 9000)
    v *= env(n, [(0, 0), (i, 0), (i + (s - i) * 0.12, 0.6), (i + (s - i) * 0.3, 1), (i + (s - i) * 0.62, 0.6), (i + (s - i) * 0.9, 0.16), (s, 0)])
    nz = rng.standard_normal(n); path = [(0, 900 * scale), (i, 1700 * scale), (i + (s - i) * 0.4, 1300 * scale), (s, 700 * scale)]; air = sweep(nz, path, 2.4); air /= np.abs(air).max()
    air *= env(n, [(0, 0), (i * 0.35, 0.5), (i * 0.85, 1), (i * 1.08, 0.3), (i + (s - i) * 0.35, 0.7), (i + (s - i) * 0.8, 0.6), (s, 0)])
    return v / np.abs(v).max() + air * breath

def snore():
    n = int(2.2 * SR); t = np.arange(n) / SR; rate = np.interp(t, [0, 0.9], [27, 21]); fl = (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(rate) / SR)) ** 3; x = rng.standard_normal(n)
    a = sweep(x, [(0, 260), (0.5, 420), (0.95, 330), (2.2, 300)], 2) * (0.25 + 1.0 * fl) * env(n, [(0, 0), (0.25, 0.7), (0.75, 1), (0.98, 0), (2.2, 0)]); b = band(x, 700, 2600) * env(n, [(0, 0), (1.15, 0), (1.4, 0.16), (1.9, 0.07), (2.2, 0)])
    w = np.sin(2 * np.pi * np.cumsum(np.interp(t, [1.1, 1.9], [880, 620])) / SR) * env(n, [(0, 0), (1.2, 0), (1.35, 0.10), (1.8, 0.05), (1.95, 0), (2.2, 0)]); return a / np.abs(a).max() + b + w * 0.4

def roar():
    n = int(2.4 * SR); x = voice(n, [(0, 62), (0.25, 88), (1.2, 74), (2.4, 46)], [([(0, 240), (0.3, 520), (1.4, 430), (2.4, 220)], 1), ([(0, 700), (0.35, 1050), (2.4, 640)], 0.6), ([(0, 2100), (2.4, 1500)], 0.2)], 0.42, 0.06); t = np.arange(n) / SR
    x *= 1 + 0.55 * np.sin(2 * np.pi * np.cumsum(31 + 5 * np.sin(2 * np.pi * 3.1 * t)) / SR); low = band(rng.standard_normal(n), 32, 120); y = np.tanh(2.6 * x / np.abs(x).max()) + 0.7 * low / np.abs(low).max(); return y * env(n, [(0, 0), (0.05, 0.75), (0.22, 1), (1.3, 0.75), (2.4, 0)])

def quack():
    """a duck: a hard reed buzz, falling pitch, nasal formants that open and shut"""
    n = int(0.34 * SR); t = np.arange(n) / SR; f = np.interp(t, [0, 0.04, 0.2, 0.34], [250, 330, 270, 190]); ph = 2 * np.pi * np.cumsum(f * (1 + 0.03 * np.sin(2 * np.pi * 55 * t))) / SR; x = np.zeros(n)
    o = np.interp(t, [0, 0.07, 0.2, 0.34], [0.2, 1, 0.8, 0.15])
    for k in range(1, 26):
        h = k * f; x += np.sin(k * ph + 0.4 * k) * sum(g / np.sqrt(1 + ((h - c) / w) ** 2) for c, w, g in [(900 + 350 * o, 140, 1), (1900 + 300 * o, 220, 0.8), (3100, 350, 0.35)])
    return np.tanh(1.8 * x / np.abs(x).max()) * env(n, [(0, 0), (0.015, 1), (0.2, 0.75), (0.34, 0)])

def creak():
    """a hanging sign on its chain: stick and slip, clicks through a few metal and wood resonances"""
    n = int(0.9 * SR); t = np.arange(n) / SR; x = np.zeros(n); q = 0.02
    while q < 0.82:
        x[int(q * SR)] += 0.6 + 0.4 * rng.random(); q += 1 / np.interp(q, [0, 0.3, 0.5, 0.9], [70, 150, 95, 210]) * (1 + 0.12 * rng.standard_normal())
    k = np.arange(int(0.05 * SR)) / SR; ir = sum(g * np.sin(2 * np.pi * c * k) * np.exp(-k / d) for c, d, g in [(620, 0.010, 1), (1480, 0.007, 0.8), (2650, 0.005, 0.6), (4100, 0.003, 0.3)]); y = np.convolve(x, ir)[:n]
    return y * env(n, [(0, 0), (0.08, 0.7), (0.3, 1), (0.48, 0.35), (0.62, 0.9), (0.85, 0.2), (0.9, 0)])

def rumble():
    n = int(2.0 * SR); x = band(rng.standard_normal(n), 30, 105); y = band(rng.standard_normal(n), 160, 900) * (rng.random(n) > 0.9985).astype(float); y = band(np.convolve(y, np.exp(-np.arange(1800) / 260), "same"), 120, 1400); return (x / np.abs(x).max() + 0.4 * y / (np.abs(y).max() + 1e-9)) * env(n, [(0, 0), (0.12, 1), (1.2, 0.8), (2.0, 0)])

def glass():
    n = int(1.9 * SR); out = np.zeros(n); burst = band(rng.standard_normal(n), 2200, 14000) * np.exp(-np.arange(n) / SR / 0.075); out += burst / np.abs(burst).max() * 0.8; thump = band(rng.standard_normal(n), 60, 260) * np.exp(-np.arange(n) / SR / 0.06); out += thump / np.abs(thump).max() * 0.5
    for i in range(120):
        a = int((rng.random() ** 1.9) * 1.35 * SR); L = int((0.05 + 0.22 * rng.random()) * SR); L = min(L, n - a); f = rng.uniform(2300, 9800); t = np.arange(L) / SR; p = sum(np.sin(2 * np.pi * f * r * t + rng.random() * 6) * g for r, g in ((1, 1), (1.51, 0.5), (2.23, 0.3))); out[a:a + L] += p * np.exp(-t / (0.012 + 0.05 * rng.random())) * 0.17 * rng.uniform(0.3, 1) * np.exp(-a / SR * 0.9)
    return out

for name, x, pk in (("yawn", yawn(1.15, 205, 1.12, 0.32, 0.22), 0.5), ("bigyawn", yawn(2.3, 62, 0.6, 0.34, 0.2), 0.8), ("snore", snore(), 0.55), ("roar", roar(), 0.85), ("rumble", rumble(), 0.75), ("glass", glass(), 0.8), ("quack", quack(), 0.7), ("creak", creak(), 0.6)):
    y = (norm(x, pk) * 32767).astype("<i2")
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(y.tobytes())
    print(name, round(len(y) / SR, 2), "s")
