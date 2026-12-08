"""Turn the clips in raw/_inbox into a reel folder, and list reels.

  uv run python core/scripts/new_reel.py inbox
      What is in raw/_inbox: each video with its recording time, length, size and sound, a suggested order
      (by recording time), the suggested folder name, and any scripts (.md). Read-only.
  uv run python core/scripts/new_reel.py create --order "IMG_1.MOV,IMG_2.MOV" [--script script-x.md] [--topic ai-tools]
      Makes raw/<YYYY-MM-DD_HHMM>[_topic]/ from the earliest recording time, MOVES the clips in as 1.mov, 2.mov ...
      in that order, moves the script in as script.md, and writes original-names.txt. Prints the reel name.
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
from common import INBOX, OUT, RAW, REEL_W, SIDES_KEPT, SOFT, VIDEO_EXT, WORK, kept_width, probe, stretch  # noqa: E402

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
    vids, scripts, other = [], [], []
    for f in sorted(os.listdir(INBOX)):
        full = os.path.join(INBOX, f)
        if f.lower() in SKIP or f.startswith('.') or os.path.isdir(full):
            continue
        ext = os.path.splitext(f)[1].lower()
        if ext in VIDEO_EXT:
            vids.append(describe(full))
        elif ext in ('.md', '.txt'):
            scripts.append(f)
        else:
            other.append(f)
    vids.sort(key=lambda v: v['_when'])
    return vids, scripts, other


def unique_name(base):
    name, n = base, 2
    while os.path.exists(os.path.join(RAW, name)):
        name, n = f'{base}_{n}', n + 1
    return name


def cmd_inbox():
    vids, scripts, other = inbox_items()
    first = vids[0]['_when'] if vids else None
    for v in vids:
        v.pop('_when')
    print(json.dumps({'videos_in_recording_order': vids, 'scripts': scripts, 'other_files_ignored': other,
                      'suggested_name': unique_name(first.strftime('%Y-%m-%d_%H%M')) if first else None}, ensure_ascii=False, indent=1))


def cmd_create(order, script, topic):
    names = [x.strip() for x in order.split(',') if x.strip()]
    if not names:
        sys.exit('give the clips in order with --order "a.mov,b.mov"')
    missing = [n for n in names if not os.path.exists(os.path.join(INBOX, n))]
    if missing:
        sys.exit('not in raw/_inbox: ' + ', '.join(missing))
    if len(set(names)) != len(names):
        sys.exit('a clip is listed twice')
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
    with open(os.path.join(folder, 'original-names.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    print(json.dumps({'reel': name, 'folder': f'raw/{name}', 'clips': moved, 'script': bool(script)}, indent=1))


def cmd_list():
    os.makedirs(RAW, exist_ok=True)
    reels = sorted((d for d in os.listdir(RAW) if not d.startswith(('_', '.')) and os.path.isdir(os.path.join(RAW, d))), reverse=True)
    rows = []
    for r in reels:
        clips = [f for f in os.listdir(os.path.join(RAW, r)) if os.path.splitext(f)[1].lower() in VIDEO_EXT]
        rows.append({'reel': r, 'clips': len(clips), 'script': os.path.exists(os.path.join(RAW, r, 'script.md')),
                     'work_started': os.path.isdir(os.path.join(WORK, r)),
                     'rendered': os.path.exists(os.path.join(OUT, r, 'reel.mp4'))})
    print(json.dumps(rows, indent=1) if rows else 'No reels yet.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['inbox', 'create', 'list'])
    ap.add_argument('--order'); ap.add_argument('--script'); ap.add_argument('--topic')
    a = ap.parse_args()
    {'inbox': cmd_inbox, 'list': cmd_list}.get(a.cmd, lambda: cmd_create(a.order or '', a.script, a.topic))()
