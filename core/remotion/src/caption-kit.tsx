/**
 * What the caption styles share (a look's captions.tsx): the words that can't be the key word, the colors that read over
 * the video, and the one-line caption behind karaoke, simple-line and boxed.
 */
import type React from 'react';
import {useCurrentFrame} from 'remotion';
import {ACCENT_LIGHT, C, CAPTION_SCALE, CAPTION_UPPER, FONT, FPS, LETTER_WIDTH, corner, mixHex, norm, pop, ramp} from './lib';
import type {CaptionProps} from './parts';
import {TAG} from './ui';

/** A concept color, light enough to read over the video and on a dark tag. */
export const tint = (c: string) => (/^#[0-9A-Fa-f]{6}$/.test(c) ? mixHex(c, '#FFFFFF', 0.55) : c);
/** The shadow under words over the video. */
export const SOFT = '0 0 2px rgba(20,15,10,0.9), 0 2px 4px rgba(20,15,10,0.75), 0 6px 24px rgba(20,15,10,0.6)';

/** In a split or over a list there is room for one line of the medium size, so `large` stays medium there. */
export const COMPACT_SCALE = Math.min(1, CAPTION_SCALE);

/** Words that never become the big word: joiners and fillers, in English and Tagalog. */
const FILLERS = new Set(
  (
    'about also and are because been but could from have into just not that the their them then there they this very was were what when will with would your ' +
    'akin aking ako ang atin ating basta dahil din ding dito diyan doon hindi ikaw isang ito iyan iyon iyong kahit kami kang kanya kanyang kapag kasi kaya kung lahat lamang lang ' +
    'meron mga mong muna naman namin nang nating natin nila nito niya niyang nya pala pang para pero rin ring sana sila siya sya tapos tayo wala yata yong yung'
  ).split(' '),
);

/** The caption's key word: one the plan forces, else a keyword, else the longest word that says something. -1 = none. */
export const keyWord = (words: any[], keywords: Record<string, string>, big: Record<string, boolean>) => {
  const n: string[] = words.map((w) => norm(w.text));
  const forced = n.findIndex((x) => big[x] === true);
  if (forced >= 0) return forced;
  const kw = n.findIndex((x) => big[x] !== false && keywords[x]);
  if (kw >= 0) return kw;
  // an abbreviation in capitals (AI, API) is short but says a lot: it counts as a five-letter word
  const weight = n.map((x, k) => (/^[^a-zA-Z]*[A-Z]{2,5}[^a-zA-Z]*$/.test(words[k].text) ? Math.max(x.length, 5) : x.length));
  let best = -1;
  n.forEach((x, k) => {
    if (big[x] === false || FILLERS.has(x) || weight[k] < 4) return;
    if (best < 0 || weight[k] >= weight[best]) best = k;
  });
  return best;
};

/**
 * The three styles that show a caption as one even line, always on a single row:
 * - karaoke: the whole line is there, and the word being said lights up in the accent
 * - simple-line: the whole line at once, like subtitles in a film
 * - boxed: a few words on a box in the accent, each getting its full color as it is said
 * Over a panel, the first two sit on the dark tag, like the big word does.
 */
export const LineCaption: React.FC<CaptionProps & {style: 'karaoke' | 'simple-line' | 'boxed'}> = ({cap, place, keywords, style}) => {
  const f = useCurrentFrame();
  const {y, anchor, surface = 'video'} = place;
  const compact = place.compact ?? surface === 'panel';
  const box = style === 'boxed';
  const tag = surface === 'panel' && !box;
  const letters = cap.words.map((w: any) => w.text).join(' ').length;
  const most = compact ? (box ? 50 : 48) * COMPACT_SCALE : {karaoke: 72, 'simple-line': 54, boxed: 80}[style] * CAPTION_SCALE;
  const size = Math.min(most, (box || tag ? 800 : 880) / (letters * (CAPTION_UPPER ? 0.72 : 0.6) * LETTER_WIDTH));
  // the word being said: the last one that has started, so it stays lit through a short pause
  const now = cap.words.reduce((n: number, w: any, i: number) => (f / FPS >= w.s - 0.03 ? i : n), -1);
  const word = (w: any, i: number) => {
    const q = ramp(f, w.s - 0.03, w.s + 0.1);
    const kc = keywords[norm(w.text)];
    const lit = kc ? tint(kc) : ACCENT_LIGHT;
    const look: React.CSSProperties = box
      ? {color: C.onAccent, opacity: 0.4 + 0.6 * q}
      : style === 'karaoke'
        ? {color: i === now ? lit : C.white, opacity: 0.75 + 0.25 * q, transform: i === now ? `scale(${1 + 0.03 * pop(f, w.s - 0.03, 12, 240)})` : undefined}
        : {color: kc ? lit : C.white};
    return (
      <span key={i} style={{display: 'inline-block', ...look}}>
        {w.text}
      </span>
    );
  };
  return (
    <div
      style={{
        position: 'absolute',
        top: y,
        left: 540,
        width: 'max-content',
        transform: `translate(-50%, -${anchor * 100}%)`,
        display: 'flex',
        whiteSpace: 'nowrap',
        gap: size * 0.3,
        fontFamily: FONT,
        fontWeight: style === 'simple-line' ? 600 : 800,
        fontSize: size,
        lineHeight: 1.16,
        letterSpacing: '-0.015em',
        textTransform: CAPTION_UPPER ? 'uppercase' : 'none',
        textShadow: box || tag ? 'none' : SOFT,
        opacity: ramp(f, cap.s - 0.03, cap.s + 0.1),
        ...(box ? {background: C.yellow, borderRadius: corner(28), padding: `${size * 0.16}px ${size * 0.42}px ${size * 0.22}px`} : {}),
        ...(tag ? {...TAG, borderRadius: corner(28), padding: '10px 32px 14px'} : {}),
      }}
    >
      {cap.words.map(word)}
    </div>
  );
};
