"""Synthesize the score and sound effects (deterministic, numpy only).
Usage: python3 tools/audio.py -> assets/audio/*.wav"""
import numpy as np, wave
SR = 44100
rng = np.random.default_rng(1565)

def save(name, x, stereo=None):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1: x = np.stack([x, x], 1)
    peak = np.max(np.abs(x)) or 1.0
    x = x / peak * 0.89
    d = (x * 32767).astype(np.int16)
    with wave.open(f"assets/audio/{name}.wav", "wb") as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes(d.tobytes())

def t_(dur): return np.arange(int(dur * SR)) / SR
def noise(dur): return rng.standard_normal(int(dur * SR))
def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.ones_like(f)
    if lo: m *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi: m *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * m, len(x))
def env(n, a, d, sustain=0.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / max(d, 1e-4))
    return e * (1 - sustain) + sustain
def add(buf, x, at):
    i = int(at * SR); j = min(len(buf), i + len(x))
    if j > i: buf[i:j] += x[: j - i]
def midi(n): return 440 * 2 ** ((n - 69) / 12)
def saw(f, t):
    return 2 * ((f * t) % 1) - 1

# ---------------- instruments
def surdo(strong=1.0):
    t = t_(0.6); f = 55 + 45 * np.exp(-t * 18)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6) * strong
def tamborim(v=1.0):
    t = t_(0.08); return (band(noise(0.08), 2500, 9000) * 0.6 + np.sin(2 * np.pi * 1450 * t)) * np.exp(-t * 60) * v
def shaker(v=1.0):
    n = noise(0.07); return band(n, 5000, 14000) * env(len(n), 0.01, 0.025) * v
def pluck(freq, dur=0.5, v=1.0):
    # Karplus-Strong
    N = int(SR / freq); buf = rng.uniform(-1, 1, N); out = np.zeros(int(dur * SR))
    for i in range(len(out)):
        out[i] = buf[i % N]; buf[i % N] = 0.497 * (buf[i % N] + buf[(i + 1) % N])
    return out * v
def pad(notes, dur, v=1.0, bright=2200):
    t = t_(dur); x = np.zeros_like(t)
    for n in notes:
        for det in (-0.08, 0, 0.08):
            x += saw(midi(n + det), t + rng.uniform(0, 1))
    x = band(x, 80, bright) / (len(notes) * 3)
    a = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.5)
    return x * a * v
def brass(n, dur, v=1.0):
    t = t_(dur); f = midi(n)
    x = sum(saw(f * k, t) / k for k in (1, 2)) + 0.6 * saw(f * 1.003, t)
    x = band(x, 120, 1800 + 1400 * np.exp(-t * 4).mean())
    return x * env(len(t), 0.04, dur * 0.7) * v
def timpani(n=38, v=1.0):
    t = t_(1.4); f = midi(n) * (1 + 0.05 * np.exp(-t * 20))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR)
    x += band(noise(1.4), 60, 400) * 0.6 * np.exp(-t * 30)
    return x * np.exp(-t * 3) * v

# ---------------- score (75 s)
L = 75.0; mus = np.zeros(int(L * SR))
bpm = 104; beat = 60 / bpm; s16 = beat / 4
# chord progression (C major-ish -> epic A minor)
prog_samba = [[60, 64, 67], [57, 60, 64], [62, 65, 69], [55, 59, 62]]
t0 = 0.0; bar = 0
while t0 < 62.0:
    intensity = 0.55 if t0 < 20 else (0.8 if t0 < 46 else 1.0)
    for i in range(16):
        tt = t0 + i * s16
        if tt >= 62: break
        if i in (4, 12): add(mus, surdo(1.0 if i == 12 else 0.6) * intensity, tt)
        if i in (0, 8): add(mus, surdo(0.35) * intensity, tt)
        if i in (0, 3, 6, 8, 10, 13, 14): add(mus, tamborim(0.35 * intensity), tt)
        add(mus, shaker((0.25 if i % 4 else 0.4) * intensity), tt)
        if t0 < 27 and i in (0, 3, 6, 10, 12):
            ch = prog_samba[bar % 4]
            for k, n in enumerate(ch): add(mus, pluck(midi(n + 12), 0.35, 0.18), tt + k * 0.008)
    t0 += beat * 4; bar += 1

