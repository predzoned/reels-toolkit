"""Check a look's folder, and share a look. Run through app.py:

  uv run python core/scripts/app.py check-look <key> [--shared]   a draft, one of the creator's looks or a shared one
                                                                   (--shared: the toolkit's copy, with the rules for sharing)
  uv run python core/scripts/app.py check-look --all [--draw]     every shared look (--draw: make their preview.jpg again)
  uv run python core/scripts/app.py share-look <key> [--replace]  put one of the creator's looks in the toolkit's folder,
                                                                   ready for a pull request. Nothing leaves the computer.
  check-look --pr <base> <head>                                    on GitHub only: what a pull request may change

What it checks:
- the folder: only the names every look has, and for a shared look all the ones it needs
- look.md: the settings, readable colors, the font
- the parts (layout.ts, captions.tsx ...): what they may use, their types, and what they draw: layouts on many heads, and all
  text measured in a real browser (nothing missing, cut off, on the face or under the platform's buttons)
- preview.jpg of a shared look: it is this look as it is now
A part is code. These checks catch mistakes, not bad intentions: read the parts of a look from someone else before you
run it.
"""
import argparse
import json
import os
import re
import shutil
import sys

from common import NODE_MODULES, PROFILE, ROOT, find_tool, node, remotion, run
import creator_profile
import looks

PREVIEW = 'preview.jpg'
FONT_EXT = ('.ttf', '.otf')
MAX_SIZE = {PREVIEW: 1_500_000, 'font': 3_000_000, 'text': 100_000}
NOT_IN_PARTS = [
    (r'https?://|//[\w-]+\.\w', 'a web address: a part only uses what is in the reel'),
    (r'\burl\(\s*[\'"]?(?!#)', 'url(...): draw it with CSS or SVG instead'),
    (r'\b(fetch|XMLHttpRequest|WebSocket|EventSource|sendBeacon|importScripts|Worker)\b\s*[(.]', 'a connection to the internet'),
    (r'\b(eval|Function|require|import)\s*\(|\bconstructor\b|\b__\w+__\b', 'code that loads or makes other code'),
    (r'\b(window|document|globalThis|self|navigator|localStorage|sessionStorage|indexedDB|process|top|parent)\s*(\.\w|\[|\?\.)', 'the browser or the computer: a part only draws'),
    (r'\bdangerouslySetInnerHTML\b|<(script|iframe|object|embed|foreignObject)\b', 'raw HTML'),
    (r'\bMath\.random\b|\bDate\b\s*[(.]|\bnew Date\b|\bperformance\.', "chance or the clock: every frame has to come out the same each time. Use the frame number, or random('seed') from remotion"),
    (r'\bset(Timeout|Interval)\b|\buse(Effect|LayoutEffect|State)\b|\brequestAnimationFrame\b', 'things that change on their own: work everything out from the frame'),
    (r'@ts-(ignore|nocheck|expect-error)', 'a switched-off type check'),
]


