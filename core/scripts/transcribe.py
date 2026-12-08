"""Transcribe every clip with word timings (Whisper small, multilingual; works for Taglish).
Usage: uv run python core/scripts/transcribe.py <reel> [--model DIR] [--language xx] [--prompt "names and terms to expect"]
       uv run python core/scripts/transcribe.py <reel> --kept
Language and prompt default to the profile (app/src/brand.json: "language", "transcribePrompt").
Writes <work>/transcript_raw.json  {"01": {"text": ..., "words": [{w,s,e,p}]}, ...}

--kept: for a long take with retakes. After the earlier takes are removed from segments.json, transcribe only
what is kept, each stretch on its own. Whisper loses track in a clip full of repeated lines and silences (it
skipped a whole take and stretched one word over 12 s), and a line said several times gives the captions
several places to land. The first transcript stays in transcript_raw_full.json.
"""
import argparse, glob, json, os, shutil, subprocess
import numpy as np
from scipy.io import wavfile
from faster_whisper import WhisperModel
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import work_dir, ffmpeg, WHISPER_DIR  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('work'); ap.add_argument('--model', default=WHISPER_DIR)
ap.add_argument('--prompt', default=None); ap.add_argument('--language', default=None)
ap.add_argument('--kept', action='store_true')
a = ap.parse_args()
W = work_dir(a.work)
SR, JOIN, PAD = 16000, 1.5, 0.15  # kept ranges closer than JOIN s are one stretch (a pause inside a take)
kept = None
if a.kept:
    kept = {k: v['keep'] for k, v in json.load(open(f'{W}/segments.json', encoding='utf-8')).items()}
    if not os.path.exists(f'{W}/transcript_raw_full.json'):
        shutil.copy(f'{W}/transcript_raw.json', f'{W}/transcript_raw_full.json')


def stretches(k, dur):
    """[(start, end)] to transcribe: the whole clip, or with --kept its kept ranges joined across short pauses."""
    if kept is None:
        return [(0.0, dur)]
    out = []
    for s, e in kept.get(k, []):
        if out and s - out[-1][1] < JOIN:
            out[-1][1] = e
        else:
            out.append([s, e])
    return [(max(0.0, s - PAD), min(dur, e + PAD)) for s, e in out]
brand = json.load(open(f'{W}/app/src/brand.json', encoding='utf-8')) if os.path.exists(f'{W}/app/src/brand.json') else {}
lang = a.language or brand.get('language') or None   # None = let Whisper detect
prompt = a.prompt or brand.get('transcribePrompt') or None
clips = sorted(glob.glob(f'{W}/clips/*'))
m = WhisperModel(a.model, device='cpu', compute_type='int8', cpu_threads=os.cpu_count() or 2)
out = {}
for c in clips:
    k = os.path.basename(c).split('.')[0]
    wav = f'{W}/audio16/{k}.wav'
    if not os.path.exists(wav):
        subprocess.run([ffmpeg(), '-v', 'error', '-y', '-i', c, '-vn', '-ac', '1', '-ar', '16000', wav], check=True)
    audio = wavfile.read(wav)[1].astype(np.float32) / 32768.0  # (av-based loading breaks on some versions)
    words, text = [], []
    for t0, t1 in stretches(k, len(audio) / SR):
        segs, _ = m.transcribe(audio[int(t0 * SR):int(t1 * SR)], language=lang, word_timestamps=True, initial_prompt=prompt, beam_size=5,
                               vad_filter=False, condition_on_previous_text=False)
        for s in segs:
            text.append(s.text.strip())
            for w in s.words:
                words.append({'w': w.word, 's': round(t0 + w.start, 3), 'e': round(min(t0 + w.end, t1), 3), 'p': round(w.probability, 2)})
    out[k] = {'text': ' '.join(text), 'words': words}
    print(k, out[k]['text'], flush=True)
    json.dump(out, open(f'{W}/transcript_raw.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
