"""A toolkit of its own for each test: the explainer use case's settings, looks and parts in a temporary folder, and an
empty profile, so tests never touch the real looks or the creator's files."""
import os
import shutil

import pytest

import common
import creator_profile
import looks
import own_fonts

REAL = os.path.join(common.ROOT, 'use-cases', 'explainer-reels')


@pytest.fixture
def toolkit(tmp_path, monkeypatch):
    cases = tmp_path / 'use-cases'
    uc = cases / 'explainer-reels'
    uc.mkdir(parents=True)
    shutil.copy(os.path.join(REAL, 'use-case.json'), uc)
    for d in ('looks', 'parts'):
        shutil.copytree(os.path.join(REAL, d), uc / d, ignore=shutil.ignore_patterns('tests'))
    profile = tmp_path / 'profile'
    (profile / 'looks').mkdir(parents=True)
    monkeypatch.setattr(looks, 'USE_CASES', str(cases))
    monkeypatch.setattr(looks, 'OWN', str(profile / 'looks'))
    monkeypatch.setattr(looks, 'DRAFTS', str(tmp_path / 'drafts'))
    monkeypatch.setattr(own_fonts, 'FOLDER', str(profile / 'fonts'))
    monkeypatch.setattr(creator_profile, 'PROFILE', str(profile / 'profile.md'))
    return tmp_path

