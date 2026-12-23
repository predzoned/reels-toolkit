import pytest

from common import read_settings


def write(tmp_path, text):
    p = tmp_path / 'f.md'
    p.write_bytes(text.encode('utf-8'))
    return str(p)


def test_reads_settings_and_the_text_below(tmp_path):
    settings, body, problems = read_settings(write(tmp_path, '---\nname: Warm Studio\n# a note\nAccent Color: "#E4572E"\n---\nFeels warm.\n'))
    assert settings == {'name': 'Warm Studio', 'accent_color': '#E4572E'}
    assert body == 'Feels warm.\n'
    assert problems == []


def test_windows_line_endings_and_a_bom(tmp_path):
    settings, _, _ = read_settings(write(tmp_path, '﻿---\r\nname: A\r\n---\r\n'))
    assert settings == {'name': 'A'}


def test_says_which_line_is_wrong(tmp_path):
    _, _, problems = read_settings(write(tmp_path, '---\nname: A\njust words\n---\n'))
    assert problems == ["line 3: 'just words' needs the form 'name: value'"]


def test_a_file_without_settings(tmp_path):
    with pytest.raises(ValueError, match='settings block is missing'):
        read_settings(write(tmp_path, 'name: A\n'))


# ---- footage_color: clips filmed in a log mode, turned into normal colors ----
import shutil  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402

import numpy as np  # noqa: E402

from common import ffmpeg, find_tool, footage_color  # noqa: E402

needs_ffmpeg = pytest.mark.skipif(not find_tool('ffmpeg'), reason='ffmpeg is not installed')


def a_clip(folder):
    """A reel's clip like a camera's: 10-bit, BT.709 colors."""
    clips = folder / 'clips'
    clips.mkdir(parents=True)
    clip = clips / '01.mov'
    subprocess.run([ffmpeg(), '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=s=320x568:d=0.1', '-c:v', 'prores_ks',
                    '-pix_fmt', 'yuv422p10le', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', str(clip)], check=True)
    return str(clip)


def same_cube(path, n=5):
    """A conversion file that changes nothing."""
    steps = [i / (n - 1) for i in range(n)]
    rows = [f'{r} {g} {b}' for b in steps for g in steps for r in steps]  # red changes fastest
    path.write_text(f'LUT_3D_SIZE {n}\n' + '\n'.join(rows) + '\n')


def picture(clip, vf=''):
    rgb = 'scale=in_color_matrix=bt709:in_range=tv:flags=accurate_rnd+full_chroma_int,format=rgb24'
    raw = subprocess.run([ffmpeg(), '-v', 'error', '-i', clip, '-frames:v', '1', '-vf', (f'{vf},' if vf else '') + rgb,
                          '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).astype(int)


@needs_ffmpeg
def test_a_reel_without_a_conversion_file_keeps_its_colors(tmp_path):
    assert footage_color(a_clip(tmp_path / 'reel')) == ('', '')


@needs_ffmpeg
def test_the_color_math_around_the_conversion_changes_nothing(tmp_path):
    # a folder name with a space, a comma and an apostrophe (and a colon, where the system allows one)
    reel = tmp_path / ("my reels, d'one" + ('' if sys.platform.startswith('win') else ':x')) / 'reel'
    clip = a_clip(reel)
    (reel / 'lut').mkdir()
    same_cube(reel / 'lut' / 'Pocket D-Log.cube')
    vf, tag = footage_color(clip)
    assert tag == '_lut-Pocket-D-Log'
    # sharp color edges move by a step or two (the color detail is halved once more); a wrong color formula moves
    # every color, about 7.5 on average
    assert np.abs(picture(clip, vf) - picture(clip)).mean() < 2


@needs_ffmpeg
def test_the_conversion_file_is_used(tmp_path):
    reel = tmp_path / 'reel'
    clip = a_clip(reel)
    (reel / 'lut').mkdir()
    (reel / 'lut' / 'black.cube').write_text('LUT_3D_SIZE 2\n' + '0 0 0\n' * 8)
    assert picture(clip, footage_color(clip)[0]).max() <= 2
    shutil.rmtree(reel / 'lut')
    assert footage_color(clip) == ('', '')
