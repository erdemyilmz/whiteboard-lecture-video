"""Optional: procedural calm lo-fi loop. Usage: python3 music_synth.py out.wav  (stereo, 48 kHz, ~49 s loop)."""
import numpy as np, wave

SR = 48000
BPM = 78
BEAT = 60 / BPM
BAR = 4 * BEAT
rng = np.random.default_rng(3)


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


# F major lo-fi progression, two 4-bar phrases
PROG = [
    ("Fmaj9", [41, 53, 57, 60, 64, 67]),
    ("Dm9",   [38, 53, 57, 60, 64, 65]),
    ("Gm9",   [43, 53, 57, 58, 62, 65]),
    ("C13",   [36, 52, 57, 58, 62, 64]),
    ("Bbmaj7", [46, 53, 57, 62, 65, 69]),
    ("Am7",   [45, 55, 57, 60, 64, 67]),
    ("Gm9",   [43, 53, 57, 58, 62, 65]),
    ("C7sus", [36, 53, 55, 58, 62, 65]),
]
BARS = 16
N = int(BAR * BARS * SR)
L = np.zeros(N)
R = np.zeros(N)


def add(sig, start, pan=0.0, gain=1.0):
    i = int(start * SR)
    if i >= N:
        return
    s = sig[: N - i] * gain
    L[i:i + len(s)] += s * (1 - max(0, pan))
    R[i:i + len(s)] += s * (1 + min(0, pan))


def epiano(f, dur, vel=1.0):
    t = np.arange(int((dur + 1.6) * SR)) / SR
    env = np.minimum(1, t / 0.006) * np.exp(-t / 1.4)
    rel = np.clip(1 - (t - dur) / 1.2, 0, 1)
    env *= np.where(t > dur, rel, 1)
    mod = 1.4 * np.exp(-t / 0.35) * np.sin(2 * np.pi * f * t)
    s = np.sin(2 * np.pi * f * t + mod) + 0.25 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.4)
    trem = 1 + 0.08 * np.sin(2 * np.pi * 4.2 * t)
    return s * env * trem * vel


def bass(f, dur):
    t = np.arange(int((dur + 0.2) * SR)) / SR
    env = np.minimum(1, t / 0.01) * np.exp(-t / 0.9) * np.clip(1 - (t - dur) / 0.15, 0, 1)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * env


def kick():
    t = np.arange(int(0.35 * SR)) / SR
    f = 45 + 75 * np.exp(-t / 0.04)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t / 0.13)


def snare():
    t = np.arange(int(0.25 * SR)) / SR
    n = rng.normal(0, 1, len(t))
    n = np.convolve(n, np.ones(6) / 6, "same") - np.convolve(n, np.ones(40) / 40, "same")
    return (0.6 * n * np.exp(-t / 0.07) + 0.4 * np.sin(2 * np.pi * 185 * t) * np.exp(-t / 0.05))


def hat():
    t = np.arange(int(0.06 * SR)) / SR
    n = rng.normal(0, 1, len(t))
    n = n - np.convolve(n, np.ones(4) / 4, "same")
    return n * np.exp(-t / 0.018)


for bar in range(BARS):
    name, notes = PROG[bar % 8]
    t0 = bar * BAR
    # chord: slightly strummed, played on beat 1 and an off-beat stab
    for k, n in enumerate(notes[1:]):
        add(epiano(midi(n), BAR * 0.9, 0.16), t0 + 0.012 * k + 0.02, pan=(-0.3 + 0.12 * k))
    for k, n in enumerate(notes[2:]):
        add(epiano(midi(n + 12 if k == 3 else n), BEAT * 0.8, 0.07), t0 + 2.5 * BEAT + 0.015 * k + 0.03, pan=0.25)
    # bass
    root = notes[0]
    add(bass(midi(root), BEAT * 1.6), t0, gain=0.45)
    add(bass(midi(root), BEAT * 0.5), t0 + 1.75 * BEAT, gain=0.25)
    add(bass(midi(root + 7), BEAT * 1.0), t0 + 2.5 * BEAT, gain=0.32)
    # drums (lazy swing)
    sw = 0.62
    add(kick(), t0, gain=0.55)
    add(kick(), t0 + 2.5 * BEAT, gain=0.38)
    add(kick(), t0 + 2 * BEAT + (0 if bar % 2 else 0) , gain=0.0)
    add(snare(), t0 + BEAT + 0.015, gain=0.20)
    add(snare(), t0 + 3 * BEAT + 0.015, gain=0.20)
    for b in range(4):
        add(hat(), t0 + b * BEAT, gain=0.07, pan=0.3)
        add(hat(), t0 + (b + sw) * BEAT, gain=0.045, pan=0.3)

# gentle low-pass (one pole) for warmth
def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    acc = 0.0
    from scipy.signal import lfilter  # noqa
    return lfilter([1 - a], [1, -a], x)

try:
    L = lp(L, 5200); R = lp(R, 5200)
except Exception:
    pass

# vinyl crackle + hiss
crk = np.zeros(N)
idx = rng.integers(0, N, int(BAR * BARS * 9))
crk[idx] = rng.normal(0, 0.18, len(idx))
hiss = rng.normal(0, 0.004, N)
L += crk + hiss
R += np.roll(crk, 37) + hiss

m = max(np.abs(L).max(), np.abs(R).max())
L, R = L / m * 0.85, R / m * 0.85
st = np.stack([L, R], 1)
import sys
w = wave.open(sys.argv[1] if len(sys.argv) > 1 else "lofi_loop.wav", "wb")
w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st * 32767).astype(np.int16).tobytes())
w.close()
print("loop seconds", N / SR)
