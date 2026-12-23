"""Cut, crop to 9:16, grade and join the clips, clean the voice, then trim remaining pauses >= 0.4 s.
Usage: uv run python core/scripts/prep_aroll.py <reel>
Outputs: <work>/app/public/aroll.mp4 (1080x1920, 30 fps, processed voice), <work>/timeline.json
Notes that cost time before:
- Encode each segment with its own ffmpeg call (-ss before -i). One filter graph with many trims of a
  4K source runs out of memory.
- Cut the joined file with select/aselect on FRAME INDICES (between(n,a,b)) and asetnsamples=1600 so
  audio chunks line up with 1/30 s frames. Time-based between(t,...) drops frames at rounded edges and
  drifts the audio.
"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.io import wavfile

import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import footage_color, work_dir, ffmpeg, loudness  # noqa: E402
from person import crop_916  # noqa: E402
W = work_dir(sys.argv[1]); FPS = 30
q = lambda t: round(round(t * FPS) / FPS, 4)
seg = json.load(open(f'{W}/segments.json', encoding='utf-8'))
clips = {os.path.basename(p).split('.')[0]: f'{W}/clips/{p}' for p in os.listdir(f'{W}/clips')}

# Optional speed-ups for lines that drag: <work>/speed.json = [{"clip": "01", "from": 29.73, "to": 34.89, "speed": 1.15}]
# (seconds in the original clip). Video and voice play faster, pitch stays the same. Keep it to 1.1-1.2 so it
# sounds natural, and start/end on an existing cut, or the jump-cut zoom changes mid-sentence.
SPEED = json.load(open(f'{W}/speed.json', encoding='utf-8')) if os.path.exists(f'{W}/speed.json') else []


def pieces(k, a, b):
    """A kept range split at this clip's speed-up boundaries: [(start, end, speed), ...]."""
    rs = [(q(r['from']), q(r['to']), float(r['speed'])) for r in SPEED if r['clip'] == k]
    cuts = sorted({a, b, *[x for f0, f1, _ in rs for x in (f0, f1) if a < x < b]})
    return [(x, y, next((sp for f0, f1, sp in rs if f0 <= x and y <= f1), 1.0)) for x, y in zip(cuts, cuts[1:])]


