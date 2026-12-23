---
name: design-look
description: Designs the creator's own look for their reels (layout, colors, fonts, caption style, corners, motion) in a short chat, starting from a link, screenshots or a screen recording of a reel they like, or three quick questions. Shows three looks as pictures, adjusts the chosen one in plain words, and saves it as their look for every new reel. Use when the user wants their own look, style, layout, theme, font, caption style or brand colors for their reels, says the reels look too plain or like everyone else's, sends a screenshot, recording or link of a reel they like or want to copy, or wants to change, rename or switch a look they already have.
---

# Design a look

The creator leaves with a look of their own, saved and ready for their next reel. They choose by eye: you show
pictures, they say what they like in their own words, and they never see a color code unless they ask.

A look is one folder, usually with one small file in it. Every setting is in `core/references/looks.md`: read it first. When a
design needs a part that doesn't exist yet, you make it (stop 4, "Something new"). Run commands from the repo
root, exactly as shown. Talk to the creator in the language they write to you in, one question at a time.

## Before you start
1. `uv run --no-project --python 3.12 setup/setup.py check --quiet`. If it isn't OK, ask the creator to type `/setup`
   and stop.
2. `uv run --no-project --python 3.12 core/scripts/creator_profile.py check`. With a profile, read "Audience" and
   "Voice": the look should suit who watches. MISSING is fine here, so don't start the profile questions: the
   pictures then use a sample name.
3. `uv run --no-project --python 3.12 core/scripts/creator_profile.py looks` lists the looks they have.
   - They want to **switch** to one of these: change `look:` in `profile/profile.md`, and you're done.
   - They want to **change** one of their own: `uv run --no-project --python 3.12 core/scripts/creator_profile.py edit-look <key>`
     copies it to the drafts. Go to stop 4.
   - They want to **share** one: skill `share-look`.

## Stop 1. Where to start
Ask: "Do you have a reel you like (a link, screenshots or a screen recording), or should I ask you three quick questions?" Skip
this when they already sent something or described what they want.

**A screenshot:** take the feel, never the design itself. Note whether it's light or dark, the one color that stands
out, thick or thin letters, round or sharp shapes, busy or calm. Say what you see in one or two lines and ask if
that's what they like about it. For a reel, three or four help most: talking with captions, a moment with graphics, the
cover. Ignore the app's own buttons and text. Leave out logos, brand names and characters. If they want to look exactly like
another creator or brand, say you'll go for the same feeling in their own colors.

**A screen recording** (15 to 30 seconds of the reel; they can drag the file into the chat):
`uv run python core/scripts/app.py study "<file>"`
Look at every sheet it prints. Then look closer where a caption or graphic comes in: the same command with `--at 0:08`.
Besides what a screenshot shows, note:
- **Layout:** the closest `layout`, and whether graphics sit above or below the face.
- **Captions:** the closest caption style, the size, capitals or not. Word by word, or a full line at once?
- **Motion:** things fade and rise (`calm`) or bounce (`lively`).
- **Pace:** about how often something changes. It goes in the look's note ("a new picture every 3 seconds or so"), because
  no setting holds it.

Tell them what you saw in a few lines, what the toolkit matches, and what it doesn't have yet. For that, offer the choice: the closest thing now, or a new part
made for their look (stop 4). The
sound, the words and the footage are not part of a look, so don't use them. If the recording is in `raw/_inbox/`, ask
them to move it out after: the edit step would take it for one of their clips.

**A link:** open it in a browser, if this session has one, to look only: never download the video or its files, and
never sign in. Play it and take three or four screenshots (talking with captions, a moment with graphics, the cover),
then treat them as screenshots, above. If the page doesn't open, asks for a sign-in, or there's no browser, say: "That
link won't open for me. Send me 3 or 4 screenshots, or a 15 to 30 second screen recording, and I'll use that."

From screenshots or a recording, go to stop 2 only for what they don't answer (usually their own colors). At stop 3, make
the first look the closest to the reel and the other two their own take on it.

## Stop 2. Three questions
Skip any they already answered.
1. How should your reels feel? (calm, bold, playful, elegant, or their own words)
2. Do you have brand colors? (a color name, a code, a logo, or "no, you choose")
3. Light or dark behind the graphics?

Then offer once to show the looks on a photo of them, facing the camera with some room above the head. It stays on
their computer. Without one, the pictures show a drawn person. Use only the photo they give you; don't search their
clips or old reels for one.

## Stop 3. Three looks
Write three drafts, `.work/_looks/<key>/look.md`, in the shape shown in `core/references/looks.md`, all with
`use_case: explainer-reels`, or `app-promotion-reels` when they want a look for their app ads (what its looks can change:
`use-cases/app-promotion-reels/references/looks.md`). Use parts that exist for now, also when the creator wants something new: they choose the feel first. Then draw them:

