# Gotchas (each one cost time before)

**Mac and Windows.** Everything runs through `uv run python ...` and `core/scripts/app.py`, never bash scripts,
`npx` or symlink tricks: Windows has no bash by default, `npx` is a `.cmd` file there, and symlinks need admin
rights (`prepare_reel.py` uses a junction for `node_modules` and hard links for clips instead). Open text files
as UTF-8 (Windows defaults to another encoding and breaks on names like "Señor" or "·"). Give ffmpeg concat
lists bare file names and run it from that folder: Windows backslashes inside the list confuse it. Never pass a
list in quotes on the command line (`'[["hook", 1.5]]'`): older Windows PowerShell drops the inner quotes.
`app.py` takes plain words (`stills hook=1.5 story=1:01`) or a `.json` file (`one .work/<reel>/one.json`) instead.

**Log footage (D-Log, S-Log ...).** The video file doesn't say which color mode it was filmed in (DJI writes it
only in an optional subtitle file), so the creator has to say (`prepare_reel.py --lut`). The conversion
(`common.footage_color`) names the color math both ways, into RGB and back to BT.709: a wrong one shifts every
color (the test in `tests/test_common.py` catches it). A file path inside an ffmpeg filter needs escaping twice
(`common.filter_path`), or a Windows drive's colon or a comma in a folder name breaks the filter.

**Fresh installs on Windows.** After `winget` installs Node.js or ffmpeg, the running Claude app can't see them
until it is closed and reopened. `setup.py` says so; `common.find_tool` also looks in the usual install folders.

**Restricted networks (cloud sandboxes, some offices).** The speech model comes only from Hugging Face. When
that site is blocked, `setup.py install whisper-model` says so and stops: run that one step on another network.
If a Chromium is already installed (Playwright), setup uses it instead of downloading Remotion's browser (path
in `.cache/chrome-path.txt`).

**faster-whisper + PyAV.** `transcribe()` with a file path can crash
(`open() got an unexpected keyword argument 'metadata_errors'`). Pass a float32 numpy array (already
done in `transcribe.py`).

**Whisper on mixed languages (e.g. Taglish).** Whisper "small" gets the shape right but mishears non-English words and names.
Always correct the transcript against the script, keep what was actually said, and list the lines you
had to guess so the creator can check them. Whisper word starts are often early: let the energy VAD
decide where speech is (`segments.py`, `captions.py` do this).

**Words in a silent clip.** Whisper writes words for a clip with no sound at all (often in another alphabet).
`segments.py` finds no speech there and leaves the clip out of the cut, and `captions.py` skips its words and
says so.

**One long take with retakes.** In a 5-minute clip of a 90-second script, Whisper skipped a whole take and
stretched one word over 12 s, and a line said seven times gave the captions seven places to land. After the
earlier takes are removed from `segments.json`, run `transcribe.py <reel> --kept`: it transcribes only the kept
stretches, each on its own. Ranges less than 1.5 s apart count as one stretch there, so a false start followed
by its retake read as one clean sentence and stayed in the reel: transcribe each kept range alone to find them.

**Captions a beat early at a cut.** The soft first word of a take ("Ang", "Sa", "Kaya") is often missing from
Whisper's words, and a word it splits in two ("sa" + "'yo") leaves a half that pairs with the next short word.
Both made a caption pop up on the last frames of the shot before. `captions.py` now keeps unmatched words with
the take that follows and joins the halves first.

**Words that sound cut off.** The audio showed every word whole, yet four starts and endings sounded clipped:
the cut sat a tenth of a second from a softly spoken edge, the next line came in right after, and a whoosh
landed on the quiet syllable. `segments.py` and `prep_aroll.py` now count a pause from where the soft sound
ends, `"hold"` in `segments.json` keeps a pause the cutter would trim, and layout whooshes start at the cut.
A hand-tightened range did the same: "dead air" was measured from Whisper's word end, which comes up to half a
second early on a word that trails off, so trimming to it cut the word in half. `check_cut.py` now measures dead
air from where the sound really stops, and lists any shot edge that lands on the voice.

**Memory.** One ffmpeg filter graph with several `trim`s of a 4K source gets killed (out of memory).
Encode each kept segment with its own ffmpeg call (`-ss` before `-i`), then join with the concat demuxer.

