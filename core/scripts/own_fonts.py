"""The creator's own fonts: .ttf and .otf files in profile/fonts (never committed). A look uses one by its name:
`heading_font: My Font`. Several files of one font (Regular, Bold ...) count as one. A look that is shared brings its
font along, in its own fonts folder.

Reads what matters straight from the font file, without extra packages, because the profile checks run before those
are there: the name, how bold it is, which characters it has and how wide its letters run.
"""
import os
import re
import struct

from common import ROOT

FOLDER = os.path.join(ROOT, 'profile', 'fonts')
NEEDED = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,!?'
NICE = "'\"-:%&()#@ñÑáéíóúüÁÉÍÓÚÜ₱$’‘“”…–"  # Inter fills in for the ones a font doesn't have
# Letter width is measured on these words. The two numbers are Inter's own (ExtraBold): average and widest, per letter
WORDS = 'everything remember important coffee Monday morning sabihin kailangan automation password million computer REMEMBER AI'.split()
INTER = (0.577, 0.713)


def simple(name):
    """A font name without capitals, spaces and signs, to compare names with."""
    return re.sub(r'[\W_]+', '', name.lower())


class FontFile:
    """What one .ttf or .otf file says about itself. ValueError when it can't be read."""

    def __init__(self, path):
        self.path = path
        with open(path, 'rb') as f:
            self.data = f.read()
        try:
            if self.data[:4] not in (b'\x00\x01\x00\x00', b'OTTO', b'true'):
                raise ValueError
            count = struct.unpack_from('>H', self.data, 4)[0]
            rows = [struct.unpack_from('>4sLLL', self.data, 12 + 16 * i) for i in range(count)]
            self.tables = {tag: (start, size) for tag, _, start, size in rows}
            self._names()
            self._style()
            self.chars = self._chars()
            self._widths()
        except (ValueError, KeyError, IndexError, struct.error):
            raise ValueError(f'{os.path.basename(path)} is not a font file this can read. Use a .ttf or .otf file') from None

    def _at(self, tag, form, offset):
        return struct.unpack_from('>' + form, self.data, self.tables[tag][0] + offset)

    def _names(self):
        base = self.tables[b'name'][0]
        _, count, strings = self._at(b'name', 'HHH', 0)
        found = {}
        for i in range(count):
            platform, _, lang, name_id, size, start = self._at(b'name', '6H', 6 + 12 * i)
            if name_id not in (1, 16):
                continue
            raw = self.data[base + strings + start:base + strings + start + size]
            text = raw.decode('mac_roman' if platform == 1 else 'utf-16-be', 'replace').strip()
            best = (platform == 3) + (lang in (0, 0x409))  # the English name, when there is one
            if text and best >= found.get(name_id, (-1,))[0]:
                found[name_id] = (best, text)
        self.family = found.get(16, found.get(1))[1] if found else os.path.splitext(os.path.basename(self.path))[0]

    def _style(self):
        self.weight = min(900, max(100, self._at(b'OS/2', 'H', 4)[0]))
        self.no_embedding = self._at(b'OS/2', 'H', 8)[0] & 0xF == 2
        self.italic = bool(self._at(b'OS/2', 'H', 62)[0] & 1)
        self.weights = None  # (lightest, boldest) of a variable font
        if b'fvar' in self.tables:
            start, _, count, size = self._at(b'fvar', '4H', 4)
            for i in range(count):
                tag, low, _, high = self._at(b'fvar', '4slll', start + size * i)
                if tag == b'wght':
                    self.weights = (low >> 16, high >> 16)

    def _chars(self):
        """character -> glyph number"""
        base = self.tables[b'cmap'][0]
        subs = {}
        for i in range(self._at(b'cmap', 'H', 2)[0]):
            platform, enc, off = self._at(b'cmap', 'HHL', 4 + 8 * i)
            if platform == 0 or (platform == 3 and enc in (1, 10)):
                subs[struct.unpack_from('>H', self.data, base + off)[0]] = base + off
        out = {}
        if 12 in subs:
            p = subs[12]
            for i in range(struct.unpack_from('>L', self.data, p + 12)[0]):
                a, b, g = struct.unpack_from('>LLL', self.data, p + 16 + 12 * i)
                for c in range(a, min(b, 0xFFFF) + 1):
                    out[c] = g + c - a
        elif 4 in subs:
            p = subs[4]
            n = struct.unpack_from('>H', self.data, p + 6)[0] // 2
            ends, starts, deltas, ranges = (struct.unpack_from(f'>{n}H', self.data, p + 14 + 2 * n * k + (2 if k else 0)) for k in range(4))
            for i in range(n):
                for c in range(starts[i], min(ends[i], 0xFFFE) + 1):
                    g = c
                    if ranges[i]:
                        g = struct.unpack_from('>H', self.data, p + 16 + 6 * n + 2 * i + ranges[i] + 2 * (c - starts[i]))[0]
                        if not g:
                            continue
                    g = (g + deltas[i]) & 0xFFFF
                    if g:
                        out[c] = g
        return {chr(c): g for c, g in out.items() if g}

    def _widths(self):
        self.em = self._at(b'head', 'H', 18)[0]
        self.long = self._at(b'hhea', 'H', 34)[0]

    def width(self, word):
        """How wide a word is, per letter, as a part of the font size."""
        return sum(self._at(b'hmtx', 'H', 4 * min(self.chars[c], self.long - 1))[0] for c in word) / self.em / len(word)


