"""Shared paths and helpers for every script (works on Mac, Windows and Linux).

Folders (relative to the repo root):
  profile/profile.md      the creator profile (never committed)
  raw/_inbox/             new clips and approved scripts land here
  raw/<reel>/             one folder per reel: 1.mov, 2.mov, ..., script.md, original-names.txt
  .work/<reel>/           hidden working files for that reel (transcripts, Remotion app, render pieces)
  generated-output/<reel>/  the finished reel.mp4, cover.jpg, post-captions.txt
  .cache/                 speech model, setup marker, tool paths
"""
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CORE = os.path.join(ROOT, 'core')
MODELS = os.path.join(CORE, 'models')  # face finder and person cut-out (see NOTICE.md there)
FONTS = os.path.join(CORE, 'fonts')    # the two serif fonts for words in video effects
PROFILE = os.path.join(ROOT, 'profile', 'profile.md')
LUTS = os.path.join(ROOT, 'profile', 'luts')  # the creator's camera conversion files, <name>.cube (see footage_color)
RAW = os.path.join(ROOT, 'raw')
INBOX = os.path.join(RAW, '_inbox')
OUT = os.path.join(ROOT, 'generated-output')
WORK = os.path.join(ROOT, '.work')
CACHE = os.path.join(ROOT, '.cache')
WHISPER_DIR = os.path.join(CACHE, 'whisper-small')
NODE_MODULES = os.path.join(ROOT, 'node_modules')
REMOTION_CLI = os.path.join(NODE_MODULES, '@remotion', 'cli', 'remotion-cli.js')
VIDEO_EXT = ('.mov', '.mp4', '.m4v', '.mkv', '.avi', '.webm', '.3gp')
AUDIO_EXT = ('.m4a', '.mp3', '.wav', '.aac')  # a voice recording: speech without a picture
IMAGE_EXT = ('.png', '.jpg', '.jpeg', '.webp')
IS_WIN = sys.platform.startswith('win')

# Print accents and emoji safely: Windows would otherwise use an old code page when Claude reads the output.
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass


# The music every reel can have (made by prepare_reel.py): key -> name in the preview's drop-down. choices.ts lists the same.
MUSIC = {'lofi': 'Lo-fi', 'A': 'Sunny Startup', 'B': 'Merienda Bounce', 'C': 'Tech Flow', 'D': 'Island Hop', 'E': 'Sari-sari Swing', 'F': 'Fiesta Pop',
         'G': 'Soft Pulse', 'H': 'Glass Keys', 'I': 'Night Drive'}
MUSIC_PICKS = {**MUSIC, 'none': 'No music'}  # what the profile's default_music can name: a track, or no music at all


def browser():
    """The browser setup found for Remotion (setup.py writes it), or None for Remotion's own."""
    path = os.path.join(CACHE, 'chrome-path.txt')
    found = open(path, encoding='utf-8').read().strip() if os.path.exists(path) else ''
    return found or None


def browser_flags():
    return [f'--browser-executable={browser()}'] if browser() else []


def work_dir(arg):
    """Accept a reel name ("2026-11-03_1430") or a path to its work folder."""
    if os.path.isdir(arg) and os.path.basename(os.path.dirname(os.path.abspath(arg))) == '.work':
        return os.path.abspath(arg)
    return os.path.join(WORK, os.path.basename(os.path.normpath(arg)))


def reel_name(arg):
    return os.path.basename(os.path.normpath(arg))


def load_json(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def read_settings(path):
    """A Markdown file with settings on top ('name: value' lines between two '---' lines; '#' lines are notes):
    (settings, the text below them, problems)."""
    with open(path, encoding='utf-8-sig') as f:  # -sig: some editors add a BOM
        text = f.read().replace('\r\n', '\n')
    m = re.match(r'^\s*---\n(.*?)\n---\n?(.*)$', text, re.S)
    if not m:
        raise ValueError("the settings block is missing: the file must start with a line '---', the settings, then another '---'")
    settings, problems = {}, []
    for n, line in enumerate(m.group(1).split('\n'), 2):
        s = line.strip()
        if not s or s.startswith('#'):
            continue
        if ':' not in s:
            problems.append(f"line {n}: '{s[:40]}' needs the form 'name: value'")
            continue
        k, v = s.split(':', 1)
        settings[k.strip().lower().replace(' ', '_')] = v.strip().strip('"').strip("'")
    return settings, m.group(2), problems


def save_json(obj, path, indent=1):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=indent)


