"""Looks: how a reel looks, one folder per look, each made for one use case.

- use-cases/<use case>/looks/<key>/    the toolkit's looks: the built-in ones and the ones people shared
- profile/looks/<key>/                 the creator's own looks (never committed)
- .work/_looks/<key>/                  drafts, while a look is being designed (only the checks and pictures read them)

A folder always has the same names in it, wherever it is, so sharing a look is copying its folder:
  look.md        the settings on top, like in the profile, and a note below on how it should feel       always
  preview.jpg    the look as a picture, made by `share-look`                                            shared looks
  layout.ts, captions.tsx, cover.tsx, end-card.tsx, graphics.tsx    the parts it draws in its own way   only what is new
  fonts/         font files with their license                                                          only its own font
A part that isn't in the folder comes from the setting by that name (a part in use-cases/<use case>/parts, or the key of
a look that has one), else from the look it is based on.

A look only needs a name, its use case and what it changes: everything else comes from `based_on` (when it says nothing:
the use case's default look, or its default dark look for a dark background). Colors the file leaves out follow its
background and are kept readable; a color the file names itself is never changed, but one that can't be read is reported
with the closest color that works. All settings: core/references/looks.md. The parts: core/references/look-parts.md.

prepare_reel.py writes the finished look to app/src/look.json and its parts to app/src/look/ (parts.tsx).
Commands: `creator_profile.py looks`, `look <key>`, `edit-look <key>` and `save-look <key>`; with pictures:
`app.py look <key>`, `check-look <key>` and `share-look <key>`.
"""
import os
import re
import shutil

from common import NODE_MODULES, ROOT, WORK, load_json, read_settings, save_json
import own_fonts

USE_CASES = os.path.join(ROOT, 'use-cases')
OWN = os.path.join(ROOT, 'profile', 'looks')
DRAFTS = os.path.join(WORK, '_looks')
KEY = r'[a-z0-9]+(-[a-z0-9]+)*'
RESERVED = ('app', 'pictures', 'study', 'previous', 'share', 'auto', 'default', 'none')  # folder names in .work/_looks, and words that mean something in a setting
# The parts core's video code draws with (parts.tsx). A use case adds its own in use-case.json ("parts"), in the same shape.
# part (the setting's name) -> its file in a look's folder and in the reel's src/look, what it exports, what it may import.
# layered: a look brings only some of it, and the rest comes from the looks it is based on, down to the use case's default look.
_DRAWS = ['react', 'remotion', '../lib', '../parts', '../ui', '../Icons']
CORE_PARTS = {
    'captions': {'file': 'captions.tsx', 'export': 'captions', 'imports': _DRAWS + ['../caption-kit']},
    'cover': {'file': 'cover.tsx', 'export': 'cover', 'imports': _DRAWS + ['../cover-kit', '../choices']},
    'end_card': {'file': 'end-card.tsx', 'export': 'endCard', 'imports': _DRAWS + ['../cover-kit', '../choices']},
    'graphics': {'file': 'graphics.tsx', 'export': 'graphics', 'imports': ['react', 'remotion', '../lib', '../parts', '../base-graphics'], 'layered': True},
}

# setting -> its name in the video code's palette (`C`)
COLORS = {'background': 'bg', 'panel': 'panel', 'card': 'card', 'text': 'text', 'text_on_video': 'white', 'accent': 'yellow', 'label': 'label',
          'muted': 'muted', 'line': 'line', 'blue': 'front', 'orange': 'back', 'green': 'db', 'purple': 'ai', 'red': 'red'}
CONCEPTS = ('blue', 'orange', 'green', 'purple', 'red')
# name -> (@fontsource package, its weights, how wide its letters run next to Inter)
FONTS = {'Inter': ('inter', (500, 600, 700, 800), 1.0),
         'Montserrat': ('montserrat', (500, 600, 700, 800), 1.1),
         'Space Grotesk': ('space-grotesk', (500, 600, 700), 1.0),
         'Source Serif': ('source-serif-4', (500, 600, 700, 800), 1.05),
         'Courier Prime': ('courier-prime', (400, 700), 1.0)}
CHOICES = {'corners': ('round', 'soft', 'sharp'), 'motion': ('calm', 'lively'),
           'caption_size': ('small', 'medium', 'large'), 'caption_case': ('sentence', 'upper')}
