---
name: edit-app-promotion-reel
description: >-
  Edits clips, screen recordings, filmed scenes and voice recordings into a finished, professional 9:16 reel that promotes an app: the app moving in a phone with taps on the spoken word, story scenes, captions, cards, sound, a cover and an end card with one clear ask, previewed in Remotion Studio before the final render. Use when the user wants an ad, promo, launch or demo reel for an app, website or tool edited, drops clips and screen recordings for one in raw/_inbox, or wants to change, fix or re-render an ad reel.
---

# Edit an app promotion reel

Work like the three people an ad needs. **The advertiser** asks: does the right viewer see their own trouble in the first seconds,
and know the one thing to do at the end? **The videographer** picks the shot that shows it best. **The editor** cuts everything that
doesn't help. The creator reviews in the preview. **Nothing renders until the creator says so.**

The cutting, captions, preview and rendering are the same as for an explainer, so this skill uses the steps of
`.claude/skills/edit-explainer-reel/SKILL.md` and only says what is different. Open it now and keep it at hand: "Before you start",
"Stay inside this reel" and "Keep it honest" count here too. Where the two differ, this one wins.

## 1. Pick the reel and sort the footage
- `uv run python core/scripts/new_reel.py inbox`. Match every file with the script's **Shot list**, and show the creator one short
  list to confirm:
  - **clips**: they talk on camera, in order. A voice recording (`.m4a`, `.mp3`) counts as a clip.
  - **screens**: recordings or screenshots of the app
  - **scenes**: filmed moments without talking
  - **icon**: the app's own icon, when it is theirs or its maker agreed
- Then create it, with the names from the shot list:
  `uv run python core/scripts/new_reel.py create --order "<clip1>,<clip2>" --script <script.md> --topic "<few words>" --screens "<file>=<name>,<file>=<name>" --scenes "<file>=<name>" --icon <file>`
  Leave out what isn't there. Footage that comes later:
  `uv run python core/scripts/new_reel.py add <reel> --screens "<file>=<name>"`
- Something on the shot list is missing? Say which line it was for and what you can do without it (the creator's face, a card,
  another part of a recording). Ask for it only when the ad doesn't work without it: the app itself always has to be seen.
- **An existing ad** (to change or re-render): `uv run python core/scripts/new_reel.py list`, and confirm which one. Its `kind` is
  `explainer-reels`? Go on with skill `edit-explainer-reel`.
- No script? Ask for the app, the one ask, and who made it (with the disclosure), or offer skill `write-app-promotion-script`.

## 2. Set up, and look at everything
- `uv run python core/scripts/prepare_reel.py <reel> --use-case app-promotion-reels`. It gets the recordings, scenes and icon ready too. Run it
  again after adding footage. The look is the default one for ads unless the creator names another (`--look <key>`).
- Log footage, and the framing check: step 2 of the explainer skill. `--lut` also goes over the scenes.
- `uv run python core/scripts/frames.py footage <reel> <name>` for **every** recording and scene, and look at each sheet. Write down:
  - **private things**: real names, faces, messages, numbers, balances, notifications. Tell the creator what you saw, and whether you
    cover it (`hide`) or a new recording is better. Never leave it for them to find.
  - the second of each tap and of each result, and where on the screen it is (the sheet has a scale). `--at 3-6` looks closer.
  - what is slow (loading, typing), and what isn't true to the script (another price, an older version)
  - for a scene: the best 2 to 4 seconds, and which part of a wide picture has to stay in view

## 3. Words and cut
Steps 3 and 4 of the explainer skill, all of them: transcribe, correct, cut the pauses, captions, `check_cut.py`, `--edges`. An ad is
short, so be stricter: a line that says the same thing twice goes, after asking the creator. Leave the pause before the turn (`"hold"`).
If it runs over about 75 s, say so, and name the beat you would cut.

## 4. Plan it like an ad
Read `use-cases/app-promotion-reels/references/style.md` (the feels, showing the app, the graphics) and
`use-cases/app-promotion-reels/references/looks.md`. Then watch the clips: `uv run python core/scripts/check_cut.py <reel> --motion`.

Write the plan for yourself before any code, one row per line of the script: what is said, what the viewer should feel or learn,
the shot, the graphic (often none), the sound (often none). Check it against this:
1. **The feel** the script chose leads: `style.md` §2 says how much face, app and scene that means.
2. The trouble is **seen** before it is explained, and the app is seen doing the one thing before it is praised.
3. Every line has the best shot you have. The creator's face is for lines with feeling, a screen for "how", a scene for "when".
4. The turn has air around it, and the last ten seconds hold one ask.
5. With the sound off it still makes sense.

## 5. Build it
In `.work/<reel>/app/src/`, with the example next to you (`use-cases/app-promotion-reels/references/example/`):
- `promo.ts`: name, line, button, where and disclosure, from the script's **On screen** list. Never empty the disclosure by yourself:
  when the script has none, ask who made the app and whether anything was given for this reel.
- `plan.ts`: `SHOTS` (all options are in `stage.ts`), with `cues` and `taps` on spoken words, `PUNCH`, `KEYWORDS` (the app's name and
  the result, no more), `NO_CAPTIONS` where a title or the ask shows the same words.
- `Scenes.tsx`: the pieces of `AdGraphics.tsx`, timed with `T()`. Draw something new only when none of them fits.
- `Reel.tsx`: the sounds, each on something that happens on screen.
- Video effects (`core/references/effects.md`): at most two, only where the creator is full screen, and only when the line asks for it.
- `uv run python core/scripts/app.py <reel> typecheck`, then stills at every moment `style.md` §9 names:
  `uv run python core/scripts/app.py <reel> stills hook=1 tap=14.2 ask=52`. For each tap, take one still on it and one a second later.
  Fix everything on that list before the preview.

## 6. Cover and end card
`core/references/choice-round.md`, as in the explainer skill, with these differences: the cover has the hook's title (2 to 6 words)
and the app's card comes by itself; pick a face that fits the trouble or the relief, not a pose. The end card shows the app, the
button and the place, with the creator small under it.

## 7. Preview, render, deliver
Steps 7 to 9 of the explainer skill. On top of those:
- With the preview link, tell the creator: what you left out and why, every claim, price and number on screen with where it comes from
  (the script's **To check** list), and anything private you covered. Ask them to watch it once **without sound**.
- Before the render, get a clear yes that the claims are still true today, and, for an app someone else made, that its maker is fine with
  the icon and the recordings.
- `generated-output/<reel>/post-captions.txt`: from the script, with the disclosure in the first two lines. Tell the creator which
  switch to turn on when posting (TikTok: "Disclose commercial content", with "Your brand" or "Branded content"; Facebook and
  Instagram: the paid partnership label when they were paid or given something), and to put the link where the reel says it is.
- After a fix, follow "Learn from the creator's fixes" in `AGENTS.md`. Rules for ads go in this skill or in the use case's `style.md`.
