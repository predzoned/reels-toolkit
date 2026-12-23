"""Set up the hidden work folder for one reel: .work/<reel>/

  uv run python core/scripts/prepare_reel.py <reel> [--use-case <name>] [--look <key>] [--refresh-app]

- Links the clips from raw/<reel>/ (1.mov, 2.mov ...) as clips/01.mov, 02.mov ... (hard links, no extra space).
- --lut <name> when the clips were filmed in a camera's flat log mode (D-Log, D-Log2, S-Log ...): one of the
  conversion files in profile/luts/ (<name>.cube) turns them into normal colors. Kept in .work/<reel>/lut/ for
  later runs; --lut none takes it away.
- A voice recording (1.m4a) becomes a clip with a plain black picture, so it is cut and captioned like any other.
- Gets the other footage ready (raw/<reel>/screens, scenes and icon.png): see footage.py.
- Builds the Remotion app in .work/<reel>/app from core/remotion plus the use case, with the creator profile as
  app/src/brand.json. The packages are shared from the repo's node_modules (linked, not copied).
- Adds fonts, sound effects, and the ten music tracks (made once and kept in .cache/music).
- The look (from the use case's looks folder or profile/looks) comes from the profile; --look sets another one for this
  reel only (kept in .work/<reel>/.look). Its settings go to app/src/look.json and its parts to app/src/look/: after
  changing a look, run this again.
Running it again is safe: it keeps your edited scenes unless you pass --refresh-app.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import AUDIO_EXT, CACHE, CORE, IS_WIN, LUTS, MUSIC, MUSIC_PICKS, NODE_MODULES, RAW, ROOT, VIDEO_EXT, WORK, ffmpeg, link_or_copy, luts, reel_kind, run, save_json  # noqa: E402
import creator_profile  # noqa: E402
import footage  # noqa: E402
import looks  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def link_dir(target, link):
    """node_modules link: a symlink on Mac/Linux, a junction on Windows (no admin rights needed).
    A link left broken by moving the repo is made again."""
    if os.path.exists(link):
        return
    if os.path.lexists(link) or os.path.isdir(link):
        try:
            os.unlink(link)
        except OSError:
            os.rmdir(link)  # a broken Windows junction
    try:
        if IS_WIN:
            import _winapi
            _winapi.CreateJunction(target, link)
        else:
            os.symlink(target, link, target_is_directory=True)
    except OSError as e:
        sys.exit(f'Could not link the video editor into this reel ({e}). This happens on some external or USB '
                 'drives. Move the reels-toolkit folder to your main drive and try again.')


def normalize(src, dst, target=-10.8):
    """Set a music track's loudness (EBU R128) so every option sits the same under the voice."""
    out = run([ffmpeg(), '-v', 'info', '-i', src, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr
    vals = re.findall(r'^\s+I:\s+(-?[\d.]+) LUFS', out, re.M)
    gain = target - float(vals[-1]) if vals else 0.0
    run([ffmpeg(), '-v', 'error', '-y', '-i', src, '-af', f'volume={gain:.2f}dB,alimiter=limit=0.94:level=disabled',
         '-c:a', 'pcm_s16le', dst], check=True)


def make_music(key):
    os.makedirs(os.path.join(CACHE, 'music'), exist_ok=True)
    final = os.path.join(CACHE, 'music', f'music_{key}.wav')
    if os.path.exists(final):
        return final
    rawf = final.replace('.wav', '.raw.wav')
    py = sys.executable
    if key == 'lofi':
        subprocess.run([py, os.path.join(HERE, 'music_lofi.py'), '240', final], check=True)
    else:
        subprocess.run([py, os.path.join(HERE, 'music_options.py'), key, '240', rawf], check=True)
        normalize(rawf, final)
        os.remove(rawf)
    return final


def set_lut(W, name):
    """Keep the reel's camera conversion file in W/lut/ (none: the clips' colors are already normal). The frames
    picked from before are thrown away, so the cover is chosen from the new colors."""
    folder = os.path.join(W, 'lut')
    shutil.rmtree(folder, ignore_errors=True)
    for f in os.listdir(os.path.join(W, 'scan')):
        os.remove(os.path.join(W, 'scan', f))
    if name != 'none':
        os.makedirs(folder)
        shutil.copy(os.path.join(LUTS, name + '.cube'), folder)


def build_app(app, use_case, name):
    """A Remotion app from core's code with the use case's on top, sharing the toolkit's packages. Writes over core's
    and the use case's own files, and keeps the rest (a reel's scenes)."""
    skip = shutil.ignore_patterns('tests')  # the toolkit's own tests stay out of a reel
    shutil.copytree(os.path.join(CORE, 'remotion'), app, dirs_exist_ok=True, ignore=skip)
    shutil.copytree(os.path.join(ROOT, 'use-cases', use_case, 'remotion'), app, dirs_exist_ok=True, ignore=skip)
    save_json({'name': re.sub(r'[^a-z0-9-]', '-', name.lower()), 'private': True}, os.path.join(app, 'package.json'))
    link_dir(NODE_MODULES, os.path.join(app, 'node_modules'))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('reel'); ap.add_argument('--use-case', help='the kind of reel (a folder in use-cases): needed when there is more than one'); ap.add_argument('--refresh-app', action='store_true')
    ap.add_argument('--look', choices=looks.keys(), help="this reel's look, instead of the profile's")
    ap.add_argument('--lut', choices=luts() + ['none'], help='the conversion file for clips filmed in a log mode (profile/luts/<name>.cube), or none')
    a = ap.parse_args()
    name = os.path.basename(os.path.normpath(a.reel))
    src = os.path.join(RAW, name)
    if not os.path.isdir(src):
        sys.exit(f'no reel folder raw/{name}')
    W = os.path.join(WORK, name)
    kind = reel_kind(name)
    if kind and a.use_case and a.use_case != kind and not a.refresh_app:  # its scenes and look are made for its kind
        sys.exit(f'{name} is set up as {kind}, not {a.use_case}: edit it with the skill for {kind}. To start over as the other kind, add --refresh-app '
                 '(that throws away the scenes made for it).')
    try:
        use_case = looks.the_use_case(a.use_case or kind)
    except ValueError as e:
        sys.exit(f'--use-case: {e}')
    if not os.path.exists(os.path.join(NODE_MODULES, 'remotion')):
        sys.exit('Remotion is not installed yet: run /setup (or /check).')
    if not os.path.exists(creator_profile.PROFILE):
        sys.exit('no profile yet (profile/profile.md): ask the creator the profile questions first.')
    try:
        settings, _, problems = creator_profile.parse()
    except ValueError as e:
        sys.exit(f'fix profile/profile.md first: {e}')
    if problems:
        sys.exit('fix profile/profile.md first:\n- ' + '\n- '.join(problems))

    app = os.path.join(W, 'app')
    fresh = a.refresh_app or not os.path.exists(os.path.join(app, 'src', 'Reel.tsx'))
    look_file = os.path.join(W, '.look')
    reel_look = a.look or (open(look_file, encoding='utf-8').read().strip() if os.path.exists(look_file) else None)
    try:
        look = looks.load(reel_look or settings['look'] or looks.default_look(use_case))
    except ValueError as e:
        sys.exit(str(e))
    if look['useCase'] != use_case:
        if reel_look:
            sys.exit(f"{look['name']} is a look for {look['useCase']}, and this reel is for {use_case}: choose another look.")
        print(f"the profile's look, {look['name']}, is for {look['useCase']}: this reel uses the default look of {use_case}")
        look = looks.load(looks.default_look(use_case))
    # a reel set up before look folders has the use case's two default looks in its own code, and can't read any other
    reads_looks = fresh or os.path.exists(os.path.join(app, 'src', 'parts.tsx'))
    built_in = (looks.default_look(use_case), looks.info(use_case).get('default_dark_look'))
    if not reads_looks and look['key'] not in built_in:
        sys.exit(f"This reel was set up before looks had their own folders, so it can't use {look['name']}. Keep it on "
                 f"{' or '.join(f'--look {k}' for k in built_in if k)}, or start its scenes over with --refresh-app (that throws away the scenes made for it).")
    for d in ('clips', 'audio16', 'prep', 'options', 'out', 'stills', 'scan', 'render'):
        os.makedirs(os.path.join(W, d), exist_ok=True)
    clips = sorted((f for f in os.listdir(src) if os.path.splitext(f)[1].lower() in VIDEO_EXT + AUDIO_EXT),
                   key=lambda f: int(re.match(r'\d+', f).group()) if re.match(r'\d+', f) else 10 ** 6)
    if not clips:
        sys.exit(f'no clips in raw/{name}')
    voice = []
    for i, f in enumerate(clips, 1):
        ext = os.path.splitext(f)[1].lower()
        if ext in AUDIO_EXT:
            footage.voice_clip(os.path.join(src, f), os.path.join(W, 'clips', f'{i:02d}.mov'))
            voice.append(f'{i:02d}')
        else:
            link_or_copy(os.path.join(src, f), os.path.join(W, 'clips', f'{i:02d}{ext}'))
    print(f'linked {len(clips)} clips: ' + ', '.join(clips))
    if a.lut:
        set_lut(W, a.lut)
    lut = next((f[:-5] for f in os.listdir(os.path.join(W, 'lut')) if f.endswith('.cube')), None) if os.path.isdir(os.path.join(W, 'lut')) else None
    if lut:
        print(f'colors: the clips are converted from a log mode with {lut} (--lut none if they were filmed in normal colors)')
    elif luts():
        print(f"colors: as filmed. If these clips were filmed in a log mode, run again with --lut and one of: {', '.join(luts())}")

    if fresh:
        build_app(app, use_case, 'reel-' + name)
        for f in ('stills.mjs', 'render_options.mjs'):
            shutil.copy(os.path.join(HERE, f), app)
        root = os.path.join(app, 'src', 'Root.tsx')
        txt = open(root, encoding='utf-8').read()
        with open(root, 'w', encoding='utf-8') as f:  # the profile's default music is the preview's first pick
            f.write(txt.replace("music: 'Lo-fi'", f"music: '{MUSIC_PICKS.get(settings['default_music'], 'Lo-fi')}'"))
        print('built the Remotion app from core + ' + use_case)
    else:  # the packages link, also when the toolkit has moved
        link_dir(NODE_MODULES, os.path.join(app, 'node_modules'))
    if a.look:
        with open(look_file, 'w', encoding='utf-8') as f:
            f.write(a.look)
    with open(os.path.join(app, 'src', 'brand.json'), 'w', encoding='utf-8') as f:
        json.dump(creator_profile.brand(settings), f, ensure_ascii=False, indent=1)
    if reads_looks:
        looks.put_in(look, app)
    print(f"look: {look['name']} ({look['key']}{', this reel only' if reel_look else ', from the profile'})"
          f" | panel {settings['panel']} the face by default")
    for n in look['notes'] + creator_profile.look_notes(settings, look):
        print('note: ' + n)
    with open(os.path.join(W, '.use-case'), 'w', encoding='utf-8') as f:
        f.write(use_case)

    pub = os.path.join(app, 'public')
    for d in ('fonts', 'audio', 'cands'):
        os.makedirs(os.path.join(pub, d), exist_ok=True)
    if not os.path.exists(os.path.join(pub, 'audio', 'swish.wav')):  # the newest effect: a reel made before it gets the new ones too
        subprocess.run([sys.executable, os.path.join(HERE, 'sfx.py'), os.path.join(pub, 'audio')], check=True)
    with ThreadPoolExecutor(2) as ex:
        tracks = list(ex.map(make_music, MUSIC))
    for key, path in zip(MUSIC, tracks):
        link_or_copy(path, os.path.join(pub, 'audio', f'music_{key}.wav'))
    print('music ready:', ', '.join(f'{v} ({k})' for k, v in MUSIC.items()), f"| default: {MUSIC_PICKS.get(settings['default_music'], 'Lo-fi')}")
    footage.prepare(src, W, voice)
    print(f'ready: .work/{name} (use case: {use_case})')


if __name__ == '__main__':
    main()
