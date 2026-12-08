/**
 * The parts a look can bring, and what each one has to be. A look's folder (use-cases/<use case>/looks/<key>/) holds
 * the ones it brings under these fixed names; prepare_reel.py puts them in src/look/, where the code below reads them.
 *
 *   layout.ts      export const layout: Layout        read by the use case's layout.tsx (type: its layout-kit.ts)
 *   captions.tsx   export const captions: Captions    read by captions.tsx
 *   cover.tsx      export const cover: Cover          read by Extras.tsx
 *   end-card.tsx   export const endCard: EndCard      read by Extras.tsx
 *   graphics.tsx   export const graphics: Graphics    read by ui.tsx
 *
 * Any look can use another look's part, so a part stands alone and takes its colors, fonts and corners from lib.ts.
 * How to make one, and the rules: core/references/look-parts.md. The complete example: the look `bigword`.
 */
import React from 'react';
import type {AvatarSpec, CoverSpec} from './choices';

// ---------- captions ----------
/**
 * Where the caption block goes. anchor: 0.5 = centered on y, 1 = bottom edge at y.
 * surface: what it sits on. 'panel' = the look's panel background: the words get a dark tag behind them there.
 * compact: one line with the key word a little bigger, instead of the stacked big word. Use it where there is
 * no room: split screens and full-screen cutaways (default: on when the surface is a panel).
 * size: the big word's largest size in px (default 150, or what the look's caption size makes of it), for a spot with
 * less room. The other caption styles are never taller than the big word, so they need no size.
 */
export type CaptionPlace = {y: number; anchor: number; surface?: 'video' | 'panel'; compact?: boolean; size?: number};
/** One caption: the words said between s and e (seconds), each with its own times. */
export type Caption = {s: number; e: number; words: {text: string; s: number; e: number}[]};
export type CaptionProps = {
  cap: Caption;
  place: CaptionPlace;
  keywords: Record<string, string>; // norm(word) -> its concept color
  big: Record<string, boolean>; // norm(word) -> always (true) or never (false) the key word
};
/** letters: join short captions into lines of at most this many letters; 0 = show them as they are (1 to 4 words). */
export type Captions = {letters: number; Caption: React.FC<CaptionProps>};

// ---------- cover and end card ----------
/** The whole 1080 x 1920 cover: the photo, the title, and what else the spec has (choices.ts). */
export type Cover = React.FC<{spec: CoverSpec}>;
/** The whole 1080 x 1920 end card. f = the frame, at = when it starts (seconds): time everything from these two. */
export type EndCard = React.FC<{spec: AvatarSpec; f: number; at: number}>;

// ---------- graphics ----------
/** The dark surface of small tags that float over the video. */
export type Tag = {background: string; border: string};
type Box = {children?: React.ReactNode; style?: React.CSSProperties};
export type ChipProps = {
  label: React.ReactNode;
  color?: string;
  text?: string; // text color on a filled chip, when the automatic one doesn't suit
  size?: number;
  icon?: React.ReactNode;
  style?: React.CSSProperties;
  glass?: boolean; // a dark tag that floats over the video, with a dot in `color`; otherwise a pill filled with `color`
};
export type NumProps = {n: React.ReactNode; size?: number; color?: string};
export type CardProps = Box & {accent?: string};
export type TextProps = Box & {color?: string; size?: number};
export type MarkProps = Box & {color?: string};
export type WindowFrame = {left: number; top: number; width: number; height: number; split: number};

/** How the small pieces are drawn. A look brings only the ones it changes: the rest come from the use case's default look. */
export type AllGraphics = {
  stage: React.CSSProperties; // behind everything: around the video, under panels, lists and the end card
  tag: Tag;
  videoShadow: string; // the shadow of white text over the video
  enter: (f: number, at: number) => React.CSSProperties; // how a piece comes in at `at` seconds
  HeadBlock: React.FC<Box & {shadow: string}>; // a headline straight over the video
  Chip: React.FC<ChipProps & {tag: Tag}>;
  Num: React.FC<NumProps>; // a number in front of a line
  Card: React.FC<CardProps>;
  Title: React.FC<TextProps>;
  Label: React.FC<TextProps>; // a small line above a title or on a card
  Mark: React.FC<MarkProps>; // a key word
  Badge: React.FC<TextProps>; // the big number or letter
  Bar: React.FC<{progress: number}>; // the progress bar, 0 to 1
  Chapter: React.FC<{n: number; label: string; tag: Tag}>; // the chapter tag at the top left
  Frame: React.FC<WindowFrame> | null; // drawn on top of the video window's edge (split: 0 = full face, 1 = split)
};
export type Graphics = Partial<AllGraphics>;

/** True inside a HeadBlock: the text sits on the video, not on a panel. Key words are colored there and highlighted on panels. */
export const OnVideo = React.createContext(false);