def reel_kind(reel):
    """The use case a reel was set up with (prepare_reel.py keeps it in .work/<reel>/.use-case), or None before that."""
    path = os.path.join(WORK, reel, '.use-case')
    return open(path, encoding='utf-8').read().strip() if os.path.exists(path) else None


def link_or_copy(src, dst):
    """The same file in a second place without taking more room, or a copy where the drive can't do that."""
    if os.path.exists(dst):
        return
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def find_tool(name):
    """Full path of a command-line tool, or None. Also looks where Windows installers put tools before a restart."""
    p = shutil.which(name)
    if p:
        return p
    if IS_WIN:
        local = os.environ.get('LOCALAPPDATA', '')
        for c in [os.path.join(local, 'Microsoft', 'WinGet', 'Links', name + '.exe'),
                  os.path.join(os.environ.get('ProgramFiles', r'C:\Program Files'), 'nodejs', name + ('.cmd' if name in ('npm', 'npx') else '.exe'))]:
            if os.path.exists(c):
                return c
        c = os.path.join(os.path.expanduser('~'), '.local', 'bin', name + '.exe')  # uv's own installer
        if os.path.exists(c):
            return c
    else:
        for d in ('/opt/homebrew/bin', '/usr/local/bin', os.path.expanduser('~/.local/bin')):
            if os.path.exists(os.path.join(d, name)):
                return os.path.join(d, name)
    return None


def run(cmd, **kw):
    """subprocess.run with UTF-8 text when capturing, so Windows doesn't choke on accents."""
    if kw.get('capture_output') or kw.get('text'):
        kw.setdefault('text', True)
        kw.setdefault('encoding', 'utf-8')
        kw.setdefault('errors', 'replace')
    return subprocess.run(cmd, **kw)


def ffmpeg():
    return find_tool('ffmpeg') or 'ffmpeg'


def ffprobe():
    return find_tool('ffprobe') or 'ffprobe'


def node():
    return find_tool('node') or 'node'


def remotion(args, cwd, **kw):
    """Run the Remotion command line from a reel's app folder (no npx needed), with the browser setup found."""
    return run([node(), REMOTION_CLI] + list(args) + browser_flags(), cwd=cwd, **kw)


def node_script(args, cwd, **kw):
    """Run one of the toolkit's Node scripts (stills.mjs ...). They find the browser in REELS_BROWSER."""
    return run([node()] + list(args), cwd=cwd, env={**os.environ, 'REELS_BROWSER': browser() or ''}, **kw)


def rotation(stream):
    """Phone clips store their rotation in side data (any entry) or an old 'rotate' tag."""
    r = next((d['rotation'] for d in stream.get('side_data_list', []) if 'rotation' in d), None)
    return r if r is not None else stream.get('tags', {}).get('rotate', 0) or 0


def probe(path):
    """Width, height (after rotation), duration, audio yes/no, the creation time tags and the colors (matrix: the
    color math, None when the file doesn't say; range: tv or pc) of a video."""
    out = run([ffprobe(), '-v', 'error', '-show_entries',
               'stream=codec_type,width,height,color_space,color_range:stream_side_data=rotation:stream_tags=rotate:format=duration:format_tags',
               '-of', 'json', path], capture_output=True).stdout
    j = json.loads(out or '{}')
    v = next((s for s in j.get('streams', []) if s.get('codec_type') == 'video'), {})
    w, h = v.get('width', 0), v.get('height', 0)
    rot = abs(int(rotation(v)))
    if rot in (90, 270):
        w, h = h, w
    fmt = j.get('format', {})
    matrix = v.get('color_space')
    return {'width': w, 'height': h, 'duration': float(fmt.get('duration', 0) or 0),
            'audio': any(s.get('codec_type') == 'audio' for s in j.get('streams', [])), 'tags': fmt.get('tags', {}),
            'matrix': matrix if matrix and matrix not in ('unknown', 'unspecified') else None,
            'range': 'pc' if v.get('color_range') == 'pc' else 'tv'}


