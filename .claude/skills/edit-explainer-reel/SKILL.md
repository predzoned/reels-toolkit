---
name: edit-explainer-reel
description: >-
  Edits the creator's raw clips of themselves explaining a topic into a finished, hooky 9:16 reel with Remotion: captions, animated graphics, music, cover and end card, plus four calm face-tracking video effects (a word above the head, a spotlight, a slow push-in, a crossed-out word), previewed in Remotion Studio before the final render. Use when the user drops clips in raw/_inbox, says "edit my new clips", "make the reel", wants to add or change a video effect, or wants to change, re-render or fix the cover, end card or music of a reel. Not for a reel that promotes an app: that is edit-app-promotion-reel.
---

# Edit a reel

Turn clips of one person explaining something on camera into a reel people watch to the end: every idea gets a
picture, something changes on screen every few seconds, and nothing covers the face or sits under the
platform's buttons. The creator sees everything in the preview (Remotion Studio) and picks the cover, end card
and music there. **Nothing renders until the creator says so.**

Run every command from the repo root. `<reel>` is the reel's folder name, like `2026-11-03_1430_ai-tools`.
Python: `uv run python core/scripts/<name>.py`. Remotion: `uv run python core/scripts/app.py <reel> ...`.

## Before you start
1. `uv run --no-project --python 3.12 setup/setup.py check --quiet`. If setup was never done (or `uv` is
   missing), ask the creator to type `/setup` first and stop. If something is MISSING, say what and offer `/check`.
2. `uv run --no-project --python 3.12 core/scripts/creator_profile.py check`. If MISSING, ask the profile
   questions, one at a time (the list is in `core/references/profile.md`, "When it's missing"), and write
   `profile/profile.md` in the shape of `profile/example-profile.md`. For the look, open
   `use-cases/explainer-reels/references/looks-preview.html` for them (Big Word is the default;
   skill `design-look` makes one of their own, now or later). Then read the whole profile: its sections hold the creator's rules (caption spelling, standard lines, post captions).
3. Skim `core/references/gotchas.md`.
4. Make a task list, and tell the creator what you'll do and that you'll show a preview before any render.

**Stay inside this reel.** Only list, open or scan files of the reel you're working on. Don't look at other
reels' videos in `raw/`, `.work/` or `generated-output/` unless the creator asks.

## 1. Pick the reel
- **New clips in `raw/_inbox/`:** `uv run python core/scripts/new_reel.py inbox`. Show the videos in recording
  order (file name, time, length) and ask the creator to confirm the order. Mention any clip whose time came
  from the file date. Clips flagged "no sound" or "wide" are probably screen recordings or b-roll. An explainer
  doesn't use them: ask whether to leave them out (they stay in the inbox). When the script has a **Shot list** or the
  reel promotes an app, use skill `edit-app-promotion-reel` instead. A clip flagged "wide", "square" or
  "wider than 9:16" that shows the creator talking can be used: it's cropped to 9:16 around their face, so tell
  them the sides get cut off. A clip flagged "will look soft" is too small for a reel once cropped (a wide clip
  not filmed in 4K, or a clip a chat app shrank): say so now, and ask whether to use it anyway or send the
  original file. If there are scripts, ask which one goes with these clips (the newest is usually right). Then:
  `uv run python core/scripts/new_reel.py create --order "<file1>,<file2>,..." --script <script.md> --topic "<few words>"`
  It moves the clips into `raw/<reel>/` as `1.mov`, `2.mov` ... and prints the reel name.
- **An existing reel** (to change or re-render): `uv run python core/scripts/new_reel.py list` shows reels newest
  first. Confirm which one in one short line. Its `kind` is `app-promotion-reels`? Go on with skill `edit-app-promotion-reel`.
- No script? Ask for it (or the notes and the hook); the hook becomes the cover title.

## 2. Set up and check the framing
- `uv run python core/scripts/prepare_reel.py <reel> --use-case explainer-reels` (safe to run again; keeps your scene edits). It prints the
  look. If the creator wants another look for this reel only, add `--look <key>` (remembered
  for later runs; `uv run --no-project --python 3.12 core/scripts/creator_profile.py looks` lists them, their own too).
  It also prints a note when a profile setting overrides the look's own colors or caption case; mention it once.
