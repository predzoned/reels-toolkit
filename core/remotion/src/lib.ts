import {Easing, interpolate, spring, staticFile, continueRender, delayRender} from 'remotion';
import data from './data.json';
import brand from './brand.json';
import {LOOK, type Palette} from './looks';

export const FPS = 30;
export const W = 1080;
export const H = 1920;
export const DATA = data as any;
export const TAIL = 2.2; // seconds of end card after the last word
export const TOTAL_FRAMES = Math.ceil((DATA.duration + TAIL) * FPS);

const BRAND_ = brand as any;
const BC = (BRAND_.colors ?? {}) as Record<string, string>;

/** The part of the 1080x1920 a-roll that shows the creator in a small box: left, top and width (height = width x 4/3). */
export type CornerCrop = {x: number; y: number; w: number};
/** Head and shoulders, as captions.py found them (data.json `corner`), or where they usually are. */
export const CORNER: CornerCrop = DATA.corner ?? {x: 90, y: 300, w: 900};

/** Mix two #RRGGBB colors: t = 0 gives a, 1 gives b. */
export const mixHex = (a: string, b: string, t: number) => {
  const p = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const [x, y] = [p(a), p(b)];
  return (
    '#' +
    x
      .map((v, i) =>
        Math.round(v + (y[i] - v) * t)
          .toString(16)
          .padStart(2, '0'),
      )
      .join('')
  );
};
const light = (h: string) => {
  const [r, g, b] = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
  return 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.55;
};
/** True for a light #RRGGBB color (dark text reads on it). */
export const isLight = light;

/**
 * Palette of the reel's look. `yellow` is the accent (profile accent_color can replace it); `text` is for text on
 * panels, `onAccent` for text on accent-filled chips. Concept colors (front, back, db, ai, red) are free to reuse
 * per video, one per concept.
 */
export const C: Palette = {
  ...LOOK.colors,
  ...(BC.accent ? {yellow: BC.accent, hl: BC.accent, onAccent: light(BC.accent) ? LOOK.colors.ink : '#FFFFFF'} : {}),
  ...(BC.bg && !light(LOOK.colors.bg) ? {bg: BC.bg} : {}), // profile background_color: the dark look only
};

/** True when the look's panels are dark (like Big Word Pop): text on them is light, and a dark tag would vanish. */
export const DARK = !light(LOOK.colors.bg);
/** The accent for text over the video or on a dark tag: the accent itself when it is light, a lighter tint when it is a deep color. */
export const ACCENT_LIGHT = light(C.hl) ? C.hl : mixHex(C.hl, '#FFFFFF', 0.5);

/** Text color that reads on a filled background color. */
export const textOn = (bg: string) => (bg.startsWith('#') && light(bg) ? C.ink : '#FFFFFF');

/** Fonts of the look: FONT for headlines and captions, LABEL for small labels, NOTE for small notes, HAND for handwriting. */
export const FONT = LOOK.fonts.main;
export const LABEL = LOOK.fonts.label;
export const NOTE = LOOK.fonts.note;
export const HAND = LOOK.fonts.hand;
/** How wide the look's main font runs next to Inter (1). Divide a size that was worked out to fit by this. */
export const LETTER_WIDTH = LOOK.letterWidth;

/**
 * Corner radius in the look's style, from the radius a round look has (Big Word). Use it for cards, pills, tags and
 * video windows (999 = a full pill). Real circles (dots, numbers, photos) keep their own 999.
 */
export const corner = (px: number) => (LOOK.corners === 'round' ? px : LOOK.corners === 'soft' ? Math.min(20, Math.round(px * 0.5)) : 0);

/** True when the look moves with a little bounce (motion: lively). */
export const LIVELY = LOOK.motion === 'lively';

/** Caption case: profile caption_style (upper / sentence), or the look's own when it is auto. */
export const CAPTION_UPPER = BRAND_.captionStyle === 'upper' || (BRAND_.captionStyle !== 'sentence' && LOOK.captionCase === 'upper');

/** Caption size of the look: 1 = medium. */
export const CAPTION_SCALE = {small: 0.85, medium: 1, large: 1.15}[LOOK.captionSize] ?? 1;

let fontsLoaded = false;
export const loadFonts = () => {
  if (fontsLoaded || typeof document === 'undefined') return;
  fontsLoaded = true;
  const handle = delayRender('fonts');
  const faces = LOOK.faces.map(([family, file, weight, style]) => new FontFace(family, `url(${staticFile(`fonts/${file}`)})`, {weight, style}));
  Promise.all(faces.map((f) => f.load()))
    .then((loaded) => {
      for (const f of loaded) (document as any).fonts.add(f);
      continueRender(handle);
    })
    .catch((e) => {
      console.error(e);
      continueRender(handle);
    });
};

export const inWin = (t: number, wins: [number, number][]) => wins.some(([a, b]) => t >= a && t < b);

export const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9]/g, '');

/** time (s) of the n-th word in a clip whose normalized text starts with `w` */
export const T = (clip: string, w: string, n = 0, which: 's' | 'e' = 's'): number => {
  const target = norm(w);
  const inClip = DATA.words.filter((x: any) => x.clip === clip);
  const exact = inClip.filter((x: any) => norm(x.text) === target);
  const hits = exact.length ? exact : inClip.filter((x: any) => norm(x.text).startsWith(target));
  if (!hits.length) {
    throw new Error(`cue not found: ${clip} ${w}`);
  }
  return hits[Math.min(n, hits.length - 1)][which];
};
export const clipStart = (clip: string) => DATA.timeline.find((s: any) => s.clip === clip).start as number;
export const clipEnd = (clip: string) => {
  const segs = DATA.timeline.filter((s: any) => s.clip === clip);
  return segs[segs.length - 1].end as number;
};
export const F = (sec: number) => Math.round(sec * FPS);

export const pop = (f: number, atSec: number, damping = 12, stiffness = 200) =>
  spring({frame: f - F(atSec), fps: FPS, config: {damping: LIVELY ? damping * 0.8 : damping, stiffness, mass: 0.6}});

export const ramp = (f: number, aSec: number, bSec: number, easing = Easing.inOut(Easing.cubic)) =>
  interpolate(f, [F(aSec), F(bSec)], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing});

/** 0..1 visibility for a window [a,b] with in/out fades (in seconds) */
export const windowVis = (f: number, a: number, b: number, fin = 0.25, fout = 0.25) => Math.min(ramp(f, a, a + fin), 1 - ramp(f, b - fout, b));

export const mix = (a: number, b: number, t: number) => a + (b - a) * t;
