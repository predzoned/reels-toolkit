import {T, clipStart, clipEnd, DATA, C} from './lib';

// Split-screen windows, in seconds. No third value = the profile's panel position (below the face by default);
// 'above' puts the panel on top and moves the video down (here: the "test and tweak" list and the poll).
export const SPLITS: [number, number, ('below' | 'above')?][] = [
  [clipStart('03'), clipEnd('05')],
  [clipStart('07'), clipEnd('11')],
  // starts 0.3 s before the full-screen list ends, so this split slides in hidden under the list
  [clipEnd('13') - 0.3, clipEnd('14'), 'above'],
  [T('15', 'each') - 0.1, clipEnd('17')],
  [clipStart('18'), T('18', 'thats') - 0.05, 'above'],
];

// Full-screen list windows (CleanList in Scenes2.tsx): the captions move to the band under the list.
// The list comes in from full face, as the mistakes start being named, and cuts into the next split.
export const LISTS: [number, number][] = [[T('13', 'we') - 0.15, clipEnd('13')]];

// Calm video effects. effects.json (next to this file) holds the same word cues, and effects.py bakes them into
// the video. Over these windows the plan keeps out of their way: full face, no punch-in, no darkening, and
// nothing drawn above the head, where the crossed-out word goes. Reel.tsx gives each one its sound.
export const FX: Record<'reveal' | 'oldWay', [number, number]> = {
  reveal: [T('06', 'habits') - 0.1, T('06', 'way', 0, 'e') + 0.25], // "Habits work the same way": the turn of the reel
  oldWay: [T('12', 'i', 1) - 0.1, T('12', 'client', 0, 'e')], // "I tried to change everything at once"
};

// Punch-in zooms in full mode: [start, end, scale]. The two effect moments above get no punch-in.
export const PUNCH: [number, number, number][] = [
  [T('15', 'you'), T('15', 'once', 0, 'e') + 0.2, 1.2],
  [T('18', 'small') - 0.1, DATA.duration, 1.14],
];

// Caption-free windows (big kinetic text shows the words instead)
export const NO_CAPTIONS: [number, number][] = [
  [T('15', 'you') - 0.05, T('15', 'once', 0, 'e') + 0.3],
  [T('18', 'small') - 0.05, DATA.duration + 5],
];

// Darken the video for kinetic-quote moments
export const DARKEN: [number, number][] = [
  [T('15', 'my') - 0.1, T('15', 'once', 0, 'e') + 0.3],
  [T('18', 'small') - 0.1, DATA.duration + 5],
];

export const CHAPTERS: {at: number; label: string}[] = [
  {at: clipStart('03'), label: 'The bakery'},
  {at: clipStart('07'), label: 'The 3 parts'},
  {at: clipStart('12'), label: 'My story'},
  {at: clipStart('15'), label: 'Key takeaway'},
  {at: clipStart('17'), label: 'Friendly tip'},
];

// Caption words drawn in a color (lowercase, punctuation ignored)
export const KEYWORDS: Record<string, string> = {
  cue: C.front,
  routine: C.back,
  reward: C.db,
  bakery: C.yellow,
  broke: C.red,
  habit: C.ai,
  habits: C.ai,
};

// The big word of each caption is picked by itself. These fix the picks that were wrong in this reel:
export const BIG_WORDS: Record<string, boolean> = {
  '10': true, // "more than 10": the number is the point, and "than" was picked
  thats: false, // "That's why you", "That's it for": a joining word was the big one
};
