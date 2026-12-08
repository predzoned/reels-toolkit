"""Find speech per clip with an energy VAD; trim head/tail and cut pauses >= 0.5 s down to ~0.22 s.
Whisper word starts are often early, so the audio decides where speech is, not the words.
Usage: uv run python core/scripts/segments.py <reel>    ->  <work>/segments.json
"""
import json, sys
import numpy as np
from scipy.io import wavfile
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import work_dir, loudness  # noqa: E402
W = work_dir(sys.argv[1])
raw = json.load(open(f'{W}/transcript_raw.json', encoding='utf-8'))
HOP, MIN_PAUSE, SIDE = 0.01, 0.50, 0.12
# A word that trails off, or starts softly, goes on below the threshold. Keep up to SOFT_MAX s of that soft
# sound on each side of a cut, or the word sounds clipped even though its loud part is all there.
SOFT, SOFT_MAX = 14, 0.25
res = {}
for k, v in raw.items():
    sr, a = wavfile.read(f'{W}/audio16/{k}.wav'); a = a.astype(np.float32) / 32768
    n = int(HOP * sr); fr = len(a) // n
    db = loudness(a, n)
    floor, peak = np.percentile(db, 10), np.percentile(db, 95)
    thr = max(floor + 10, peak - 32)
    voiced = db > thr
    i = 0  # drop blips < 80 ms (clicks, breaths)
    while i < fr:
        if voiced[i]:
            j = i
            while j < fr and voiced[j]: j += 1
            if (j - i) * HOP < 0.08: voiced[i:j] = False
            i = j
        else:
            i += 1
    idx = np.where(voiced)[0]
    w = v['words']
    if not len(idx) or not w:  # a silent clip (Whisper can still "hear" words in silence)
        print(k, 'no speech found: left out of the cut. If it is b-roll or a screen recording, tell the creator.')
        continue
    soft = db > max(thr - SOFT, floor + 4)

    def tail(i, stop):  # first frame at or after i where the soft sound of the word before has ended
        j = i
        while j < stop and soft[j] and (j - i) * HOP < SOFT_MAX: j += 1
        return j

    def lead(i, stop):  # first frame of the soft sound that leads into the word starting at i
        j = i
        while j > stop and soft[j - 1] and (i - j) * HOP < SOFT_MAX: j -= 1
        return j

    vs = [i * HOP for i in idx if i * HOP >= max(0, w[0]['s'] - 0.6)]
    first = int(round((vs[0] if vs else w[0]['s']) / HOP))
    start = max(0, lead(first, 0) * HOP - 0.10)
    ve = [i * HOP for i in idx if i * HOP <= w[-1]['e'] + 0.6]
    last = int(round((ve[-1] if ve else w[-1]['e']) / HOP))
    end = min(len(a) / sr, tail(min(last + 1, fr), fr) * HOP + 0.22)
    keep, cur, run = [], start, None
    for i in range(int(start / HOP), min(fr, int(end / HOP))):
        if not voiced[i]:
            run = i if run is None else run
        else:
            if run is not None and (i - run) * HOP >= MIN_PAUSE:
                e = tail(run, i)
                s = lead(i, e)
                if e * HOP + SIDE < s * HOP - 0.10:  # still a pause left to cut once the soft edges are kept
                    keep.append([round(cur, 3), round(e * HOP + SIDE, 3)])
                    cur = round(s * HOP - 0.10, 3)
            run = None
    keep.append([round(cur, 3), round(end, 3)])
    if len(keep) > 1 and keep[0][1] - keep[0][0] < 0.4:  # leading lip smack / breath
        keep = keep[1:]
    # short bits with no word in them (a breath, a click, a sound while looking away) show up as dead shots
    has_word = lambda a, b: any(x['s'] < b - 0.05 and x['e'] > a + 0.05 for x in w)
    keep = [r for r in keep if r[1] - r[0] >= 0.8 or has_word(*r)] or keep
    res[k] = {'keep': [[float(x), float(y)] for x, y in keep], 'dur': round(len(a) / sr, 3), 'thr': round(float(thr), 1)}
    print(k, f"{res[k]['dur']:.1f}s -> {sum(y - x for x, y in keep):.1f}s")
if not res:
    sys.exit('No speech found in any clip, so there is nothing to cut. Check that the clips have sound.')
json.dump(res, open(f'{W}/segments.json', 'w', encoding='utf-8'), indent=1)
print('total', round(sum(sum(y - x for x, y in r['keep']) for r in res.values()), 1), 's')