# ---------- the folder and the code ----------
def check_files(look, shared):
    """Only the names every look has; for a shared look, all the ones it needs."""
    folder, out, fonts, licenses = look['folder'], [], [], []
    files = [k['file'] for k in looks.parts(look['useCase']).values()]
    allowed = {'look.md', PREVIEW, *files}
    for d, dirs, files in os.walk(folder):
        for name in dirs + files:
            path = os.path.join(d, name)
            rel = os.path.relpath(path, folder).replace(os.sep, '/')
            if os.path.islink(path):
                out.append(f'{rel} is a link to another file: put the file itself there')
            elif name in dirs:
                if rel != 'fonts':
                    out.append(f"{rel}/ doesn't belong in a look: the only folder it can have is fonts")
            elif name in ('.DS_Store', 'Thumbs.db', 'desktop.ini'):
                continue
            else:
                ext = os.path.splitext(name)[1].lower()
                font, text = rel.startswith('fonts/') and ext in FONT_EXT, rel.startswith('fonts/') and ext in ('.txt', '.md')
                if rel not in allowed and not font and not text:
                    out.append(f"{rel} doesn't belong in a look. A look has: look.md, {PREVIEW}, {', '.join(files)}, and fonts/ with font files and their license")
                    continue
                fonts += [path] if font else []
                licenses += [path] if text else []
                most = MAX_SIZE.get(rel, MAX_SIZE['font' if font else 'text'])
                if os.path.getsize(path) > most:
                    out.append(f'{rel} is too big ({os.path.getsize(path) / 1e6:.1f} MB, at most {most / 1e6:.1f})')
    if not shared:
        return out
    if not os.path.exists(os.path.join(folder, PREVIEW)):
        out.append(f'there is no {PREVIEW}: `share-look` makes it')
    if not look['author']:
        out.append("look.md has no 'author': the name or GitHub name to show next to the look")
    if not look['feel']:
        out.append('look.md has no note under the settings: one to three lines on how the look should feel')
    if fonts:
        used = set(look['files'].values())
        out += [f'fonts/{os.path.basename(f)} is not used by this look: leave it out' for f in fonts if f not in used and not _same_font_used(f, used)]
        if not licenses:
            out.append('fonts/ has no license: add the text file that came with the font (often OFL.txt)')
        for f in fonts:
            if looks.own_fonts.FontFile(f).no_embedding:
                out.append(f'fonts/{os.path.basename(f)} is marked by its maker as not for embedding, so it can\'t be shared here')
        for f in licenses:
            with open(f, encoding='utf-8', errors='replace') as t:
                if re.search(r'personal use only|not for commercial|non-?commercial', t.read(), re.I):
                    out.append(f"fonts/{os.path.basename(f)} says the font is not for commercial use, so it can't be shared here")
    return out


def _same_font_used(path, used):
    """Another weight of a font the look uses (its Regular next to its Bold)."""
    family = looks.own_fonts.FontFile(path).family
    return any(os.path.dirname(u) == os.path.dirname(path) and looks.own_fonts.FontFile(u).family == family for u in used if u.endswith(FONT_EXT))


def check_code(look):
    """What the look's own parts may use."""
    out = []
    kinds = looks.parts(look['useCase'])
    for part, file in looks.own_parts(look):
        with open(os.path.join(look['folder'], file), encoding='utf-8-sig') as f:
            text = f.read()
        export, allowed = kinds[part]['export'], kinds[part]['imports']
        if not re.search(rf'^export const {export}\b', text, re.M):
            out.append(f'{file} has to `export const {export}` (what it has to be: core/remotion/src/parts.tsx)')
        for name in re.findall(r'''(?:\bfrom|\bimport)\s*['"]([^'"]+)['"]''', text):
            if name not in allowed:
                out.append(f"{file} uses '{name}'. It may use: {', '.join(sorted(allowed))}")
        for pattern, why in NOT_IN_PARTS:
            m = re.search(pattern, text)
            if m:
                out.append(f"{file} line {text.count(chr(10), 0, m.start()) + 1} uses {why}")
    return out


def code_notes(look):
    """Things that work, but make a part harder to mix with other looks."""
    out = []
    for _, file in looks.own_parts(look):
        with open(os.path.join(look['folder'], file), encoding='utf-8-sig') as f:
            fixed = sorted({c.upper() for c in re.findall(r"""['"` ](#[0-9A-Fa-f]{6})\b""", f.read())} - {'#FFFFFF', '#000000'})
        if fixed:
            out.append(f"{file} has fixed colors ({', '.join(fixed[:5])}): with another look's colors they may clash. Use C from lib where you can")
    return out