def luts():
    """The names of the creator's camera conversion files (profile/luts/<name>.cube)."""
    return sorted(f[:-5] for f in os.listdir(LUTS) if f.lower().endswith('.cube')) if os.path.isdir(LUTS) else []


def filter_path(path):
    """A file path written so an ffmpeg filter reads it as one value: escaped once for the option (':' of a
    Windows drive) and once more for the filter list (',' and spaces)."""
    one = re.sub(r"([\\':])", r'\\\1', path.replace('\\', '/'))
    return re.sub(r"([\\'\[\],;\s])", r'\\\1', one)


def footage_color(clip):
    """(ffmpeg filter, tag for file names) that turns a clip filmed in a camera's flat log mode (D-Log, S-Log ...)
    into normal colors, with the conversion file this reel was set up with (prepare_reel.py --lut keeps it in
    .work/<reel>/lut/). ('', '') when the reel has none: the clip's colors are already normal.
    The clip goes to RGB with its own color math, through the conversion file, and back as BT.709: the
    conversion's job, not a grade, so it comes before video_grade."""
    folder = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(clip))), 'lut')  # .work/<reel>/clips/01.mov
    cube = next((f for f in sorted(os.listdir(folder)) if f.lower().endswith('.cube')), None) if os.path.isdir(folder) else None
    if not cube:
        return '', ''
    p = probe(clip)
    matrix = {'bt2020nc': 'bt2020', 'bt2020c': 'bt2020', 'bt470bg': 'bt470'}.get(p['matrix'], p['matrix'] or 'bt709')  # ffprobe's names -> scale's
    flags = 'flags=accurate_rnd+full_chroma_int'
    return (f"scale=in_color_matrix={matrix}:in_range={p['range']}:{flags}+full_chroma_inp,format=rgb48le,"
            f"lut3d=file={filter_path(os.path.join(folder, cube))}:interp=tetrahedral,"
            f'scale=out_color_matrix=bt709:out_range=tv:{flags},format=yuv420p10le',
            '_lut-' + re.sub(r'[^A-Za-z0-9-]', '-', cube[:-5]))


REEL_W = 1080
SIDES_KEPT = 0.8  # a clip that keeps less of its width than this as 9:16 is cropped around the face (person.crop_916)
SOFT = 1.3        # a picture stretched more than this to fill the reel's width looks soft


def kept_width(w, h):
    """How many pixels of a w x h picture's width are left once it is cropped to 9:16."""
    return min(w, int(h * 9 / 16) // 2 * 2)


def stretch(w, h):
    """How much the 9:16 part of a w x h picture is blown up to fill the reel: over SOFT it looks soft."""
    return REEL_W / max(1, kept_width(w, h))


def loudness(samples, hop):
    """How loud a sound is, in dB, for each step of `hop` samples (samples: floats from -1 to 1)."""
    import numpy as np
    n = len(samples) // hop
    return 20 * np.log10(np.sqrt(np.mean(samples[:n * hop].reshape(n, hop) ** 2, 1)) + 1e-10)


def haar(name):
    """One of OpenCV's own detectors (face, eye, smile), loaded from memory: it can't open paths with accents on Windows."""
    import cv2
    with open(os.path.join(cv2.data.haarcascades, name), encoding='utf-8') as f:
        store = cv2.FileStorage(f.read(), cv2.FILE_STORAGE_READ | cv2.FILE_STORAGE_MEMORY)
    c = cv2.CascadeClassifier()
    c.read(store.getFirstTopLevelNode())
    return c


def imread(path):
    """cv2.imread that also works with accents in the path (Windows: C:\\Users\\Niño\\...)."""
    import cv2
    import numpy as np
    data = np.fromfile(path, dtype=np.uint8)
    return cv2.imdecode(data, cv2.IMREAD_COLOR) if data.size else None


def imwrite(path, img, params=()):
    """cv2.imwrite that also works with accents in the path."""
    import cv2
    ok, buf = cv2.imencode(os.path.splitext(path)[1] or '.jpg', img, list(params))
    if ok:
        buf.tofile(path)
    return ok
