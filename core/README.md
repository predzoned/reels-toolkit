# core

Shared by every use case. Run everything from the repo root; `<reel>` is a reel folder name in `raw/`
(scripts also accept the path `.work/<reel>`).

## Scripts (`core/scripts`, run as `uv run python core/scripts/<name>.py`)

| Script | What it does |
|---|---|
| `new_reel.py inbox / create / add / list` | Clips in `raw/_inbox` (recording time, length, sound; flags a clip with no sound, one that gets cropped at the sides, one too small to stay sharp) → `raw/<YYYY-MM-DD_HHMM[_topic]>/1.mov ...` (each clip keeps its own file type, so `1.mp4` for an `.mp4`) + `script.md`; other footage by name into `screens/`, `scenes/` and `icon.*` (`add`: later); list reels newest first |
| `prepare_reel.py <reel> [--lut <name>]` | `.work/<reel>/`: linked clips, the conversion file for log footage (`lut/`, from `profile/luts/`), Remotion app (core + use case, shared `node_modules`), `brand.json` from the profile, the look (`look.json` and `src/look/`), fonts, sound effects, the ten music tracks, the other footage |
| `footage.py` | Screen recordings, filmed scenes, the app's icon and voice-only clips → files the video code can play, listed in `app/src/footage.json` (used by `prepare_reel.py`) |
| `creator_profile.py check / section / looks / look / edit-look / save-look` | Validate `profile/profile.md`, print one writing-guide section, list the looks, check one, change one, save a draft look |
| `looks.py` | Reads and checks the look folders in `use-cases/<use case>/looks` and `profile/looks` (used by the scripts above). See `references/looks.md` |
| `app.py check-look / share-look <key>` | Checks a look's folder, its code and what it draws; puts a creator's look in the toolkit, ready for a pull request (`look_check.py`). See `references/look-parts.md` |
| `own_fonts.py` | Reads font files in `profile/fonts` or a look's `fonts` folder (used by `looks.py`) |
| `transcribe.py <reel> [--kept]` | Word-timed transcript per clip → `transcript_raw.json` (language and hint from the profile); `--kept` transcribes only what `segments.json` keeps (one long take with retakes) |
| `segments.py <reel>` | Energy VAD per clip; trims head/tail, cuts pauses ≥ 0.5 s, drops short wordless bits, leaves out a clip with no speech (and says so) → `segments.json` |
| `prep_aroll.py <reel>` | Cut, crop to 9:16 (wide and square clips around the face), grade, join, clean the voice, trim pauses ≥ 0.4 s, speed up the lines in `speed.json` → `app/public/aroll.mp4`, `timeline.json` |
| `captions.py <reel>` | Aligns `transcript_fixed.json` (what was actually said) to word timings → `app/src/data.json`; also measures the head, so split screens keep all of it in view |
| `effects.py <reel> [--still 4.5,15] / --list` | The four calm face-tracking video effects from `effects.json` on the cut a-roll → `app/public/aroll_fx.mp4`, which the preview then plays; `--still` saves check frames. See `references/effects.md` |
| `check_cut.py <reel> [--at 1:16] [--edges] [--motion [0:43-1:00]]` | Dead air, frozen video (camera stutters), caption timing and sound at a shot edge on the cut; `--at` prints what is said at a reel time, with the clip and second in it; `--edges` makes sheets of every shot's first and last frames; `--motion` makes sheets of the reel at 4 frames a second, to see the gestures |
| `frames.py scan / grab / upload / avatar` | Cover and end-card candidates, full-quality grabs, uploads, ID-photo avatar framing |
| `frames.py footage <reel> <name> [--at 3-6] [--grab 3.2]` | A recording or scene as a sheet with its seconds and a 0 to 1 scale, to find taps and private things; `--grab` takes one picture |
| `app.py <reel> preview / typecheck / stills / options / one / picks`, `app.py look <key> ...` | Remotion Studio, type check, stills, option sheets, single option renders, the creator's picks; looks drawn as pictures (`look_preview.py`, no reel needed) |
| `app.py study <recording>` | Sheets of frames from a screen recording of a reel someone likes (`look_study.py`) |
| `render.py <reel> --approved` | Only after the creator approved the preview. Resumable chunked render (30 s chunks; starts over if the reel changed), -14 LUFS → `generated-output/<reel>/reel.mp4` + `cover.jpg` |
| `music_lofi.py`, `music_options.py`, `sfx.py` | Synthesized default track, options A to I, sound effects (no samples) |
| `sample_reel.py` | A sample reel with made-up timings and a drawn person, for each use case's `references/example/make_sample.py` |
| `make_sheet.py` | Labeled side-by-side image sheets (handy for ad-hoc comparisons) |
| `person.py` | Finds the creator in a frame: face, hair top, chin, and a cut-out from the room (for `captions.py` and `effects.py`); also picks the 9:16 crop (for `prep_aroll.py` and `frames.py`) |
| `common.py` | Shared paths and helpers (finding ffmpeg/node, UTF-8 subprocess, video probing, sound level per 10 ms, how much of a clip is left as 9:16) |

