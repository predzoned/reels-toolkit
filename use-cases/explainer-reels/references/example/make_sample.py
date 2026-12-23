"""Build a previewable sample from sample_script.json, without filming anything.

  uv run python use-cases/explainer-reels/references/example/make_sample.py <app_dir>

Writes made-up word timings, a video of a drawn person and the photos choices.ts names, so the example scenes can be looked
at. The drawing is no real face, so the video effects in effects.json can't run on it.
"""
import json
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', '..', '..', 'core', 'scripts'))
import sample_reel  # noqa: E402

with open(os.path.join(here, 'sample_script.json'), encoding='utf-8') as f:
    sample_reel.write(sys.argv[1], json.load(f), cover='06_0008', avatar='06_0009_full')
