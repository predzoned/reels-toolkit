/** The camera moves of a cut talking video: the zoom that changes at every jump cut, the slow drift, and the punch-ins. */
import {Easing} from 'remotion';
import {DATA, FPS, mix, ramp} from './lib';

const segIndexAt = (t: number) => {
  const tl = DATA.timeline;
  for (let i = 0; i < tl.length; i++) if (t < tl[i].end) return i;
  return tl.length - 1;
};

/**
 * How far the picture is zoomed in at frame f.
 * - punch: [start, end, scale] in seconds, on key lines
 * - calm: 0 to 1; at 1 (a small video window) the jump cuts zoom less
 */
export const jumpZoom = (f: number, punch: [number, number, number][], calm = 0) => {
  const t = f / FPS;
  const i = segIndexAt(t);
  const base = i % 2 ? mix(1.09, 1.04, calm) : 1.0;
  // slow drift so the frame never feels static
  const seg = DATA.timeline[i];
  const drift = 1 + 0.025 * Math.min(1, (t - seg.start) / Math.max(1, seg.end - seg.start));
  let push = 1;
  for (const [a, b, s] of punch) {
    const k = Math.min(ramp(f, a, a + 0.22, Easing.out(Easing.back(1.4))), 1 - ramp(f, b - 0.1, b + 0.25));
    push = Math.max(push, 1 + (s - 1) * k);
  }
  // hook: zoom-out reveal in the first second
  const hook = 1 + 0.22 * (1 - ramp(f, 0, 0.9, Easing.out(Easing.cubic)));
  return base * drift * push * hook;
};
