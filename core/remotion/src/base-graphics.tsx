import React from 'react';
import {Easing} from 'remotion';
import {ACCENT_LIGHT, C, DARK, FONT, LABEL, LIVELY, corner, isLight, mixHex, pop, ramp, textOn} from './lib';
import {type AllGraphics, OnVideo} from './parts';

/*
 * The plain graphics every look starts from: flat pills and cards with a thin line, no shadows, no tilts. A use case's
 * default look spreads these and draws over the ones it wants different (graphics.tsx in its folder).
 */

const isHex = (c: string) => /^#[0-9A-Fa-f]{6}$/.test(c);
/** A concept color made lighter, so it reads over the video or as a highlighter stroke. */
const tint = (c: string) => (isHex(c) ? mixHex(c, '#FFFFFF', 0.45) : c);

export const base: AllGraphics = {
  stage: {background: C.bg},

  // ink with a faint edge, or a lighter card with a clearer edge where the panels are dark too and an ink tag would vanish
  tag: DARK ? {background: `${C.card}F2`, border: '2px solid rgba(255,255,255,0.18)'} : {background: `${C.ink}E6`, border: '2px solid rgba(255,255,255,0.22)'},

  videoShadow: '0 0 2px rgba(20,15,10,0.8), 0 2px 4px rgba(20,15,10,0.6), 0 6px 26px rgba(20,15,10,0.5)',

  // a soft rise out of a blur, or a small bounce in a lively look
  enter: (f, at) => {
    if (LIVELY) {
      const p = pop(f, at, 13, 200);
      return {transform: `translateY(${(1 - p) * 40}px) scale(${0.8 + 0.2 * p})`, opacity: Math.min(1, Math.max(0, p * 2))};
    }
    const q = ramp(f, at, at + 0.34, Easing.out(Easing.cubic));
    return {transform: `translateY(${(1 - q) * 28}px) scale(${0.96 + 0.04 * q})`, opacity: q, filter: q < 1 ? `blur(${(1 - q) * 10}px)` : undefined};
  },

  HeadBlock: ({children, style, shadow}) => <div style={{color: C.white, textShadow: shadow, letterSpacing: '-0.03em', ...style}}>{children}</div>,

  Chip: ({label, color = C.yellow, text, size = 34, icon, style, glass, tag}) => (
    <div
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: 12,
        whiteSpace: 'nowrap',
        padding: `${size * 0.36}px ${size * 0.72}px ${size * 0.38}px ${glass ? size * 0.5 : size * 0.72}px`,
        borderRadius: corner(999),
        ...(glass ? tag : {background: color, border: 'none'}),
        color: glass ? C.white : (text ?? textOn(color)),
        fontFamily: FONT,
        fontWeight: 700,
        fontSize: size,
        letterSpacing: '-0.015em',
        ...style,
      }}
    >
      {glass && !icon && isHex(color) && <span style={{width: size * 0.42, height: size * 0.42, borderRadius: 999, background: color, flexShrink: 0}} />}
      {icon}
      {label}
    </div>
  ),

  Num: ({n, size = 44, color = C.yellow}) => (
    <span
      style={{
        width: size,
        height: size,
        borderRadius: 999,
        background: color,
        color: textOn(color),
        flexShrink: 0,
        display: 'inline-flex',
        alignItems: 'center',
        justifyContent: 'center',
        fontFamily: FONT,
        fontWeight: 800,
        fontSize: size * 0.58,
        lineHeight: 1,
        letterSpacing: 0,
      }}
    >
      {n}
    </span>
  ),

  Card: ({children, style, accent}) => (
    <div style={{position: 'relative', background: C.card, borderRadius: corner(24), border: `${accent ? 3 : 2}px solid ${accent ?? C.line}`, ...style}}>
      {children}
    </div>
  ),

  Title: ({children, color = C.text, size = 64, style}) => (
    <div style={{fontFamily: FONT, fontWeight: 800, fontSize: size, color, letterSpacing: size * -0.035, lineHeight: 1.05, ...style}}>{children}</div>
  ),

  Label: ({children, color = C.label, size = 26, style}) => {
    const onVideo = React.useContext(OnVideo);
    // straight over the video the panel colors are too dark: lighten them
    const c = onVideo ? (color === C.hl ? ACCENT_LIGHT : tint(color)) : color;
    return <div style={{fontFamily: LABEL, fontWeight: 700, fontSize: size * 1.1, color: c, letterSpacing: 0, ...style}}>{children}</div>;
  },

  // over the video and on dark panels the word itself takes the color; on light panels it is ink on a highlighter stroke
  Mark: ({children, color = C.hl, style}) => {
    const onVideo = React.useContext(OnVideo);
    if (onVideo) return <span style={{color: color === C.hl ? ACCENT_LIGHT : tint(color), ...style}}>{children}</span>;
    if (DARK) return <span style={{color, ...style}}>{children}</span>;
    const c = isHex(color) && !isLight(color) ? mixHex(color, '#FFFFFF', color === C.hl ? 0.55 : 0.45) : color;
    return (
      <span style={{backgroundImage: `linear-gradient(transparent 56%, ${c} 56%, ${c} 94%, transparent 94%)`, padding: '0 0.1em', color: C.ink, ...style}}>
        {children}
      </span>
    );
  },

  Badge: ({children, size = 150, color = C.yellow, style}) => (
    <div
      style={{
        position: 'relative',
        width: size,
        height: size,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        flexShrink: 0,
        fontFamily: FONT,
        fontWeight: 800,
        fontSize: size * 0.62,
        lineHeight: 1,
        background: color,
        color: textOn(color),
        borderRadius: 999,
        ...style,
      }}
    >
      {children}
    </div>
  ),

  Bar: ({progress}) => (
    <div style={{width: 1080, height: 8, background: 'rgba(0,0,0,0.35)'}}>
      <div style={{width: 1080 * progress, height: '100%', background: C.yellow}} />
    </div>
  ),

  Chapter: ({n, label, tag}) => (
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        gap: 12,
        padding: '12px 24px 12px 14px',
        borderRadius: corner(999),
        fontFamily: FONT,
        fontWeight: 700,
        fontSize: 30,
        ...tag,
        color: C.white,
      }}
    >
      <span
        style={{
          background: C.yellow,
          color: C.onAccent,
          borderRadius: 999,
          width: 44,
          height: 44,
          display: 'inline-flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        {n}
      </span>
      {label}
    </div>
  ),

  Frame: null,
};
