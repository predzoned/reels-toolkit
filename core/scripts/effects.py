"""Add calm video effects to the cut a-roll, before Remotion adds captions and graphics.
Usage: uv run python core/scripts/effects.py <reel>                   (apply .work/<reel>/effects.json)
       uv run python core/scripts/effects.py <reel> --still 4.5,15.2  (check frames only -> .work/<reel>/stills/fx*.png)
       uv run python core/scripts/effects.py --list                   (the four effects)
effects.json: {"effects": [{"fx": "key-word", "start": ["03", "lights"], "end": 12.4, "text": "focus"}, ...]}
- Four effects, in the look's colors: key-word, reveal, takeaway, old-way. Options are in
  core/references/effects.md.
- They find the creator's face and cut the creator out of the room, so a word can sit above the head and the
  room can dim or soften around them. The creator's own pixels are never changed.
- start/end: reel seconds, or a spoken word like T() in the scenes: ["03", "lights"], ["03", "lights", 1, "e"],
  and an optional 5th item shifts it (["03", "lights", 0, "s", -0.2]). Word cues move with the cut.
Writes <work>/app/public/aroll_fx.mp4 and points the preview at it ("video" in app/src/data.json); captions hide
while a word sits above the head ("fxHide"). captions.py rewrites data.json without both, so after any new cut run
this again. An empty list goes back to the plain a-roll.
"""
import json
import os
import re
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FONTS, work_dir, ffmpeg, ffprobe, imwrite, load_json, save_json  # noqa: E402
from person import Person  # noqa: E402

EFFECTS = {
    'key-word': 'a word fades in and rises above the head, thin serif',
    'reveal': 'the room dims, the creator stays lit, a gentle push',
    'takeaway': 'a slow push-in while the room softens',
    'old-way': 'a word appears above the head, then a thin line crosses it out',
}
WORDS = ('key-word', 'old-way')  # these show a word: they need "text" and room above the head, and captions hide
WORD_ROOM = 0.17  # a word above the head needs the hair top at least this far down the frame
TOP_SAFE = 0.09   # keep words below this part of the frame (platform buttons sit there)


# ---------- small helpers ----------
def ease(x):
    """0 to 1, slow at both ends."""
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ease_out(x):
    """0 to 1, fast first, then settling."""
    return 1 - (1 - min(1.0, max(0.0, x))) ** 3


def in_out(t, dur, fade_in, fade_out):
    """1 in the middle of an effect, easing from 0 at its start and back to 0 at its end."""
    return min(ease(t / fade_in), ease((dur - t) / fade_out))