- **Log footage.** Clips filmed in a camera's flat log mode (D-Log, D-Log M, D-Log2, S-Log, V-Log ...) look grey and
  washed out, and the file doesn't say which mode was used. When `prepare_reel.py` prints "colors: as filmed" and
  lists conversion files, ask once which mode these clips were filmed in (Normal, or one of the list), and for a
  log mode run it again with `--lut <name>` (remembered for later runs; `--lut none` undoes it). When the framing
  frame below looks grey and flat and `profile/luts/` has no file for it, ask which camera and mode. Each camera
  has its own official conversion file to Rec.709 from its maker (DJI: dji.com/lut; take the plain one, not
  "vivid"). Ask before downloading it (file name, where from, size), save it as
  `profile/luts/<camera>-<mode>.cube` (e.g. `pocket4p-dlog2.cube`), then use `--lut`. The conversion only gives back
  the colors the camera was made to show, so it isn't a grade: `video_grade` still decides the rest.
- Look at one mid-clip frame per shoot to check the framing against `use-cases/explainer-reels/references/style.md` §1
  (`uv run python core/scripts/frames.py grab <reel> 01_0020`, then view `.work/<reel>/app/public/cands/01_0020.jpg`).
  Do this for every clip that gets cropped at the sides (wide, square, wider than 9:16), and tell the creator if
  it prints "Check the framing" or "It will look soft".

## 3. Transcribe and correct
- `uv run python core/scripts/transcribe.py <reel>` (language and name spellings come from the profile).
- Write `.work/<reel>/transcript_fixed.json` (`{"01": "...", ...}`): fix the transcription with `raw/<reel>/script.md`,
  but **keep what was actually said** when the recording differs from the script (the video wins). Follow the
  profile's "Captions on screen" rules.
- Note every line you had to guess; you'll list them for the creator to check.
- Cut spoken words only when the same sentence is said again right after (a real retake). Whisper mishears
  mixed languages, so a real line can read like a stumble. If it looks wrong, transcribe that stretch on its own;
  if it's still unclear, keep it and list it.
- **One long take with retakes** (the clip runs much longer than the script): the first transcript is only a
  map of the takes. Run `segments.py`, remove every earlier take from `segments.json` so the last full take of
  each line stays, then `uv run python core/scripts/transcribe.py <reel> --kept`. It transcribes only what is
  kept, so no caption can land on a cut take, and `transcript_fixed.json` holds only the kept words. Don't run
  `segments.py` again after that: it would bring the cut takes back. Then listen to each kept range on its own
  (transcribe that stretch alone): a false start right before its retake ("So the first thing is…" then the full
  line) hides inside one transcript of both, so only a range-by-range read shows it. Cut the false start.

## 4. Cut pauses, build the a-roll, captions
- In this order: `uv run python core/scripts/segments.py <reel>`, `uv run python core/scripts/prep_aroll.py <reel>`,
  `uv run python core/scripts/captions.py <reel>`.
- If `segments.py` prints "no speech found" for a clip, that clip is left out of the cut and gets no captions.
  Tell the creator which one (it may be b-roll, or a take with the mic off), and leave it out of
  `transcript_fixed.json`: Whisper can write words for a silent clip.
- If the reel plus the ~2.2 s end card goes over 180 s, say so (Instagram caps reels at 3:00).
- Then `uv run python core/scripts/check_cut.py <reel>`, and fix what it lists before building scenes. The
  creator would otherwise find each one in the preview:
  - **Dead air** (a "dead shot"): a bit with no words that the cut kept. Tighten that clip's range in
    `segments.json`, then run `prep_aroll.py` and `captions.py` again. A pause that's part of the delivery
    (a list said slowly) can stay. Tighten only into silence, never to a word's end time: those times come from
    Whisper and end early on a line that trails off, so the last word gets clipped. Keep the end `segments.py`
    found, and trim from the side where nothing is said.
  - **Sound at a shot edge**: a shot ends or starts while the voice is still going. Move that edge out to the
    silence in `segments.json` (back to the range `segments.py` gave, if you had tightened it), then run
    `prep_aroll.py` and `captions.py` again.
  - **Frozen video**: the camera stuttered in the original clip, so the picture stops while the voice goes on.
    Cutting pauses can't fix it. In a pause, cut it out; under speech, cover it with a full-screen graphic
    (`style.md` §6, Full-screen cutaway) from just before to just after.
  - **A word that sounds cut off** (the creator hears a clipped start or ending, though every word is there):
    the cut sits too close to a soft start or ending, or a sound effect lands on it. Move that edge out to the
    silence in `segments.json` and take the effect off that moment. To keep a pause the cutter would trim again
    (a list said slowly, a motto, a beat before a new thought), add the stretch to `"hold"` in `segments.json`
    (`"hold": [[61.07, 70.68]]`, seconds in the clip). Then run `prep_aroll.py` and `captions.py` again.
  - **A short joining word that went missing** ("o", "at", "and" between two halves of a line): Whisper often
    drops it, and it then sits in a tiny gap the cutter trims. Compare the script's joining words with the kept
    words; where one is missing and a shot is split mid-line, join the two ranges in `segments.json`, add the
    spot to `"hold"`, put the word back in `transcript_fixed.json`, and run `prep_aroll.py` and `captions.py` again.
  - **Caption timing**: grab a still there. If the caption is off the voice, check that clip in
    `transcript_fixed.json` (a missing or extra word makes captions slip, most often near a phrase said twice).
