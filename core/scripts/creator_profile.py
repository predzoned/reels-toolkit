"""Read and check the creator profile: profile/profile.md.

The profile is one Markdown file. Settings sit at the top between two '---' lines, one per line as
'name: value'. Lines starting with '#' inside that block are notes and are ignored. Everything below the
second '---' is the writing guide (sections that start with '## '), read by the skills as plain text.

  uv run python core/scripts/creator_profile.py check              OK + a summary, MISSING, or what to fix (exit 1)
  uv run python core/scripts/creator_profile.py section "<name>"   print one section of the writing guide
  uv run python core/scripts/creator_profile.py looks              every look and font there is, the creator's own too
  uv run python core/scripts/creator_profile.py look <key>         check one look (or draft) and print all its settings
  uv run python core/scripts/creator_profile.py edit-look <key>    copy one of the creator's own looks to the drafts, to change it
  uv run python core/scripts/creator_profile.py save-look <key> [--replace] [--keep-default]
                                                                   save a draft as the creator's own look and make it
                                                                   the profile's look (--keep-default: only save it)

Settings (see profile/example-profile.md):
  name, byline, hashtags (space separated, the first one goes on the end card), speech_language (Whisper code:
  en, tl, es ...), script_language (e.g. English, Taglish), look (empty for the use case's default, or a look's folder name, see core/references/looks.md), panel (below or above),
  caption_style (auto, upper or sentence), accent_color and background_color (auto or #RRGGBB),
  default_music (lofi, A to I, or none), transcribe_hint (names and words you say often),
  video_grade (light = a little contrast, color and sharpening; none = the footage stays exactly as filmed),
  effects (auto = a few calm video effects where they fit, see core/references/effects.md; off = none unless asked)
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import MUSIC_PICKS, PROFILE, read_settings  # noqa: E402
import looks  # noqa: E402

REQUIRED = ['name', 'byline', 'hashtags', 'speech_language', 'script_language']
DEFAULTS = {'look': '', 'panel': 'below', 'caption_style': 'auto', 'accent_color': 'auto', 'background_color': 'auto',
            'default_music': 'lofi', 'transcribe_hint': '', 'video_grade': 'light', 'effects': 'auto'}
CHOICES = {'panel': ('below', 'above'), 'caption_style': ('auto', 'upper', 'sentence'),
           'default_music': tuple(MUSIC_PICKS), 'video_grade': ('light', 'none'), 'effects': ('auto', 'off')}
SECTIONS = ['About me', 'Audience', 'Voice', 'Avoid', 'Standard lines', 'Captions on screen', 'Post captions']


def parse(path=None):
    settings, body, problems = read_settings(path or PROFILE)
    for k, v in DEFAULTS.items():
        settings.setdefault(k, v)
    settings['look'] = looks.current(settings['look']) if settings['look'] else ''  # empty: each kind of reel's default look
    for k in REQUIRED:
        if not settings.get(k):
            problems.append(f"'{k}' is empty or missing")
    for k, ok in CHOICES.items():
        if settings.get(k) and settings[k] not in ok:
            problems.append(f"'{k}' must be one of: {', '.join(ok)} (it is '{settings[k]}')")
    if settings['look'] and settings['look'] not in looks.keys():
        problems.append(f"'look' must be one of: {', '.join(looks.keys())} (it is '{settings['look']}')")
    for k in ('accent_color', 'background_color'):
        if settings.get(k) != 'auto' and not re.fullmatch(r'#[0-9A-Fa-f]{6}', settings.get(k, '')):
            problems.append(f"'{k}' must be auto or look like #FFD43B")
    tags = settings.get('hashtags', '').split()
    if tags and not all(t.startswith('#') for t in tags):
        problems.append("'hashtags' must be hashtags separated by spaces, like #MyPage #Topic")
    sections = {h.strip(): b.strip() for h, b in re.findall(r'^## +(.+?)\n(.*?)(?=^## |\Z)', body, re.S | re.M)}
    return settings, sections, problems


def brand(settings):
    """The profile settings the reel's code reads (brand.json): choices.ts and lib.ts, and transcribe.py."""
    tags = settings['hashtags'].split()
    colors = {k: settings[s] for k, s in (('accent', 'accent_color'), ('bg', 'background_color')) if settings[s] != 'auto'}
    return {'name': settings['name'], 'byline': settings['byline'], 'hashtag': tags[0] if tags else '',
            'language': settings['speech_language'], 'transcribePrompt': settings.get('transcribe_hint', ''), 'panel': settings['panel'],
            'captionStyle': settings['caption_style'], 'colors': colors}


def video_filter():
    """The ffmpeg color and sharpening filter for the footage: '' when the profile says video_grade: none."""
    light = 'eq=contrast=1.05:saturation=1.12,unsharp=5:5:0.35'
    try:
        return '' if parse()[0].get('video_grade') == 'none' else light
    except (OSError, ValueError):  # no profile yet
        return light


def look_notes(settings, look):
    """Profile settings that change a look's own style, in plain words (empty when there are none)."""
    notes = []
    if settings['caption_style'] != 'auto':
        notes.append(f"caption_style: {settings['caption_style']} replaces the look's own caption style (auto keeps it)")
    if settings['accent_color'] != 'auto':
        notes.append(f"accent_color: {settings['accent_color']} replaces the look's accent color (auto keeps it)")
    if settings['background_color'] != 'auto' and not looks.light(look['colors']['bg']):
        notes.append(f"background_color: {settings['background_color']} replaces the look's dark background (auto keeps it)")
    return notes


