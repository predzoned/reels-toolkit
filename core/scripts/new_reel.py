"""Turn the clips in raw/_inbox into a reel folder, and list reels.

  uv run python core/scripts/new_reel.py inbox
      What is in raw/_inbox: each video with its recording time, length, size and sound, a suggested order
      (by recording time), the suggested folder name, and any scripts (.md). Read-only.
  uv run python core/scripts/new_reel.py create --order "IMG_1.MOV,IMG_2.MOV" [--script script-x.md] [--topic ai-tools]
      Makes raw/<YYYY-MM-DD_HHMM>[_topic]/ from the earliest recording time, MOVES the clips in as 1.mov, 2.mov ...
      in that order, moves the script in as script.md, and writes original-names.txt. Prints the reel name.
      A voice recording (.m4a, .mp3 ...) is a clip too: its words count, and other footage covers its picture.
      Footage shown while the voice goes on is named, so a scene can ask for it:
        --screens "REC_1.MP4=sign-up,REC_2.MP4=results"   screen recordings (or screenshots) -> raw/<reel>/screens/
        --scenes "IMG_7.MOV=messy-desk"                   filmed moments without talking     -> raw/<reel>/scenes/
        --icon logo.png                                   an app's icon                      -> raw/<reel>/icon.png
  uv run python core/scripts/new_reel.py add <reel> [--screens ...] [--scenes ...] [--icon ...]
      Moves more of that footage from the inbox into a reel that exists. The same name replaces nothing: use another.
  uv run python core/scripts/new_reel.py list
      Every reel, newest first, with what is done (script, work started, rendered).

The recording time comes from the video itself (Apple's creation date keeps the local time; otherwise the
UTC creation time is shown in this computer's time zone). Clips sent through chat apps often lose it; then the
file's date is used and "time_from" says so.
"""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import AUDIO_EXT, IMAGE_EXT, INBOX, OUT, RAW, REEL_W, SIDES_KEPT, SOFT, VIDEO_EXT, WORK, kept_width, probe, reel_kind, stretch  # noqa: E402

SKIP = {'readme.md', '.ds_store', 'thumbs.db', 'desktop.ini', '.gitkeep'}


def recorded_at(path, tags):
    t = {k.lower(): v for k, v in tags.items()}
    apple = t.get('com.apple.quicktime.creationdate')
    if apple:
        try:
            return dt.datetime.fromisoformat(re.sub(r'([+-]\d\d)(\d\d)$', r'\1:\2', apple)).replace(tzinfo=None), 'video (local time)'
        except ValueError:
            pass
    ct = t.get('creation_time')
    if ct and not ct.startswith('1970') and not ct.startswith('1904'):
        try:
            return dt.datetime.fromisoformat(ct.replace('Z', '+00:00')).astimezone().replace(tzinfo=None), 'video'
        except ValueError:
            pass
    return dt.datetime.fromtimestamp(os.path.getmtime(path)), 'file date (the video had no recording time)'


def describe(path):
    p = probe(path)
    when, src = recorded_at(path, p['tags'])
    w, h = p['width'], p['height']
    notes = []
    if not w:
        notes.append('voice only (no picture)')
    if not p['audio']:
        notes.append('no sound (a screen recording or b-roll?)')
    if w > h:
        notes.append('wide (landscape)')
    elif w and w == h:
        notes.append('square')
    elif w and kept_width(w, h) / w < SIDES_KEPT:
        notes.append('wider than 9:16 (the sides get cropped)')
    if w and h and stretch(w, h) > SOFT:
        notes.append(f'will look soft (only {kept_width(w, h)} px wide as 9:16; a reel is {REEL_W})')
    return {'file': os.path.basename(path), 'recorded': when.strftime('%Y-%m-%d %H:%M:%S'), 'time_from': src,
            'seconds': round(p['duration'], 1), 'size': f'{w}x{h}', 'sound': p['audio'], 'notes': notes, '_when': when}


def slug(s):
    s = re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
    return s[:30].rstrip('-')


