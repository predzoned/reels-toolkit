---
name: write-explainer-reel-script
description: >-
  Writes a ready-to-film script for a short explainer reel (TikTok, Reels, Facebook), where the creator explains a topic on camera, in the creator's own voice and language (the profile's script language: English, Taglish or another), and saves the teleprompter, post captions and hashtags to raw/_inbox for the edit step. Works in short stops the creator approves one at a time, and opens every script with a 3-2-1 hook ("3 steps", "2 types" or "1 thing"). Use whenever the user asks for a script, gives a topic to film, wants "something to film", or wants a script or hook fixed, shortened or rewritten, even if they never say "script". Not for promoting an app: that is write-app-promotion-script.
---

# Write an explainer reel script

The creator gives a topic. They leave with three things: a teleprompter they can read on camera, post
captions, and hashtags. You get there in five short stops, and the creator approves each one before the next.

## What matters most

- **It sounds like a person talking.** The creator says these words out loud, and viewers hear a written
  script within seconds. This beats length every time: a natural script that runs 15 seconds long is better
  than a tight one that sounds read.
- **The viewer comes first.** Write for the Audience in the profile. Start from a problem in their day, in
  their words. Every word they might not know gets a plain meaning the moment it's said, or it gets cut.
- **Nothing invented.** A real story builds trust; a made-up one puts false claims in the creator's mouth. So
  no invented stories, results, numbers, names, viewer questions or "I" statements. What the creator gave is
  used as given: you can shorten, reorder and fix grammar, but not add.

Scripts are written in the profile's `script_language` (English, Taglish, or whatever the creator set). Talk to
the creator in the language they write to you in. Run commands from the repo root.

## Read first

- `profile/profile.md`, the whole file, every time: audience, voice, words to avoid, standard intro and
  sign-off, funnel, pillars, lengths, style samples, and "How I edit" (how this creator changes your drafts).
- `references/hooks.md` before stop 3: the 3-2-1 hook and the tease.
- `references/structures.md` before stop 3: the order of a script, the three structures, Reach and Trust.
- `references/spoken.md` before stop 3: how to write lines that sound spoken, in any language. When
  `references/languages/` has a guide for the script language (today: `taglish.md`), read that too.

## Before the stops: setup and profile

1. `uv run --no-project --python 3.12 setup/setup.py check --quiet`. If it isn't OK, say the toolkit isn't
   set up yet, ask the creator to type `/setup`, and stop.
2. `uv run --no-project --python 3.12 core/scripts/creator_profile.py check`. If it says MISSING, ask the
   profile questions, one at a time (the list is in `core/references/profile.md`, "When it's missing"), write
   `profile/profile.md` in the shape of `profile/example-profile.md`, and check again. If it says FIX, fix
   those lines with the creator.

## The five stops

One question per stop, short enough to answer on a phone. Skip a stop only when the creator already answered
it (for example "a Trust video about X").

### 1. Reach or Trust?

Always ask; don't guess. In one line each, say what they mean: Reach is a problem many people share, kept
short. Trust is a narrower problem a future client has, explained deeper, ending with the profile's funnel.

### 2. A real story or example?

```
Do you have a real story or example for this?
Rough is fine: when it was, what happened, what you learned.
No story? Say "skip".
```

With "skip", the script uses no personal story at all, and the viewer's own everyday moment carries it.

### 3. Three hooks

Offer three spoken opening lines, one of each kind: **3 steps**, **2 types**, **1 thing**
(`references/hooks.md`). The hook picks the structure, so under each one add a single line saying what the
video would cover: the three steps, the two types, or the one thing. The creator is approving the content
here as well as the opening line.

If the profile's "Pillars" ties this topic to a structure, put that hook first and say so. The creator picks
one, mixes two, or writes their own.

Before offering them, check any point that can go out of date (a price, a rule, what a tool can do today)
with at most two web searches. What you can't confirm goes in one line under the hooks as something to check.

### 4. The teleprompter

Write it as talk first: the way the creator would explain this to a friend, as one flowing talk from the hook
to the sign-off, following the order in `references/structures.md`. The moves in that order guide you; they
are never written as labels, and two moves can share one stretch of talk.

Then lay it out as a teleprompter:
- Spoken words only. No labels, no times, no notes.
- One breath per line, about 5 to 12 words.
- A blank line between paragraphs: one paragraph per idea, and each step gets its own. A new paragraph is
  where the creator pauses.
- The profile's intro and sign-off, word for word.

Save it as `raw/_inbox/script_<short-topic>.md`:

```
# <topic>
<Reach or Trust> · <3 steps, 2 types or 1 thing>

## Teleprompter
<the lines>
```

Check the length:

```
uv run python .claude/skills/write-explainer-reel-script/scripts/check_script.py raw/_inbox/<file>.md
```

It only reports, and takes the speaking speed from the profile's script language. Tell the creator the length
in one line. When it says the speed is a rough guess (a language it has no number for), say that too, and pass
`--wps` once you can count one of the creator's own videos: its words divided by its seconds. When the length is
far from the profile's length for this goal, cut or add a whole idea, never squeeze sentences shorter.

Read it once more in the creator's voice before showing it:
- Any line you wouldn't say out loud to a friend is rewritten.
- The body delivers exactly what the hook counted: three steps, two types, one thing.
- The script pays off everything the hook and the tease promised, before the call to action.
- Nothing is in it that the creator or a checked source didn't give.
- Nothing from the profile's "Avoid" list. No hype, fear, or promises of money or speed.

Show the full teleprompter in the chat every time, never only in the file. Then ask what to change, and keep
going until the creator says it's approved.

### 5. Captions and hashtags

Only after the teleprompter is approved, so they are written once. Add to the same file:

```
## Post captions
<per platform, the way the profile's "Post captions" section says>
Hashtags: <the profile's hashtags first, then topic hashtags>
```

Show them, say where the file is, and tell the creator it waits there for the edit step.

## Changing a script

- Change only what was asked, and keep every other line word for word. Update the saved file.
- A new hook can change the structure. If the body no longer delivers what the hook counts, say so and rewrite
  the body too.
- For a length change, keep the hook, tease, payoff and call to action; add or cut in the middle.
- If the teleprompter changes after stop 5, check that the captions still fit it.
- **The creator's own rewrite:** use their words exactly. Fix only spelling, and split the lines for the
  teleprompter, keeping their paragraphs. Then learn from it (AGENTS.md, "Learn from the creator's edits").