def rgb(hex_color):
    h = str(hex_color).lstrip('#')
    if not re.fullmatch(r'[0-9a-fA-F]{6}', h):
        sys.exit(f'Not a color: "{hex_color}". Write it like #FDFBF4.')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def norm(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def cue(v, words):
    """A time: a number, or [clip, word, nth=0, 's'|'e', shift=0] resolved like T() in lib.ts."""
    if not isinstance(v, list):
        return float(v)
    clip, w = str(v[0]).zfill(2), v[1]
    n = int(v[2]) if len(v) > 2 else 0
    which = v[3] if len(v) > 3 else 's'
    in_clip = [x for x in words if x['clip'] == clip]
    hits = [x for x in in_clip if norm(x['text']) == norm(w)] or [x for x in in_clip if norm(x['text']).startswith(norm(w))]
    if not hits:
        sys.exit(f'cue not found: clip {clip}, word "{w}". Check the word in check_cut.py --at, or use seconds.')
    return round(hits[min(n, len(hits) - 1)][which] + (float(v[4]) if len(v) > 4 else 0), 3)


# ---------- the plan ----------
def resolve(plan, words, colors):
    """effects.json -> a checked list with times in seconds and the look's colors (its palette) filled in."""
    out, problems = [], []
    for i, d in enumerate(plan, 1):
        d = dict(d)
        name = str(d.get('fx', '')).lower().strip()
        if name not in EFFECTS:
            problems.append(f"#{i}: unknown effect '{d.get('fx')}'. The four are: {', '.join(EFFECTS)}")
            continue
        d['fx'] = name
        gone = [k for k in ('start', 'end') if k not in d]
        if gone:
            problems.append(f'#{i} {name}: needs ' + ' and '.join(f'"{k}"' for k in gone))
            continue
        d['start'], d['end'] = cue(d['start'], words), cue(d['end'], words)
        if d['end'] - d['start'] < 0.8:
            problems.append(f"#{i} {name}: runs from {d['start']} to {d['end']}. Give it at least 0.8 seconds")
            continue
        if name in WORDS:
            d['text'] = str(d.get('text', '')).strip()
            if not d['text']:
                problems.append(f'#{i} {name}: fill in "text" with the creator\'s own word')
            d.setdefault('hide_captions', True)
        if name == 'key-word':
            d.setdefault('color', colors['white'])
        if name == 'old-way':
            d.setdefault('word_color', colors['white'])
            d.setdefault('color', colors['red'])
            if isinstance(d.get('at'), list):  # the line lands on a spoken word
                d['at'] = cue(d['at'], words) - d['start']
        d.pop('note', None)
        out.append(d)
    order = sorted(out, key=lambda d: d['start'])
    for a, b in zip(order, order[1:]):
        if b['start'] < a['end']:
            problems.append(f"{a['fx']} (ends {a['end']}) and {b['fx']} (starts {b['start']}) overlap: one effect at a time")
    if problems:
        sys.exit('effects.json needs fixing:\n- ' + '\n- '.join(problems))
    return order


# ---------- reading the video ----------
def video_info(path):
    out = subprocess.run([ffprobe(), '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                          'stream=width,height,r_frame_rate,color_space,color_range,color_primaries,color_transfer',
                          '-of', 'json', path], capture_output=True, text=True).stdout
    s = (json.loads(out or '{}').get('streams') or [{}])[0]
    if not s.get('width'):
        sys.exit(f'Could not read the video: {path}')
    num, den = (s.get('r_frame_rate') or '30/1').split('/')
    known = lambda v: v if v and v not in ('unknown', 'unspecified') else None  # noqa: E731
    return {'w': s['width'], 'h': s['height'], 'rate': f'{num}/{den}', 'fps': float(num) / float(den or 1),
            'matrix': known(s.get('color_space')), 'range': 'pc' if s.get('color_range') == 'pc' else 'tv',
            'primaries': known(s.get('color_primaries')), 'transfer': known(s.get('color_transfer'))}


def to_rgb(info, size=None):
    """ffmpeg filter: the video's colors to plain RGB (size: (w, h) to shrink it), with the same color math used
    on the way back, so frames without an effect come out as they went in."""
    w, h = size or (info['w'], info['h'])
    return (f"scale={w}:{h}:in_color_matrix={info['matrix'] or 'bt709'}:in_range={info['range']}"
            ':flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=rgb24')  # exact: the plain conversion darkens a little


def grab(src, t, info, size=None):
    """One frame at t seconds as an RGB array (size: (w, h) to shrink it), or None past the end."""
    w, h = size or (info['w'], info['h'])
    raw = subprocess.run([ffmpeg(), '-v', 'error', '-ss', f'{max(0, t):.3f}', '-i', src, '-frames:v', '1',
                          '-vf', to_rgb(info, (w, h)), '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3) if len(raw) >= w * h * 3 else None


def look_at(src, d, info, person, shots=6):
    """Where the creator is during an effect: the usual face centre, face width and hair top, in frame pixels.
    Words are placed from these once, so they hold still like a sign on the wall. None when no face is found."""
    w, h = info['w'] // 2, info['h'] // 2
    seen = []
    for i in range(shots):
        frame = grab(src, d['start'] + (d['end'] - d['start']) * (i + 0.5) / shots, info, (w, h))
        head = person.head(frame) if frame is not None else None
        if head:
            seen.append([head[k] * 2 for k in ('cx', 'cy', 'fw', 'hair')])
    if not seen:
        return None
    where = {k: float(np.median([s[j] for s in seen])) for j, k in enumerate(('cx', 'cy', 'fw', 'hair'))}
    where['hair_high'] = float(min(s[3] for s in seen))  # the highest the hair gets, so a nod doesn't cover the word
    return where


# ---------- drawing a word ----------
def draw_word(text, font_file, max_w, max_h):
    """The word as a soft-edged shape (0 to 1) with a margin around it. Returns (shape, margin, font, top of the ink)."""
    path = os.path.join(FONTS, font_file)
    probe = ImageFont.truetype(path, 200)
    l, t, r, b = probe.getbbox(text)
    size = max(24, int(200 * min(max_w / max(1, r - l), max_h / max(1, b - t))))
    font = ImageFont.truetype(path, size)
    l, t, r, b = font.getbbox(text)
    margin = max(16, size // 4)
    im = Image.new('L', (r - l + 2 * margin, b - t + 2 * margin), 0)
    ImageDraw.Draw(im).text((margin - l, margin - t), text, font=font, fill=255)
    return np.asarray(im, np.float32) / 255, margin, font, t


def set_word(d, where, info, strike=False):
    """Draw the word of key-word / old-way once and decide where it sits. Kept in d['art']."""
    W, H = info['w'], info['h']
    scale = float(d.get('size', 1))
    if strike:   # above the head, upright serif
        shape, margin, font, ink_top = draw_word(d['text'], 'PlayfairDisplay.ttf', 0.84 * W * min(1, scale), 0.075 * H * scale)
        ink_h = shape.shape[0] - 2 * margin
        top = max(TOP_SAFE * H, where['hair'] - 0.02 * H - ink_h)
    else:        # above the head, italic serif, the whole word readable
        gap = 0.018 * H
        room = max(0.045 * H, where['hair_high'] - gap - TOP_SAFE * H)
        shape, margin, font, ink_top = draw_word(d['text'], 'InstrumentSerif-Italic.ttf', 0.72 * W * min(1, scale), min(0.1 * H, room) * min(1, scale))
        ink_h = shape.shape[0] - 2 * margin
        top = where['hair_high'] - gap - ink_h
    ink_w = shape.shape[1] - 2 * margin
    left = min(max(0.05 * W, where['cx'] - ink_w / 2), 0.95 * W - ink_w)
    left += float(d.get('x', 0)) * W
    top += float(d.get('y', 0)) * H
    rise = int(0.022 * H)
    shape = np.pad(shape, ((0, rise), (0, 0)))  # room to start lower and rise into place
    soft = max(2.0, font.size * 0.05)
    shadow = cv2.GaussianBlur(np.roll(shape, max(2, font.size // 30), axis=0), (0, 0), soft) * 0.4
    art = {'shape': shape, 'shadow': shadow, 'x': int(round(left - margin)), 'y': int(round(top - margin)), 'rise': rise}
    if strike:
        k = 3  # draw big, then shrink: smooth edges
        hh, ww = shape.shape
        _, x_top, _, x_bottom = font.getbbox('x')
        y_mid = margin - ink_top + (x_top + x_bottom) / 2  # through the middle of the small letters
        thick = max(4.0, font.size * 0.05)
        x0, x1 = margin * 0.35, ww - margin * 0.35
        tilt = (x1 - x0) * 0.012
        im = Image.new('L', (ww * k, hh * k), 0)
        ImageDraw.Draw(im).line([(x0 * k, (y_mid + tilt) * k), (x1 * k, (y_mid - tilt) * k)], fill=255, width=int(round(thick * k)))
        for x, y in ((x0, y_mid + tilt), (x1, y_mid - tilt)):
            ImageDraw.Draw(im).ellipse([(x - thick / 2) * k, (y - thick / 2) * k, (x + thick / 2) * k, (y + thick / 2) * k], fill=255)
        art['line'] = np.asarray(im.resize((ww, hh), Image.LANCZOS), np.float32) / 255
        art['line_span'] = (x0 - thick, x1 + thick)
    d['art'] = art


def lay(frame, room, art, layers):
    """Put flat-colored shapes on the frame, only where the room is (so they sit behind the creator).
    layers: (shape, color or None for a shadow, strength), bottom first. All shapes share art's box."""
    H, W = frame.shape[:2]
    hh, ww = art['shape'].shape
    x, y = art['x'], art['y']
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + ww), min(H, y + hh)
    if x1 <= x0 or y1 <= y0:
        return
    box = (slice(y0 - y, y1 - y), slice(x0 - x, x1 - x))
    part = frame[y0:y1, x0:x1].astype(np.float32)
    behind = room[y0:y1, x0:x1]
    for shape, color, strength in layers:
        a = (shape[box] * behind * strength)[..., None]
        part = part * (1 - a) if color is None else part + (color - part) * a
    frame[y0:y1, x0:x1] = np.clip(part + 0.5, 0, 255).astype(np.uint8)


def shifted(shape, dy):
    """The shape moved down by dy pixels (fractions too, so a slow rise stays smooth)."""
    if dy < 0.01:
        return shape
    return cv2.warpAffine(shape, np.float32([[1, 0, 0], [0, 1, dy]]), (shape.shape[1], shape.shape[0]), flags=cv2.INTER_LINEAR)


def push_in(frame, scale, cx, cy):
    """Zoom in around a point (the face), like a camera moving closer."""
    if scale < 1.0005:
        return frame
    h, w = frame.shape[:2]
    m = np.float32([[scale, 0, (1 - scale) * cx], [0, scale, (1 - scale) * cy]])
    return cv2.warpAffine(frame, m, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


# ---------- the four effects ----------
# Each gets the frame (RGB), seconds into the effect, the effect from the plan and the cut-out, and returns the new frame.
def key_word(frame, t, d, cut):
    dur = d['end'] - d['start']
    art = d['art']
    show = min(ease_out(t / 0.5), ease((dur - t) / 0.35))
    dy = art['rise'] * (1 - ease_out(t / 0.7))
    out = frame.copy()
    lay(out, 1 - cut, art, [(shifted(art['shadow'], dy), None, show),
                            (shifted(art['shape'], dy), rgb(d['color']), show * 0.97)])
    return out


def old_way(frame, t, d, cut):
    dur = d['end'] - d['start']
    art = d['art']
    at = min(float(d.get('at', 0.7)), max(0.3, dur - 0.9))  # when the line starts
    drawn = ease((t - at) / 0.35)
    show = min(ease_out(t / 0.45), ease((dur - t) / 0.35))
    dy = art['rise'] * (1 - ease_out(t / 0.6))
    layers = [(shifted(art['shadow'], dy), None, show),
              (shifted(art['shape'], dy), rgb(d['word_color']), show * (0.97 - 0.15 * drawn))]  # the word fades back a little
    if drawn > 0:
        x0, x1 = art['line_span']
        edge = x0 + (x1 - x0) * drawn
        cols = np.clip(edge - np.arange(art['shape'].shape[1], dtype=np.float32), 0, 1)  # left to right
        layers.append((shifted(art['line'], dy) * cols[None, :], rgb(d['color']), show))
    out = frame.copy()
    lay(out, 1 - cut, art, layers)
    return out


def reveal(frame, t, d, cut):
    dur = d['end'] - d['start']
    dark = min(0.95, max(0.0, float(d.get('dark', 0.84)))) * in_out(t, dur, 0.5, 0.4)
    gain = cut + (1 - cut) * (1 - dark)  # the creator keeps their light, the room loses it
    out = np.clip(frame.astype(np.float32) * gain[..., None] + 0.5, 0, 255).astype(np.uint8)
    where = d['where']
    scale = 1 + (float(d.get('push', 1.08)) - 1) * min(ease(t / (0.6 * dur)), ease((dur - t) / 0.4))
    return push_in(out, scale, where['cx'], where['cy'])


def takeaway(frame, t, d, cut):
    dur = d['end'] - d['start']
    h, w = frame.shape[:2]
    sigma = 0.011 * w * float(d.get('blur', 1)) * in_out(t, dur, 0.8, 0.4)
    out = frame
    if sigma > 0.3:
        # blur the room only: average room pixels with room pixels, so the creator's colors don't smear into it
        room = 1 - cut
        small = cv2.resize(frame, (w // 2, h // 2), interpolation=cv2.INTER_AREA).astype(np.float32)
        room_s = cv2.resize(room, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
        num = cv2.GaussianBlur(small * room_s[..., None], (0, 0), sigma / 2)
        den = cv2.GaussianBlur(room_s, (0, 0), sigma / 2)
        soft = cv2.resize(num / np.maximum(den, 1e-3)[..., None], (w, h), interpolation=cv2.INTER_LINEAR)
        mix = (room * ease(sigma / 4))[..., None]
        f = frame.astype(np.float32)
        out = np.clip(f + (soft - f) * mix + 0.5, 0, 255).astype(np.uint8)
    where = d['where']
    scale = 1 + (float(d.get('zoom', 1.12)) - 1) * min(ease(t / max(0.5, dur - 0.4)), ease((dur - t) / 0.4))
    return push_in(out, scale, where['cx'], where['cy'])


DRAW = {'key-word': key_word, 'old-way': old_way, 'reveal': reveal, 'takeaway': takeaway}


def prepare(src, plan, info, person):
    """Look at the creator in each effect's window, check the framing, and draw the words. Stops with a list of
    what to fix: no face in the shot, or a close-up with no room above the head for a word."""
    problems = []
    for d in plan:
        where = look_at(src, d, info, person)
        if where is None:
            problems.append(f"{d['fx']} at {d['start']:.1f}s: no face found there. Effects need the creator's face in the shot")
            continue
        d['where'] = where
        if d['fx'] in WORDS:
            if where['hair'] / info['h'] < WORD_ROOM:
                problems.append(f"{d['fx']} at {d['start']:.1f}s: a close-up, no room above the head for a word "
                                f"(hair top at {where['hair'] / info['h']:.0%} of the height). Use reveal or takeaway there, or skip it")
                continue
            set_word(d, where, info, strike=d['fx'] == 'old-way')
    if problems:
        sys.exit('effects.json needs fixing:\n- ' + '\n- '.join(problems))


def active(plan, t):
    return next((d for d in plan if d['start'] <= t < d['end']), None)


def stills(src, dst, plan, info, person, times):
    """Check frames: one picture, or several side by side."""
    shots = []
    for t in times:
        frame = grab(src, t, info)
        if frame is None:
            sys.exit(f'--still {t}: past the end of the video.')
        d = active(plan, t)
        if d:
            frame = DRAW[d['fx']](frame, t - d['start'], d, person.cutout(frame, steady=False))
        else:
            print(f'--still {t}: no effect at that moment, showing the plain frame.')
        shots.append(frame)
    if len(shots) > 1:
        shots = [cv2.resize(s, (info['w'] // 2, info['h'] // 2), interpolation=cv2.INTER_AREA) for s in shots]
    imwrite(dst, cv2.cvtColor(np.hstack(shots), cv2.COLOR_RGB2BGR))
    print('Saved', dst)


def apply(src, dst, plan, info, person):
    """Play the a-roll through: frames inside an effect are redrawn, the rest pass through. The voice is copied."""
    w, h = info['w'], info['h']
    size = w * h * 3
    reader = subprocess.Popen([ffmpeg(), '-v', 'error', '-i', src, '-vf', to_rgb(info), '-f', 'rawvideo', '-'],
                              stdout=subprocess.PIPE)
    matrix = info['matrix'] or 'bt709'
    tags = [x for k, v in (('-colorspace', info['matrix']), ('-color_primaries', info['primaries']), ('-color_trc', info['transfer']))
            if v for x in (k, v)]
    writer = subprocess.Popen([ffmpeg(), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', info['rate'],
                               '-i', '-', '-i', src, '-map', '0:v', '-map', '1:a?',
                               '-vf', f"scale=out_color_matrix={matrix}:out_range={info['range']}:flags=accurate_rnd+full_chroma_int,format=yuv420p",
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-g', '15', '-pix_fmt', 'yuv420p',
                               '-color_range', info['range'], *tags, '-c:a', 'copy', '-movflags', '+faststart', dst],
                              stdin=subprocess.PIPE)
    n, was = 0, None
    try:
        while True:
            raw = reader.stdout.read(size)
            if len(raw) < size:
                break
            t = n / info['fps']
            d = active(plan, t)
            if d is not was:
                person.forget()
                was = d
                if d:
                    print(f"  {d['fx']} at {d['start']:.1f}s", flush=True)
            if d:
                frame = np.frombuffer(raw, np.uint8).reshape(h, w, 3)
                raw = DRAW[d['fx']](frame, t - d['start'], d, person.cutout(frame)).tobytes()
            writer.stdin.write(raw)
            n += 1
    finally:
        reader.stdout.close()
        writer.stdin.close()
        reader.wait()
        writer.wait()
    if writer.returncode or not n:
        sys.exit('The video with effects could not be written (ffmpeg stopped). The preview keeps the plain a-roll.')


def point_preview(W, video, hide=()):
    """Point the Remotion app at the a-roll with or without effects (data.json "video"), and hide the captions while
    a word sits above the head (data.json "fxHide")."""
    data_path = os.path.join(W, 'app', 'src', 'data.json')
    data = load_json(data_path)
    data.pop('video', None); data.pop('fxHide', None)
    if video:
        data['video'] = video
        if hide:
            data['fxHide'] = [list(w) for w in hide]
    save_json(data, data_path)
    caps = os.path.join(W, 'app', 'src', 'captions.tsx')  # reels built before effects existed
    if os.path.exists(caps):
        src = open(caps, encoding='utf-8').read()
        if 'if (inWin(t, hidden)) return null;' in src:
            with open(caps, 'w', encoding='utf-8') as f:
                f.write(src.replace('if (inWin(t, hidden)) return null;',
                                    'if (inWin(t, hidden) || inWin(t, (DATA as any).fxHide ?? [])) return null;'))
    aroll = os.path.join(W, 'app', 'src', 'ARoll.tsx')  # reels built before effects existed
    if os.path.exists(aroll):
        src = open(aroll, encoding='utf-8').read()
        if "staticFile('aroll.mp4')" in src:
            with open(aroll, 'w', encoding='utf-8') as f:
                f.write(src.replace("staticFile('aroll.mp4')", "staticFile((DATA as any).video ?? 'aroll.mp4')"))


def main():
    if '--list' in sys.argv:
        for i, (name, what) in enumerate(EFFECTS.items(), 1):
            print(f'{i}. {name:10s} {what}')
        return
    W = work_dir(sys.argv[1])
    still = sys.argv[sys.argv.index('--still') + 1] if '--still' in sys.argv else None
    plan_path = os.path.join(W, 'effects.json')
    aroll = os.path.join(W, 'app', 'public', 'aroll.mp4')
    out = os.path.join(W, 'app', 'public', 'aroll_fx.mp4')
    if not os.path.exists(aroll):
        sys.exit('No a-roll yet: run prep_aroll.py and captions.py first.')
    plan = load_json(plan_path) if os.path.exists(plan_path) else {'effects': []}
    plan = plan.get('effects', []) if isinstance(plan, dict) else plan
    if not plan:
        point_preview(W, None)
        if os.path.exists(out):
            os.remove(out)
        print('No effects: the preview uses the plain a-roll.')
        return

    look_json = os.path.join(W, 'app', 'src', 'look.json')  # the look this reel has (prepare_reel.py)
    if not os.path.exists(look_json):
        sys.exit(f'run prepare_reel.py {os.path.basename(W)} first')
    words = load_json(os.path.join(W, 'app', 'src', 'data.json'))['words']
    plan = resolve(plan, words, load_json(look_json)['colors'])
    for d in plan:
        print(f"{d['fx']:10s} {d['start']:7.2f} - {d['end']:7.2f}" + ('  (captions hide)' if d.get('hide_captions') else ''))
    info, person = video_info(aroll), Person()
    prepare(aroll, plan, info, person)
    hide = [(round(d['start'], 3), round(d['end'], 3)) for d in plan if d.get('hide_captions')]

    if still:
        os.makedirs(os.path.join(W, 'stills'), exist_ok=True)
        times = [float(s) for s in still.split(',') if s.strip()]
        stills(aroll, os.path.join(W, 'stills', 'fx.png' if len(times) > 1 else f'fx_{times[0]:.2f}.png'), plan, info, person, times)
        return
    print('Adding the effects...', flush=True)
    tmp = out + '.part.mp4'
    apply(aroll, tmp, plan, info, person)
    os.replace(tmp, out)
    point_preview(W, 'aroll_fx.mp4', hide)
    print('The preview now plays the a-roll with effects (app/public/aroll_fx.mp4).')


if __name__ == '__main__':
    main()
