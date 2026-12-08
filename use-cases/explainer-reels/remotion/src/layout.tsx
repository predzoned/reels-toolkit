/**
 * Where everything goes in an explainer reel, moment by moment. The positions come from the look's layout part
 * (look/layout.ts); this file works out when the reel is in a split and asks the layout. The rest of the code only uses
 * videoWindow, captionPlace and PanelScene, so it never needs to know which layout a reel has.
 *
 * A split shows the video plus a graphics panel, below the face or above it. SPLITS in plan.ts lists the windows; a third
 * value picks the position for that window, otherwise the profile's `panel` setting is used.
 */
import type React from 'react';
import {Easing} from 'remotion';
import {F, ramp} from './lib';
import brand from './brand.json';
import type {CaptionPlace} from './parts';
import type {Layout, PanelPos, Window} from './layout-kit';
import {layout} from './look/layout';
import {SPLITS} from './plan';

export type {PanelPos};

/** Where the panel goes when a split doesn't say: the profile's `panel` setting. */
const PANEL_DEFAULT: PanelPos = (brand as any).panel === 'above' ? 'above' : 'below';

const LAYOUT: Layout = layout;

/** The height of the panel every layout gives a scene. */
export const PANEL_H = 500;

/** The height zooms are centered on. */
export const ZOOM_ORIGIN = LAYOUT.zoomOrigin;

const posOf = (w: readonly unknown[]): PanelPos => (w[2] === 'above' || w[2] === 'below' ? w[2] : PANEL_DEFAULT);

/** How far the layout is in split mode at frame f, per position (0 = full face, 1 = fully split). */
export const splitAmounts = (f: number): Record<PanelPos, number> => {
  const r = {below: 0, above: 0};
  for (const w of SPLITS) {
    const [a, b] = w;
    const k = Math.min(ramp(f, a - 0.12, a + 0.25, Easing.out(Easing.cubic)), 1 - ramp(f, b - 0.25, b + 0.05, Easing.inOut(Easing.cubic)));
    r[posOf(w)] = Math.max(r[posOf(w)], k);
  }
  return r;
};

/** 0 = full face, 1 = split (either position). */
export const splitAmount = (f: number) => {
  const s = splitAmounts(f);
  return Math.min(1, s.below + s.above);
};

/** Panel position at time t (s): the split window that holds t, or the nearest one. */
export const panelAt = (t: number): PanelPos => {
  let best = Infinity;
  let pos = PANEL_DEFAULT;
  for (const w of SPLITS) {
    const d = t < w[0] ? w[0] - t : t > w[1] ? t - w[1] : 0;
    if (d < best) [best, pos] = [d, posOf(w)];
  }
  return pos;
};

/** Where the video window is at frame f, and the picture in it. Two splits back to back still move smoothly. */
export const videoWindow = (f: number): Window => LAYOUT.video(splitAmounts(f));

/** Where the captions go at frame f. */
export const captionPlace = (f: number): CaptionPlace => LAYOUT.captions(splitAmounts(f));

/** Wrapper for a panel scene shown in [a,b] seconds: placed where that split's panel is, slides/fades in and out. */
export const PanelScene: React.FC<{f: number; a: number; b: number; children: React.ReactNode; dir?: 1 | -1}> = ({f, a, b, children, dir = 1}) => {
  if (f < F(a) - 2 || f > F(b) + 2) return null;
  const vin = ramp(f, a, a + 0.35);
  const vout = ramp(f, b - 0.3, b);
  const x = (1 - vin) * 120 * dir - vout * 120 * dir;
  const pos = panelAt((a + b) / 2);
  const {top, scale} = LAYOUT.panel[pos];
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        top,
        width: 1080,
        height: PANEL_H,
        opacity: Math.min(vin, 1 - vout),
        transform: `translateX(${x}px)${scale === 1 ? '' : ` scale(${scale})`}`,
        transformOrigin: '50% 0',
      }}
    >
      {children}
    </div>
  );
};
