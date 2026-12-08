# Style guide: explainer reels

The goal is a reel people watch to the end: something changes on screen every 2 to 4 seconds, every
idea gets a picture, and nothing covers the creator's face or sits under the platform's buttons.
The worked example (`references/example/`, a sample "3 parts of a habit" reel told with a bakery analogy)
is the reference; copy its patterns, not its words.

## Contents
1. Canvas and safe zones
2. Look (colors, fonts, icons): the looks are in `looks.md`
3. The layouts: full face, and split screen with the panel below or above
4. Captions
5. Hook (first 3 seconds)
6. Scene patterns by beat
7. Motion and editing rhythm
8. Sound
9. Self-check before the choice round

## 1. Canvas and safe zones
- 1080x1920, 30 fps. Source clips are cropped to 9:16 around the center and graded lightly
  (contrast 1.05, saturation 1.12, light sharpen), unless the profile says `video_grade: none`. Then the footage
  stays exactly as filmed, and no color effect goes over the face either.
- The framing is measured, not assumed: `captions.py` finds the hair top and the chin (data.json `head`) and
  `layout.tsx` fits the split screens and the full-face captions to them, so **the whole head stays in view**. A
  close-up is shown as a smaller card with round corners in a split; a wider shot keeps the full width. Don't set
  these by hand. Still check one still of each split, above all when clips in one reel are framed differently: there
  is one fit for the whole reel.
- A face low in the frame (chin below y ~1380; `captions.py` says so): the splits still fit, but full-face captions
  would touch the mouth. In the reel's `layout.tsx`, put them just above the hair, and full-face graphics in the wall
  above the head, because the chest is under the platform's buttons. Big text that needs a darker video gets a soft
  shade on the wall only. Leave the sticker off the cover: it would cover the mouth. Captions can't glide from above
  the head to a panel below without crossing the face, so switch their place in one step and hide them
  (`NO_CAPTIONS`) for the few frames of that layout change.
- Platform UI covers the bottom ~300 px (y > 1600) and a right rail of buttons (x > 960, y 900 to 1500).
  Keep text and key graphics inside x 70 to 960 and above y 1600.
- With the panel above, the panel is y 120 to 620 and the video starts at y 640 with the face at the same size as
  below, so the chin stays at or above y ~1600, clear of the platform UI.
- A thin progress bar runs along the very top, in the look's style.

## 2. Look
- Every reel has one look: **Big Word** (`bigword`, light, the default), **Big Word Pop** (`bigword-pop`, the same
  look with dark panels) or the creator's own (`profile/looks/`). The profile's `look` setting picks it;
  `prepare_reel.py <reel> --look <key>` changes it for one reel. The colors, fonts, captions and do's and
  don'ts are in `looks.md`; read it before building scenes.
- Build scenes from the building blocks in `ui.tsx` (`Chip`, `Card`, `Badge`, `Mark`, `Em`, `Label`, `Title`,
  `HeadBlock`, `MapHeader`) and the palette `C`. They draw themselves in the reel's look, so don't hard-code
  colors, fonts, shadows or card corners (`corner(24)`, not `24`): use `C.text` for text on panels, `C.yellow` for the accent, `HeadBlock` for titles
  over the video. A drawing or icon inside a `HeadBlock` takes `HEAD_TEXT`, and one inside a glass `Chip` takes
  `GLASS_TEXT`: those sit on the bare video or a dark tag, where `C.text` (ink in the light look) disappears.