**Frame-exact cuts.** Cut the joined a-roll with `select`/`aselect` on frame indices
(`between(n,a,b)`) and `asetnsamples=n=1600` (48 kHz / 30 fps) so audio chunks line up with frames.
Time-based `between(t,...)` with rounded times dropped frames and made the audio 1.7 s short.

**Long reels and ffmpeg.** A `select` expression with about 100 or more `between()` terms fails ("Cannot
allocate memory"). `prep_aroll.py` sums them in bracketed groups of 40.

**Wordless bits ("dead shots").** The energy VAD keeps short noisy bits (a breath, a shuffle, a reach for the
phone) that have no word in them. `segments.py` drops kept ranges under 0.8 s with no word;
`check_cut.py` lists any dead air that's left.

**Shots that open on closed eyes.** People blink or glance away just before they speak, and that's the ~0.1 s of air
the cut keeps before the voice. `check_cut.py <reel> --edges` lays out every shot's first and last frames to look at.

**Frozen frames in the source.** Phone cameras sometimes repeat frames for a fraction of a second while the
sound keeps going. In the reel it looks like lag, and cutting pauses can't fix it. `check_cut.py` finds them;
cut the stretch out, or cover it with a full-screen graphic.

**Captions near a repeated phrase.** Matching the corrected transcript to Whisper with `SequenceMatcher` paired
a phrase said twice ("I sat at the bank, then I paid at the bank") with the wrong sentence, so the captions ran
seconds off. `captions.py` now aligns word by word with fuzzy matching; still look at the captions around a
phrase said twice.

**Music shorter than the reel.** The tracks run 4:00 to 4:30; `sound.tsx` loops the track so a longer reel
never goes quiet.

**An echo of the voice.** A second `<Audio>` of the a-roll, trimmed to one phrase and delayed, kept sounding
under the lines after it in the preview: the creator heard an echo on everything that followed. Make the echo
its own short sound file instead (cut the phrase out with ffmpeg, mix the softer repeats, save it in
`public/audio/`) and play it once as a sound effect, in a pause, ending before the next line starts.

**Patching a finished video.** Splicing new frames in with `concat` shifted everything by one frame.
Use chunked rendering instead (`core/scripts/render.py`), which starts over by itself when anything in the
reel changed. If you must patch a single file, use `overlay=...:enable='eq(n,0)'` style overlays on the full video, which keeps
every frame in place.

**Long renders die.** A background render can stop (laptop sleeps, app closes). `render.py` renders 30 s
chunks and skips finished ones, so just run it again. Check on it in short waits.

**Preview picks.** Remotion Studio writes drop-down picks straight into `Root.tsx` `defaultProps` (as
`'B' as const`). Keep `defaultProps` an inline object there, or Studio can't save; `app.py <reel> picks` reads it.

**Stopping the preview.** Studio renames its process ("npx remotion studio"), so searching for
`remotion-cli.js` finds nothing. Stop the background task you started it in; `pkill -f <pattern>` can also
match your own shell command, so kill by PID if you must.

**Changing the video while the preview is open.** Replacing `aroll.mp4` or changing the look with Studio open can
crash its video player (`MediaPlaybackError` in the preview's log): the picture freezes and the sound stops. The file
is fine; reload the page, and tell the creator to reload any tab of their own.

**Deleting.** Never delete raw clips. To redo a step, write to new file names or delete single files by full path.

**Glyphs.** Inter "latin" lacks some symbols; `looks.py` puts latin-ext, Inter and DejaVu Sans
behind every font. Draw ✓ / ✗ / arrows as SVG (`Icons.tsx`), not text.

**Haar cascades.** Face, eye and smile detection is crude (talking mouths count as smiles). Use the
ranking only to shortlist; pick frames by looking at the sheets. Natural smiles often happen in the
last second of a clip, after the line is finished (`candidates_edges_*.jpg`).

**Avatar framing.** A face box from Haar starts near the eyebrows; the hair top sits about 0.3 face
heights above it. `frames.py avatar` uses that, but always render the end card and look: the whole
hair must be inside the circle with space above it. Use the uncropped full-width frame
(`grab --full`, e.g. 1240x1920) because the 9:16 crop is too narrow for head-and-shoulders framing.

**Platform length.** Instagram Reels cap at 3:00. Keep the reel plus end card under 180 s, or say so.
