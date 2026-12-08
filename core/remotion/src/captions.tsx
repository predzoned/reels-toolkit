import React from 'react';
import {useCurrentFrame} from 'remotion';
import {DATA, FPS, inWin} from './lib';
import type {CaptionPlace, Captions as CaptionsPart} from './parts';
import {captions} from './look/captions';

export type {CaptionPlace};

const {letters, Caption}: CaptionsPart = captions;

/**
 * Join data.json's short captions into longer lines. A line ends at the end of a sentence, at a new clip, at a pause,
 * and where the captions hide or come back (`stops`, seconds), so no line shows words from a hidden part.
 */
export const joinLines = (caps: any[], letters: number, stops: number[]) => {
  const out: any[] = [];
  for (const c of caps) {
    const last = out[out.length - 1];
    const prev = last?.words[last.words.length - 1];
    const text = last ? [...last.words, ...c.words].map((w: any) => w.text).join(' ') : '';
    if (
      last &&
      text.length <= letters &&
      prev.clip === c.words[0].clip &&
      !/[.!?]$/.test(prev.text) &&
      c.s - last.e < 0.3 &&
      !stops.some((t) => t > last.s && t <= c.s)
    ) {
      out[out.length - 1] = {s: last.s, e: c.e, words: [...last.words, ...c.words]};
    } else out.push(c);
  }
  return out;
};

/**
 * Word-timed captions from data.json, drawn by the look's captions part (look/captions.tsx). Keywords get their own color where
 * the style can show it.
 * - place(f): where to put the caption block at frame f (default: centered at y 1330, over the chest)
 * - hidden: [start, end] seconds where captions are off (e.g. a kinetic quote shows the words instead); they are
 *   also off in data.json's fxHide windows (a word effect above the head)
 * - keywords: normalized word -> color (e.g. {cue: C.front})
 * - big (styles with a key word, like big-word): normalized word -> true (always the big word of its caption) or false (never)
 */
export const Captions: React.FC<{
  place?: (f: number) => CaptionPlace;
  hidden?: [number, number][];
  keywords?: Record<string, string>;
  big?: Record<string, boolean>;
}> = ({place = (): CaptionPlace => ({y: 1330, anchor: 0.5}), hidden = [], keywords = {}, big = {}}) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const off: [number, number][] = [...hidden, ...((DATA as any).fxHide ?? [])];
  const caps = React.useMemo(() => (letters ? joinLines(DATA.captions, letters, off.flat()) : DATA.captions), [letters, JSON.stringify(off)]);
  // fxHide: a word effect sits above the head there (core/scripts/effects.py), so it shows the word instead
  if (inWin(t, off)) return null;
  const cap = caps.find((c: any) => t >= c.s - 0.02 && t < c.e);
  if (!cap) return null;
  return <Caption cap={cap} place={place(f)} keywords={keywords} big={big} />;
};
