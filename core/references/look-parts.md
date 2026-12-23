# Look parts: when a look needs something new

Most looks are settings only. When a design needs a layout, caption style, cover, end card or kind of graphics that isn't
there yet, the look brings its own, as a file in its folder. Nothing else in the toolkit changes: never add a look's
design to `core/` or to the use case's shared code.

```text
<key>/
  look.md         always       settings on top, a note on the feel below (looks.md)
  preview.jpg     shared       made by share-look
  layout.ts       only if new  where the video, captions and panel go (explainer reels)
  captions.tsx    only if new  how the words appear
  cover.tsx       only if new  the cover
  end-card.tsx    only if new  the last two seconds
  graphics.tsx    only if new  cards, chips, numbers, background, how things come in
  fonts/          only if new  the font's .ttf or .otf files and its license
```

The folder is the same as a draft (`.work/_looks/<key>/`), saved (`profile/looks/<key>/`) and shared
(`use-cases/<use case>/looks/<key>/`). A part in the folder is used by itself: no setting needed.

## Reuse first
1. A part that exists: `captions: karaoke`, or the key of a look that has one: `captions: warm-studio`.
   `creator_profile.py looks` lists every name.
2. Only the small pieces are different (cards, numbers, background): `graphics.tsx` with just those.
3. Only then a new layout, caption style, cover or end card. Bring the parts that are new and no others.

## What each part is
Every use case has core's four parts: `captions.tsx`, `cover.tsx`, `end-card.tsx` and `graphics.tsx`. It can add its own in
`use-case.json` (explainer reels add `layout.ts`). Each part exports one thing and may only import a few files; both are listed
in `CORE_PARTS` in `core/scripts/looks.py` and in `use-case.json`, and the types are in `core/remotion/src/parts.tsx`. Where to
start for each part: the use case's `references/looks.md`. A use case's default look has every part, so it is the complete example.

`graphics.tsx` is layered: a look draws only the pieces it changes, over the graphics of the look it is based on, and so on
down to the default look. A default look starts from core's plain ones (`base-graphics.tsx`).

## Rules
- **Stand alone.** Another look can use your part without the rest of your look. Don't count on your own colors or font.
- **Colors, fonts and corners come from `../lib`**: `C`, `FONT`, `LABEL`, `NOTE`, `corner(px)`. `C.text` goes on panels and
  cards, `C.white` over the video, `textOn(color)` on a filled shape. They then read in light and dark looks.
- **Everything follows the frame.** No clock, chance or state: the same frame always looks the same. Use `ramp`, `pop` and
  `popStyle`. In `end-card.tsx`, time things from `f` and `at`.
- **Text fits.** A long word gets smaller: divide by `LETTER_WIDTH`, as the examples do.
- **Captions show every word that was said**, in the spot they are given (`place`), on one line when it says `compact`.
- **A cover shows all the text in its spec**: number, title, chip and sticker lines, whichever are there. Never on the face.
- **The face stays as filmed**: no color, blur or shape over it.
- **Say what the positions are** in a comment at the top of `layout.ts`. Whoever plans scenes reads it.
- **Own work only**: the feel of a reel someone likes, never its logo, footage, characters or drawings.

## Check it
`uv run python core/scripts/app.py check-look <key>`

It checks the folder, the code, the layout on 85 or so ways a head can be in the picture, and measures all text in a real
browser. Fix what it prints and run it again. Then draw the look (`app.py look <key> --clip`) and look at it: the check
finds text that is cut off, not a design that is ugly.

A part is code. The check catches mistakes, not bad intentions, so read the parts of a look from someone else before you use it.

## Share it
`uv run python core/scripts/app.py share-look <key>` puts a saved look in the use case's `looks` folder, with its
preview. It brings along parts from the creator's other looks and the fonts it uses, and stops when a check fails or a
name from the profile is in the text. Skill `share-look` does the rest, up to the pull request.

A pull request with a new look has that one folder in it and nothing else (only a new use case brings its first looks along). GitHub checks this, and runs the same checks, for
every pull request (`.github/workflows/looks.yml`).

**Parts used by more than one look.** A look can use another look's part (`captions: warm-studio`) instead of bringing a copy.
When a pull request changes a look, GitHub also checks every shared look that uses its parts or is based on it. Their
`preview.jpg` isn't compared then: after merging, the owner runs `check-look --all --draw`. When a part is used by
several looks, it can move to `use-cases/<use case>/parts/`, so it belongs to the toolkit and not to one look: that is the
owner's choice in review, never automatic.

## For developers
- A use case names its default looks, its own parts and old look names in `use-cases/<use case>/use-case.json`. The default
  look has every part. `part_names` gives a default look's part a name of its own (`split`).
- `shares` in `use-case.json` lists files of the use case that its looks' parts may import too (what an ad is about, for example).
- Parts that don't belong to one look are in `use-cases/<use case>/parts/`.
- `look-preview/` in the use case has the sample scenes (`LookPreview.tsx`), the text measurements (`LookCheck.tsx`) and, for a use case with layouts, the
  layout test (`check-layout.mjs`). What they share is in core's `look-kit.tsx`.
- After changing how something is drawn for everyone, run `app.py check-look --all --draw`: it checks every shared look
  and makes its preview again.
