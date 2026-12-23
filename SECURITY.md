# Security

## Report a problem

Found something that could harm people who use the toolkit? Please report it in private, not in a public issue:

1. Open the **Security** tab of this repository on GitHub.
2. Click **Report a vulnerability** and say what you found and how to see it happen.

You'll get an answer within a week. Once it is fixed, you're named in the fix's notes if you'd like that.

Fixes go into the latest version on `main` only. To get them, update your copy of the toolkit and run `/setup` again.

## What to know when you use the toolkit

- **Your content stays on your computer.** Clips, scripts, your profile and finished reels are never committed or
  uploaded by the toolkit. The speech model runs on your computer. Claude reads your profile, scripts, transcripts and
  frames from your clips to do the edit.
- **A look can contain code.** A look's parts (`layout.ts`, `captions.tsx` and the others) run on your computer when
  the look is checked, previewed or rendered. `check-look` catches mistakes, not bad intentions. The looks in this
  repository are read by the toolkit's owner before they are merged. Read the parts of a look from anywhere else
  before you run it, the same way you would with any program from a stranger.
- **The preview can be seen on your network.** While the preview (Remotion Studio) is open, other devices on the same
  Wi-Fi can reach it. Keep your computer's firewall on, and close the preview before you join a public network.
- **Setup installs tools from their official homes** (Homebrew or winget, npm, PyPI, Hugging Face), in the exact
  versions the toolkit lists, and asks before each install.

## For people who send changes

- Pull requests are checked on GitHub with read-only access and no secrets.
- A pull request with a new look may only change that look's own folder (`.github/pull_request_template.md`). Only a new
  kind of reel brings its first looks along; that is a change to the toolkit, and is read as one.
- Never put keys, passwords or your own content (profile, clips, reels) in a pull request.
