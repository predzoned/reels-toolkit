import look from './look.json';

/**
 * The settings of the reel's look, from its look.md: in use-cases/<use case>/looks/<key>/, or the creator's own in
 * profile/looks/<key>/. core/scripts/looks.py reads and checks the folder; prepare_reel.py writes the settings to
 * look.json and the look's code (layout, captions, cover, end card, graphics) to src/look/, see parts.tsx. Nothing there is edited
 * by hand. lib.ts turns it into `C`, `FONT`, `LABEL`, `NOTE`, `HAND`, `corner` and
 * `LIVELY`; the parts draw with those.
 * Where the colors matter, the code asks `DARK` or `isLight()` (lib.ts), never the look's key: anyone can add a look.
 */
export type Palette = {
  bg: string; // stage and panel background
  panel: string; // a second surface shade (sheets, icon holes)
  card: string; // card background
  ink: string; // dark text
  text: string; // text on the panel background (dark ink on light panels, white on dark ones)
  onAccent: string; // text on an accent-filled chip or badge
  white: string;
  yellow: string; // the accent (named `yellow` so older scenes keep reading it)
  hl: string; // highlighter: the caption's big word, Mark
  label: string; // small labels, list numbers
  muted: string; // secondary text on panels
  line: string; // hairlines and card borders
  front: string; // concept colors: blue, orange, green, purple, red
  back: string;
  db: string;
  ai: string;
  red: string;
};

/** [family, file in public/fonts, weight, style]. prepare_reel.py copies these files. */
export type Face = [string, string, string, 'normal' | 'italic'];

export type Look = {
  key: string;
  name: string;
  colors: Palette;
  fonts: {main: string; label: string; note: string; hand: string};
  letterWidth: number; // how wide the main font's letters run next to Inter (1), for text sized to fit
  faces: Face[];
  corners: 'round' | 'soft' | 'sharp';
  motion: 'calm' | 'lively';
  captionSize: 'small' | 'medium' | 'large';
  captionCase: 'upper' | 'sentence';
  parts: Record<'layout' | 'captions' | 'cover' | 'end_card' | 'graphics', string>; // names only: the code is in src/look/ (parts.tsx)
};

export const LOOK = look as unknown as Look;