def show_look(look):
    """One look in full: every setting with its final value, then the note on how it should feel."""
    print(f"OK: {look['name']} ({look['key']}), for {look['useCase']}")
    for setting, k in looks.COLORS.items():
        print(f"  {setting}: {look['colors'][k]}")
    print(f"  heading_font: {look['fontNames'][0]}\n  body_font: {look['fontNames'][1]}")
    own = dict(looks.own_parts(look))
    for part, name in look['parts'].items():
        print(f'  {part}: {name}' + (f' (its own {own[part]})' if part in own else ''))
    for setting, k in (('corners', 'corners'), ('motion', 'motion'), ('caption_size', 'captionSize'), ('caption_case', 'captionCase')):
        print(f'  {setting}: {look[k]}')
    for note in look['notes']:
        print('Note: ' + note)
    if look['feel']:
        print('Feel: ' + look['feel'])


def set_default(look):
    """Make a look the profile's look: changes only the `look:` line. Says which other settings would cover it up."""
    key = look['key']
    if not os.path.exists(PROFILE):
        print(f'there is no profile yet: when you write it, use look: {key}')
        return
    with open(PROFILE, encoding='utf-8', newline='') as f:  # newline='': keep the file's own line endings
        text = f.read()
    m = re.match(r'^\s*---\r?\n.*?\n(?=---)', text.lstrip('\ufeff'), re.S)
    if not m:
        print(f'the profile needs fixing first (run check), then set look: {key}')
        return
    start = len(text) - len(text.lstrip('\ufeff'))
    top, rest = text[:start + m.end()], text[start + m.end():]
    new, n = re.subn(r'(?mi)^([ \t]*look[ \t]*:)[^\r\n]*', lambda x: f'{x[1]} {key}', top, count=1)
    if not n:
        new = top + f'look: {key}' + ('\r\n' if '\r\n' in top else '\n')
    with open(PROFILE, 'w', encoding='utf-8', newline='') as f:
        f.write(new + rest)
    print(f"it is now the look of every new reel (look: {key} in profile/profile.md)")
    try:
        for note in look_notes(parse()[0], look):
            print('note: ' + note)
    except ValueError:
        pass


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ('check', 'section', 'looks', 'look', 'edit-look', 'save-look'):
        sys.exit(__doc__)
    if a[0] == 'looks':
        for k in looks.keys():
            try:
                look = looks.load(k)
                by = ' (your own)' if looks.is_own(k) else f" (by {look['author']})" if look['author'] else ''
                print(f"{k}: {look['name']}{by}, for {look['useCase']}")
            except ValueError as e:
                print(f'{k}: FIX: {e}')
        for uc in looks.use_cases():
            for part in looks.parts(uc):
                print(f"{part} ({uc}): {', '.join(looks.part_names(part, uc))}")
        fonts, problems = looks.own_fonts.find()
        print('fonts: ' + ', '.join(looks.FONTS) + ''.join(f', {f[0].family} (your own)' for f in fonts.values()))
        for p in problems:
            print('font to fix: ' + p)
        return
    if a[0] == 'look':
        if len(a) != 2:
            sys.exit('give one look, like: look warm-studio')
        try:
            show_look(looks.load(a[1], draft=True))
        except ValueError as e:
            print('FIX:', e)
            sys.exit(1)
        return
    if a[0] == 'edit-look':
        if len(a) != 2:
            sys.exit('give one look, like: edit-look warm-studio')
        try:
            print(f'the draft is in {looks.short(looks.edit(a[1]))}')
        except ValueError as e:
            print('FIX:', e)
            sys.exit(1)
        return
    if a[0] == 'save-look':
        names = [x for x in a[1:] if not x.startswith('--')]
        if len(names) != 1 or set(a[1:]) - set(names) - {'--replace', '--keep-default'}:
            sys.exit('give one draft, like: save-look warm-studio')
        try:
            look = looks.save(names[0], '--replace' in a)
        except ValueError as e:
            print('FIX:', e)
            sys.exit(1)
        print(f"saved {look['name']}: profile/looks/{look['key']}")
        if '--keep-default' not in a:
            set_default(look)
        return
    if not os.path.exists(PROFILE):
        print('MISSING: no profile yet (profile/profile.md). Ask the creator the profile questions and write it '
              '(copy the shape of profile/example-profile.md).')
        sys.exit(1)
    try:
        settings, sections, problems = parse()
    except ValueError as e:
        print('FIX: profile/profile.md:', e)
        sys.exit(1)
    if problems:
        print('FIX: profile/profile.md:\n- ' + '\n- '.join(problems))
        sys.exit(1)
    if a[0] == 'check':
        try:  # without a look of its own, each kind of reel uses its default look
            shown = [looks.load(k) for k in ([settings['look']] if settings['look'] else map(looks.default_look, looks.use_cases()))]
        except ValueError as e:
            print('FIX:', e)
            sys.exit(1)
        empty = [s for s in SECTIONS if not sections.get(s)]
        print('OK: ' + json.dumps({k: settings[k] for k in ('name', 'byline', 'hashtags', 'speech_language', 'script_language')}, ensure_ascii=False))
        names = ', '.join(f"{look['name']} ({look['key']}{'' if settings['look'] else ', the default for ' + look['useCase']})" for look in shown)
        print(f"Look: {names}, panel {settings['panel']} the face by default")
        for n in dict.fromkeys(n for look in shown for n in look_notes(settings, look)):
            print('Note: ' + n)
        if empty:
            print('Empty sections (fine, but scripts and captions get better when filled): ' + ', '.join(empty))
    elif a[0] == 'section':
        name = ' '.join(a[1:]).strip()
        hit = next((v for k, v in sections.items() if k.lower() == name.lower()), None)
        print(hit if hit is not None else f"(no section '{name}'; sections: {', '.join(sections)})")


if __name__ == '__main__':
    main()