Work folder after `prepare_reel.py`: `clips/` (01.mov ...), `audio16/`, `prep/`, `scan/`, `options/`, `stills/`,
`render/`, `app/` (Remotion), plus `transcript_*.json`, `segments.json`, `timeline.json` and `effects.json` (when the reel has effects).

`core/models/`: the face finder and the person cut-out that `person.py` uses (sources and
licenses in its `NOTICE.md`). `core/fonts/`: the two serif fonts for words in video effects, with their licenses.

## Remotion base (`core/remotion/src`)

- `lib.ts`: canvas constants, palette (brand accent from the profile), fonts, `T(clip, word, nth, 's'|'e')`
  (time of a spoken word on the cut timeline), `clipStart/clipEnd`, `pop`, `ramp`, `inWin`, `mix`.
- `looks.ts`: the settings of the reel's look, from `look.json`. `parts.tsx`: what a look's own parts have to be. The parts
  themselves are put in `src/look/` by `prepare_reel.py`, so this folder only runs inside a reel.
- `captions.tsx`: word-timed captions, drawn by the look's captions part; `caption-kit.tsx` has what the styles share. Props
  `place(f)`, `hidden`, `keywords`, `big`.
- `footage.tsx`: other footage under the voice: `Device` (a recording in a phone or browser window, with taps, a closer look and covers),
  `SceneClip`, and `cues` that land a moment of a recording on a spoken word. `camera.ts`: the jump-cut zoom.
- `base-graphics.tsx`: the plain graphics every look starts from. `look-kit.tsx`: what every use case's `look-preview/` shares.
- `list.tsx`: `CleanList` (a full-screen list), `CornerVideo` and `listPlace` (captions under a list).
- `progress.tsx`: progress bar + chapter chips. `sound.tsx`: music ducked under speech + timed sound effects.
- `Extras.tsx`: `CoverArt` / `CoverFrame` (frame 0), `EndCard` / `EndCardStill`, and the option sheets, drawn by the look's
  cover and end card; `cover-kit.tsx` has what those share (`AvatarID`).
- `choices.ts`: `BRAND`, `COVER_TEXT`, `COVER_OPTIONS`, `AVATAR_OPTIONS`, `MUSIC_OPTIONS` and their lookups.
- `schema.ts`: the preview drop-downs (cover, end card, music) for the `Reel` composition.
- `graphics.tsx`: ready-made graphics (`RecFrame`, `StepTracker`, `FollowButton`, `LinkInComments`, `CommentWord`,
  `OfferTicket`).
- `ui.tsx` (chips, cards, titles, pop-in helpers, drawn by the look's graphics) and `Icons.tsx` (flat SVG icons).
- `Root.tsx` registers `Reel` (from the use case, with the drop-downs), `Cover-options`, `EndCard-options`,
  `Cover` and `EndOpt`.

## Standards every use case keeps

- 1080x1920, 30 fps; text and key graphics inside x 70 to 960 and above y 1600 (platform buttons).
- Captions follow what was actually said; list guessed lines for the creator to check.
- Voice -16 LUFS before mixing; final mix -14 LUFS; music always on, ducked under speech.
- Reel + end card under 180 s when Instagram matters.
- No brand logos (app names as plain text; an ad may show the app's own icon and screens, when it is the creator's app or its maker
  agreed), no copyrighted characters, no emoji (no color emoji font).
- Nothing renders before the creator approves the preview.

Everything a reel can reuse, and when: `references/collection.md`. See also `references/choice-round.md`, `references/profile.md`, `references/effects.md` and `references/gotchas.md`.
