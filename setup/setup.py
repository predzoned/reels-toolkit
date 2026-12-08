"""One-time setup for reels-toolkit, and a health check you can run any time.

Run from the repo root (uv brings its own Python, so nothing else is needed first):
  uv run --no-project --python 3.12 setup/setup.py status          what is ready, what is missing and why (JSON)
  uv run --no-project --python 3.12 setup/setup.py install <id>    install or fix one missing piece (only after the user said yes)
  uv run --no-project --python 3.12 setup/setup.py finish          check everything; if all is ready, mark setup as done
  uv run --no-project --python 3.12 setup/setup.py check [--quiet] the same in plain words; exit code 1 if something is missing

Setup runs once: `finish` writes .cache/setup-done.json, and `status` reports it. A setup that stopped halfway
is not done yet, so running it again just continues with what is still missing.
"""
import datetime as dt
import json
import os
import platform
import shutil
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'core', 'scripts'))
from common import (CACHE, IS_WIN, NODE_MODULES, REMOTION_CLI, ROOT, WHISPER_DIR, find_tool, node, run)  # noqa: E402

MARKER = os.path.join(CACHE, 'setup-done.json')
CHROME_FILE = os.path.join(CACHE, 'chrome-path.txt')
OS = 'windows' if IS_WIN else ('mac' if sys.platform == 'darwin' else 'linux')
FOLDERS = ['profile', os.path.join('raw', '_inbox'), 'generated-output', '.work', '.cache']


def version_of(cmd, flag='--version'):
    p = find_tool(cmd)
    if not p:
        return None
    try:
        r = run([p, flag], capture_output=True, timeout=30)
        return (r.stdout or r.stderr).strip().splitlines()[0] if r.returncode == 0 else None
    except Exception:
        return None


def on_path(cmd):
    return shutil.which(cmd) is not None


# ---------- checks ----------

def check_homebrew():
    return bool(find_tool('brew')), version_of('brew') or ''


def check_node():
    v = version_of('node')
    if not v:
        return False, 'not installed'
    major = int(v.lstrip('v').split('.')[0]) if v.lstrip('v').split('.')[0].isdigit() else 0
    if major < 18:
        return False, f'{v} is too old (need 18 or newer)'
    if not on_path('node'):
        return False, f'{v} is installed, but Claude needs a restart to see it'
    return True, v


def check_ffmpeg():
    a, b = version_of('ffmpeg', '-version'), version_of('ffprobe', '-version')
    if not (a and b):
        return False, 'not installed'
    if not (on_path('ffmpeg') and on_path('ffprobe')):
        return False, 'installed, but Claude needs a restart to see it'
    return True, a.split(' Copyright')[0]


def check_python_packages():
    py = os.path.join(ROOT, '.venv', 'Scripts' if IS_WIN else 'bin', 'python.exe' if IS_WIN else 'python')
    if not os.path.exists(py):
        return False, 'not installed'
    r = run([py, '-c', 'import faster_whisper, cv2, numpy, scipy, PIL'], capture_output=True)
    return (r.returncode == 0), ('ready' if r.returncode == 0 else 'incomplete')


def check_node_packages():
    deps = json.load(open(os.path.join(ROOT, 'package.json'), encoding='utf-8'))['dependencies']
    missing = [d for d in deps if not os.path.isdir(os.path.join(NODE_MODULES, d))]
    if not os.path.exists(REMOTION_CLI) or len(missing) == len(deps):
        return False, 'not installed'
    return not missing, 'ready' if not missing else 'missing (new since the last setup): ' + ', '.join(missing)


def check_browser():
    if os.path.exists(CHROME_FILE):
        p = open(CHROME_FILE, encoding='utf-8').read().strip()
        if p and os.path.exists(p):
            return True, 'using ' + p
    base = os.path.join(NODE_MODULES, '.remotion')
    found = os.path.isdir(base) and any('chrome-headless-shell' in d for d in os.listdir(base))
    return found, 'ready' if found else 'not downloaded'


def check_whisper():
    ok = os.path.exists(os.path.join(WHISPER_DIR, 'model.bin'))
    return ok, 'ready' if ok else 'not downloaded'


def check_folders():
    missing = [f for f in FOLDERS if not os.path.isdir(os.path.join(ROOT, f))]
    return not missing, 'ready' if not missing else 'missing: ' + ', '.join(missing)


