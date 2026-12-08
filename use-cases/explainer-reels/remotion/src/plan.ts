import {T, clipStart, clipEnd, DATA} from './lib';

/*
 * Per-video timing plan. Every time is in seconds on the cut timeline, taken from spoken words with
 * T(clip, word, nth, 's'|'e'), clipStart(clip) and clipEnd(clip), so it stays in sync if cuts change.
 * See references/example/plan.ts for a filled-in version.
 */

// Split-screen windows (explanations, lists, diagrams): [start, end] puts the panel where the profile's `panel`
// setting says (below the face by default); [start, end, 'above'] or [start, end, 'below'] picks it for that window.
export const SPLITS: [number, number, ('below' | 'above')?][] = [];

// Punch-in zooms in full-face mode: [start, end, scale 1.14-1.22] on key lines
export const PUNCH: [number, number, number][] = [];

// Windows with no captions (a big kinetic quote shows the same words instead)
export const NO_CAPTIONS: [number, number][] = [];

// Windows where a full-screen CleanList (list.tsx) covers the video: the captions move to the band under the list
export const LISTS: [number, number][] = [];

// Darken the video under kinetic quotes / sign-off
export const DARKEN: [number, number][] = [];

// Chapter chips (top-left), one per section after the intro
export const CHAPTERS: {at: number; label: string}[] = [];

// Caption keyword colors: normalized word -> color, one color per concept for the whole video
export const KEYWORDS: Record<string, string> = {};

// The big word of a caption is picked by itself (a keyword, else the longest word that says
// something). Fix a wrong pick here: normalized word -> true (always the big one) or false (never)
export const BIG_WORDS: Record<string, boolean> = {};

// keep imports used even when the plan is empty
void T;
void clipStart;
void clipEnd;
void DATA;