# orchestra swell 20 -> 62
orch = [([57, 60, 64], [45]), ([53, 57, 60], [41]), ([55, 59, 62], [43]), ([52, 56, 59], [40])]
bar_len = beat * 8; tt = 20.0; i = 0
while tt < 62.0:
    ch, bass = orch[i % 4]; d = min(bar_len, 62.0 - tt)
    vol = 0.25 + 0.55 * min(1, (tt - 20) / 26)
    add(mus, pad(ch + [c + 12 for c in ch], d + 0.4, vol, 1600 + 2000 * min(1, (tt - 20) / 26)), tt)
    add(mus, pad(bass, d + 0.4, vol * 0.8, 400), tt)
    if tt >= 27: add(mus, timpani(bass[0] - 12 + 24 if bass[0] < 36 else bass[0] - 12 + 12, 0.5 * vol), tt)
    tt += bar_len; i += 1
# brass hits on reveals
for at, n in [(33.3, 57), (38.6, 60), (43.9, 62), (50.2, 64), (54.6, 69)]:
    add(mus, brass(n, 0.9, 0.5) + brass(n - 12, 0.9, 0.4), at)
# suspense 62 -> 72.4
t = t_(10.6)
drone = (np.sin(2 * np.pi * 36.7 * t) + 0.5 * np.sin(2 * np.pi * 55.1 * t)) * np.minimum(1, t / 1.5) * 0.55
drone += band(noise(10.6), 200, 900) * 0.08 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.25 * t))
add(mus, drone, 62.0)
for k in range(14):
    at = 62.4 + k * 0.72
    if at > 72.2: break
    add(mus, surdo(0.6 + 0.03 * k), at); add(mus, surdo(0.35), at + 0.22)
add(mus, timpani(31, 1.2), 72.4)
# end card button
for k, n in enumerate([72, 76, 79]): add(mus, pluck(midi(n), 0.5, 0.35), 73.1 + k * 0.08)
# level the sections (gentle AGC) so the bed sits evenly under the narration
def movavg(x, n):
    c = np.cumsum(np.concatenate([[0.0], x]))
    out = (c[n:] - c[:-n]) / n
    pad = n // 2
    return np.concatenate([np.full(pad, out[0]), out, np.full(len(x) - len(out) - pad, out[-1])])
rms = np.sqrt(movavg(mus ** 2, int(1.0 * SR)) + 1e-12)
rms = movavg(rms, int(2.0 * SR))
target = np.median(rms[int(30 * SR):int(60 * SR)])
mus = mus * np.clip(target / np.maximum(rms, 1e-6), 0.6, 3.5)
# master fade edges
fade = np.ones_like(mus); n = int(0.3 * SR); fade[:n] = np.linspace(0.6, 1, n); fade[-int(1.5 * SR):] = np.linspace(1, 0, int(1.5 * SR))
save("music", mus * fade)

# ---------------- sfx
def waves(d=4.0):
    t = t_(d); x = band(noise(d), 150, 2500)
    sw = 0.3 + 0.7 * np.sin(np.pi * np.clip(t / d, 0, 1)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.6 * t))
    return x * sw
save("waves", waves(5.0))
t = t_(1.4); f = 180 + 40 * np.sin(2 * np.pi * 3 * t)
creak = band(saw(np.cumsum(f) / SR / t.clip(1e-4) if False else f, t) * (np.sin(2 * np.pi * 9 * t) > 0.3), 200, 1500) * np.sin(np.pi * t / 1.4)
save("creak", creak)
def bell(f0=520, d=3.0):
    t = t_(d); x = sum(a * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t * dk) for r, a, dk in [(1, 1, 1.2), (2.0, .5, 1.8), (2.76, .4, 2.4), (5.4, .25, 4), (8.9, .15, 6)])
    return x
