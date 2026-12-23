---
description: One-time setup of reels-toolkit on this computer. Asks before installing anything.
---

Set up reels-toolkit on this computer. The user may not be technical: plain words, one short line per step.

1. **Already done?** If `.cache/setup-done.json` exists, say "Setup was already done on <date in it>." and stop.
   If something seems broken, suggest `/check` instead.

2. **uv** (installs Python and the Python parts of the toolkit, only inside this folder, no password needed).
   Run `uv --version`. If it's missing, explain that in one line and ask before installing it:
   - Mac: `curl -LsSf https://astral.sh/uv/install.sh | sh`
   - Windows: `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`
   If `uv` is still not found right after, call it by its full path for the rest of this setup:
   `~/.local/bin/uv` (Mac) or `~/.local/bin/uv.exe` (Windows). Remember that you installed it (step 7).

3. **What's missing:** `uv run --no-project --python 3.12 setup/setup.py status` (JSON). If `setup_done` is set,
   do step 1. Otherwise list every step with `"ready": false`: its title and `why`, and whether it installs on
   the computer (`installs_on_computer`) or stays inside this folder.

4. **Ask once** with AskUserQuestion: install all of them / let me pick / not now. Mention that Claude will
   also show its own permission prompt before each install, and that this is expected. Steps with `user_does_it`
   (Homebrew on a Mac, a restart after a Windows install) can't be done by you: show those instructions
   word for word, do the other steps, and tell the user to run `/setup` again after.

5. **Install** each approved step in the order listed: `uv run --no-project --python 3.12 setup/setup.py install <id>`.
   Before each one, say in one line what it's doing (downloads can take a few minutes). If a step fails,
   say what failed in plain words and stop: running `/setup` again continues where it stopped.

6. **Remotion plugin** (Remotion's official guide for Claude, so the video editor is used well). It is listed in
   `.claude/settings.json`. If no skills named `remotion:...` are in your skill list, explain it in one line and
   ask. If yes: run `claude plugin install remotion@remotion --scope project` when the `claude` command exists;
   otherwise tell the user: in the Claude app sidebar open Customize, then Plugins, then Discover, search
   "remotion", click Add, and restart the app. This doesn't block finishing.

7. **Finish:** `uv run --no-project --python 3.12 setup/setup.py finish`. If it lists missing pieces, say which,
   and that `/setup` can be run again. If it's done, end with what to do next:
   - Ask for a script, for example "write a script about <topic>".
   - Have an app to promote? Say "write an ad for my app".
   - After filming, put the clips in `raw/_inbox` and say "edit my new clips" (or "edit my app ad").
   - For a look of their own, type `/design-look` (any time).
   - `docs/your-first-reel.md` shows the steps, filming tips and choices, with pictures.
   Your profile (name, style, colors) is asked the first time a workflow needs it.
   If this setup installed uv, Node.js or ffmpeg, first ask the user to close and reopen the Claude app, so
   every new tool is found from now on.