`uv run python core/scripts/app.py look <key1> <key2> <key3>` (with a photo: add `--photo "<file>"`)

It takes under a minute and opens one picture with the three looks, numbered. Look at it yourself first
(`.work/_looks/pictures/all.jpg`) and fix what's off. Then give each look one short line about its feel, and ask
which one is closest.

What makes three good drafts:
- **Really different from each other.** Change the layout, the font, the background and the caption style, not only the accent. All three still
  answer what the creator said: if they want dark, all three are dark.
- **Their brand color is the accent in all three**, unless they say otherwise.
- **Few settings.** Name, background, accent, a font, captions, corners and motion are usually enough; the rest follows. Set
  the concept colors (`blue` to `red`) only when the usual ones clash.
- **An accent that stands out over video.** It colors the big caption word. A deep color (navy, dark red) is shown
  lighter there so it can be read, so red becomes pink. For a strong color over the video, use a brighter one.
- **A name that says the feel** ("Warm Studio"), and a folder name to match (`warm-studio`). Not a brand's name, and not
  one from the `looks` list.
- **A note under the settings**, one to three lines in the creator's own words: the feel, how busy the graphics should
  be, what to avoid. `edit-explainer-reel` follows it when it designs scenes.

If the command says FIX, correct the draft with the color it suggests. If that changes a brand color, tell the creator
why before you show the picture.

## Stop 4. Adjust
Turn their words into settings, change the draft, and draw only that one:
`uv run python core/scripts/app.py look <key>` (add the same `--photo`)

| They say | Try |
|---|---|
| warmer, cooler | move `background` and `accent` toward cream and orange, or toward blue and grey |
| softer, more serious | `corners`, then a quieter `accent` |
| more fun, more energy | `motion: lively`, a brighter `accent` |
| more elegant | `heading_font: Source Serif`, `motion: calm`, fewer strong colors |
| other captions | `captions`: draw the same look in all four styles (four drafts) and let them pick by eye |
| bigger, bolder captions | `caption_size: large`, `caption_case: upper`, or `heading_font: Montserrat` |
| "my captions get lost in the video" | `captions: boxed` |
| "I like 1, but with the letters of 3" | copy that setting across. Layout, captions, cover, end card, colors, fonts and corners all mix freely |
| a different layout, "not the split screen" | `layout`: draw the same look in all three (three drafts) and let them pick by eye |
| "I want my graphics to stand out more" | `layout: corner` |

Change what they asked for and nothing else. Say in one line what changed. Pictures don't show motion: before
saving, or when they ask how it moves, add `--clip` for a 10-second silent video.

**Their own font:** ask for the font's `.ttf` or `.otf` file (the Bold one too, if it has one) and have them put it in
`profile/fonts/`. Don't download fonts for them. The `looks` command then lists its name; use that in the draft. Tell them
what the check notes, in plain words, and say once that the font's license must allow use in videos they post.
If they only know the font's name, offer the closest of the five meanwhile.

**Something new:** when no setting comes close (another layout or caption style, another cover or end card, other cards or
a patterned background), make the part for this look. Say what you'll make and that it takes a few minutes, and go on after a yes.
1. Read `core/references/look-parts.md`. Make only the parts that are new, in `.work/_looks/<key>/`, starting from the example it
   names. Never change `core/` or the use case's shared code for a look.
2. `uv run python core/scripts/app.py check-look <key>`, and fix what it finds until it says OK.
3. Draw the look, look at the picture yourself, and show it. Adjust in their words, and check again after each change.

A look with parts of its own is only saved after `check-look` says OK. From someone's reel, take the idea of a part, never its
logo, drawings or exact design.

A look still can't have pictures or logos in it, and it only changes how one kind of reel looks: another kind of video is a
new use case, not a look. Say so plainly. Safe zones and a clear face are the same in every look.

## Stop 5. Save
Ask: "Save this as your look for every new reel?" After a yes:

`uv run --no-project --python 3.12 core/scripts/creator_profile.py save-look <key>`

- Only save it, without making it the usual look: add `--keep-default`.
- A look for app ads: always add `--keep-default`, because the profile's look is for explainers. The ad gets it with `--look <key>`.
- Changing a look they already had: add `--replace`.
- If it prints a note, a color or caption setting in the profile covers part of the new look. Tell the creator, and
  offer to set it back to `auto`.

Close in two or three lines: the look's name, that new reels use it, and that they can change it any time by asking.
Then, only if they ask:
- **A reel they're working on:** `uv run python core/scripts/prepare_reel.py <reel> --look <key>` keeps its scenes.
  Check a few stills after, since another font or layout changes how things fit. A finished video changes only when it is
  rendered again.
- **Sharing it:** skill `share-look` offers it to everyone. For one friend, the folder `profile/looks/<key>/` is enough: they put it in
  their own `profile/looks/`. Their own font goes along in a `fonts` folder inside it, if its license allows that.
