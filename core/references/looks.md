# Looks: make one of your own

The easy way is to ask: "design my own look" (skill `design-look`). This page is what the skill, and anyone who likes
to do it by hand, needs to know.

A look is one folder, made for one use case (kind of reel). Its `look.md` has the settings on top and a note below on how
it should feel. That is all most looks need. A look with a design of its own also brings the parts it draws itself, like
`captions.tsx` or `layout.ts`: see `look-parts.md`.
- `use-cases/<use case>/looks/<key>/`: the toolkit's looks (`bigword` and `bigword-pop` for explainers, `spotlight` for app ads), and the ones
  people shared. Don't edit these for one creator.
- `profile/looks/<key>/`: the creator's own looks. They stay on their computer, like the rest of the profile. One with the
  same name as a shared look comes first.
- `.work/_looks/<key>/`: drafts while a look is being designed. Reels can't use a draft until it is saved.

The folder's name is the look's key: small letters, numbers and dashes (`warm-studio`). The
profile's `look` setting picks one, and `prepare_reel.py <reel> --look <key>` sets another for one reel. `look.md`:

```text
---
name: Warm Studio
use_case: explainer-reels
based_on: bigword
background: #FFF6EC
accent: #E4572E
heading_font: Montserrat
corners: soft
---
Feels like a cozy home studio. Keep graphics simple, with lots of empty space.
```

Only `name` and `use_case` are needed. Everything left out (or set to `auto`) comes from the look it is based on.

## Settings
| Setting | What it changes |
|---|---|
| `name` | The look's name, as the creator sees it |
| `use_case` | The kind of reel it is for: the name of a folder in `use-cases/` |
| `author`, `inspired_by` | For a look that is shared: who made it, and in a few words what gave the idea |
| `based_on` | The look to start from. Left out: the use case's default look, or its default dark look for a dark `background` |
| `background` | Panels, full-screen lists and the end card. Clearly light or clearly dark |
| `text` | Text on panels |
| `accent` | The captions' big word, chips, badges, the progress bar |
| `panel`, `card`, `line`, `muted` | A second panel shade, cards, thin lines, quiet text. Left out, they follow a new `background` |
| `label` | Small labels |
| `text_on_video` | Text over the video: white or close to it |
| `blue`, `orange`, `green`, `purple`, `red` | The concept colors (`C.front`, `C.back`, `C.db`, `C.ai`, `C.red`) |
| `heading_font` | Captions, titles and chips: Inter, Montserrat, Space Grotesk, Source Serif, Courier Prime, or the creator's own font (below) |
| `body_font` | Small labels and notes: the same choice |
| `corners` | `round`, `soft` or `sharp`: cards, pills, tags and the video window. Photos and number dots stay round |
| `motion` | `calm` (a soft rise) or `lively` (a small bounce) |
| `captions`, `cover`, `end_card`, `graphics` | Which caption style, cover, end card, or cards and chips to use: a part of the use case, like `karaoke`, or the key of a look that has its own |
| other parts | A use case can have parts of its own, like `layout` in explainer reels (`use-case.json`) |
| `caption_size` | `small`, `medium` or `large`. In split screens and lists, large stays medium: there is room for one line |
| `caption_case` | `sentence` (as said) or `upper` (capitals) |

The `looks` command below lists every part's names. What each use case has, with pictures of its layouts and caption
styles: its `references/looks.md`.

Colors are written like `#FFD43B`. The profile's `accent_color`, `background_color` and `caption_style` still win
over the look; leave them on `auto` to see a look as designed.

## A font of their own
1. Put the font's `.ttf` or `.otf` files in `profile/fonts/`, with the Bold file if there is one. They stay on the creator's
   computer.
2. Use its name in the look: `heading_font: My Font`. The `looks` command below lists the names, and the files it can't use.

The check stops a font without plain letters or numbers. It only notes a missing ñ or ₱ (Inter fills in for that
character), a missing bold, and a font its maker marked as not for embedding. Whether a font may be used in posted videos
is in its license, which the toolkit can't check: many free fonts are for personal use only. Words in video effects keep
their own serif font.

## Checking a look
- `uv run --no-project --python 3.12 core/scripts/creator_profile.py looks` lists every look, part and font.
- `uv run --no-project --python 3.12 core/scripts/creator_profile.py look <key>` checks one, and prints every
  setting with its final value and the note.
- `uv run python core/scripts/app.py check-look <key>` checks everything, also what the look draws. Always run it on a look with
  parts of its own.
- `uv run python core/scripts/app.py look <key> [<key> ...]` draws looks as pictures: a caption, a split screen, the
  cover and the end card. `--photo <picture>` uses a photo of the creator, `--clip` also makes a short video.
- `uv run python core/scripts/app.py study <recording>` makes sheets of frames from a screen recording of a reel someone
  likes, to see its style (`--at 0:08` for a close look at one moment).
- `uv run --no-project --python 3.12 core/scripts/creator_profile.py edit-look <key>` copies a saved look to the drafts, to change it.
- `uv run --no-project --python 3.12 core/scripts/creator_profile.py save-look <key>` saves a draft and makes it the
  profile's look (`--keep-default`: only save it; `--replace`: change a look that exists; the version before it is kept in `.work/_looks/previous/`).

Text has to be readable. A color the file leaves out is adjusted by itself. A color the file names is never changed:
the check says which one is hard to read and gives the closest color that works. A reel can't be set up with a look
that needs fixing.

After changing a look, run `prepare_reel.py <reel>` again for each reel that should get the change. It keeps the
scenes. A reel set up before look folders existed can only use the two Big Word looks.

## What a look never changes
Safe zones, the face staying clear, readable text, and captions showing what was said.

## For developers
`core/scripts/looks.py` reads and checks the folders. `prepare_reel.py` writes the settings to the reel's
`app/src/look.json` and the parts to `app/src/look/`; `looks.ts`, `lib.ts` and `parts.tsx` hand them to the code. In scenes use `C`,
`FONT`, `corner(px)` and `popStyle`, never fixed colors, fonts or card corners. To add a font for everyone, install its
`@fontsource` package and add a line to `FONTS` in `looks.py`; other fonts are read by `own_fonts.py`. A new layout, caption
style, cover, end card or kind of graphics is a file in a look's folder, and needs no change anywhere else: `look-parts.md`.
