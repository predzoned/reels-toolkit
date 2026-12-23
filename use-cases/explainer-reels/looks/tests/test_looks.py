"""Every look that comes with the toolkit, of every use case, as everyone gets it: it loads, has only what a look may have, and its code is allowed.
What the looks draw is checked in a browser by `app.py check-look --all` (GitHub runs it for every pull request)."""
import pytest

import look_check
import looks

SHARED = looks.keys(shared=True)


@pytest.mark.parametrize('key', SHARED)
def test_a_shared_look(key):
    look = looks.load(key, shared=True)
    assert look_check.check_files(look, shared=True) == []
    assert look_check.check_code(look) == []


def test_there_are_looks():
    assert 'bigword' in SHARED
