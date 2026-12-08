import type React from 'react';
import {Easing, useCurrentFrame} from 'remotion';
import {ACCENT_LIGHT, C, CAPTION_SCALE, CAPTION_UPPER, FONT, LETTER_WIDTH, corner, norm, pop, ramp} from '../lib';
import {COMPACT_SCALE, SOFT, keyWord, tint} from '../caption-kit';
import type {CaptionProps, Captions} from '../parts';
import {TAG} from '../ui';

/**
 * One caption: a small white line and one big key word in the accent. Each word comes in as it is said
 * (a soft rise), and the key word pops in out of a blur. Stacked over the chest in full face; one line where the
 * place says `compact`. Over a panel that line sits on an ink tag, with the words still to come dimmed, so the
 * tag keeps its size.
 */
const BigWordCaption: React.FC<CaptionProps> = ({cap, place, keywords, big}) => {
  const f = useCurrentFrame();
  const {y, anchor, surface = 'video'} = place;
  const boxed = surface === 'panel';
  const compact = place.compact ?? boxed;
  const bi = keyWord(cap.words, keywords, big);
  const shadow = boxed ? 'none' : SOFT;
  const small = (w: any, i: number, size: number) => {
    const q = ramp(f, w.s - 0.03, w.s + 0.12, Easing.out(Easing.cubic));
    return (
      <span
        key={i}
        style={{
          display: 'inline-block',
          fontWeight: 600,
          fontSize: size,
          color: C.white,
          letterSpacing: '-0.01em',
          textShadow: shadow,
          opacity: boxed ? 0.38 + 0.62 * q : q,
          transform: boxed ? undefined : `translateY(${(1 - q) * 14}px)`,
        }}
      >
        {w.text}
      </span>
    );
  };
  const key = (size: number) => {
    const w = cap.words[bi];
    const kc = keywords[norm(w.text)];
    const color = kc ? tint(kc) : ACCENT_LIGHT; // a deep accent color is lightened so it reads on the video
    const p = pop(f, w.s - 0.03, 11, 240);
    const q = ramp(f, w.s - 0.03, w.s + 0.1);
    return (
      <span
        key="big"
        style={{
          display: 'inline-block',
          fontWeight: 800,
          fontSize: size,
          lineHeight: 1.04,
          letterSpacing: '-0.04em',
          whiteSpace: 'nowrap',
          color: boxed && q < 0.5 ? C.white : color,
          textShadow: boxed ? 'none' : `0 0 44px ${color}55, ${SOFT}`,
          opacity: boxed ? 0.38 + 0.62 * q : q,
          transform: `scale(${boxed ? 0.9 + 0.1 * p : 0.72 + 0.28 * p})`,
          transformOrigin: '50% 62%',
          filter: !boxed && q < 1 ? `blur(${(1 - q) * 8}px)` : undefined,
        }}
      >
        {w.text}
      </span>
    );
  };
  const base: React.CSSProperties = {position: 'absolute', top: y, fontFamily: FONT, textTransform: CAPTION_UPPER ? 'uppercase' : 'none'};
  if (compact || bi < 0) {
    const s = compact ? 46 * COMPACT_SCALE : 60 * CAPTION_SCALE;
    return (
      <div
        style={{
          ...base,
          left: 540,
          maxWidth: 940,
          width: 'max-content',
          transform: `translate(-50%, -${anchor * 100}%)`,
          display: 'flex',
          flexWrap: 'wrap',
          justifyContent: 'center',
          alignItems: 'baseline',
          gap: '0 14px',
          lineHeight: 1.16,
          ...(boxed ? {...TAG, borderRadius: corner(28), padding: '10px 32px 14px'} : {}),
        }}
      >
        {cap.words.map((w: any, i: number) => (i === bi ? key(s * 1.36) : small(w, i, s)))}
      </div>
    );
  }
  const len = cap.words[bi].text.length;
  const line: React.CSSProperties = {position: 'absolute', display: 'flex', gap: 12, whiteSpace: 'nowrap', lineHeight: 1.1};
  // y and anchor place the big word; the small lines hang above and below it. Anchored by its bottom (or top)
  // edge, the block always keeps room for the small line on that side, so the big word never jumps.
  const room = 56 * CAPTION_SCALE * (anchor > 0.5 ? -(anchor - 0.5) * 2 : (0.5 - anchor) * 2);
  return (
    <div style={{...base, left: 70, width: 940, transform: `translateY(calc(-${anchor * 100}% + ${room}px))`, display: 'flex', justifyContent: 'center'}}>
      <div style={{position: 'relative'}}>
        <div style={{...line, left: 6, bottom: '100%', marginBottom: -2}}>
          {cap.words.slice(0, bi).map((w: any, i: number) => small(w, i, 48 * CAPTION_SCALE))}
        </div>
        {key(Math.min(place.size ?? 150 * CAPTION_SCALE, 880 / (Math.max(len, 4) * 0.6 * LETTER_WIDTH)))}
        <div style={{...line, right: 6, top: '100%', marginTop: 2}}>
          {cap.words.slice(bi + 1).map((w: any, i: number) => small(w, bi + 1 + i, 48 * CAPTION_SCALE))}
        </div>
      </div>
    </div>
  );
};

export const captions: Captions = {letters: 0, Caption: BigWordCaption};
