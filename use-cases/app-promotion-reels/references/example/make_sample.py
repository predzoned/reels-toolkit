"""Build a previewable sample ad without filming anything.

  uv run python use-cases/app-promotion-reels/references/example/make_sample.py [<reel name>]

Draws everything a real ad has: clips (a drawn person), one that is only a voice, two screen recordings, a scene and an icon,
all for a made-up app. Then it sets the reel up with prepare_reel.py like any other, and puts the example's plan and scenes in.
Look at it with app.py <reel name> preview. Default name: sample-ad. It is thrown away and made again each time.
"""
import glob
import json
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

here = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(here, '..', '..', '..', '..', 'core', 'scripts')
sys.path.insert(0, SCRIPTS)
import sample_reel  # noqa: E402
from common import RAW, WORK, ffmpeg, run  # noqa: E402

W, H = 886, 1920
INK, LEAF, SOFT = '#17211C', '#14865A', '#61736A'
MARK = '.made-by-make_sample'  # only a folder with this file in it is thrown away


def font(size):
    return ImageFont.load_default(size)


def screen(milk, ticked, pressed=False):
    """The made-up app's list. milk: how far its line has come in, 0 to 1."""
    img = Image.new('RGB', (W, H), '#F5F8F6')
    d = ImageDraw.Draw(img)
    d.text((62, 130), 'Saturday', font=font(38), fill=SOFT)
    d.text((60, 180), 'Groceries', font=font(88), fill=INK)
    y = 350
    for name, by, done in [('Rice, 5 kg', 'Added by Mia', True), ('Eggs, one tray', 'Added by you', False), ('Milk', 'Added by you, just now', ticked),
                           ('Coffee', 'Added by Leo', False), ('Dish soap', 'Added by Mia', False)]:
        k = milk if name == 'Milk' else 1
        if k > 0.3:
            h = 160 * k
            d.rounded_rectangle((50, y, W - 50, y + h), 36, fill='#FFFFFF', outline=LEAF if name == 'Milk' else '#E2EAE5', width=5 if name == 'Milk' else 3)
            if k == 1:
                d.ellipse((90, y + 48, 154, y + 112), fill=LEAF if done else None, outline=LEAF if done else '#C4D1CA', width=6)
                if done:
                    d.line((106, y + 81, 119, y + 95, 140, y + 66), fill='#FFFFFF', width=8, joint='curve')
                d.text((190, y + 26), name, font=font(52), fill=SOFT if done else INK)
                d.text((190, y + 94), by, font=font(32), fill=SOFT)
        y += 184 * k
    d.rounded_rectangle((50, 1690, W - 50, 1826), 68, fill='#0F6B47' if pressed else LEAF)
    d.text((W / 2, 1758), 'Add an item', font=font(50), fill='#FFFFFF', anchor='mm')
    return img


def video(path, shots):
    """[(picture, seconds)] as a recording."""
    frames = [f for img, s in shots for f in [img] * round(s * 30)]
    p = subprocess.Popen([ffmpeg(), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write(f.tobytes())
    p.stdin.close()
    if p.wait():
        sys.exit(f'could not make {path}')


def chats():
    """The scene: five phones on a table, each with another part of the list."""
    img = Image.new('RGB', (1080, 1920), '#7C5B43')
    for y in range(0, 1920, 160):
        ImageDraw.Draw(img).line((0, y, 1080, y + 22), fill='#6D4E39', width=6)
    says = ['milk pls', 'may bigas pa?', 'eggs!!', 'who is buying?', 'I got milk']
    for (x, y, turn), text in zip([(60, 170, 9), (580, 90, -7), (330, 660, 4), (40, 1180, -10), (610, 1120, 12)], says):
        phone = Image.new('RGBA', (420, 640))
        d = ImageDraw.Draw(phone)
        d.rounded_rectangle((0, 0, 419, 639), 56, fill='#14161B')
        d.rounded_rectangle((14, 14, 405, 625), 44, fill='#E9EDF2')
        d.rounded_rectangle((40, 90, 280, 150), 28, fill='#FFFFFF')
        d.rounded_rectangle((60, 190, 380, 280), 34, fill='#3478F6')
        d.text((220, 235), text, font=font(40), fill='#FFFFFF', anchor='mm')
        d.rounded_rectangle((40, 320, 230, 380), 28, fill='#FFFFFF')
        phone = phone.rotate(turn, expand=True, resample=Image.BICUBIC)
        img.paste(phone, (x, y), phone)
    return img


def main(name):
    raw, work = os.path.join(RAW, name), os.path.join(WORK, name)
    if os.path.exists(raw) and not os.path.exists(os.path.join(raw, MARK)):
        sys.exit(f'raw/{name} is a real reel: give the sample another name')
    if os.path.exists(work) and not os.path.exists(raw):
        sys.exit(f'.work/{name} belongs to something else: give the sample another name')
    for d in (raw, work):
        shutil.rmtree(d, ignore_errors=True)
    for d in ('screens', 'scenes'):
        os.makedirs(os.path.join(raw, d))
    open(os.path.join(raw, MARK), 'w').close()
    with open(os.path.join(here, 'sample_script.json'), encoding='utf-8') as f:
        script = json.load(f)
    for k in script:  # the clips themselves are never seen: the drawn person takes their place below
        out = os.path.join(raw, str(int(k)) + ('.m4a' if k == '07' else '.mov'))
        picture = [] if k == '07' else ['-f', 'lavfi', '-i', 'color=c=gray:s=1080x1920:r=30', '-shortest', '-c:v', 'libx264', '-preset', 'ultrafast']
        run([ffmpeg(), '-v', 'error', '-y', '-f', 'lavfi', '-t', '1', '-i', 'anullsrc=r=48000:cl=mono', *picture, out], check=True)
    grow = [(screen(i / 8, False), 1 / 30) for i in range(1, 8)]
    video(os.path.join(raw, 'screens', 'add.mp4'), [(screen(0, False), 2), (screen(0, False, True), 0.3), *grow, (screen(1, False), 3)])
    video(os.path.join(raw, 'screens', 'tick.mp4'), [(screen(1, False), 2), (screen(1, True), 4)])
    chats().save(os.path.join(raw, 'scenes', 'chats.png'))
    icon = Image.new('RGB', (512, 512), LEAF)
    d = ImageDraw.Draw(icon)
    d.arc((156, 110, 356, 350), 180, 360, fill='#FFFFFF', width=30)
    d.rounded_rectangle((100, 224, 412, 400), 46, fill='#FFFFFF')
    d.line((190, 312, 240, 356, 326, 270), fill=LEAF, width=30, joint='curve')
    icon.save(os.path.join(raw, 'icon.png'))

    run([sys.executable, os.path.join(SCRIPTS, 'prepare_reel.py'), name, '--use-case', 'app-promotion-reels', '--look', 'spotlight'], check=True)
    app = os.path.join(work, 'app')
    for f in glob.glob(os.path.join(here, '*.ts*')):
        shutil.copy(f, os.path.join(app, 'src'))
    choices = os.path.join(app, 'src', 'choices.ts')
    with open(choices, encoding='utf-8') as f:
        text = f.read()
    with open(choices, 'w', encoding='utf-8') as f:
        f.write(text.replace("title: ['Your', 'title']", "title: ['Milk', 'twice again?']"))
    sample_reel.write(app, script, cover='cover', avatar='avatar')


main(sys.argv[1] if len(sys.argv) > 1 else 'sample-ad')