- Then `uv run python core/scripts/check_cut.py <reel> --edges` and look at every sheet it prints: each shot's first
  and last frames, close on the eyes. A shot that opens or ends on closed eyes or a look-away feels like the cut
  caught the speaker off guard (a blink in the middle of a shot is fine). Move that edge in `segments.json` to the
  first frame with eyes on the camera, stopping where the voice starts, then run `prep_aroll.py` and `captions.py`
  again.
- A line that drags (slow words, small pauses), or one the creator says is too slow: don't cut it into jump
  cuts. List it in `.work/<reel>/speed.json` (`[{"clip": "01", "from": 29.73, "to": 34.89, "speed": 1.15}]`,
  seconds in the clip; pitch stays the same), then run `prep_aroll.py` and `captions.py` again. Keep it to
  1.1-1.2 (start at 1.15), and put `from`/`to` on a kept range's edges in `segments.json`, so the jump-cut zoom
  doesn't change mid-sentence.

## 5. Build the scenes
- Watch the footage before you plan anything on top of it: `uv run python core/scripts/check_cut.py <reel> --motion`
  and look at every sheet (4 frames a second, with the words said and how loud the voice is). Note where the
  creator points, looks or counts on their fingers, and which words they stress. The transcript alone doesn't
  show this. Then:
  - a panel goes on the side they point or look at in that stretch (a finger pointing up means the panel is
    above); where the hands stay at the chest, either side works
  - a graphic comes in on the gesture that goes with its word, and nothing is drawn over a hand that is showing
    something
  - before you move a panel or retime an animation later, look at that stretch again (`--motion 0:43-1:00`)
- Read `core/references/collection.md` (everything ready to reuse, and the moment each piece is for),
  `use-cases/explainer-reels/references/style.md` and this reel's look in `looks.md`, then plan the beats
  from the script: hook, intro, each explanation, story, takeaway, tip, call to action, sign-off. Decide which
  beats are full face and which are split screen, for each split whether the panel goes below or above the face,
  what each panel shows (a picture of the idea, never the sentence the captions already show), and where the
  punch-ins, chapters, kinetic quote and any full-screen cutaway go.
- Write `.work/<reel>/app/src/plan.ts`, `Scenes.tsx` and the sound effects in `Reel.tsx`. Copy patterns from
  `use-cases/explainer-reels/references/example/` (its README says which scene shows what); time everything to
  spoken words with `T(clip, word, nth, 's'|'e')` so cues move with the cuts. Build from the look-aware
  building blocks (`ui.tsx`, `PanelScene` from `layout.tsx`) and `C`, never hard-coded colors or fonts. One
  color per concept, listed in `KEYWORDS`. Copy patterns, never the sample's words. For extra touches (transitions, effects, light leaks),
  the Remotion plugin's skills (`remotion:...`) have the details, when installed.
- **Video effects.** With `effects: auto` in the profile (the default), plan 2 or 3 of the four calm effects with
  the beats, where the script has the moment: `key-word` (the key term or the answer, one word from that line),
  `reveal` (the turn, when the tool or idea is named), `takeaway` (the lesson or warning), `old-way` (the habit
  being replaced, crossed out). Full face only, about 3 s each, never two in a row; each takes the place of the
  punch-in at that moment, and gets its sound in `Reel.tsx`. With `effects: off`, add none unless asked.
  Read `core/references/effects.md`, write `.work/<reel>/effects.json`,
  check `uv run python core/scripts/effects.py <reel> --still <t1>,<t2>` (it also stops on a close-up with no room
  above the head), then apply with `uv run python core/scripts/effects.py <reel>` in the background. Every word on
  them comes from what the creator said. After any new cut (`prep_aroll.py` + `captions.py`), run `effects.py` again.
