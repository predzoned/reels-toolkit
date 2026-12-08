---
description: Check that everything reels-toolkit needs is ready, and fix what's missing (asks first).
---

Check this computer's reels-toolkit setup. Plain words, short lines.

1. Run `uv run --no-project --python 3.12 setup/setup.py check`. If `uv` itself is missing, explain it in one
   line and offer to install it as in `/setup` step 2.
2. Run `uv run --no-project --python 3.12 core/scripts/creator_profile.py check` and report the result in one line
   (a missing profile is fine; it's asked the first time a workflow needs it).
3. If everything is READY, say so in one line and stop.
4. For each MISSING piece, say what it is for (from its `why`), then ask once with AskUserQuestion before fixing.
   Fix with `uv run --no-project --python 3.12 setup/setup.py install <id>` (ids from
   `uv run --no-project --python 3.12 setup/setup.py status`). Pieces with `user_does_it` need the user:
   show those instructions word for word.
5. Don't create or delete `.cache/setup-done.json`; `/check` never re-runs the one-time setup.
