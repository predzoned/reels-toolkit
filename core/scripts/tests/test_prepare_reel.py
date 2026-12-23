"""A reel keeps the kind it was set up with (prepare_reel.py): another skill can't turn an ad into an explainer by accident."""
import sys

import common
import prepare_reel
import pytest


def test_a_reel_keeps_its_kind(tmp_path, monkeypatch):
    for module in (common, prepare_reel):
        monkeypatch.setattr(module, 'WORK', str(tmp_path / 'work'))
    monkeypatch.setattr(prepare_reel, 'RAW', str(tmp_path / 'raw'))
    (tmp_path / 'raw' / 'my-ad').mkdir(parents=True)
    assert common.reel_kind('my-ad') is None
    kind = tmp_path / 'work' / 'my-ad' / '.use-case'
    kind.parent.mkdir(parents=True)
    kind.write_text('app-promotion-reels')
    assert common.reel_kind('my-ad') == 'app-promotion-reels'
    monkeypatch.setattr(sys, 'argv', ['prepare_reel.py', 'my-ad', '--use-case', 'explainer-reels'])
    with pytest.raises(SystemExit, match='set up as app-promotion-reels'):
        prepare_reel.main()
    assert kind.read_text() == 'app-promotion-reels'
