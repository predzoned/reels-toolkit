"""Check the cut a-roll and its captions for things a viewer would notice, before building scenes.
Usage: uv run python core/scripts/check_cut.py <reel>               (all checks)
       uv run python core/scripts/check_cut.py <reel> --at 1:16       (what is said around 1:16)
       uv run python core/scripts/check_cut.py <reel> --at 1:16-1:20  (a range)
       uv run python core/scripts/check_cut.py <reel> --edges         (sheets of every shot's first and last frames)
       uv run python core/scripts/check_cut.py <reel> --motion        (sheets of the whole reel, 4 frames a second, to
                                                                       see the gestures before placing graphics)
       uv run python core/scripts/check_cut.py <reel> --motion 0:43-1:00   (one stretch)
Times are reel times (the same as in the preview and the rendered reel.mp4).
Checks:
- dead air: stretches with no spoken word (a wordless bit the cut kept, or a long pause)
- frozen video: the picture stops while the sound goes on (a camera stutter in the original clip; cutting
  pauses can't fix it, so cut it out or cover it with a full-screen graphic)
- caption timing: a word held on screen too long, or a run of words flashing by (the captions likely slipped
  from the voice there)
- sound at a shot edge: a shot ends or starts while the voice is still going (a word that sounds cut off; move
  that edge out to the silence in segments.json)
Needs prep_aroll.py and captions.py to have run.
"""
import json, re, subprocess, sys
import numpy as np

import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import work_dir, ffmpeg, haar, loudness  # noqa: E402
import footage  # noqa: E402

W = work_dir(sys.argv[1]); FPS = 30
d = json.load(open(f'{W}/app/src/data.json', encoding='utf-8'))
WORDS, TL, DUR = d['words'], d['timeline'], d['duration']
if not WORDS:
    sys.exit('The reel has no captions yet (no words in data.json): check transcript_fixed.json, then run captions.py again.')
mmss = lambda t: f'{int(t // 60)}:{t % 60:04.1f}'


def secs(s):
    m = re.fullmatch(r'(?:(\d+):)?(\d+(?:\.\d+)?)', s.strip())
    if not m:
        sys.exit(f'Not a time: {s} (use 1:16 or 76)')
    return int(m.group(1) or 0) * 60 + float(m.group(2))


def src_of(t):
    """Clip and second in the original clip for a reel time."""
    for s in TL:
        if s['start'] <= t <= s['end']:
            return s['clip'], s['src'][0] + (t - s['start']) * s.get('speed', 1.0)
    return None, None


def where(t):
    c, s = src_of(t)
    return f'clip {c} at {s:.2f}s' if c else 'end'


def said(a, b):
    return ' '.join(w['text'] for w in WORDS if w['e'] > a and w['s'] < b)


if '--at' in sys.argv:
    rng = sys.argv[sys.argv.index('--at') + 1].split('-')
    a = secs(rng[0]); b = secs(rng[1]) if len(rng) > 1 else a + 2
    print(f'{mmss(a)} to {mmss(b)}:')
    for w in WORDS:
        if w['e'] > a - 1 and w['s'] < b + 1:
            c, s = src_of(w['s'])
            sp = next((x.get('speed', 1.0) for x in TL if x['start'] <= w['s'] <= x['end']), 1.0)
            print(f"  {mmss(w['s'])}  {w['text']:<18} clip {w['clip']} at {s:6.2f}s" + (f'  (sped up {sp:g}x)' if sp != 1 else ''))
    sys.exit()

