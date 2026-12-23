"""Find good-looking frames for the cover and end card, extract them at full quality, and frame avatars.

  uv run python core/scripts/frames.py scan <reel> [--top 48]        sample 4 fps, rank (eyes open, smile, sharp), write labeled
                                                  contact sheets to <work>/options/candidates_*.jpg
  uv run python core/scripts/frames.py grab <reel> <label> [--full]  extract label (e.g. 06_0009 = clip 06, scan frame 9) at full
                                                  quality into app/public/cands/<label>.jpg (1080x1920, 9:16)
                                                  --full keeps the whole width (e.g. 1240x1920) for avatars
  uv run python core/scripts/frames.py upload <reel> <image> <name>   import a creator-supplied image into app/public/cands/<name>.jpg
  uv run python core/scripts/frames.py avatar <reel> <name>           print an ID-photo AvatarSpec for cands/<name>.jpg

Labels: <clip>_<n>, n = 1-based index at 4 fps, so time = (n - 1) * 0.25 s.
Haar cascades are crude: always LOOK at the sheets and pick by eye; the ranking only orders them.
"""
import glob, json, os, subprocess, sys
import cv2
import numpy as np

import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import footage_color, work_dir, ffmpeg, haar, imread, imwrite  # noqa: E402
from person import crop_916  # noqa: E402
cmd, W = sys.argv[1], work_dir(sys.argv[2])
CANDS = f'{W}/app/public/cands'
os.makedirs(CANDS, exist_ok=True)
FACE = haar('haarcascade_frontalface_default.xml')
EYE = haar('haarcascade_eye.xml')
SMILE = haar('haarcascade_smile.xml')
import creator_profile  # noqa: E402
GRADE = creator_profile.video_filter()
with_comma = lambda f: f',{f}' if f else ''  # noqa: E731  an optional filter added to a filter list
COLOR = with_comma(GRADE)


def clip_path(k):
    return next(p for p in glob.glob(f'{W}/clips/{k}.*'))


def face_box(img_gray, min_size=250):
    fs = FACE.detectMultiScale(img_gray, 1.1, 6, minSize=(min_size, min_size))
    return max(fs, key=lambda r: r[2] * r[3]) if len(fs) else None


def sheet(paths, out, cols=12, tw=180, th=320):
    tiles = []
    for p in paths:
        im = cv2.resize(imread(p), (tw, th)); lab = os.path.basename(p)[:-4]
        cv2.rectangle(im, (0, 0), (118, 26), (0, 0, 0), -1)
        cv2.putText(im, lab, (4, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2); tiles.append(im)
    while len(tiles) % cols: tiles.append(np.zeros((th, tw, 3), np.uint8))
    imwrite(out, np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 85])


if cmd == 'scan':
    top = int(sys.argv[sys.argv.index('--top') + 1]) if '--top' in sys.argv else 48
    os.makedirs(f'{W}/scan', exist_ok=True)
    for p in sorted(glob.glob(f'{W}/clips/*')):
        k = os.path.basename(p).split('.')[0]
        if not glob.glob(f'{W}/scan/{k}_*.jpg'):
            subprocess.run([ffmpeg(), '-v', 'error', '-y', '-i', p, '-vf', f'fps=4,{crop_916(p)[0]},scale=540:960' + with_comma(footage_color(p)[0]), '-q:v', '4', f'{W}/scan/{k}_%04d.jpg'], check=True)
    rows = []
    for p in sorted(glob.glob(f'{W}/scan/*.jpg')):
        g = cv2.cvtColor(imread(p), cv2.COLOR_BGR2GRAY)
        fb = face_box(g, 160)
        if fb is None: continue
        x, y, w, h = fb; roi = g[y:y + h, x:x + w]
        eyes = len(EYE.detectMultiScale(roi[: h // 2], 1.08, 8, minSize=(w // 10, w // 10)))
        sm = len(SMILE.detectMultiScale(roi[h // 2:], 1.5, 22, minSize=(w // 4, h // 10)))
        sm2 = len(SMILE.detectMultiScale(roi[h // 2:], 1.3, 40, minSize=(w // 4, h // 10)))
        sharp = cv2.Laplacian(roi, cv2.CV_64F).var()
        rows.append((p, eyes, sm, sm2, sharp))
    ok = [r for r in rows if r[1] >= 2 and r[2] >= 1]
    sharp_cut = np.percentile([r[4] for r in ok], 30) if ok else 0
    ok = [r for r in ok if r[4] >= sharp_cut]
    ok.sort(key=lambda r: r[3] * 10 + r[2] * 3 + r[4] / 10, reverse=True)
    picks = [r[0] for r in ok[:top]]
    # natural smiles often happen right before / after speaking: add each clip's first 2 and last 5 frames
    edges = []
    for p in sorted(glob.glob(f'{W}/clips/*')):
        k = os.path.basename(p).split('.')[0]; fs = sorted(glob.glob(f'{W}/scan/{k}_*.jpg')); edges += fs[:2] + fs[-5:]
    for i in range(0, len(picks), 36):
        sheet(picks[i:i + 36], f'{W}/options/candidates_{i // 36 + 1}.jpg')
    for i in range(0, len(edges), 42):
        sheet(edges[i:i + 42], f'{W}/options/candidates_edges_{i // 42 + 1}.jpg', cols=14, tw=150, th=267)
    print('sheets:', sorted(glob.glob(f'{W}/options/candidates*.jpg')))

elif cmd == 'grab':
    label = sys.argv[3]; full = '--full' in sys.argv
    k, n = label.split('_'); t = (int(n) - 1) * 0.25
    p = clip_path(k)
    lut = with_comma(footage_color(p)[0])
    vf = (f'scale=-2:1920:flags=lanczos{lut}{COLOR}' if full else f'{crop_916(p)[0]},scale=1080:1920:flags=lanczos{lut}{COLOR}')
    out = f'{CANDS}/{label}{"_full" if full else ""}.jpg'
    subprocess.run([ffmpeg(), '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', p, '-frames:v', '1', '-vf', vf, '-q:v', '1', out], check=True)
    print(out, imread(out).shape[1::-1])

elif cmd == 'upload':
    src, name = sys.argv[3], sys.argv[4]
    im = imread(src); h, w = im.shape[:2]
    out = f'{CANDS}/{name}.jpg'
    imwrite(out, im, [cv2.IMWRITE_JPEG_QUALITY, 95])
    print(out, (w, h), '(cover renders fill 1080x1920; avatars use the avatar command)')

elif cmd == 'avatar':
    name = sys.argv[3]
    im = imread(f'{CANDS}/{name}.jpg'); H, Wd = im.shape[:2]
    fb = face_box(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), int(min(H, Wd) * 0.12))
    if fb is None:
        sys.exit('no face found: frame it by hand (see core/references/choice-round.md, End card)')
    x, y, w, h = [int(v) for v in fb]
    hair_top = y - 0.30 * h          # Haar boxes start near the eyebrows; hair sits ~0.3 face-heights higher
    chin = y + 1.05 * h
    win = int(min(Wd, H, (chin - hair_top) / 0.66))   # head ~2/3 of the circle, like a 1x1 ID photo
    top = int(max(0, min(H - win, hair_top - 0.10 * win)))  # ~10% space above the hair
    left = int(max(0, min(Wd - win, x + w / 2 - win / 2)))
    spec = {'img': name, 'imgW': Wd, 'imgH': H, 'win': win, 'left': left, 'top': top}
    print(json.dumps(spec))
