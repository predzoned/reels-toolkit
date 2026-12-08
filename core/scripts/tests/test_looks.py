import json
import os

import pytest

import common
import looks
from helpers import write_look

UC = 'explainer-reels'


def own(tmp_path, key, settings, **files):
    return write_look(os.path.join(looks.OWN, key), {'name': key, 'use_case': UC, **settings}, **files)


# ---------- colors ----------
def test_contrast():
    assert looks.contrast('#000000', '#FFFFFF') == pytest.approx(21)
    assert looks.contrast('#777777', '#777777') == pytest.approx(1)


def test_readable_finds_the_closest_color_that_reads():
    better = looks.readable('#F2E6B0', ['#FFFFFF'], looks.TEXT_CONTRAST)
    assert looks.reads(better, ['#FFFFFF'], looks.TEXT_CONTRAST)
    assert not looks.light(better)


def test_colors_a_look_leaves_out_follow_its_background(toolkit):
    own(toolkit, 'night', {'background': '#101820'})
    look = looks.load('night')
    assert look['colors']['bg'] == '#101820'
    assert not looks.light(look['colors']['panel'])
    assert look['colors']['text'] == '#FFFFFF'


def test_a_color_the_look_names_is_never_changed(toolkit):
    own(toolkit, 'faint', {'background': '#FFFFFF', 'text': '#EEEEEE'})
    with pytest.raises(ValueError, match="'text' #EEEEEE and 'background' #FFFFFF are too close"):
        looks.load('faint')


# ---------- finding and inheriting ----------
def test_the_built_in_looks():
    assert looks.default_look(UC) == 'bigword'
    big = looks.load('bigword', shared=True)
    assert big['parts'] == {p: 'bigword' for p in looks.parts(UC)}
    assert looks.load('bigword-pop', shared=True)['uses'] == sorted(
        [looks.shared_folder(UC, 'bigword'), looks.shared_folder(UC, 'bigword-pop')])


def test_a_dark_background_starts_from_the_dark_default(toolkit):
    own(toolkit, 'night', {'background': '#101820'})
    assert looks.load('night')['colors']['yellow'] == looks.load('bigword-pop')['colors']['yellow']


def test_parts_by_name_and_from_another_look(toolkit):
    own(toolkit, 'mine', {'captions': 'karaoke', 'layout': 'corner', 'cover': 'bigword'})
    look = looks.load('mine')
    assert look['parts']['captions'] == 'karaoke' and look['partFiles']['layout'].endswith(os.path.join('parts', 'layout', 'corner.ts'))
    assert looks.part_names('captions', UC)['big-word'].endswith(os.path.join('bigword', 'captions.tsx'))


def test_a_part_of_its_own_is_used_by_itself(toolkit):
    own(toolkit, 'typed', {}, captions_tsx='export const captions = {};\n')
    assert looks.load('typed')['parts']['captions'] == 'typed'
    assert looks.own_parts(looks.load('typed')) == [('captions', 'captions.tsx')]


def test_graphics_are_layered_through_based_on(toolkit):
    own(toolkit, 'base', {}, graphics_tsx='export const graphics = {};\n')
    own(toolkit, 'child', {'based_on': 'base'}, graphics_tsx='export const graphics = {};\n')
    own(toolkit, 'grandchild', {'based_on': 'child'})
    layers = looks.load('grandchild')['layers']['graphics']
    assert [os.path.basename(os.path.dirname(p)) for p in layers] == ['bigword', 'base', 'child']


def test_put_in_writes_the_parts_and_one_file_for_the_layers(toolkit, tmp_path):
    own(toolkit, 'base', {}, graphics_tsx='export const graphics = {};\n')
    app = tmp_path / 'app'
    looks.put_in(looks.load('base'), str(app))
    files = sorted(os.listdir(app / 'src' / 'look'))
    assert files == ['captions.tsx', 'cover.tsx', 'end-card.tsx', 'graphics-0.tsx', 'graphics-1.tsx', 'graphics.ts', 'layout.ts']
    assert 'export const graphics = {...layer0, ...layer1};' in (app / 'src' / 'look' / 'graphics.ts').read_text()
    assert json.loads((app / 'src' / 'look.json').read_text())['key'] == 'base'


@pytest.mark.parametrize('key, settings, files, problem', [
    ('app', {}, {}, "can't be a look's name"),
    ('karaoke', {}, {}, 'already the name of a layout or caption style'),
    ('loop', {'based_on': 'loop'}, {}, 'based_on goes in a circle'),
    ('nocase', {'use_case': ''}, {}, "'use_case' says which kind of reel"),
    ('both', {'captions': 'karaoke'}, {'captions_tsx': ''}, 'the folder has its own captions.tsx'),
    ('unknown', {'cover': 'nope'}, {}, "'cover' must be one of: bigword"),
    ('typo', {'acent': '#FFFFFF'}, {}, "'acent' is not a look setting"),
])
def test_what_a_look_has_to_fix(toolkit, key, settings, files, problem):
    own(toolkit, key, settings, **files)
    with pytest.raises(ValueError, match=problem):
        looks.load(key)


def test_old_look_names_still_work(toolkit):
    assert looks.current('pop') == 'bigword-pop'
    assert looks.current('bigword') == 'bigword'


def test_the_creators_look_comes_before_a_shared_one_with_its_name(toolkit):
    write_look(looks.shared_folder(UC, 'warm'), {'name': 'Shared', 'use_case': UC})
    assert looks.load('warm')['name'] == 'Shared'
    own(toolkit, 'warm', {'name': 'Mine'})
    assert looks.load('warm')['name'] == 'Mine'
    assert looks.load('warm', shared=True)['name'] == 'Shared'


# ---------- saving ----------
def test_save_edit_and_save_again(toolkit):
    write_look(looks.draft('calm'), {'name': 'Calm', 'use_case': UC})
    assert looks.save('calm')['name'] == 'Calm'
    with pytest.raises(ValueError, match='there is no draft'):
        looks.save('calm')
    looks.edit('calm')
    with pytest.raises(ValueError, match='already a look called calm'):
        looks.save('calm')
    looks.save('calm', replace=True)
    assert os.path.exists(os.path.join(looks.DRAFTS, 'previous', 'calm', 'look.md'))


def test_the_toolkits_looks_are_never_edited(toolkit):
    with pytest.raises(ValueError, match='never changed'):
        looks.edit('bigword')


# ---------- the test fixture of the video code ----------
def test_the_video_codes_fixture_is_big_word_as_it_is():
    fixture = os.path.join(common.CORE, 'remotion', 'src', 'tests', 'fixtures', 'look.json')
    with open(fixture, encoding='utf-8') as f:
        assert json.load(f) == looks.for_video(looks.load('bigword', shared=True)), 'make look.json again (fixtures/README.md)'