def inbox_items():
    os.makedirs(INBOX, exist_ok=True)
    vids, scripts, pictures, other = [], [], [], []
    for f in sorted(os.listdir(INBOX)):
        full = os.path.join(INBOX, f)
        if f.lower() in SKIP or f.startswith('.') or os.path.isdir(full):
            continue
        ext = os.path.splitext(f)[1].lower()
        if ext in VIDEO_EXT + AUDIO_EXT:
            vids.append(describe(full))
        elif ext in IMAGE_EXT:
            pictures.append(f)
        elif ext in ('.md', '.txt'):
            scripts.append(f)
        else:
            other.append(f)
    vids.sort(key=lambda v: v['_when'])
    return vids, scripts, pictures, other


def unique_name(base):
    name, n = base, 2
    while os.path.exists(os.path.join(RAW, name)):
        name, n = f'{base}_{n}', n + 1
    return name


def cmd_inbox():
    vids, scripts, pictures, other = inbox_items()
    first = vids[0]['_when'] if vids else None
    for v in vids:
        v.pop('_when')
    print(json.dumps({'videos_in_recording_order': vids, 'scripts': scripts, 'pictures': pictures, 'other_files_ignored': other,
                      'suggested_name': unique_name(first.strftime('%Y-%m-%d_%H%M')) if first else None}, ensure_ascii=False, indent=1))


def footage(screens, scenes, icon):
    """What --screens, --scenes and --icon ask for: [(file in the inbox, its place in the reel folder)]. Stops when
    something isn't right, before anything is moved."""
    out = []
    for kind, given, exts in (('screens', screens, VIDEO_EXT + IMAGE_EXT), ('scenes', scenes, VIDEO_EXT + IMAGE_EXT)):
        for item in (x.strip() for x in (given or '').split(',') if x.strip()):
            file, _, name = item.rpartition('=') if '=' in item else (item, '', os.path.splitext(item)[0])
            ext = os.path.splitext(file)[1].lower()
            if ext not in exts:
                sys.exit(f'{file} is not a video or a picture')
            if not slug(name):
                sys.exit(f'give {file} a name of plain letters: --{kind} "{file}=sign-up"')
            out.append((file.strip(), f'{kind}/{slug(name)}{ext}'))
    if icon:
        out.append((icon, 'icon' + os.path.splitext(icon)[1].lower()))
        if out[-1][1][4:] not in IMAGE_EXT:
            sys.exit(f'{icon} is not a picture: the icon has to be a {", ".join(IMAGE_EXT)} file')
    missing = [f for f, _ in out if not os.path.exists(os.path.join(INBOX, f))]
    if missing:
        sys.exit('not in raw/_inbox: ' + ', '.join(missing))
    names = [os.path.splitext(to)[0] for _, to in out]
    if len(set(names)) != len(names) or len({f for f, _ in out}) != len(out):
        sys.exit('a file or a name is listed twice in --screens, --scenes or --icon')
    return out


def move_footage(items, folder):
    """Move the footage into the reel's folder. Returns the lines for original-names.txt."""
    here = {os.path.splitext(to)[0] for to in taken(folder)}
    again = [to for _, to in items if os.path.splitext(to)[0] in here]
    if again:
        sys.exit('this reel already has: ' + ', '.join(again) + '. Give the new one another name.')
    for file, to in items:
        os.makedirs(os.path.dirname(os.path.join(folder, to)), exist_ok=True)
        shutil.move(os.path.join(INBOX, file), os.path.join(folder, to))
    return [f'{to} <- {file}' for file, to in items]


def taken(folder):
    """The footage a reel folder has: screens/sign-up.mp4, scenes/desk.mov, icon.png."""
    out = [f for f in (os.listdir(folder) if os.path.isdir(folder) else []) if os.path.splitext(f)[0] == 'icon']
    for kind in ('screens', 'scenes'):
        d = os.path.join(folder, kind)
        out += [f'{kind}/{f}' for f in sorted(os.listdir(d)) if not f.startswith('.')] if os.path.isdir(d) else []
    return out


