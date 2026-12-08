# The choice round: cover, end card, music (picked in the preview)

Every use case lets the creator pick these three in the preview (Remotion Studio), **before the final render**,
so the reel renders once. You prepare the options in `.work/<reel>/app/src/choices.ts`; the creator picks with
the drop-downs on the "Reel" composition (`schema.ts`). Studio writes each pick into `Root.tsx` (`defaultProps`)
right away, and `render.py` uses what is saved there. Check the picks with `app.py <reel> picks`.

Commands run from the repo root: `uv run python core/scripts/<name>.py ...`. The drop-downs list exactly the
options you put in `choices.ts`. Four of each is the usual number. When the creator wants more to choose from
(or the profile says so), go up to 8 covers (A to H) and 6 end cards: the option sheets wrap to rows of four.
Good extra frames are often outside the reel itself: the smile right after the last line, the laugh after a
blooper.

## Cover (up to 4 options, A to D)

The cover is frame 0 of the reel (galleries and default platform covers use it; it flashes for only 1/30 s in
playback) and is also saved as `generated-output/<reel>/cover.jpg`.

1. `frames.py scan <reel>` and look at `.work/<reel>/options/candidates_*.jpg` (ranked) and
   `candidates_edges_*.jpg` (each clip's first and last moments, where natural smiles often are). The ranking is
   crude; pick by eye.
   Look first at the seconds before the first word and after the last one: creators often pose for the cover
   there (a smile and a gesture, not talking), and the ranking can miss it. When there is such a pose, it is
   option A. In one long take with retakes, that means the start of the recording, well before the first kept
   take: look at the first two minutes (`frames.py grab` a frame every few seconds), where a pose with a prop
   for the cover and a plain smile for the end card often are.
2. Pick 4 that look good: eyes open, sharp, a real smile or engaged look, hands not covering the face, and some
   variety (big smile + gesture, friendly no hands, calm smile). `frames.py grab <reel> <label>` for each
   (label = `<clip>_<n>`, time = (n-1) x 0.25 s).
3. In `choices.ts`: fill `COVER_TEXT` from the hook (title lines, optional big badge, chip, sticker, sticker icon;
   the same text on every option) and `COVER_OPTIONS` = `{A: {img: '<label>'}, B: ..., C: ..., D: ...}`.

## End card (up to 4 options, 1 to 4)

Rule: framed like a **1x1 ID photo in a round frame: from the shoulders to the top of the head, with all the
hair inside and a little space above it, head centered.** A face filling the circle, or cut hair, is wrong.

1. Pick 4 smiling frames (closed-mouth smiles at clip ends are often the nicest).
2. `frames.py grab <reel> <label> --full` keeps the full source width (e.g. 1240x1920); the 9:16 crop is too
   narrow for head and shoulders.
3. `frames.py avatar <reel> <label>_full` prints an `AvatarSpec` (window from the face box). Put each one in
   `AVATAR_OPTIONS` as `'1'`, `'2'`, `'3'`, `'4'`.
4. `app.py <reel> options` renders both sheets (`.work/<reel>/options/cover_options.jpg`, `endcard_options.jpg`).
   **Look at every end card**; adjust `top` / `left` / `win` until the rule holds. To check one spec alone:
   write `[["EndOpt", {spec}, "../options/end_1.jpg"]]` to `.work/<reel>/one.json`, then
   `app.py <reel> one .work/<reel>/one.json`.

## Music

Ducked under the voice. `prepare_reel.py` makes ten tracks (once, kept in `.cache/music`), and the profile's
`default_music` is the first pick:
- Lo-fi (default): warm lo-fi, 92 BPM
- Sunny Startup (A): lively pop, 116 BPM
- Merienda Bounce (B): playful ukulele and marimba, 100 BPM
- Tech Flow (C): sleek chill house, 122 BPM
- Island Hop (D): bright ukulele strum, palm chucks and a whistled tune, 118 BPM
- Sari-sari Swing (E): swingy ukulele, walking bass, finger snaps and glockenspiel, 108 BPM
- Fiesta Pop (F): driving ukulele, four-on-the-floor beat, claps and a marimba riff, 124 BPM
- Soft Pulse (G): minimal electronic, a soft eighth-note pulse over a warm pad, 100 BPM
- Glass Keys (H): mellow felt piano in broken chords over a light beat, 86 BPM
- Night Drive (I): clean deep house, minor chords off the beat and a rolling bass, 120 BPM
- No music (`none`): voice and sound effects only, for a clean, minimal edit

G, H and I are the modern, quieter ones; offer them first.

The creator hears each one under their voice by switching the music drop-down while the preview plays.
Tracks run 4:00 to 4:30; a longer reel loops its track. If none fits, ask what feel they want (instruments,
mood, speed), add a style to `music_options.py` with its own letter and seed, and add it to every list that
names the tracks (search the toolkit for "Fiesta Pop"). It stays for later reels.

## Uploads and screenshots

- A screenshot of a moment from the video: find the matching frame (labels in the sheets, or search near that
  line in the clips), `grab` it at full quality, and add it as an option.
- The creator's own image: `frames.py upload <reel> <image> <name>`. For a cover, ask whether to put the hook
  text on it (`raw: true` uses it as-is). For an end card, run `frames.py avatar` and apply the same 1x1 rule.

## Before the render

`app.py <reel> picks`, confirm the picks with the creator in one line, and render stills of frame 0 and the end
card if anything changed since the preview.