def find(folder=None):
    """(fonts, problems): the fonts in a folder as {simple name: [FontFile, ...]}, and the files that can't be used."""
    fonts, problems = {}, []
    for dirpath, _, files in sorted(os.walk(folder or FOLDER)):
        for f in sorted(files):
            ext = os.path.splitext(f)[1].lower()
            if ext in ('.ttf', '.otf') and not f.startswith('.'):
                try:
                    font = FontFile(os.path.join(dirpath, f))
                    fonts.setdefault(simple(font.family) or 'font', []).append(font)
                except ValueError as e:
                    problems.append(str(e))
            elif ext in ('.woff', '.woff2', '.ttc', '.otc', '.zip'):
                problems.append(f'{f} can\'t be used as it is: ' + ('unzip it first' if ext == '.zip' else 'use the .ttf or .otf version of this font'))
    return fonts, problems


def load(name, folder=None):
    """One font from a folder, ready for a look, or None when there is none by that name:
    {'name', 'family', 'faces': [[family, file, weight, style]], 'files': {file in the reel: full path}, 'width', 'notes'}.
    ValueError when it has no plain letters or numbers."""
    files = find(folder)[0].get(simple(name))
    if not files:
        return None
    files = [f for f in files if not f.italic] or files
    title = files[0].family
    main = max(files, key=lambda f: f.weights[1] if f.weights else f.weight)  # captions and titles are bold
    missing = [c for c in NEEDED if c not in main.chars]
    if missing:
        raise ValueError(f"the font {title} has no {' '.join(missing[:8])}{' ...' if len(missing) > 8 else ''}, so it can't be used for captions")
    notes = []
    fills = [c for c in NICE if c not in main.chars]
    if fills:
        notes.append(f"{title} has no {' '.join(fills)}: Inter is used for {'that one' if len(fills) == 1 else 'those'}")
    if (main.weights[1] if main.weights else main.weight) < 600:
        notes.append(f'{title} has no bold file here, so bold text looks the same as the rest. If it looks thin, add its Bold file next to it')
    if any(f.no_embedding for f in files):
        notes.append(f'{title} is marked by its maker as not for embedding: check its license before you post a video with it')
    own = re.sub(r'[^a-z0-9]', '', simple(title)) or 'font'
    family, faces, paths = 'Own-' + own, [], {}
    for f in files:
        weight = f'{f.weights[0]} {f.weights[1]}' if f.weights else str(f.weight)
        file = f"own-{own}-{weight.replace(' ', '-')}{os.path.splitext(f.path)[1].lower()}"
        if f is main and not f.weights and f.weight < 600:
            weight = f'{f.weight} 900'  # used for bold too: the browser would thicken it, which ruins poster fonts (one heavy weight called Regular)
        if file not in paths:  # two files of the same weight (like Condensed): the first one
            faces.append([family, file, weight, 'normal'])
            paths[file] = f.path
    w = [main.width(x) for x in WORDS]
    # a variable font is measured at its usual weight; its bold runs a little wider
    width = max(sum(w) / len(w) / INTER[0], max(w) / INTER[1]) * (1.06 if main.weights and main.weight < 600 else 1)
    return {'name': title, 'family': family, 'faces': faces, 'files': paths, 'width': round(min(1.8, max(0.8, width)), 2), 'notes': notes}