TEXT_CONTRAST = 4.5   # text on panels and cards
LARGE_CONTRAST = 3.0  # labels, notes and concept colors: always drawn large


# ---------- finding looks ----------
def use_cases():
    """The use cases that have looks."""
    return sorted(d for d in os.listdir(USE_CASES) if os.path.exists(os.path.join(USE_CASES, d, 'use-case.json')))


def info(use_case):
    """use-case.json: its default looks, its own parts, the names of parts that belong to a look, and old look names."""
    return load_json(os.path.join(USE_CASES, use_case, 'use-case.json'))


def the_use_case(name=None):
    """The use case by that name, or the only one there is. ValueError when it isn't clear which one."""
    if name in use_cases() or (name is None and len(use_cases()) == 1):
        return name or use_cases()[0]
    raise ValueError(f"say which kind of reel: {', '.join(use_cases())}" + (f" (there is no '{name}')" if name else ''))


def default_look(use_case):
    return info(use_case)['default_look']


def parts(use_case):
    """Every part a look of this use case can have: the use case's own first, then core's. `shares` in use-case.json
    names the use case's files that all of its looks' parts may import (what an ad is about, for example)."""
    about = info(use_case)
    shares = about.get('shares', [])
    return {p: {**kind, 'imports': kind['imports'] + shares} for p, kind in {**about.get('parts', {}), **CORE_PARTS}.items()}


def shared_folder(use_case, key):
    return os.path.join(USE_CASES, use_case, 'looks', key)


def _names(d):
    return sorted(f for f in os.listdir(d) if os.path.exists(os.path.join(d, f, 'look.md'))) if os.path.isdir(d) else []


def keys(shared=False):
    """Every look there is: the toolkit's first, then the creator's (shared=True: without the creator's)."""
    out = [k for uc in use_cases() for k in _names(os.path.join(USE_CASES, uc, 'looks'))]
    return out + ([] if shared else [k for k in _names(OWN) if k not in out])


def find(key, shared=False):
    """A look's folder, or None. The creator's own look comes before a shared one with the same name."""
    places = ([] if shared else [os.path.join(OWN, key)]) + [shared_folder(uc, key) for uc in use_cases()]
    return next((d for d in places if os.path.exists(os.path.join(d, 'look.md'))), None)


def current(key):
    """The look for a key, mapping a removed look to the one that replaced it (unless the creator has their own by that name)."""
    if find(key):
        return key
    return next((uc_info['renamed_looks'][key] for uc_info in map(info, use_cases()) if key in uc_info.get('renamed_looks', {})), key)


def draft(key):
    return os.path.join(DRAFTS, key)


def is_own(key):
    return os.path.exists(os.path.join(OWN, key, 'look.md'))


def short(path):
    """A path as people read it: from the toolkit's folder, with forward slashes."""
    return os.path.relpath(path, ROOT).replace(os.sep, '/')


# ---------- parts ----------
def part_names(part, use_case, shared=False):
    """Every name a part's setting can have: {name: file}. The use case's own parts first, then the looks that have one."""
    file = parts(use_case)[part]['file']
    out = {name: os.path.join(shared_folder(use_case, look), file) for name, look in info(use_case).get('part_names', {}).get(part, {}).items()}
    d = os.path.join(USE_CASES, use_case, 'parts', file.split('.')[0])
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.endswith(('.ts', '.tsx')):
            out[f.split('.')[0]] = os.path.join(d, f)
    for k in keys(shared):
        folder = find(k, shared)
        if os.path.exists(os.path.join(folder, file)) and _use_case(folder) == use_case:
            out[k] = os.path.join(folder, file)
    return out


def _loose_parts(use_case):
    """The names of the use case's own parts (karaoke, corner ...): a look can't have one of these names."""
    named = {n for names in info(use_case).get('part_names', {}).values() for n in names}
    return named | {f.split('.')[0] for _, _, files in os.walk(os.path.join(USE_CASES, use_case, 'parts')) for f in files}


def _use_case(folder):
    try:
        return read_settings(os.path.join(folder, 'look.md'))[0].get('use_case', '')
    except (OSError, ValueError):
        return ''


# ---------- colors ----------
def _rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def mix(a, b, t):
    return '#' + ''.join(f'{round(x + (y - x) * t):02X}' for x, y in zip(_rgb(a), _rgb(b)))


