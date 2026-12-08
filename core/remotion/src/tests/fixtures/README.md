Files a reel makes for itself (`prepare_reel.py`, `captions.py`), so the tests can run the reel code: `data.json` (a few
words and a measured head), `look.json` (Big Word, as `looks.for_video` writes it) and `plan.ts` (the look preview's).
Make `look.json` again after changing Big Word's settings: `core/scripts/tests/test_looks.py` says when it is out of date.
