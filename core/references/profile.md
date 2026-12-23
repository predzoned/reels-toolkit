# Creator profile

One Markdown file, `profile/profile.md`, holds everything personal about a creator, so the toolkit and skills
stay generic. It lives only on the creator's computer (`.gitignore` keeps it out of git). Shape:
`profile/example-profile.md`.

- **Settings** sit at the top between two `---` lines, one `name: value` per line (lines starting with `#` are
  notes). `prepare_reel.py` turns them into `app/src/brand.json`; the code reads them through `BRAND`
  (`choices.ts`) and the palette (`lib.ts`).
- **The writing guide** is everything below, in `## ` sections. The skills read it as text.

`uv run --no-project --python 3.12 core/scripts/creator_profile.py check` validates it; `... section "Post captions"`
prints one section.

## Settings

| Setting | Used for |
|---|---|
| `name` | Brand name on the end card |
| `byline` | Line under the name on the end card, e.g. "Ana · Nurse educator" (the part before "·" is the person's name) |
| `hashtags` | Space separated. The first one is the chip on the end card; all go first in post captions |
| `speech_language` | Whisper language code for the speech (`en`, `tl`, `es` ...) |
| `script_language` | The language scripts are written in, in plain words (English, Taglish ...). The script skill writes in it, uses its guide in `references/languages/` when there is one, and takes the speaking speed for the length check from it |
| `look` | empty (the default look of each kind of reel: Big Word for explainers, Spotlight for app ads), `bigword` (Big Word, light), `bigword-pop` (Big Word Pop, dark), one that was shared, or the creator's own from `profile/looks/`. A look belongs to one kind of reel; the other kinds use their default. See `core/references/looks.md` |
| `panel` | `below` (default) or `above`: where split-screen graphics go unless a scene says otherwise |
| `caption_style` | `auto` (default: the look's own), `upper` (capitals) or `sentence` |
| `accent_color`, `background_color` | `auto` (default: the look's own colors) or a color like `#FFD43B`. The accent marks the caption's big word, chips and the end-card ring; the background only changes a dark look |
| `default_music` | `lofi` (default), `A` to `I`, or `none`: the music picked first in the preview (the list is in `core/references/choice-round.md`) |
| `video_grade` | `light` (default: a little contrast, color and sharpening on the footage) or `none` (the footage, and the creator in every video effect, stay exactly as filmed) |
| `effects` | `auto` (default: 2 or 3 calm video effects per reel, see `core/references/effects.md`) or `off` (none unless the creator asks) |
| `transcribe_hint` | Names and words the creator says, spelled the way captions should show them |

## Writing guide sections

| Section | Used by |
|---|---|
| About me | scripts (facts the creator is happy to say) |
| Audience, Voice, Avoid | scripts |
| Standard lines | scripts (intro after the hook, sign-off after the call to action) |
| Funnel | scripts (the one ask at the end of Trust and Reach videos; nothing else is promised) |
| Captions on screen | edit (caption spelling rules) |
| Post captions | scripts and edit (the text pasted when posting) |
| Video lengths, Pillars | scripts (how long Reach and Trust videos run; which structure each topic area uses) |
| How I edit | scripts and edit (how the creator changes drafts; see "Learn from the creator's edits" in `AGENTS.md`) |
| Style samples | scripts (the creator's real rhythm) |

## Apps
`profile/apps/<app>.md`: what the creator said about an app they promote (what it does, who made it, the price, the limits, the day it
was checked). Skill `write-app-promotion-script` writes and reads it.

## When it's missing

The first workflow that needs it asks the creator these questions, one at a time, and writes the file:
1. the page name
2. their name and what they do
3. their hashtags
4. the language they speak on camera
5. the language of their scripts
6. who watches (the audience)
7. their standard intro and sign-off
8. the look (show `use-cases/explainer-reels/references/looks-preview.html`; Big Word is the default, and
   `design-look` can make one of their own, now or later). It is for explainers: app ads use Spotlight by themselves
9. whether graphics go below or above their face by default

Everything else can be filled in later.
