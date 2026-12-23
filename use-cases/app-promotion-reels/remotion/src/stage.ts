/**
 * What is on screen when, and where it goes. An ad is cut, not split: at any moment the viewer sees one thing.
 *
 *   the creator       fills the screen, captions over the chest
 *   a scene           fills the screen, captions at y 1400
 *   a screen          the phone in the light                       the phone alone (me: false, or a voice-only reel)
 *     y 120   phone, x 70 to 680   | callouts, x 704 to 960        phone in the middle, x 160 to 920
 *     y 1070                       | the creator, x 705 to 960
 *     y 1410  phone ends           | ends
 *     y 1505  captions, one line, clear across the screen
 *
 * A wide recording (a website on a computer) uses x 60 to 960 and y 300 to 1040, above the creator's box.
 */
import {DATA, FPS} from './lib';
import {FOOTAGE, voiceOnly, type Cue, type Focus, type Hide, type Rect, type Tap} from './footage';
import type {CaptionPlace} from './parts';

export type Shot = {
  a: number; // seconds in the reel, from T()
  b: number;
  // one of the two:
  screen?: string; // a screen recording, by its name in raw/<reel>/screens
  scene?: string; // a filmed scene, by its name in raw/<reel>/scenes
  start?: number; // the second of the recording it starts at
  cues?: Cue[]; // [second in the recording, second in the reel]: lands a moment on its word
  // a screen:
  taps?: Tap[]; // where a finger touches
  focus?: Focus[]; // a closer look at one place
  hide?: Hide[]; // something private, covered
  me?: boolean; // the creator in the corner (default: yes, when they are on camera)
  // a scene:
  at?: [number, number]; // the part of a wide scene that stays in view
  push?: number; // how far it pushes in (default 0.05)
  volume?: number; // its own sound under the voice, 0 to 0.3
};

const D = DATA as any;
/** The chin in the full-screen picture, as measured by captions.py, or where it usually is. */
const CHIN: number = D.head?.chin ?? 1080;

/** The creator's box in the corner: its lower edge. */
export const ME_BOTTOM = 1410;
/** Beside the phone, above the creator: room for a callout. */
export const SIDE: Rect = {left: 704, top: 130, width: 256, height: 900};

const PHONE: Rect = {left: 70, top: 120, width: 610, height: 1290};
const PHONE_ALONE: Rect = {left: 160, top: 120, width: 760, height: 1290};
const WIDE: Rect = {left: 60, top: 300, width: 900, height: 740};
const WIDE_ALONE: Rect = {left: 60, top: 420, width: 900, height: 740};

/** Where the frame of a screen recording may be. */
export const screenBox = (wide: boolean, me: boolean): Rect => (wide ? (me ? WIDE : WIDE_ALONE) : me ? PHONE : PHONE_ALONE);

export const isWide = (shot: Shot) => {
  const info = shot.screen ? FOOTAGE.screens[shot.screen] : undefined;
  return !!info && info.w > info.h;
};

/** Is the creator in the corner of this shot? Never in a reel, or a part of it, that is only a voice. */
export const withMe = (shot: Shot) => shot.me !== false && !voiceOnly(D.timeline, (shot.a + shot.b) / 2);

export const shotAt = (shots: Shot[], t: number) => shots.find((s) => t >= s.a && t < s.b);

/** True when the shot follows another screen straight away: the phone is there already, so it doesn't come in again. */
export const goesOn = (shots: Shot[], shot: Shot) =>
  shots.some((s) => s !== shot && s.screen && shot.screen && Math.abs(s.b - shot.a) < 0.05 && isWide(s) === isWide(shot));

export const FACE_CAPTIONS: CaptionPlace = {y: Math.min(1475, Math.max(1330, CHIN + 130)), anchor: 0.5, surface: 'video'};
export const SCENE_CAPTIONS: CaptionPlace = {y: 1400, anchor: 0.5, surface: 'video'};
export const SCREEN_CAPTIONS: CaptionPlace = {y: 1505, anchor: 0.5, surface: 'panel', compact: true};

/** Where the captions go at frame f. A part that is only a voice has the look's background, like a screen. */
export const captionPlace =
  (shots: Shot[]) =>
  (f: number): CaptionPlace => {
    const t = f / FPS;
    const shot = shotAt(shots, t);
    if (shot?.scene) return SCENE_CAPTIONS;
    return shot || voiceOnly(D.timeline, t) ? SCREEN_CAPTIONS : FACE_CAPTIONS;
  };

/** Mistakes in a plan that are easy to make and hard to see. Reel.tsx stops with them. */
export const planProblems = (shots: Shot[]): string[] => {
  const say = (s: Shot) => `${s.screen ?? s.scene ?? 'a shot'} (${s.a.toFixed(1)} to ${s.b.toFixed(1)})`;
  const out = shots.flatMap((s) => [
    ...(!s.screen === !s.scene ? [`${say(s)} needs a screen or a scene, not both`] : []),
    ...(s.b - s.a < 0.5 ? [`${say(s)} is too short to see`] : []),
    ...(s.taps ?? []).filter((x) => x.at < s.a || x.at > s.b).map((x) => `${say(s)} has a tap at ${x.at.toFixed(1)}, outside it`),
    ...(s.focus ?? [])
      .filter((x) => x.a < s.a || x.b > s.b + 0.36)
      .map((x) => `${say(s)} looks closer from ${x.a.toFixed(1)} to ${x.b.toFixed(1)}, outside it`),
  ]);
  const line = [...shots].sort((x, y) => x.a - y.a);
  for (let i = 1; i < line.length; i++)
    if (line[i].a < line[i - 1].b - 0.01) out.push(`${say(line[i - 1])} and ${say(line[i])} are on screen at the same time`);
  return out;
};
