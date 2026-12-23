import {T, clipStart, clipEnd, DATA} from './lib';
import type {Shot} from './stage';

/*
 * Per-video timing plan. Every time is in seconds on the cut timeline, taken from spoken words with
 * T(clip, word, nth, 's'|'e'), clipStart(clip) and clipEnd(clip), so it stays in sync if cuts change.
 * See references/example/plan.ts for a filled-in version.
 */

// What is on screen instead of the creator's face, in order: a screen recording in a phone, or a filmed scene.
// Anywhere without a shot, the creator is. All options: `Shot` in stage.ts.
export const SHOTS: Shot[] = [];

// Punch-in zooms while the creator is on screen: [start, end, scale 1.14-1.22] on key lines
export const PUNCH: [number, number, number][] = [];

// Windows with no captions (a card shows the same words instead)
export const NO_CAPTIONS: [number, number][] = [];

// Darken the video under a big quote or number
export const DARKEN: [number, number][] = [];

// Caption keyword colors: normalized word -> color. In an ad, few: the app's name and the result
export const KEYWORDS: Record<string, string> = {};

// Fix the key word a caption picked: normalized word -> true (always) or false (never)
export const BIG_WORDS: Record<string, boolean> = {};

// keep imports used even when the plan is empty
void T;
void clipStart;
void clipEnd;
void DATA;
