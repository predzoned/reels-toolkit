import creator_profile
import looks

PROFILE = """---
name: My Page
byline: Me · What I do
hashtags: #MyPage #Tips
speech_language: en
script_language: English
{extra}---
## Voice
Plain words.
"""


def write(extra=''):
    with open(creator_profile.PROFILE, 'w', encoding='utf-8') as f:
        f.write(PROFILE.format(extra=extra))


def test_defaults_and_sections(toolkit):
    write()
    settings, sections, problems = creator_profile.parse()
    assert problems == []
    assert settings['look'] == ''  # each kind of reel's default look
    assert settings['default_music'] == 'lofi'
    assert sections['Voice'] == 'Plain words.'


def test_what_to_fix(toolkit):
    write('look: nope\npanel: middle\naccent_color: red\nhashtags: MyPage\n')
    problems = ' '.join(creator_profile.parse()[2])
    assert "'look' must be one of" in problems and "'panel' must be one of" in problems
    assert "'accent_color' must be auto" in problems and "'hashtags' must be hashtags" in problems


def test_brand_has_only_what_the_reel_reads(toolkit):
    write('accent_color: #E4572E\n')
    brand = creator_profile.brand(creator_profile.parse()[0])
    assert set(brand) == {'name', 'byline', 'hashtag', 'language', 'transcribePrompt', 'panel', 'captionStyle', 'colors'}
    assert brand['hashtag'] == '#MyPage' and brand['colors'] == {'accent': '#E4572E'}


def test_notes_when_the_profile_covers_part_of_a_look(toolkit):
    write('caption_style: upper\nbackground_color: #000000\n')
    settings = creator_profile.parse()[0]
    assert len(creator_profile.look_notes(settings, looks.load('bigword'))) == 1  # a light look keeps its background
    assert len(creator_profile.look_notes(settings, looks.load('bigword-pop'))) == 2


def test_making_a_look_the_default_changes_only_that_line(toolkit):
    write('look: bigword\n')
    creator_profile.set_default(looks.load('bigword-pop'))
    text = open(creator_profile.PROFILE, encoding='utf-8').read()
    assert 'look: bigword-pop\n' in text and text.replace('look: bigword-pop', 'look: bigword') == PROFILE.format(extra='look: bigword\n')