if '--motion' in sys.argv:
    # Where a graphic goes and when it moves depends on what the speaker does: a panel belongs on the side they
    # point or look at, and an animation lands on the gesture that goes with the word. Only looking can tell, so
    # lay the footage out at 4 frames a second, each frame with its time, the words being said, and a bar for how
    # loud the voice is there (a louder word is a stressed one).
    import cv2
    from common import imwrite
    i = sys.argv.index('--motion')
    rng = sys.argv[i + 1].split('-') if len(sys.argv) > i + 1 and not sys.argv[i + 1].startswith('--') else None
    a = secs(rng[0]) if rng else 0.0
    b = min(DUR, secs(rng[1]) if rng and len(rng) > 1 else a + 10 if rng else DUR)
    w, h, step, cols, rows = 216, 384, 0.25, 10, 8
    raw = subprocess.run([ffmpeg(), '-v', 'error', '-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', f'{W}/app/public/aroll.mp4', '-vf',
                          f'fps={1 / step:g},scale={w}:{h}', '-pix_fmt', 'bgr24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    frames = np.frombuffer(raw, np.uint8)[:len(raw) // (w * h * 3) * w * h * 3].reshape(-1, h, w, 3)
    pcm = subprocess.run([ffmpeg(), '-v', 'error', '-i', f'{W}/app/public/aroll.mp4', '-vn', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
                         capture_output=True).stdout
    au = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    lv = loudness(au, 160)  # 10 ms steps
    top = np.percentile(lv, 95)
    tiles = []
    for k, fr in enumerate(frames):
        t = a + k * step
        im = fr.copy()
        cv2.rectangle(im, (0, 0), (w, 40), (20, 15, 12), -1)
        cv2.putText(im, mmss(t), (5, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (59, 212, 255), 1, cv2.LINE_AA)
        cv2.putText(im, said(t, t + step)[:24], (5, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1, cv2.LINE_AA)
        seg = lv[int(t * 100):int((t + step) * 100)]
        loud = float(np.clip((seg.mean() - (top - 25)) / 25, 0, 1)) if len(seg) else 0.0
        cv2.rectangle(im, (0, h - 6), (int(w * loud), h), (59, 212, 255), -1)
        tiles.append(im)
    _os.makedirs(f'{W}/scan', exist_ok=True)
    per = cols * rows
    for n in range(0, len(tiles), per):
        part = tiles[n:n + per]
        part += [np.zeros_like(part[0])] * (-len(part) % cols)
        out = f'{W}/scan/motion_{n // per + 1}.jpg'
        imwrite(out, cv2.vconcat([cv2.hconcat(part[r:r + cols]) for r in range(0, len(part), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 82])
        print(f'{out}  ({mmss(a + n * step)} to {mmss(min(b, a + (n + per) * step))})')
    print('Each frame is a quarter second: its time, the words said, and a bar at the bottom for how loud the voice is.')
    print('Look where the hands point and the eyes look, and which words are stressed. A panel goes on the side the '
          'speaker points or looks at; a graphic comes in on the gesture that goes with its word.')
    sys.exit()

if '--edges' in sys.argv:
    # A shot that opens or ends on closed eyes or a look-away feels like the cut caught the speaker off guard. Only
    # looking can tell that from a normal blink, so lay out each shot's first and last frames, close on the eyes.
    import cv2
    from common import imwrite
    w, h = 540, 960
    head, tail = [0, 1, 2, 3, 5], [5, 3, 2, 1, 0]
    shots = [(round(s['start'] * FPS), round(s['end'] * FPS) - 1) for s in TL]
    frames_of = lambda a, b: [min(a + o, b) for o in head] + [max(b - o, a) for o in tail]
    want = {k for a, b in shots for k in frames_of(a, b)}
    p = subprocess.Popen([ffmpeg(), '-v', 'error', '-i', f'{W}/app/public/aroll.mp4', '-vf', f'scale={w}:{h}', '-pix_fmt', 'bgr24',
                          '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    got, i = {}, 0
    while len(buf := p.stdout.read(w * h * 3)) == w * h * 3:
        if i in want:
            got[i] = np.frombuffer(buf, np.uint8).reshape(h, w, 3)
        i += 1
    p.wait()
    face = haar('haarcascade_frontalface_default.xml')
    boxes = [b for k in sorted(got)[::5] for b in face.detectMultiScale(cv2.cvtColor(got[k], cv2.COLOR_BGR2GRAY), 1.1, 6, minSize=(120, 120))[:1]]
    x, y, fw, fh = np.median(boxes, axis=0).astype(int) if boxes else (90, 200, 360, 360)
    x0, x1, y0, y1 = max(0, x - fw // 5), min(w, x + fw + fw // 5), max(0, y), min(h, y + fh * 5 // 8)
    tw, th = 200, 200 * (y1 - y0) // (x1 - x0)

    def tile(k, label):
        t = cv2.resize(got[k][y0:y1, x0:x1], (tw, th), interpolation=cv2.INTER_AREA)
        cv2.putText(t, label, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1, cv2.LINE_AA)
        return t

    rows = [cv2.hconcat([tile(k, f'#{n} {mmss(k / FPS)}' if q in (0, 5) else f'{k - (a if q < 5 else b):+d}') for q, k in enumerate(frames_of(a, b))])
            for n, (a, b) in enumerate(shots)]
    _os.makedirs(f'{W}/scan', exist_ok=True)
    for i in range(0, len(rows), 12):
        imwrite(f'{W}/scan/edges_{i // 12 + 1}.jpg', cv2.vconcat(rows[i:i + 12]), [cv2.IMWRITE_JPEG_QUALITY, 88])
        print(f'{W}/scan/edges_{i // 12 + 1}.jpg')
    print('Each row is one shot: its first frames on the left, its last frames on the right. Look for closed eyes or a look-away.')
    sys.exit()

found = 0

# The a-roll's sound level in 10 ms steps. Word times come from Whisper and end early on a soft ending, so the
# checks below ask the sound itself where the voice really is.
SR = 16000
pcm = subprocess.run([ffmpeg(), '-v', 'error', '-i', f'{W}/app/public/aroll.mp4', '-vn', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                     capture_output=True).stdout
au = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
db = loudness(au, SR // 100)
NEAR = 25  # within this many dB of the voice's own level it is still a word, not room sound
voiced = np.percentile(db, 95) - NEAR
quiet = lambda a, b: float((db[int(a * 100):int(b * 100)] <= voiced).sum()) / 100  # seconds of a stretch with no voice

# 1. dead air: a gap between words counts only for the part where the voice has really stopped (a word that trails
#    off is not dead air, and trimming it to the word's end time would clip it)
MIN_GAP = 0.6
gaps = [(0.0, WORDS[0]['s'])] + [(WORDS[i - 1]['e'], WORDS[i]['s']) for i in range(1, len(WORDS))] + [(WORDS[-1]['e'], DUR)]
gaps = [(a, b) for a, b in gaps if b - a >= MIN_GAP and quiet(a, b) >= MIN_GAP]
print(f'Dead air ({MIN_GAP} s or more with no word): {len(gaps) or "none"}')
for a, b in gaps:
    print(f'  {mmss(a)} to {mmss(b)} ({b - a:.1f} s), {where(a + 0.05)}: "{said(a - 1.5, a)}" ... "{said(b, b + 1.5)}"')
found += len(gaps)

# 2. frozen video: compare each frame with the one before, on small gray frames
w, h = 108, 192
p = subprocess.Popen([ffmpeg(), '-v', 'error', '-i', f'{W}/app/public/aroll.mp4', '-vf', f'scale={w}:{h},format=gray',
                      '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
diffs, prev = [], None
while True:
    buf = p.stdout.read(w * h * 300)
    if not buf:
        break
    fr = np.frombuffer(buf, np.uint8)[:len(buf) // (w * h) * w * h].reshape(-1, h, w).astype(np.int16)
    if prev is not None:
        fr = np.concatenate([prev[None], fr])
    diffs.extend(np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2)).tolist())
    prev = fr[-1]
p.wait()
still = np.array(diffs) < 0.15  # a talking head never holds this still; only a repeated frame does
freezes, i = [], 0
while i < len(still):
    if still[i]:
        j = i
        while j < len(still) and still[j]:
            j += 1
        if j - i >= 3:  # 4 or more identical frames in a row
            a, b = (i + 1) / FPS, (j + 1) / FPS
            if freezes and a - freezes[-1][1] <= 0.25:  # one stutter often freezes in short bursts
                freezes[-1] = (freezes[-1][0], b)
            else:
                freezes.append((a, b))
        i = j
    else:
        i += 1
voice = footage.load(W)['voice']  # only a voice: there is no picture to freeze
freezes = [x for x in freezes if not any(s['clip'] in voice and s['start'] <= sum(x) / 2 <= s['end'] for s in TL)]
print(f'Frozen video (picture stops, sound goes on): {len(freezes) or "none"}')
for a, b in freezes:
    print(f'  {mmss(a)} to {mmss(b)} ({b - a:.2f} s), {where(a)}: during "{said(a - 0.5, b + 0.5)}"')
found += len(freezes)

# 3. caption timing
held = [x for x in WORDS if x['e'] - x['s'] > 1.2]
flash, run = [], []
for x in WORDS + [None]:
    if x and x['e'] - x['s'] < 0.12:
        run.append(x)
        continue
    if len(run) >= 3:
        flash.append(run)
    run = []
print(f'Caption timing to check: {len(held) + len(flash) or "none"}')
for x in held:
    print(f"  {mmss(x['s'])} \"{x['text']}\" stays {x['e'] - x['s']:.1f} s, {where(x['s'])}")
for r in flash:
    print(f"  {mmss(r[0]['s'])} \"{' '.join(x['text'] for x in r)}\" flash by, {where(r[0]['s'])}")
found += len(held) + len(flash)

# 4. sound at a shot edge: the voice is still going in a shot's last moments, or already going in its first ones.
#    An edge moved to "where the word ends" by Whisper's times clips a word that trails off.
edges = []
for i, s in enumerate(TL):
    k0, k1 = int(round(s['start'] * 100)), int(round(s['end'] * 100))
    if i > 0 and db[k0:k0 + 5].mean() > voiced:
        edges.append((s['start'], 'starts', s['start'] + 0.05, said(s['start'], s['start'] + 1.2)))
    if i < len(TL) - 1 and db[max(0, k1 - 5):k1].mean() > voiced:
        edges.append((s['end'], 'ends', s['end'] - 0.05, said(s['end'] - 1.2, s['end'])))
print(f'Sound at a shot edge (a word may sound cut off): {len(edges) or "none"}')
for t, kind, at, words in edges:
    print(f'  {mmss(t)} a shot {kind} while the voice is going, {where(at)}: "{words}"')
found += len(edges)

print('All clear.' if not found else 'Look at each one in a still or the preview, and fix what a viewer would notice.')
