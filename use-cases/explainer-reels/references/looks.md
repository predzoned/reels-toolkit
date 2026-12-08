# The looks

A reel has one look: **Big Word** (`bigword`, the default), **Big Word Pop** (`bigword-pop`), or one of the creator's
own from `profile/looks/`, or one that someone shared in `use-cases/explainer-reels/looks/` (how to make one:
`core/references/looks.md`). The profile's `look` setting picks it; for one reel,
`uv run python core/scripts/prepare_reel.py <reel> --look <key>`.
For any look other than the two Big Word ones, first run
`uv run --no-project --python 3.12 core/scripts/creator_profile.py look <key>`: it prints the colors, fonts and parts and the
note on how it should feel. When it has its own `layout.ts`, read the comment at the top of that file: it says where things go. Follow that note when you design scenes; where it differs from the rules below on style
(motion, corners, mood), the creator's note wins.
Each look is a folder in `use-cases/explainer-reels/looks/`. Big Word's has the settings and all five parts (layout,
captions, cover, end card, graphics); Big Word Pop only changes the colors. Scenes use the building blocks in `ui.tsx` and
`list.tsx`, never a look's own files. To see the two side by
side, open `looks-preview.html` (next to this file) in a browser; show it to the creator when they choose.

The rest of this page is about the two Big Word looks. Between them, only the colors differ. Big Word is light (cream panels, ink text), Big Word
Pop is dark (near-black panels, white text). In code, ask `DARK` or `isLight()` about the colors; never branch
on the look's key.

Build scenes from the building blocks, `C` and `corner()`, and every look comes out right. The notes below are for the
parts you draw yourself (custom diagrams, text sizes, what to emphasize).

| | Big Word (`bigword`) | Big Word Pop (`bigword-pop`) |
|---|---|---|
| Feel | modern, calm, confident | modern, bold, high contrast |
| Panel background | flat cream `#F1E9D4` | flat near-black `#0C0F17` |
| Text on panels (`C.text`) | ink `#241F19` | white |
| Accent (`C.yellow`) | mustard `#E7CD6B` | yellow `#FFD43B` |
| Labels (`C.label`) | sage `#6B8560` | yellow |
| Concepts (`front back db ai red`) | slate, clay, sage, plum, brick | blue, orange, green, purple, red |
| Tags (glass `Chip`, chapter tag, caption tag) | ink with a faint edge | a lighter card with a clearer edge |
| Key words on a panel (`Em`, `Mark`) | ink on a flat highlighter stroke | the word itself in the color |

The same in both: Inter, set tight, as typed (no capitals); one big key word per caption in the accent, with
the words arriving as they are said; flat pills and cards with a thin line and no shadow; a video window with
rounded corners; white titles with a soft shadow straight over the video (`HeadBlock`).

## How the look works
- The video stays full screen as much as it can, and graphics float over it: white titles, dark tags (glass
  `Chip`, with `Num` for a step number), cards. Flat and still: no grain, no tape, no tilts, no glows, no card shadows.
- Captions (in the `big-word` style, which both use): each caption has one big key word in the accent (a `KEYWORDS` word in its concept color, else the
  longest word that says something; an abbreviation in capitals counts). The words around it are a small white
  line, above it before and below it after. A wrong pick is fixed in `BIG_WORDS` in plan.ts (`word: true` or `false`).
- The stacked caption is about 270 px tall (small line, big word up to 150 px, small line) and `y` places the
  big word. Where there is less room, give the caption place a `size`. In a split or over a full-screen graphic
  the caption is one line (`compact`), on a dark tag when it sits on a panel, with the coming words dimmed.
- Key words: `Em` and `Mark` color the word over the video (inside a `HeadBlock`). On a panel or card they draw
  a flat highlighter stroke under ink text (Big Word) or color the word (Big Word Pop). Mustard text on cream
  is unreadable, so never color text there yourself.
- A `HeadBlock` has no card, so a drawing or icon inside it sits straight on the video: color it with
  `HEAD_TEXT`, and an icon inside a glass chip with `GLASS_TEXT`. Ink there disappears.
- A deep accent color (from the profile's `accent_color`) is lightened over the video and on tags
  (`ACCENT_LIGHT`). `TAG`, `Mark`, `Em` and the captions do this themselves.
- Lists (steps, parts, reasons): `CleanList` from `list.tsx`, a full-screen list on the panel color where each
  line comes in with its number as it is said. List its window in `LISTS` in plan.ts, so the captions move to
  the band under it. It covers the full video (the creator stays in a small corner box), so use it only while
  the list is being said.
- Motion is soft: `popStyle` is a rise out of a blur, the big word pops in out of a blur, list lines rise in.
  Keep bounces and wiggles out of the scenes you write.
- Sound is soft too: a scene that asks for `whoosh`, `pop` or `click` gets the modern `swish`, `blip` or `tick`.

## Profile settings that change a look
- `accent_color: #RRGGBB` replaces the accent (`C.yellow` and the caption's big word) in either look.
  `background_color` only changes a dark background. `auto` keeps the look's own colors.
- `caption_style: upper` puts the captions in capitals; `sentence` or `auto` keeps them as said.
- `prepare_reel.py` prints a note when one of these is set, so the creator knows the look isn't as designed.
- A profile or reel that still names a removed look keeps working: `paper`, `clean` and `bigword-clean` become
  `bigword`, and `pop` becomes `bigword-pop`.

## Layouts (`layout`)
| Layout | Full face | When there is something to show | Good for |
|---|---|---|---|
| `split` | The video fills the screen | The video on one half, the graphics on the other | Most reels |
| `floating-card` | The video is a card on the look's background | A smaller card, with the graphics under or above it | A calm, magazine-like feel |
| `corner` | The video fills the screen | The creator moves to a box at the right, and the background is clear around the graphics | Tutorials, where the graphics matter most |

Every layout goes with every other setting, and the same scenes work in all of them. The profile's `panel` (below or
above) works in each: in `corner`, `below` puts the creator at the top right and `above` at the bottom right.

## Caption styles (`captions`)
| Style | What it looks like | Good for |
|---|---|---|
| `big-word` | One big key word in the accent, with small words around it | Short, punchy lines |
| `karaoke` | The whole line, and the word being said lights up in the accent | Viewers who read along |
| `simple-line` | One quiet line, like film subtitles. Words in `KEYWORDS` keep their color | Calm or serious reels |
| `boxed` | A few words on a box in the accent | Busy or bright backgrounds |

`BIG_WORDS` in plan.ts only matters for `big-word`. Placing, timing and hiding captions work the same in every style.

## Parts in explainer reels
A look brings a part only when it is new (`core/references/look-parts.md`). The types are in `core/remotion/src/parts.tsx`,
and for the layout in `remotion/src/layout-kit.ts`; what each part may import is in `use-case.json` (layout) and
`core/scripts/looks.py` (`CORE_PARTS`).

| File | Exports | Start from |
|---|---|---|
| `layout.ts` | `layout` | `parts/layout/floating-card.ts` or `corner.ts` (three positions and `states()`) |
| `captions.tsx` | `captions` | `parts/captions/karaoke.tsx`, or `looks/bigword/captions.tsx` |
| `cover.tsx` | `cover` | `looks/bigword/cover.tsx` |
| `end-card.tsx` | `endCard` | `looks/bigword/end-card.tsx` |
| `graphics.tsx` | `graphics` | only the pieces you change, from `looks/bigword/graphics.tsx` |

`looks/bigword/` is the complete example: the default look is made of the same five files as any other.
