# reels-toolkit

Turns raw phone clips into finished 9:16 reels (TikTok, Facebook, Instagram) with Remotion. Most users are not
technical: use plain words, keep answers short, ask one question at a time.

## Workflow
1. `/setup` once per computer; `/check` any time something seems broken. Until setup is done, run nothing else.
2. Look (optional, any time): skill `design-look` makes the creator's own look in a short chat with pictures. Skill
   `share-look` offers it to everyone as a pull request.
3. Script: the skill for that kind of reel (table below). Scripts are saved in `raw/_inbox/`.
4. Edit: the creator drops clips in `raw/_inbox/`, then the edit skill makes the reel folder, builds
   the reel, opens the preview (Remotion Studio), and renders only when the creator says so. It can add four calm
   face-tracking video effects (`core/references/effects.md`). Everything a reel can reuse is listed in
   `core/references/collection.md`.

### Which kind of reel
| Kind (`use-cases/`) | The viewer should | Script | Edit | Footage |
|---|---|---|---|---|
| `explainer-reels` | learn something, even when an app is mentioned | `write-explainer-reel-script` | `edit-explainer-reel` | the creator talking |
| `app-promotion-reels` | try an app, website or tool | `write-app-promotion-script` | `edit-app-promotion-reel` | that, plus screen recordings, filmed scenes and voice recordings |

- New clips: the script tells. One with a **Shot list** is an app ad. Without a script, or when it isn't clear, ask.
- A reel that exists keeps its kind: `new_reel.py list` shows it. Use that kind's edit skill for every change.
- Clips for two reels in the inbox: ask which files belong together, and do one reel at a time.

## Folders
| Path | What | In git |
|---|---|---|
| `profile/profile.md` | creator profile: settings on top, writing guide below | no |
| `profile/looks/<key>/` | the creator's own looks, one folder each: `look.md` (settings and feel) and the parts it draws itself (`core/references/looks.md`) | no |
| `use-cases/<use case>/looks/<key>/` | the toolkit's and shared looks for that kind of reel, in the same shape | yes |
| `profile/apps/<app>.md` | what the creator told us about an app they promote: facts for its scripts | no |
| `profile/fonts/` | the creator's own font files, for their looks | no |
| `profile/luts/` | the camera maker's conversion files for clips filmed in a log mode (`<camera>-<mode>.cube`) | no |
| `raw/_inbox/` | new clips and approved scripts | no |
| `raw/<YYYY-MM-DD_HHMM[_topic]>/` | one reel: `1.mov`, `2.mov` ... (clips keep their file type), `script.md`, `original-names.txt`; for footage under the voice: `screens/`, `scenes/`, `icon.*` | no |
| `.work/<reel>/` | hidden working files (transcripts, Remotion app, render pieces), kept for later edits | no |
| `generated-output/<reel>/` | `reel.mp4`, `cover.jpg`, `post-captions.txt` | no |
| `docs/` | the beginner's guide (`your-first-reel.md`): point new creators there, and keep it in step with the toolkit | yes |
| `core/`, `use-cases/`, `setup/` | the toolkit: scripts, Remotion code, style guides, setup | yes |

