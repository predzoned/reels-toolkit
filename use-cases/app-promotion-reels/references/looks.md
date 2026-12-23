# The looks for app ads

The default is **Spotlight** (`spotlight`): a dark room with one light on the app, white text, and one bright accent kept for
the key word and the ask. An ad doesn't use the profile's `look` when that one is for explainer reels: `prepare_reel.py` says so
and takes the default here. For another one, add `--look <key>`; a look of the creator's own for ads has
`use_case: app-promotion-reels` in its `look.md` (skill `design-look`).

For a look other than the default, run `uv run --no-project --python 3.12 core/scripts/creator_profile.py look <key>` and follow
its note on how it should feel.

## What an ad look can change
Settings are the same as for every look (`core/references/looks.md`). There is no layout part: where things go is the same in
every ad look, and is written at the top of `remotion/src/stage.ts`.

| File | Exports | Start from |
|---|---|---|
| `captions.tsx` | `captions` | `looks/spotlight/captions.tsx`, or `LineCaption` in core's `caption-kit.tsx` |
| `cover.tsx` | `cover` | `looks/spotlight/cover.tsx`: the hook, and a card with the app |
| `end-card.tsx` | `endCard` | `looks/spotlight/end-card.tsx`: the app, the button, where to go, who is talking |
| `graphics.tsx` | `graphics` | only the pieces you change: `stage` (behind the phone), `Card`, `Mark` ... |

These parts may also import `../promo` (the app's name, line, button, where, disclosure) and `../AppIcon`.

A deep accent (dark blue, red) is hard to read as text over video. Draw `Mark` as a block in that color there, with the text on
top (`OnVideo` in `parts.tsx` says when a piece is over the video).
