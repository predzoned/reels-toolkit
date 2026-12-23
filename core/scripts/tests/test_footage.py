"""The footage shown while the voice goes on: how it gets from the inbox into a reel, and what the video code gets."""
import subprocess

import pytest

import common
import footage
import new_reel

needs_ffmpeg = pytest.mark.skipif(not common.find_tool('ffmpeg'), reason='ffmpeg is not installed')


@pytest.fixture
def inbox(tmp_path, monkeypatch):
    box = tmp_path / 'raw' / '_inbox'
    box.mkdir(parents=True)
    monkeypatch.setattr(new_reel, 'INBOX', str(box))
    monkeypatch.setattr(new_reel, 'RAW', str(tmp_path / 'raw'))
    return box


def test_names_and_places(inbox):
    for f in ('REC 1.MP4', 'IMG_7.MOV', 'logo.PNG'):
        (inbox / f).touch()
    assert new_reel.footage('REC 1.MP4=Sign Up', 'IMG_7.MOV', 'logo.PNG') == [
        ('REC 1.MP4', 'screens/sign-up.mp4'), ('IMG_7.MOV', 'scenes/img-7.mov'), ('logo.PNG', 'icon.png')]


@pytest.mark.parametrize('args, says', [
    (('gone.mp4=a', None, None), 'not in raw/_inbox'),
    (('a.mp4=x,b.mp4=x', None, None), 'listed twice'),
    (('a.mp4=x', 'a.mp4=y', None), 'listed twice'),
    (('notes.md', None, None), 'not a video'),
    ((None, None, 'a.mp4'), 'not a picture'),
])
def test_stops_before_moving_anything(inbox, args, says):
    for f in ('a.mp4', 'b.mp4', 'notes.md'):
        (inbox / f).touch()
    with pytest.raises(SystemExit, match=says):
        new_reel.footage(*args)
    assert len(list(inbox.iterdir())) == 3


def test_adding_never_replaces(inbox, tmp_path, capsys):
    reel = tmp_path / 'raw' / 'my-reel'
    reel.mkdir()
    (inbox / 'a.mp4').touch()
    new_reel.cmd_add('my-reel', new_reel.footage('a.mp4=home', None, None))
    assert (reel / 'screens' / 'home.mp4').exists() and not (inbox / 'a.mp4').exists()
    (inbox / 'b.mov').touch()
    with pytest.raises(SystemExit, match='already has'):
        new_reel.cmd_add('my-reel', new_reel.footage('b.mov=home', None, None))
    assert (inbox / 'b.mov').exists()


def test_a_reel_from_before_has_no_footage(tmp_path):
    assert footage.load(str(tmp_path)) == {'screens': {}, 'scenes': {}, 'voice': [], 'icon': None}


def make(path, *source):
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([common.ffmpeg(), '-v', 'error', '-y', *source, str(path)], check=True)


@needs_ffmpeg
def test_what_the_video_code_gets(tmp_path, monkeypatch):
    monkeypatch.setattr(footage.creator_profile, 'video_filter', lambda: '')
    raw, W = tmp_path / 'raw', tmp_path / 'work'
    (W / 'app' / 'src').mkdir(parents=True)
    (W / 'app' / 'public').mkdir()
    make(raw / 'screens' / 'phone.mp4', '-f', 'lavfi', '-i', 'testsrc2=s=886x1920:r=60:d=0.5', '-pix_fmt', 'yuv420p')
    make(raw / 'screens' / 'laptop.mp4', '-f', 'lavfi', '-i', 'testsrc2=s=2560x1440:r=30:d=0.3', '-pix_fmt', 'yuv420p')
    make(raw / 'screens' / 'shot.png', '-f', 'lavfi', '-i', 'color=red:s=301x601', '-frames:v', '1')
    make(raw / 'scenes' / 'wide.mp4', '-f', 'lavfi', '-i', 'testsrc2=s=1920x1080:r=30:d=0.3', '-f', 'lavfi', '-i', 'sine=d=0.3', '-pix_fmt', 'yuv420p')
    make(raw / 'icon.png', '-f', 'lavfi', '-i', 'color=blue:s=1024x1024', '-frames:v', '1')
    out = footage.prepare(str(raw), str(W), ['01'])
    size = lambda x: (x['w'], x['h'])  # noqa: E731
    assert size(out['screens']['phone']) == (886, 1920)
    assert size(out['screens']['laptop']) == (1920, 1080)
    assert all(v % 2 == 0 for v in size(out['screens']['shot'])) and out['screens']['shot']['seconds'] == footage.STILL
    w, h = size(out['scenes']['wide'])
    assert h == 1920 and w >= 1080 and out['scenes']['wide']['sound'] is True
    assert out['icon'] == 'icon.png' and out['voice'] == ['01']
    assert footage.load(str(W)) == out
    # nothing changed: nothing is made again; a file that is gone goes from the reel too
    monkeypatch.setattr(footage, 'encode', lambda *a: pytest.fail('made again'))
    (raw / 'screens' / 'shot.png').unlink()
    assert 'shot' not in footage.prepare(str(raw), str(W))['screens']
    assert not (W / 'app' / 'public' / 'screens' / 'shot.mp4').exists()


@needs_ffmpeg
def test_a_voice_recording_becomes_a_clip(tmp_path):
    make(tmp_path / '1.m4a', '-f', 'lavfi', '-i', 'sine=d=0.5')
    footage.voice_clip(str(tmp_path / '1.m4a'), str(tmp_path / '01.mov'))
    p = common.probe(str(tmp_path / '01.mov'))
    assert (p['width'], p['height'], p['audio']) == (1080, 1920, True) and p['duration'] == pytest.approx(0.5, abs=0.1)
