"""Original backing tracks, synthesized from scratch (no samples; free to use). prepare_reel.py makes all nine,
plus the default lo-fi track (music_lofi.py).
Usage: uv run python core/scripts/music_options.py <style A-I> <seconds> <out.wav>
prepare_reel.py normalizes it afterwards (target -10.8 LUFS, same as the default track).
A = Sunny Startup (lively pop, 116 BPM)
B = Merienda Bounce (playful ukulele + marimba, 100 BPM)
C = Tech Flow (sleek chill house, 122 BPM)
More ukulele:
D = Island Hop (bright ukulele strum + whistle, 118 BPM)
E = Sari-sari Swing (swingy ukulele + glockenspiel + walking bass, 108 BPM)
F = Fiesta Pop (driving ukulele + marimba riff + claps, 124 BPM)
Modern, quieter beds for a clean, minimal edit:
G = Soft Pulse (minimal electronic: a soft eighth-note pulse, warm pad, round sub, 100 BPM)
H = Glass Keys (mellow felt piano in broken chords over a light beat, 86 BPM)
I = Night Drive (clean deep house: minor ninth stabs off the beat, rolling bass, 120 BPM)
"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, lfilter, fftconvolve

SR = 44100
style = sys.argv[1]
dur = float(sys.argv[2])
out_path = sys.argv[3]
rng = np.random.default_rng({'A': 11, 'B': 22, 'C': 33, 'D': 44, 'E': 55, 'F': 66, 'G': 77, 'H': 88, 'I': 99}[style])
N = int((dur + 6) * SR)


class Bus:
    def __init__(self):
        self.L = np.zeros(N); self.R = np.zeros(N)

    def add(self, t, sig, gain=1.0, pan=0.0):
        i = int(t * SR)
        if i >= N or i < 0:
            return
        j = min(N, i + len(sig))
        gl = gain * np.sqrt(0.5 * (1 - pan)); gr = gain * np.sqrt(0.5 * (1 + pan))
        self.L[i:j] += sig[: j - i] * gl
        self.R[i:j] += sig[: j - i] * gr


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def lp(x, f, o=2):
    return sosfilt(butter(o, min(f, SR / 2 - 100) / (SR / 2), 'low', output='sos'), x)


def hp(x, f, o=2):
    return sosfilt(butter(o, f / (SR / 2), 'high', output='sos'), x)


def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo / (SR / 2), hi / (SR / 2)], 'band', output='sos'), x)


def tt(sec):
    return np.arange(int(sec * SR)) / SR


def adsr(n, a=0.005, d=0.1, s=0.6, r=0.08, length=None):
    t = np.arange(n) / SR
    length = length if length is not None else n / SR - r
    env = np.where(t < a, t / a, s + (1 - s) * np.exp(-(t - a) / max(d, 1e-4)))
    rel = np.clip(1 - (t - length) / r, 0, 1)
    return env * np.where(t > length, rel, 1)


# ---------- instruments ----------
def saw(f, sec, detune=(0,), bright=8000):
    t = tt(sec); out = np.zeros_like(t)
    for d in detune:
        ff = f * 2 ** (d / 1200)
        K = max(1, min(40, int(bright / ff)))
        k = np.arange(1, K + 1)[:, None]
        ph = rng.uniform(0, 2 * np.pi)
        out += (np.sin(2 * np.pi * ff * k * t + ph * k) / k).sum(0)
    return out / len(detune)


def ks(f, sec, decay=0.996, bright=0.5):
    """Karplus-Strong plucked string via comb IIR."""
    n = int(sec * SR)
    D = max(2, int(round(SR / f - 0.5)))
    x = np.zeros(n)
    burst = rng.uniform(-1, 1, D)
    burst = lp(burst, 2000 + 6000 * bright)
    x[:D] = burst
    a = np.zeros(D + 2); a[0] = 1; a[D] = -decay * 0.5; a[D + 1] = -decay * 0.5
    y = lfilter([1.0], a, x)
    return y / (np.abs(y).max() + 1e-9)


def marimba(f, vel=1.0):
    t = tt(1.2)
    parts = [(1, 1.0, 0.45), (3.93, 0.32, 0.09), (9.2, 0.10, 0.03)]
    s = sum(a * np.exp(-t / d) * np.sin(2 * np.pi * f * r * t) for r, a, d in parts)
    s += 0.15 * bp(rng.standard_normal(len(t)), 1500, 5000) * np.exp(-t / 0.004)
    return s * vel * np.minimum(t / 0.001, 1)


def bell(f, vel=1.0):
    t = tt(1.6)
    parts = [(1, 1.0, 0.7), (2.76, 0.4, 0.25), (5.4, 0.2, 0.1), (8.93, 0.1, 0.05)]
    return vel * sum(a * np.exp(-t / d) * np.sin(2 * np.pi * f * r * t) for r, a, d in parts)


def ep(f, sec, vel=1.0):
    t = tt(sec + 0.6)
    env = np.minimum(t / 0.004, 1) * np.exp(-t / 0.9) * np.clip(1 - (t - sec) / 0.25, 0, 1)
    tone = np.sin(2 * np.pi * f * t) + 0.3 * np.exp(-t / 0.2) * np.sin(2 * np.pi * 2 * f * t) + 0.1 * np.exp(-t / 0.06) * np.sin(2 * np.pi * 4 * f * t)
    return np.tanh(1.4 * tone * env) * vel


def felt(f, sec, vel=1.0):
    """Soft felt piano: a few partials that die away faster the higher they are, a dull hammer, no bright edge."""
    t = tt(sec + 1.2)
    s = np.zeros_like(t)
    for k in range(1, 7):
        fk = f * k * (1 + 0.0004 * k * k)  # slightly stretched, like a real string
        s += np.sin(2 * np.pi * fk * t + rng.uniform(0, 2 * np.pi)) * np.exp(-t / (1.6 / k ** 0.9)) / k ** 1.5
    s += 0.05 * lp(rng.standard_normal(len(t)), 1200) * np.exp(-t / 0.012)
    env = np.minimum(t / 0.008, 1) * np.clip(1 - (t - sec - 0.6) / 0.6, 0, 1)
    return lp(s * env, 2600 + 1800 * vel) * vel


def pluck(f, sec, vel=1.0, bright=2400):
    """Soft synth pluck: a filtered saw that closes quickly."""
    s = saw(f, sec + 0.25, detune=(-6, 6), bright=bright * 2)
    t = np.arange(len(s)) / SR
    env = np.minimum(t / 0.003, 1) * np.exp(-t / 0.16) * np.clip(1 - (t - sec) / 0.2, 0, 1)
    return lp(s, bright) * env * vel


def kick(punch=1.0, tail=0.25):
    t = tt(0.5)
    f = 48 + 110 * np.exp(-t / 0.035)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / tail)
    s += 0.3 * punch * hp(rng.standard_normal(len(t)), 3000) * np.exp(-t / 0.003)
    return np.tanh(1.8 * s)


def clap():
    t = tt(0.4); s = np.zeros_like(t); nz = bp(rng.standard_normal(len(t)), 900, 6000)
    for k, off in enumerate((0, 0.011, 0.022)):
        i = int(off * SR)
        s[i:] += nz[: len(t) - i] * np.exp(-(t[: len(t) - i]) / (0.008 if k < 2 else 0.12))
    return s * 0.8


def snap():
    t = tt(0.15)
    return bp(rng.standard_normal(len(t)), 2000, 9000) * np.exp(-t / 0.012) + 0.4 * np.sin(2 * np.pi * 2200 * t) * np.exp(-t / 0.006)


def hat(open_=False):
    t = tt(0.3 if open_ else 0.06)
    return hp(rng.standard_normal(len(t)), 7500, 4) * np.exp(-t / (0.09 if open_ else 0.015))


def shaker():
    t = tt(0.09)
    env = np.minimum(t / 0.02, 1) * np.exp(-t / 0.03)
    return bp(rng.standard_normal(len(t)), 5000, 12000) * env


def tamb():
    t = tt(0.2)
    jing = sum(np.sin(2 * np.pi * f * t) for f in (5200, 6800, 8100, 9700)) * np.exp(-t / 0.05) * 0.15
    return hp(rng.standard_normal(len(t)), 6000) * np.exp(-t / 0.04) + jing


def rim():
    t = tt(0.08)
    return np.sin(2 * np.pi * 1700 * t) * np.exp(-t / 0.01) + 0.5 * bp(rng.standard_normal(len(t)), 2000, 5000) * np.exp(-t / 0.005)


def sub_bass(f, sec):
    t = tt(sec + 0.05)
    env = np.minimum(t / 0.006, 1) * np.clip(1 - (t - sec) / 0.05, 0, 1)
    return np.tanh(1.3 * (np.sin(2 * np.pi * f * t) + 0.2 * np.sin(2 * np.pi * 2 * f * t))) * env


def pluck_bass(f, sec):
    s = saw(f, sec + 0.05, bright=1200)
    n = len(s); t = np.arange(n) / SR
    env = np.minimum(t / 0.004, 1) * (0.6 + 0.4 * np.exp(-t / 0.08)) * np.clip(1 - (t - sec) / 0.05, 0, 1)
    return np.tanh(lp(s, 900) * env * 1.6) + 0.5 * np.sin(2 * np.pi * f * t) * env


def whistle(f, sec, vel=1.0):
    """Soft whistled lead: sine with a little vibrato and breath."""
    t = tt(sec + 0.15)
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(t / 0.15, 1)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    env = np.minimum(t / 0.03, 1) * np.clip(1 - (t - sec) / 0.12, 0, 1)
    s = np.sin(ph) + 0.08 * np.sin(2 * ph) + 0.03 * bp(rng.standard_normal(len(t)), 2000, 6000)
    return s * env * vel


def chuck():
    """Muted ukulele 'chuck' (palm-muted strum)."""
    t = tt(0.06)
    return bp(rng.standard_normal(len(t)), 800, 4000) * np.exp(-t / 0.012)


def uke_strum(bus, t, voicing, down=True, vel=1.0, gain=0.06):
    """One strum across four ukulele strings (down = low to high, up = reverse)."""
    order = voicing if down else voicing[::-1]
    for k, nn in enumerate(order):
        s = ks(midi(nn), 1.0, decay=0.994, bright=0.5 if down else 0.32)
        bus.add(t + k * 0.010, s * adsr(len(s), 0.001, 0.35, 0.3, 0.1), gain * vel, pan=-0.25 + 0.15 * k)


def lead_line(bus, rev_bus, t0, B, notes, voice, gain, swing=0.0, pan=0.2):
    """A melody bar: [(beat, midi), ...]; each note lasts until the next one (or half a beat at the end)."""
    for i, (on, nn) in enumerate(notes):
        nxt = notes[i + 1][0] if i + 1 < len(notes) else on + 0.5
        st = t0 + on * B + (swing if (on * 2) % 2 == 1 else 0)
        s = voice(midi(nn), max(0.12, (nxt - on) * B * 0.85))
        bus.add(st, s, gain, pan=pan); rev_bus.add(st, s, gain * 0.5)


# ---------- arrangement helpers ----------
def sidechain_env(kick_times, depth=0.55, rel=0.16):
    g = np.ones(N)
    t = np.arange(int(rel * 4 * SR)) / SR
    shape = 1 - depth * np.exp(-t / rel) * np.minimum(t / 0.004 + 0.0, 1) ** 0
    for kt in kick_times:
        i = int(kt * SR)
        j = min(N, i + len(shape))
        if i < N:
            g[i:j] = np.minimum(g[i:j], shape[: j - i])
    return g


def reverb(L, R, sec=1.8, damp=6000):
    n = int(sec * SR); t = np.arange(n) / SR
    irL = lp(rng.standard_normal(n), damp) * np.exp(-t / (sec / 4))
    irR = lp(rng.standard_normal(n), damp) * np.exp(-t / (sec / 4))
    irL /= np.sqrt((irL ** 2).sum()); irR /= np.sqrt((irR ** 2).sum())
    return fftconvolve(L, irL)[:N], fftconvolve(R, irR)[:N]


dry, chords_bus, bass_bus, rev = Bus(), Bus(), Bus(), Bus()
kicks = []

if style == 'A':
    BPM = 116; B = 60 / BPM; BAR = 4 * B
    prog = [  # (chord voicing, bass root)
        ([62, 66, 69, 74], 38),  # D
        ([61, 64, 69, 73], 45),  # A/C#-ish -> A
        ([59, 62, 66, 71], 47),  # Bm
        ([59, 62, 67, 71], 43),  # G
    ]
    hook = [[(0, 78), (0.75, 76), (1.5, 74), (2.5, 76), (3, 78)], [(0, 76), (1, 73), (2, 76), (2.75, 81)],
            [(0, 78), (0.75, 74), (1.5, 71), (2.5, 74)], [(0, 74), (1, 71), (2, 74), (3, 76)]]
    nb = int(dur / BAR) + 2
    for b in range(nb):
        t0 = b * BAR
        if t0 > dur + 2:
            break
        notes, root = prog[b % 4]
        intro = b < 2
        brk = b % 16 in (14, 15)  # breakdown every 16 bars
        # chord stabs: syncopated pop pattern
        pat = [(0, 0.45), (0.75, 0.3), (1.5, 0.45), (2.5, 0.3), (3.0, 0.3), (3.5, 0.4)]
        for on, ln in pat:
            for k, nn in enumerate(notes):
                s = lp(saw(midi(nn), ln * B + 0.1, detune=(-9, 0, 9), bright=6000), 3200 if not brk else 1800)
                s *= adsr(len(s), 0.004, 0.12, 0.5, 0.06, ln * B)
                chords_bus.add(t0 + on * B, s, 0.055, pan=-0.5 + k / 3)
        if not intro:
            # bass: octave bounce eighths
            for e in range(8):
                f = midi(root + (12 if e % 2 else 0))
                bass_bus.add(t0 + e * B / 2, pluck_bass(f, B / 2 * 0.85), 0.16 if not brk else 0.08)
        if not intro and not brk:
            for beat in range(4):
                kicks.append(t0 + beat * B)
                dry.add(t0 + beat * B, kick(), 0.5)
            for beat in (1, 3):
                c = clap(); dry.add(t0 + beat * B, c, 0.22); rev.add(t0 + beat * B, c, 0.08)
            for beat in range(4):
                dry.add(t0 + beat * B + B / 2, hat(True), 0.05, pan=0.3)
            for s16 in range(16):
                dry.add(t0 + s16 * B / 4, shaker(), 0.05 if s16 % 2 else 0.03, pan=-0.3)
        if brk:
            for s16 in range(8):
                dry.add(t0 + s16 * B / 2, shaker(), 0.04, pan=-0.3)
        # glock/marimba hook every other 8 bars
        if (b // 8) % 2 == 1 and not brk:
            for on, nn in hook[b % 4]:
                s = bell(midi(nn), 0.5)
                dry.add(t0 + on * B, s, 0.05, pan=0.25); rev.add(t0 + on * B, s, 0.04)
        if b % 8 == 7 and not intro:  # riser fill: snare roll-ish claps
            for k in range(4):
                dry.add(t0 + 3 * B + k * B / 4, clap(), 0.06 + 0.03 * k)
    fx_rev = (1.6, 7000)

elif style == 'B':
    BPM = 100; B = 60 / BPM; BAR = 4 * B
    prog = [([53, 57, 60, 65], 41), ([50, 57, 62, 65], 38), ([46, 53, 58, 62], 46), ([48, 55, 60, 64], 48)]  # F Dm Bb C
    # ukulele voicings (re-entrant feel, high register)
    uke = [[69, 65, 72, 77], [69, 65, 69, 74], [70, 65, 70, 74], [67, 64, 72, 76]]
    mel = [[(0.5, 81), (1, 79), (1.5, 77), (2.5, 77), (3, 79)], [(0.5, 77), (1, 76), (1.5, 74), (3, 72)],
           [(0.5, 74), (1, 77), (1.5, 82), (2.5, 81), (3, 79)], [(0.5, 79), (1.5, 76), (2, 77), (2.5, 79), (3.5, 72)]]
    strum = [(0, 'D', 1.0), (1, 'D', 0.7), (1.5, 'U', 0.55), (2.5, 'U', 0.6), (3, 'D', 0.8), (3.5, 'U', 0.55)]
    swing = 0.04
    nb = int(dur / BAR) + 2
    for b in range(nb):
        t0 = b * BAR
        if t0 > dur + 2:
            break
        notes, root = prog[b % 4]
        intro = b < 2
        brk = b % 16 in (14, 15)
        for on, d, vel in strum:
            st = t0 + on * B + (swing if (on * 2) % 2 == 1 else 0)
            order = uke[b % 4] if d == 'D' else uke[b % 4][::-1]
            for k, nn in enumerate(order):
                s = ks(midi(nn), 1.2, decay=0.994, bright=0.45 if d == 'D' else 0.3)
                chords_bus.add(st + k * 0.011, s * adsr(len(s), 0.001, 0.4, 0.3, 0.1), 0.06 * vel, pan=-0.2 + 0.15 * k)
        if not intro:
            for on, sem in ((0, 0), (1.5, 7), (2, 0), (3, 7)):
                bass_bus.add(t0 + on * B, sub_bass(midi(root + sem), B * 0.7), 0.22 if not brk else 0.1)
        if not intro and not brk:
            for beat, v in ((0, 0.5), (2, 0.42)):
                kicks.append(t0 + beat * B); dry.add(t0 + beat * B, kick(0.6, 0.2), v)
            if b % 2:
                dry.add(t0 + 2.5 * B + swing, kick(0.6, 0.18), 0.3)
            for beat in (1, 3):
                s = snap(); dry.add(t0 + beat * B, s, 0.22, pan=0.15); rev.add(t0 + beat * B, s, 0.08)
            for e in range(8):
                if e % 2:
                    dry.add(t0 + e * B / 2 + swing, tamb(), 0.05, pan=0.35)
        if (b // 4) % 2 == 1 and not brk:
            for on, nn in mel[b % 4]:
                st = t0 + on * B + (swing if (on * 2) % 2 == 1 else 0)
                s = marimba(midi(nn), 0.9)
                dry.add(st, s, 0.07, pan=-0.2); rev.add(st, s, 0.04)
    fx_rev = (1.3, 6500)

elif style == 'D':  # Island Hop: bright strum, palm chucks, bouncy bass, whistle hook
    BPM = 118; B = 60 / BPM; BAR = 4 * B
    roots = [36, 43, 45, 41]  # C G Am F
    uke = [[67, 60, 64, 72], [67, 62, 67, 71], [69, 60, 64, 69], [69, 60, 65, 69]]
    mel = [[(0, 76), (0.5, 79), (1, 84), (2, 81), (2.5, 79), (3, 76)], [(0, 74), (0.5, 79), (1, 83), (2, 81), (3, 79)],
           [(0, 76), (0.5, 81), (1, 84), (2, 83), (2.5, 81), (3, 76)], [(0, 77), (1, 76), (1.5, 74), (2, 72), (3, 74)]]
    strum = [(0, True, 1.0), (1, True, 0.75), (1.5, False, 0.55), (2.5, False, 0.6), (3, True, 0.8), (3.5, False, 0.55)]
    nb = int(dur / BAR) + 2
    for b in range(nb):
        t0 = b * BAR
        if t0 > dur + 2:
            break
        intro = b < 2
        brk = b % 16 in (14, 15)
        for on, down, vel in strum:
            uke_strum(chords_bus, t0 + on * B, uke[b % 4], down, vel, 0.065)
        for beat in (1, 3):
            dry.add(t0 + beat * B, chuck(), 0.12, pan=0.05)
        if not intro:
            for e, sem in enumerate((0, 12, 7, 12, 0, 12, 7, 12)):
                bass_bus.add(t0 + e * B / 2, pluck_bass(midi(roots[b % 4] + sem), B / 2 * 0.8), 0.15 if not brk else 0.07)
        if not intro and not brk:
            for beat in range(4):
                kicks.append(t0 + beat * B); dry.add(t0 + beat * B, kick(0.6, 0.18), 0.4 if beat % 2 == 0 else 0.28)
            for beat in (1, 3):
                c = clap(); dry.add(t0 + beat * B, c, 0.16); rev.add(t0 + beat * B, c, 0.07)
            for e in range(8):
                dry.add(t0 + e * B / 2, shaker(), 0.05 if e % 2 else 0.03, pan=-0.3)
        if (b // 4) % 2 == 1 and not brk:
            lead_line(dry, rev, t0, B, mel[b % 4], lambda f, s: whistle(f, s, 0.8), 0.05, pan=0.15)
        if b % 8 == 7 and not intro and not brk:
            for k in range(4):
                dry.add(t0 + 3 * B + k * B / 4, tamb(), 0.04 + 0.02 * k, pan=0.3)
    fx_rev = (1.4, 7000)

elif style == 'E':  # Sari-sari Swing: swung strum, walking bass, finger snaps, glockenspiel
    BPM = 108; B = 60 / BPM; BAR = 4 * B
    swing = 0.11 * B
    roots = [43, 40, 36, 38]  # G Em C D
    walk = [[0, 4, 7, 4], [0, 3, 7, 3], [0, 4, 7, 4], [0, 4, 7, 9]]
    uke = [[67, 62, 67, 71], [67, 64, 67, 71], [67, 60, 64, 72], [69, 62, 66, 69]]
    mel = [[(0.5, 79), (1, 83), (1.5, 86), (2.5, 83), (3, 81)], [(0.5, 79), (1, 76), (2, 79), (3, 83)],
           [(0.5, 84), (1, 83), (1.5, 79), (2.5, 76), (3, 79)], [(0.5, 78), (1, 81), (1.5, 86), (2.5, 84), (3, 83)]]
    strum = [(0, True, 1.0), (0.5, False, 0.45), (1, True, 0.75), (1.5, False, 0.5), (2, True, 0.9), (2.5, False, 0.45), (3, True, 0.75), (3.5, False, 0.55)]
    nb = int(dur / BAR) + 2
    for b in range(nb):
        t0 = b * BAR
        if t0 > dur + 2:
            break
        intro = b < 2
        brk = b % 16 in (14, 15)
        for on, down, vel in strum:
            uke_strum(chords_bus, t0 + on * B + (swing if (on * 2) % 2 == 1 else 0), uke[b % 4], down, vel, 0.055)
        if not intro:
            for beat, sem in enumerate(walk[b % 4]):
                bass_bus.add(t0 + beat * B, pluck_bass(midi(roots[b % 4] + sem), B * 0.8), 0.17 if not brk else 0.08)
        if not intro and not brk:
            for beat in (0, 2):
                kicks.append(t0 + beat * B); dry.add(t0 + beat * B, kick(0.5, 0.18), 0.38)
            for beat in (1, 3):
                s = snap(); dry.add(t0 + beat * B, s, 0.24, pan=0.15); rev.add(t0 + beat * B, s, 0.08)
            for e in range(8):
                dry.add(t0 + e * B / 2 + (swing if e % 2 else 0), hat(), 0.04 if e % 2 else 0.025, pan=0.3)
        if (b // 4) % 2 == 1 and not brk:
            lead_line(dry, rev, t0, B, mel[b % 4], lambda f, s: bell(f, 0.55), 0.06, swing=swing, pan=-0.15)
    fx_rev = (1.5, 6500)

elif style == 'F':  # Fiesta Pop: driving eighth-note strum, four-on-the-floor, claps, marimba riff
    BPM = 124; B = 60 / BPM; BAR = 4 * B
    roots = [45, 40, 42, 38]  # A E F#m D
    uke = [[69, 64, 69, 73], [68, 64, 71, 71], [69, 61, 66, 69], [69, 62, 66, 74]]
    tones = [[69, 73, 76, 81], [68, 71, 76, 80], [66, 69, 73, 78], [66, 69, 74, 78]]
    riff = [0, 1, 2, 3, 2, 1, 2, 3]
    strum = [(0, True, 1.0), (0.5, False, 0.5), (1, True, 0.8), (1.5, False, 0.55), (2, True, 0.9), (2.5, False, 0.5), (3, True, 0.8), (3.5, False, 0.6)]
    nb = int(dur / BAR) + 2
    for b in range(nb):
        t0 = b * BAR
        if t0 > dur + 2:
            break
        intro = b < 2
        brk = b % 16 in (14, 15)
        for on, down, vel in strum:
            uke_strum(chords_bus, t0 + on * B, uke[b % 4], down, vel, 0.055)
        if not intro:
            for e in range(8):
                bass_bus.add(t0 + e * B / 2, pluck_bass(midi(roots[b % 4] + (12 if e % 2 else 0)), B / 2 * 0.85), 0.15 if not brk else 0.07)
        if not intro and not brk:
            for beat in range(4):
                kicks.append(t0 + beat * B); dry.add(t0 + beat * B, kick(0.8, 0.2), 0.44)
            for beat in (1, 3):
                c = clap(); dry.add(t0 + beat * B, c, 0.2); rev.add(t0 + beat * B, c, 0.08)
            for e in range(8):
                if e % 2:
                    dry.add(t0 + e * B / 2, tamb(), 0.05, pan=0.35)
        if (b // 8) % 2 == 1 and not brk:
            for e in range(8):
                s = marimba(midi(tones[b % 4][riff[e]]), 0.85)
                dry.add(t0 + e * B / 2, s, 0.06, pan=-0.2); rev.add(t0 + e * B / 2, s, 0.035)
        if b % 8 == 7 and not intro:
            for k in range(4):
                dry.add(t0 + 3 * B + k * B / 4, clap(), 0.06 + 0.03 * k)
    fx_rev = (1.4, 7000)

elif style == 'G':  # Soft Pulse: minimal electronic. A soft eighth-note pulse, warm pad, round sub, light drums
    BPM = 100; B = 60 / BPM; BAR = 4 * B
    prog = [([53, 57, 60, 64], 41), ([50, 53, 57, 60], 38), ([46, 50, 53, 57], 46), ([48, 52, 55, 57, 62], 48)]  # Fmaj7 Dm7 Bbmaj7 C6/9
    pulse = [2, 1, 3, 1, 2, 1, 3, 0]  # the chord tone each eighth plays
    motif = [[(0, 76), (1.5, 72), (2.5, 69)], [(0, 74), (1.5, 72), (3, 69)], [(0, 74), (1.5, 70), (2.5, 69)], [(0, 72), (1, 74), (2.5, 79)]]
    memo = {}
    nb = int(dur / BAR) + 2
    for b in range(nb):
        t0 = b * BAR
        if t0 > dur + 2:
            break
        notes, root = prog[b % 4]
        intro = b < 2
        brk = b % 16 in (14, 15)
        # warm pad, one chord a bar
        for k, nn in enumerate(notes[:4]):
            s = lp(saw(midi(nn), BAR + 0.4, detune=(-8, 8), bright=2600), 1100)
            s *= adsr(len(s), 0.5, 0.6, 0.85, 0.45, BAR)
            chords_bus.add(t0, s, 0.032, pan=-0.6 + 0.4 * k); rev.add(t0, s, 0.018)
        # the pulse: a soft pluck on every eighth, an octave up, the beat a little louder than the off-beat
        for e in range(8):
            nn = notes[pulse[e] % len(notes)] + 12
            if nn not in memo:
                memo[nn] = pluck(midi(nn), B / 2 * 0.9)
            v = (0.05 if e % 2 == 0 else 0.034) * (0.6 if intro or brk else 1)
            chords_bus.add(t0 + e * B / 2, memo[nn], v, pan=0.35 if e % 2 else -0.25); rev.add(t0 + e * B / 2, memo[nn], v * 0.45)
        if not intro:
            for on, ln in ((0, 1.4), (2.5, 1.2)):
                bass_bus.add(t0 + on * B, sub_bass(midi(root), ln * B), 0.24 if not brk else 0.1)
        if not intro and not brk:
            for beat in (0, 2):
                kicks.append(t0 + beat * B); dry.add(t0 + beat * B, kick(0.5, 0.2), 0.42)
            if b % 2:
                kicks.append(t0 + 2.5 * B); dry.add(t0 + 2.5 * B, kick(0.4, 0.16), 0.26)
            for beat in (1, 3):
                r = rim(); dry.add(t0 + beat * B, r, 0.09, pan=0.15); rev.add(t0 + beat * B, r, 0.05)
            for e in range(8):
                dry.add(t0 + e * B / 2, hat(), 0.065 if e % 2 else 0.04, pan=0.3)
        if (b // 8) % 2 == 1 and not brk:
            lead_line(dry, rev, t0, B, motif[b % 4], lambda f, s: bell(f, 0.45), 0.04, pan=-0.15)
    fx_rev = (2.4, 5500)

elif style == 'H':  # Glass Keys: mellow felt piano in broken chords, a soft beat, long sub notes
    BPM = 86; B = 60 / BPM; BAR = 4 * B
    swing = 0.03
    prog = [([57, 60, 64, 67], 45), ([53, 57, 60, 64], 41), ([48, 55, 60, 64], 36), ([55, 59, 62, 64], 43)]  # Am7 Fmaj7 C G6
    arp = [0, 2, 1, 3, 2, 3, 1, 2]
    mel = [[(0, 81), (1.5, 79), (2.5, 76)], [(0, 81), (2, 84), (3, 81)], [(0, 79), (1.5, 76), (2.5, 72)], [(0, 79), (1, 81), (2.5, 83)]]
    memo = {}

    def key(nn, ln, vel):
        k = (nn, round(ln, 3), vel)
        if k not in memo:
            memo[k] = felt(midi(nn), ln, vel)
        return memo[k]

    nb = int(dur / BAR) + 2
    for b in range(nb):
        t0 = b * BAR
        if t0 > dur + 2:
            break
        notes, root = prog[b % 4]
        intro = b < 2
        brk = b % 16 in (14, 15)
        # left hand: the root and the fifth above it, held for the bar
        for nn, v in ((notes[0] - 12, 0.9), (notes[0] - 5, 0.6)):
            s = key(nn, BAR * 0.9, v); chords_bus.add(t0, s, 0.075, pan=-0.25); rev.add(t0, s, 0.02)
        # right hand: a broken chord in eighths, softer off the beat; only the beats in the intro and the breaks
        for e in range(8):
            if (intro or brk) and e % 2:
                continue
            st = t0 + e * B / 2 + (swing if e % 2 else 0)
            s = key(notes[arp[e]] + 12, B * 0.9, 0.8)
            chords_bus.add(st, s, 0.075 if e % 2 == 0 else 0.052, pan=-0.3 + 0.2 * arp[e]); rev.add(st, s, 0.03)
        if not intro:
            for on, ln in ((0, 2.0), (2.5, 1.2)):
                bass_bus.add(t0 + on * B, sub_bass(midi(root), ln * B), 0.2 if not brk else 0.09)
        if not intro and not brk:
            for beat, v in ((0, 0.4), (2.5, 0.3)):
                kicks.append(t0 + beat * B); dry.add(t0 + beat * B, kick(0.4, 0.2), v)
            for beat in (1, 3):
                s = snap(); dry.add(t0 + beat * B, s, 0.13, pan=0.15); rev.add(t0 + beat * B, s, 0.07)
            for e in range(8):
                dry.add(t0 + e * B / 2 + (swing if e % 2 else 0), shaker(), 0.055 if e % 2 else 0.032, pan=-0.3)
        # a slow tune on top in every other four bars
        if (b // 4) % 2 == 1 and not brk:
            lead_line(dry, rev, t0, B, mel[b % 4], lambda f, s: felt(f, s, 0.7), 0.06, pan=0.2)
    fx_rev = (2.6, 5000)

elif style == 'I':  # Night Drive: clean deep house. Minor ninth stabs off the beat, a rolling bass, crisp hats
    BPM = 120; B = 60 / BPM; BAR = 4 * B
    prog = [([58, 62, 63, 67], 36), ([55, 60, 63, 67], 44), ([58, 62, 65, 67], 39), ([57, 60, 62, 65], 46)]  # Cm9 Abmaj7 Ebmaj9 Bbmaj9
    top = [[(0, 79), (0.75, 75), (2, 74)], [(0, 79), (0.75, 75), (2, 72)], [(0, 77), (0.75, 74), (2, 70)], [(0, 77), (0.75, 74), (2, 72)]]
    memo = {}
    nb = int(dur / BAR) + 2
    for b in range(nb):
        t0 = b * BAR
        if t0 > dur + 2:
            break
        notes, root = prog[b % 4]
        intro = b < 2
        brk = b % 16 in (14, 15)
        # a quiet pad under everything
        for k, nn in enumerate(notes):
            s = lp(saw(midi(nn), BAR + 0.3, detune=(-7, 7), bright=2400), 900)
            s *= adsr(len(s), 0.4, 0.5, 0.8, 0.4, BAR)
            chords_bus.add(t0, s, 0.02, pan=-0.6 + 0.4 * k); rev.add(t0, s, 0.012)
        # chord stabs off the beat: a soft pluck with an electric piano inside it
        for on, ln in ((0.5, 0.3), (1.5, 0.3), (2.25, 0.2), (3.5, 0.3)):
            for k, nn in enumerate(notes):
                kk = (nn, ln, brk)  # the breakdown's stabs are darker
                if kk not in memo:
                    a = pluck(midi(nn), ln * B, bright=1500 if brk else 2200); e_ = ep(midi(nn), ln * B, 0.6)
                    m = max(len(a), len(e_)); st_ = np.zeros(m); st_[:len(a)] += a; st_[:len(e_)] += 0.6 * e_
                    memo[kk] = st_
                chords_bus.add(t0 + on * B, memo[kk], 0.04, pan=-0.3 + 0.2 * k); rev.add(t0 + on * B, memo[kk], 0.02)
        if not intro:
            for on, sem in ((0.5, 0), (0.75, 0), (1.5, 0), (1.75, 12), (2.5, 0), (2.75, 0), (3.5, 0), (3.75, 7)):
                bass_bus.add(t0 + on * B, pluck_bass(midi(root + sem), 0.22 * B), 0.17 if not brk else 0.08)
        if not intro and not brk:
            for beat in range(4):
                kicks.append(t0 + beat * B); dry.add(t0 + beat * B, kick(0.8, 0.22), 0.5)
                dry.add(t0 + beat * B + B / 2, hat(True), 0.055, pan=0.25)
            for s16 in range(16):
                dry.add(t0 + s16 * B / 4, hat(), 0.035 if s16 % 2 else 0.02, pan=-0.3)
            for beat in (1, 3):
                c = clap(); dry.add(t0 + beat * B, c, 0.12); rev.add(t0 + beat * B, c, 0.07)
            dry.add(t0 + 3.75 * B, rim(), 0.07, pan=0.2)
        if (b // 8) % 2 == 1 and not brk:
            lead_line(dry, rev, t0, B, top[b % 4], lambda f, s: bell(f, 0.4), 0.04, pan=0.2)
    fx_rev = (2.2, 6000)

else:  # C
    BPM = 122; B = 60 / BPM; BAR = 4 * B
    prog = [([57, 60, 64, 67, 71], 45), ([53, 57, 60, 64, 67], 41), ([48, 52, 55, 59, 62], 48), ([55, 59, 62, 64, 69], 43)]  # Am9 Fmaj9 Cmaj9 G6/9
    arp = [0, 2, 3, 1, 4, 2, 3, 1]
    nb = int(dur / BAR) + 2
    for b in range(nb):
        t0 = b * BAR
        if t0 > dur + 2:
            break
        notes, root = prog[b % 4]
        intro = b < 2
        brk = b % 16 in (14, 15)
        # pad (slow attack, filtered)
        for k, nn in enumerate(notes[:4]):
            s = lp(saw(midi(nn), BAR + 0.3, detune=(-7, 7), bright=3000), 1400)
            s *= adsr(len(s), 0.35, 0.5, 0.8, 0.4, BAR)
            chords_bus.add(t0, s, 0.03, pan=-0.6 + 0.4 * k)
            rev.add(t0, s, 0.015)
        # offbeat EP stabs
        if not intro:
            for beat in range(4):
                for k, nn in enumerate(notes):
                    s = ep(midi(nn), B * 0.28, 0.6)
                    chords_bus.add(t0 + beat * B + B / 2, s, 0.045, pan=-0.3 + 0.15 * k)
                    rev.add(t0 + beat * B + B / 2, s, 0.02)
        # house bassline on offbeats with a pickup
        if not intro:
            for on, sem, ln in ((0.5, 0, 0.35), (1.5, 0, 0.35), (2.5, 0, 0.3), (2.75, 12, 0.2), (3.5, 0, 0.35)):
                bass_bus.add(t0 + on * B, sub_bass(midi(root - 12 + sem), ln * B), 0.28 if not brk else 0.12)
        if not intro and not brk:
            for beat in range(4):
                kicks.append(t0 + beat * B); dry.add(t0 + beat * B, kick(0.8, 0.22), 0.48)
                dry.add(t0 + beat * B + B / 2, hat(True), 0.06, pan=0.25)
            for s16 in range(16):
                dry.add(t0 + s16 * B / 4, shaker(), 0.045 if s16 % 2 else 0.025, pan=-0.35)
            dry.add(t0 + 3.75 * B, rim(), 0.08, pan=0.2)
            for beat in (1, 3):
                c = clap(); dry.add(t0 + beat * B, c, 0.1); rev.add(t0 + beat * B, c, 0.06)
        # 16th arp pluck in later sections
        if (b // 8) % 2 == 1 and not brk:
            for s16 in range(16):
                nn = notes[arp[s16 % 8]] + 12
                s = ks(midi(nn), 0.5, decay=0.99, bright=0.6)
                dry.add(t0 + s16 * B / 4, s, 0.022, pan=0.4 if s16 % 2 else -0.1)
                rev.add(t0 + s16 * B / 4, s, 0.015)
    fx_rev = (2.2, 6000)

# sidechain on chords + bass
g = sidechain_env(kicks, depth=0.5 if style in 'ACI' else 0.35 if style == 'G' else 0.25)
chords_bus.L *= g; chords_bus.R *= g
bass_bus.L *= g; bass_bus.R *= g
rl, rr = reverb(rev.L + chords_bus.L * 0.15, rev.R + chords_bus.R * 0.15, *fx_rev)
L = dry.L + 1.45 * chords_bus.L + bass_bus.L + 0.8 * rl
R = dry.R + 1.45 * chords_bus.R + bass_bus.R + 0.8 * rr
# tame the low end so the track translates to phone speakers
L = L - 0.45 * lp(L, 110); R = R - 0.45 * lp(R, 110)
# a touch of air
L = L + 0.25 * hp(L, 6000); R = R + 0.25 * hp(R, 6000)
# carve a little space for the voice (gentle dip around 2.5 kHz)
mid = (L + R) / 2; side = (L - R) / 2
dip = bp(mid, 1800, 3500)
mid -= 0.3 * dip
L, R = mid + side, mid - side
L = np.tanh(L * 1.1); R = np.tanh(R * 1.1)
n_end = int(dur * SR)
L, R = L[:n_end], R[:n_end]
fi = np.minimum(np.arange(n_end) / (0.8 * SR), 1)
fo = np.clip((n_end - np.arange(n_end)) / (2.5 * SR), 0, 1)
L *= fi * fo; R *= fi * fo
st = np.stack([L, R], 1)
st = st / np.abs(st).max() * 0.89
wavfile.write(out_path, SR, (st * 32767).astype(np.int16))
print('wrote', out_path, style, BPM, 'bpm')
