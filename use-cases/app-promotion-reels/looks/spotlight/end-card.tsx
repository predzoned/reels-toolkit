import type React from 'react';
import {AbsoluteFill} from 'remotion';
import {AppIcon} from '../AppIcon';
import {BRAND} from '../choices';
import {AvatarID} from '../cover-kit';
import {C, FONT, LETTER_WIDTH, NOTE, corner, pop, textOn} from '../lib';
import type {EndCard} from '../parts';
import {APP} from '../promo';
import {Title, popStyle, stageStyle} from '../ui';

const fit = (text: string, most: number, width = 860) => Math.min(most, width / (Math.max(1, text.length) * 0.58 * LETTER_WIDTH));

/** An ad's end card: the app, the one thing to do and where, then small who made the reel and who is talking. */
export const endCard: EndCard = ({spec, f, at}) => {
  const row = (top: number, when: number): React.CSSProperties => ({
    position: 'absolute',
    top,
    width: 1080,
    display: 'flex',
    justifyContent: 'center',
    ...popStyle(f, at + when),
  });
  const note = (text: string, size: number, color: string): React.CSSProperties => ({
    fontFamily: NOTE,
    fontWeight: 600,
    fontSize: fit(text, size),
    color,
    whiteSpace: 'nowrap',
  });
  return (
    <AbsoluteFill style={stageStyle}>
      <div style={{position: 'absolute', left: 405, top: 290, transform: `scale(${pop(f, at + 0.08, 13, 170)})`}}>
        <AppIcon size={270} />
      </div>
      <div style={row(612, 0.22)}>
        <Title size={fit(APP.name, 116)}>{APP.name}</Title>
      </div>
      <div style={row(756, 0.3)}>
        <div style={note(APP.line, 44, C.muted)}>{APP.line}</div>
      </div>
      <div style={row(878, 0.45)}>
        <div
          style={{
            background: C.yellow,
            color: textOn(C.yellow),
            borderRadius: corner(999),
            padding: '32px 76px 36px',
            fontFamily: FONT,
            fontWeight: 800,
            fontSize: fit(APP.button, 62, 640),
            letterSpacing: '-0.025em',
            whiteSpace: 'nowrap',
          }}
        >
          {APP.button}
        </div>
      </div>
      <div style={row(1046, 0.6)}>
        <div style={note(APP.where, 42, C.text)}>{APP.where}</div>
      </div>
      <div style={{...row(1300, 0.75), alignItems: 'center', gap: 26}}>
        <AvatarID spec={spec} size={132} />
        <div>
          <Title size={fit(BRAND.name, 44, 620)}>{BRAND.name}</Title>
          <div style={{...note(BRAND.byline, 30, C.muted), marginTop: 8}}>{BRAND.byline}</div>
        </div>
      </div>
      {APP.disclosure && (
        <div style={row(1476, 0.75)}>
          <div style={note(APP.disclosure, 30, C.muted)}>{APP.disclosure}</div>
        </div>
      )}
    </AbsoluteFill>
  );
};