def cmd_add(reel, more):
    folder = os.path.join(RAW, os.path.basename(os.path.normpath(reel)))
    if not reel or not os.path.isdir(folder):
        sys.exit(f'no reel folder raw/{reel}')
    if not more:
        sys.exit('say what to add with --screens, --scenes or --icon')
    lines = move_footage(more, folder)
    with open(os.path.join(folder, 'original-names.txt'), 'a', encoding='utf-8') as f:
        f.write('\n'.join([''] + lines) + '\n')
    print(json.dumps({'reel': os.path.basename(folder), 'footage': taken(folder)}, indent=1))


def cmd_create(order, script, topic, more=()):
    names = [x.strip() for x in order.split(',') if x.strip()]
    if not names:
        sys.exit('give the clips in order with --order "a.mov,b.mov"')
    missing = [n for n in names if not os.path.exists(os.path.join(INBOX, n))]
    if missing:
        sys.exit('not in raw/_inbox: ' + ', '.join(missing))
    if len(set(names)) != len(names):
        sys.exit('a clip is listed twice')
    both = {f for f, _ in more} & set(names)
    if both:
        sys.exit('this file is a clip in --order and other footage as well: ' + ', '.join(sorted(both)))
    if script and not os.path.exists(os.path.join(INBOX, script)):
        sys.exit(f'script not in raw/_inbox: {script}')
    info = [describe(os.path.join(INBOX, n)) for n in names]
    first = min(i['_when'] for i in info)
    base = first.strftime('%Y-%m-%d_%H%M') + (f'_{slug(topic)}' if topic and slug(topic) else '')
    name = unique_name(base)
    folder = os.path.join(RAW, name)
    os.makedirs(folder)
    lines = [f'Reel {name}: clips in order, renamed from the originals', '']
    moved = []
    for i, (n, d) in enumerate(zip(names, info), 1):
        new = f'{i}{os.path.splitext(n)[1].lower()}'
        shutil.move(os.path.join(INBOX, n), os.path.join(folder, new))
        lines.append(f'{new} <- {n} (recorded {d["recorded"]}, from {d["time_from"]}, {d["seconds"]} s)')
        moved.append(new)
    if script:
        shutil.move(os.path.join(INBOX, script), os.path.join(folder, 'script.md'))
        lines += ['', f'script.md <- {script}']
    if more:
        lines += [''] + move_footage(more, folder)
    with open(os.path.join(folder, 'original-names.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    print(json.dumps({'reel': name, 'folder': f'raw/{name}', 'clips': moved, 'script': bool(script), 'footage': taken(folder)}, indent=1))


def cmd_list():
    os.makedirs(RAW, exist_ok=True)
    reels = sorted((d for d in os.listdir(RAW) if not d.startswith(('_', '.')) and os.path.isdir(os.path.join(RAW, d))), reverse=True)
    rows = []
    for r in reels:
        clips = [f for f in os.listdir(os.path.join(RAW, r)) if os.path.splitext(f)[1].lower() in VIDEO_EXT + AUDIO_EXT]
        rows.append({'reel': r, 'kind': reel_kind(r), 'clips': len(clips), 'script': os.path.exists(os.path.join(RAW, r, 'script.md')),
                     'work_started': os.path.isdir(os.path.join(WORK, r)),
                     'rendered': os.path.exists(os.path.join(OUT, r, 'reel.mp4'))})
    print(json.dumps(rows, indent=1) if rows else 'No reels yet.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['inbox', 'create', 'add', 'list'])
    ap.add_argument('reel', nargs='?', help='for add: the reel folder')
    ap.add_argument('--order'); ap.add_argument('--script'); ap.add_argument('--topic')
    ap.add_argument('--screens'); ap.add_argument('--scenes'); ap.add_argument('--icon')
    a = ap.parse_args()
    if a.cmd in ('inbox', 'list'):
        {'inbox': cmd_inbox, 'list': cmd_list}[a.cmd]()
    else:
        more = footage(a.screens, a.scenes, a.icon)
        cmd_add(a.reel or '', more) if a.cmd == 'add' else cmd_create(a.order or '', a.script, a.topic, more)
