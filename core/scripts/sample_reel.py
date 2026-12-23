"""A sample reel without filming anything: made-up word timings and a drawn person in place of the clips. Each use case's
references/example/make_sample.py uses it to show its example scenes. For a real reel, data.json comes from captions.py and
aroll.mp4 from prep_aroll.py.
"""
import os
import re

from common import ffmpeg, run, save_json
from look_preview import drawn_person

FPS = 30


def on_frame(t):
    return round(round(t * FPS) / FPS, 4)


def timings(script):
    """{clip: what is said} -> (words, captions, timeline, seconds): about 2.8 words per second, with a rest after punctuation."""
    words, timeline, T = [], [], 0.0
    for k in sorted(script):
        start, t = T, T + 0.1
        for w in script[k].split():
            d = 0.14 + 0.04 * len(re.sub(r'[^\w]', '', w))
            words.append({'clip': k, 'text': w, 's': round(t, 3), 'e': round(t + d, 3)})
            t += d + 0.06 + (0.22 if re.search(r'[.,!?:]$', w) else 0)
        T = on_frame(t + 0.15)
        timeline.append({'clip': k, 'src': [0, round(T - start, 4)], 'start': round(start, 4), 'end': T})
    chunks, cur = [], []  # the same rules as captions.py
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if nxt is None or nxt['clip'] != w['clip'] or re.search(r'[.,!?:]$', w['text']) or len(cur) >= 3 or len(' '.join(x['text'] for x in cur)) >= 16:
            chunks.append(cur)
            cur = []
    caps = []
    for i, ch in enumerate(chunks):
        e = ch[-1]['e'] + 0.25
        if i + 1 < len(chunks):
            e = min(e, chunks[i + 1][0]['s'])
        caps.append({'s': ch[0]['s'], 'e': round(e, 3), 'words': ch})
    return words, caps, timeline, T


def write(app, script, cover, avatar):
    """data.json, the video and the two photos (`cover`: 1080 wide, `avatar`: 1240 wide, both without .jpg) in a reel's app."""
    words, caps, timeline, T = timings(script)
    pub = os.path.join(app, 'public')
    os.makedirs(os.path.join(pub, 'cands'), exist_ok=True)
    person, head = drawn_person()
    photo = os.path.join(pub, 'cands', cover + '.jpg')
    person.save(photo, quality=93)
    wide = person.resize((1240, 1920))
    wide.paste(person, (80, 0))
    wide.save(os.path.join(pub, 'cands', avatar + '.jpg'), quality=93)
    tall = head['chin'] - head['hair']
    w = min(1080, 1.3 * tall)
    save_json({'words': words, 'captions': caps, 'duration': T, 'timeline': timeline, 'head': {k: round(head[k]) for k in ('hair', 'chin')},
               'corner': {'x': round(540 - w / 2), 'y': round(max(0, head['hair'] - 0.17 * w)), 'w': round(w)}}, os.path.join(app, 'src', 'data.json'))
    run([ffmpeg(), '-v', 'error', '-y', '-loop', '1', '-i', photo, '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', f'{T:.3f}', '-r', str(FPS),
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-g', '15', '-pix_fmt', 'yuv420p', '-c:a', 'aac', os.path.join(pub, 'aroll.mp4')], check=True)
    print(f'sample ready: {T:.1f} s, {len(words)} words, {len(caps)} captions')
