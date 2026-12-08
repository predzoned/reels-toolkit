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