## How the code is built
Layers, from the inside out. Each one only uses the layers inside it:
1. `core/`: the engine every kind of reel shares (scripts, the Remotion base, what a look's parts must be in `parts.tsx`).
   It never names a use case or a look: it gets them through `use-case.json` and the reel's `src/look/`.
2. `use-cases/<name>/`: the application layer, one kind of reel: its `Reel.tsx`, layout, style guide, edit skill, looks
   and parts.
3. Looks (`use-cases/<name>/looks/<key>/`): plug into their use case through the fixed parts. They never change 1 or 2.
4. The creator's data (`profile/`, `raw/`, `.work/`, `generated-output/`): read by the toolkit, never part of it.

Code follows DRY, KISS, SOLID and, where it fits, inheritance (a look's `based_on`, a part that falls back to the
default look's), as far as they make the code simpler, not bigger:
- One place for each fact: a rule, a default or a list lives in one file, and the rest read it from there.
- Small pieces with one job, joined through a few stable shapes (`parts.tsx`, `use-case.json`, `look.json`).
- Add a kind of thing (a look, a part, a use case) by adding files, not by editing shared code.
- No layer, class or setting that only one caller needs: three plain lines beat a framework.
- Rename and remove freely before the public release; after it, keep what creators already have working.
- Tests sit in a `tests` folder next to what they test (`x.ts` -> `tests/x.test.ts`, `x.py` -> `tests/test_x.py`);
  `tests/architecture.test.ts` checks these layers. Run `npm test` and `npm run check` before you call toolkit work done.

## Rules
- Run Python from the repo root as `uv run python core/scripts/<name>.py ...`, and Remotion through
  `core/scripts/app.py`. These work the same on Mac and Windows; avoid bash-only commands.
- Write commands exactly as the skills show them: one command per call, no `cd`, `&&` or pipes. Those are
  pre-approved in `.claude/settings.json`, so the creator isn't asked each time; anything else asks.
- If `profile/profile.md` is missing, ask the profile questions first (shape: `profile/example-profile.md`).
- Stay inside the current reel: open, list or scan only that reel's files. Don't browse other reels in
  `raw/`, `.work/` or `generated-output/` unless asked.
- Never render before the creator approves the preview. Never delete raw clips.
- Be honest: captions show what was said; scripts and graphics never add claims, numbers, names or stories
  the creator didn't give.
- A look's design lives in its own folder, never in `core/` or a use case's shared code: a new layout, caption style,
  cover, end card or kind of graphics is a file there (`core/references/look-parts.md`). Every look belongs to one use case.
- Ask before installing anything, and say why it's needed.
- Screen recordings, filmed scenes and voice-only clips are for app ads (`app-promotion-reels`). If an explainer's clips include
  them, say so and ask whether to leave them out. Look at every recording for private things before it is used.
- An ad says who is talking (made by the creator, paid, or given for free), on screen and in the post caption.
- Never commit the creator's content (profile, raw, outputs, work files); `.gitignore` covers them.

## Learn from the creator's edits
When the creator rewrites something you made (a script, a post caption, on-screen text), compare their version
with yours and work out the approach behind each change, not the exact words: what they add, cut or swap, and
why. Add each new pattern as one short bullet under "How I edit" in `profile/profile.md`, with an example from
their own words. Update an existing bullet instead of adding a near-copy, and drop one that a later edit
contradicts. Tell the creator in one or two lines what you learned. Read "How I edit" before writing anything
for them.

## Learn from the creator's fixes
When the creator asks for a fix in a reel (a dead shot, a wrong caption, a lag, a graphic they don't want, a
line that's too slow), fix it, then work out why it happened, so the next reel gets it right the first time:
- **A toolkit bug** (the cut, the captions, the music): fix the script in `core/` so it can't happen again, and
  add one line to `core/references/gotchas.md` when it took a while to find.
- **A lesson for any reel** (a card that repeats the spoken line, a word shown twice): add one short rule where
  it belongs: `.claude/skills/edit-explainer-reel/SKILL.md` for steps and checks (the ad skill uses them too;
  `edit-app-promotion-reel` for what only ads need), or the use case's `style.md` for how scenes look and sound. When a check could catch it, add the check (as `check_cut.py` does).
- **Only this creator's taste**: put it in `profile/profile.md` (caption spelling under "Captions on screen",
  the look and panel position in the settings, how their own look should feel in its `look.md` in `profile/looks/`).
- **A fact about an app** (its price, its name, what it can't do): correct it in `profile/apps/<app>.md` too.
Update an existing rule instead of adding a near-copy, and drop one that a later fix contradicts. The toolkit
is shared, so rules there are general, with generic examples, never the creator's words or topics. Tell the
creator in one or two lines what you changed.
