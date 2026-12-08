"""Draw looks as pictures, so the creator can choose one by eye. Run through app.py:

  uv run python core/scripts/app.py look <key> [<key> ...] [--photo <picture>] [--clip] [--no-open]

Each look becomes one row of four pictures (a caption, a split screen, the cover, the end card), drawn by the same
code as a real reel. Drafts (.work/_looks/<key>/) come before saved looks with the same name. Several looks are
numbered and stacked in one picture. --photo shows them on the creator's own photo instead of a drawn person (it
stays on this computer). --clip also makes a short silent video of the first look, to see how it moves.
Writes .work/_looks/pictures/, and opens the result.
"""
import argparse
import json
import os
import shutil
import sys
import webbrowser

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

from common import PROFILE, ROOT, ffmpeg, remotion, run, save_json
import creator_profile
import looks

W, H = 1080, 1920


def drawn_person():
    """A simple drawn person in a room, framed like a talking clip: (picture, head)."""
    img = Image.new('RGB', (W, H), '#A9B0AE')
    d = ImageDraw.Draw(img)
    d.rectangle((0, 1180, W, H), fill='#8E9492')
    d.rounded_rectangle((70, 210, 330, 640), 12, fill='#C3C8C4')
    d.rounded_rectangle((800, 420, 1080, 450), 6, fill='#7F7467')
    d.rounded_rectangle((850, 300, 900, 420), 6, fill='#8C6F5A')
    d.rounded_rectangle((912, 270, 950, 420), 6, fill='#6E7F86')
    img = img.filter(ImageFilter.GaussianBlur(14))
    d = ImageDraw.Draw(img)

    def at(*box):  # a little smaller than drawn, so there is room for a title above the head
        return [540 + (v - 540) * 0.85 if i % 2 == 0 else 1200 + (v - 1200) * 0.85 for i, v in enumerate(box)]
    d.rounded_rectangle(at(300, 430, 780, 1010), 200, fill='#3A2C26')      # hair
    d.rounded_rectangle(at(120, 1130, 960, 2300), 200, fill='#5E7387')     # shirt
    d.rounded_rectangle(at(455, 900, 625, 1215), 68, fill='#BE8C6C')       # neck
    d.rounded_rectangle(at(345, 500, 735, 1050), 160, fill='#D3A283')      # face
    d.pieslice(at(325, 440, 755, 760), 180, 360, fill='#3A2C26')           # fringe
    for x in (452, 628):
        d.ellipse(at(x - 17, 752, x + 17, 788), fill='#2B211D')
        d.rounded_rectangle(at(x - 42, 700, x + 42, 714), 6, fill='#3A2C26')
    d.arc(at(470, 840, 610, 930), 20, 160, fill='#8E4B3E', width=10)
    return img, {'cx': 540, 'hair': at(540, 430)[1], 'chin': at(540, 1050)[1]}


def photo_person(path):
    """The creator's photo as a 9:16 picture with the head where it usually is in a clip: (picture, head)."""
    from person import Person
    try:
        img = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    except (OSError, ValueError):
        sys.exit(f"can't open {path} as a photo. Use a JPG or PNG (an iPhone HEIC photo can be saved as a JPG first).")
    img.thumbnail((2400, 2400))
    w, h = img.size
    person = Person()
    head = person.head(np.asarray(img))
    ch = min(h, w * H / W)
    if head is None:
        print('No face found in the photo, so it is cropped in the middle. Look at the framing before you show it.')
        x, y = (w - ch * W / H) / 2, (h - ch) / 2
    else:
        ch = min(ch, max(1.0, head['chin'] - head['hair']) / 0.3)  # a small face in a big photo: come closer
        x = min(max(0, head['cx'] - ch * W / H / 2), w - ch * W / H)
        y = min(max(0, head['hair'] - 0.22 * ch), h - ch)
    if ch < H / 2:
        print('The photo is small here, so it will look soft. The look itself is not affected.')
    img = img.resize((W, H), Image.LANCZOS, box=(x, y, x + ch * W / H, y + ch))
    if head:
        head = {'cx': (head['cx'] - x) * H / ch, 'hair': (head['hair'] - y) * H / ch, 'chin': (head['chin'] - y) * H / ch}
    return img, head