b = np.zeros(int(4 * SR)); add(b, bell(520), 0); add(b, bell(520), 0.9); save("bell", b)
def cannon():
    t = t_(2.0); f = 70 * np.exp(-t * 2) + 30
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.5) + band(noise(2.0), 40, 1800) * np.exp(-t * 5) * 1.3
    return x
c = np.zeros(int(3.5 * SR)); add(c, cannon(), 0); add(c, cannon() * 0.7, 0.9); add(c, cannon() * 0.8, 1.4); save("cannon", c)
def crowd(d=3.0):
    t = t_(d); x = np.zeros_like(t)
    for k in range(6): x += band(noise(d), 300 + 150 * k, 900 + 300 * k) * (0.6 + 0.4 * np.sin(2 * np.pi * (1.7 + k * 0.6) * t + k))
    return x * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.8)
save("crowd", crowd(3.5))
def whoosh(d=0.6, up=True):
    n = noise(d); t = t_(d); x = np.zeros_like(t); seg = 8
    for k in range(seg):
        a, b_ = int(k * len(t) / seg), int((k + 1) * len(t) / seg); fc = 400 + (k if up else seg - k) * 500
        x[a:b_] = band(n, fc * 0.6, fc * 1.6)[a:b_]
    return x * np.sin(np.pi * t / d) ** 2
save("whoosh", whoosh())
def shimmer(d=1.4):
    t = t_(d); x = np.zeros_like(t)
    for k, n in enumerate([84, 88, 91, 96, 100, 103]):
        tt = t - k * 0.07; x += np.where(tt > 0, np.sin(2 * np.pi * midi(n) * tt) * np.exp(-np.clip(tt, 0, None) * 4), 0)
    return x
save("shimmer", shimmer())
def storm(d=3.0):
    t = t_(d); x = band(noise(d), 30, 600) * np.minimum(1, t / 0.2) * np.exp(-t * 0.7) + band(noise(d), 1500, 6000) * 0.25
    return x
save("thunder", storm())
def fireworks(d=3.0):
    x = np.zeros(int(d * SR))
    for k, at in enumerate([0, 0.45, 0.8, 1.3, 1.7]):
        tt = t_(0.9); pop = band(noise(0.9), 200, 5000) * np.exp(-tt * 10)
        crackle = (rng.random(len(tt)) > 0.985) * rng.standard_normal(len(tt)) * np.exp(-tt * 3) * 0.8
        add(x, pop + crackle, at)
    return x
save("fireworks", fireworks())
def impact():
    t = t_(1.5); return np.sin(2 * np.pi * np.cumsum(60 * np.exp(-t * 3) + 28) / SR) * np.exp(-t * 3) + band(noise(1.5), 40, 3000) * np.exp(-t * 12)
save("impact", impact())
def pop():
    t = t_(0.25); return np.sin(2 * np.pi * np.cumsum(500 + 900 * np.exp(-t * 30)) / SR) * np.exp(-t * 18)
save("pop", pop())
def underwater(d=4.0):
    t = t_(d); x = band(noise(d), 40, 350) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * t))
    for at in [0.4, 1.1, 1.6, 2.5, 3.1]:
        tt = t - at; x += np.where((tt > 0) & (tt < 0.12), np.sin(2 * np.pi * (300 + 2500 * tt) * tt) * 0.4, 0)
    return x * np.minimum(1, t / 0.5)
save("underwater", underwater())
def rumble(d=2.0):
    t = t_(d); return band(noise(d), 20, 160) * np.sin(np.pi * t / d)
save("rumble", rumble())
print("ok")
