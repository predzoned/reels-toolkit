/**
 * Big Word's layout, the split screen. The creator fills the screen while talking, and shares it with the panel when
 * there is something to show: the video on one half, the graphics on the other.
 *
 *            below                         above
 *   y 0     video (face moved up)    y 120   panel (500 px)
 *   y 970   ---- video ends          y 640   video starts (face lower, same size)
 *   y 1092  captions (bottom edge)   y 676   captions (top edge, over the hair)
 *   y 1115  panel (500 px)           y 1590  chin, just above the platform's buttons
 *
 * A caption never sits on the line where the video meets the panel: it keeps about 30 px clear on both sides
 * (CAP_GAP), so the gap between the video and a panel below is a caption line plus that room twice.
 *
 * The whole head stays in view: FIT places the picture from the measured head. When the head is too big for the
 * split's window (a close-up), the video becomes a smaller card with round corners.
 *
 * It moves the picture in its own way, so it writes out `video` and `captions` instead of using states().
 */
import {CAPTION_SCALE, DATA, mix} from '../lib';
import type {Layout} from '../layout-kit';

/** Clear space between a caption and the line where the video meets the panel. */
const CAP_GAP = 30;
/** Below: where the video ends, and the captions' bottom edge (a 92 px caption line, with CAP_GAP above it). */
const VIDEO_END = 970;
const CAP_BELOW = VIDEO_END + CAP_GAP + 92;
/** Above: where the video starts, and the captions' top edge. */
const VIDEO_START = 640;
const CAP_ABOVE = VIDEO_START + CAP_GAP + 6;

/** The head as measured by captions.py: hair top and chin. None (no face found, or an older reel): the standard numbers apply. */
const HEAD = (DATA as any).head as {hair: number; chin: number} | undefined;
/** The jump-cut zoom and the drift in a split make the picture up to this much bigger (zoomAt in ARoll.tsx). */
const SPLIT_ZOOM = 1.066;
/** A close-up's card starts this far down, and the head keeps this room above the hair and under the chin. */
const CARD_TOP = 50;
const HAIR_ROOM = 30;
const CHIN_ROOM = 45;

/**
 * How the video is shown in a split. scale: 1 = full width, less = a card of that size (`card`). shift: how far the
 * picture moves up. origin: the height it is zoomed around, the middle of the head.
 */
const FIT = (() => {
  const standard = {card: false, scale: 1, shift: -260, origin: 760, top: 0};
  if (!HEAD || HEAD.chin <= HEAD.hair) return standard;
  const origin = (HEAD.hair + HEAD.chin) / 2;
  const half = ((HEAD.chin - HEAD.hair) / 2) * SPLIT_ZOOM; // from the middle of the head to the hair or the chin
  const room = HAIR_ROOM + CHIN_ROOM;
  if (2 * half + room <= VIDEO_END) {
    // it fits at full width: the standard position, moved only as far as the hair or the chin needs
    const most = VIDEO_END - CHIN_ROOM - (origin + half);
    const least = HAIR_ROOM - (origin - half);
    return {...standard, origin, shift: Math.min(0, Math.max(least, Math.min(most, standard.shift)))};
  }
  const h = VIDEO_END - CARD_TOP;
  const scale = Math.max(0.7, Math.min(0.9, (h - room) / (2 * half)));
  // the chin decides; the picture's top edge never comes into the card
  return {card: true, scale, origin, top: CARD_TOP, shift: Math.min(h - CHIN_ROOM - (origin + half * scale), -origin * (1 - scale))};
})();
/** Under a panel above, the captions go over the hair. A small head (far from the camera) moves up less, so they stay off the eyes. */
const ABOVE_EXTRA = (() => {
  if (!HEAD || FIT.card) return 0;
  const eyes = HEAD.hair + (HEAD.chin - HEAD.hair) * 0.25;
  return Math.min(-FIT.shift, Math.max(0, CAP_ABOVE + 92 + 10 - VIDEO_START - (eyes + FIT.shift)));
})();

/** Full-face captions: over the chest, lower under the chin of a close-up, and always above the platform's buttons. */
const CAP_FULL = HEAD ? Math.min(1475, Math.max(1330, HEAD.chin + 130 * Math.max(1, CAPTION_SCALE))) : 1330;
/** The big word gets smaller where less room is left above y 1600 (with a small line of 56 px under it). */
const CAP_SIZE = Math.min(150 * CAPTION_SCALE, Math.round(((1600 - 56 - CAP_FULL) * 2) / 1.04));

export const layout: Layout = {
  zoomOrigin: FIT.origin,
  panel: {below: {top: 1115, scale: 1}, above: {top: 120, scale: 1}},
  video: ({below: pb, above: pa}) => {
    const p = Math.min(1, pb + pa);
    const top = VIDEO_START * pa + FIT.top * pb;
    const scale = mix(1, FIT.scale, p);
    const width = 1080 * scale;
    const height = 1920 - (1920 - VIDEO_END) * pb - top;
    // without "head", the face sits 10 px lower under a panel above, as it always did
    const shift = FIT.shift * p + (HEAD ? ABOVE_EXTRA : 10) * pa;
    const lowest = height - (FIT.origin + (1920 - FIT.origin) * scale); // further up, the picture would end inside the window
    // round where the video meets the panel, and all around when it is a card
    return {top, height, left: (1080 - width) / 2, width, scale, shift: Math.max(shift, lowest), shiftX: 0, round: [FIT.card ? p : pa, pb], shadow: p};
  },
  // compact: in a split there is no room for the stacked caption, so it becomes one line
  captions: ({below: pb, above: pa}) => ({
    y: CAP_FULL + (CAP_BELOW - CAP_FULL) * pb + (CAP_ABOVE - CAP_FULL) * pa,
    anchor: mix(0.5, 1, pb) - 0.5 * pa,
    size: CAP_SIZE,
    surface: pb > 0.5 ? 'panel' : 'video',
    compact: pb + pa > 0.5,
  }),
};
