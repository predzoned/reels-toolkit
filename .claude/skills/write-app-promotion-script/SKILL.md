---
name: write-app-promotion-script
description: >-
  Writes a ready-to-film script for a reel that promotes an app (one the creator built, or someone else's), built on a real or relatable story and a proven ad flow (AIDA, PAS, Hook-Educate-CTA or Hierarchy of Effects) and feel (demonstration, testimonial, slice of life or proof-led). Gives a teleprompter, a shot list of what to film and record, post captions with the right disclosure, and hashtags, saved to raw/_inbox for the edit step. Use whenever the user wants to promote, advertise, launch, sell or show an app, website or tool in a reel, asks for an ad or promo script, or wants an ad script or its hook changed, even if they never say "script".
---

# Write an app promotion script

The creator names an app. They leave with a teleprompter, a list of what to film and record, post captions and hashtags. You
get there in six short stops, and the creator approves each one before the next.

## What matters most
- **A story first, the app second.** People stay for a moment from their own day. The app comes in as what changed it.
- **One of everything.** One viewer, one trouble, one thing the app does about it, one ask. The rest of the app stays out.
- **True.** It is the creator's name on it. No invented stories, users, results, numbers or features, and nothing about a paid
  or gifted app kept quiet. A made-up scene is told as an everyday moment ("you know when ..."), never as something that happened.
- **It sounds like a person, not an ad.** Read aloud, it is someone telling a friend about something that helped.

Scripts are written in the profile's `script_language`. Talk to the creator in the language they write to you in. Run commands from
the repo root.

## Read first
- `profile/profile.md`, the whole file: audience, voice, words to avoid, "How I edit".
- `references/story.md` before stop 2, and `references/frameworks.md` before stop 3.
- The spoken-line rules every script shares: `.claude/skills/write-explainer-reel-script/references/spoken.md`, and the guide for
  the script language in its `languages/` folder when there is one.

## Before the stops
1. `uv run --no-project --python 3.12 setup/setup.py check --quiet`. If it isn't OK, ask the creator to type `/setup`, and stop.
2. `uv run --no-project --python 3.12 core/scripts/creator_profile.py check`. If it says MISSING, ask the profile questions first, one
   at a time (`core/references/profile.md`, "When it's missing"). If it says FIX, fix those lines with the creator.

## The six stops
One question at a time, short enough to answer on a phone. Skip what the creator already told you.

### 1. The app
When `profile/apps/<app>.md` exists, read it and ask only whether anything changed (the price, the link). Otherwise ask, one by
one:
1. What is it called, and what does it do for the person using it?
2. Who is it for, and what did they do before it?
3. Did you make it? If not: were you paid, given it for free, or do you just like it?
4. What is the one thing that makes people say "oh, nice"?
5. Where do people get it, on which phones or computers, and what does it cost?
6. Anything it can't do yet that a viewer may expect?

With a link, look at the page too, and say what you found that differs from the answers. Save the answers as `profile/apps/<app>.md`
(these headings: What it does, Who it's for, Who made it, The one thing, Where and price, Limits, Checked on <date>). It stays on
the creator's computer.

**An app someone else made:** the creator should have used it for real. If they haven't, say that a demonstration is the only
honest script for now, or that they should try it for a few days first.

### 2. The story
```
What happened that made this app matter to you?
Rough is fine: where you were, what went wrong, what you did.
No story? Say "situation" and I'll build it on a moment your viewers know.
```
A real story: use only what they gave, and ask one follow-up for the detail that makes it real (`references/story.md`). A situation:
offer three everyday moments their viewers live through, in one line each, and let them pick.

### 3. The flow and the feel
Recommend one of each, with one line on why it fits this app, this story and what they can film. Then name the runner-up. Use
`references/frameworks.md`: it says when each flow and feel is right, and which need something the creator may not have (a
testimonial needs a real user, proof needs a checked source). The creator picks.

### 4. Three hooks
Three spoken first lines from three different doors: **the moment** (we are in the trouble), **the confession** (what I kept doing
wrong), **the result** (what it looks like now). Each one also gets its on-screen title of 2 to 6 words, for people who watch
without sound. No hook names the app first, unless its name says what it does.

### 5. The teleprompter and the shot list
Write it as talk, from the hook to the ask, then lay it out: spoken words only, one breath per line (5 to 12 words), a blank line
between paragraphs. Save `raw/_inbox/script_<short-topic>.md`:

```
# <topic>
App: <name> · <flow> · <feel> · <my real story / a situation>

## Teleprompter
<the lines>

## Shot list
| Line | On screen | How to get it |
|---|---|---|
| <first words of the line> | <me / scene: name / screen: name> | <one plain sentence> |

## On screen
Title: <the hook's title>
App line: <what it does, in a few words>
Button: <the ask, in 2 to 3 words>
Where: <e.g. Link in the comments>
Disclosure: <I made this app / Paid partnership with ... / Free access from ... / empty>

## To check
<each price, number, feature or date that has to be true on the day it is posted>
```

- **Length:** 45 to 75 seconds for a post on their page. Check it:
  `uv run python .claude/skills/write-explainer-reel-script/scripts/check_script.py raw/_inbox/<file>.md`
  When it runs over, cut a whole feature or beat, never squeeze the sentences.
- **The standard intro and sign-off** are made for explainers. In an ad, leave the intro out and say who they are only where it
  proves something ("so I built one"). Keep a short sign-off if they want it. Tell them you did this.
- **One ask.** It replaces the profile's usual funnel line in this reel. Say that too.
- **Shot list:** short names (`add-item`, `messy-table`), because the edit step uses them. For each recording write the exact taps,
  from which screen, with what made-up data, and "hold still for two seconds before and after". For each scene: 5 to 8 seconds, what
  the hands do, close or wide. At most three recordings and four scenes. Everything has to be something one person can film at home.

Before you show it, read it once as the viewer, and rewrite what fails:
- The first line is about them, not about the app.
- The app is named by about a third of the way in, and shown doing the one thing.
- "Agitate" is the real cost in their day (a second trip, a late night), never a scare.
- Take the app's name out: is there still a small story in it? If not, it is a list of features.
- What the app can't do is said when a viewer would otherwise feel tricked.
- No hype, no fake urgency, no promise of money or speed, no word from the profile's "Avoid" list.

Show the full teleprompter and shot list in the chat, and keep going until the creator approves them.

### 6. Post captions and hashtags
Only after the teleprompter is approved. Add to the same file:

```
## Post captions
<per platform, the way the profile's "Post captions" section says, with the disclosure in the first two lines>
Hashtags: <the profile's first, then topic hashtags>
```

Tell the creator which switch to turn on when they post. The platform needs it, and it doesn't replace the words in the caption:
- **TikTok:** "Disclose commercial content". Their own app: "Your brand". Paid or given something: "Branded content", which adds the
  "Paid partnership" label.
- **Facebook and Instagram:** paid or given something: the paid partnership label. Their own app: the plain words are enough.

Rules change and differ by country: when money is involved, say in one line that they should check the current rules where they live.
Then say where the file is, and that the clips, recordings and scenes go in the same folder for the edit step.

## Changing a script
Change only what was asked, and keep every other line word for word. A new hook can need a new title, and a new line a new shot:
update the shot list and the captions with it. When the creator rewrites it, use their words exactly and learn from it (AGENTS.md,
"Learn from the creator's edits").