- `uv run python core/scripts/app.py <reel> typecheck`, then stills at the busiest moment of every scene:
  `app.py <reel> stills hook=1.5 story=1:01` (a name and its second, or minutes:seconds) and look at
  `.work/<reel>/stills/`. Fix everything on
  the self-check list in `style.md` §9 before the preview.

## 6. Options for the preview
Follow `core/references/choice-round.md`: put the hook into `COVER_TEXT`, up to 4 cover frames in
`COVER_OPTIONS`, up to 4 end-card photos in `AVATAR_OPTIONS` (1x1 ID-photo framing: shoulders to the top of the
head, all the hair inside), all in `.work/<reel>/app/src/choices.ts` (up to 8 covers and 6 end cards when the
creator or the profile asks for more to choose from). Check them with
`app.py <reel> options` and look at both sheets in `.work/<reel>/options/`. If the creator wants other music
than the ten tracks, see `choice-round.md`, Music.

## 7. Preview (the creator reviews; you don't render)
- Start it in the background: `uv run python core/scripts/app.py <reel> preview`. It opens Remotion Studio in
  the creator's browser (if it's already running, it prints the address and exits; share that address).
- Tell the creator, in short lines:
  - Press play on **Reel** to watch it. Captions, graphics and music are all live.
  - On the right, under **Default Props**, the drop-downs pick the **cover**, the **end card** and the **music**.
    A pick is saved as soon as it's chosen.
  - **Cover-options** and **EndCard-options** on the left show every option side by side.
  - Tell me any change (a caption word, a graphic, timing). Say "render" when it's ready.
- Also list the caption lines you had to guess. Changes: edit the files; the preview updates by itself.
- When the creator names a moment by its time ("at 1:16"), run
  `uv run python core/scripts/check_cut.py <reel> --at 1:16-1:20` first. It shows what is said there, with the
  clip and the second in it, so you fix the right spot. Times in the preview and in `reel.mp4` are the same.
- Fix the cause, not just that moment: a wrong caption is the transcript or the alignment, a lag is a frozen
  source frame, a dead shot is a wordless bit the cut kept. Run `check_cut.py` again after a fix that touched
  the cut (and `effects.py`, when the reel has effects), then follow "Learn from the creator's fixes" in `AGENTS.md`.
- A graphic the creator wants gone (or shown differently): rebuild that stretch the way they describe (for
  example full face, then a full-screen graphic, then back to the split), not only delete it, so nothing goes
  blank. Then take a still of each step.
- Not happy with any cover or end-card option: ask for a screenshot of the moment they want, or an image (see
  `choice-round.md`, Uploads).

## 8. Render (only after the creator says so)
- `uv run python core/scripts/app.py <reel> picks` and confirm the picks in one line.
- In the background: `uv run python core/scripts/render.py <reel> --approved`, and check on it in short waits.
  If it stops, run the same command again: finished 30-second pieces are kept.
- Later changes: edit, show the preview again, and render again once approved. If anything changed, the render
  starts over by itself, so old pieces never mix with new ones.

## 9. Check and deliver
- `render.py` prints the frame count; it should match the expected total. Look at `generated-output/<reel>/cover.jpg`,
  a frame from the middle and the end, and a frame at every spot the creator asked you to fix.
- Write `generated-output/<reel>/post-captions.txt` the way the profile's "Post captions" section says, with the
  profile's hashtags first.
- Tell the creator, in a few lines: the reel is in `generated-output/<reel>/` (`reel.mp4`, `cover.jpg`,
  `post-captions.txt`), the caption lines to double-check, and the post captions ready to paste.
- If a graphic you drew for this reel would suit reels on other topics, offer once to add it to the collection
  (`core/references/collection.md`, "Adding to the collection"). Name it and the moment it is for.
- Stop the preview if you started it (stop that background task).

## Keep it honest
- Captions show what was said. Graphics never add claims, numbers or names that aren't in the recording or the
  script; use generic labels ("Rule #1") instead of inventing details.
- App and brand names appear as plain text, never logos.
- Music and sound effects are made by the toolkit, so they're free to use.
