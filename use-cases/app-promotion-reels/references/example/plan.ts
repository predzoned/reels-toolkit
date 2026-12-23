import {C, T, clipEnd, clipStart} from './lib';
import type {Shot} from './stage';

/*
 * The timing plan of the sample ad. The trouble is a scene, the app is on screen while it is explained, and the creator is
 * full screen for the hook, the turn and what changed. Clip 07 is only a voice: every second of it has something on top.
 */

export const SHOTS: Shot[] = [
  {a: T('02', 'our'), b: clipEnd('02'), scene: 'chats', push: 0.09},
  // the tap lands on "once" and the new line shows right after, on "everyone"
  {
    a: clipStart('04'),
    b: clipEnd('04'),
    screen: 'add',
    cues: [
      [2, T('04', 'item')],
      [3, T('04', 'everyone')],
    ],
    taps: [{at: T('04', 'item'), x: 0.5, y: 0.915}],
  },
  // a closer look at the line that gets ticked off
  {
    a: clipStart('05'),
    b: clipEnd('05'),
    screen: 'tick',
    cues: [[2, T('05', 'ticks')]],
    taps: [{at: T('05', 'ticks'), x: 0.14, y: 0.435}],
    focus: [{a: T('05', 'buys') - 0.2, b: T('05', 'nobody'), x: 0.4, y: 0.43, scale: 1.35}],
  },
  {a: clipStart('07'), b: T('07', 'try'), screen: 'tick', start: 3},
];

export const PUNCH: [number, number, number][] = [
  [T('01', 'nobody'), clipEnd('01'), 1.16],
  [T('06', 'one'), clipEnd('06'), 1.14],
];

// the hook title and the ask already show these words, so the captions rest there
export const NO_CAPTIONS: [number, number][] = [
  [0, T('01', 'and')],
  [T('07', 'link') - 0.15, clipEnd('07')],
];
export const DARKEN: [number, number][] = [];
export const KEYWORDS: Record<string, string> = {basket: C.yellow};
export const BIG_WORDS: Record<string, boolean> = {twice: true, one: true};
