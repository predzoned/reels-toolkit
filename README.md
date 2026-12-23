# reels-toolkit

Turn your raw phone clips into finished vertical reels (TikTok, Facebook, Instagram): captions, simple
animated graphics, music, a cover and an end card. You talk to Claude; Claude does the editing with
[Remotion](https://www.remotion.dev/), and shows you a preview before anything is rendered.

**New here? Read [Your first reel](docs/your-first-reel.md)**: the steps, filming tips, and pictures of everything you can
choose.

![The parts of a reel: talking with captions, a panel with graphics, the cover and the end card](docs/pictures/parts-of-a-reel.jpg)

## What you need
- A Mac (macOS 15 or newer) or a Windows 10/11 computer, with about 2 GB of free space for the tools, plus room
  for your videos.
- The Claude desktop app, with Claude Code (a paid Claude plan).
- Videos where you speak a language written in Latin letters (English, Tagalog, Spanish and so on). Captions in
  other writing systems aren't supported yet.

## Get started (once)
1. **Get the files.** Clone this repo, or on GitHub click **Code**, then **Download ZIP**, and unzip it.
2. **Open it in Claude.** In the Claude desktop app, start a Code session and choose the `reels-toolkit` folder
   (it is named `reels-toolkit-main` if you downloaded the ZIP).
   When Claude asks whether to trust the folder, say yes: the toolkit's own steps then run without asking you
   each time. Installing anything, and anything unusual, still asks.
3. **Type `/setup`.** Claude checks what your computer needs, tells you why each piece is needed, and asks
   before installing anything. Some installs may ask for your computer password. Setup runs once; if it stops
   halfway, run `/setup` again and it continues.

## Your look (optional, any time)
Type `/design-look`, or say "design my own look". Send a link, screenshots or a short screen recording of a reel you like
(if a link won't open, screenshots always work), or answer three quick questions. Claude shows three looks as pictures, changes the one you pick until you like
it, and saves it for your next reels. You can mix three layouts, four caption styles and your own colors and font, and have
more than one look. Want something that isn't there? Claude can build a new layout, caption style or cover for your look. Without one, your explainers use Big Word and your app ads use Spotlight. [See the choices](docs/your-first-reel.md#what-you-can-make-your-own).

### Share your look
Type `/share-look`. Claude checks your look, makes a preview picture, and after your OK opens a pull request. It always has the
same thing in it: your look's folder, and nothing personal. Shared looks are in `use-cases/<kind of reel>/looks/`.

## Every video
1. **Script.** Ask: "write a script about <topic>". The first time, Claude asks a few questions about you and
   your page and saves your profile. Scripts are written in the language you set there. Taglish has its own writing guide (the toolkit started there); other
   languages follow the general guide and your own style samples.
2. **Film**, then copy your clips into `raw/_inbox`.
3. **Edit.** Say: "edit my new clips". Claude confirms the clip order, builds the reel, and opens a preview in
   your browser. Watch it, pick the cover, end card and music from the drop-downs, and ask for any changes.
4. **Render.** Say "render" when you're happy. The finished reel lands in `generated-output/`.

### Promoting an app
Made an app, or found one worth showing? Say "write an ad for my app". Claude asks about the app and your story, suggests how to tell
it, and writes what to say **and** a list of what to film and record on your phone. Put everything in `raw/_inbox` and say "edit my app
ad". Your screen recordings play in a phone frame, next to you talking. Claude also reminds you to say when it's your own app or a paid
post.

## Your folders
| Folder | What's in it |
|---|---|
| `profile/` | Your profile: page name, look, language, writing style, the looks you made and the apps you promote |
| `raw/_inbox/` | Drop new clips here (approved scripts wait here too) |
| `raw/2026-11-03_1430/` | One folder per reel, named after when you filmed: `1.mov`, `2.mov` (or `.mp4`, whatever your phone records), `script.md` |
| `generated-output/2026-11-03_1430/` | The finished `reel.mp4`, `cover.jpg` and `post-captions.txt` |

Your files stay on your computer: the toolkit never posts them or puts them on GitHub, and your voice is turned
into text on your own computer. To do the work, Claude reads your profile, scripts and transcripts and looks at
frames from your clips, the same as anything you share in a Claude chat. Claude also keeps hidden work files for
each reel (so you can still change it later). Delete old reels yourself when you no longer need them.

Something not working? Type `/check`.

## For developers
- `AGENTS.md`: the map and rules for AI agents (Claude reads it through `CLAUDE.md`).
- `.claude/skills/`: `design-look`, `share-look`, `write-explainer-reel-script` and `edit-explainer-reel`, `write-app-promotion-script` and `edit-app-promotion-reel`. `.claude/commands/`: `/setup` and `/check`.
- `setup/setup.py`: the one-time setup and health check (Mac, Windows, Linux).
- `.claude/settings.json`: pre-approves only the toolkit's own commands (Bash and PowerShell) and edits to reel
  code and data in `.work/`, scripts in `raw/_inbox/` and post captions. Installs, downloads, other commands,
  `.mjs`/`.py` files, `remotion.config.*` and `package.json` in `.work/` still ask. Keep skills' commands and this
  list in sync.
- `docs/`: the beginner's guide and its pictures. `core/references/looks.md`: every look setting.
  `core/references/look-parts.md`: what is in a look's folder, and how to make a new layout, caption style, cover, end card or graphics.
- `.github/`: the checks every pull request gets (`tests.yml`, and `looks.yml` with `look_check.py`), and the pull request
  and issue templates.
- Tests: `npm test` (Vitest for the reel code and the layers in `tests/architecture.test.ts`, pytest for the scripts) and
  `npm run check` (Biome). Each test sits in a `tests` folder next to what it tests: `src/lib.ts` -> `src/tests/lib.test.ts`,
  `scripts/looks.py` -> `scripts/tests/test_looks.py`. They are for working on the toolkit: `/setup` doesn't install them.
- `core/`: shared scripts and the Remotion base (see `core/README.md`). `use-cases/`: one folder per kind of reel.
- Kinds of reels: `explainer-reels` (you talking to the camera) and `app-promotion-reels` (that, plus screen recordings, filmed
  scenes and voice-only parts).

### Adding a use case
Create `use-cases/<name>/` with `remotion/src/Reel.tsx` (required; it takes the `ReelProps` from
`core/remotion/src/schema.ts`), any scene files, and `references/style.md` (what makes that kind of
reel work). Every look belongs to
one use case, so it also needs `use-case.json` (its default look, and what its looks' parts may import: `shares`), `looks/<key>/`
with at least a default look that has every part (core's four and the use case's own), and `look-preview/`. `app-promotion-reels` is
the shape to copy: it builds on core and on the explainer's edit skill, and adds only what is different.

Then add its skills in `.claude/skills/`: one that writes the script, and one that runs `prepare_reel.py <reel> --use-case <name>`.
Add a row to "Which kind of reel" in `AGENTS.md`, and a part to `docs/your-first-reel.md`. Reuse from core rather than copying:
`Captions`, `Progress`, `SoundLayer`, `CoverFrame`, `EndCard`, `T()` and the other helpers in `lib.ts`, other footage
(`footage.tsx`), the plain graphics (`base-graphics.tsx`), the look previews (`look-kit.tsx`), the sample reel (`sample_reel.py`),
the icons, UI pieces and scripts.

## Report a problem or help out
How to report something that isn't working, send an idea, share a look or change the code: `CONTRIBUTING.md`.

## Security
How to report a problem in private, and what to know about looks from others and the preview on your network:
`SECURITY.md`.

## Licensing
The toolkit's code is under the MIT License (see `LICENSE`).

Background music and sound effects are synthesized by `core/scripts` (no samples), so they are free to use.

Parts made by others keep their own licenses:
- **Models for the video effects** (`core/models/`): the face finder OpenCV YuNet (MIT) and the person cut-out
  MediaPipe Selfie Segmenter (Apache 2.0). Details in `core/models/NOTICE.md`.
- **Fonts**: Inter, Montserrat, Space Grotesk, Source Serif 4, Courier Prime and Caveat from `@fontsource` for
  captions and graphics, and Instrument Serif and Playfair Display in `core/fonts/` for the words in video effects (all
  SIL Open Font License; the licenses of the last two sit next to them).
- **Speech model**: OpenAI Whisper "small" (MIT), downloaded by setup from Hugging Face
  (Systran/faster-whisper-small).
- **Remotion** is free for individuals and companies of up to 3 people; larger companies need a license
  (https://www.remotion.dev/license).
