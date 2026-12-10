# Helping with reels-toolkit

Thanks for wanting to help. You don't need to be a programmer for most of this.

## Something isn't working
1. Type `/check` in Claude first. It fixes most setup problems.
2. Still stuck? Open the **Issues** tab on GitHub, click **New issue**, and pick **Something isn't working**.

Say what you did, what you expected and what happened instead. Leave out your clips, your profile and anything
private: issues are public.

## You have an idea
Open the **Issues** tab, click **New issue**, and pick **An idea**. Say what you'd like to do that you can't do today.

## You found a security problem
Don't open an issue. Report it in private: see `SECURITY.md`.

## Share your look
Type `/share-look` in Claude. It checks your look, makes the preview picture and, after your OK, opens the pull request
for you. A look's pull request changes one folder only: `use-cases/<use case>/looks/<your look>/`.

## Change the toolkit's code
For anything bigger than a small fix, open an issue first, so we can agree on the idea before you do the work.

1. Fork the repo and make a branch.
2. Install what the tests need: `npm ci` and `uv sync`. (`/setup` doesn't install these.)
3. Read "How the code is built" in `AGENTS.md`. The short version: `core/` is the shared engine, `use-cases/` holds each
   kind of reel, and a look only changes its own folder.
4. Run `npm test` and `npm run check`. Both must pass.
5. Open a pull request. Say what changes and why.

Keep one pull request to one change. Never put keys, passwords or your own content (profile, clips, reels) in it.

## What happens next
- The toolkit's owner reads every pull request and is the only one who can merge.
- The checks on your pull request start after the owner approves them, so they may wait a little.
- What you send is shared under this repo's MIT License (`LICENSE`).