STEPS = [
    # id, title, why (plain words), check, needs the user's OK, changes the computer outside this folder
    ('homebrew', 'Homebrew', 'The standard tool installer for Macs. Needed to install Node.js and ffmpeg.', check_homebrew, True, True),
    ('node', 'Node.js', 'Runs Remotion, the video editor that draws the captions, graphics, cover and end card.', check_node, True, True),
    ('ffmpeg', 'ffmpeg', 'Cuts, joins and converts your video and sound.', check_ffmpeg, True, True),
    ('python-packages', 'Python packages', 'Speech-to-text for captions, picking good frames for the cover, and making the music. Stays inside this folder.', check_python_packages, True, False),
    ('node-packages', 'Remotion packages', 'The video editor itself, plus the fonts. Stays inside this folder.', check_node_packages, True, False),
    ('browser', 'Remotion browser', 'A hidden browser Remotion uses to turn each frame into video. Stays inside this folder.', check_browser, True, False),
    ('whisper-model', 'Speech model (Whisper small)', 'Listens to your clips to make word-by-word captions. Runs on your computer: your recordings are not sent anywhere for this.', check_whisper, True, False),
    ('folders', 'Folders', 'Creates profile, raw/_inbox, generated-output and the hidden work folders.', check_folders, False, False),
]


def manual_steps(sid):
    """Steps the user must do themselves (they need a password Claude can't type), in plain words."""
    if sid == 'homebrew':
        return ('Open the Terminal app (press Cmd+Space, type Terminal, press Enter), paste this line, press Enter, and type your '
                'Mac password when asked (nothing shows while you type, that is normal):\n'
                '/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"\n'
                'When it finishes, follow the "Next steps" lines it prints, then close and reopen the Claude app and run /setup again.')
    if OS == 'linux' and sid in ('node', 'ffmpeg'):
        return 'Install it with your package manager (for example: sudo apt install nodejs npm ffmpeg), then run /setup again.'
    return ''


def install_command(sid):
    if sid == 'node':
        return {'mac': ['brew', 'install', 'node'], 'windows': ['winget', 'install', '-e', '--id', 'OpenJS.NodeJS.LTS',
                '--accept-source-agreements', '--accept-package-agreements']}.get(OS)
    if sid == 'ffmpeg':
        return {'mac': ['brew', 'install', 'ffmpeg'], 'windows': ['winget', 'install', '-e', '--id', 'Gyan.FFmpeg',
                '--accept-source-agreements', '--accept-package-agreements']}.get(OS)
    return None


def status():
    steps = []
    for sid, title, why, fn, needs_ok, system in STEPS:
        if sid == 'homebrew' and OS != 'mac':
            continue
        ok, detail = fn()
        if sid == 'homebrew' and ok is False and check_node()[0] and check_ffmpeg()[0]:
            continue  # nothing left that needs Homebrew
        s = {'id': sid, 'title': title, 'why': why, 'ready': ok, 'detail': detail,
             'ask_first': needs_ok, 'installs_on_computer': system}
        if not ok:
            m = manual_steps(sid)
            if m:
                s['user_does_it'] = m
            elif sid in ('node', 'ffmpeg') and OS == 'mac' and not check_homebrew()[0]:
                s['blocked_by'] = 'homebrew'
            elif 'restart' in detail:
                s['user_does_it'] = 'Close and reopen the Claude app, then run /setup again.'
        steps.append(s)
    done = json.load(open(MARKER, encoding='utf-8')) if os.path.exists(MARKER) else None
    return {'setup_done': done, 'os': OS, 'all_ready': all(s['ready'] for s in steps), 'steps': steps}


# ---------- installs ----------

def install_python_packages():
    uv = find_tool('uv')
    if not uv:
        sys.exit('uv is not installed. Run /setup again; it installs uv first.')
    return run([uv, 'sync', '--locked', '--no-dev'], cwd=ROOT).returncode == 0  # exactly the tested versions in uv.lock, without the tools for testing the toolkit


def install_node_packages():
    npm = find_tool('npm')
    if not npm:
        sys.exit('npm (part of Node.js) is not found. Install Node.js first.')
    return run([npm, 'ci', '--omit=dev', '--no-audit', '--no-fund'], cwd=ROOT).returncode == 0  # exactly package-lock.json, without the tools for testing the toolkit