# ---------- what it draws ----------
def check_drawing(look, shared, draw=False, preview=True):
    """Types, the layout on many heads, all text measured in the browser, and the preview picture."""
    import look_preview  # only here: it needs the picture packages
    app = os.path.join(looks.DRAFTS, 'app')
    look_preview.build(app, look['useCase'], sample=True)
    looks.put_in(look, app)
    r = run([node(), os.path.join(NODE_MODULES, 'typescript', 'bin', 'tsc'), '--noEmit', '-p', '.'], cwd=app, capture_output=True)
    if r.returncode:
        return ['the code has mistakes:\n  ' + '\n  '.join((r.stdout or r.stderr).strip().splitlines()[:12])]
    out = []
    test = os.path.join(looks.USE_CASES, look['useCase'], 'look-preview', 'check-layout.mjs')
    if os.path.exists(test):
        shutil.copyfile(test, os.path.join(app, 'check-layout.mjs'))
        r = run([node(), 'check-layout.mjs'], cwd=app, capture_output=True)
        out += json.loads(r.stdout) if r.returncode == 0 else ["the layout stops with a mistake:\n  " + '\n  '.join(r.stderr.strip().splitlines()[:8])]
    shot = os.path.join(looks.DRAFTS, 'pictures', '_check.jpg')
    os.makedirs(os.path.dirname(shot), exist_ok=True)
    r = remotion(['still', 'src/index.ts', 'Check', shot, '--image-format=jpeg', '--log=error'], cwd=app, capture_output=True)
    if r.returncode:
        said = r.stdout + r.stderr
        m = re.search(r'LOOK-PROBLEMS(\[.*?\])END-PROBLEMS', said, re.S)
        out += json.loads(m[1]) if m else ['drawing it stops with a mistake:\n  ' + '\n  '.join(said.strip().splitlines()[:12])]
    if out or not shared or not preview:
        return out
    saved = os.path.join(look['folder'], PREVIEW)
    fresh = saved if draw else os.path.join(looks.DRAFTS, 'pictures', '_fresh.jpg')
    look_preview.draw(look, app, fresh)
    if not draw and os.path.exists(saved) and not same_picture(saved, fresh):
        out.append(f'{PREVIEW} is not this look as it is now: make it again with `share-look {look["key"]} --replace`, or for a look '
                   f'that came with the toolkit `check-look {look["key"]} --shared --draw`')
    return out


