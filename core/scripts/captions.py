"""Align the corrected transcript to Whisper word timings, map to the cut timeline, build caption chunks.
Usage: uv run python core/scripts/captions.py <reel>
Needs <work>/transcript_fixed.json: {"01": "corrected text of clip 1", ...} (what was actually said; the video wins over the script).
Writes <work>/app/src/data.json with words, captions, duration and timeline for Remotion, plus how the reel is
framed: "head" (hair top and chin, so split screens keep the whole head in view, see layout.tsx) and "corner" (the
head-and-shoulders crop that full-screen lists show in their corner, CornerVideo in list.tsx).
"""
import json, re, difflib
import numpy as np
from scipy.io import wavfile

import sys
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import work_dir, ffmpeg, loudness  # noqa: E402
WORK = work_dir(sys.argv[1])
raw = json.load(open(f'{WORK}/transcript_raw.json', encoding='utf-8'))
fixed = json.load(open(f'{WORK}/transcript_fixed.json', encoding='utf-8'))
timeline = json.load(open(f'{WORK}/timeline.json', encoding='utf-8'))
seginfo = json.load(open(f'{WORK}/segments.json', encoding='utf-8'))
HOP = 0.01


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def voiced_mask(k):
    sr, a = wavfile.read(f'{WORK}/audio16/{k}.wav'); a = a.astype(np.float32) / 32768
    return loudness(a, int(HOP * sr)) > seginfo[k]['thr']


def to_timeline(k, t):
    segs = [s for s in timeline if s['clip'] == k]
    for i, s in enumerate(segs):
        a, b = s['src']
        if t < a:
            return s['start']
        if a <= t <= b:
            return s['start'] + (t - a) / s.get('speed', 1.0)  # sped-up pieces (speed.json) play faster
    return segs[-1]['end']


def piece_start(k, t):
    """Where the kept piece that holds clip time t starts in the clip, or None if t was cut."""
    return next((s['src'][0] for s in timeline if s['clip'] == k and s['src'][0] - 0.05 <= t <= s['src'][1] + 0.05), None)


def align(cn, wn, W, gap=-0.45):
    """Line the corrected words up with Whisper's words, in order, matching words that sound alike
    ("umupo" ~ "umupuwa", "bangko" ~ "bankok"). A plain diff jumps to the longest exact match instead, which
    pairs a repeated phrase ("ako sa ... ako sa") with the wrong sentence and squeezes or stretches captions.
    Returns (start, end) per corrected word, or None where Whisper has nothing (filled in by the caller)."""
    n, m = len(cn), len(wn)
    sim = [[difflib.SequenceMatcher(None, a, b).ratio() if a and b else 0.0 for b in wn] for a in cn]
    S = np.zeros((n + 1, m + 1)); P = np.zeros((n + 1, m + 1), dtype=np.int8)  # 0 pair, 1 skip corrected, 2 skip whisper
    S[1:, 0] = gap * np.arange(1, n + 1); S[0, 1:] = gap * np.arange(1, m + 1); P[1:, 0] = 1; P[0, 1:] = 2
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            opts = (S[i - 1, j - 1] + 2 * sim[i - 1][j - 1] - 1, S[i - 1, j] + gap, S[i, j - 1] + gap)
            P[i, j] = int(np.argmax(opts)); S[i, j] = opts[P[i, j]]
    pairs, i, j = [], n, m
    while i > 0 or j > 0:
        p = P[i, j]
        if p == 0:
            pairs.append((i - 1, j - 1)); i, j = i - 1, j - 1
        elif p == 1:
            pairs.append((i - 1, None)); i -= 1
        else:
            pairs.append((None, j - 1)); j -= 1
    pairs.reverse()
    times, skipped = [None] * n, None
    for ci, wj in pairs:
        if ci is None:  # a Whisper token with no corrected word: often the first half of a split word ("nag" "-deposito")
            skipped = wj if skipped is None else skipped
        elif wj is not None:
            s0 = W[wj]['s']
            if skipped is not None and s0 - W[wj - 1]['e'] < 0.1:
                s0 = W[skipped]['s']
            times[ci] = (s0, W[wj]['e']); skipped = None
    return times


if not timeline:
    sys.exit('The cut is empty (timeline.json): run segments.py and prep_aroll.py first, and check that the clips have speech.')
