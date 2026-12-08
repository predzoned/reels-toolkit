"""Final render, only after the creator approved the preview: generated-output/<reel>/reel.mp4 and cover.jpg.

The reel is rendered in chunks (h264 + PCM audio in .mkv), joined without re-encoding, then the loudness is set
to -14 LUFS (TikTok/Facebook) with AAC audio. It uses the creator's picks saved in Root.tsx (cover, end card,
music); check them first with `app.py <reel> picks`.

Usage: uv run python core/scripts/render.py <reel> --approved [--chunk 900] [--only-chunks]
- --approved: pass it only after the creator approved the preview and said to render.
- Re-running skips finished chunks, so a render that stopped picks up where it left off. If anything in the
  reel changed since (scenes, captions, picks, images, music), the old chunks are thrown away and it starts over.
- Start it in the background and check on it in short waits; a 3-minute reel can take a while on a laptop.
"""
import argparse
import glob
import hashlib
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import OUT, ffmpeg, ffprobe, load_json, reel_name, remotion, run, work_dir  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument('reel')
ap.add_argument('--chunk', type=int, default=900); ap.add_argument('--only-chunks', action='store_true')
ap.add_argument('--approved', action='store_true')
a = ap.parse_args()
if not a.approved:
    sys.exit('Not rendering: show the creator the preview first. When they say to render, run again with --approved.')
W = work_dir(a.reel); name = reel_name(W); APP = os.path.join(W, 'app'); R = os.path.join(W, 'render')
os.makedirs(R, exist_ok=True)
data = load_json(os.path.join(APP, 'src', 'data.json'))
tail = float(re.search(r'TAIL = ([\d.]+)', open(os.path.join(APP, 'src', 'lib.ts'), encoding='utf-8').read()).group(1))
total = math.ceil((data['duration'] + tail) * 30)
ranges = [(s, min(total, s + a.chunk) - 1) for s in range(0, total, a.chunk)]


def fingerprint():
    """Everything the frames depend on: source code and data (by content), public files (by size and time)."""
    h = hashlib.sha256(f'{total}:{a.chunk}'.encode())
    for base, by_content in ((os.path.join(APP, 'src'), True), (os.path.join(APP, 'public'), False)):
        for dirpath, _, files in sorted(os.walk(base)):
            for f in sorted(files):
                p = os.path.join(dirpath, f); st = os.stat(p)
                h.update(os.path.relpath(p, APP).replace(os.sep, '/').encode())
                h.update(open(p, 'rb').read() if by_content else f'{st.st_size}:{st.st_mtime_ns}'.encode())
    return h.hexdigest()


fp, fp_file = fingerprint(), os.path.join(R, 'inputs.sha256')
old = open(fp_file, encoding='utf-8').read().strip() if os.path.exists(fp_file) else ''
stale = [c for c in glob.glob(os.path.join(R, 'chunk_*.mkv'))]
if stale and old != fp:
    for c in stale:
        os.remove(c)
    print(f'the reel changed since the last render: starting over ({len(stale)} old pieces removed)', flush=True)
with open(fp_file, 'w', encoding='utf-8') as f:
    f.write(fp)
for s, e in ranges:
    out = os.path.join(R, f'chunk_{s:05d}-{e:05d}.mkv')
    if os.path.exists(out):
        continue
    tmp = out.replace('.mkv', '.tmp.mkv')
    cmd = ['render', 'src/index.ts', 'Reel', tmp, '--codec=h264-mkv', '--audio-codec=pcm-16', '--crf=18', f'--frames={s}-{e}',
           '--log=error']
    remotion(cmd, cwd=APP, check=True)
    os.replace(tmp, out)
    print(f'chunk {s}-{e} done ({e + 1}/{total} frames)', flush=True)
if a.only_chunks:
    raise SystemExit
chunks = [os.path.join(R, f'chunk_{s:05d}-{e:05d}.mkv') for s, e in ranges]  # exactly this reel's pieces, in order
with open(os.path.join(R, 'list.txt'), 'w', encoding='utf-8') as f:
    for c in chunks:
        f.write(f"file '{os.path.basename(c)}'\n")  # names only: Windows backslashes would confuse ffmpeg
run([ffmpeg(), '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'list.txt', '-c', 'copy', 'joined.mkv'], cwd=R, check=True)
m = run([ffmpeg(), '-v', 'info', '-i', 'joined.mkv', '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json', '-f', 'null', '-'],
        cwd=R, capture_output=True).stderr
j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
ln = (f"loudnorm=I=-14:TP=-1.0:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
dest = os.path.join(OUT, name); os.makedirs(dest, exist_ok=True)
final = os.path.join(dest, 'reel.mp4'); tmpf = os.path.join(dest, 'reel.tmp.mp4')
run([ffmpeg(), '-v', 'error', '-y', '-i', os.path.join(R, 'joined.mkv'), '-c:v', 'copy', '-af', ln, '-c:a', 'aac', '-b:a', '192k',
     '-movflags', '+faststart', tmpf], check=True)
os.replace(tmpf, final)
run([ffmpeg(), '-v', 'error', '-y', '-i', final, '-frames:v', '1', '-q:v', '2', os.path.join(dest, 'cover.jpg')], check=True)
info = run([ffprobe(), '-v', 'error', '-count_frames', '-show_entries', 'stream=codec_type,nb_read_frames:format=duration,size', '-of', 'compact', final],
           capture_output=True).stdout
print(f'FINAL generated-output/{name}/reel.mp4 (expected {total} frames) + cover.jpg'); print(info)
