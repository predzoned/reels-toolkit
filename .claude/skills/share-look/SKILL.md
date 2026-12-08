---
name: share-look
description: Shares one of the creator's own looks with everyone who uses the toolkit, as a pull request with just that look's folder. Checks the look, makes its preview picture, takes care that nothing personal is in it, and sends it only after the creator says yes. Use when the user wants to share, publish, contribute or submit their look or style, open a pull request for a look, or update a look they shared before.
---

# Share a look

The creator's look ends up in a pull request: one folder, the same files every time. They may not know Git, so say what
happens in plain words and do the steps for them. Run commands from the repo root. One question at a time.

## 1. Pick the look
`uv run --no-project --python 3.12 core/scripts/creator_profile.py looks`

Only looks marked "your own" can be shared. One that isn't saved yet goes through `design-look` first. If there are
several, ask which one.

## 2. What goes in
Open `profile/looks/<key>/look.md`. It needs:
- `author`: ask which name to show. Their page, first name or GitHub name: whatever they like, and everyone can see it.
- `inspired_by` (optional): a few words on the idea, like `film photo albums`. Not another creator's or brand's name.
- A note under the settings that makes sense to a stranger.

Ask once: "Is this your own design, with no logos or pictures from someone else, and is it OK that anyone can use it
for free (the MIT License)?" Without a yes, stop. With a font of their own, its license must allow sharing it: ask for the text
file that came with it and put it in `profile/looks/<key>/fonts/` with the font files.

## 3. Check and make the folder
`uv run python core/scripts/app.py share-look <key>`

- FIX: change it in `profile/looks/<key>/` (the rules for parts: `core/references/look-parts.md`) and run it again. Never change
  the toolkit's shared code to get a look through.
- Already shared before, and it's theirs: add `--replace`.
- "ready to share": nothing has left the computer yet. Show them `preview.jpg` from the folder it names. It always has the drawn
  person and a sample name, never their photo.

## 4. Send it
Say what will be public: the folder's files, the author name, and their GitHub account's name. Ask: "Send it?" Wait for a
clear yes. Then, one step at a time:
1. `git status --short`: other changes in the toolkit stay out of this. Never `git add -A`.
2. `gh auth status`. Without `gh` or a GitHub account, explain what's needed and ask before installing anything. They sign in
   themselves.
3. Start from the newest toolkit, not from whatever is on this computer: `git fetch` the original repository's `main`, and make
   the branch `look/<key>` from it. If changes on this computer are in the way, use a separate `git worktree` and copy the folder there.
4. Add only `use-cases/<use case>/looks/<key>`, and check with `git diff --cached --name-only` that every line starts with it.
   Commit: `Add the <name> look`.
5. Push to their own copy: `gh repo fork --remote` when they can't push to the original.
6. `gh pr create` with `.github/pull_request_template.md` filled in. Tick only what is true.

Downloaded the ZIP instead of cloning? There is no Git history to branch from: clone the toolkit into a new folder, copy
the look's folder there, and do the steps in it.

## 5. After
Give them the link, and say that the check on GitHub takes a few minutes and that the toolkit's owner reads every look
before it's added. If the check fails, read what it says, fix `profile/looks/<key>/`, run step 3 with `--replace`, and push again
after asking. Their own copy keeps working whatever happens to the pull request.
