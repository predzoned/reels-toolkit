# Example: a sample explainer reel (~2.5 min)

A complete scene build for a sample script, "the 3 parts of every habit", explained with a bakery analogy
by a made-up health coach ("Alex"). It is a pattern library for new videos: copy the patterns, not the words.

- `sample_script.json`: the 18 clips of the sample script (one entry per recorded clip).
- `plan.ts`: split-screen windows (two of them with the panel above the face), the full-screen list window
  (`LISTS`), the two video-effect moments (`FX`), punch-ins, caption-free and darkened windows, chapters,
  caption keywords (`KEYWORDS`) and two fixed big words (`BIG_WORDS`).
- `Reel.tsx`: layer order and the full sound-effect list, all timed to words with `T()`. The captions get
  `listPlace(LISTS, captionPlace)` so they move under the full-screen list, and `big={BIG_WORDS}`.
- `Scenes1.tsx`: hook (title + topic chips + analogy sticker), intro (name, credentials, goal), analogy scenes
  (smell, counter, first bite), concept mapping (cue, routine, a tiny example flow that lights up step by step,
  reward), recap cards.
- `Scenes2.tsx`: story (a "when" tag, "???", a small plan card that gets crossed out), the mistakes as a
  full-screen `CleanList` with the creator's video in the corner, a "test + tweak" list with a stepping
  highlight, kinetic key-takeaway quote, right/wrong place boxes, planning questions (a list inside a split),
  hand-drawn tip, poll CTA, sign-off.
- `effects.json`: the sample's two calm video effects (see below).
- `choices.ts`: sample cover text and cover / end-card options, as an example of filled-in choices.

Every scene is built from the look-aware building blocks (`ui.tsx`, `layout.tsx`, `list.tsx`) and the palette
`C`, so the sample works in every look. Nothing glitches, shakes or tilts, and no graphic covers the face.
Names, byline and hashtag on the end card come from the profile (`BRAND`). Everything else on screen
(chips, story details, the motto) is this script's own content: rewrite every text and every `T()` cue
for a new video.

## The video effects in the sample
`effects.json` is what a reel's `.work/<reel>/effects.json` looks like with the profile's `effects: auto`: two
of the four calm effects, timed to spoken words (all the rules are in `core/references/effects.md`).

- `reveal` on "Habits work the same way": the room dims and the creator stays lit.
- `old-way` on "I tried to change everything at once": those words appear above the head and get crossed out.

The plan makes room for them. `FX` in `plan.ts` holds the same two windows, there is no punch-in, darkening or
split screen over them, the story scene draws nothing above the head during `old-way`, and `Reel.tsx` gives
each one its sound. In a real reel, `uv run python core/scripts/effects.py <reel>` puts the effects into the
video and hides the captions under the crossed-out words.

The drawn person below has no real face to follow, so the effects can't run on it. In the sample preview those
two moments are plain video with captions.

## Preview it without filming
`make_sample.py` makes fake word timings from `sample_script.json`, a video of a drawn person and the
cover and end-card photos, so the scenes can be looked at. With setup done, from the repo root (a Mac or Linux
shell, or Git Bash on Windows):

```bash
mkdir -p raw/sample && cp <any short video> raw/sample/1.mov      # only so prepare_reel.py has a clip
uv run python core/scripts/prepare_reel.py sample --use-case explainer-reels --look bigword    # or any other look
cp use-cases/explainer-reels/references/example/*.ts* .work/sample/app/src/ && rm .work/sample/app/src/Scenes.tsx
uv run python use-cases/explainer-reels/references/example/make_sample.py .work/sample/app
uv run python core/scripts/app.py sample typecheck
uv run python core/scripts/app.py sample preview
```

To reuse a pattern in a real build, copy the component into the workspace's `app/src/Scenes.tsx` (or keep
Scenes1/Scenes2 and import them in `Reel.tsx` as this example does).