import creator_profile  # noqa: E402
GRADE = creator_profile.video_filter()
timeline, T, jobs = [], 0.0, []
for k in sorted(seg):
    cf, crop_tag = crop_916(clips[k])
    lut, lut_tag = footage_color(clips[k])
    i = 0
    for ka, kb in seg[k]['keep']:
        for a, b, sp in pieces(k, q(ka), q(kb)):
            d = round(b - a, 4) if sp == 1 else round(round((b - a) / sp * FPS) / FPS, 4)
            tag = ('' if sp == 1 else f'_x{sp:g}') + ('' if GRADE else '_asfilmed') + crop_tag + lut_tag
            name = f'{W}/prep/{k}_{i}_{round(a * 1000)}-{round(b * 1000)}{tag}.mov'  # the cut, the grade, the crop and the color conversion are in the name, so changes never reuse old files
            i += 1
            timeline.append({'clip': k, 'src': [a, b], 'start': round(T, 4), 'end': round(T + d, 4), 'file': name, 'speed': sp}); T += d
            if os.path.exists(name):
                continue
            jobs.append([ffmpeg(), '-v', 'error', '-y', '-ss', str(a), '-i', clips[k], '-t', str(d),
                         '-vf', ('' if sp == 1 else f'setpts=(PTS-STARTPTS)/{sp},') + f'fps={FPS},{cf},scale=1080:1920:flags=lanczos,' + (f'{lut},' if lut else '') + (f'{GRADE},' if GRADE else '') + 'setsar=1',
                         '-af', ('' if sp == 1 else f'atempo={sp},') + f'aresample=48000,afade=t=in:d=0.008,afade=t=out:st={max(0, d - 0.012):.4f}:d=0.012',
                         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-g', '15', '-pix_fmt', 'yuv420p', '-r', str(FPS),
                         '-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '1', name.replace('.mov', '.tmp.mov')])


def run(cmd):
    done = cmd[-1].replace('.tmp.mov', '.mov')
    subprocess.run(cmd, check=True); os.rename(cmd[-1], done); return done


if not timeline:
    sys.exit('Nothing to cut: segments.json keeps no part of any clip. Check that the clips have speech.')
with ThreadPoolExecutor(max(2, min(4, (os.cpu_count() or 2) // 2))) as ex:
    for r in ex.map(run, jobs):
        print('encoded', os.path.basename(r), flush=True)
with open(f'{W}/prep/list.txt', 'w', encoding='utf-8') as f:
    for s in timeline:
        f.write(f"file '{os.path.basename(s['file'])}'\n")
subprocess.run([ffmpeg(), '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'list.txt', '-c', 'copy', 'aroll_raw.mov'], cwd=f'{W}/prep', check=True)
subprocess.run([ffmpeg(), '-v', 'error', '-y', '-i', f'{W}/prep/aroll_raw.mov', '-map', '0:a', '-af',
                'highpass=f=80,afftdn=nr=8:nf=-40,equalizer=f=200:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=2.5,'
                'acompressor=threshold=0.08:ratio=3:attack=5:release=90:makeup=2,loudnorm=I=-16:TP=-1.5:LRA=9',
                '-ar', '48000', '-ac', '1', '-c:a', 'pcm_s16le', f'{W}/prep/voice.wav'], check=True)
print('first pass', round(T, 2), 's')

# ---- second pass: trim remaining pauses >= 0.4 s on the joined file ----
# Two things keep a cut from sounding like it clipped a word:
# - A word that trails off (or starts softly) goes on below the threshold, so the pause is counted from where the
#   soft sound ends, not from where the loud part ends (up to SOFT_MAX s on each side).
# - "hold" in segments.json ({"01": {"keep": [...], "hold": [[start, end], ...]}}, seconds in the clip): pauses
#   inside these stretches are never cut (a list said slowly, a motto, a beat the creator wants kept).
MIN_PAUSE, SIDE, SOFT, SOFT_MAX = 0.40, 0.12, 14, 0.25
sr, a = wavfile.read(f'{W}/prep/voice.wav'); a = a.astype(np.float32) / 32768
HOP = 0.01; n = int(sr * HOP); fr = len(a) // n
db = loudness(a, n)
thr = max(np.percentile(db, 8) + 9, np.percentile(db, 95) - 34)
voiced = db > thr; dur = len(a) / sr
soft = db > max(thr - SOFT, np.percentile(db, 8) + 3)
HOLD = {k: v.get('hold', []) for k, v in seg.items()}


def held(t):
    """Is this moment of the joined file inside a stretch the creator wants left uncut?"""
    for s in timeline:
        if s['start'] <= t <= s['end']:
            src = s['src'][0] + (t - s['start']) * s.get('speed', 1.0)
            return any(h0 <= src <= h1 for h0, h1 in HOLD.get(s['clip'], []))
    return False


cuts, i = [], 0
while i < fr:
    if not voiced[i]:
        j = i
        while j < fr and not voiced[j]: j += 1
        if (j - i) * HOP >= MIN_PAUSE:
            p, q1 = i, j
            while p < q1 and soft[p] and (p - i) * HOP < SOFT_MAX: p += 1
            while q1 > p and soft[q1 - 1] and (j - q1) * HOP < SOFT_MAX: q1 -= 1
            c0, c1 = p * HOP + SIDE, q1 * HOP - SIDE
            if c1 - c0 >= 2 / FPS and not held((c0 + c1) / 2): cuts.append((c0, c1))
        i = j
    else:
        i += 1
keep, cur = [], 0.0
for s, e in cuts:
    keep.append((q(cur), q(s))); cur = e
keep.append((q(cur), q(dur)))
keep = [(s, e) for s, e in keep if e - s >= 2 / FPS]
new, pos = [], 0.0
for k0, k1 in keep:
    for s in timeline:
        lo, hi = max(k0, s['start']), min(k1, s['end'])
        if hi - lo >= 1 / FPS - 1e-6:
            off, sp = lo - s['start'], s.get('speed', 1.0)  # a sped-up piece covers `speed` seconds of the clip per second
            new.append({'clip': s['clip'], 'src': [round(s['src'][0] + off * sp, 4), round(s['src'][0] + (off + hi - lo) * sp, 4)],
                        'start': round(pos, 4), 'end': round(pos + hi - lo, 4), 'old': [round(lo, 4), round(hi, 4)], 'speed': sp})
            pos += hi - lo
terms = [f'between(n,{round(s["old"][0] * FPS)},{round(s["old"][1] * FPS) - 1})' for s in new]
# ffmpeg can't parse a flat sum of ~100+ terms (long reels have more), so sum them in bracketed groups of 40
expr = '+'.join('(' + '+'.join(terms[i:i + 40]) + ')' for i in range(0, len(terms), 40))
subprocess.run([ffmpeg(), '-v', 'error', '-y', '-i', f'{W}/prep/aroll_raw.mov', '-i', f'{W}/prep/voice.wav', '-filter_complex',
                f"[0:v]select='{expr}',setpts=N/{FPS}/TB[v];[1:a]asetnsamples=n=1600:p=0,aselect='{expr}',asetpts=N/SR/TB[a]",
                '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-g', '15', '-pix_fmt', 'yuv420p',
                '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k', f'{W}/app/public/aroll.tmp.mp4'], check=True)
os.replace(f'{W}/app/public/aroll.tmp.mp4', f'{W}/app/public/aroll.mp4')
json.dump(new, open(f'{W}/timeline.json', 'w', encoding='utf-8'), indent=1)
print('pauses cut:', len(cuts), '| final a-roll', round(pos, 2), 's |', len(new), 'segments')