def light(h):
    """Same rule as isLight in lib.ts: dark text goes on a light color."""
    r, g, b = (v / 255 for v in _rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.55


def contrast(a, b):
    """How well two colors read on each other, from 1 (not at all) to 21 (black on white). The WCAG formula."""
    def lum(h):
        r, g, b = (v / 255 / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in _rgb(h))
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def reads(color, surfaces, least):
    return all(contrast(color, s) >= least for s in surfaces)


def readable(color, surfaces, least):
    """The closest color that reads on the surfaces: lighter on dark ones, darker on light ones."""
    end = '#000000' if light(surfaces[0]) else '#FFFFFF'
    return next((c for c in (mix(color, end, i / 50) for i in range(51)) if reads(c, surfaces, least)), end)


def _colors(own, base, problems):
    """The full set of colors: the file's own, the rest from the look it is based on, made to fit the background."""
    c = {**base, **own}
    bg = c['background']
    if 'background' in own and base:
        dark = not light(bg)
        if 'text' not in own and (not reads(c['text'], [bg], TEXT_CONTRAST) or light(c['text']) != dark):
            c['text'] = '#FFFFFF' if dark else '#211E1B'
        for k, v in (('panel', mix(bg, '#FFFFFF', 0.04 if dark else 0.3)), ('card', mix(bg, '#FFFFFF', 0.09 if dark else 0.6)),
                     ('line', mix(bg, c['text'], 0.12)), ('muted', mix(c['text'], bg, 0.4))):
            c[k] = own.get(k, v)
    if 'accent' in own and 'label' not in own and base and base['label'] == base['accent']:
        c['label'] = own['accent']
    surfaces = [bg, c['panel'], c['card']]
    if light(c['text']) == light(bg):
        problems.append(f"'text' {c['text']} and 'background' {bg} are too close: use dark text on a light background, or light text on a dark one")
        return c
    for k in ('panel', 'card'):
        if light(c[k]) != light(bg) and k not in own:
            problems.append(f"'background' {bg} is halfway between light and dark: make it clearly lighter or darker")
            return c
        if light(c[k]) != light(bg):
            problems.append(f"'{k}' {c[k]} must be {'light' if light(bg) else 'dark'}, like the background")
    if problems:
        return c
    # on dark panels a key word is drawn in the accent; on light ones the accent is a highlighter behind dark text
    check = [('text', TEXT_CONTRAST)] + [(k, LARGE_CONTRAST) for k in ('muted', 'label') + CONCEPTS + (() if light(bg) else ('accent',))]
    for k, least in check:
        if reads(c[k], surfaces, least):
            continue
        better = readable(c[k], surfaces, least)
        if k in own:
            problems.append(f"'{k}' {c[k]} is hard to read on this background. The closest color that works: {better}")
        else:
            c[k] = better
    # text over the video also sits on the tags: the text color of a light look, the cards of a dark one
    if not reads(c['text_on_video'], ['#241F19', c['text'] if light(bg) else c['card']], TEXT_CONTRAST):
        problems.append(f"'text_on_video' {c['text_on_video']} must be white or close to it, so it reads over the video")
    return c


# ---------- reading a look ----------
def _load(key, seen=(), folder=None, shared=False):
    """One look with everything it inherits: (settings, colors, parts {part: (name, [files])}, font folders, problems). A part
    has one file, or for a layered part its layers, the lowest first.
    folder: read it from there (a draft, or a look that is being shared). shared: without anything of the creator's own."""
    def stop(*problems):
        return {}, {}, {}, [], list(problems)
    if not re.fullmatch(KEY, key):
        return stop(f"'{key}' can't be a look's folder name: use small letters, numbers and dashes, like warm-studio")
    if key in RESERVED:
        return stop(f"'{key}' can't be a look's name: choose another one")
    if key in seen:
        return stop('based_on goes in a circle: ' + ' -> '.join(seen + (key,)))
    folder = folder or find(key, shared)
    if not folder:
        return stop(f"there is no look called '{key}'. The looks: {', '.join(keys(shared))}")
    try:
        own, note, problems = read_settings(os.path.join(folder, 'look.md'))
    except (OSError, ValueError) as e:
        return stop('look.md: ' + str(e) if isinstance(e, ValueError) else 'there is no look.md in its folder')
    use_case = own.get('use_case', '')
    if use_case not in use_cases():
        return stop(f"'use_case' says which kind of reel the look is for. It must be one of: {', '.join(use_cases())}" + (f" (it is '{use_case}')" if use_case else ''))
    about = info(use_case)
    kinds = parts(use_case)
    if key in _loose_parts(use_case):
        return stop(f"'{key}' is already the name of a layout or caption style: choose another name for the look")
    if os.path.dirname(folder).startswith(USE_CASES) and folder != shared_folder(use_case, key):
        return stop(f"it is in the folder of another use case: 'use_case' is {use_case}")
    default, dark = about['default_look'], about.get('default_dark_look', about['default_look'])
    if key in (default, dark) and folder != shared_folder(use_case, key):
        return stop("it has the same name as one of the toolkit's own looks: rename its folder")
    parent = own.pop('based_on', '')
    if not parent and key != default:
        bg = own.get('background', '')
        parent = dark if key != dark and re.fullmatch(r'#[0-9A-Fa-f]{6}', bg) and not light(bg) else default
    base, base_colors, mine, fonts = {}, {}, {}, []
    if parent:
        base, base_colors, mine, fonts, up = _load(parent if shared else current(parent), seen + (key,), shared=shared)
        if up:
            return stop(*(p if p.startswith('based_on goes') else f'based_on {parent}: {p}' for p in up))
        if base['use_case'] != use_case:
            return stop(f"based_on {parent}: that look is for {base['use_case']}, and this one is for {use_case}")
    if not own.get('name'):
        problems.append("'name' is empty or missing")
    own = {k: v for k, v in own.items() if v and v != 'auto'}  # empty or auto = from the look it is based on
    fonts = [d for d in [os.path.join(folder, 'fonts')] if os.path.isdir(d)] + fonts
    for k, v in own.items():
        if k in CHOICES:
            hit = next((o for o in CHOICES[k] if o.lower() == v.lower()), None)
            if hit is None:
                problems.append(f"'{k}' must be one of: {', '.join(CHOICES[k])} (it is '{v}')")
            own[k] = hit or v
        elif k in kinds:
            names, file = part_names(k, use_case, shared), kinds[k]['file']
            if os.path.exists(os.path.join(folder, file)):
                if v != key:
                    problems.append(f"'{k}' is '{v}', but the folder has its own {file}: remove that line, or the file")
            elif v in names:
                lowest = [os.path.join(shared_folder(use_case, default), file)] if kinds[k].get('layered') else []
                mine = {**mine, k: (v, list(dict.fromkeys(lowest + [names[v]])))}
            else:
                problems.append(f"'{k}' must be one of: {', '.join(names)} (it is '{v}'). For a new one, put {file} in the look's folder")
        elif k in COLORS:
            if not re.fullmatch(r'#[0-9A-Fa-f]{6}', v) and not (k == 'line' and re.fullmatch(r'rgba\(\d+, ?\d+, ?\d+, ?[\d.]+\)', v)):
                problems.append(f"'{k}' must look like #FFD43B (it is '{v}')")
        elif k in ('heading_font', 'body_font'):
            try:
                own[k] = _font(v, fonts, shared)['name']
            except ValueError as e:
                problems.append(f"'{k}': {e}")
        elif k not in ('name', 'use_case', 'author', 'inspired_by'):
            problems.append(f"'{k}' is not a look setting. The settings: name, use_case, based_on, author, inspired_by, "
                            f"{', '.join([*COLORS, 'heading_font', 'body_font', *kinds, *CHOICES])}")
    for part, kind in kinds.items():
        path = os.path.join(folder, kind['file'])
        if os.path.exists(path):
            below = mine[part][1] if kind.get('layered') and part in mine else []
            mine = {**mine, part: (key, below + [path])}
        elif part not in mine:
            problems.append(f"there is no {kind['file']}: the default look of a use case needs all of its parts ({', '.join(k['file'] for k in kinds.values())})")
    if problems:
        return stop(*problems)
    colors = _colors({k: v for k, v in own.items() if k in COLORS}, base_colors, problems)
    base = {k: v for k, v in base.items() if k not in ('author', 'inspired_by')}
    chain = [folder] + base.get('chain', [])  # this look, then the ones it is based on
    return {**base, **own, 'note': note.strip(), 'chain': chain}, colors, mine, fonts, problems


def _font(name, folders=(), shared=False):
    """One font: the toolkit's, one from a look's own fonts folder (folders), or the creator's (profile/fonts). The same
    shape as own_fonts.load, plus `css`, the list of fonts the video code asks for, with Inter last for symbols the font
    doesn't have. ValueError when there is none."""
    title = next((n for n in FONTS if own_fonts.simple(n) == own_fonts.simple(name)), None)
    if title:
        pkg, weights, width = FONTS[title]
        family = title.replace(' ', '')
        faces = [[family, f'{pkg}-latin-{w}-normal.woff2', str(w), 'normal'] for w in weights] + \
                [[family + 'Ext', f'{pkg}-latin-ext-{w}-normal.woff2', str(w), 'normal'] for w in weights if w >= 700]
        font = {'name': title, 'faces': faces, 'files': {f[1]: _packaged(f[1]) for f in faces}, 'width': width, 'notes': []}
        css = f"'{family}', '{family}Ext', "
    else:
        places = [*folders, *([] if shared else [own_fonts.FOLDER])]
        font = next((f for f in (own_fonts.load(name, d) for d in places) if f), None)
        if font is None:
            found = [own_fonts.find(d) for d in places]
            mine = [files[0].family for fonts, _ in found for files in fonts.values()]
            raise ValueError(f"there is no font called '{name}'. The fonts: {', '.join([*FONTS, *dict.fromkeys(mine)])}. To use another one, put its .ttf or .otf "
                             f"file in {'the fonts folder of the look' if shared else 'profile/fonts'}" + ''.join(f'. {p}' for _, problems in found for p in problems))
        css = f"'{font['family']}', "
    return {**font, 'css': css + ('' if title == 'Inter' else "'Inter', 'InterExt', ") + "'DejaVu Sans', sans-serif"}


def _packaged(file):
    """Full path of a font file that came with the toolkit's packages."""
    return os.path.join(NODE_MODULES, '@fontsource', re.match(r'(.+?)-latin', file)[1], 'files', file)


def load(key, draft=False, shared=False, folder=None):
    """The finished look: what the video code reads (look.json; its shape is `Look` in looks.ts), and what the scripts need.
    draft=True reads the draft by that name when there is one. shared=True reads the toolkit's look by that name as everyone
    gets it, without anything from profile/ (folder: read it from there, while it is being shared). ValueError with everything to fix when it isn't right."""
    folder = folder or os.path.join(DRAFTS, key) if folder or draft and os.path.exists(os.path.join(DRAFTS, key, 'look.md')) else None
    key = key if folder or shared else current(key)
    s, colors, parts, fonts, problems = _load(key, folder=folder, shared=shared)
    folder = folder or find(key, shared)
    if problems:
        raise ValueError(f'the look in {short(folder)} needs fixing:\n- ' + '\n- '.join(problems) if folder else problems[0])
    c = {COLORS[k]: v for k, v in colors.items()}
    # ink: dark text, whatever the look. It also goes on chips and number dots filled with the accent or a concept
    # color, so a background that is only fairly dark gets a darker ink than itself.
    filled = [v for v in [c['yellow']] + [c[COLORS[k]] for k in CONCEPTS] if light(v)]
    ink = c['text'] if light(c['bg']) else c['bg']
    c['ink'] = readable(ink, filled, TEXT_CONTRAST) if filled else ink
    c['hl'] = c['yellow']
    c['onAccent'] = c['ink'] if light(c['yellow']) else '#FFFFFF'
    try:
        heading, body, inter = _font(s['heading_font'], fonts, shared), _font(s['body_font'], fonts, shared), _font('Inter')
    except ValueError as e:  # a font file that was there when the look it is based on was made
        raise ValueError(f'the look {key} needs fixing:\n- {e}') from None
    hand = ['Hand', 'caveat-latin-700-normal.woff2', '700', 'normal']
    faces = []
    for face in inter['faces'] + heading['faces'] + body['faces'] + [hand]:
        if face not in faces:
            faces.append(face)
    return {'key': key, 'name': s['name'], 'colors': c,
            'fonts': {'main': heading['css'], 'label': body['css'], 'note': body['css'], 'hand': "'Hand', 'Inter', sans-serif"},
            'letterWidth': heading['width'], 'faces': faces, 'corners': s['corners'], 'motion': s['motion'],
            'captionSize': s['caption_size'], 'captionCase': s['caption_case'], 'parts': {p: name for p, (name, _) in parts.items()},
            # for the scripts, not for the video code:
            'folder': folder, 'useCase': s['use_case'], 'author': s.get('author', ''), 'inspiredBy': s.get('inspired_by', ''), 'feel': s['note'],
            'partFiles': {p: paths[-1] for p, (_, paths) in parts.items()}, 'layers': {p: paths for p, (_, paths) in parts.items()},
            # the look folders it takes something from: itself, the looks it is based on, and the looks whose parts it uses
            'uses': sorted({*s['chain'], *(os.path.dirname(p) for _, paths in parts.values() for p in paths if _in_looks(p))}), 'fontNames': [heading['name'], body['name']], 'notes': list(dict.fromkeys(heading['notes'] + body['notes'])),
            'files': {**inter['files'], **heading['files'], **body['files'], hand[1]: _packaged(hand[1])}}


def _in_looks(path):
    """True for a part that is in a look's folder (not in the use case's parts)."""
    return os.path.basename(os.path.dirname(os.path.dirname(path))) == 'looks'


def for_video(look):
    """What goes into look.json: only what the video code reads."""
    return {k: look[k] for k in ('key', 'name', 'colors', 'fonts', 'letterWidth', 'faces', 'corners', 'motion', 'captionSize', 'captionCase', 'parts')}


def own_parts(look):
    """The parts a look brings itself: [(part, file)]."""
    return [(p, k['file']) for p, k in parts(look['useCase']).items() if os.path.exists(os.path.join(look['folder'], k['file']))]


def put_in(look, app):
    """Write a look into a reel's app: its settings (src/look.json), its parts (src/look/) and its fonts (public/fonts)."""
    src, fonts = os.path.join(app, 'src'), os.path.join(app, 'public', 'fonts')
    for d in (os.path.join(src, 'look'), fonts):
        os.makedirs(d, exist_ok=True)
    save_json(for_video(look), os.path.join(src, 'look.json'))
    shutil.rmtree(os.path.join(src, 'look'))  # nothing left from the look before
    os.makedirs(os.path.join(src, 'look'))
    for part, kind in parts(look['useCase']).items():
        paths, (stem, ext) = look['layers'][part], os.path.splitext(kind['file'])
        if not kind.get('layered'):
            shutil.copyfile(paths[0], os.path.join(src, 'look', kind['file']))
            continue
        # each layer in its own file, and one file that puts them over each other
        lines = ['// Written by prepare_reel.py: the layers of this part, each over the one before.']
        for i, path in enumerate(paths):
            shutil.copyfile(path, os.path.join(src, 'look', f'{stem}-{i}{ext}'))
            lines.append(f"import {{{kind['export']} as layer{i}}} from './{stem}-{i}';")
        lines.append(f"export const {kind['export']} = {{{', '.join(f'...layer{i}' for i in range(len(paths)))}}};")
        with open(os.path.join(src, 'look', stem + '.ts'), 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines) + '\n')
    for name, path in look['files'].items():
        shutil.copyfile(path, os.path.join(fonts, name))


