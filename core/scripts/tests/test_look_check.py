import os

import pytest

import look_check
import looks
from helpers import write_look

UC = 'explainer-reels'


def mine(key='mine', settings=None, **files):
    write_look(os.path.join(looks.OWN, key), {'name': 'Mine', 'use_case': UC, **(settings or {})}, **files)
    return looks.load(key)


def test_only_the_names_every_look_has(toolkit):
    look = mine()
    for name in ('notes.txt', 'img/x.png'):
        os.makedirs(os.path.dirname(os.path.join(look['folder'], name)), exist_ok=True)
        open(os.path.join(look['folder'], name), 'w').close()
    found = look_check.check_files(look, shared=False)
    assert any("notes.txt doesn't belong" in p for p in found)
    assert any("img/ doesn't belong" in p for p in found)


def test_a_shared_look_needs_its_preview_author_and_note(toolkit):
    look = mine()
    found = ' '.join(look_check.check_files(look, shared=True))
    assert 'there is no preview.jpg' in found and "no 'author'" in found


GOOD = "import React from 'react';\nimport {C} from '../lib';\nexport const captions = {letters: 0, Caption: () => null};\n"


def test_good_code_passes(toolkit):
    assert look_check.check_code(mine(captions_tsx=GOOD)) == []


@pytest.mark.parametrize('line, problem', [
    ("import fs from 'fs';", "uses 'fs'"),
    ("fetch('https://example.com');", 'a web address'),
    ('const t = Date.now();', 'chance or the clock'),
    ('window.location.href;', 'the browser or the computer'),
    ('eval("1");', 'loads or makes other code'),
    ('// @ts-ignore', 'switched-off type check'),
])
def test_code_a_part_may_not_have(toolkit, line, problem):
    assert any(problem in p for p in look_check.check_code(mine(captions_tsx=GOOD + line + '\n')))


def test_a_part_has_to_export_its_name(toolkit):
    found = look_check.check_code(mine(end_card_tsx="export const cover = () => null;\n"))
    assert found == ['end-card.tsx has to `export const endCard` (what it has to be: core/remotion/src/parts.tsx)']


def test_the_pull_request_check_only_runs_on_github(monkeypatch):
    monkeypatch.delenv('GITHUB_ACTIONS', raising=False)
    assert look_check.pull_request('a' * 40, 'b' * 40) == 1


def test_same_picture(tmp_path):
    from PIL import Image
    a, b, c = (str(tmp_path / f'{n}.jpg') for n in 'abc')
    Image.new('RGB', (160, 80), '#336699').save(a)
    Image.new('RGB', (160, 80), '#336699').save(b)
    Image.new('RGB', (160, 80), '#993366').save(c)
    assert look_check.same_picture(a, b) and not look_check.same_picture(a, c)


AD = 'use-cases/ads'


@pytest.mark.parametrize('files, accepted', [
    ([f'{AD}/use-case.json', f'{AD}/looks/first/look.md', 'README.md'], True),  # a new kind of reel, with its first look
    (['use-cases/talk/looks/tests/test_looks.py', 'README.md'], True),  # the toolkit's tests of the looks
    ([f'{AD}/looks/first/look.md', 'README.md'], False),  # it says it is one, but there is no kind of reel
    (['use-cases/talk/looks/extra/look.md', 'README.md'], False),  # a new look and something else
    ([f'{AD}/use-case.json', f'{AD}/looks/first/look.md', 'use-cases/talk/looks/extra/look.md'], False),  # a look for another kind along with it
])
def test_what_a_pull_request_with_a_new_look_may_change(tmp_path, monkeypatch, capsys, files, accepted):
    def git(*args):
        return look_check.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@example.com', '-c', 'commit.gpgsign=false', *args],
                              cwd=tmp_path, capture_output=True, check=True).stdout.strip()

    def commit(*names):
        for name in names:
            (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / name).write_text('x')
        git('add', '-A')
        git('commit', '-m', 'x')
        return git('rev-parse', 'HEAD')
    git('init')
    base = commit('use-cases/talk/use-case.json', 'use-cases/talk/looks/usual/look.md')
    head = commit(*files)
    real, checks = look_check.run, []

    def without_the_checks(cmd, **kw):  # git for real; the look checks themselves only noted
        if cmd[0] == 'git':
            return real(cmd, **kw)
        checks.append(cmd[-1])
        return real(['git', '--version'], capture_output=True)
    monkeypatch.setenv('GITHUB_ACTIONS', 'true')
    monkeypatch.setattr(look_check, 'ROOT', str(tmp_path))
    monkeypatch.setattr(look_check, 'run', without_the_checks)
    assert look_check.pull_request(base, head) == (0 if accepted else 1)
    assert checks == (['--all'] if accepted else [])
    assert ('FIX' in capsys.readouterr().out) is not accepted
