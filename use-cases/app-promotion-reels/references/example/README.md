# Example: a sample app ad (34 s)

A complete ad for a made-up app, "Basket": a shared grocery list. It uses all four kinds of footage, so copy its patterns,
never its words.

- `sample_script.json`: what is said, one entry per clip. The flow is Problem, Agitate, Solution; the feel is a slice of life
  that turns into a demonstration.
- `plan.ts`: the shots. A filmed scene for the trouble, two recordings with cues, taps and a closer look, and a part that is
  only a voice.
- `Scenes.tsx`: the graphics, one per beat: hook title, app reveal, two callouts, before and after, the ask.
- `Reel.tsx`: the layer order and the sounds, each on something that happens on screen.
- `promo.ts`: the app's name, what it does, the button, where to go and the disclosure.

## Look at it
```bash
uv run python use-cases/app-promotion-reels/references/example/make_sample.py
uv run python core/scripts/app.py sample-ad preview
```
`make_sample.py` draws the clips, recordings, scene and icon in `raw/sample-ad/`, sets the reel up like a real one, and puts
the files above in it.
