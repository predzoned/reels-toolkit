# Video effects

Four calm, face-tracking effects baked into the cut a-roll, before Remotion adds captions, panels and sounds.
`core/scripts/effects.py` finds the speaker's face and cuts them out of the room, so a word can sit **above
their head** and the room can dim or soften around them. The creator's own pixels are never changed: no grade,
tint or blur ever lands on the person.

## The four (profile `effects: auto`)
With `effects: auto` (the default), every reel gets **2 or 3** of these four, where the script has the moment.
With `effects: off`, none unless the creator asks. `effects.py` fills in the look's colors (Big Word: cream
word, brick line; Big Word Pop: white word, Pop red line).

| `fx` | The moment | What it does | Fill in | Sound (in `Reel.tsx`) |
|---|---|---|---|---|
| `key-word` | the key term, or the answer is named | the word fades in and rises above the head, thin serif, the whole word readable | `text`: one word from that line | soft `swish` |
| `reveal` | the turn: "the answer is...", the tool or idea is named | the room dims, the creator stays lit, a gentle push | | `swell` |
| `takeaway` | the lesson or warning ("remember...") | a slow push-in while the room softens | | none, or a soft `whoosh` |
| `old-way` | the habit or myth being replaced | a word appears above the head, a thin line crosses it out | `text`: the old way, in the creator's words | `scribble` as the line lands |

- About 3 s each (2 to 4), never two in a row, and spread over the reel. Full face only, and the effect takes the
  place of a punch-in there (remove that `PUNCH`), never on top of one.
- `key-word` and `old-way` hide the captions for their window (the word replaces them), so pick a stretch where
  the hidden words are the word shown or a short lead-in to it. Captions come back as the word fades.
- They need room above the head; `effects.py` checks each one and stops on a close-up. Use `reveal` or
  `takeaway` there, or skip it.
- Big Word and Big Word Pop use the same four.

## How to use them in a reel
1. Pick moments from the plan (step 5 of `edit-explainer-reel`, step 4 of `edit-app-promotion-reel`). Short windows look best, 2 to 4 s, and few of them, so they
   stay special.
2. Write `.work/<reel>/effects.json`. Time them to spoken words like `T()` in the scenes, so they move with the cut:
   ```json
   {"effects": [
     {"fx": "key-word", "start": ["02", "secret", 0, "s", -0.2], "end": ["02", "simple", 0, "e"], "text": "secret"},
     {"fx": "takeaway", "start": 41.2, "end": 44.0}
   ]}
   ```
   A cue is `[clip, word, nth=0, 's'|'e', shift=0]`; plain numbers are reel seconds.
3. Check frames first (fast): `uv run python core/scripts/effects.py <reel> --still 3.1,42.5`, the middle of each
   effect, and look at `.work/<reel>/stills/fx*.png`. Fix anything that covers the face or mouth, is cut off at an
   edge, or sits under the platform buttons (below y 1600 of 1920): move it (`x`, `y`), shorten the text, or
   pick another effect.
4. Apply: `uv run python core/scripts/effects.py <reel>` (under a minute for a 2-minute reel). It writes
   `app/public/aroll_fx.mp4` and the preview plays it. Then take `app.py <reel> stills` at the same moments, to
   see the effect with captions and panels on top.
5. **After every new cut** (`prep_aroll.py` + `captions.py`), run `effects.py <reel>` again: `captions.py` points
   the preview back at the plain a-roll. To remove all effects, empty the list and run it.

## Options
All optional, except `text` on the two word effects.

| `fx` | Options |
|---|---|
| `key-word` | **`text`**, `color` (the word, `#RRGGBB`), `size` (1 = normal, 0.8 = smaller), `x`, `y` (move it: a part of the frame's width or height, `-0.05` is 5% left or up) |
| `old-way` | **`text`**, `at` (when the line is drawn: seconds into the effect, 0.7, or a word cue), `color` (the line), `word_color`, `size`, `x`, `y` |
| `reveal` | `push` (how far it moves in, 1.08; 1 = no push), `dark` (how much light the room loses, 0.84) |
| `takeaway` | `zoom` (how far it moves in, 1.12), `blur` (how soft the room gets, 1 = normal, 0 = none) |

A `note` on an effect is ignored: use it to say why the effect is there.

## Fitting them with the scenes
- Effects are part of the video, so everything in `ARoll.tsx` moves them too. Over an effect's window: **full
  face** (no split-screen panel, the video window would crop the effect), no `PUNCH` or `DARKEN`, and no
  cutaway. The jump-cut zoom (1.04 to 1.09) is fine.
- Captions still show, except under `key-word` and `old-way` (hidden automatically); never show the same words
  twice.
- Don't repeat what the captions say in effect text: give the picture or the one key word.
- Effects are silent: add a sound effect in `Reel.tsx` on the moment it lands (see the table above).
- `reveal` and `takeaway` already move the camera in; one effect at a time (`effects.py` stops when two overlap).
- Close framing leaves little room above the head: a word there can crowd the face. Check the stills.
- A hand that waves through the shot can be taken for the room for a frame or two, so it may dim or soften with
  it. Pick a stretch where the hands are still, or check the stills there.

## Keep it honest, keep the face
- The words come from the creator or the script, never made up.
- The person stays exactly as filmed in every effect, whatever `video_grade` says: only the room dims or softens,
  and a push-in is a camera move, not a change to the face.
- Each effect needs the creator's face in the shot; `effects.py` stops and says so when it finds none.