def build(app, use_case, photo=None, sample=False):
    """The preview app: the reel code of core and the use case, the sample scenes, and the person to show.
    sample: the sample name on the end card, also when there is a profile (for pictures that are shared)."""
    USE_CASE = os.path.join(looks.USE_CASES, use_case)
    src, pub = os.path.join(app, 'src'), os.path.join(app, 'public')
    shutil.rmtree(src, ignore_errors=True)  # nothing left from an older version
    from prepare_reel import build_app
    build_app(app, use_case, 'look-preview')
    # the sample scenes, the measurements and the layout test, in place of a reel's own code
    shutil.copytree(os.path.join(USE_CASE, 'look-preview'), src, dirs_exist_ok=True, ignore=shutil.ignore_patterns('tests'))
    with open(os.path.join(src, 'index.ts'), 'w', encoding='utf-8') as f:
        f.write("import {registerRoot} from 'remotion';\nimport {RemotionRoot} from './LookPreview';\nregisterRoot(RemotionRoot);\n")
    for d in ('fonts', 'cands'):
        os.makedirs(os.path.join(pub, d), exist_ok=True)

    img, head = photo_person(photo) if photo else drawn_person()
    img.save(os.path.join(pub, 'cands', 'person.jpg'), quality=93)
    with open(os.path.join(USE_CASE, 'look-preview', 'data.json'), encoding='utf-8') as f:
        data = json.load(f)
    h = head or {'cx': W / 2, 'hair': 420, 'chin': 1020}
    cw = min(W, 1.3 * (h['chin'] - h['hair']))  # head and shoulders, like captions.py measures them
    data['corner'] = {'x': round(min(max(0, h['cx'] - cw / 2), W - cw)), 'y': round(max(0, h['hair'] - 0.17 * cw)), 'w': round(cw)}
    if head:
        data['head'] = {k: round(head[k]) for k in ('hair', 'chin')}
    save_json(data, os.path.join(src, 'data.json'))
    win = min(W, round((h['chin'] - h['hair']) * 1.6))
    save_json({'img': 'person', 'imgW': W, 'imgH': H, 'win': win, 'left': round(min(max(0, h['cx'] - win / 2), W - win)),
               'top': round(min(max(0, h['hair'] - 0.14 * win), H - win))}, os.path.join(src, 'avatar.json'))
    run([ffmpeg(), '-v', 'error', '-y', '-loop', '1', '-i', os.path.join(pub, 'cands', 'person.jpg'), '-t', str(data['duration'] + 0.5), '-r', '30',
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-g', '15', '-pix_fmt', 'yuv420p', os.path.join(pub, 'aroll.mp4')], check=True)

    # the creator's name on the end card; the profile's own color and caption settings stay out, to show each look as designed
    if os.path.exists(PROFILE) and not sample:
        try:
            settings, _, problems = creator_profile.parse()
            if not problems:
                save_json({**creator_profile.brand(settings), 'captionStyle': 'auto', 'colors': {}}, os.path.join(src, 'brand.json'))
        except ValueError:
            pass  # a profile that needs fixing: the sample name does for a preview


def draw(look, app, path, n=None):
    """One look as a row of four pictures."""
    looks.put_in(look, app)
    remotion(['still', 'src/index.ts', 'Row', path, '--image-format=jpeg', '--jpeg-quality=92', '--props=' + json.dumps({'n': n} if n else {})] + ['--log=error'],
             cwd=app, check=True)


def main(args):
    ap = argparse.ArgumentParser(prog='app.py look', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('keys', nargs='+', metavar='key'); ap.add_argument('--photo'); ap.add_argument('--clip', action='store_true')
    ap.add_argument('--no-open', action='store_true')
    a = ap.parse_args(args)
    found, bad = [], []
    for k in a.keys:
        try:
            found.append(looks.load(k, draft=True))
        except ValueError as e:
            bad.append(str(e))
    if bad:
        sys.exit('FIX: ' + '\n'.join(bad))
    if len({look['useCase'] for look in found}) > 1:
        sys.exit('these looks are for different kinds of reels: draw them one use case at a time')
    app, out = os.path.join(looks.DRAFTS, 'app'), os.path.join(looks.DRAFTS, 'pictures')
    os.makedirs(out, exist_ok=True)
    build(app, found[0]['useCase'], a.photo)
    rows = []
    for n, look in enumerate(found, 1):
        path = os.path.join(out, look['key'] + '.jpg')
        draw(look, app, path, n if len(found) > 1 else None)
        rows.append(path)
        print(f"{n}. {look['name']}: {os.path.relpath(path, ROOT)}", flush=True)
        for note in look['notes']:
            print('   note: ' + note)
    shown = rows
    if len(rows) > 1:
        imgs = [Image.open(p) for p in rows]
        sheet = Image.new('RGB', (imgs[0].width, sum(i.height for i in imgs)))
        for i, im in enumerate(imgs):
            sheet.paste(im, (0, i * im.height))
        shown = [os.path.join(out, 'all.jpg')]
        sheet.save(shown[0], quality=92)
        print('all of them: ' + os.path.relpath(shown[0], ROOT))
    if a.clip:
        looks.put_in(found[0], app)
        clip = os.path.join(out, found[0]['key'] + '.mp4')
        remotion(['render', 'src/index.ts', 'Clip', clip, '--codec=h264', '--scale=0.5', '--muted'] + ['--log=error'], cwd=app, check=True)
        print('how it moves: ' + os.path.relpath(clip, ROOT))
        shown = [clip]
    if not a.no_open:
        import pathlib
        webbrowser.open(pathlib.Path(shown[0]).as_uri())