# ---------- saving ----------
def edit(key):
    """Copy one of the creator's own looks to the drafts, to change it. Returns the draft's folder."""
    if not is_own(key):
        raise ValueError(f"{key} is not one of your own looks" + (', so it is never changed: make a new look with based_on: ' + key if find(key) else ''))
    if os.path.exists(draft(key)):
        raise ValueError(f'there is already a draft of {key}: {short(draft(key))}. Go on with that one, or remove it first')
    shutil.copytree(os.path.join(OWN, key), draft(key))
    return draft(key)


def save(key, replace=False):
    """Move a checked draft to the creator's own looks. ValueError when it can't be saved."""
    if not os.path.exists(os.path.join(draft(key), 'look.md')):
        raise ValueError(f'there is no draft called {key} (.work/_looks/{key}/look.md)')
    load(key, draft=True)
    dest = os.path.join(OWN, key)
    if os.path.exists(dest) and not replace:
        raise ValueError(f'there is already a look called {key}. Save this one under another folder name, or add --replace to change that look')
    if not os.path.exists(dest) and find(key):
        raise ValueError(f"there is already a look called {key} in the toolkit. Save this one under another folder name")
    os.makedirs(OWN, exist_ok=True)
    if os.path.exists(dest):  # kept until the next change, in case the creator wants it back
        before = os.path.join(DRAFTS, 'previous', key)
        shutil.rmtree(before, ignore_errors=True)
        shutil.move(dest, before)
    shutil.move(draft(key), dest)
    return load(key)
