import json

import pytest

import app


@pytest.mark.parametrize('text, seconds', [('61', 61), ('61.5', 61.5), ('1:01.5', 61.5), ('0:08', 8)])
def test_seconds(text, seconds):
    assert app.seconds(text) == seconds


@pytest.mark.parametrize('text', ['', '1:', 'a', '1:2:3'])
def test_seconds_that_cant_be_read(text):
    with pytest.raises(ValueError):
        app.seconds(text)


def test_moments_for_stills():
    assert json.loads(app.shots(['hook=1.5', 'story=1:01'])) == [['hook', 1.5], ['story', 61]]


def test_a_moment_without_a_name():
    with pytest.raises(SystemExit, match='write each moment as name=seconds'):
        app.shots(['1.5'])
