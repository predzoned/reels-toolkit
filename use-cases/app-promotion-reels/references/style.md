# Style guide: app promotion reels

The goal: the right viewer sees their own day in the first seconds, watches the app fix one thing in it, and knows the one
place to go. An ad is **cut, not decorated**. At any moment the viewer looks at one thing: the creator, a scene, or the app.
The worked example is `references/example/`; copy its patterns, not its words.

## 1. The picture
Positions are at the top of `remotion/src/stage.ts`, and the plan checks itself (`planProblems`).
- 1080 x 1920, 30 fps. Keep text and key graphics inside x 70 to 960 and above y 1600: the platform's buttons are outside it.
- **The creator** fills the screen: hook, turn, what changed, the ask. The face stays as filmed, and nothing covers it.
- **A scene** fills the screen: the trouble, and life after it. A hard cut in and out, a slow push in, and the captions low.
- **A screen** is the real app, moving, in a plain phone (a browser window when the recording is wide). The creator stays in
  the corner, so there is still a person. Never the flat recording over the whole screen, and never a drawn copy of the app.
- **Only a voice** (a clip with no picture): every second needs a shot or a card on top.

## 2. The feel decides the cut
The script names one feel. It sets what leads and how fast the cuts come. The seconds are a guide, not a rule.

| Feel | What leads | Shots | Cuts | Graphics | Music |
|---|---|---|---|---|---|
| **Demonstration** | the app: about half the ad | one clear task from start to finish, real taps, a closer look at the result | a screen holds 3 to 6 s, so the eye can follow | `Callout` for each step | steady, light |
| **Testimonial / spokesperson** | the face: about two thirds | long holds on the person, the app only to show what they mean | few; punch-ins on the honest lines | few: `Quote` with a name, one `Proof` | low |
| **Slice of life** | scenes: the first half | a small everyday story, hands and places, then the phone comes into the same scene | 1.5 to 3 s a scene, longer on the turn | almost none until the app | warm; a scene's own sound under the voice (`volume` 0.1 to 0.2) |
| **Scientific / proof-led** | the result: number, test, before and after | the same thing done both ways, the app doing it live | slow on the evidence | `Proof` with its source, `BeforeAfter` | quiet, so the number lands |

## 3. The first three seconds
- Frame 0 is the cover. From frame 1, the trouble is already there: no logo, no greeting, no "hi guys".
- The hook works **without sound**: a `HookTitle` of 2 to 6 words above the head, on screen for the whole line. Hide the
  captions where they would repeat it (`NO_CAPTIONS`).
- Something changes by second 3: a cut to the scene, a punch-in, or the app itself.
- The app doesn't have to be named yet, but the first seconds have to be about the thing it fixes.

## 4. Showing the app
- **One task.** Pick the shortest path that ends in the result the hook asked for. Leave out sign-up, settings and menus.
- **Every tap on its word.** `cues` put a moment of the recording on a spoken word; `taps` draw the finger. Find both with
  `frames.py footage <reel> <name>`: it shows the recording with its seconds and a scale for x and y.
- **Speed.** With cues, slow parts (loading, typing) play faster by themselves. More than 3 times faster looks frantic: start
  later in the recording, or cut to the creator while it loads.
- **Closer.** `focus` with a scale of 1.2 to 1.6 on what matters, after the viewer has seen the whole screen for a second.
- **Private things.** Look at every recording for real names, faces, numbers, messages, balances and pop-ups before you use it.
  A new recording with made-up data is best; `hide` covers a spot.
- The app as it is: no features it doesn't have, no faster result than the real one without saying so.

## 5. Graphics, and the moment each is for
In `AdGraphics.tsx`. One at a time, and never the sentence that is being said.

| Piece | The moment |
|---|---|
| `HookTitle` | the hook, in big words above the head |
| `AppReveal` | the app is named: icon, name, what it does |
| `Callout` | next to the phone: what to look at, with a number when it is a step |
| `BeforeAfter` | the old way, then the new way on its word |
| `Proof` | one checked number. It needs its source on screen; no source, no number |
| `Quote` | the exact words of a real person who agreed to be shown |
| `GetIt` | the ask: the button is pressed on the word that says what to do |
| `Disclosure` | who is talking, by itself, for the first 6 s |

`promo.ts` holds the app's name, line, button, place and disclosure once, for all of them, the cover and the end card.
Core's graphics work here too (`core/references/collection.md`), but a list or a follow button is rarely right in an ad.

## 6. Rhythm
- Something new to see every 2 to 4 s: a cut, a tap, a closer look, a callout. Cut on the word, never between two.
- Not two screens in a row without a word on what changed. After 10 s of app, come back to the face or a scene.
- The turn gets air: hold the face, no graphic, then cut to the app.
- Punch-ins (1.14 to 1.2) at most three times, on lines that carry feeling. At most two of core's video effects, only on the
  creator's full face, and none at the reveal or the ask.
- The last line, the ask and the end card say the same thing: one app, one action, one place.

## 7. Sound
- The voice first: -14 LUFS in the final mix, music low under it, as in every reel.
- A sound only where something happens on screen: `whoosh` (soft) when the phone comes in, `click` on a tap, `pop` on a card,
  `ding` once at the reveal. No riser, no hits: they make it sound like an ad.
- Never on the soft start or end of a line.
- The toolkit makes its own music, so it can be used to promote something. A song from an app's library often can't.

## 8. Honest, always
- The disclosure is on screen early and in the post caption: "I made this app", "Paid partnership with ...", "Free access from ...".
- Only what is true today: price, platforms, "free". Check the script's list of things to check before you put them on a card.
- No countdown, no "only today", no stars, download counts or reviews that aren't real and current.
- No other app's name or logo in a bad light. The app's own icon is fine when it is the creator's or its maker agreed.

## 9. Self-check before the preview
Stills at the hook, the first scene, each tap, the reveal, each card, the ask and the end card (`app.py <reel> stills`):
- with the sound off, the hook, the app and the ask can all be understood
- one thing to look at in every still, nothing on the face, nothing at y > 1600
- each tap is on the button it means, and the result is on screen for at least 1.5 s after it
- no private data on any screen, also in the frames between two stills
- no word shows twice at once, and callouts stay beside the phone
- the app's name is spelled as its maker spells it, everywhere
- the disclosure is there and can be read
- the ask on the card, the end card, the voice and the post caption is the same