words_out = []
for k in sorted(fixed):
    # A clip with nothing in the cut has no place for captions: no speech was found in it (segments.py left it
    # out), or every take of it was cut. Its words are left out too, and said so.
    if k not in seginfo or not raw.get(k, {}).get('words') or not any(s['clip'] == k for s in timeline):
        if fixed[k].strip():
            print(f'clip {k}: nothing of it is in the cut (no speech found, or all of it was cut), so its words in '
                  'transcript_fixed.json get no captions.')
        continue
    # Whisper sometimes gives one word as two tokens ("sa" + "'yo", "mag" + "-type"); the second half has no space in
    # front. Left apart, the half pairs with the next short word ("'yo" with "O") and that caption shows a beat early.
    W = []
    for w in raw[k]['words']:
        if W and not w['w'].startswith(' ') and w['s'] - W[-1]['e'] < 0.3:
            W[-1] = {**W[-1], 'w': W[-1]['w'] + w['w'], 'e': w['e']}
        else:
            W.append(dict(w))
    vm = voiced_mask(k)
    # refine whisper starts: push a start sitting in silence to the next voiced frame
    for w in W:
        i = int(w['s'] / HOP)
        j = i
        while j < len(vm) and not vm[j] and (j - i) * HOP < 0.8:
            j += 1
        if j < len(vm) and vm[j]:
            w['s'] = max(w['s'], j * HOP - 0.02)
        w['e'] = max(w['e'], w['s'] + 0.08)
    C = fixed[k].split()
    cn = [norm(c) for c in C]
    wn = [norm(w['w']) for w in W]
    times = align(cn, wn, W)
    # fill gaps (inserted words) by interpolation between neighbours
    for i in range(len(C)):
        if times[i] is None:
            prev = next((times[j][1] for j in range(i - 1, -1, -1) if times[j]), W[0]['s'])
            nxt_i = next((j for j in range(i + 1, len(C)) if times[j]), None)
            nxt = times[nxt_i][0] if nxt_i is not None else W[-1]['e']
            # Across a cut, the words Whisper missed are nearly always the soft first words of the next take ("Ang",
            # "Sa", "Kaya"). Keep them with that take, or they pop up on the last frames of the shot before it.
            ps = piece_start(k, nxt) if nxt_i is not None else None
            if ps is not None and prev < ps:
                prev = ps
            run = [j for j in range(i, nxt_i if nxt_i is not None else len(C))]
            for r, j in enumerate(run):
                times[j] = (prev + (nxt - prev) * r / len(run), prev + (nxt - prev) * (r + 1) / len(run))
    for c, (s, e) in zip(C, times):
        ts, te = to_timeline(k, s), to_timeline(k, e)
        words_out.append({'clip': k, 'text': c, 's': round(ts, 3), 'e': round(max(te, ts + 0.06), 3)})

# monotonic
for i in range(1, len(words_out)):
    if words_out[i]['s'] < words_out[i - 1]['s']:
        words_out[i]['s'] = words_out[i - 1]['s'] + 0.01

# chunks: up to 3 words / ~18 chars, break after punctuation and at clip changes
chunks, cur = [], []
for i, w in enumerate(words_out):
    cur.append(i)
    txt = ' '.join(words_out[j]['text'] for j in cur)
    nxt = words_out[i + 1] if i + 1 < len(words_out) else None
    brk = (nxt is None or nxt['clip'] != w['clip'] or re.search(r"[.,!?:]$", w['text'])
           or len(cur) >= 3 or len(txt) >= 16 or (nxt and nxt['s'] - w['e'] > 0.35))
    if brk:
        chunks.append(cur); cur = []
caps = []
for ci, ch in enumerate(chunks):
    s = words_out[ch[0]]['s']
    e = words_out[ch[-1]]['e'] + 0.25
    if ci + 1 < len(chunks):
        e = min(e, words_out[chunks[ci + 1][0]]['s'])
    caps.append({'s': round(s, 3), 'e': round(e, 3), 'words': [words_out[j] for j in ch]})
total = timeline[-1]['end']


def framing(video, n=12):
    """How the reel is framed, from n frames, in 1080x1920 pixels:
    - head: {hair, chin}, the hair top and the chin. layout.tsx fits split screens and captions to it.
    - corner: {x, y, w} (height = w * 4/3), head and shoulders for CornerVideo (list.tsx). The hair top sits about one
      face width above the face centre.
    Empty when no face is found: the layout then uses its standard positions."""
    import subprocess
    from person import Person
    person, seen = Person(), []
    for i in range(n):
        t = total * (i + 0.5) / n
        raw = subprocess.run([ffmpeg(), '-v', 'error', '-ss', f'{t:.2f}', '-i', video, '-frames:v', '1', '-vf', 'scale=540:960',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        if len(raw) < 540 * 960 * 3:
            continue
        head = person.head(np.frombuffer(raw, np.uint8).reshape(960, 540, 3))
        if head:
            seen.append({k: v * 2 for k, v in head.items()})  # back to 1080x1920
    if not seen:
        return {}
    mid = lambda k: float(np.median([s[k] for s in seen]))  # noqa: E731
    fx, fy, fw = mid('cx'), mid('cy'), mid('fw')
    w = min(1080.0, fw * 1.7); h = w * 4 / 3
    x = min(max(0.0, fx - w / 2), 1080 - w); y = min(max(0.0, fy - fw * 1.05 - fw * 0.17), 1920 - h)
    # the head moves while talking: take it a little taller than usual, without the odd extreme frame
    hair, chin = np.percentile([s['hair'] for s in seen], 20), np.percentile([s['chin'] for s in seen], 80)
    return {'head': {'hair': round(float(hair)), 'chin': round(float(chin))}, 'corner': {'x': round(x), 'y': round(y), 'w': round(w)}}


data = {'words': words_out, 'captions': caps, 'duration': total, 'timeline': timeline}
data.update(framing(f'{WORK}/app/public/aroll.mp4'))
json.dump(data,
          open(f'{WORK}/app/src/data.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(words_out), 'words', len(caps), 'captions', 'duration', total)
if 'head' in data:
    print(f"head: hair top y {data['head']['hair']}, chin y {data['head']['chin']}")
    if data['head']['chin'] > 1380:
        print('The face sits low in the frame: place the full-face captions yourself (style.md, Canvas and safe zones).')
else:
    print('No face found: split screens use the standard position. Check a still of each.')
