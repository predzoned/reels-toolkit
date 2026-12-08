"""DEFAULT background music: a warm lo-fi track (92 BPM, F major) that sits well under a speaking voice.
Synthesized from scratch with a fixed seed, so it comes out the same every time; no samples, free to use.
Usage: uv run python core/scripts/music_lofi.py <seconds> <out.wav>   (make it a little longer than the reel, e.g. 240)
"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
BPM = 92
BEAT = 60 / BPM
BAR = 4 * BEAT
rng = np.random.default_rng(7)

dur = float(sys.argv[1]) if len(sys.argv) > 1 else 200.0
out_path = sys.argv[2] if len(sys.argv) > 2 else "music.wav"
N = int((dur + 4) * SR)
L = np.zeros(N); R = np.zeros(N)
rev_bus_L = np.zeros(N); rev_bus_R = np.zeros(N)


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def lp(x, f, order=2):
    return sosfilt(butter(order, f / (SR / 2), 'low', output='sos'), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f / (SR / 2), 'high', output='sos'), x)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo / (SR / 2), hi / (SR / 2)], 'band', output='sos'), x)


def add(buf, start, sig, gain=1.0):
    i = int(start * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i] * gain


def ep_note(f, length, vel=1.0):
    n = int((length + 1.6) * SR)
    t = np.arange(n) / SR
    env = np.minimum(t / 0.006, 1) * np.exp(-t / 1.1)
    rel = np.clip((length + 0.25 - t) / 0.25, 0, 1)  # release after note length
    env = env * np.where(t > length, rel, 1)
    tone = (np.sin(2 * np.pi * f * t)
            + 0.35 * np.exp(-t / 0.25) * np.sin(2 * np.pi * 2 * f * t)
            + 0.12 * np.exp(-t / 0.08) * np.sin(2 * np.pi * 3.98 * f * t)
            + 0.06 * np.sin(2 * np.pi * 0.5 * f * t))
    trem = 1 + 0.12 * np.sin(2 * np.pi * 4.2 * t)
    return np.tanh(1.3 * tone * env * trem) * vel


def kick():
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 45 + 85 * np.exp(-t / 0.045)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-t / 0.22)
    s += 0.25 * hp(rng.standard_normal(n), 2000) * np.exp(-t / 0.004)
    return np.tanh(1.6 * s)


def snare():
    n = int(0.4 * SR); t = np.arange(n) / SR
    noise = bp(rng.standard_normal(n), 900, 7000) * np.exp(-t / 0.11)
    tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.06)
    return 0.7 * noise + 0.5 * tone


def hat(open_=False):
    n = int((0.25 if open_ else 0.07) * SR); t = np.arange(n) / SR
    return hp(rng.standard_normal(n), 7000, 4) * np.exp(-t / (0.08 if open_ else 0.018))


def bass_note(f, length):
    n = int((length + 0.1) * SR); t = np.arange(n) / SR
    env = np.minimum(t / 0.01, 1) * np.exp(-t / 1.4) * np.clip((length + 0.08 - t) / 0.08, 0, 1)
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t)
    return np.tanh(1.5 * s * env)


def pluck(f, vel=1.0):
    n = int(0.9 * SR); t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.1)) * np.exp(-t / 0.28)
    return s * np.minimum(t / 0.003, 1) * vel


# F major, warm progression: Fmaj9 | Em7 | Dm9 | Bbmaj7 -> C6
chords = [
    ([53, 57, 60, 64, 67], 41),   # Fmaj9 (F A C E G), bass F
    ([52, 55, 59, 62, 64], 40),   # Em7 (E G B D E), bass E
    ([50, 53, 57, 60, 64], 38),   # Dm9 (D F A C E), bass D
    ([46, 50, 53, 57, 60], 34),   # Bbmaj7 add9 , bass Bb
]
melody_bank = [  # (beat offset, midi, vel) per bar, a gentle hook
    [(0.5, 72, .7), (1.5, 74, .6), (2.0, 76, .8), (3.0, 72, .5)],
    [(0.5, 71, .6), (1.5, 72, .6), (2.5, 74, .7), (3.5, 71, .4)],
    [(0.5, 69, .7), (1.0, 72, .6), (2.0, 74, .7), (3.0, 76, .6)],
    [(0.0, 74, .6), (1.5, 72, .6), (2.5, 70, .5), (3.0, 69, .7)],
]

n_bars = int(dur / BAR) + 2
swing = 0.06 * BEAT
for b in range(n_bars):
    t0 = b * BAR
    if t0 > dur + 1:
        break
    notes, bass = chords[b % 4]
    intro = b < 2
    outro = t0 > dur - 2 * BAR
    # keys: chord stabs on 1 and the "and" of 2, slight strum
    for k, nn in enumerate(notes):
        for hit, ln, vel in ((0.0, 1.4, 0.55), (1.5, 0.45, 0.35), (2.5, 1.3, 0.42)):
            s = ep_note(midi(nn), ln * BEAT, vel)
            pan = 0.35 + 0.3 * (k / len(notes))
            st = t0 + hit * BEAT + k * 0.012
            add(L, st, s, 0.11 * (1 - pan) * 2); add(R, st, s, 0.11 * pan * 2)
            add(rev_bus_L, st, s, 0.05); add(rev_bus_R, st, s, 0.05)
    if not intro:
        # bass
        for hit, ln in ((0.0, 1.4), (1.75, 0.4), (2.5, 1.2)):
            s = bass_note(midi(bass), ln * BEAT)
            add(L, t0 + hit * BEAT, s, 0.30); add(R, t0 + hit * BEAT, s, 0.30)
        # drums
        for beat in (0, 2.5) if b % 2 else (0, 1.75, 2.5):
            add(L, t0 + beat * BEAT, kick(), 0.55); add(R, t0 + beat * BEAT, kick(), 0.55)
        for beat in (1, 3):
            s = snare()
            add(L, t0 + beat * BEAT, s, 0.22); add(R, t0 + beat * BEAT, s, 0.22)
            add(rev_bus_L, t0 + beat * BEAT, s, 0.10); add(rev_bus_R, t0 + beat * BEAT, s, 0.10)
        for e in range(8):
            st = t0 + e * BEAT / 2 + (swing if e % 2 else 0)
            v = 0.07 if e % 2 else 0.11
            v *= rng.uniform(0.75, 1.1)
            h = hat(open_=(e == 7 and b % 4 == 3))
            add(L, st, h, v * 0.8); add(R, st, h, v * 1.2)
        # melody pluck every other 8-bar phrase, quiet so it sits under a voice
        if (b // 8) % 2 == 1 and not outro:
            for off, nn, vel in melody_bank[b % 4]:
                s = pluck(midi(nn), vel)
                add(L, t0 + off * BEAT, s, 0.06); add(R, t0 + off * BEAT, s, 0.08)
                add(rev_bus_L, t0 + off * BEAT, s, 0.05); add(rev_bus_R, t0 + off * BEAT, s, 0.05)

# reverb: stereo exponentially decaying noise IR
ir_n = int(2.2 * SR); ti = np.arange(ir_n) / SR
irL = lp(rng.standard_normal(ir_n), 6000) * np.exp(-ti / 0.55)
irR = lp(rng.standard_normal(ir_n), 6000) * np.exp(-ti / 0.55)
irL /= np.sqrt(np.sum(irL ** 2)); irR /= np.sqrt(np.sum(irR ** 2))
L += fftconvolve(rev_bus_L, irL)[:N] * 0.9
R += fftconvolve(rev_bus_R, irR)[:N] * 0.9

# vinyl crackle + hiss
crack = np.zeros(N)
idx = rng.integers(0, N, int(dur * 6))
crack[idx] = rng.uniform(-1, 1, len(idx))
crack = hp(lp(crack, 5000), 800) * 0.25 + hp(rng.standard_normal(N), 3000) * 0.002
L += crack; R += crack

# lo-fi tone: gentle lowpass, glue
L = lp(L, 11000); R = lp(R, 11000)
L = np.tanh(L * 1.2); R = np.tanh(R * 1.2)

# fades
n_end = int(dur * SR)
L = L[:n_end]; R = R[:n_end]
fade_in = np.minimum(np.arange(n_end) / (1.5 * SR), 1)
fade_out = np.clip((n_end - np.arange(n_end)) / (3.0 * SR), 0, 1)
L *= fade_in * fade_out; R *= fade_in * fade_out
peak = max(np.abs(L).max(), np.abs(R).max())
st = np.stack([L, R], 1) / peak * 0.89
wavfile.write(out_path, SR, (st * 32767).astype(np.int16))
print("wrote", out_path, round(n_end / SR, 1), "s")
