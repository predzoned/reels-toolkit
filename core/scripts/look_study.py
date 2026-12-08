"""Turn a screen recording of a reel someone likes into sheets of frames, to see its style. Run through app.py:

  uv run python core/scripts/app.py study <recording> [--at 0:08]

Without --at: an overview of the recording (its first 60 seconds), close-ups of the busiest 2 seconds in each half, and about how often the
picture changes. With --at: one close-up from that moment on, 2 seconds at 10 frames a second, to see how a caption or a
graphic comes in. Only pictures are made: the sound is never read. Writes .work/_looks/study/ (the next study replaces
it); the recording itself stays where it is.
"""
import argparse
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from common import ROOT, VIDEO_EXT, ffmpeg, probe
import looks

OUT = os.path.join(looks.DRAFTS, 'study')
MOST = 60    # seconds looked at: enough to see a style
CUT = 30     # average change in brightness (of 255) between two frames that counts as a new picture
PER_ROW = 8


def frames(path, start, seconds, fps, w, h):
    """Frames of a stretch of the video, as an array (n, h, w, 3)."""
    raw = subprocess.run([ffmpeg(), '-v', 'error', '-ss', f'{start:.3f}', '-t', f'{seconds:.3f}', '-i', path, '-an', '-vf', f'fps={fps},scale={w}:{h}',
                          '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    n = len(raw) // (w * h * 3)
    return np.frombuffer(raw[:n * w * h * 3], np.uint8).reshape(n, h, w, 3)


def clock(t):
    return f'{int(t // 60)}:{t % 60:04.1f}'


def sheet(shots, times, name):
    """One picture with the frames in rows, each with its time above it."""
    h, w = shots.shape[1:3]
    rows = -(-len(shots) // PER_ROW)
    img = Image.new('RGB', (PER_ROW * (w + 8) + 8, rows * (h + 34) + 8), '#202226')
    d, font = ImageDraw.Draw(img), ImageFont.load_default(size=20)
    for i, (s, t) in enumerate(zip(shots, times)):
        x, y = 8 + i % PER_ROW * (w + 8), i // PER_ROW * (h + 34)
        d.text((x + 2, y + 6), clock(t), fill='#FFFFFF', font=font)
        img.paste(Image.fromarray(s), (x, y + 34))
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    img.save(path, quality=90)
    return os.path.relpath(path, ROOT)


def main(args):
    ap = argparse.ArgumentParser(prog='app.py study', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('recording'); ap.add_argument('--at', help='a moment to look at closely, like 8.5 or 0:08')
    a = ap.parse_args(args)
    if re.match(r'(https?:|www\.)', a.recording, re.I):
        sys.exit("This can't open links. Use a screen recording of the reel (15 to 30 seconds), or screenshots.")
    if not os.path.isfile(a.recording):
        sys.exit(f'no such file: {a.recording}')
    info = probe(a.recording) if os.path.splitext(a.recording)[1].lower() in VIDEO_EXT else {}
    if not (info.get('width') and info.get('duration')):
        sys.exit(f'{os.path.basename(a.recording)} is not a video this can read. Screenshots can be looked at directly.')
    total = min(MOST, info['duration'])
    h = 400 if info['height'] >= info['width'] else 130
    w = max(2, round(h * info['width'] / info['height'] / 2) * 2)

    def close_up(t, name):
        t = round(min(max(0.0, t), max(0.0, info['duration'] - 2)), 1)
        s = frames(a.recording, t, 2, 10, w, h)
        print(f'movement from {clock(t)}: {sheet(s, [t + i / 10 for i in range(len(s))], name)}')

    if a.at is not None:
        from app import seconds
        try:
            t = seconds(a.at)
        except ValueError:
            sys.exit(f"can't read the time '{a.at}': write it like 8.5 or 0:08")
        if not 0 <= t < info['duration']:
            sys.exit(f"the recording is {clock(info['duration'])} long, so there is nothing at {a.at}")
        close_up(t, 'close-up.jpg')
        return
    n = int(min(24, max(8, total)))
    s = frames(a.recording, 0, total, n / total, w, h)
    if not len(s):
        sys.exit(f'{os.path.basename(a.recording)} could not be read. Try recording it again.')
    print(f"overview: {sheet(s, [(i + 0.5) * total / n for i in range(len(s))], 'overview.jpg')}")
    small = frames(a.recording, 0, total, 8, 54, 96).mean(3)
    change = np.abs(np.diff(small, axis=0)).mean((1, 2)) if len(small) > 1 else np.zeros(0)
    # a full cut counts for little here: what matters is how captions and graphics come in
    busy = np.convolve(np.where(change > CUT, 0, change), np.ones(16), 'valid') if len(change) >= 16 else np.zeros(0)
    if len(busy) < 32:  # a few seconds: one close-up says it all
        close_up(busy.argmax() / 8 if len(busy) else 0, 'movement-1.jpg')
    else:
        half = len(busy) // 2
        close_up(busy[:half - 8].argmax() / 8, 'movement-1.jpg')
        close_up((half + 8 + busy[half + 8:].argmax()) / 8, 'movement-2.jpg')
    jumps = np.where(change > CUT)[0] / 8
    cuts = [t for i, t in enumerate(jumps) if i == 0 or t - jumps[i - 1] > 0.3]
    print(f'full picture changes: {len(cuts)} in {total:.0f} s' + (f', about one every {total / len(cuts):.0f} s' if cuts else '')
          + ' (an estimate: small jump cuts and graphics are not counted, scrolling to another video is)')
    if info['duration'] > MOST:
        print(f'only the first {MOST} seconds were looked at')
