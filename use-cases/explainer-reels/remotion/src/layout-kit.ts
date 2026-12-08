/**
 * What a layout is (a look's layout.ts) and the helpers to make one. A layout says where the video, the captions and
 * the panel go in three states, and how it moves between them:
 *   full    the creator, talking
 *   below   a split screen with the panel under the face
 *   above   a split screen with the panel over the face
 * Most layouts only need `states()` with the three positions: see parts/layout/floating-card.ts and corner.ts.
 *
 * Every layout keeps the same promises, so every scene works in all of them (`app.py check-look` tests them on many heads):
 * - the panel is 1080 x 500 (PanelScene places it), and what is in it stays above y 1600, clear of the platform's buttons
 * - a full-face title (y 110 to 560) sits on the video, never on the background, where white text could vanish
 * - the whole head is in view, the picture fills its window, and no caption sits on the face or on the edge of the video
 */
import {CAPTION_SCALE, CORNER, DATA} from './lib';
import type {CaptionPlace} from './parts';

/** Where the video window is, and the picture in it: its size (scale) and how far it moves (shiftX, shift). */
export type Box = {left: number; top: number; width: number; height: number; scale: number; shiftX: number; shift: number};
/** Where the panel is in a split: under the face or over it. */
export type PanelPos = 'below' | 'above';
export type State = 'full' | PanelPos;
/** How far the reel is in each kind of split (0 to 1). Both are above 0 when one split follows another straight away. */
export type Split = {below: number; above: number};
/** round: how far the top and the bottom corners are rounded (0 to 1). shadow: how strong the window's shadow is (0 to 1). */
export type Window = Box & {round: [number, number]; shadow: number};
export type Layout = {
  zoomOrigin: number; // the height in the picture that zooms are centered on: the middle of the head
  video: (s: Split) => Window;
  captions: (s: Split) => CaptionPlace;
  panel: Record<PanelPos, {top: number; scale: number}>;
};

const D = DATA as any;
/** The head in the full-face picture (1080 x 1920), as measured by captions.py, or where it usually is. */
export const HEAD: {hair: number; chin: number} = D.head && D.head.chin > D.head.hair ? D.head : {hair: 440, chin: 1080};
/** The height the picture is zoomed around: the middle of the head. */
export const HEAD_MIDDLE = (HEAD.hair + HEAD.chin) / 2;
/** The jump-cut zoom and the drift make the picture in a split up to this much bigger (zoomAt in ARoll.tsx). */
export const ZOOM = 1.066;

export const clamp = (v: number, low: number, high: number) => Math.max(low, Math.min(high, v));

/** A card of at most `most` px wide between y `top` and `bottom`, with the whole head in it and its middle near `at` (0 = top, 1 = bottom). */
export const card = (top: number, bottom: number, most: number, at: number, hairRoom = 30): Box => {
  const height = bottom - top;
  const half = ((HEAD.chin - HEAD.hair) / 2) * ZOOM;
  const room = hairRoom + 45;
  const scale = clamp((height - room) / (2 * half), 0.6, most / 1080);
  const width = 1080 * scale;
  const want = height * at - HEAD_MIDDLE;
  const least = hairRoom - (HEAD_MIDDLE - half * scale);
  const furthest = height - 45 - (HEAD_MIDDLE + half * scale);
  // and the picture always fills the card: its top edge is never in view, nor its bottom edge
  const shift = clamp(Math.min(Math.max(want, least), furthest), height - (HEAD_MIDDLE + (1920 - HEAD_MIDDLE) * scale), -HEAD_MIDDLE * (1 - scale));
  return {left: (1080 - width) / 2, top, width, height, scale, shiftX: 0, shift};
};

/** A box of 3:4 with head and shoulders: captions.py's corner crop, made bigger when the whole head needs it. */
export const cornerBox = (left: number, top: number, width: number): Box => {
  const c = CORNER;
  const height = (width * 4) / 3;
  const y0 = Math.min(c.y, HEAD.hair - 40);
  const y1 = Math.max(c.y + (c.w * 4) / 3, HEAD.chin + 90);
  const w = Math.min(1080, ((y1 - y0) * 3) / 4);
  const x = clamp(c.x + c.w / 2 - w / 2, 0, 1080 - w);
  const y = clamp(y0, 0, 1920 - (w * 4) / 3);
  const scale = width / w;
  return {left, top, width, height, scale, shiftX: left - 540 - (x - 540) * scale, shift: -(HEAD_MIDDLE + (y - HEAD_MIDDLE) * scale)};
};

/** Full-face captions: over the chest, under the chin, and no lower than `bottom`. `size` is for the big word style. */
export const chest = (box: Box, bottom: number): CaptionPlace => {
  const chin = box.top + HEAD_MIDDLE + (HEAD.chin - HEAD_MIDDLE) * box.scale + box.shift;
  const y = clamp(chin + 130 * Math.max(1, CAPTION_SCALE), 1330, bottom - 125);
  return {y, anchor: 0.5, surface: 'video', compact: false, size: Math.min(150 * CAPTION_SCALE, Math.round(((bottom - 56 - y) * 2) / 1.04))};
};

/** The video over the whole screen. */
export const SCREEN: Box = {left: 0, top: 0, width: 1080, height: 1920, scale: 1, shiftX: 0, shift: 0};

/**
 * A layout from its three states, with everything in between worked out.
 * jump: the captions change place in one step (when they would cross the face if they moved)
 * framed: round corners and a shadow in full face too
 */
export const states = (t: {
  video: Record<State, Box>;
  captions: Record<State, CaptionPlace>;
  panel: Layout['panel'];
  jump?: boolean;
  framed?: boolean;
}): Layout => {
  // two splits back to back: the two shares never add up to more than one
  const between = (v: Record<State, any>, k: string, {below, above}: Split) =>
    v.full[k] + ((v.below[k] - v.full[k]) * below + (v.above[k] - v.full[k]) * above) / Math.max(1, below + above);
  return {
    zoomOrigin: HEAD_MIDDLE,
    panel: t.panel,
    video: (s) => {
      const at = (k: keyof Box) => between(t.video, k, s);
      const round = t.framed ? 1 : Math.min(1, s.below + s.above);
      return {
        left: at('left'),
        top: at('top'),
        width: at('width'),
        height: at('height'),
        scale: at('scale'),
        shiftX: at('shiftX'),
        shift: at('shift'),
        round: [round, round],
        shadow: round,
      };
    },
    captions: (s) => {
      const now: State = s.below + s.above <= 0.5 ? 'full' : s.below >= s.above ? 'below' : 'above';
      return t.jump ? t.captions[now] : {...t.captions[now], y: between(t.captions, 'y', s), anchor: between(t.captions, 'anchor', s)};
    },
  };
};