- One color per concept, used consistently across the whole video: the concept colors `C.front`, `C.back`,
  `C.db`, `C.ai`, `C.red` (blue, orange, green, purple, red in each look's own shades).
- Fonts come from `@fontsource` packages, copied into each reel and loaded with `FontFace` in `lib.ts`
  (`FONT`, `LABEL` and `NOTE` from the look, Inter in Big Word, and `HAND` = Caveat for handwriting), so the preview and the render work offline.
- Icons are simple flat SVGs drawn in `Icons.tsx` (bowl, bread, pot, notebook, shelf, gear, cylinder,
  bug, check, cross, arrow, bulb, comment, magnifier, sparkle, monitor, document, camera, scissors, link, seat).
  Draw new ones the same way.
  Don't use emoji: they look different on every computer, and some have no color emoji font at all.
- No brand logos or trademarks: name apps and products as plain text chips or generic UI
  ("Music app", "E-wallet / Send money"). No copyrighted characters.

## 3. The layouts
The look's `layout` sets where things go (`core/references/looks.md`). The numbers below are for `split`, the default. For a look
with a `layout.ts` of its own, the positions are in the comment at the top of that file. In
`floating-card` and `corner` you plan the same way (`SPLITS`, `PanelScene`, panel below or above), and `layout.tsx` places the
video, the captions and the panel. Two things to keep in mind there:
- **`floating-card`**: the video ends at y 1590 and at x 56 and 1024, also in full face. Keep full-face titles and chips on
  it: white text on a light background vanishes.
- **`corner`**: in a split the creator is in a box, x 480 to 960, at y 90 to 730 (panel below) or y 905 to 1545 (panel above).
  Nothing else goes there. Gestures are small in the box, so when the hands show something, stay in full face.

**Full face** (default): video fills the screen; captions centered at y ~1330 (chest), lower
under the chin of a close-up (down to y ~1475); small chips or
titles at the top (y 110 to 560, over the background and hairline).

**Split screen** (explanations, lists, diagrams, examples): the video window shrinks and a panel shows
the graphics. Each window in `SPLITS` (plan.ts) puts the panel **below** or **above** the face: a third value
`'below'` / `'above'`, or none for the profile's `panel` setting. `PanelScene` (from `layout.tsx`) places a
scene's panel by itself, so the scene code is the same in both positions.
- **Below**: the video takes the top 970 px (the face moves up to fit) and the panel takes y 1115 to 1615.
  Captions anchor their bottom edge at y ~1092 (just above the panel) and grow upward, so two-line captions
  never cover the panel header. There the caption is one line on a dark tag (`looks.md`).
- **Above**: the panel takes y 120 to 620 and the video moves down to start at y 640, face the same size.
  Captions anchor their top edge at y ~676, over the hair, and grow downward (never down to the eyes).
- A caption never sits on the line where the video meets the panel. It keeps about 30 px clear on both sides
  (`CAP_GAP` in Big Word's `layout.ts`): from the video's edge, and from the first thing in the panel. If a reel's own
  layout moves the video or the panel, move the captions with it and keep that room.
- The creator's own movement decides first: watch that stretch (`check_cut.py <reel> --motion`) and put the
  panel on the side they point or look at. A panel below someone pointing up looks like a mistake.
- Where their hands stay at the chest, use **above** for lists, headlines and anything the viewer should read
  first (the eye starts at the top), and **below** for diagrams and longer explanations, where the face at eye
  level matters more. Mixing both in one reel is fine; two splits back to back with different positions morph smoothly.

Switching modes animates over ~0.35 s with a whoosh. Use full face for the hook, intro, emotional or story
moments and punch-ins; split screen whenever there is something to show. Alternate them; long stretches of
either get dull.

## 4. Captions
- Word by word, in chunks of up to 3 words / ~16 characters, breaking at punctuation and clip changes.
- The look sets the caption style (`captions` in its `look.md`: `core/references/looks.md`). `karaoke` and `simple-line` join
  the chunks into longer lines by themselves. The default is `big-word`: a small white line with one big key word in the accent, each word arriving as it
  is said. It picks the big word itself, and `BIG_WORDS` in plan.ts fixes a wrong pick. Details in `looks.md`.
- Keywords (`KEYWORDS` in plan.ts) get their concept color, also when they are the big word.
- The profile's `caption_style: upper` puts them in capitals; `auto` and `sentence` keep them as said.
- Hide captions while a big kinetic quote shows the same words (`NO_CAPTIONS`).
- Captions follow what was actually said in the recording, not the script.

## 5. Hook (first 3 seconds)
- Frame 0 is the cover (see `core/references/choice-round.md`), so the gallery and default cover look good.
- From frame 1: a zoom-out reveal (1.22 to 1.0 over 0.9 s) and the hook title (`HeadBlock`, with a `Badge`
  for a number) popping in at once.
- Every name or number in the hook gets its own pop-in chip with a pop sound, placed beside the head.
- When the hook names the analogy or promise, swap the title for a sticker card (icon + label) with a
  whoosh and a ding.

## 6. Scene patterns by beat
Write each beat as its own component that returns null outside its window; time everything to
spoken words with `T(clip, word, nth, 's'|'e')`, never to hard-coded seconds.
- **Intro**: the creator's name in big type with an accent underline swipe, the brand chip, then credential
  chips (role, years of experience) as they say them, then the goal line with the key word in a concept color.
- **Analogy scene** (split): build the everyday picture piece by piece as each noun is spoken
  (shelf of breads on "bread", smell lines on "smell", pointer tap with ripple + click on "point").
- **Mapping** (split): header "analogy chip → CONCEPT WORD" (the concept word pops big in its color), then a
  simple visual (a bulb for the trigger, gears that speed up, sparkles for the good feeling),
  with chips appearing on their words.
- **Example** (split): a tiny flow of cards that light up in order as each step is said
  (buzz → unlock → open app).
- **Recap** (split): three cards side by side, one per concept, popping in sequence.
- **Story** (full face): one small tag for when or where, a calm video effect for the old way (`old-way`, with
  nothing drawn above the head meanwhile), a "???" for confusion, and a small flat drawing above the head for
  the mistake (a plan card whose lines get crossed out). No sticker, and the video stays as filmed.
  Then a clean list of what went wrong, each number in the color of the concept it belongs to.
- **Camera frame** (full face, when the line is about filming, recording or being on camera): `RecFrame` from
  `graphics.tsx`, white corners and a blinking REC tag, so the video itself is the example:
  `<RecFrame f={f} a={T('03', 'record') - 0.1} b={T('03', 'done')} />`. Add `wave={T('03', 'voice') - 0.1}` for
  moving bars when the voice is named. About 3 s, once or twice a reel, with a `shutter` as it lands. Nothing else
  at the top meanwhile (no chapter chip, title or word effect).
- **Term or method** (split): term title + plain meaning, and a visual that acts it out (a day-by-day
  list with a highlight stepping line by line for "testing step by step").
- **Key takeaway** (full face, darkened, punch-in): label chip, then the sentence word by word in
  100+ px type with the key words in the accent; captions hidden.
- **Apply it** (split): before/after or right/wrong boxes with ✗ and ✓ stamps.
- **Friendly tip** (split): bulb tag with a ding, then a sheet in the look's colors where the boxes and labels
  are drawn by hand (stroke-dash animation, Caveat font) with scribble sounds.
- **Step tracker** (full face, as each step starts): `StepTracker` from `graphics.tsx`, the same `steps` each time
  with the next `on`, for 1 to 3 s before the step's own scene. It takes the place of a chapter chip there.
- **CTA**: the graphic for what the creator really asks, from `graphics.tsx`: `CommentWord` ("comment ..."),
  `LinkInComments`, `OfferTicket` (a price) in a split, or `FollowButton` at full face. For a question to the
  viewer, a poll card with the options as bars and a comment icon.
  - The split ones go inside a `PanelScene`:
    `<PanelScene f={f} a={a} b={b}><CommentWord f={f} word="GUIDE" at={...} send={...} /></PanelScene>`.
  - Prices, seats and promises only as the creator said them. `CommentWord` gets its `reply` only when they
    promise to send something. Hide the captions while the price shows (`NO_CAPTIONS`).
  - Keep the words short: long text shrinks to fit.
- **Sign-off** (full face, darkened): the motto in big Caveat words, then a "See you!" chip.
- **End card** (~2.2 s after the last word): avatar circle, brand name, byline, hashtag chip.
- **Chapter chips** at the top left for 3 s at each new section ("1 The bakery", "2 The 3 parts" ...).
- **Full-screen cutaway** (to show "a lot of" something, or to cover a camera stutter that `check_cut.py`
  found): go in from full face, not from a split. The graphic fills the whole screen with a whoosh and a slow
  3% zoom, then cuts straight into the next split with a softer whoosh; that split slides in hidden under it
  and gets no whoosh of its own. Keep one band of the graphic clear for the captions, and move them
  there: give `Captions` a `place(f)` that returns `{y, anchor: 0.5, surface: 'panel'}` inside the cutaway and
  `captionPlace(f)` outside it. Time its start and end to words with `T()`.

- **Clean list** (full screen, for steps, parts or reasons the viewer should read as a list): `CleanList` from
  `list.tsx`. The frame becomes the panel color and each line comes in with its number on its word. It follows
  the cutaway rules above (in from full face, straight cut into the next split), and its window goes in `LISTS`
  in plan.ts so the captions sit in the band under the list. Lines are a few words, not the spoken sentence.
  It is the usual way to show a list. The creator stays on screen while it shows: their own video in a small
  rounded box at the bottom right (`CornerVideo`, on by default; `captions.py` finds the head-and-shoulders crop),
  with the captions in the band between list and box. Leave it out only when asked (`me={false}`, and
  `listPlace(LISTS, captionPlace, false)`). Check a still: the box must not cover a list line.

Graphics show the idea; the captions already show the words. So a card never just repeats the sentence being
said, and a word on screen appears once: if the captions say it, a title, a note and a label don't repeat it
at the same moment.

## 7. Motion and editing rhythm
- Pauses are cut (≥0.5 s per clip, then ≥0.4 s on the joined a-roll), leaving ~0.24 s of air.
- Jump cuts alternate zoom 1.00 / 1.09 (1.00 / 1.04 in split mode), plus a slow 2.5% drift per segment.
- Punch-ins (1.14 to 1.22) on key lines: the "same way" turn, the takeaway, the sign-off.
- With `effects: auto`, 2 or 3 of those full-face moments get a calm video effect instead of the punch-in
  (a key word above the head, a spotlight, a slow push-in, a crossed-out word): `core/references/effects.md`.
- Graphics rise in softly out of a blur (`popStyle`); panels slide in from the side; nothing just appears.
  Keep bounces and wiggles out.
- A mistake, or something breaking, gets a small flat drawing above the head with a click (the example's
  `Story` scene in `Scenes2.tsx`: a plan card whose lines get crossed out). Scenes have no glitch: nothing
  shakes the video, shifts its colors or lays bars over it, because that would change the creator's face too.

## 8. Sound
- Voice: high-pass 80 Hz, light denoise, presence boost, compression, -16 LUFS; the final mix is set
  to -14 LUFS (TikTok/Facebook).
- Music: on unless the creator picks "No music". Default = the lo-fi track (`music_lofi.py`), normalized
  around -10.8 LUFS, played at 0.09 under speech and 0.17 in gaps (smoothed), rising to 0.3 on the end card,
  then fading out. Tracks run 4:00 to 4:30; a longer reel loops its track. The ten tracks are listed in
  `core/references/choice-round.md`.
- Sound effects at 0.1 to 0.4: whoosh on layout and chapter changes, pop on chips and cards, click on
  taps and on a mistake's drawing, ding on reveals and the tip, scribble on handwriting, riser into the takeaway.
  Don't put more than one effect in the same half second.
- Name the moment, not the file: `sound.tsx` plays the modern set for those cues (whoosh becomes
  the soft `swish`, pop the small `blip`, click the crisp `tick`). The modern set also has `hit` (a deep, soft
  hit for the start of a new part or a full-screen list), `shutter` (a camera shutter) and `swell` (a short low
  rise into a cut); name those directly. Most of `hit` is too low for a phone speaker, so use it
  for weight, never as the only cue for something the viewer must notice.
- Keep effects off soft word edges. The whoosh for a layout change starts at the cut, never before it: before
  it, it covers the quiet end of the line and the word sounds cut off. A line said softly (a greeting, a motto,
  a sentence that trails off) gets no effect at all.

## 9. Self-check before the choice round
Render stills (`app.py <reel> stills`) at the busiest moment of every scene and look at them at full size:
- nothing covers the mouth or eyes; nothing important at y > 1600 or under the right rail
- two-line captions don't overlap panel headers or chips
- in a split, the caption has clear room above and below it (about 30 px): it doesn't touch the video's edge
  or the first thing in the panel
- each panel's last item is visible for at least ~0.8 s before the panel leaves (start lists on an
  earlier word if the clip ends right after the last item)
- every T() cue lands on the right word (a wrong cue shows up as a chip popping on the wrong line)
- each panel position you used (below and above) at its busiest moment, and a split that starts right after
  one with the other position
- captions over bright clothes or a bright wall are still readable, and in Big Word (light) nothing on a
  panel is white text
- no card repeats the line being said, and no word shows twice at once (captions plus a title or label)
- over a full-screen cutaway, captions sit in its clear band and are readable
- every caption's big word is the word that matters (fix the others in `BIG_WORDS`), the stacked
  caption touches no graphic and stays off the face, and nothing drawn in ink sits straight on the video
- `check_cut.py` lists nothing a viewer would notice (dead air, frozen video, slipped captions)
- every panel is on the side the creator points or looks at in its stretch, and no graphic sits on a hand that
  is showing something (`check_cut.py <reel> --motion`)
