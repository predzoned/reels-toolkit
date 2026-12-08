import os
import shutil

import common
import own_fonts

PLAYFAIR = os.path.join(common.FONTS, 'PlayfairDisplay.ttf')


def test_reads_a_font_file():
    font = own_fonts.FontFile(PLAYFAIR)
    assert font.family == 'Playfair Display'
    assert font.weights == (400, 900)  # a variable font
    assert all(c in font.chars for c in own_fonts.NEEDED)


def test_finds_fonts_by_name_whatever_the_spelling(tmp_path):
    shutil.copy(PLAYFAIR, tmp_path)
    font = own_fonts.load('playfair-display', str(tmp_path))
    assert font['name'] == 'Playfair Display'
    assert font['faces'][0][2] == '400 900'
    assert 0.8 <= font['width'] <= 1.8
    assert own_fonts.load('Another Font', str(tmp_path)) is None


def test_says_what_it_cant_use(tmp_path):
    (tmp_path / 'font.zip').write_bytes(b'')
    (tmp_path / 'broken.ttf').write_bytes(b'not a font')
    _, problems = own_fonts.find(str(tmp_path))
    assert any('unzip it first' in p for p in problems)
    assert any("broken.ttf is not a font file" in p for p in problems)