def install_browser():
    # In some sandboxes a Chromium is already there (Playwright); use it instead of downloading.
    r = run([node(), '-e', "try{console.log(require('playwright').chromium.executablePath())}catch(e){}"], capture_output=True)
    p = (r.stdout or '').strip()
    if p and os.path.exists(p):
        os.makedirs(CACHE, exist_ok=True)
        open(CHROME_FILE, 'w', encoding='utf-8').write(p)
        print('using existing Chromium:', p)
        return True
    return run([node(), REMOTION_CLI, 'browser', 'ensure'], cwd=ROOT).returncode == 0


def install_whisper():
    """Download the speech model from its official home (Hugging Face, Systran/faster-whisper-small)."""
    os.makedirs(WHISPER_DIR, exist_ok=True)
    py = os.path.join(ROOT, '.venv', 'Scripts' if IS_WIN else 'bin', 'python.exe' if IS_WIN else 'python')
    if not os.path.exists(py):
        sys.exit('The Python packages are not installed yet. Install them first, then the speech model.')
    code = ('from faster_whisper.utils import download_model; import sys; '
            'download_model("small", output_dir=sys.argv[1])')
    r = run([py, '-c', code, WHISPER_DIR], capture_output=True)
    if r.returncode == 0 and os.path.exists(os.path.join(WHISPER_DIR, 'model.bin')):
        print('speech model ready')
        return True
    last = ((r.stderr or '').strip().splitlines() or ['no details'])[-1]
    print(f'The speech model could not be downloaded from Hugging Face ({last[:160]}).\n'
          'Check the internet connection and try again. On a network that blocks huggingface.co '
          '(some offices, schools and cloud sandboxes), use another network for this one step.')
    return False


def install_folders():
    for f in FOLDERS:
        os.makedirs(os.path.join(ROOT, f), exist_ok=True)
    return True


def install(sid):
    if sid in ('homebrew',) or (OS == 'linux' and sid in ('node', 'ffmpeg')):
        print(manual_steps(sid))
        return False
    cmd = install_command(sid)
    if cmd:
        if OS == 'mac' and not check_homebrew()[0]:
            print('Homebrew is needed first.\n' + manual_steps('homebrew'))
            return False
        tool = find_tool(cmd[0])
        if not tool:
            sys.exit(f'{cmd[0]} was not found on this computer.')
        ok = run([tool] + cmd[1:]).returncode == 0
        if ok and OS == 'windows':
            print('Installed. Close and reopen the Claude app so it can see the new tool, then run /setup again.')
        return ok
    fn = {'python-packages': install_python_packages, 'node-packages': install_node_packages, 'browser': install_browser,
          'whisper-model': install_whisper, 'folders': install_folders}.get(sid)
    if not fn:
        sys.exit(f'unknown step: {sid}')
    return fn()


def finish():
    s = status()
    if not s['all_ready']:
        print(json.dumps({'done': False, 'still_missing': [x['title'] for x in s['steps'] if not x['ready']]}, indent=1))
        sys.exit(1)
    info = {'date': dt.datetime.now().strftime('%Y-%m-%d %H:%M'), 'os': OS, 'machine': platform.machine(),
            'versions': {x['id']: x['detail'] for x in s['steps']}}
    os.makedirs(CACHE, exist_ok=True)
    json.dump(info, open(MARKER, 'w', encoding='utf-8'), indent=1)
    print(json.dumps({'done': True, **info}, indent=1))


def check(quiet=False):
    s = status()
    missing = [x for x in s['steps'] if not x['ready']]
    if quiet:
        print('OK: everything is ready' if not missing else 'MISSING: ' + ', '.join(x['title'] for x in missing) + ' (run /check to fix)')
    else:
        when = s['setup_done']['date'] if s['setup_done'] else 'not finished yet'
        print(f'Setup: {when}')
        for x in s['steps']:
            print(('READY    ' if x['ready'] else 'MISSING  ') + f"{x['title']}: {x['detail']}" + ('' if x['ready'] else f"  ({x['why']})"))
    sys.exit(1 if missing else 0)


if __name__ == '__main__':
    a = sys.argv[1:] or ['status']
    if a[0] == 'status':
        print(json.dumps(status(), ensure_ascii=False, indent=1))
    elif a[0] == 'install' and len(a) == 2:
        sys.exit(0 if install(a[1]) else 1)
    elif a[0] == 'finish':
        finish()
    elif a[0] == 'check':
        check('--quiet' in a)
    else:
        sys.exit(__doc__)
