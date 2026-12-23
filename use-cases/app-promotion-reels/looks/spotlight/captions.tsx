import type React from 'react';
import {Easing, useCurrentFrame} from 'remotion';
import {ACCENT_LIGHT, C, CAPTION_SCALE, CAPTION_UPPER, FONT, LETTER_WIDTH, norm, ramp} from '../lib';
import {COMPACT_SCALE, SOFT, keyWord, tint} from '../caption-kit';
import type {CaptionProps, Captions} from '../parts';
import {Em, Mark} from '../ui';

/**
 * One tight line. The words come in as they are said, and the key word is in the accent. On the stage there is no tag
 * behind it: the line sits straight on the background, and the words still to come are dimmed, so it doesn't jump.
 */
const SpotlightCaption: React.FC<CaptionProps> = ({cap, place, keywords, big}) => {
  const f = useCurrentFrame();
  const {y, anchor, surface = 'video'} = place;
  const stage = surface === 'panel';
  const letters = cap.words.map((w) => w.text).join(' ').length;
  const most = (place.compact ?? stage) ? 56 * COMPACT_SCALE : 88 * CAPTION_SCALE;
  const size = Math.min(most, 870 / (letters * (CAPTION_UPPER ? 0.7 : 0.58) * LETTER_WIDTH));
  const key = keyWord(cap.words, keywords, big);
  const word = (text: string, i: number) => {
    const own = keywords[norm(text)];
    if (i !== key && !own) return text;
    if (stage) return own ? <Mark color={own}>{text}</Mark> : <Em>{text}</Em>;
    return <span style={{color: own ? tint(own) : ACCENT_LIGHT}}>{text}</span>;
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
        gap: size * 0.27,
        whiteSpace: 'nowrap',
        fontFamily: FONT,
        fontWeight: 700,
        fontSize: size,
        lineHeight: 1.16,
        letterSpacing: '-0.03em',
        textTransform: CAPTION_UPPER ? 'uppercase' : 'none',
        color: stage ? C.text : C.white,
        textShadow: stage ? 'none' : SOFT,
      }}
    >
      {cap.words.map((w, i) => {
        const q = ramp(f, w.s - 0.04, w.s + 0.12, Easing.out(Easing.cubic));
        return (
          <span key={i} style={{display: 'inline-block', opacity: stage ? 0.36 + 0.64 * q : q, transform: `translateY(${(1 - q) * (stage ? 0 : 18)}px)`}}>
            {word(w.text, i)}
          </span>
        );
      })}
    </div>
  );
};

export const captions: Captions = {letters: 20, Caption: SpotlightCaption};