def same_picture(a, b):
    """Two previews of the same look: equal apart from the tiny differences between computers."""
    import numpy as np
    from PIL import Image
    try:
        x, y = (Image.open(p).convert('RGB') for p in (a, b))
        if x.size != y.size:
            return False
        small = (x.width // 8, x.height // 8)
        d = np.abs(np.asarray(x.resize(small, Image.BOX), float) - np.asarray(y.resize(small, Image.BOX), float))
    except OSError:
        return False
    return d.mean() < 1.0 and (d.max(axis=2) > 40).mean() < 0.002


def personal(look):
    """Names from the creator's profile that are in the look's text (the author line is theirs to choose)."""
    if not os.path.exists(PROFILE):
        return []
    try:
        settings = creator_profile.parse()[0]
    except ValueError:
        return []
    own = [settings.get('name', ''), settings.get('byline', ''), *settings.get('hashtags', '').split()]
    out = []
    for file in ['look.md'] + [f for _, f in looks.own_parts(look)]:
        with open(os.path.join(look['folder'], file), encoding='utf-8-sig') as f:
            text = re.sub(r'(?mi)^author:.*$', '', f.read()).lower()
        out += [f"{file} has '{w}' from your profile in it: take it out, the look is for everyone" for w in own if len(w) > 3 and w.lower() in text]
    return out


def check(look, shared=False, draw=False, preview=True):
    """Everything that has to be fixed, quick checks first. Code that isn't allowed is never run."""
    if draw:  # the picture is about to be made
        problems = [p for p in check_files(look, shared) if not p.startswith(f'there is no {PREVIEW}')]
    else:
        problems = check_files(look, shared)
    problems += check_code(look)
    return problems or check_drawing(look, shared, draw, preview)


# ---------- commands ----------
def report(look, shared=False, draw=False, preview=True):
    """Check one look and say how it went. True when it is right."""
    mine = [f for _, f in looks.own_parts(look)]
    print(f"{look['name']} ({looks.short(look['folder'])}): " + (f"its own {', '.join(mine)}" if mine else 'settings only'), flush=True)
    problems = check(look, shared, draw, preview)
    for p in problems:
        print('FIX: ' + p)
    for n in look['notes'] + code_notes(look):
        print('note: ' + n)
    if not problems:
        print('OK')
    return not problems


def load(key, **how):
    try:
        return looks.load(key, **how)
    except ValueError as e:
        print('FIX:', e)
        return None


def check_main(args):
    ap = argparse.ArgumentParser(prog='app.py check-look', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('keys', nargs='*', metavar='key'); ap.add_argument('--shared', action='store_true'); ap.add_argument('--all', action='store_true')
    ap.add_argument('--draw', action='store_true'); ap.add_argument('--skip-preview', action='store_true', help=argparse.SUPPRESS); ap.add_argument('--pr', nargs=2, metavar=('BASE', 'HEAD'))
    a = ap.parse_args(args)
    if a.pr:
        sys.exit(pull_request(*a.pr))
    if not a.keys and not a.all:
        sys.exit('give a look, like: check-look warm-studio')
    shared = a.shared or a.all or a.draw
    ok = True
    for k in looks.keys(shared=True) if a.all else a.keys:
        look = load(k, shared=True) if shared else load(k, draft=True)
        ok = bool(look) and report(look, shared, a.draw, not a.skip_preview) and ok
    sys.exit(0 if ok else 1)


def share_main(args):
    ap = argparse.ArgumentParser(prog='app.py share-look', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('key'); ap.add_argument('--replace', action='store_true', help='the look is already shared: put the new version in its place')
    a = ap.parse_args(args)
    if not looks.is_own(a.key):
        sys.exit(f'FIX: there is no look called {a.key} in profile/looks. Save it first (save-look {a.key}).')
    mine = load(a.key)
    if not mine:
        sys.exit(1)
    dest = looks.shared_folder(mine['useCase'], a.key)
    taken = looks.find(a.key, shared=True)
    if taken and (taken != dest or not a.replace):
        sys.exit(f'FIX: there is already a shared look called {a.key} ({looks.short(taken)}). If it is yours and this is a new version, add --replace. '
                 'Otherwise give yours another name.')
    # build it next to the drafts first: the toolkit's folder only gets a look that is right
    stage = os.path.join(looks.DRAFTS, 'share', a.key)
    shutil.rmtree(stage, ignore_errors=True)
    shutil.copytree(mine['folder'], stage, ignore=shutil.ignore_patterns('.DS_Store', 'Thumbs.db', 'desktop.ini', PREVIEW))
    take_parts(mine, stage)
    take_fonts(mine, stage)
    try:
        look = looks.load(a.key, shared=True, folder=stage)
    except ValueError as e:
        print('FIX:', e)
        print('A shared look can only use what everyone has: the toolkit\'s looks, parts and fonts, and what is in its own folder.')
        sys.exit(1)
    hints = personal(look)
    for p in hints:
        print('FIX: ' + p)
    if not report(look, shared=True, draw=True) or hints:
        print(f'Fix these in {looks.short(mine["folder"])}, then run this again. Nothing was shared.')
        sys.exit(1)
    shutil.rmtree(dest, ignore_errors=True)
    shutil.copytree(stage, dest)
    print(f"ready to share: {looks.short(dest)}. Look at {looks.short(os.path.join(dest, PREVIEW))}; nothing has left this computer yet.")


def take_parts(look, stage):
    """A part from another look of the creator goes along in the folder, so the shared look works without that one."""
    kinds = looks.parts(look['useCase'])
    for part, path in look['partFiles'].items():
        file = os.path.join(stage, kinds[part]['file'])
        if not os.path.exists(file) and path.startswith(looks.OWN + os.sep):
            shutil.copyfile(path, file)
            md = os.path.join(stage, 'look.md')
            with open(md, encoding='utf-8-sig') as f:
                text = f.read()
            with open(md, 'w', encoding='utf-8') as f:
                f.write(re.sub(rf'(?mi)^[ \t]*{part}[ \t]*:.*\n', '', text, count=1))
            print(f"{kinds[part]['file']} comes along from your look {look['parts'][part]}")


def take_fonts(look, stage):
    """Put the creator's own fonts that the look uses in its fonts folder, with the license when it is clear which one it is."""
    for path in look['files'].values():
        d = os.path.dirname(path)
        if not os.path.abspath(path).startswith(os.path.abspath(looks.own_fonts.FOLDER) + os.sep):
            continue
        os.makedirs(os.path.join(stage, 'fonts'), exist_ok=True)
        shutil.copyfile(path, os.path.join(stage, 'fonts', os.path.basename(path)))
        if len(looks.own_fonts.find(d)[0]) == 1:
            for f in os.listdir(d):
                if f.lower().endswith('.txt'):
                    shutil.copyfile(os.path.join(d, f), os.path.join(stage, 'fonts', f))


# ---------- on GitHub ----------
def pull_request(base, head):
    """A pull request with a new look changes that look's folder and nothing else. This runs with the toolkit's own code
    (base): only the look is taken from the pull request. A pull request that changes the toolkit is checked with its own code.
    A new use case is such a change, and brings its first looks with it."""
    if os.environ.get('GITHUB_ACTIONS') != 'true':
        print('--pr is for GitHub: it switches files to the pull request. Here, use check-look <key> --shared.')
        return 1

    def git(*args):
        r = run(['git', *args], cwd=ROOT, capture_output=True)
        if r.returncode:
            sys.exit(r.stderr)
        return r.stdout
    if not all(re.fullmatch(r'[0-9a-f]{40}', x) for x in (base, head)):
        sys.exit('give two full commit ids')
    files = [f for f in git('diff', '--no-renames', '--name-only', '-z', f'{base}...{head}').split('\0') if f]
    place = re.compile(r'(use-cases/[^/]+/looks/(?!tests/)([^/]+))/.+', re.S)  # looks/tests/ holds the toolkit's tests
    touched = {m[1]: m[2] for m in map(place.fullmatch, files) if m}
    other = [f for f in files if not place.fullmatch(f)]
    has = lambda commit, path: bool(git('ls-tree', commit, '--', path).strip())  # noqa: E731
    kinds = {d: f"{d.split('/looks/')[0]}/use-case.json" for d in touched}
    new_kind = {d for d, f in kinds.items() if has(head, f) and not has(base, f)}
    new = [d for d in touched if d not in new_kind and not has(base, f'{d}/look.md')]
    if new and (len(touched) > 1 or other):
        print('FIX: a pull request with a new look can only have that look\'s own folder in it.')
        print(f'- the new look: {new[0]}/')
        for f in (other + [d + '/' for d in touched if d != new[0]])[:20]:
            print(f'- take out: {f}')
        print('A new layout, caption style, cover, end card or kind of graphics goes in the look\'s folder too: core/references/look-parts.md.')
        return 1
    links = [line for line in git('ls-tree', '-r', head, '--', *(touched or ['use-cases'])).splitlines() if line.startswith(('120000', '160000'))]
    if links:
        print('FIX: links to other files or repositories are not allowed:\n' + '\n'.join(links))
        return 1
    app = [sys.executable, os.path.join(ROOT, 'core', 'scripts', 'app.py'), 'check-look']
    if other:
        print('This changes the toolkit itself, so every shared look is checked with the new code.', flush=True)
        git('checkout', '--detach', head)
        if 'package-lock.json' in other and run([find_tool('npm') or 'npm', 'ci', '--ignore-scripts', '--no-audit', '--no-fund'], cwd=ROOT).returncode:
            return 1
        return run(app + ['--all'], cwd=ROOT).returncode
    for d in touched:
        git('restore', f'--source={head}', '--staged', '--worktree', '--', d)
    here = [k for d, k in touched.items() if os.path.exists(os.path.join(ROOT, d, 'look.md'))]
    changed = {os.path.join(ROOT, d) for d in touched}
    others, users, broken = [k for k in looks.keys(shared=True) if k not in here], [], []
    for k in others:
        look = load(k, shared=True)  # None, with what to fix, when it used a look that is gone
        if not look:
            broken.append(k)
        elif changed & set(look['uses']):
            users.append(k)
    if users:
        # they change with this pull request, but their preview is theirs to make again: the owner does that after merging
        print(f"These looks use a part or the settings of a look that changes here, so they are checked too: {', '.join(users)}", flush=True)
    results = [run(app + ['--shared', *here], cwd=ROOT).returncode if here else 0,
               run(app + ['--shared', '--skip-preview', *users], cwd=ROOT).returncode if users else 0]
    return int(bool(broken) or any(results))
