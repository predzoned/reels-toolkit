import type React from 'react';
import {C, FONT, F, pop, ramp} from './lib';
import {type AllGraphics, type CardProps, type ChipProps, type MarkProps, type NumProps, OnVideo, type Tag, type TextProps} from './parts';
import {graphics} from './look/graphics';

/*
 * Building blocks for scenes, drawn in the reel's look. Scenes use these and never the look's own files, so the same
 * scene works in every look. How a piece is drawn comes from the look's graphics (look/graphics.ts): its own pieces over
 * those of the looks it is based on, down to the use case's default look, which draws them all. What each piece has to
 * be is in parts.tsx. Panel layout (PanelScene, panel position) is in the use case.
 */
export const GRAPHICS = graphics as AllGraphics;
const G = GRAPHICS;

export {OnVideo};

/** The surface of the tags: glass chips, the chapter tag, the caption tag over a panel. */
export const TAG: Tag = G.tag;

/** Color for a drawing or icon inside a HeadBlock: it sits straight over the video, so it is white. */
export const HEAD_TEXT = C.white;
/** Color for an icon inside a glass Chip: the tag is dark in both sets of colors, so it is white. */
export const GLASS_TEXT = C.white;

/** Background of the whole frame: what shows around the video window and behind the panels. */
export const stageStyle: React.CSSProperties = G.stage;

/**
 * A headline block over the video (hook title, name, goal line): white text with a soft shadow, straight on the
 * video. Text inside inherits the color; give only accent words their own color (or wrap them in Em).
 */
export const HeadBlock: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = (p) => (
  <OnVideo.Provider value={true}>
    <G.HeadBlock shadow={G.videoShadow} {...p} />
  </OnVideo.Provider>
);

/** A small label: a pill filled with `color`, or with `glass` a dark tag that floats over the video. */
export const Chip: React.FC<ChipProps> = (p) => <G.Chip tag={TAG} {...p} />;

/** A number in a small circle: the step number in front of a tag or a list line. */
export const Num: React.FC<NumProps> = (p) => <G.Num {...p} />;

/** Entrance for a graphic at `at` seconds, in the look's motion. */
export const popStyle = (f: number, at: number): React.CSSProperties => G.enter(f, at);

/** A card on the panel. `accent` gives it a colored edge (the active or highlighted one). */
export const Card: React.FC<CardProps> = (p) => (
  // a card is its own surface: inside a HeadBlock, what is on the card is no longer "on the video"
  <OnVideo.Provider value={false}>
    <G.Card {...p} />
  </OnVideo.Provider>
);

export const Title: React.FC<TextProps> = (p) => <G.Title {...p} />;

/** A plain small line (kicker above a title, card label). */
export const Label: React.FC<TextProps> = (p) => <G.Label {...p} />;

/** A key word or phrase, readable over the video and on panels. Inherits the font. */
export const Mark: React.FC<MarkProps> = (p) => <G.Mark {...p} />;

/** A key word in the accent: a Mark in the accent color. */
export const Em: React.FC<MarkProps> = ({children, color = C.yellow, style}) => (
  <Mark color={color} style={style}>
    {children}
  </Mark>
);

/** The big number or letter badge (the "3" of "3 main parts"). */
export const Badge: React.FC<TextProps> = (p) => <G.Badge {...p} />;

/** Analogy -> concept header at the top of a panel ("The smell -> CUE"). */
export const MapHeader: React.FC<{f: number; at: number; atTech: number; icon: React.ReactNode; analog: string; tech: string; color: string}> = ({
  f,
  at,
  atTech,
  icon,
  analog,
  tech,
  color,
}) => {
  const p2 = pop(f, atTech, 10, 160);
  const word: React.CSSProperties = {fontFamily: FONT, fontWeight: 800, fontSize: 64, letterSpacing: -1};
  return (
    <div style={{position: 'absolute', top: 0, left: 0, width: 1080, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 22}}>
      <div style={{...popStyle(f, at), display: 'flex', alignItems: 'center', gap: 10}}>
        <Chip label={analog} glass color={C.muted} size={30} icon={icon} />
      </div>
      <div style={{opacity: ramp(f, atTech - 0.2, atTech), transform: `translateX(${(1 - ramp(f, atTech - 0.2, atTech + 0.1)) * -30}px)`}}>
        <svg width={70} height={40} viewBox="0 0 70 40">
          <path d="M4 20 H56 M44 8 L60 20 L44 32" stroke={C.muted} strokeWidth={5} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </div>
      <div style={{transform: `scale(${0.3 + 0.7 * p2})`, opacity: Math.min(1, p2 * 3)}}>
        <Mark color={color} style={word}>
          {tech}
        </Mark>
      </div>
    </div>
  );
};

export const Glow: React.FC<{color: string; on: number; children: React.ReactNode; style?: React.CSSProperties}> = ({color, on, children, style}) => (
  <div style={{boxShadow: `0 0 0 ${5 * on}px ${color}`, transform: `scale(${1 + 0.03 * on})`, transition: 'none', ...style}}>{children}</div>
);

export const pulse = (f: number, at: number, dur = 0.6) => {
  const x = (f - F(at)) / (dur * 30);
  if (x < 0 || x > 1) return 0;
  return Math.sin(Math.PI * x);
};
