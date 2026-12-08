"""Build a previewable sample from sample_script.json, without filming anything.

  uv run python use-cases/explainer-reels/references/example/make_sample.py <app_dir>

Writes <app_dir>/src/data.json with synthetic word timings (about 2.8 words per second, with pauses after
punctuation) and <app_dir>/public/aroll.mp4: a plain placeholder "talking head" (grey background, a face-sized
oval and the clip number) with silent audio, plus placeholder cover and end-card photos in <app_dir>/public/cands/, so
the example scenes can be rendered and looked at. The placeholder has no real face, so the video effects in
effects.json can't run on it.
For a real reel, data.json comes from core/scripts/captions.py and aroll.mp4 from core/scripts/prep_aroll.py.
"""
import json, os, re, subprocess, sys

app = sys.argv[1]
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', '..', '..', 'core', 'scripts'))
from common import ffmpeg  # noqa: E402  (finds ffmpeg where a fresh Windows install put it, too)
FFMPEG = ffmpeg()
script = json.load(open(os.path.join(here, 'sample_script.json'), encoding='utf-8'))
FPS = 30
q = lambda t: round(round(t * FPS) / FPS, 4)
words, timeline, T = [], [], 0.0
for k in sorted(script):
    start = T; t = T + 0.1
    for w in script[k].split():
        d = 0.14 + 0.04 * len(re.sub(r'[^\w]', '', w))
        words.append({'clip': k, 'text': w, 's': round(t, 3), 'e': round(t + d, 3)})
        t += d + 0.06 + (0.22 if re.search(r'[.,!?:]$', w) else 0)
    end = q(t + 0.15)
    timeline.append({'clip': k, 'src': [0, round(end - start, 4)], 'start': round(start, 4), 'end': end})
    T = end
# caption chunks, same rules as core/scripts/captions.py
chunks, cur = [], []
for i, w in enumerate(words):
    cur.append(i)
    nxt = words[i + 1] if i + 1 < len(words) else None
    txt = ' '.join(words[j]['text'] for j in cur)
    if nxt is None or nxt['clip'] != w['clip'] or re.search(r'[.,!?:]$', w['text']) or len(cur) >= 3 or len(txt) >= 16:
        chunks.append(cur); cur = []
caps = []
for ci, ch in enumerate(chunks):
    s = words[ch[0]]['s']; e = words[ch[-1]]['e'] + 0.25
    if ci + 1 < len(chunks): e = min(e, words[chunks[ci + 1][0]]['s'])
    caps.append({'s': round(s, 3), 'e': round(e, 3), 'words': [words[j] for j in ch]})
os.makedirs(f'{app}/src', exist_ok=True); os.makedirs(f'{app}/public', exist_ok=True)
# corner: the head-and-shoulders crop a full-screen list shows in its corner (CornerVideo in list.tsx). captions.py
# finds it from the face; this is what it would give for the placeholder drawn below.
json.dump({'words': words, 'captions': caps, 'duration': T, 'timeline': timeline, 'corner': {'x': 81, 'y': 71, 'w': 918}},
          open(f'{app}/src/data.json', 'w', encoding='utf-8'), indent=1)
# clip numbers on screen, when this ffmpeg has the text filter (some builds leave it out)
has_text = ' drawtext ' in subprocess.run([FFMPEG, '-hide_banner', '-filters'], capture_output=True, text=True).stdout
draw = "".join(f",drawtext=text='clip {s['clip']}':fontsize=60:fontcolor=white@0.6:x=60:y=1700:enable='between(t,{s['start']},{s['end']})'" for s in timeline) if has_text else ''
subprocess.run([FFMPEG, '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c=0x8a8f99:s=1080x1920:r={FPS}:d={T:.3f}',
                '-f', 'lavfi', '-i', f'anullsrc=r=48000:cl=mono', '-t', f'{T:.3f}',
                '-vf', f"drawbox=x=270:y=330:w=540:h=800:color=0xd9b99b:t=fill,drawbox=x=120:y=1150:w=840:h=770:color=0xf2f2f2:t=fill{draw}",
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '28', '-g', '15', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest',
                f'{app}/public/aroll.mp4'], check=True)
# placeholder cover and end-card photos (the names used in choices.ts)
os.makedirs(f'{app}/public/cands', exist_ok=True)
for name, w, x in [('06_0008', 1080, 0), ('06_0009_full', 1240, 80)]:
    subprocess.run([FFMPEG, '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c=0x8a8f99:s={w}x1920', '-frames:v', '1',
                    '-vf', f'drawbox=x={270 + x}:y=330:w=540:h=800:color=0xd9b99b:t=fill,drawbox=x={120 + x}:y=1150:w=840:h=770:color=0xf2f2f2:t=fill',
                    f'{app}/public/cands/{name}.jpg'], check=True)
print('sample ready:', round(T, 1), 's,', len(words), 'words,', len(caps), 'captions')
