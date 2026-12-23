# The collection: everything a reel can reuse

One list of what is ready to use, and the moment each piece is for. Read it while planning the beats (step 5 of
`edit-explainer-reel`, step 4 of `edit-app-promotion-reel`) and look here before drawing anything new. How each piece looks and behaves is in the file
named next to it.

## How a piece gets picked
1. **The line decides.** Take each beat of the script, find its moment in the tables below, and use that piece.
   No matching moment means no effect: plain video with captions is a good default.
2. **The footage can overrule it.** Close framing has no room for a word above the head, a pointing hand decides
   the side of the panel, and nothing is drawn over a hand that is showing something.
3. **The profile sets the limits.** `effects: auto` gives 2 or 3 video effects per reel, `off` none. `look` sets
   the colors, `panel` the usual side.
4. **One thing at a time.** Never two video effects in a row, and never two graphics in the same spot.
5. **The creator has the last word.** They see it all in the preview, and can ask for any piece by name.

## Video effects (4)
Part of the video itself, made by `effects.py` from the reel's `effects.json`. Details: `effects.md`.

| Name | The moment |
|---|---|
| `key-word` | the key term or the answer is named: the word rises above the head |
| `reveal` | the turn, when the tool or idea is named: the room dims, the creator stays lit |
| `takeaway` | the lesson or warning: a slow push-in while the room softens |
| `old-way` | the habit or myth being replaced: a word above the head gets crossed out |

## Ready-made graphics (9)
Whole graphics: give them times and words. In `core/remotion/src`; the options are in the comment above each one.

| Name | The moment | Where it shows | Sound | File |
|---|---|---|---|---|
| `RecFrame` | filming, recording or being on camera: camera corners, a blinking REC tag, optional voice bars | full face | `shutter` | `graphics.tsx` |
| `StepTracker` | a step starts ("second..."): one circle per step, lit up to this one | full face | `hit` | `graphics.tsx` |
| `FollowButton` | "follow my page": the button is pressed and gets a check | full face | `click` on the press | `graphics.tsx` |
| `LinkInComments` | "the link is in the comments" | split | `pop` | `graphics.tsx` |
| `CommentWord` | "comment <word>": it is typed and posted, and the reply comes if one is promised | split | `click` on the word, `pop` on the reply | `graphics.tsx` |
| `OfferTicket` | a workshop, product or service with a price: what it is, the seats, the price | split | `pop` on the seats, `ding` on the price | `graphics.tsx` |
| `CleanList` | steps, parts or reasons to read as a list, the creator in the corner (`CornerVideo`) | full screen | `hit` | `list.tsx` |
| `MapHeader` | an everyday thing stands for a concept: "thing → CONCEPT" | top of a split | `pop` | `ui.tsx` |
| Chapter chips (`CHAPTERS`) | a new section starts: a small tag at the top left for 3 s | anywhere | `whoosh` | `progress.tsx` |

## In every reel
`Captions` (`captions.tsx`), the progress bar (`progress.tsx`), the cover and the end card (`Extras.tsx`).

## Layouts and camera moves
| Name | The moment |
|---|---|
| Full face | hook, intro, story, emotional lines |
| Split, panel below or above (`SPLITS`, `PanelScene`) | there is something to show. The whole head stays in view: a close-up becomes a smaller card by itself |
| Full-screen cutaway | "a lot of" something, or covering a camera stutter |
| Punch-in (`PUNCH`) | a key line without a video effect |
| Darken (`DARKEN`) | behind a big quote or the sign-off |

The jump-cut zoom and the zoom-out on the hook happen by themselves. Details: the use case's `style.md`.

## Other footage (app ads)
Next to the clips, by name: `raw/<reel>/screens/` and `scenes/`. In `footage.tsx`; an ad plans them in `SHOTS`
(`use-cases/app-promotion-reels/remotion/src/stage.ts`).

| Name | The moment |
|---|---|
| `Device` | the app does what is being said: a recording in a phone or browser window, with `taps`, `focus` (closer) and `hide` (private) |
| `SceneClip` | the trouble or the result happens in a place: a filmed scene, full screen, with a slow push in |

The ad's own graphics (`HookTitle`, `AppReveal`, `Callout`, `BeforeAfter`, `Proof`, `Quote`, `GetIt`, `Disclosure`) are in that use
case's `AdGraphics.tsx`, with the moment for each in its `style.md`.

## Scene patterns to copy (12)
Finished scenes in `use-cases/explainer-reels/references/example/`. Copy the pattern, never the words: hook, intro,
analogy, concept mapping (`Scenes1.tsx`); story, what went wrong, the fix, key takeaway, right or wrong place,
planning questions, hand-drawn tip, poll and sign-off (`Scenes2.tsx`).

For ads, a whole one in `use-cases/app-promotion-reels/references/example/`: the trouble, the reveal, two callouts, before and
after, the ask.

## Building blocks
For a scene nothing above covers. All of them follow the reel's look.
- **Text and cards (9, `ui.tsx`)**: `HeadBlock`, `Title`, `Label`, `Mark`, `Em`, `Chip`, `Num`, `Badge`, `Card`.
- **Motion (`ui.tsx`)**: `popStyle` (the entrance for everything), `pulse` and `Glow` (highlight one thing).
- **Icons (21, `Icons.tsx`)**: `Arrow`, `Bowl`, `Bread`, `BugIcon`, `Bulb`, `Check`, `Comment`, `Cross`, `Cylinder`,
  `Gear`, `Magnifier`, `Monitor`, `Notebook`, `Pot`, `Shelf`, `Sparkle`, and the line icons `Camera`, `Doc`,
  `LinkIcon`, `Scissors`, `Seat`.

## Sound
- **Sound effects (12, `sfx.py`)**: `whoosh`, `pop`, `click`, `ding`, `riser`, `scribble`, `swish`, `tick`, `blip`,
  `hit`, `shutter`, `swell`. When to use each: `style.md`, Sound.
- **Music (10 tracks)**: Lo-fi and options A to I, listed in `choice-round.md`.

## Adding to the collection
A graphic drawn for one reel stays in that reel's `Scenes.tsx`. Move it here when the creator liked it **and** it
would suit a reel on another topic. Ask first. (A new *style* of card, caption, cover or layout is not for here: it goes in a
look's folder, `look-parts.md`.) Then:
1. Put it in `core/remotion/src/graphics.tsx` as one component: times and words come in as props, colors come from `C`, and
   none of the creator's words or topics stay in it.
2. Check stills in both Big Word looks.
3. Add its row above, with the moment it is for, and a line in the use case's `style.md` on how to use it.

Everything here is made for this toolkit. Don't copy effects or graphics from other projects into it.
